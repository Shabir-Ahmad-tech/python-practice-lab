// Lessons, saved work, quizzes, requests for help, and certificates.
import { readProfile } from './accounts.mjs';
import {
  catalogText, certificatePlan, findLesson, findQuiz, freeLessonText, isActivity, isExercise, isFreeActivity,
} from './course.mjs';
import { statement } from './database.mjs';
import { daySeconds, epoch, json, notFound, publicJson, RequestError, sessionCookie, utcDay } from './http.mjs';
import { mayReport, randomToken } from './security.mjs';

const ok = { ok: true };
const helpRequestsPerDay = 20;
const importLimit = 40;
const maxCode = 24000;

// ---------- course content ----------
export const getCatalog = async ({ request }) => publicJson(request, await catalogText());

export async function getLesson(context) {
  const id = context.params.get('day');
  const found = findLesson(id);
  if (!found) throw notFound('Lesson not found.');
  if (found.lesson.free) return publicJson(context.request, await freeLessonText(id));
  await context.requireUser();
  return json(found);
}

// ---------- the learner's own record ----------
async function readWork(db, user) {
  const rows = await db.all('SELECT activity, draft, status FROM work WHERE user_id = ?', user.id);
  return Object.fromEntries(rows.map(record => [record.activity, record]));
}

export async function getAccount({ db, session, findUser }) {
  const user = await findUser();
  if (!user) return json({ user: null }, 200, session ? sessionCookie('') : {});
  const [profile, work] = await Promise.all([readProfile(db, user), readWork(db, user)]);
  return json({ user: profile, work });
}

function checkWork(record) {
  const { activity, draft = null, status = '' } = record ?? {};
  if (!isActivity(activity)) throw new RequestError(400, 'Unknown activity.');
  if (draft !== null && (typeof draft !== 'string' || draft.length > maxCode)) throw new RequestError(400, 'Drafts can contain up to 24,000 characters.');
  if (status !== '' && (status !== 'passed' || !isExercise(activity))) throw new RequestError(400, 'Invalid completion status.');
  return { activity, draft, status };
}

// Without a draft or a status, the saved one stays as it is.
export async function saveWork({ db, data, user }) {
  const { activity, draft, status } = checkWork(data);
  const changes = [statement(`INSERT INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)
    ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
    status = COALESCE(NULLIF(excluded.status,''),work.status)`, user.id, activity, draft, status, draft)];
  if (status) {
    const now = epoch();
    // Runs before the change above, so only the first completion is recorded.
    if (!user.admin) changes.unshift(statement(`INSERT OR IGNORE INTO account_events(user_id,kind,occurred_at,activity)
      SELECT ?, 'completion', ?, ? WHERE NOT EXISTS (SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = ?)`,
    user.id, now, activity, user.id, activity, status));
    changes.push(statement('INSERT OR IGNORE INTO learning_days(user_id,day) VALUES (?,?)', user.id, utcDay(now)));
  }
  await db.batch(changes);
  return json(ok);
}

// Brings in what a guest did before creating an account. Anything already saved is kept.
export async function importWork({ db, data, user }) {
  const { records } = data;
  if (!Array.isArray(records) || records.length > importLimit) throw new RequestError(400, 'Invalid set of activities.');
  const inserts = records.map(record => {
    const { activity, draft, status } = checkWork(record);
    if (!isFreeActivity(activity)) throw new RequestError(403, 'Only progress from the free chapters can be imported.');
    return statement("INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)", user.id, activity, draft, status);
  });
  if (inserts.length) await db.batch(inserts);
  return json(ok);
}

// ---------- chapter quizzes ----------
async function openQuiz(context) {
  const id = context.params.get('day');
  const quiz = findQuiz(id);
  if (!quiz) throw notFound('Quiz not found.');
  const user = quiz.free ? await context.findUser() : await context.requireUser();
  return { day: Number(id), questions: quiz.questions, user };
}

export async function getQuiz(context) {
  const { day, questions, user } = await openQuiz(context);
  const record = user ? await context.db.get(`SELECT attempts, best_score AS bestScore, last_score AS lastScore
    FROM quiz_results WHERE user_id = ? AND day = ?`, user.id, day) : null;
  return json({ questions: questions.map(({ question, choices }) => ({ question, choices })), record });
}

