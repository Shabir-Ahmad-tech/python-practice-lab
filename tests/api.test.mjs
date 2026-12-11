import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, stat } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join as joinPath } from 'node:path';
import test from 'node:test';
import { createApi } from '../api/index.mjs';
import { certificatePlan, lessonPlan } from '../backend/course.mjs';
import { openDatabase, setupDatabase } from '../backend/database.mjs';
import { backUp, restore } from '../scripts/backup.mjs';
import { currentOwner, setOwner } from '../scripts/owner.mjs';

const catalogData = JSON.parse(await readFile(new URL('../curriculum/catalog.json', import.meta.url), 'utf8'));
const freeLesson = catalogData.lessons.findLast(lesson => lesson.free).day;
const lockedLesson = catalogData.lessons.find(lesson => !lesson.free).day;
const freeQuiz = catalogData.chapters[0].quiz;
const lockedQuiz = catalogData.chapters.at(-1).quiz;
const quizLength = 10;
const password = 'test-password-123';
const origin = 'https://practice.example';
const configured = { TURSO_DATABASE_URL: ':memory:', TURSO_AUTH_TOKEN: 'local-test' };

// A site with its own empty database. `api` sends one request and returns the parsed answer.
async function site(t) {
  const database = openDatabase(configured);
  t.after(() => database.close());
  await setupDatabase(database);
  const server = createApi(configured, () => database);
  return { database, server, api: apiClient(server) };
}

const apiClient = server => async (path, body, cookie, headers = {}) => {
  const response = await server.fetch(new Request(`${origin}/api/${path}`, {
    method: body === undefined ? 'GET' : 'POST',
    body: body === undefined ? undefined : JSON.stringify(body),
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': '192.0.2.1', ...(cookie ? { Cookie: cookie } : {}), ...headers },
  }));
  return { status: response.status, data: await response.json(), cookie: response.headers.get('Set-Cookie')?.split(';')[0] };
};

// The owner is never created over the web.
async function addOwner({ database, api }) {
  await setOwner(database, 'owner', password);
  return api('login', { username: 'owner', password });
}

test('Guests can study before a database is connected', async () => {
  const server = createApi({});
  const api = apiClient(server);
  assert.deepEqual((await api('me')).data, { user: null });
  assert.equal((await api('catalog')).data.lessons.length, catalogData.lessons.length);
  assert.equal((await api(`lesson?day=${freeLesson}`)).data.lesson.day, freeLesson);
  assert.equal((await api(`lesson?day=${lockedLesson}`)).status, 401);
  assert.equal((await api('signup', {})).status, 503);
  // Vercel passes the action as a parameter.
  const rewritten = await server.fetch(new Request(`${origin}/api/index?labAction=lesson&day=${freeLesson}`));
  assert.equal((await rewritten.json()).lesson.day, freeLesson);
});

test('Setting up the database again keeps what older versions saved', async t => {
  const { database, api } = await site(t);
  await database.execute("INSERT INTO users(id,username,password,joined) VALUES (900,'legacy','unneeded',1)");
  await database.execute("INSERT INTO work(user_id,activity,draft,status,class_status) VALUES (900,'1:ex-1','legacy draft','passed','passed')");
  await setupDatabase(database);
  assert.equal((await database.execute('SELECT draft FROM work WHERE user_id = 900')).rows[0].draft, 'legacy draft');
  const owner = await addOwner({ database, api });
  const report = (await api('owner', undefined, owner.cookie)).data;
  assert.equal(report.learners[0].createdAt, null);
  assert.deepEqual(report.learners[0].startedDayNumbers, [1]);
  assert.deepEqual(report.lessons[0], { day: 1, started: 1, completed: 0 });
});

