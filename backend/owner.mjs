// The owner dashboard. Learners get "Page not found" for everything here.
import { eraseLearner, saveRecovery } from './accounts.mjs';
import { finalProject, isExercise, lessonPlan } from './course.mjs';
import { daySeconds, epoch, image, json, notFound, RequestError, utcDay } from './http.mjs';

const trendDays = 14;
const trendFields = { login: 'signIns', signup: 'newLearners', completion: 'completions' };

export async function getReport({ db }) {
  const now = epoch();
  const start = (Math.floor(now / daySeconds) - trendDays + 1) * daySeconds;
  // Sent together, so a distant database costs one wait instead of seven.
  const [accounts, passed, events, study, struggles, helpRequests, problems] = await Promise.all([
    db.all(`SELECT users.id, users.username,
        COALESCE(p.display_name, '') AS displayName, COALESCE(p.last_login, 0) AS lastLogin, COALESCE(p.sign_ins, 0) AS signIns,
        EXISTS (SELECT 1 FROM sessions s WHERE s.user_id = users.id AND s.expires > ?) AS signedIn,
        (COALESCE(p.last_login, 0) >= ? OR EXISTS (SELECT 1 FROM learning_days d WHERE d.user_id = users.id AND d.day >= ?)) AS active,
        (SELECT MIN(occurred_at) FROM account_events WHERE user_id = users.id AND kind = 'signup') AS createdAt,
        (SELECT MAX(day) FROM learning_days WHERE user_id = users.id) AS lastStudyDay,
        EXISTS (SELECT 1 FROM account_details WHERE user_id = users.id AND avatar <> '') AS hasAvatar,
        (SELECT issued_at FROM certificates WHERE user_id = users.id) AS certificateIssuedAt
      FROM users LEFT JOIN learner_profiles p ON p.user_id = users.id
      WHERE users.admin = 0 ORDER BY lastLogin DESC, users.username`, now, now - 7 * daySeconds, utcDay(now - 6 * daySeconds)),
    db.all("SELECT user_id, activity FROM work JOIN users ON users.id = user_id WHERE admin = 0 AND status = 'passed'"),
    db.all(`SELECT date(occurred_at, 'unixepoch') AS date, kind, COUNT(*) AS total FROM account_events JOIN users ON users.id = user_id
      WHERE admin = 0 AND occurred_at >= ? AND occurred_at < ? GROUP BY date, kind`, start, start + trendDays * daySeconds),
    db.all(`SELECT day AS date, COUNT(*) AS total FROM learning_days JOIN users ON users.id = user_id
      WHERE admin = 0 AND day BETWEEN ? AND ? GROUP BY day`, utcDay(start), utcDay(now)),
    db.all(`SELECT f.activity, COUNT(*) AS learners, SUM(f.failures) AS failures,
        SUM(CASE WHEN w.status = 'passed' THEN 0 ELSE 1 END) AS unsolved
      FROM exercise_failures f JOIN users ON users.id = f.user_id
      LEFT JOIN work w ON w.user_id = f.user_id AND w.activity = f.activity
      WHERE users.admin = 0 GROUP BY f.activity ORDER BY unsolved DESC, learners DESC, failures DESC LIMIT 15`),
    db.all(`SELECT h.id, users.username, h.activity, h.message, h.code, h.created_at AS createdAt
      FROM help_requests h JOIN users ON users.id = h.user_id
      WHERE h.resolved = 0 AND users.admin = 0 ORDER BY h.created_at DESC, h.id DESC LIMIT 50`),
    // null until `npm run db:setup` has added this table, so the rest of the dashboard still opens.
    db.all('SELECT id, page, message, browser, total, last_seen AS lastSeen FROM site_problems ORDER BY last_seen DESC, id DESC LIMIT 30').catch(() => null),
  ]);
  const { learners, lessons } = progress(accounts, passed);
  const count = field => learners.filter(learner => learner[field]).length;
  return json({
    totalAccounts: learners.length, signedInAccounts: count('signedIn'), activeThisWeek: count('active'),
    totalSignIns: learners.reduce((total, learner) => total + learner.signIns, 0), certificatesIssued: count('certified'),
    learners, lessons, trend: trend(start, events, study), struggles, helpRequests, problems,
  });
}

