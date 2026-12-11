// Signing up, signing in, profiles, passwords, and recovery.
import { statement } from './database.mjs';
import { daySeconds, epoch, json, notFound, RequestError, sessionCookie, sessionExpiry, utcDay } from './http.mjs';
import {
  accountKey, checkNewPassword, checkUsername, digest, forgetFailures, forgetOldCounts, limitAccount, limitAddress, passwordHash,
  passwordMatches, possiblePassword, randomToken, recordFailure, recoveryCode, recoveryDigest,
} from './security.mjs';

const ok = { ok: true };
const mismatch = () => new RequestError(401, 'Sign-in details did not match.');

// ---------- signing in ----------
// Replaces the browser's earlier session. `more` runs in the same round trip.
async function startSession({ db, session }, account, body, more = []) {
  const token = randomToken(32);
  const now = epoch();
  await db.batch([
    ...more,
    statement('DELETE FROM sessions WHERE expires <= ? OR token = ?', now, session),
    forgetOldCounts(),
    statement('INSERT INTO sessions(token,user_id,expires) VALUES (?,?,?)', await digest(token), account.id, sessionExpiry()),
    statement(`INSERT INTO learner_profiles(user_id,last_login,sign_ins) VALUES (?,?,1)
      ON CONFLICT(user_id) DO UPDATE SET last_login = excluded.last_login, sign_ins = learner_profiles.sign_ins + 1`, account.id, now),
    ...(account.admin ? [] : [statement("INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,'login',?)", account.id, now)]),
  ]);
  return json(body, 200, sessionCookie(token));
}

// Checks only that there is something to look up, never the sign-up rules, and gives every mismatch
// the same answer. The owner may use an email address.
export async function login(context) {
  const { db, data, request } = context;
  if (typeof data.username !== 'string' || !data.username.trim() || !possiblePassword(data.password)) {
    throw new RequestError(400, 'Enter your username and password.');
  }
  const username = data.username.trim();
  if (username.length > 254) throw mismatch();
  const key = await accountKey(username);
  const [account] = await Promise.all([
    username.includes('@')
      ? db.get(`SELECT users.id, password, admin FROM users JOIN account_details ON users.id = account_details.user_id
        WHERE email = ? AND admin = 1`, username.toLowerCase())
      : db.get('SELECT id, password, admin FROM users WHERE username = ?', username),
    limitAddress(db, request),
    limitAccount(db, key),
  ]);
  if (!await passwordMatches(account?.password, data.password)) {
    await recordFailure(db, key);
    throw mismatch();
  }
  return startSession(context, account, ok, [forgetFailures(key)]);
}

// Creates learner accounts only. The owner account is made with `npm run owner`, never over the web.
export async function signup(context) {
  const { db, data, request } = context;
  const username = checkUsername(typeof data.username === 'string' ? data.username.trim() : data.username);
  const password = checkNewPassword(data.password);
  await limitAddress(db, request);
  const code = recoveryCode();
  let created;
  try {
    [created] = await db.batch([
      statement('INSERT INTO users(username,password,admin) VALUES (?,?,0) RETURNING id, admin', username, await passwordHash(password)),
      statement("INSERT INTO account_events(user_id,kind,occurred_at) SELECT id, 'signup', ? FROM users WHERE username = ?", epoch(), username),
      statement("INSERT INTO account_recovery(user_id,kind,token) SELECT id, 'code', ? FROM users WHERE username = ?", await recoveryDigest(code), username),
    ]);
  } catch (error) {
    if (!String(error).includes('UNIQUE')) throw error;
    throw new RequestError(409, 'That username is already in use.');
  }
  return startSession(context, created.rows[0], { ...ok, recoveryCode: code });
}

// Always succeeds and clears the cookie, even when the session already expired.
export async function logout({ db, session }) {
  if (session) await db.run('DELETE FROM sessions WHERE token = ?', session);
  return json(ok, 200, sessionCookie(''));
}

