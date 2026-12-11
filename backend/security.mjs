// Passwords, sessions, recovery codes, and limits on guessing.
import { statement } from './database.mjs';
import { epoch, RequestError, sessionToken } from './http.mjs';

const encoder = new TextEncoder();
const maxPassword = 128;

const hex = bytes => Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, '0')).join('');
export const randomToken = size => hex(crypto.getRandomValues(new Uint8Array(size)));
export const digest = async value => hex(await crypto.subtle.digest('SHA-256', encoder.encode(value)));

// ---------- passwords ----------
export async function passwordHash(password, salt = randomToken(16)) {
  const key = await crypto.subtle.importKey('raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-512', salt: encoder.encode(salt), iterations: 100000 }, key, 256);
  return `${salt}:${hex(bits)}`;
}

// Does the same work when there is no account, so the response time does not reveal that.
export async function passwordMatches(stored, password) {
  const candidate = await passwordHash(password, stored?.split(':')[0] || '0'.repeat(32));
  if (!stored || stored.length !== candidate.length) return false;
  let difference = 0;
  for (let index = 0; index < stored.length; index++) difference |= stored.charCodeAt(index) ^ candidate.charCodeAt(index);
  return difference === 0;
}

export const possiblePassword = password => typeof password === 'string' && password !== '' && password.length <= maxPassword;

export function checkNewPassword(password) {
  if (typeof password !== 'string' || password.length < 10 || password.length > maxPassword) {
    throw new RequestError(400, `Use a password with 10–${maxPassword} characters.`);
  }
  if (!password.trim()) throw new RequestError(400, 'Use a password that is not only spaces.');
  return password;
}

export function checkUsername(username) {
  if (typeof username !== 'string' || !/^[a-zA-Z0-9_.-]{3,30}$/.test(username)) {
    throw new RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.');
  }
  return username;
}

// ---------- recovery codes ----------
// A code carries 100 random bits, so a plain SHA-256 digest is enough to store it safely.
// The alphabet leaves out letters that are easily mistaken for digits.
const recoveryAlphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

export function recoveryCode() {
  const characters = Array.from(crypto.getRandomValues(new Uint8Array(20)), byte => recoveryAlphabet[byte % 32]).join('');
  return characters.match(/.{4}/g).join('-');
}

export const recoveryDigest = code => digest(code.toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/O/g, '0').replace(/[IL]/g, '1'));

// ---------- sessions ----------
// The database keeps only a digest of each session, so reading it does not let anyone sign in.
export async function sessionDigest(request) {
  const token = sessionToken(request);
  return token ? digest(token) : '';
}

export const findUser = (db, session) => session
  ? db.get('SELECT users.id, username, admin FROM sessions JOIN users ON users.id = sessions.user_id WHERE token = ? AND expires > ?', session, epoch())
  : null;

// ---------- limits ----------
const addressLimit = { seconds: 600, attempts: 35, message: 'Too many sign-in attempts. Try again in ten minutes.' };
const accountLimit = { seconds: 900, attempts: 8, message: 'Too many failed sign-in attempts for this account. Try again in 15 minutes.' };
const period = limit => Math.floor(epoch() / limit.seconds);

const countAttempt = (db, key, limit) => db.get(`INSERT INTO attempt_windows VALUES (?,?,1) ON CONFLICT(client) DO UPDATE SET
  attempts = CASE WHEN period = excluded.period THEN attempts + 1 ELSE 1 END, period = excluded.period RETURNING attempts`, key, period(limit));

// Every attempt counts against the visitor's address.
export async function limitAddress(db, request) {
  const address = request.headers.get('X-Forwarded-For')?.split(',')[0].trim() || 'unknown';
  const { attempts } = await countAttempt(db, await digest(address), addressLimit);
  if (attempts > addressLimit.attempts) throw new RequestError(429, addressLimit.message);
}

// Error reports are limited separately, so a broken page cannot use up someone's sign-in attempts.
const reportLimit = { seconds: addressLimit.seconds, attempts: 20 };
export async function mayReport(db, request) {
  const address = request.headers.get('X-Forwarded-For')?.split(',')[0].trim() || 'unknown';
  const { attempts } = await countAttempt(db, 'report:' + await digest(address), reportLimit);
  return attempts <= reportLimit.attempts;
}

// Wrong passwords also count per account, so one account cannot be guessed at from many addresses.
export const accountKey = async username => 'account:' + await digest(username.toLowerCase());
export const recordFailure = (db, key) => countAttempt(db, key, accountLimit);
export const forgetFailures = key => statement('DELETE FROM attempt_windows WHERE client = ?', key);

// Counts whose time is over are useless, so nothing about a visitor's address is kept longer than needed.
export const forgetOldCounts = () => statement(`DELETE FROM attempt_windows WHERE period < CASE
  WHEN client LIKE 'account:%' OR client LIKE 'password:%' THEN ? ELSE ? END`, period(accountLimit), period(addressLimit));

export async function limitAccount(db, key) {
  const row = await db.get('SELECT period, attempts FROM attempt_windows WHERE client = ?', key);
  if (row && row.period === period(accountLimit) && row.attempts >= accountLimit.attempts) throw new RequestError(429, accountLimit.message);
}
