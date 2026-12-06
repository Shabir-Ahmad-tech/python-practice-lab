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
const daySeconds = 24 * 60 * 60;
const utcDay = seconds => new Date(seconds * 1000).toISOString().slice(0, 10);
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

function ownerEmail(value) {
  if (typeof value !== 'string' || value.length > 254 || !/^[A-Z0-9._%+-]+@[A-Z0-9-]+(?:\.[A-Z0-9-]+)+$/i.test(value)) {
    throw new RequestError(400, 'Enter a valid email address.');
  }
  return value.toLowerCase();
}

function credentials(data, allowEmail = false) {
  let { username, password } = data;
  if (allowEmail && typeof username === 'string' && username.includes('@')) {
    username = ownerEmail(username);
  } else if (typeof username !== 'string' || !/^[a-zA-Z0-9_.-]{3,30}$/.test(username)) {
    throw new RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.');
  }
  if (typeof data.password !== 'string' || data.password.length < 10 || data.password.length > 128) {
    throw new RequestError(400, 'Use a password with 10–128 characters.');
  }
  return { username, password };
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
  if (!user) throw new RequestError(401, 'Sign in first.');
  if (admin && !user.admin) throw new RequestError(403, 'This page is for the site owner.');
}

async function authentication(path, data, request, env, session, addressHeader) {
  const db = env.DB;
  const { username, password } = credentials(data, path === '/api/login');
  await authBudget(db, request, addressHeader);
  if (path === '/api/owner-setup') {
    if (!env.ADMIN_SETUP_CODE || typeof data.code !== 'string' || !matches(env.ADMIN_SETUP_CODE, data.code.trim())) {
      throw new RequestError(403, 'That owner setup code is invalid.');
    }
  }
  if (path !== '/api/login') {
    const owner = path === '/api/owner-setup';
    const statements = [query(db, 'INSERT INTO users (username,password,admin) VALUES (?,?,?)',
      username, await passwordHash(password), Number(owner))];
    if (!owner) {
      statements.push(query(db, `INSERT INTO account_events(user_id, kind, occurred_at)
        SELECT id, 'signup', ? FROM users WHERE username = ?`, epoch(), username));
    }
    try {
      await db.batch(statements);
    } catch (error) {
      if (!String(error).includes('UNIQUE')) throw error;
      throw new RequestError(409, owner ? 'The site owner already exists or that username is in use.' : 'That username is already in use.');
    }
  }
  const account = username.includes('@')
    ? await query(db, 'SELECT users.id,password,admin FROM users JOIN account_details ON users.id = account_details.user_id WHERE email = ? AND users.admin = 1', username).first()
    : await query(db, 'SELECT id,password,admin FROM users WHERE username = ?', username).first();
  const candidate = await passwordHash(password, account?.password.split(':')[0] || '0'.repeat(32));
  if (!account || !matches(account.password, candidate)) throw new RequestError(401, 'Sign-in details did not match.');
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
  return json({ ok: true }, 200, sessionCookie(value));
}

function prepareWork(db, user, path, record, activities) {
  const activity = record?.activity;
  const kind = activities.get(activity);
  if (!kind) throw new RequestError(400, 'Unknown activity.');
  if (path === '/api/import' && Number(activity.split(':', 1)[0]) > 3) {
    throw new RequestError(403, 'Only progress from the first three days can be imported.');
  }
  const draft = record.draft ?? null;
  const status = record.status ?? '';
  if (draft !== null && (typeof draft !== 'string' || draft.length > 24000)) throw new RequestError(400, 'Drafts can contain up to 24,000 characters.');
  if (status !== '' && status !== (kind === 'python' ? 'passed' : 'recorded')) throw new RequestError(400, 'Invalid completion status.');
  if (status === 'recorded' && !draft?.trim()) throw new RequestError(400, 'Record verification before marking this activity complete.');
  const a = record.assessment;
  if (a != null && (!a || !['sample','tests','local'].includes(a.kind) || !Number.isInteger(a.checks) || a.checks < 0 || a.checks > 100
      || typeof a.hintUsed !== 'boolean' || typeof draft !== 'string' || !status
      || (a.kind === 'local') !== (status === 'recorded') || (a.kind === 'tests' && a.checks < 2))) {
    throw new RequestError(400, 'Invalid assessment evidence.');
  }
  if (path === '/api/import') return query(db, `INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)`, user.id, activity, draft, status);
  return query(db, `INSERT INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)
    ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
    status = CASE WHEN excluded.status <> '' THEN excluded.status
                  WHEN ? IS NOT NULL AND ? <> work.draft THEN '' ELSE work.status END`, user.id, activity, draft, status, draft, draft, draft);
}

