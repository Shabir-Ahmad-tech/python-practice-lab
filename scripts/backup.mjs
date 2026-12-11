// Copies the live database to a file on this computer, or puts such a copy into an empty database.
//   npm run backup                          writes backups/python-practice-lab-<date>.sqlite3
//   npm run restore -- backups/<file>       fills an empty database from it
import { mkdir, stat } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createClient } from '@libsql/client';
import { openDatabase, setupDatabase, statement } from '../backend/database.mjs';

// Worth nothing later: who is signed in right now, and counts of sign-in attempts.
const temporary = new Set(['sessions', 'attempt_windows']);
const rowsAtOnce = 200;

const openFile = file => createClient({ url: pathToFileURL(resolve(file)).href });
const quoted = name => `"${name.replaceAll('"', '""')}"`;
const tableNames = async client => (await client.execute(
  "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '\\_%' ESCAPE '\\' AND name NOT LIKE 'libsql_%' ORDER BY name")).rows.map(row => row.name);

const everything = table => `SELECT * FROM ${quoted(table)}`;

async function addRows(target, table, { columns, rows }) {
  const into = `INSERT INTO ${quoted(table)}(${columns.map(quoted).join(',')}) VALUES (${columns.map(() => '?').join(',')})`;
  for (let start = 0; start < rows.length; start += rowsAtOnce) {
    await target.batch(rows.slice(start, start + rowsAtOnce).map(row => statement(into, ...columns.map((_, index) => row[index]))), 'write');
  }
  const { total } = (await target.execute(`SELECT COUNT(*) AS total FROM ${quoted(table)}`)).rows[0];
  if (total !== rows.length) throw new Error(`Only ${total} of ${rows.length} rows were copied into ${table}.`);
  return total;
}

// Users first, because every other table points at them.
const inOrder = names => [...names].sort((a, b) => (b === 'users') - (a === 'users'));

// Returns how many rows each table has in the copy.
export async function backUp(live, file) {
  if (await stat(file).catch(() => null)) throw new Error(`${file} already exists. Nothing was overwritten.`);
  // Built and checked in memory first, so a backup that fails leaves no half-finished file behind.
  const copy = createClient({ url: ':memory:' });
  try {
    await setupDatabase(copy);
    const ours = new Set(await tableNames(copy));
    const tables = inOrder(await tableNames(live)).filter(table => !temporary.has(table));
    const unknown = tables.filter(table => !ours.has(table));
    if (unknown.length) throw new Error(`The live database has tables this version does not know: ${unknown.join(', ')}. Update your copy of the project first.`);
    // Read together in one request, so people studying meanwhile cannot leave the copy half-updated.
    const contents = await live.batch(tables.map(everything), 'read');
    const counts = {};
    for (const [index, table] of tables.entries()) counts[table] = await addRows(copy, table, contents[index]);
    await check(copy);
    await mkdir(dirname(resolve(file)), { recursive: true });
    await copy.execute(statement('VACUUM INTO ?', resolve(file)));
    const saved = openFile(file);
    try { await check(saved); } finally { saved.close(); }
    return counts;
  } finally {
    copy.close();
  }
}

async function check(client) {
  const result = (await client.execute('PRAGMA integrity_check')).rows[0][0];
  if (result !== 'ok') throw new Error(`The copy is damaged: ${result}`);
  if ((await client.execute('PRAGMA foreign_key_check')).rows.length) throw new Error('The copy has records that belong to nobody.');
}

// Only ever fills an empty database, so it cannot replace anyone's progress.
export async function restore(file, target) {
  if (!await stat(file).catch(() => null)) throw new Error(`There is no file called ${file}.`);
  const copy = openFile(file);
  try {
    await check(copy);
    await setupDatabase(target);
    for (const table of await tableNames(target)) {
      if (!temporary.has(table) && (await target.execute(`SELECT 1 FROM ${quoted(table)} LIMIT 1`)).rows.length) {
        throw new Error('This database already has data in it, so nothing was changed. Restore into a new, empty database.');
      }
    }
    const counts = {};
    for (const table of inOrder(await tableNames(copy))) if (!temporary.has(table)) counts[table] = await addRows(target, table, await copy.execute(everything(table)));
    return counts;
  } finally {
    copy.close();
  }
}

const summary = counts => `${counts.users} accounts and ${Object.values(counts).reduce((sum, count) => sum + count, 0)} records in all`;

async function main([command, file]) {
  let database;
  try {
    database = openDatabase(process.env);
    if (command === 'restore') {
      if (!file) throw new Error('Say which file: npm run restore -- backups/<file>');
      console.log(`Restored ${summary(await restore(file, database))}.`);
    } else {
      const target = file ?? `backups/python-practice-lab-${new Date().toISOString().slice(0, 19).replace(/[T:]/g, '-')}.sqlite3`;
      console.log('Copying the live database…');
      const counts = await backUp(database, target);
      console.log(`Done and checked: ${summary(counts)}.\nSaved to ${resolve(target)}\nIt holds private information about learners, so keep it somewhere safe and don't share it.`);
    }
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  } finally {
    database?.close();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main(process.argv.slice(2));
