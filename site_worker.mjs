const sessionAge = 30 * 24 * 60 * 60;
const encoder = new TextEncoder();
const baseHeaders = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer' };
const runnerPolicy = "default-src 'none'; script-src 'self' https://cdn.jsdelivr.net 'wasm-unsafe-eval'; worker-src blob:; connect-src https://cdn.jsdelivr.net; base-uri 'none'";

class RequestError extends Error {
  constructor(status, message, code) { super(message); this.status = status; this.code = code; }
}

const maxPassword = 128;
const accountFailureLimit = 8;
const signInRequired = () => new RequestError(401, 'Sign in first.', 'signin_required');

const hex = value => Array.from(new Uint8Array(value), byte => byte.toString(16).padStart(2, '0')).join('');
const token = size => hex(crypto.getRandomValues(new Uint8Array(size)));
const digest = async value => hex(await crypto.subtle.digest('SHA-256', encoder.encode(value)));
const epoch = () => Math.floor(Date.now() / 1000);
const daySeconds = 24 * 60 * 60;
const utcDay = seconds => new Date(seconds * 1000).toISOString().slice(0, 10);
const query = (db, sql, ...args) => db.prepare(sql).bind(...args);
const json = (body, status = 200, extra = {}) => Response.json(body, { status, headers: { ...baseHeaders, ...extra } });

// For content that is the same for everyone. Browsers check for a new version each time (a small
// request when nothing changed), and the hosting network keeps a copy until the next deployment.
async function publicJson(request, body) {
  const tag = (await digest(body)).slice(0, 32);
  const headers = { ...baseHeaders, 'Content-Type': 'application/json', ETag: `"${tag}"`,
    'Cache-Control': 'public, max-age=0, s-maxage=31536000, must-revalidate' };
  if (request.headers.get('If-None-Match')?.includes(tag)) return new Response(null, { status: 304, headers });
  return new Response(body, { headers });
}

function matches(known, candidate) {
  if (known.length !== candidate.length) return false;
  let difference = 0;
  for (let index = 0; index < known.length; index++) difference |= known.charCodeAt(index) ^ candidate.charCodeAt(index);
  return difference === 0;
}

export async function passwordHash(password, salt = token(16)) {
  const key = await crypto.subtle.importKey('raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-512', salt: encoder.encode(salt), iterations: 100000 }, key, 256);
  return `${salt}:${hex(bits)}`;
}

// Recovery codes carry 100 random bits, so a plain SHA-256 digest is enough to store them
// safely. The alphabet leaves out letters that are easily mistaken for digits.
const recoveryAlphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
const resetLinkSeconds = daySeconds;
const helpRequestsPerDay = 20;

function recoveryCode() {
  const characters = Array.from(crypto.getRandomValues(new Uint8Array(20)), byte => recoveryAlphabet[byte % 32]).join('');
  return characters.match(/.{4}/g).join('-');
}

function recoveryDigest(code) {
  return digest(code.toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/O/g, '0').replace(/[IL]/g, '1'));
}

const saveRecovery = async (db, userId, kind, code, expires = 0) => query(db, `INSERT INTO account_recovery(user_id,kind,token,expires) VALUES (?,?,?,?)
  ON CONFLICT(user_id,kind) DO UPDATE SET token = excluded.token, expires = excluded.expires`, userId, kind, await recoveryDigest(code), expires);

function ownerEmail(value) {
  if (typeof value !== 'string' || value.length > 254 || !/^[A-Z0-9._%+-]+@[A-Z0-9-]+(?:\.[A-Z0-9-]+)+$/i.test(value)) {
    throw new RequestError(400, 'Enter a valid email address.');
  }
  return value.toLowerCase();
}

function newPassword(password) {
  if (typeof password !== 'string' || password.length < 10 || password.length > maxPassword) {
    throw new RequestError(400, `Use a password with 10–${maxPassword} characters.`);
  }
  if (!password.trim()) throw new RequestError(400, 'Use a password that is not only spaces.');
  return password;
}

// Validates a new account. Sign-in uses loginFields(), which never applies the sign-up policy.
function credentials(data) {
  const username = typeof data.username === 'string' ? data.username.trim() : data.username;
  if (typeof username !== 'string' || !/^[a-zA-Z0-9_.-]{3,30}$/.test(username)) {
    throw new RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.');
  }
  return { username, password: newPassword(data.password) };
}

function loginFields(data) {
  const { username, password } = data;
  if (typeof username !== 'string' || typeof password !== 'string' || !username.trim() || !password || password.length > maxPassword) {
    throw new RequestError(400, 'Enter your username and password.');
  }
  const name = username.trim();
  if (name.length > 254) throw new RequestError(401, 'Sign-in details did not match.');
  return { username: name.includes('@') ? name.toLowerCase() : name, password };
}