export async function gradeQuiz(context) {
  const { day, questions, user } = await openQuiz(context);
  const { answers } = context.data;
  if (!Array.isArray(answers) || answers.length !== questions.length || answers.some(answer => !Number.isInteger(answer) || answer < 0 || answer > 3)) {
    throw new RequestError(400, 'Choose one answer for every question.');
  }
  const results = questions.map(({ correct, explanation }, index) => ({ correct: correct === answers[index], correctIndex: correct, explanation }));
  const score = results.filter(result => result.correct).length;
  const record = user ? await context.db.get(`INSERT INTO quiz_results(user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
    ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1, best_score = max(quiz_results.best_score, excluded.best_score),
      last_score = excluded.last_score, updated_at = excluded.updated_at
    RETURNING attempts, best_score AS bestScore, last_score AS lastScore`, user.id, day, score, score, epoch()) : null;
  return json({ score, results, record });
}

// ---------- getting stuck ----------
function checkExercise(activity) {
  if (!isExercise(activity)) throw new RequestError(400, 'Unknown activity.');
  return activity;
}

// Counts wrong answers until the exercise is solved. The code itself is not stored.
export async function countFailure({ db, data, user }) {
  const activity = checkExercise(data.activity);
  await db.run(`INSERT INTO exercise_failures(user_id,activity) SELECT ?, ? WHERE NOT EXISTS (
      SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = 'passed')
    ON CONFLICT(user_id,activity) DO UPDATE SET failures = min(failures + 1, 1000)`, user.id, activity, user.id, activity);
  return json(ok);
}

export async function askForHelp({ db, data, user }) {
  const activity = checkExercise(data.activity);
  const { message, code = '' } = data;
  if (typeof message !== 'string' || !message.trim() || message.length > 1000) {
    throw new RequestError(400, 'Describe what’s confusing in up to 1,000 characters.');
  }
  if (typeof code !== 'string' || code.length > maxCode) throw new RequestError(400, 'The code is too long to send.');
  const now = epoch();
  const { recent } = await db.get('SELECT COUNT(*) AS recent FROM help_requests WHERE user_id = ? AND created_at > ?', user.id, now - daySeconds);
  if (recent >= helpRequestsPerDay) throw new RequestError(429, 'You’ve sent a lot of notes today. Try again tomorrow.');
  await db.run('INSERT INTO help_requests(user_id,activity,message,code,created_at) VALUES (?,?,?,?,?)', user.id, activity, message.trim(), code, now);
  return json(ok);
}

// ---------- certificate ----------
async function certificateStatus(db, user) {
  const [certificate, passed] = await Promise.all([
    db.get('SELECT code, display_name AS displayName, issued_at AS issuedAt FROM certificates WHERE user_id = ?', user.id),
    db.all("SELECT activity FROM work WHERE user_id = ? AND status = 'passed'", user.id),
  ]);
  const completed = new Set(passed.map(row => row.activity));
  return { eligible: Boolean(certificate) || certificatePlan.every(activity => completed.has(activity)), certificate };
}

export const getCertificate = async ({ db, user }) => json(await certificateStatus(db, user));

// A certificate keeps the name it was issued with.
export async function issueCertificate({ db, user }) {
  const status = await certificateStatus(db, user);
  if (status.certificate) return json(status);
  if (!status.eligible) throw new RequestError(409, 'Complete every lesson and the final project first.');
  await db.run(`INSERT INTO certificates(user_id,code,display_name,issued_at)
    SELECT id, ?, COALESCE(NULLIF(p.display_name,''), username), ? FROM users LEFT JOIN learner_profiles p ON p.user_id = id
    WHERE id = ? ON CONFLICT(user_id) DO NOTHING`, 'PPL-' + randomToken(8).toUpperCase(), epoch(), user.id);
  return json(await certificateStatus(db, user));
}

// ---------- pages that broke ----------
const maxProblems = 200;   // different ones; the same problem only adds to its count
export async function reportProblem({ db, request, data }) {
  const text = (value, length) => typeof value === 'string' ? value.trim().slice(0, length) : '';
  const [page, message, browser] = [text(data.page, 60), text(data.message, 300), text(data.browser, 60)];
  if (!message || !/^\/[a-z0-9/-]*$/.test(page)) throw new RequestError(400, 'Describe the problem.');
  if (await mayReport(db, request)) {
    await db.run(`INSERT INTO site_problems(page,message,browser,last_seen) SELECT ?,?,?,?
      WHERE (SELECT COUNT(*) FROM site_problems) < ${maxProblems} OR EXISTS (SELECT 1 FROM site_problems WHERE page = ? AND message = ?)
      ON CONFLICT(page,message) DO UPDATE SET total = total + 1, browser = excluded.browser, last_seen = excluded.last_seen`,
    page, message, browser, epoch(), page, message);
  }
  return json({ ok: true });
}
