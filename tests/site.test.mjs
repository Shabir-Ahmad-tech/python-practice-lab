import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import test from 'node:test';
import worker from '../dist/server/index.js';
import { createSiteWorker } from '../backend/site_worker.mjs';

function database() {
  const sqlite = new DatabaseSync(':memory:');
  sqlite.exec(readFileSync(new URL('../drizzle/0000_practice_lab.sql', import.meta.url), 'utf8'));
  sqlite.exec("INSERT INTO users (id,username,password,joined) VALUES (900,'legacy','unneeded',1)");
  sqlite.exec("INSERT INTO work (user_id,activity,draft,status,class_status) VALUES (900,'1:exercise-1','legacy draft','passed','passed')");
  for (const file of ['0001_learner_accounts.sql', '0002_account_details.sql', '0003_owner_reporting.sql', '0004_quiz_results.sql', '0005_review_cards.sql', '0006_coding_review_cards.sql', '0007_learning_evidence.sql']) {
    const upgrade = readFileSync(new URL('../drizzle/' + file, import.meta.url), 'utf8');
    sqlite.exec(upgrade);
    sqlite.exec(upgrade);
  }
  assert.equal(sqlite.prepare('SELECT draft FROM work WHERE user_id=900').get().draft, 'legacy draft');
  return {
    prepare(sql) {
      return { bind(...values) {
        const statement = sqlite.prepare(sql);
        return {
          first: async field => {
            const row = statement.get(...values);
            return row && field ? row[field] : row ?? null;
          },
          run: async () => statement.run(...values),
          all: async () => ({ results: statement.all(...values) }),
        };
      } };
    },
    async batch(statements) {
      sqlite.exec('BEGIN');
      try {
        for (const statement of statements) await statement.run();
        sqlite.exec('COMMIT');
      } catch (error) {
        sqlite.exec('ROLLBACK');
        throw error;
      }
    },
  };
}