function avatarField(value) {
  if (value === '') return value;
  const prefix = 'data:image/jpeg;base64,';
  if (typeof value === 'string' && value.length <= 120000 && value.startsWith(prefix)) {
    const encoded = value.slice(prefix.length);
    if (/^[A-Za-z0-9+/]+={0,2}$/.test(encoded) && encoded.length % 4 === 0) {
      try {
        const image = atob(encoded);
        if (image.startsWith('\xff\xd8\xff') && image.endsWith('\xff\xd9')) return value;
      } catch {}
    }
  }
  throw new RequestError(400, 'Choose a valid profile picture.');
}

function sessionCookie(value) {
  return { 'Set-Cookie': `pythonlab=${value}; Path=/; Max-Age=${value ? sessionAge : 0}; HttpOnly; Secure; SameSite=Strict` };
}

async function authBudget(db, request, addressHeader) {
  const period = Math.floor(epoch() / 600);
  const address = request.headers.get(addressHeader)?.split(',')[0].trim() || 'unknown';
  const client = await digest(address);
  const result = await query(db, `INSERT INTO attempt_windows VALUES (?,?,1) ON CONFLICT(client) DO UPDATE SET
    attempts = CASE WHEN period = excluded.period THEN attempts + 1 ELSE 1 END, period = excluded.period RETURNING attempts`, client, period).first();
  if (result.attempts > 35) throw new RequestError(429, 'Too many sign-in attempts. Try again in ten minutes.');
}

// Failed passwords are also counted per account, so one account cannot be guessed at
// from many addresses. Rows share attempt_windows with the per-address budget.
const failureKey = async name => 'account:' + await digest(name.toLowerCase());

async function accountBudget(db, key) {
  const row = await query(db, 'SELECT period, attempts FROM attempt_windows WHERE client = ?', key).first();
  if (row && Number(row.period) === Math.floor(epoch() / 900) && Number(row.attempts) >= accountFailureLimit) {
    throw new RequestError(429, 'Too many failed sign-in attempts for this account. Try again in 15 minutes.');
  }
}

function recordFailure(db, key) {
  return query(db, `INSERT INTO attempt_windows VALUES (?,?,1) ON CONFLICT(client) DO UPDATE SET
    attempts = CASE WHEN period = excluded.period THEN attempts + 1 ELSE 1 END, period = excluded.period`,
  key, Math.floor(epoch() / 900)).run();
}

async function readObject(request) {
  const url = new URL(request.url);
  const origin = request.headers.get('Origin');
  const fetchSite = request.headers.get('Sec-Fetch-Site');
  if ((origin && origin !== url.origin) || fetchSite === 'cross-site' || fetchSite === 'same-site') {
    throw new RequestError(403, 'Open this page directly before trying again.');
  }
  if (!request.headers.get('Content-Type')?.toLowerCase().startsWith('application/json')) throw new RequestError(415, 'Send JSON.');
  if (Number(request.headers.get('Content-Length')) > 512000) throw new RequestError(400, 'The request is too large.');
  let body;
  try {
    const text = await request.text();
    if (text.length > 512000) throw new Error('too large');
    body = JSON.parse(text);
  } catch { throw new RequestError(400, 'Send a valid JSON object.'); }
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new RequestError(400, 'Send a JSON object.');
  return body;
}

async function lookupSession(db, request) {
  const value = request.headers.get('Cookie')?.match(/(?:^|;\s*)pythonlab=([a-f0-9]{64})(?:;|$)/)?.[1];
  if (!value) return {};
  const session = await digest(value);
  const user = await query(db, `SELECT users.id,username,admin FROM sessions JOIN users ON users.id = sessions.user_id
    WHERE token = ? AND expires > ?`, session, epoch()).first();
  return { session, user };
}

function requireUser(user, admin = false) {
  if (!user) throw signInRequired();
  // Learners get the same answer as for any address that does not exist.
  if (admin && !user.admin) throw new RequestError(404, 'Page not found.');
}

async function startSession(db, account, session) {
  const value = token(32);
  const now = epoch();
  const statements = [
    query(db, 'DELETE FROM sessions WHERE expires <= ? OR token = ?', now, session || ''),
    query(db, 'INSERT INTO sessions VALUES (?,?,?)', await digest(value), account.id, now + sessionAge),
    query(db, `INSERT INTO learner_profiles(user_id,last_login,sign_ins) VALUES (?,?,1)
      ON CONFLICT(user_id) DO UPDATE SET last_login = excluded.last_login, sign_ins = learner_profiles.sign_ins + 1`, account.id, now),
  ];
  if (!account.admin) {
    statements.push(query(db, "INSERT INTO account_events(user_id, kind, occurred_at) VALUES (?,'login',?)", account.id, now));
  }
  await db.batch(statements);
  return sessionCookie(value);
}