async function profileFor(db, user) {
  const profile = await query(db, 'SELECT display_name, birth_date FROM learner_profiles WHERE user_id = ?', user.id).first();
  const details = await query(db, 'SELECT email,avatar FROM account_details WHERE user_id = ?', user.id).first();
  const { results } = await query(db, 'SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', user.id).all();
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
    currentStreak, longestStreak,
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

async function ownerMetrics(db, requiredByDay, activities) {
  const now = epoch();
  const trendStart = (Math.floor(now / daySeconds) - 13) * daySeconds;
  const { results } = await query(db, `SELECT users.id, users.username,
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
  const [{ results: work }, { results: events }, { results: study }] = await Promise.all([
    query(db, `SELECT work.user_id, work.activity, work.status FROM work
      JOIN users ON users.id = work.user_id WHERE users.admin = 0 AND work.status IN ('passed','recorded')`).all(),
    query(db, `SELECT date(occurred_at, 'unixepoch') AS date, kind, COUNT(*) AS total
      FROM account_events e JOIN users ON users.id = e.user_id
      WHERE users.admin = 0 AND occurred_at >= ? AND occurred_at < ? GROUP BY date, kind`,
    trendStart, trendStart + 14 * daySeconds).all(),
    query(db, `SELECT day AS date, COUNT(*) AS total FROM learning_days
      JOIN users ON users.id = learning_days.user_id
      WHERE users.admin = 0 AND day BETWEEN ? AND ? GROUP BY day`, utcDay(trendStart), utcDay(now)).all(),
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

  const lessons = requiredByDay.map(required => ({ day: Number(required[0].split(':')[0]), started: 0, completed: 0 }));
  const finalProject = requiredByDay.at(-1)?.at(-1);
  const learners = results.map(({ id, signedIn, active, hasAvatar, ...learner }) => {
    const completed = completions.get(id) ?? new Set();
    const completedDayNumbers = [];
    const startedDayNumbers = [];
    for (const [index, required] of requiredByDay.entries()) {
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
    learners, trend, lessons,
  };
}

async function certificateStatus(db, user, requiredByDay) {
  const certificate = await query(db, 'SELECT code, display_name AS displayName, issued_at AS issuedAt FROM certificates WHERE user_id = ?', user.id).first();
  if (certificate) return { eligible: true, certificate };
  const { results } = await query(db, "SELECT activity FROM work WHERE user_id = ? AND status IN ('passed','recorded')", user.id).all();
  const completed = new Set(results.map(row => row.activity));
  const eligible = requiredByDay.length > 0 && requiredByDay.every(day => day.every(activity => completed.has(activity)));
  return { eligible, certificate: null };
}

async function getApi(path, db, user, requiredByDay, activities, params) {
  if (path === '/api/me') return json({ user: user ? await profileFor(db, user) : null });
  if (path === '/api/work') {
    requireUser(user);
    const { results } = await query(db, 'SELECT activity,draft,status FROM work WHERE user_id = ?', user.id).all();
    const evidence = await query(db, 'SELECT * FROM activity_evidence WHERE user_id = ?', user.id).all();
    for (const record of results) {
      record.assessment = null;
      const a = evidence.results.find(a => a.activity === record.activity);
      if (a && record.status && a.draft_hash === await digest(record.draft)) {
        record.assessment = { kind: a.kind, checks: a.checks, hintUsed: Boolean(a.hint_used),
          source: a.kind === 'local' ? 'self' : 'browser', draftHash: a.draft_hash, checkedAt: a.updated_at };
      }
    }
    return json(Object.fromEntries(results.map(record => [record.activity, record])));
  }
  if (path === '/api/owner') {
    requireUser(user, true);
    return json(await ownerMetrics(db, requiredByDay, activities));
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
    return json(await certificateStatus(db, user, requiredByDay));
  }
  throw new RequestError(404, 'Page not found.');
}

async function postApi(path, request, env, user, session, activities, requiredByDay, addressHeader) {
  if (!['/api/login', '/api/signup', '/api/owner-setup', '/api/logout', '/api/profile', '/api/avatar',
    '/api/password', '/api/certificate', '/api/save', '/api/import'].includes(path)) {
    throw new RequestError(404, 'Page not found.');
  }
  const db = env.DB;
  const data = await readObject(request);
  if (['/api/login', '/api/signup', '/api/owner-setup'].includes(path)) return authentication(path, data, request, env, session, addressHeader);
  requireUser(user);
  if (path === '/api/logout') {
    await query(db, 'DELETE FROM sessions WHERE token = ?', session).run();
    return json({ ok: true }, 200, sessionCookie(''));
  }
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
    credentials({ username: user.username, password: data.newPassword });
    if (typeof data.currentPassword !== 'string' || data.currentPassword.length > 128) {
      throw new RequestError(400, 'Enter your current password.');
    }
    await authBudget(db, request, addressHeader);
    const existing = await query(db, 'SELECT password FROM users WHERE id = ?', user.id).first('password');
    if (!existing || !matches(existing, await passwordHash(data.currentPassword, existing.split(':')[0]))) {
      throw new RequestError(401, 'Your current password did not match.');
    }
    const replacement = await passwordHash(data.newPassword);
    await db.batch([
      query(db, 'UPDATE users SET password = ? WHERE id = ? AND password = ?', replacement, user.id, existing),
      query(db, 'DELETE FROM sessions WHERE user_id = ? AND token <> ? AND EXISTS (SELECT 1 FROM users WHERE id = ? AND password = ?)',
        user.id, session, user.id, replacement),
    ]);
    if (await query(db, 'SELECT password FROM users WHERE id = ?', user.id).first('password') !== replacement) {
      throw new RequestError(409, 'Your password changed in another request. Try again.');
    }
    return json({ ok: true });
  }
  if (path === '/api/certificate') {
    const status = await certificateStatus(db, user, requiredByDay);
    if (status.certificate) return json(status);
    if (!status.eligible) throw new RequestError(409, 'Complete every lesson and the final project first.');
    const displayName = await query(db, 'SELECT display_name FROM learner_profiles WHERE user_id = ?', user.id).first('display_name');
    await query(db, 'INSERT INTO certificates(user_id,code,display_name,issued_at) VALUES (?,?,?,?) ON CONFLICT(user_id) DO NOTHING',
      user.id, 'PPL-' + token(8).toUpperCase(), displayName || user.username, epoch()).run();
    return json(await certificateStatus(db, user, requiredByDay));
  }
  if (path === '/api/save' || path === '/api/import') {
    const records = path === '/api/import' ? data.records : [data];
    if (!Array.isArray(records) || records.length > 40) throw new RequestError(400, 'Invalid set of activities.');
    const operations = records.map(record => prepareWork(db, user, path, record, activities));
    if (path === '/api/save' && data.status) {
      operations.push(query(db, 'DELETE FROM activity_evidence WHERE user_id = ? AND activity = ?', user.id, data.activity));
      if (data.assessment) {
        const a = data.assessment;
        operations.push(query(db, 'INSERT INTO activity_evidence VALUES (?,?,?,?,?,?,?)', user.id, data.activity,
          await digest(data.draft), a.kind, a.checks, a.hintUsed ? 1 : 0, epoch()));
      }
    }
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

async function quizResponse(request, db, user, quizzes, params, reviewMap) {
  const days = params.getAll('day');
  const day = Number(days[0]);
  const questions = days.length === 1 && /^[1-9][0-9]*$/.test(days[0]) && Object.hasOwn(quizzes, days[0])
    ? quizzes[days[0]] : null;
  if (!questions) throw new RequestError(404, 'Quiz not found.');
  if (day > 3) requireUser(user);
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
  let record = null;
  const topics = new Set();
  if (user) {
    const now = epoch();
    const tomorrow = Math.floor(now / daySeconds) + 1;
    const mapping = reviewMap[day] || '';
    Array.from(mapping).forEach((topic, index) => {
      if (!results[index].correct) topics.add(Number(topic));
    });
    await db.batch([
      query(db, `INSERT INTO quiz_results (user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
        ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1,
          best_score = max(quiz_results.best_score, excluded.best_score),
          last_score = excluded.last_score, updated_at = excluded.updated_at`, user.id, day, score, score, now),
      ...Array.from(topics, topic => query(db, `INSERT INTO review_cards(user_id,day,topic,misses,due_day) VALUES(?,?,?,1,?)
        ON CONFLICT(user_id,day,topic) DO UPDATE SET misses = misses + 1, stage = 0,
          due_day = min(coalesce(review_cards.due_day, excluded.due_day), excluded.due_day)`, user.id, day, topic, tomorrow)),
    ]);
    record = await query(db, 'SELECT attempts,best_score AS bestScore,last_score AS lastScore FROM quiz_results WHERE user_id = ? AND day = ?', user.id, day).first();
  }
  return json({ score, results, record, reviewCount: topics.size });
}

const reviewsPerDay = 3;

function reviewCard({ day, topic: index }, lessons, reviewMap) {
  const topic = lessons[day].topics[index];
  const id = `${day}:${index}`;
  const custom = reviewMap.prompts?.[id];
  let prompt, starter, expected;
  if (custom) [prompt, starter, expected] = custom;
  else if (topic.practice?.expected && (topic.language || 'python') === 'python') {
    prompt = `${topic.practice.prompt} Write your edit and predict the output before running it. Then choose another input and explain how it would change the output.`;
    starter = topic.practice.starter ?? topic.code;
    expected = `Output for the first edit\n${topic.practice.expected}\n\n${topic.practice.hint}\n\nUse the same reasoning to check the input you chose.`;
  } else {
    prompt = 'Describe a new situation where you would use this technique. Write the command, code, or steps you would use and explain why.';
    starter = '';
    expected = [...topic.text, topic.code].filter(Boolean).join('\n\n');
  }
  return { id, day, title: topic.title, prompt, starter, expected };
}

async function reviewQueueResponse(request, db, user, reviewMap) {
  requireUser(user);
  const { day, taskId, passed } = await readObject(request);
  if (!Number.isInteger(day) || day < 1 || typeof taskId !== 'string') {
    throw new RequestError(400, 'Invalid review trigger.');
  }
  if (passed && taskId !== 'debug') return json({ queued: false });
  const cardId = day === 10 ? '10:bus-fare' : null;
  if (!cardId || !reviewMap.coding?.[cardId]) return json({ queued: false });
  const dueDay = Math.floor(epoch() / daySeconds) + 2;
  await query(db, `INSERT INTO coding_review_cards(user_id,card_id,day,misses,due_day) VALUES(?,?,?,1,?)
    ON CONFLICT(user_id,card_id) DO UPDATE SET
      misses = misses + CASE WHEN ? THEN 0 ELSE 1 END,
      stage = 0,
      due_day = min(coalesce(coding_review_cards.due_day, excluded.due_day), excluded.due_day)`,
  user.id, cardId, day, dueDay, passed ? 1 : 0).run();
  return json({ queued: true, cardId, dueDay });
}

async function reviewResponse(request, db, user, lessons, reviewMap, searchParams) {
  const preview = searchParams?.get('preview') === '1';
  const today = Math.floor(epoch() / daySeconds) + (preview ? 2 : 0);
  if (request.method === 'POST') {
    requireUser(user);
    const { id, recalled, hintUsed } = await readObject(request);
    if (typeof id === 'string' && reviewMap.coding?.[id]) {
      if (typeof recalled !== 'boolean') throw new RequestError(400, 'Choose how well you recalled this prompt.');
      const remembered = Number(recalled);
      const saved = await query(db, `UPDATE coding_review_cards SET reviewed_day = ?,
        stage = CASE WHEN ? THEN stage + 1 ELSE 0 END,
        due_day = CASE WHEN NOT ? THEN ? WHEN stage = 0 THEN ? WHEN stage = 1 THEN ? ELSE NULL END,
        misses = misses + (NOT ?),
        hint_used = ?
        WHERE user_id = ? AND card_id = ? AND due_day <= ?
          AND (reviewed_day IS NULL OR reviewed_day < ?)
          AND ((SELECT count(*) FROM review_cards WHERE user_id = ? AND reviewed_day = ?)
             + (SELECT count(*) FROM coding_review_cards WHERE user_id = ? AND reviewed_day = ?)) < ?
        RETURNING day`, today, remembered, remembered, today + 1, today + 3, today + 7, remembered,
      hintUsed ? 1 : 0, user.id, id, today, today, user.id, today, user.id, today, reviewsPerDay).first();
      if (!saved) throw new RequestError(409, 'This prompt is no longer due today. Refresh your review to continue.');
    } else {
      if (typeof id !== 'string' || !/^[1-9][0-9]?:[0-9]$/.test(id) || typeof recalled !== 'boolean') {
        throw new RequestError(400, 'Choose how well you recalled this prompt.');
      }
      const [day, topic] = id.split(':').map(Number);
      const remembered = Number(recalled);
      const saved = await query(db, `UPDATE review_cards SET reviewed_day = ?,
        stage = CASE WHEN ? THEN stage + 1 ELSE 0 END,
        due_day = CASE WHEN NOT ? THEN ? WHEN stage = 0 THEN ? WHEN stage = 1 THEN ? ELSE NULL END,
        misses = misses + (NOT ?)
        WHERE user_id = ? AND day = ? AND topic = ? AND due_day <= ?
          AND (reviewed_day IS NULL OR reviewed_day < ?)
          AND ((SELECT count(*) FROM review_cards WHERE user_id = ? AND reviewed_day = ?)
             + (SELECT count(*) FROM coding_review_cards WHERE user_id = ? AND reviewed_day = ?)) < ?
        RETURNING day`, today, remembered, remembered, today + 1, today + 3, today + 7, remembered,
      user.id, day, topic, today, today, user.id, today, user.id, today, reviewsPerDay).first();
      if (!saved) throw new RequestError(409, 'This prompt is no longer due today. Refresh your review to continue.');
    }
  } else if (request.method !== 'GET') return json({ error: 'Method not allowed.' }, 405);
  if (!user) return json({ signedIn: false, due: [], completed: 0, pending: 0, nextDue: null });
  const { results } = await query(db, `SELECT day,topic,due_day,reviewed_day FROM review_cards WHERE user_id = ?
    ORDER BY misses DESC, due_day, day, topic`, user.id).all();
  const { results: codingResults } = await query(db, `SELECT card_id,day,due_day,reviewed_day FROM coding_review_cards WHERE user_id = ?
    ORDER BY misses DESC, due_day, card_id`, user.id).all();
  const completed = results.filter(row => row.reviewed_day === today).length
    + codingResults.filter(row => row.reviewed_day === today).length;
  const pending = results.filter(row => row.due_day !== null);
  const codingPending = codingResults.filter(row => row.due_day !== null);
  const budget = Math.max(0, reviewsPerDay - completed);
  const due = [
    ...codingPending.filter(row => row.due_day <= today && reviewMap.coding?.[row.card_id])
      .map(row => ({ id: row.card_id, kind: 'coding', ...reviewMap.coding[row.card_id] })),
    ...pending.filter(row => row.due_day <= today).map(row => reviewCard(row, lessons, reviewMap)),
  ].slice(0, budget);
  const allDueDays = [...pending.map(row => row.due_day), ...codingPending.map(row => row.due_day)];
  const nextDay = Math.min(...allDueDays);
  return json({ signedIn: true, due, completed,
    pending: pending.length + codingPending.length,
    nextDue: allDueDays.length ? utcDay(Math.max(today + 1, nextDay) * daySeconds) : null });
}

export function createSiteWorker(course, assets = {}, addressHeader = 'CF-Connecting-IP', lessons = {}, quizzes = {}, reviewMap = {}) {
  const activities = new Map(course.flatMap(day => day.tasks.map(task => [`${day.day}:${task.id}`, task.kind])));
  const requiredByDay = course.map(({ day }) => ['exercise-1', 'exercise-2', 'project'].map(task => `${day}:${task}`));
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
        return await quizResponse(request, env.DB, session.user, quizzes, url.searchParams, reviewMap);
      }
      if (path === '/api/review') {
        const session = env.DB ? await lookupSession(env.DB, request) : {};
        return await reviewResponse(request, env.DB, session.user, lessons, reviewMap, url.searchParams);
      }
      if (path === '/api/review-queue' && request.method === 'POST') {
        const session = env.DB ? await lookupSession(env.DB, request) : {};
        return await reviewQueueResponse(request, env.DB, session.user, reviewMap);
      }
      if (request.method === 'GET' && path === '/api/catalog') return json(course);
      if (request.method === 'GET' && path === '/api/lesson') {
        const day = url.searchParams.get('day');
        if (!day || !/^[1-9]\d*$/.test(day) || !Object.hasOwn(lessons, day)) throw new RequestError(404, 'Lesson not found.');
        if (Number(day) > 3) {
          const session = env.DB ? await lookupSession(env.DB, request) : {};
          requireUser(session.user);
        }
        return json(lessons[day]);
      }
      if (!env.DB) {
        if (path === '/api/me' && request.method === 'GET') return json({ user: null });
        throw new RequestError(503, 'Account storage is not configured. You can still try the first three lessons.');
      }
      const { user, session } = await lookupSession(env.DB, request);
      if (request.method === 'GET') return await getApi(path, env.DB, user, requiredByDay, activities, url.searchParams);
      if (request.method === 'POST') return await postApi(path, request, env, user, session, activities, requiredByDay, addressHeader);
      return json({ error: 'Method not allowed.' }, 405);
    } catch (error) {
      if (error instanceof RequestError) return json({ error: error.message }, error.status);
      console.error('Account request failed', path, error.name);
      return json({ error: 'The account service is temporarily unavailable.' }, 503);
    }
  } };
}