// ---------- changing a password ----------
// Changes the password if `condition` still holds, so of two requests racing only the first succeeds.
// Other sessions and old recovery codes stop working, in case someone else learned them.
// Returns the new recovery code (empty for the owner, who has none), or null if nothing was changed.
async function replacePassword(db, user, password, { condition, args, keepSession = '' }) {
  const hash = await passwordHash(password);
  const code = user.admin ? '' : recoveryCode();
  const changed = 'EXISTS (SELECT 1 FROM users WHERE id = ? AND password = ?)';
  const [update] = await db.batch([
    statement(`UPDATE users SET password = ? WHERE id = ? AND ${condition}`, hash, user.id, ...args),
    statement(`DELETE FROM sessions WHERE user_id = ? AND token <> ? AND ${changed}`, user.id, keepSession, user.id, hash),
    statement(`DELETE FROM account_recovery WHERE user_id = ? AND ${changed}`, user.id, user.id, hash),
    ...(code ? [statement(`INSERT INTO account_recovery(user_id,kind,token) SELECT ?, 'code', ? WHERE ${changed}`,
      user.id, await recoveryDigest(code), user.id, hash)] : []),
  ]);
  return update.rowsAffected ? code : null;
}

// A stolen session must not be enough to change how an account is protected.
async function confirmPassword({ db, request, user }, password) {
  if (!possiblePassword(password)) throw new RequestError(400, 'Enter your current password.');
  const key = 'password:' + user.id;
  const [account] = await Promise.all([
    db.get('SELECT password FROM users WHERE id = ?', user.id), limitAddress(db, request), limitAccount(db, key),
  ]);
  if (!await passwordMatches(account?.password, password)) {
    await recordFailure(db, key);
    throw new RequestError(401, 'Your current password did not match.');
  }
  await db.batch([forgetFailures(key)]);
  return account.password;
}

export async function changePassword(context) {
  const { db, data, user, session } = context;
  const password = checkNewPassword(data.newPassword);
  if (password === data.currentPassword) throw new RequestError(400, 'Choose a new password that differs from your current one.');
  const current = await confirmPassword(context, data.currentPassword);
  const code = await replacePassword(db, user, password, { condition: 'password = ?', args: [current], keepSession: session });
  if (code === null) throw new RequestError(409, 'Your password changed in another request. Try again.');
  return json(code ? { ...ok, recoveryCode: code } : ok);
}

// ---------- recovery ----------
// `kind` is 'code' for a learner's own code, or 'reset' for a link made by the owner.
export async function saveRecovery(db, userId, kind, expires = 0) {
  const code = recoveryCode();
  await db.run(`INSERT INTO account_recovery(user_id,kind,token,expires) VALUES (?,?,?,?)
    ON CONFLICT(user_id,kind) DO UPDATE SET token = excluded.token, expires = excluded.expires`, userId, kind, await recoveryDigest(code), expires);
  return code;
}

export async function newRecoveryCode(context) {
  if (context.user.admin) throw notFound();
  await confirmPassword(context, context.data.currentPassword);
  return json({ ...ok, recoveryCode: await saveRecovery(context.db, context.user.id, 'code') });
}

// Sets a new password using a recovery code or a reset link. Either one works once.
export async function recover(context) {
  const { db, data, request } = context;
  const { username, code } = data;
  if (typeof username !== 'string' || !username.trim() || username.length > 254 || typeof code !== 'string' || !code.trim() || code.length > 100) {
    throw new RequestError(400, 'Enter your username and recovery code.');
  }
  const password = checkNewPassword(data.newPassword);
  await limitAddress(db, request);
  const name = username.trim();
  const used = await recoveryDigest(code);
  const account = await db.get(`SELECT users.id, users.admin FROM account_recovery r JOIN users ON users.id = r.user_id
    WHERE r.token = ? AND users.username = ? AND users.admin = 0 AND (r.expires = 0 OR r.expires > ?)`, used, name, epoch());
  if (!account) throw new RequestError(401, 'That username and code did not match, or the code was already used or has expired.');
  const nextCode = await replacePassword(db, account, password, {
    condition: 'EXISTS (SELECT 1 FROM account_recovery WHERE user_id = ? AND token = ?)', args: [account.id, used],
  });
  if (nextCode === null) throw new RequestError(409, 'That code was just used. Ask for a new one if it was not you.');
  return startSession(context, account, { ...ok, recoveryCode: nextCode }, [forgetFailures(await accountKey(name))]);
}

// ---------- deleting an account ----------
// Every table that holds something about a person. A test fails if a new one is missing here.
const personalTables = ['sessions', 'work', 'learner_profiles', 'learning_days', 'certificates', 'account_details',
  'account_events', 'quiz_results', 'account_recovery', 'exercise_failures', 'help_requests'];

// Erases a learner and everything about them, all at once. The owner account is never touched.
export async function eraseLearner(db, { id, username }) {
  const learner = '(SELECT id FROM users WHERE id = ? AND admin = 0)';
  const results = await db.batch([
    ...personalTables.map(table => statement(`DELETE FROM ${table} WHERE user_id = ${learner}`, id)),
    forgetFailures(await accountKey(username)), forgetFailures('password:' + id),
    statement('DELETE FROM users WHERE id = ? AND admin = 0', id),
  ]);
  if (!results.at(-1).rowsAffected) throw notFound('Learner not found.');
}