async function login(data, request, db, session, addressHeader) {
  const { username, password } = loginFields(data);
  await authBudget(db, request, addressHeader);
  const accountKey = await failureKey(username);
  await accountBudget(db, accountKey);
  const account = username.includes('@')
    ? await query(db, 'SELECT users.id,password,admin FROM users JOIN account_details ON users.id = account_details.user_id WHERE email = ? AND users.admin = 1', username).first()
    : await query(db, 'SELECT id,password,admin FROM users WHERE username = ?', username).first();
  const candidate = await passwordHash(password, account?.password.split(':')[0] || '0'.repeat(32));
  if (!account || !matches(account.password, candidate)) {
    await recordFailure(db, accountKey);
    throw new RequestError(401, 'Sign-in details did not match.');
  }
  await query(db, 'DELETE FROM attempt_windows WHERE client = ?', accountKey).run();
  return json({ ok: true }, 200, await startSession(db, account, session));
}

// Creates learner accounts only. The owner account is made with `npm run owner`, never over the web.
async function signup(data, request, db, session, addressHeader) {
  const { username, password } = credentials(data);
  await authBudget(db, request, addressHeader);
  const code = recoveryCode();
  try {
    await db.batch([
      query(db, 'INSERT INTO users (username,password,admin) VALUES (?,?,0)', username, await passwordHash(password)),
      query(db, "INSERT INTO account_events(user_id, kind, occurred_at) SELECT id, 'signup', ? FROM users WHERE username = ?", epoch(), username),
      query(db, "INSERT INTO account_recovery(user_id,kind,token) SELECT id, 'code', ? FROM users WHERE username = ?", await recoveryDigest(code), username),
    ]);
  } catch (error) {
    if (!String(error).includes('UNIQUE')) throw error;
    throw new RequestError(409, 'That username is already in use.');
  }
  const account = await query(db, 'SELECT id,admin FROM users WHERE username = ?', username).first();
  return json({ ok: true, recoveryCode: code }, 200, await startSession(db, account, session));
}

// Sets a new password using a learner's recovery code or a reset link from the owner.
// Either one works once: success replaces the code and signs the account out everywhere else.
async function recover(data, request, db, session, addressHeader) {
  const { username, code } = data;
  if (typeof username !== 'string' || !username.trim() || username.length > 254 || typeof code !== 'string' || !code.trim() || code.length > 100) {
    throw new RequestError(400, 'Enter your username and recovery code.');
  }
  const password = newPassword(data.newPassword);
  await authBudget(db, request, addressHeader);
  const name = username.trim();
  const used = await recoveryDigest(code);
  const account = await query(db, `SELECT users.id, users.admin FROM account_recovery r JOIN users ON users.id = r.user_id
    WHERE r.token = ? AND users.username = ? AND users.admin = 0 AND (r.expires = 0 OR r.expires > ?)`, used, name, epoch()).first();
  if (!account) throw new RequestError(401, 'That username and code did not match, or the code was already used or has expired.');
  const replacement = await passwordHash(password);
  const nextCode = recoveryCode();
  const changed = 'EXISTS (SELECT 1 FROM users WHERE id = ? AND password = ?)';
  // If two requests race with one code, only the first changes the password; the rest do nothing.
  await db.batch([
    query(db, 'UPDATE users SET password = ? WHERE id = ? AND EXISTS (SELECT 1 FROM account_recovery WHERE user_id = ? AND token = ?)',
      replacement, account.id, account.id, used),
    query(db, `DELETE FROM sessions WHERE user_id = ? AND ${changed}`, account.id, account.id, replacement),
    query(db, `DELETE FROM account_recovery WHERE user_id = ? AND ${changed}`, account.id, account.id, replacement),
    query(db, `INSERT INTO account_recovery(user_id,kind,token) SELECT ?, 'code', ? WHERE ${changed}`,
      account.id, await recoveryDigest(nextCode), account.id, replacement),
    query(db, 'DELETE FROM attempt_windows WHERE client = ?', await failureKey(name)),
  ]);
  if (await query(db, 'SELECT password FROM users WHERE id = ?', account.id).first('password') !== replacement) {
    throw new RequestError(409, 'That code was just used. Ask for a new one if it was not you.');
  }
  return json({ ok: true, recoveryCode: nextCode }, 200, await startSession(db, account, session));
}

// A stolen session must not be enough to change how an account is protected.
async function confirmPassword(db, request, addressHeader, user, password) {
  if (typeof password !== 'string' || !password || password.length > maxPassword) {
    throw new RequestError(400, 'Enter your current password.');
  }
  await authBudget(db, request, addressHeader);
  const passwordKey = 'password:' + user.id;
  await accountBudget(db, passwordKey);
  const existing = await query(db, 'SELECT password FROM users WHERE id = ?', user.id).first('password');
  if (!existing || !matches(existing, await passwordHash(password, existing.split(':')[0]))) {
    await recordFailure(db, passwordKey);
    throw new RequestError(401, 'Your current password did not match.');
  }
  await query(db, 'DELETE FROM attempt_windows WHERE client = ?', passwordKey).run();
  return existing;
}

