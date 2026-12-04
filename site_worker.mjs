const sessionAge = 30 * 24 * 60 * 60;
const encoder = new TextEncoder();
const baseHeaders = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer' };
const runnerPolicy = "default-src 'none'; script-src 'self' https://cdn.jsdelivr.net 'wasm-unsafe-eval'; worker-src blob:; connect-src https://cdn.jsdelivr.net; base-uri 'none'";

class RequestError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

const hex = value => Array.from(new Uint8Array(value), byte => byte.toString(16).padStart(2, '0')).join('');
const token = size => hex(crypto.getRandomValues(new Uint8Array(size)));
const digest = async value => hex(await crypto.subtle.digest('SHA-256', encoder.encode(value)));
const epoch = () => Math.floor(Date.now() / 1000);
const query = (db, sql, ...args) => db.prepare(sql).bind(...args);
const json = (body, status = 200, extra = {}) => Response.json(body, { status, headers: { ...baseHeaders, ...extra } });

function matches(known, candidate) {
  if (known.length !== candidate.length) return false;
  let difference = 0;
  for (let index = 0; index < known.length; index++) difference |= known.charCodeAt(index) ^ candidate.charCodeAt(index);
  return difference === 0;
}

async function passwordHash(password, salt = token(16)) {
  const key = await crypto.subtle.importKey('raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-512', salt: encoder.encode(salt), iterations: 100000 }, key, 256);
  return `${salt}:${hex(bits)}`;
}

function credentials(data) {
  if (typeof data.username !== 'string' || !/^[a-zA-Z0-9_.-]{3,30}$/.test(data.username)) {
    throw new RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.');
  }
  if (typeof data.password !== 'string' || data.password.length < 10 || data.password.length > 128) {
    throw new RequestError(400, 'Use a password with 10–128 characters.');
  }
  return data;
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
  const user = await query(db, `SELECT users.id,username,admin,joined FROM sessions JOIN users ON users.id = sessions.user_id
    WHERE token = ? AND expires > ?`, session, epoch()).first();
  return { session, user };
}

function requireUser(user, admin = false) {
  if (!user) throw new RequestError(401, 'Sign in first.');
  if (admin && !user.admin) throw new RequestError(403, 'This page is for the class owner.');
}

async function authentication(path, data, request, env, session, addressHeader) {
  const db = env.DB;
  const { username, password } = credentials(data);
  await authBudget(db, request, addressHeader);
  if (path === '/api/owner-setup') {
    if (!env.ADMIN_SETUP_CODE || typeof data.code !== 'string' || !matches(env.ADMIN_SETUP_CODE, data.code.trim())) {
      throw new RequestError(403, 'That owner setup code is invalid.');
    }
  }
  if (path !== '/api/login') {
    const owner = path === '/api/owner-setup';
    try {
      await query(db, 'INSERT INTO users (username,password,admin) VALUES (?,?,?)', username, await passwordHash(password), Number(owner)).run();
    } catch (error) {
      if (!String(error).includes('UNIQUE')) throw error;
      throw new RequestError(409, owner ? 'The class owner already exists or that username is in use.' : 'That username is already in use.');
    }
  }
  const account = await query(db, 'SELECT id,password FROM users WHERE username = ?', username).first();
  const candidate = await passwordHash(password, account?.password.split(':')[0] || '0'.repeat(32));
  if (!account || !matches(account.password, candidate)) throw new RequestError(401, 'Username or password did not match.');
  const value = token(32);
  await db.batch([
    query(db, 'DELETE FROM sessions WHERE expires <= ? OR token = ?', epoch(), session || ''),
    query(db, 'INSERT INTO sessions VALUES (?,?,?)', await digest(value), account.id, epoch() + sessionAge),
  ]);
  return json({ ok: true }, 200, sessionCookie(value));
}