test('Hosted site gates lessons and keeps personal details out of the owner dashboard', async t => {
  const { database, server, api } = await site(t);
  const catalog = await api('catalog');
  assert.equal(catalog.status, 200);
  assert.equal(catalog.data.lessons.length, catalogData.lessons.length);
  assert.equal(catalog.data.lessons.some(lesson => 'cards' in lesson || lesson.tasks.some(task => 'starter' in task)), false);
  assert.equal((await api(`lesson?day=${freeLesson}`)).data.lesson.day, freeLesson);
  assert.equal((await api(`lesson?day=${lockedLesson}`)).status, 401);
  // Shared content may be cached and revalidated; anything behind sign-in must never be.
  for (const path of ['catalog', `lesson?day=${freeLesson}`]) {
    const read = headers => server.fetch(new Request('https://practice.example/api/' + path, { headers }));
    const response = await read({});
    assert.match(response.headers.get('Cache-Control'), /^public, max-age=0/);
    assert.equal((await read({ 'If-None-Match': `W/${response.headers.get('ETag')}` })).status, 304);
    assert.equal((await read({ 'If-None-Match': '"old"' })).status, 200);
  }
  assert.equal((await api(`lesson?day=${lockedLesson}`)).status, 401);
  assert.equal((await api('lesson?day=9999')).status, 404);
  assert.equal((await api('owner')).status, 401);
  assert.equal((await api('owner-setup', { code: 'any', username: 'owner', password })).status, 404);
  const owner = await addOwner({ database, api });
  assert.equal(owner.status, 200);
  assert.equal((await api('profile', { displayName: '', birthDate: '', ownerEmail: 'owner@example.com' }, owner.cookie)).status, 200);
  assert.equal((await api('login', { username: 'OWNER@example.com', password })).status, 200);
  const student = await api('signup', { username: 'student', password });
  const peer = await api('signup', { username: 'peer', password });
  assert.equal(student.status, 200);
  assert.equal(peer.status, 200);
  assert.equal((await api(`lesson?day=${lockedLesson}`, undefined, student.cookie)).data.lesson.day, lockedLesson);
  for (const path of ['me', `lesson?day=${lockedLesson}`]) {
    const response = await server.fetch(new Request('https://practice.example/api/' + path, { headers: { Cookie: student.cookie } }));
    assert.equal(response.headers.get('Cache-Control'), 'no-store');
  }
  assert.deepEqual((await api('me', undefined, student.cookie)).data.work, {});
  assert.deepEqual((await api('owner', undefined, student.cookie)).data, (await api('no-such-page', undefined, student.cookie)).data);
  const quiz = await api(`quiz?day=${freeQuiz}`);
  assert.equal(quiz.data.questions.length, quizLength);
  assert.ok(quiz.data.questions.every(question => !Object.hasOwn(question, 'correct')));
  assert.equal((await api(`quiz?day=${lockedQuiz}`)).status, 401);
  const firstAttempt = await api(`quiz?day=${lockedQuiz}`, { answers: Array(quizLength).fill(0) }, student.cookie);
  assert.equal(firstAttempt.status, 200);
  assert.equal(firstAttempt.data.record.bestScore, firstAttempt.data.score);
  const correctAnswers = firstAttempt.data.results.map(result => result.correctIndex);
  const secondAttempt = await api(`quiz?day=${lockedQuiz}`, { answers: correctAnswers }, student.cookie);
  assert.deepEqual(secondAttempt.data.record, { attempts: 2, bestScore: quizLength, lastScore: quizLength });
  assert.equal((await api(`quiz?day=${lockedQuiz}`, undefined, peer.cookie)).data.record, null);
  assert.equal((await api('class', undefined, owner.cookie)).status, 404);
  for (const removed of ['invite', 'join', 'submit']) assert.equal((await api(removed, {}, owner.cookie)).status, 404);
  assert.equal((await api('profile', { displayName: 'Learner', birthDate: '2024-02-31' }, student.cookie)).status, 400);
  assert.equal((await api('profile', { displayName: ' Learner ', birthDate: '2000-02-29' }, student.cookie)).status, 200);
  let me = (await api('me', undefined, student.cookie)).data.user;
  assert.equal(me.displayName, 'Learner');
  assert.equal(me.birthDate, '2000-02-29');
  assert.equal(me.currentStreak, 0);
  assert.equal((await api('avatar', { avatar: 'data:image/svg+xml,<svg/>' }, student.cookie)).status, 400);
  const avatar = 'data:image/jpeg;base64,/9j//9k=';
  assert.equal((await api('avatar', { avatar }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, student.cookie)).data.user.avatar, avatar);
  const learnerWithAvatar = (await api('owner', undefined, owner.cookie)).data.learners.find(item => item.username === 'student');
  assert.equal(learnerWithAvatar.hasAvatar, true);
  assert.equal('avatar' in learnerWithAvatar, false);
  assert.equal((await api('owner-picture?username=student', undefined, student.cookie)).status, 404);
  const request = new Request('https://practice.example/api/owner-picture?username=student', { headers: { Cookie: owner.cookie } });
  const image = await server.fetch(request);
  assert.equal(image.headers.get('Content-Type'), 'image/jpeg');
  assert.deepEqual(new Uint8Array(await image.arrayBuffer()), new Uint8Array([255, 216, 255, 255, 217]));
  assert.equal((await api('avatar', { avatar: '' }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, student.cookie)).data.user.avatar, '');
  assert.equal((await api('save', { activity: '2:ex-1', draft: 'private draft' }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, student.cookie)).data.user.currentStreak, 0);
  assert.equal((await api('save', { activity: '2:ex-1', draft: 'private draft', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('save', { activity: '2:ex-1', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('import', { records: [{ activity: catalogData.finalProject, status: 'passed' }] }, student.cookie)).status, 403);
  me = (await api('me', undefined, student.cookie)).data.user;
  assert.equal(me.currentStreak, 1);
  assert.equal(me.longestStreak, 1);
  assert.deepEqual((await api('me', undefined, peer.cookie)).data.work, {});
  assert.equal((await api('save', { activity: '3:ex-1', draft: 'foreign origin' }, student.cookie, { Origin: 'https://elsewhere.example' })).status, 403);
  const second = await api('login', { username: 'student', password });
  const snapshot = (await api('owner', undefined, owner.cookie)).data;
  assert.equal(snapshot.totalAccounts, 2);
  assert.equal(snapshot.signedInAccounts, 2);
  assert.equal(snapshot.activeThisWeek, 2);
  assert.equal(snapshot.totalSignIns, 3);
  assert.equal(snapshot.certificatesIssued, 0);
  const learner = snapshot.learners.find(item => item.username === 'student');
  assert.equal(learner.displayName, 'Learner');
  assert.equal(learner.signIns, 2);
  assert.equal(learner.completedDays, 0);
  assert.equal(learner.completedActivities, 1);
  assert.deepEqual(learner.startedDayNumbers, [2]);
  assert.equal(learner.signedIn, true);
  assert.equal(learner.active, true);
  assert.equal(learner.finalProjectComplete, false);
  assert.equal(learner.certificateIssuedAt, null);
  assert.ok(learner.createdAt > 0);
  assert.match(learner.lastStudyDay, /^\d{4}-\d{2}-\d{2}$/);
  assert.equal(snapshot.trend.length, 14);
  const trendSum = metric => snapshot.trend.reduce((sum, entry) => sum + entry[metric], 0);
  assert.equal(trendSum('signIns'), 3);
  assert.equal(trendSum('newLearners'), 2);
  assert.equal(trendSum('completions'), 1);
  assert.equal(trendSum('activeLearners'), 1);
  assert.doesNotMatch(JSON.stringify(snapshot), /private draft|2000-02-29|password|birthDate/);
  assert.equal((await api('password', { currentPassword: 'wrong', newPassword: 'new-password-234' }, student.cookie)).status, 401);
  assert.equal((await api('password', { currentPassword: password, newPassword: 'new-password-234' }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, second.cookie)).data.user, null);
  assert.ok((await api('me', undefined, student.cookie)).data.user);
  assert.equal((await api('login', { username: 'student', password: 'new-password-234' })).status, 200);
});

test('Certificates need every core exercise and stay the same after issuing', async t => {
  const { database, api } = await site(t);
  const owner = await addOwner({ database, api });
  const learner = await api('signup', { username: 'learner', password });
  assert.equal((await api('certificate')).status, 401);
  assert.deepEqual((await api('certificate', undefined, learner.cookie)).data, { eligible: false, certificate: null });
  assert.equal((await api('profile', { displayName: 'Award Recipient', birthDate: '' }, learner.cookie)).status, 200);
  // Everything in the plan except the last exercise. Bonus exercises and specializations are not in it.
  const last = certificatePlan.at(-1);
  await database.batch(certificatePlan.slice(0, -1).map(activity => ({
    sql: "INSERT INTO work(user_id,activity,status) SELECT id, ?, 'passed' FROM users WHERE username = 'learner'", args: [activity],
  })), 'write');
  assert.equal((await api('certificate', {}, learner.cookie)).status, 409);
  assert.equal((await api('save', { activity: last, status: 'passed' }, learner.cookie)).status, 200);
  assert.deepEqual((await api('certificate', undefined, learner.cookie)).data, { eligible: true, certificate: null });
  const issued = await api('certificate', {}, learner.cookie);
  assert.equal(issued.data.certificate.displayName, 'Award Recipient');
  assert.match(issued.data.certificate.code, /^PPL-[A-F0-9]{16}$/);
  assert.equal((await api('profile', { displayName: 'New Name', birthDate: '' }, learner.cookie)).status, 200);
  assert.deepEqual((await api('certificate', {}, learner.cookie)).data, issued.data);
  const stats = (await api('owner', undefined, owner.cookie)).data;
  assert.equal(stats.certificatesIssued, 1);
  const days = lessonPlan.filter(lesson => lesson.certificate).map(lesson => lesson.day);
  const [report] = stats.learners;
  assert.deepEqual(report.completedDayNumbers, days);
  assert.deepEqual(report.startedDayNumbers, days);
  assert.equal(report.completedActivities, certificatePlan.length);
  assert.equal(report.finalProjectComplete, true);
  assert.equal(report.certificateIssuedAt, issued.data.certificate.issuedAt);
});

test('Hosted sign-in: one answer for mismatches, per-account throttle, and sign-out that always works', async t => {
  const { database, server, api } = await site(t);
  const learner = await api('signup', { username: '  learner ', password });
  assert.equal(learner.status, 200);
  assert.equal((await api('login', { username: 'LEARNER', password })).status, 200);
  assert.deepEqual((await api('login', { username: 'learner', password: 'short' })).data, { error: 'Sign-in details did not match.' });
  assert.equal((await api('login', { username: 'learner', password: '' })).status, 400);
  assert.equal((await api('signup', { username: 'spaces', password: ' '.repeat(12) })).status, 400);

  for (let attempt = 1; attempt < 8; attempt++) {
    assert.equal((await api('login', { username: 'learner', password: 'wrong-password' }, '', { 'X-Forwarded-For': `198.51.100.${attempt}` })).status, 401);
  }
  const locked = await api('login', { username: 'learner', password }, '', { 'X-Forwarded-For': '203.0.113.9' });
  assert.equal(locked.status, 429);

  const expired = await api('certificate', undefined, 'pythonlab=' + 'a'.repeat(64));
  assert.equal(expired.status, 401);
  assert.equal(expired.data.code, 'signin_required');
  assert.match(expired.cookie, /^pythonlab=$/);
  const signedOut = await api('logout', {}, 'pythonlab=' + 'a'.repeat(64));
  assert.equal(signedOut.status, 200);
  assert.match(signedOut.cookie, /^pythonlab=$/);
  assert.equal((await api('logout', {})).status, 200);
});

test('Recovery codes and reset links work once, expire, and never unlock the owner account', async t => {
  const { database, server, api } = await site(t);
  // Each call comes from its own address, so the per-address limit stays out of the way.
  let address = 0;
  const recover = (username, code, newPassword = 'recovered-password') =>
    api('recover', { username, code, newPassword }, '', { 'X-Forwarded-For': `198.51.100.${++address}` });
  const owner = await addOwner({ database, api });
  const learner = await api('signup', { username: 'learner', password, admin: 1 });
  await api('signup', { username: 'other', password });
  const first = learner.data.recoveryCode;
  const me = (await api('me', undefined, learner.cookie)).data.user;
  assert.equal(me.admin, false);
  assert.equal(me.hasRecoveryCode, true);
  const stored = (await database.execute('SELECT token FROM account_recovery')).rows;
  assert.ok(stored.every(row => /^[a-f0-9]{64}$/.test(row.token)));

  assert.equal((await recover('learner', 'AAAA-AAAA-AAAA-AAAA-AAAA')).status, 401);
  assert.equal((await recover('other', first)).status, 401);
  assert.equal((await recover('learner', first, 'short')).status, 400);
  for (let attempt = 0; attempt < 8; attempt++) await api('login', { username: 'learner', password: 'forgotten-one' });
  assert.equal((await api('login', { username: 'learner', password })).status, 429);
  const race = await Promise.all([recover('learner', first.toLowerCase().replaceAll('-', ' ')), recover('learner', first, 'the-other-password')]);
  assert.equal(race.filter(result => result.status === 200).length, 1);
  const winner = race.find(result => result.status === 200);
  assert.equal((await api('me', undefined, winner.cookie)).data.user.username, 'learner');
  assert.equal((await api('me', undefined, learner.cookie)).data.user, null);
  assert.equal((await recover('learner', first)).status, 401);

  assert.equal((await api('owner-reset', { username: 'other' }, winner.cookie)).status, 404);
  assert.equal((await api('owner-reset', { username: 'owner' }, owner.cookie)).status, 404);
  assert.equal((await api('recovery-code', { currentPassword: password }, owner.cookie)).status, 404);
  const link = (await api('owner-reset', { username: 'learner' }, owner.cookie)).data;
  await database.execute("UPDATE account_recovery SET expires = 1 WHERE kind = 'reset'");
  assert.equal((await recover('learner', link.code)).status, 401);
  const fresh = (await api('owner-reset', { username: 'learner' }, owner.cookie)).data;
  const reset = await recover('learner', fresh.code, 'password-from-link');
  assert.equal(reset.status, 200);
  assert.equal((await recover('learner', winner.data.recoveryCode)).status, 401);

  assert.equal((await api('recovery-code', { currentPassword: 'wrong-password' }, reset.cookie)).status, 401);
  const second = (await api('recovery-code', { currentPassword: 'password-from-link' }, reset.cookie)).data.recoveryCode;
  assert.equal((await recover('learner', reset.data.recoveryCode)).status, 401);
  const changed = await api('password', { currentPassword: 'password-from-link', newPassword: 'changed-password' }, reset.cookie);
  assert.equal((await recover('learner', second)).status, 401);
  assert.equal((await recover('learner', changed.data.recoveryCode)).status, 200);
});

test('Help requests and hard exercises reach the owner only', async t => {
  const { database, server, api } = await site(t);
  const owner = await addOwner({ database, api });
  const learner = await api('signup', { username: 'learner', password });
  const peer = await api('signup', { username: 'peer', password });
  const activity = '1:ex-1';
  assert.equal((await api('help', { activity, message: 'hi' })).status, 401);
  for (const cookie of [learner.cookie, learner.cookie, peer.cookie]) assert.equal((await api('attempt', { activity }, cookie)).status, 200);
  await api('save', { activity, status: 'passed' }, peer.cookie);
  await api('attempt', { activity }, peer.cookie);
  assert.equal((await api('attempt', { activity: '0:state' }, peer.cookie)).status, 400);
  assert.equal((await api('help', { activity, message: ' ' }, learner.cookie)).status, 400);
  for (let sent = 0; sent < 20; sent++) assert.equal((await api('help', { activity, message: 'Lost', code: 'prnt()' }, learner.cookie)).status, 200);
  assert.equal((await api('help', { activity, message: 'Lost' }, learner.cookie)).status, 429);
  const report = (await api('owner', undefined, owner.cookie)).data;
  assert.deepEqual(report.struggles, [{ activity, learners: 2, failures: 3, unsolved: 1 }]);
  assert.equal(report.helpRequests.length, 20);
  const { id, username, code } = report.helpRequests[0];
  assert.deepEqual([username, code], ['learner', 'prnt()']);
  assert.equal((await api('owner-resolve', { id }, learner.cookie)).status, 404);
  assert.equal((await api('owner-resolve', { id }, owner.cookie)).status, 200);
  assert.equal((await api('owner', undefined, owner.cookie)).data.helpRequests.length, 19);
});

test('Taking ownership back keeps progress and locks out the old owner', async t => {
  const { database, api } = await site(t);
  const owner = await addOwner({ database, api });
  const student = await api('signup', { username: 'student', password });
  await api('save', { activity: '1:ex-1', status: 'passed' }, student.cookie);
  await assert.rejects(setOwner(database, 'x', password), /3–30/);
  await assert.rejects(setOwner(database, 'owner', 'short'), /10–128/);
  await api('profile', { displayName: '', birthDate: '', ownerEmail: 'old@example.com' }, owner.cookie);
  await setOwner(database, 'Student', 'replacement-password');
  assert.equal(await currentOwner(database), 'student');
  assert.equal((await api('me', undefined, owner.cookie)).data.user, null);
  assert.equal((await api('login', { username: 'old@example.com', password })).status, 401);
  const former = await api('login', { username: 'owner', password });
  assert.equal((await api('owner', undefined, former.cookie)).status, 404);
  const taken = await api('login', { username: 'student', password: 'replacement-password' });
  assert.equal((await api('owner', undefined, taken.cookie)).status, 200);
  assert.equal((await api('me', undefined, taken.cookie)).data.work['1:ex-1'].status, 'passed');
});

test('Deleting an account erases everything about that person and nobody else', async t => {
  const { database, api } = await site(t);
  const owner = await addOwner({ database, api });
  const { rows: tables } = await database.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND sql LIKE '%user_id%'");
  assert.ok(tables.length >= 11);
  const traces = async id => {
    const found = [];
    for (const { name } of tables) {
      if ((await database.execute({ sql: `SELECT COUNT(*) AS total FROM ${name} WHERE user_id = ?`, args: [id] })).rows[0].total) found.push(name);
    }
    return found;
  };
  const idOf = async username => (await database.execute({ sql: 'SELECT id FROM users WHERE username = ?', args: [username] })).rows[0]?.id;
  const join = async username => {
    const learner = await api('signup', { username, password });
    await api('attempt', { activity: '1:ex-1' }, learner.cookie);
    await api('save', { activity: '1:ex-1', draft: 'x', status: 'passed' }, learner.cookie);
    await api('help', { activity: '1:ex-1', message: 'Help' }, learner.cookie);
    await api('avatar', { avatar: '' }, learner.cookie);
    await api(`quiz?day=${freeQuiz}`, { answers: Array(quizLength).fill(0) }, learner.cookie);
    const id = await idOf(username);
    await database.execute({ sql: 'INSERT INTO certificates(user_id,code,display_name,issued_at) VALUES (?,?,?,1)', args: [id, username, username] });
    assert.equal((await traces(id)).length, tables.length, 'the test covers every table');
    return { ...learner, id };
  };
  const leaver = await join('leaver');
  const removed = await join('removed');
  const stays = await join('stays');

  assert.equal((await api('delete-account', { currentPassword: password })).status, 401);
  assert.equal((await api('delete-account', { currentPassword: 'wrong-password' }, leaver.cookie)).status, 401);
  assert.equal((await api('delete-account', { currentPassword: password }, owner.cookie)).status, 404);
  assert.ok(await idOf('leaver'));
  const left = await api('delete-account', { currentPassword: password }, leaver.cookie);
  assert.deepEqual([left.status, left.cookie], [200, 'pythonlab=']);
  assert.deepEqual([await idOf('leaver'), await traces(leaver.id)], [undefined, []]);
  assert.equal((await api('me', undefined, leaver.cookie)).data.user, null);
  assert.equal((await api('login', { username: 'leaver', password })).status, 401);

  assert.equal((await api('owner-delete', { username: 'removed' }, stays.cookie)).status, 404);
  for (const username of ['owner', 'nobody', null]) assert.equal((await api('owner-delete', { username }, owner.cookie)).status, 404);
  assert.equal((await api('owner-delete', { username: 'removed' }, owner.cookie)).status, 200);
  assert.deepEqual([await idOf('removed'), await traces(removed.id)], [undefined, []]);

  assert.equal((await traces(stays.id)).length, tables.length);
  assert.deepEqual((await api('owner', undefined, owner.cookie)).data.learners.map(learner => learner.username), ['stays']);
  // The username is free again, and the new account starts empty.
  const again = await api('signup', { username: 'leaver', password });
  assert.deepEqual((await api('me', undefined, again.cookie)).data.work, {});
});

test('Counts of sign-in attempts are deleted once they are over', async t => {
  const { database, api } = await site(t);
  await api('signup', { username: 'learner', password });
  await api('login', { username: 'learner', password: 'wrong-password' }, '', { 'X-Forwarded-For': '198.51.100.7' });
  const total = async () => (await database.execute('SELECT COUNT(*) AS total FROM attempt_windows')).rows[0].total;
  assert.equal(await total(), 3);
  // Signing in keeps counts that are still running, for both the ten- and fifteen-minute kinds.
  await api('signup', { username: 'second', password }, '', { 'X-Forwarded-For': '198.51.100.8' });
  assert.equal(await total(), 4);
  await database.execute('UPDATE attempt_windows SET period = period - 1');
  await api('login', { username: 'second', password }, '', { 'X-Forwarded-For': '198.51.100.9' });
  assert.equal(await total(), 1);
});

test('Broken pages are counted for the owner, without saying who saw them', async t => {
  const { database, api } = await site(t);
  const owner = await addOwner({ database, api });
  const learner = await api('signup', { username: 'learner', password });
  const problem = { page: '/lesson/3', message: 'TypeError: x is not a function', browser: 'Safari 26 on iPhone or iPad' };
  for (const cookie of ['', learner.cookie]) assert.equal((await api('problem', problem, cookie)).status, 200);
  for (const bad of [{}, { page: '/', message: ' ' }, { page: 'javascript:x', message: 'x' }, { page: 4, message: 'x' }]) assert.equal((await api('problem', bad)).status, 400);
  const problems = async () => (await api('owner', undefined, owner.cookie)).data.problems;
  const [{ id, lastSeen, ...found }, ...others] = await problems();
  assert.deepEqual([found, others, lastSeen > 1e9], [{ ...problem, total: 2 }, [], true]);
  assert.equal((await api('owner-problem', { id }, learner.cookie)).status, 404);
  assert.equal((await api('owner-problem', { id }, owner.cookie)).status, 200);
  assert.deepEqual(await problems(), []);
  // One visitor cannot flood the list, and reports never use up sign-in attempts.
  for (let sent = 0; sent < 40; sent++) assert.equal((await api('problem', { page: '/', message: `Problem ${sent}` })).status, 200);
  assert.ok((await problems()).length <= 20);
  assert.equal((await api('login', { username: 'learner', password })).status, 200);
});

test('The owner dashboard opens before the error table has been added', async t => {
  const { database, api } = await site(t);
  const owner = await addOwner({ database, api });
  await database.execute('DROP TABLE site_problems');
  const report = await api('owner', undefined, owner.cookie);
  assert.deepEqual([report.status, report.data.problems], [200, null]);
});

test('A backup holds everything, and restores into an empty database only', async t => {
  const { database, api } = await site(t);
  const folder = await mkdtemp(joinPath(tmpdir(), 'lab-backup-'));
  t.after(() => rm(folder, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }));
  await addOwner({ database, api });
  const learner = await api('signup', { username: 'learner', password });
  await api('profile', { displayName: 'Zoë 🐍', birthDate: '' }, learner.cookie);
  await api('save', { activity: '1:ex-1', draft: 'print("hi")\n', status: 'passed' }, learner.cookie);
  await api('help', { activity: '1:ex-1', message: 'Help' }, learner.cookie);
  await database.batch(Array.from({ length: 450 }, (_, index) => ({ sql: "INSERT INTO account_events(user_id,kind,occurred_at) VALUES (2,'login',?)", args: [index] })), 'write');

  const file = joinPath(folder, 'copies', 'copy.sqlite3');
  const counts = await backUp(database, file);
  assert.deepEqual([counts.users, counts.work, counts.help_requests, counts.sessions], [2, 1, 1, undefined]);
  assert.ok(counts.account_events > 450);
  await assert.rejects(backUp(database, file), /already exists/);
  await assert.rejects(restore(file, database), /already has data/);
  await assert.rejects(restore(joinPath(folder, 'missing.sqlite3'), database), /no file/);

  const fresh = openDatabase(configured);
  t.after(() => fresh.close());
  assert.deepEqual(await restore(file, fresh), counts);
  const restored = apiClient(createApi(configured, () => fresh));
  const { cookie, status } = await restored('login', { username: 'learner', password });
  assert.equal(status, 200, 'the same password still works');
  const { user, work } = (await restored('me', undefined, cookie)).data;
  assert.deepEqual([user.displayName, work['1:ex-1'].draft, work['1:ex-1'].status], ['Zoë 🐍', 'print("hi")\n', 'passed']);

  // A copy that cannot be complete leaves no file behind.
  await database.execute('CREATE TABLE from_the_future (id INTEGER PRIMARY KEY)');
  const second = joinPath(folder, 'second.sqlite3');
  await assert.rejects(backUp(database, second), /does not know: from_the_future/);
  await assert.rejects(stat(second));
});