function prepareWork(db, user, path, record, activities, freeActivities) {
  const activity = record?.activity;
  const kind = activities.get(activity);
  if (!kind) throw new RequestError(400, 'Unknown activity.');
  if (path === '/api/import' && !freeActivities.has(activity)) {
    throw new RequestError(403, 'Only progress from the free chapters can be imported.');
  }
  const draft = record.draft ?? null;
  const status = record.status ?? '';
  if (draft !== null && (typeof draft !== 'string' || draft.length > 24000)) throw new RequestError(400, 'Drafts can contain up to 24,000 characters.');
  if (status !== '' && (kind === 'state' || status !== (kind === 'python' ? 'passed' : 'recorded'))) throw new RequestError(400, 'Invalid completion status.');
  if (status === 'recorded' && !draft?.trim()) throw new RequestError(400, 'Record verification before marking this activity complete.');
  if (path === '/api/import') return query(db, `INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)`, user.id, activity, draft, status);
  return query(db, `INSERT INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)
    ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
    status = COALESCE(NULLIF(excluded.status,''),work.status)`, user.id, activity, draft, status, draft);
}

async function profileFor(db, user) {
  // Sent together, so a distant database costs one wait instead of four.
  const [profile, details, recovery, { results }] = await Promise.all([
    query(db, 'SELECT display_name, birth_date FROM learner_profiles WHERE user_id = ?', user.id).first(),
    query(db, 'SELECT email,avatar FROM account_details WHERE user_id = ?', user.id).first(),
    query(db, "SELECT 1 AS saved FROM account_recovery WHERE user_id = ? AND kind = 'code'", user.id).first(),
    query(db, 'SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', user.id).all(),
  ]);
  let lastDay = -Infinity;
  let streak = 0;
  let longestStreak = 0;
  for (const { day } of results) {
    const current = Date.parse(day) / 86400000;
    streak = current === lastDay + 1 ? streak + 1 : 1;
    longestStreak = Math.max(longestStreak, streak);
    lastDay = current;
  }
  const currentStreak = lastDay >= Math.floor(epoch() / daySeconds) - 1 ? streak : 0;
  return {
    username: user.username, admin: user.admin,
    displayName: profile?.display_name || '', birthDate: profile?.birth_date || '',
    avatar: details?.avatar || '', ownerEmail: user.admin ? details?.email ?? null : null,
    hasRecoveryCode: Boolean(recovery), currentStreak, longestStreak,
  };
}

function profileFields(data) {
  if (typeof data.displayName !== 'string' || data.displayName.trim().length > 80 || /[\x00-\x1f\x7f]/.test(data.displayName)) {
    throw new RequestError(400, 'Enter a display name with up to 80 characters.');
  }
  const birthDate = data.birthDate ?? '';
  if (birthDate !== '') {
    const date = typeof birthDate === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(birthDate) ? new Date(birthDate) : null;
    if (!date || !Number.isFinite(date.getTime()) || birthDate.startsWith('0000') ||
        date.toISOString().slice(0, 10) !== birthDate || birthDate > utcDay(epoch())) {
      throw new RequestError(400, 'Enter a valid birth date that is today or earlier.');
    }
  }
  return { displayName: data.displayName.trim(), birthDate };
}