// Which lessons each learner started and finished, and how many learners did so for each lesson.
function progress(accounts, passed) {
  const completions = new Map(accounts.map(account => [account.id, new Set()]));
  for (const { user_id: id, activity } of passed) if (isExercise(activity)) completions.get(id)?.add(activity);
  const lessons = lessonPlan.map(({ day }) => ({ day, started: 0, completed: 0 }));
  const learners = accounts.map(({ id, signedIn, active, hasAvatar, ...learner }) => {
    const completed = completions.get(id);
    const startedDayNumbers = [];
    const completedDayNumbers = [];
    lessonPlan.forEach(({ day, required }, index) => {
      const done = required.filter(activity => completed.has(activity)).length;
      if (done) {
        startedDayNumbers.push(day);
        lessons[index].started++;
      }
      if (done === required.length) {
        completedDayNumbers.push(day);
        lessons[index].completed++;
      }
    });
    return {
      ...learner, signedIn: Boolean(signedIn), active: Boolean(active), hasAvatar: Boolean(hasAvatar),
      completedActivities: completed.size, completedDays: completedDayNumbers.length, completedDayNumbers, startedDayNumbers,
      finalProjectComplete: completed.has(finalProject), certified: learner.certificateIssuedAt !== null,
    };
  });
  return { learners, lessons };
}

function trend(start, events, study) {
  const days = Array.from({ length: trendDays }, (_, index) => ({
    date: utcDay(start + index * daySeconds), signIns: 0, newLearners: 0, completions: 0, activeLearners: 0,
  }));
  const byDate = new Map(days.map(entry => [entry.date, entry]));
  for (const { date, kind, total } of events) byDate.get(date)[trendFields[kind]] = total;
  for (const { date, total } of study) byDate.get(date).activeLearners = total;
  return days;
}

export async function getPicture({ db, params }) {
  const row = await db.get(`SELECT avatar FROM account_details JOIN users ON users.id = user_id
    WHERE username = ? AND admin = 0 AND avatar <> ''`, params.get('username') ?? '');
  if (!row) throw notFound('Profile picture not found.');
  return image(Uint8Array.from(atob(row.avatar.split(',')[1]), character => character.charCodeAt(0)), 'image/jpeg');
}

async function findLearner({ db, data }) {
  const learner = typeof data.username === 'string'
    ? await db.get('SELECT id, username FROM users WHERE username = ? AND admin = 0', data.username) : null;
  if (!learner) throw notFound('Learner not found.');
  return learner;
}

export async function deleteLearner(context) {
  await eraseLearner(context.db, await findLearner(context));
  return json({ ok: true });
}

// A reset link works once, for a day. Making another one cancels the first.
export async function createResetLink(context) {
  const { db } = context;
  const learner = await findLearner(context);
  const expires = epoch() + daySeconds;
  return json({ username: learner.username, code: await saveRecovery(db, learner.id, 'reset', expires), expires });
}

export async function resolveHelp({ db, data }) {
  if (!Number.isInteger(data.id)) throw new RequestError(400, 'Choose a help request.');
  await db.run('UPDATE help_requests SET resolved = 1 WHERE id = ?', data.id);
  return json({ ok: true });
}

// A fixed problem is deleted. If it happens again, it comes back.
export async function resolveProblem({ db, data }) {
  if (!Number.isInteger(data.id)) throw new RequestError(400, 'Choose a problem.');
  await db.run('DELETE FROM site_problems WHERE id = ?', data.id);
  return json({ ok: true });
}