function prepareWork(db, user, path, record, activities) {
  const activity = record?.activity;
  const kind = activities.get(activity);
  if (!kind) throw new RequestError(400, 'Unknown activity.');
  if (path === '/api/submit') {
    if (!user.joined) throw new RequestError(403, 'Join the class before submitting work.');
    if (typeof record.text !== 'string' || !record.text.trim() || record.text.length > 24000) {
      throw new RequestError(400, 'Enter up to 24,000 characters of code or verification notes.');
    }
    return query(db, `INSERT INTO work(user_id,activity,submitted) VALUES (?,?,?)
      ON CONFLICT(user_id,activity) DO UPDATE SET submitted = excluded.submitted`, user.id, activity, record.text);
  }
  const draft = record.draft ?? null;
  const status = record.status ?? '';
  if (draft !== null && (typeof draft !== 'string' || draft.length > 24000)) throw new RequestError(400, 'Drafts can contain up to 24,000 characters.');
  if (status !== '' && status !== (kind === 'python' ? 'passed' : 'recorded')) throw new RequestError(400, 'Invalid completion status.');
  if (status === 'recorded' && !draft?.trim()) throw new RequestError(400, 'Record verification before marking this activity complete.');
  if (path === '/api/import') return query(db, `INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)`, user.id, activity, draft, status);
  return query(db, `INSERT INTO work(user_id,activity,draft,status,class_status) VALUES (?,?,COALESCE(?,''),?,?)
    ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
    status = COALESCE(NULLIF(excluded.status,''),work.status), class_status = COALESCE(NULLIF(excluded.class_status,''),work.class_status)`,
    user.id, activity, draft, status, user.joined ? status : '', draft);
}

async function getApi(path, db, user) {
  if (path === '/api/me') return json({ user: user ? { username: user.username, admin: user.admin, joined: user.joined } : null });
  if (path === '/api/work') {
    requireUser(user);
    const { results } = await query(db, 'SELECT activity,draft,status,submitted FROM work WHERE user_id = ?', user.id).all();
    return json(Object.fromEntries(results.map(record => [record.activity, record])));
  }
  if (path === '/api/class') {
    requireUser(user, true);
    const invite = await query(db, "SELECT value FROM settings WHERE name = 'invite'").first('value');
    const { results } = await query(db, `SELECT username,activity,class_status AS status,submitted FROM users LEFT JOIN work
      ON users.id = work.user_id AND (class_status != '' OR submitted != '') WHERE users.joined = 1 AND users.admin = 0 ORDER BY username,activity`).all();
    const students = new Map();
    for (const { username, activity, status, submitted } of results) {
      if (!students.has(username)) students.set(username, { username, work: [] });
      if (activity) students.get(username).work.push({ activity, status, submitted });
    }
    return json({ invite, students: [...students.values()] });
  }
  throw new RequestError(404, 'Page not found.');
}

async function postApi(path, request, env, user, session, activities, addressHeader) {
  const db = env.DB;
  const data = await readObject(request);
  if (['/api/login', '/api/signup', '/api/owner-setup'].includes(path)) return authentication(path, data, request, env, session, addressHeader);
  requireUser(user);
  if (path === '/api/logout') {
    await query(db, 'DELETE FROM sessions WHERE token = ?', session).run();
    return json({ ok: true }, 200, sessionCookie(''));
  }
  if (path === '/api/invite') {
    requireUser(user, true);
    const invite = token(12);
    await query(db, "INSERT INTO settings VALUES ('invite',?) ON CONFLICT(name) DO UPDATE SET value = excluded.value", invite).run();
    return json({ invite });
  }
  if (path === '/api/join') {
    const invite = await query(db, "SELECT value FROM settings WHERE name = 'invite'").first('value');
    if (!invite || typeof data.invite !== 'string' || !matches(invite, data.invite.trim())) throw new RequestError(400, 'That invite code is invalid.');
    await query(db, 'UPDATE users SET joined = 1 WHERE id = ? AND admin = 0', user.id).run();
    return json({ ok: true });
  }
  if (['/api/save', '/api/import', '/api/submit'].includes(path)) {
    const records = path === '/api/import' ? data.records : [data];
    if (!Array.isArray(records) || records.length > 40) throw new RequestError(400, 'Invalid set of activities.');
    if (records.length) await db.batch(records.map(record => prepareWork(db, user, path, record, activities)));
    return json({ ok: true });
  }
  throw new RequestError(404, 'Page not found.');
}

export function createSiteWorker(course, assets = {}, addressHeader = 'CF-Connecting-IP') {
  const activities = new Map(course.flatMap(day => day.tasks.map(task => [`${day.day}:${task.id}`, task.kind])));
  return { async fetch(request, env) {
    const path = new URL(request.url).pathname;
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
      const { user, session } = await lookupSession(env.DB, request);
      if (request.method === 'GET') return await getApi(path, env.DB, user);
      if (request.method === 'POST') return await postApi(path, request, env, user, session, activities, addressHeader);
      return json({ error: 'Method not allowed.' }, 405);
    } catch (error) {
      if (error instanceof RequestError) return json({ error: error.message }, error.status);
      console.error('Classroom request failed', path, error.name);
      return json({ error: 'The classroom service is temporarily unavailable.' }, 503);
    }
  } };
}