async function ownerMetrics(db, plan, activities) {
  const now = epoch();
  const trendStart = (Math.floor(now / daySeconds) - 13) * daySeconds;
  // Sent together, so a distant database costs one wait instead of two.
  const accounts = query(db, `SELECT users.id, users.username,
      COALESCE(p.display_name, '') AS displayName, COALESCE(p.last_login, 0) AS lastLogin,
      COALESCE(p.sign_ins, 0) AS signIns,
      EXISTS (SELECT 1 FROM sessions s WHERE s.user_id = users.id AND s.expires > ?) AS signedIn,
      (COALESCE(p.last_login, 0) >= ? OR EXISTS (
        SELECT 1 FROM learning_days d WHERE d.user_id = users.id AND d.day >= ?
      )) AS active,
      (SELECT MIN(occurred_at) FROM account_events WHERE user_id = users.id AND kind = 'signup') AS createdAt,
      (SELECT MAX(day) FROM learning_days WHERE user_id = users.id) AS lastStudyDay,
      EXISTS (SELECT 1 FROM account_details WHERE user_id = users.id AND avatar <> '') AS hasAvatar,
      (SELECT issued_at FROM certificates WHERE user_id = users.id) AS certificateIssuedAt
    FROM users LEFT JOIN learner_profiles p ON p.user_id = users.id
    WHERE users.admin = 0 ORDER BY lastLogin DESC, users.username`,
  now, now - 7 * daySeconds, utcDay(now - 6 * daySeconds)).all();
  const completions = new Map();
  const [{ results }, { results: work }, { results: events }, { results: study }, { results: struggles }, { results: helpRequests }] = await Promise.all([
    accounts,
    query(db, `SELECT work.user_id, work.activity, work.status FROM work
      JOIN users ON users.id = work.user_id WHERE users.admin = 0 AND work.status IN ('passed','recorded')`).all(),
    query(db, `SELECT date(occurred_at, 'unixepoch') AS date, kind, COUNT(*) AS total
      FROM account_events e JOIN users ON users.id = e.user_id
      WHERE users.admin = 0 AND occurred_at >= ? AND occurred_at < ? GROUP BY date, kind`,
    trendStart, trendStart + 14 * daySeconds).all(),
    query(db, `SELECT day AS date, COUNT(*) AS total FROM learning_days
      JOIN users ON users.id = learning_days.user_id
      WHERE users.admin = 0 AND day BETWEEN ? AND ? GROUP BY day`, utcDay(trendStart), utcDay(now)).all(),
    query(db, `SELECT f.activity, COUNT(*) AS learners, SUM(f.failures) AS failures,
      SUM(CASE WHEN w.status IN ('passed','recorded') THEN 0 ELSE 1 END) AS unsolved
    FROM exercise_failures f JOIN users ON users.id = f.user_id
    LEFT JOIN work w ON w.user_id = f.user_id AND w.activity = f.activity
    WHERE users.admin = 0 GROUP BY f.activity ORDER BY unsolved DESC, learners DESC, failures DESC LIMIT 15`).all(),
    query(db, `SELECT h.id, users.username, h.activity, h.message, h.code, h.created_at AS createdAt
    FROM help_requests h JOIN users ON users.id = h.user_id
    WHERE h.resolved = 0 AND users.admin = 0 ORDER BY h.created_at DESC, h.id DESC LIMIT 50`).all(),
  ]);
  for (const { user_id, activity, status } of work) {
    const kind = activities.get(activity);
    if (!kind || status !== (kind === 'python' ? 'passed' : 'recorded')) continue;
    if (!completions.has(user_id)) completions.set(user_id, new Set());
    completions.get(user_id).add(activity);
  }
  const trend = Array.from({ length: 14 }, (_, index) => ({
    date: utcDay(trendStart + index * daySeconds), signIns: 0, newLearners: 0, completions: 0, activeLearners: 0,
  }));
  const byDate = new Map(trend.map(entry => [entry.date, entry]));
  const eventFields = { login: 'signIns', signup: 'newLearners', completion: 'completions' };
  for (const { date, kind, total } of events) byDate.get(date)[eventFields[kind]] = total;
  for (const { date, total } of study) byDate.get(date).activeLearners = total;

  const lessons = plan.lessons.map(({ day }) => ({ day, started: 0, completed: 0 }));
  const { finalProject } = plan;
  const learners = results.map(({ id, signedIn, active, hasAvatar, ...learner }) => {
    const completed = completions.get(id) ?? new Set();
    const completedDayNumbers = [];
    const startedDayNumbers = [];
    for (const [index, { required }] of plan.lessons.entries()) {
      const lesson = lessons[index];
      if (required.some(activity => completed.has(activity))) {
        startedDayNumbers.push(lesson.day);
        lesson.started += 1;
      }
      if (required.every(activity => completed.has(activity))) {
        completedDayNumbers.push(lesson.day);
        lesson.completed += 1;
      }
    }
    return {
      ...learner, signedIn: Boolean(signedIn), active: Boolean(active), hasAvatar: Boolean(hasAvatar),
      completedActivities: completed.size,
      completedDays: completedDayNumbers.length, completedDayNumbers, startedDayNumbers,
      finalProjectComplete: completed.has(finalProject), certified: learner.certificateIssuedAt !== null,
    };
  });
  return {
    totalAccounts: learners.length,
    signedInAccounts: results.filter(learner => learner.signedIn).length,
    activeThisWeek: results.filter(learner => learner.active).length,
    totalSignIns: learners.reduce((total, learner) => total + learner.signIns, 0),
    certificatesIssued: learners.filter(learner => learner.certified).length,
    learners, trend, lessons, struggles, helpRequests,
  };
}

async function certificateStatus(db, user, plan) {
  const certificate = await query(db, 'SELECT code, display_name AS displayName, issued_at AS issuedAt FROM certificates WHERE user_id = ?', user.id).first();
  if (certificate) return { eligible: true, certificate };
  const { results } = await query(db, "SELECT activity FROM work WHERE user_id = ? AND status IN ('passed','recorded')", user.id).all();
  const completed = new Set(results.map(row => row.activity));
  const eligible = plan.certificate.length > 0 && plan.certificate.every(activity => completed.has(activity));
  return { eligible, certificate: null };
}

async function workFor(db, user) {
  const { results } = await query(db, 'SELECT activity,draft,status FROM work WHERE user_id = ?', user.id).all();
  return Object.fromEntries(results.map(record => [record.activity, record]));
}