function apiClient(site, env) {
  const origin = 'https://practice.example';
  return async (path, body, cookie, headers = {}) => {
    const request = new Request(`${origin}/api/${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      body: body === undefined ? undefined : JSON.stringify(body),
      headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': '192.0.2.1', ...(cookie ? { Cookie: cookie } : {}), ...headers },
    });
    const response = await site.fetch(request, env);
    return { status: response.status, data: await response.json(), cookie: response.headers.get('Set-Cookie')?.split(';')[0] };
  };
}

test('Assessment belongs to the saved draft and changes clear completion', async () => {
  const api = apiClient(worker, { DB: database() });
  const learner = await api('signup', { username: 'evidence', password: 'test-password-123' });
  const record = { activity: '1:project', draft: 'print(24)', status: 'passed', assessment: { kind: 'tests', checks: 2, hintUsed: true } };
  assert.equal((await api('save', record, learner.cookie)).status, 200);
  let work = (await api('work', undefined, learner.cookie)).data['1:project'];
  assert.equal(work.assessment.kind, 'tests');
  assert.equal(work.assessment.source, 'browser');
  assert.equal(work.assessment.hintUsed, true);
  await api('save', { activity: '1:project', draft: record.draft }, learner.cookie);
  assert.equal((await api('work', undefined, learner.cookie)).data['1:project'].status, 'passed');
  await api('save', { activity: '1:project', draft: 'broken(' }, learner.cookie);
  work = (await api('work', undefined, learner.cookie)).data['1:project'];
  assert.equal(work.status, '');
  assert.equal(work.assessment, null);
  record.assessment.checks = -1;
  assert.equal((await api('save', record, learner.cookie)).status, 400);
});

test('Hosted site serves the icon module required by the interface', async () => {
  const response = await worker.fetch(new Request('https://practice.example/icons.js'), {});
  assert.equal(response.status, 200);
  assert.match(response.headers.get('Content-Type'), /javascript/);
  assert.match(await response.text(), /export function icon/);
});

test('Hosted site gates lessons and keeps personal details out of the owner dashboard', async () => {
  const env = { DB: database(), ADMIN_SETUP_CODE: 'one-time-test-code' };
  const api = apiClient(worker, env);
  const guest = apiClient(worker, {});
  const password = 'test-password-123';
  const catalog = await guest('catalog');
  assert.equal(catalog.status, 200);
  assert.equal(catalog.data.length, 36);
  assert.equal(catalog.data[3].tasks.some(task => 'starter' in task), false);
  assert.equal((await guest('lesson?day=3')).data.lesson.day, 3);
  assert.equal((await guest('lesson?day=4')).status, 401);
  assert.equal((await api('lesson?day=4')).status, 401);
  assert.equal((await api('lesson?day=400')).status, 404);
  assert.equal((await api('owner')).status, 401);
  for (const asset of ['/course.json', '/ai-course.json', '/lesson-content-2.js', '/curriculum/lessons.json']) {
    assert.equal((await worker.fetch(new Request('https://practice.example' + asset), env)).status, 404);
  }
  assert.equal((await api('owner-setup', { code: 'incorrect', username: 'owner', password })).status, 403);
  const owner = await api('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner', password });
  assert.equal(owner.status, 200);
  assert.equal((await api('profile', { displayName: '', birthDate: '', ownerEmail: 'owner@example.com' }, owner.cookie)).status, 200);
  assert.equal((await api('login', { username: 'OWNER@example.com', password })).status, 200);
  assert.equal((await api('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner2', password })).status, 409);
  const student = await api('signup', { username: 'student', password });
  const peer = await api('signup', { username: 'peer', password });
  assert.equal(student.status, 200);
  assert.equal(peer.status, 200);
  assert.equal((await api('lesson?day=4', undefined, student.cookie)).data.lesson.day, 4);
  assert.equal((await api('owner', undefined, student.cookie)).status, 403);
  const quiz = await guest('quiz?day=1');
  assert.equal(quiz.data.questions.length, 15);
  assert.ok(quiz.data.questions.every(question => !Object.hasOwn(question, 'correct')));
  assert.equal((await guest('quiz?day=4')).status, 401);
  const firstAttempt = await api('quiz?day=4', { answers: Array(15).fill(0) }, student.cookie);
  assert.equal(firstAttempt.status, 200);
  assert.equal(firstAttempt.data.record.bestScore, firstAttempt.data.score);
  const correctAnswers = firstAttempt.data.results.map(result => result.correctIndex);
  const secondAttempt = await api('quiz?day=4', { answers: correctAnswers }, student.cookie);
  assert.deepEqual(secondAttempt.data.record, { attempts: 2, bestScore: 15, lastScore: 15 });
  assert.equal((await api('quiz?day=4', undefined, peer.cookie)).data.record, null);
  const reviewBefore = await api('review', undefined, student.cookie);
  assert.equal(reviewBefore.status, 200);
  assert.ok(reviewBefore.data.pending > 0);
  assert.equal(reviewBefore.data.due.length, 0);
  await env.DB.prepare('UPDATE review_cards SET due_day = 0').bind().run();
  const review = await api('review', undefined, student.cookie);
  assert.ok(review.data.due.length > 0 && review.data.due.length <= 3);
  assert.ok(review.data.due[0].prompt);
  assert.deepEqual((await api('review', undefined, peer.cookie)).data.due, []);
  const recalled = await api('review', { id: review.data.due[0].id, recalled: true }, student.cookie);
  assert.equal(recalled.status, 200, JSON.stringify(recalled.data));
  assert.equal(recalled.data.completed, 1);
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
  assert.equal((await api('owner-picture?username=student', undefined, student.cookie)).status, 403);
  const request = new Request('https://practice.example/api/owner-picture?username=student', { headers: { Cookie: owner.cookie } });
  const image = await worker.fetch(request, env);
  assert.equal(image.headers.get('Content-Type'), 'image/jpeg');
  assert.deepEqual(new Uint8Array(await image.arrayBuffer()), new Uint8Array([255, 216, 255, 255, 217]));
  assert.equal((await api('avatar', { avatar: '' }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, student.cookie)).data.user.avatar, '');
  assert.equal((await api('save', { activity: '2:practice', draft: 'private draft' }, student.cookie)).status, 200);
  assert.equal((await api('me', undefined, student.cookie)).data.user.currentStreak, 0);
  assert.equal((await api('save', { activity: '2:practice', draft: 'private draft', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('save', { activity: '2:practice', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('import', { records: [{ activity: '36:project', status: 'passed' }] }, student.cookie)).status, 403);
  me = (await api('me', undefined, student.cookie)).data.user;
  assert.equal(me.currentStreak, 1);
  assert.equal(me.longestStreak, 1);
  assert.deepEqual((await api('work', undefined, peer.cookie)).data, {});
  assert.equal((await api('save', { activity: '3:practice', draft: 'foreign origin' }, student.cookie, { Origin: 'https://elsewhere.example' })).status, 403);
  const second = await api('login', { username: 'student', password });
  const snapshot = (await api('owner', undefined, owner.cookie)).data;
  assert.equal(snapshot.totalAccounts, 3);
  assert.equal(snapshot.signedInAccounts, 2);
  assert.equal(snapshot.activeThisWeek, 2);
  assert.equal(snapshot.totalSignIns, 3);
  assert.equal(snapshot.certificatesIssued, 0);
  const learner = snapshot.learners.find(item => item.username === 'student');
  assert.equal(learner.displayName, 'Learner');
  assert.equal(learner.signIns, 2);
  assert.equal(learner.completedDays, 0);
  assert.equal(learner.completedActivities, 1);
  assert.deepEqual(learner.startedDayNumbers, []);
  assert.equal(learner.signedIn, true);
  assert.equal(learner.active, true);
  assert.equal(learner.finalProjectComplete, false);
  assert.equal(learner.certificateIssuedAt, null);
  assert.ok(learner.createdAt > 0);
  assert.match(learner.lastStudyDay, /^\d{4}-\d{2}-\d{2}$/);
  const legacy = snapshot.learners.find(item => item.username === 'legacy');
  assert.equal(legacy.createdAt, null);
  assert.deepEqual(legacy.startedDayNumbers, [1]);
  assert.deepEqual(snapshot.lessons[0], { day: 1, started: 1, completed: 0 });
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
  const sandbox = await worker.fetch(new Request('https://practice.example/runner.html?cache=0'), env);
  assert.match(sandbox.headers.get('Content-Security-Policy'), /worker-src blob:/);
});

test('Certificates require all review activities and remain stable after issuing', async () => {
  const course = [1, 2].map(day => ({
    day,
    tasks: ['exercise-1', 'exercise-2', 'project'].map(id => ({ id, kind: 'python' })),
  }));
  const env = { DB: database(), ADMIN_SETUP_CODE: 'test-owner-setup' };
  const api = apiClient(createSiteWorker(course), env);
  const password = 'a-test-password';
  const owner = await api('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner', password });
  const learner = await api('signup', { username: 'learner', password });
  assert.equal((await api('certificate')).status, 401);
  assert.deepEqual((await api('certificate', undefined, learner.cookie)).data, { eligible: false, certificate: null });
  assert.equal((await api('profile', { displayName: 'Award Recipient', birthDate: '' }, learner.cookie)).status, 200);
  for (const day of course) {
    for (const { id } of day.tasks) {
      if (day.day === 2 && id === 'project') continue;
      assert.equal((await api('save', { activity: `${day.day}:${id}`, status: 'passed' }, learner.cookie)).status, 200);
    }
  }
  assert.equal((await api('certificate', {}, learner.cookie)).status, 409);
  assert.equal((await api('save', { activity: '2:project', status: 'passed' }, learner.cookie)).status, 200);
  assert.deepEqual((await api('certificate', undefined, learner.cookie)).data, { eligible: true, certificate: null });
  const issued = await api('certificate', {}, learner.cookie);
  assert.equal(issued.status, 200);
  assert.equal(issued.data.certificate.displayName, 'Award Recipient');
  assert.match(issued.data.certificate.code, /^PPL-[A-F0-9]{16}$/);
  assert.equal((await api('profile', { displayName: 'New Name', birthDate: '' }, learner.cookie)).status, 200);
  assert.deepEqual((await api('certificate', {}, learner.cookie)).data, issued.data);
  const stats = (await api('owner', undefined, owner.cookie)).data;
  assert.equal(stats.certificatesIssued, 1);
  const report = stats.learners.find(item => item.username === 'learner');
  assert.equal(report.completedDays, 2);
  assert.deepEqual(report.completedDayNumbers, [1, 2]);
  assert.deepEqual(report.startedDayNumbers, [1, 2]);
  assert.equal(report.completedActivities, 6);
  assert.equal(report.finalProjectComplete, true);
  assert.equal(report.certificateIssuedAt, issued.data.certificate.issuedAt);
});
