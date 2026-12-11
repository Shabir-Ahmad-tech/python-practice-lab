// Creates the owner account, or takes it back: `npm run owner`.
// It needs the database credentials in .env.local, so nobody can do this from the website.
import { createInterface } from 'node:readline';
import { Writable } from 'node:stream';
import { pathToFileURL } from 'node:url';
import { openDatabase, setupDatabase, statement } from '../backend/database.mjs';
import { checkNewPassword, checkUsername, passwordHash } from '../backend/security.mjs';

export async function currentOwner(client) {
  const { rows } = await client.execute('SELECT username FROM users WHERE admin = 1');
  return rows[0]?.username ?? null;
}

// Makes `username` the only owner. An existing learner keeps their progress, a previous owner
// becomes an ordinary learner, and both are signed out everywhere.
export async function setOwner(client, username, password) {
  checkUsername(username);
  checkNewPassword(password);
  const affected = '(SELECT id FROM users WHERE admin = 1 OR username = ?)';
  await client.batch([
    statement(`DELETE FROM sessions WHERE user_id IN ${affected}`, username),
    statement(`DELETE FROM account_recovery WHERE user_id IN ${affected}`, username),
    // The sign-in email belongs to the previous owner, so a new owner starts without one.
    statement('UPDATE account_details SET email = NULL WHERE user_id IN (SELECT id FROM users WHERE admin = 1 AND username <> ?)', username),
    statement('UPDATE users SET admin = 0 WHERE admin = 1 AND username <> ?', username),
    statement(`INSERT INTO users(username,password,admin) VALUES (?,?,1)
      ON CONFLICT(username) DO UPDATE SET password = excluded.password, admin = 1`, username, await passwordHash(password)),
  ], 'write');
}

async function main() {
  let hidden = false;
  const output = new Writable({ write(chunk, encoding, done) { if (!hidden) process.stdout.write(chunk); done(); } });
  const reader = createInterface({ input: process.stdin, output, terminal: Boolean(process.stdin.isTTY) });
  const lines = reader[Symbol.asyncIterator]();
  const ask = async (label, secret = false) => {
    process.stdout.write(label);
    hidden = secret;
    const { value = '' } = await lines.next();
    hidden = false;
    if (secret) process.stdout.write('\n');
    return value;
  };
  let database;
  try {
    database = openDatabase(process.env);
    await setupDatabase(database);
    const owner = await currentOwner(database);
    console.log(owner ? `The current owner is "${owner}".` : 'This site has no owner yet.');
    const username = (await ask(owner ? `Owner username (press Enter to keep "${owner}"): ` : 'Owner username: ')).trim() || owner || '';
    if (owner && username.toLowerCase() !== owner.toLowerCase()) {
      const answer = await ask(`"${owner}" will lose owner access and become a learner. Type yes to continue: `);
      if (answer.trim().toLowerCase() !== 'yes') throw new Error('Nothing was changed.');
    }
    const password = await ask('New password (10 or more characters, hidden while you type): ', true);
    if (await ask('Repeat the password: ', true) !== password) throw new Error('The passwords did not match. Nothing was changed.');
    await setOwner(database, username, password);
    console.log(`Done. Sign in on the site as "${username}" and the owner dashboard opens.`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  } finally {
    reader.close();
    database?.close();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main();