async function getApi(path, db, user, plan, activities, params) {
  if (path === '/api/me') {
    if (!user) return json({ user: null });
    const [profile, work] = await Promise.all([profileFor(db, user), workFor(db, user)]);
    return json({ user: profile, work });
  }
  if (path === '/api/work') {
    requireUser(user);
    return json(await workFor(db, user));
  }
  if (path === '/api/owner') {
    requireUser(user, true);
    return json(await ownerMetrics(db, plan, activities));
  }
  if (path === '/api/owner-picture') {
    requireUser(user, true);
    const names = params.getAll('username');
    const avatar = names.length === 1 ? await query(db, `SELECT avatar FROM account_details
      JOIN users ON users.id = account_details.user_id WHERE username = ? AND users.admin = 0 AND avatar <> ''`,
    names[0]).first('avatar') : null;
    if (!avatar) throw new RequestError(404, 'Profile picture not found.');
    return new Response(Uint8Array.from(atob(avatar.split(',')[1]), character => character.charCodeAt(0)), {
      headers: { ...baseHeaders, 'Content-Type': 'image/jpeg', 'Cross-Origin-Resource-Policy': 'same-origin' },
    });
  }
  if (path === '/api/certificate') {
    requireUser(user);
    return json(await certificateStatus(db, user, plan));
  }
  throw new RequestError(404, 'Page not found.');
}