export async function deleteAccount(context) {
  if (context.user.admin) throw notFound();
  await confirmPassword(context, context.data.currentPassword);
  await eraseLearner(context.db, context.user);
  return json(ok, 200, sessionCookie(''));
}

// ---------- profile ----------
export async function readProfile(db, user) {
  // Sent together, so a distant database costs one wait instead of four.
  const [profile, details, recovery, days] = await Promise.all([
    db.get('SELECT display_name, birth_date FROM learner_profiles WHERE user_id = ?', user.id),
    db.get('SELECT email, avatar FROM account_details WHERE user_id = ?', user.id),
    db.get("SELECT 1 AS saved FROM account_recovery WHERE user_id = ? AND kind = 'code'", user.id),
    db.all('SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', user.id),
  ]);
  return {
    username: user.username, admin: Boolean(user.admin),
    displayName: profile?.display_name ?? '', birthDate: profile?.birth_date ?? '',
    avatar: details?.avatar ?? '', ownerEmail: user.admin ? details?.email ?? null : null,
    hasRecoveryCode: Boolean(recovery), ...streaks(days.map(row => row.day)),
  };
}

function streaks(days) {
  let lastDay = -Infinity;
  let streak = 0;
  let longestStreak = 0;
  for (const day of days) {
    const current = Date.parse(day) / (daySeconds * 1000);
    streak = current === lastDay + 1 ? streak + 1 : 1;
    longestStreak = Math.max(longestStreak, streak);
    lastDay = current;
  }
  // Today is not over, so a streak that reached yesterday still counts.
  const currentStreak = lastDay >= Math.floor(epoch() / daySeconds) - 1 ? streak : 0;
  return { currentStreak, longestStreak };
}

function checkDisplayName(name) {
  if (typeof name !== 'string' || name.trim().length > 80 || /[\x00-\x1f\x7f]/.test(name)) {
    throw new RequestError(400, 'Enter a display name with up to 80 characters.');
  }
  return name.trim();
}

function checkBirthDate(value) {
  if (value === '') return value;
  const date = typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value) ? new Date(value) : null;
  if (!date || !Number.isFinite(date.getTime()) || value.startsWith('0000') || date.toISOString().slice(0, 10) !== value || value > utcDay(epoch())) {
    throw new RequestError(400, 'Enter a valid birth date that is today or earlier.');
  }
  return value;
}

function checkEmail(value) {
  if (value === '') return null;
  if (typeof value !== 'string' || value.length > 254 || !/^[A-Z0-9._%+-]+@[A-Z0-9-]+(?:\.[A-Z0-9-]+)+$/i.test(value)) {
    throw new RequestError(400, 'Enter a valid email address.');
  }
  return value.toLowerCase();
}

export async function saveProfile({ db, data, user }) {
  const updates = [statement(`INSERT INTO learner_profiles(user_id,display_name,birth_date) VALUES (?,?,?)
    ON CONFLICT(user_id) DO UPDATE SET display_name = excluded.display_name, birth_date = excluded.birth_date`,
  user.id, checkDisplayName(data.displayName), checkBirthDate(data.birthDate ?? ''))];
  if (user.admin && Object.hasOwn(data, 'ownerEmail')) {
    updates.push(statement('INSERT INTO account_details(user_id,email) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET email = excluded.email',
      user.id, checkEmail(data.ownerEmail)));
  }
  await db.batch(updates);
  return json(ok);
}

// Pictures arrive as small JPEG data URLs made by the browser. An empty value removes the picture.
function checkAvatar(value) {
  const prefix = 'data:image/jpeg;base64,';
  if (value === '') return value;
  if (typeof value === 'string' && value.length <= 120000 && value.startsWith(prefix)) {
    try {
      const picture = atob(value.slice(prefix.length));
      if (picture.startsWith('\xff\xd8\xff') && picture.endsWith('\xff\xd9')) return value;
    } catch { /* not base64 */ }
  }
  throw new RequestError(400, 'Choose a valid profile picture.');
}

export async function saveAvatar({ db, data, user }) {
  await db.run('INSERT INTO account_details(user_id,avatar) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET avatar = excluded.avatar',
    user.id, checkAvatar(data.avatar));
  return json(ok);
}