async function postApi(path, request, env, user, session, activities, plan, addressHeader) {
  if (!['/api/login', '/api/signup', '/api/recover', '/api/logout', '/api/profile', '/api/avatar', '/api/password',
    '/api/recovery-code', '/api/owner-reset', '/api/owner-resolve', '/api/attempt', '/api/help', '/api/certificate', '/api/save', '/api/import'].includes(path)) {
    throw new RequestError(404, 'Page not found.');
  }
  const db = env.DB;
  const data = await readObject(request);
  const signIn = { '/api/login': login, '/api/signup': signup, '/api/recover': recover }[path];
  if (signIn) return signIn(data, request, db, session, addressHeader);
  if (path === '/api/logout') {
    // Always succeeds and clears the cookie, even when the session already expired.
    if (session) await query(db, 'DELETE FROM sessions WHERE token = ?', session).run();
    return json({ ok: true }, 200, sessionCookie(''));
  }
  requireUser(user);
  if (path === '/api/profile') {
    const { displayName, birthDate } = profileFields(data);
    const updates = [query(db, `INSERT INTO learner_profiles(user_id,display_name,birth_date) VALUES (?,?,?)
      ON CONFLICT(user_id) DO UPDATE SET display_name=excluded.display_name,birth_date=excluded.birth_date`,
    user.id, displayName, birthDate)];
    if (user.admin && Object.hasOwn(data, 'ownerEmail')) {
      const email = data.ownerEmail === '' ? null : ownerEmail(data.ownerEmail);
      updates.push(query(db, 'INSERT INTO account_details(user_id,email) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET email=excluded.email', user.id, email));
    }
    await db.batch(updates);
    return json({ ok: true });
  }
  if (path === '/api/avatar') {
    await query(db, 'INSERT INTO account_details(user_id,avatar) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET avatar=excluded.avatar',
      user.id, avatarField(data.avatar)).run();
    return json({ ok: true });
  }
  if (path === '/api/password') {
    newPassword(data.newPassword);
    if (data.newPassword === data.currentPassword) {
      throw new RequestError(400, 'Choose a new password that differs from your current one.');
    }
    const existing = await confirmPassword(db, request, addressHeader, user, data.currentPassword);
    const replacement = await passwordHash(data.newPassword);
    const changed = 'EXISTS (SELECT 1 FROM users WHERE id = ? AND password = ?)';
    // The old recovery code stops working too, in case someone else learned the old password.
    const code = user.admin ? null : recoveryCode();
    await db.batch([
      query(db, 'UPDATE users SET password = ? WHERE id = ? AND password = ?', replacement, user.id, existing),
      query(db, `DELETE FROM sessions WHERE user_id = ? AND token <> ? AND ${changed}`, user.id, session, user.id, replacement),
      query(db, `DELETE FROM account_recovery WHERE user_id = ? AND ${changed}`, user.id, user.id, replacement),
      ...(code ? [query(db, `INSERT INTO account_recovery(user_id,kind,token) SELECT ?, 'code', ? WHERE ${changed}`,
        user.id, await recoveryDigest(code), user.id, replacement)] : []),
    ]);
    if (await query(db, 'SELECT password FROM users WHERE id = ?', user.id).first('password') !== replacement) {
      throw new RequestError(409, 'Your password changed in another request. Try again.');
    }
    return json(code ? { ok: true, recoveryCode: code } : { ok: true });
  }
  if (path === '/api/recovery-code') {
    if (user.admin) throw new RequestError(404, 'Page not found.');
    await confirmPassword(db, request, addressHeader, user, data.currentPassword);
    const code = recoveryCode();
    await (await saveRecovery(db, user.id, 'code', code)).run();
    return json({ ok: true, recoveryCode: code });
  }
  if (path === '/api/owner-resolve') {
    requireUser(user, true);
    if (!Number.isInteger(data.id)) throw new RequestError(400, 'Choose a help request.');
    await query(db, 'UPDATE help_requests SET resolved = 1 WHERE id = ?', data.id).run();
    return json({ ok: true });
  }
  if (path === '/api/attempt' || path === '/api/help') {
    const { activity } = data;
    if (activities.get(activity) !== 'python') throw new RequestError(400, 'Unknown activity.');
    if (path === '/api/attempt') {
      // Counts wrong answers until the exercise is solved. The code itself is not stored.
      await query(db, `INSERT INTO exercise_failures(user_id,activity) SELECT ?, ? WHERE NOT EXISTS (
          SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = 'passed')
        ON CONFLICT(user_id,activity) DO UPDATE SET failures = min(failures + 1, 1000)`, user.id, activity, user.id, activity).run();
      return json({ ok: true });
    }
    const { message, code = '' } = data;
    if (typeof message !== 'string' || !message.trim() || message.length > 1000) throw new RequestError(400, 'Describe what’s confusing in up to 1,000 characters.');
    if (typeof code !== 'string' || code.length > 24000) throw new RequestError(400, 'The code is too long to send.');
    const now = epoch();
    const recent = await query(db, 'SELECT COUNT(*) AS total FROM help_requests WHERE user_id = ? AND created_at > ?', user.id, now - daySeconds).first('total');
    if (Number(recent) >= helpRequestsPerDay) throw new RequestError(429, 'You’ve sent a lot of notes today. Try again tomorrow.');
    await query(db, 'INSERT INTO help_requests(user_id,activity,message,code,created_at) VALUES (?,?,?,?,?)', user.id, activity, message.trim(), code, now).run();
    return json({ ok: true });
  }
  if (path === '/api/owner-reset') {
    requireUser(user, true);
    const learner = typeof data.username === 'string'
      ? await query(db, 'SELECT id, username FROM users WHERE username = ? AND admin = 0', data.username).first() : null;
    if (!learner) throw new RequestError(404, 'Learner not found.');
    const code = recoveryCode();
    const expires = epoch() + resetLinkSeconds;
    await (await saveRecovery(db, learner.id, 'reset', code, expires)).run();
    return json({ username: learner.username, code, expires });
  }
  if (path === '/api/certificate') {
    const status = await certificateStatus(db, user, plan);
    if (status.certificate) return json(status);
    if (!status.eligible) throw new RequestError(409, 'Complete every lesson and the final project first.');
    const displayName = await query(db, 'SELECT display_name FROM learner_profiles WHERE user_id = ?', user.id).first('display_name');
    await query(db, 'INSERT INTO certificates(user_id,code,display_name,issued_at) VALUES (?,?,?,?) ON CONFLICT(user_id) DO NOTHING',
      user.id, 'PPL-' + token(8).toUpperCase(), displayName || user.username, epoch()).run();
    return json(await certificateStatus(db, user, plan));
  }
  if (path === '/api/save' || path === '/api/import') {
    const records = path === '/api/import' ? data.records : [data];
    if (!Array.isArray(records) || records.length > 40) throw new RequestError(400, 'Invalid set of activities.');
    const operations = records.map(record => prepareWork(db, user, path, record, activities, plan.freeActivities));
    if (path === '/api/save' && data.status) {
      const now = epoch();
      if (!user.admin) {
        operations.unshift(query(db, `INSERT OR IGNORE INTO account_events(user_id,kind,occurred_at,activity)
          SELECT ?, 'completion', ?, ? WHERE NOT EXISTS (
            SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = ?
          )`, user.id, now, data.activity, user.id, data.activity, data.status));
      }
      operations.push(query(db, 'INSERT OR IGNORE INTO learning_days(user_id,day) VALUES (?,?)', user.id, utcDay(now)));
    }
    if (operations.length) await db.batch(operations);
    return json({ ok: true });
  }
  throw new RequestError(404, 'Page not found.');
}

async function quizResponse(request, db, user, quizzes, params) {
  const days = params.getAll('day');
  const day = Number(days[0]);
  const quiz = days.length === 1 && /^[1-9][0-9]*$/.test(days[0]) && Object.hasOwn(quizzes, days[0])
    ? quizzes[days[0]] : null;
  if (!quiz) throw new RequestError(404, 'Quiz not found.');
  if (!quiz.free) requireUser(user);
  const { questions } = quiz;
  if (request.method === 'GET') {
    const record = user ? await query(db, 'SELECT attempts,best_score AS bestScore,last_score AS lastScore FROM quiz_results WHERE user_id = ? AND day = ?', user.id, day).first() : null;
    return json({ questions: questions.map(({ question, choices }) => ({ question, choices })), record });
  }
  if (request.method !== 'POST') return json({ error: 'Method not allowed.' }, 405);
  const { answers } = await readObject(request);
  if (!Array.isArray(answers) || answers.length !== questions.length || answers.some(answer => !Number.isInteger(answer) || answer < 0 || answer >= 4)) {
    throw new RequestError(400, 'Choose one answer for every question.');
  }
  const results = questions.map(({ correct, explanation }, index) => ({
    correct: correct === answers[index], correctIndex: correct, explanation,
  }));
  const score = results.filter(result => result.correct).length;
  const record = user ? await query(db, `
    INSERT INTO quiz_results (user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
    ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1,
      best_score = max(quiz_results.best_score, excluded.best_score),
      last_score = excluded.last_score, updated_at = excluded.updated_at
    RETURNING attempts,best_score AS bestScore,last_score AS lastScore
  `, user.id, day, score, score, epoch()).first() : null;
  return json({ score, results, record });
}

export function createSiteWorker(catalog, assets = {}, addressHeader = 'CF-Connecting-IP', lessons = {}, quizzes = {}) {
  const course = catalog.lessons;
  const catalogBody = JSON.stringify(catalog);
  const activityOf = (lesson, task) => `${lesson.day}:${task.id}`;
  // One JSON record per learner keeps the daily goal, XP history, review schedule, and placement.
  const activities = new Map([['0:state', 'state'], ...course.flatMap(lesson => lesson.tasks.map(task => [activityOf(lesson, task), task.kind]))]);
  const lessonPlan = course.map(lesson => ({
    day: lesson.day, certificate: Boolean(lesson.certificate),
    required: lesson.tasks.filter(task => !task.optional).map(task => activityOf(lesson, task)),
  }));
  const plan = {
    lessons: lessonPlan,
    certificate: lessonPlan.filter(lesson => lesson.certificate).flatMap(lesson => lesson.required),
    finalProject: catalog.finalProject,
    freeActivities: new Set(['0:state', ...course.filter(lesson => lesson.free).flatMap(lesson => lesson.tasks.map(task => activityOf(lesson, task)))]),
  };
  const freeLessons = new Set(course.filter(lesson => lesson.free).map(lesson => String(lesson.day)));
  return { async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    if (request.method === 'GET' && path === '/favicon.ico') return new Response(null, { status: 204 });
    const asset = Object.hasOwn(assets, path) && assets[path];
    if (request.method === 'GET' && asset) {
      const headers = { ...baseHeaders, 'Content-Type': `${asset.type}; charset=utf-8` };
      if (path === '/runner.html') headers['Content-Security-Policy'] = runnerPolicy;
      if (path === '/') headers['X-Frame-Options'] = 'DENY';
      return new Response(asset.body, { headers });
    }
    if (!path.startsWith('/api/')) return json({ error: 'Page not found.' }, 404);
    try {
      if (path === '/api/quiz') {
        const session = env.DB ? await lookupSession(env.DB, request) : {};
        return await quizResponse(request, env.DB, session.user, quizzes, url.searchParams);
      }
      if (request.method === 'GET' && path === '/api/catalog') return await publicJson(request, catalogBody);
      if (request.method === 'GET' && path === '/api/lesson') {
        const day = url.searchParams.get('day');
        if (!day || !/^[1-9]\d*$/.test(day) || !Object.hasOwn(lessons, day)) throw new RequestError(404, 'Lesson not found.');
        if (freeLessons.has(day)) return await publicJson(request, JSON.stringify(lessons[day]));
        const session = env.DB ? await lookupSession(env.DB, request) : {};
        requireUser(session.user);
        return json(lessons[day]);
      }
      if (!env.DB) {
        if (path === '/api/me' && request.method === 'GET') return json({ user: null });
        throw new RequestError(503, 'Account storage is not configured. You can still try the free lessons.');
      }
      const { user, session } = await lookupSession(env.DB, request);
      if (request.method === 'GET' && path === '/api/me' && session && !user) {
        return json({ user: null }, 200, sessionCookie(''));
      }
      if (request.method === 'GET') return await getApi(path, env.DB, user, plan, activities, url.searchParams);
      if (request.method === 'POST') return await postApi(path, request, env, user, session, activities, plan, addressHeader);
      return json({ error: 'Method not allowed.' }, 405);
    } catch (error) {
      if (error instanceof RequestError) {
        const body = error.code ? { error: error.message, code: error.code } : { error: error.message };
        // An expired session clears its cookie so the browser stops sending it.
        const clear = error.code === 'signin_required' && /(?:^|;\s*)pythonlab=/.test(request.headers.get('Cookie') || '');
        return json(body, error.status, clear ? sessionCookie('') : {});
      }
      console.error('Account request failed', path, error.name);
      return json({ error: 'The account service is temporarily unavailable.' }, 503);
    }
  } };
}
