import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { createVercelApi } from '../api/index.mjs';
import { openDatabase } from '../vercel/database.mjs';

test('Vercel route works as a guest and scopes the database to signed-in learners', async () => {
  const env = {};
  const database = openDatabase({ TURSO_DATABASE_URL: ':memory:' });
  const api = createVercelApi(env, () => database);
  const origin = 'https://practice.example';
  const request = async (action, body, cookie, params = {}) => {
    const url = new URL('/api/index', origin);
    url.search = new URLSearchParams({ ...params, labAction: action });
    const response = await api.fetch(new Request(url, {
      method: body ? 'POST' : 'GET', body: body ? JSON.stringify(body) : undefined,
      headers: { Origin: origin, 'Content-Type': 'application/json', ...(cookie ? { Cookie: cookie } : {}) },
    }));
    return { status: response.status, body: await response.json(), cookie: response.headers.get('Set-Cookie')?.split(';')[0] };
  };
  assert.deepEqual((await request('me')).body, { user: null });
  assert.equal((await request('catalog')).body.length, 36);
  assert.equal((await request('lesson', undefined, '', { day: 3 })).body.lesson.day, 3);
  assert.equal((await request('lesson', undefined, '', { day: 4 })).status, 401);
  assert.equal((await request('review')).body.signedIn, false);
  assert.equal((await request('signup', {})).status, 503);

  env.TURSO_DATABASE_URL = ':memory:';
  env.TURSO_AUTH_TOKEN = 'local-test';
  env.ADMIN_SETUP_CODE = 'temporary-test-owner-code';
  for (const file of ['0000_practice_lab.sql', '0001_learner_accounts.sql', '0002_account_details.sql', '0003_owner_reporting.sql', '0004_quiz_results.sql', '0005_review_cards.sql', '0006_coding_review_cards.sql', '0007_learning_evidence.sql']) {
    const migration = await readFile(new URL('../drizzle/' + file, import.meta.url), 'utf8');
    await database.batch(migration.split('--> statement-breakpoint').map(sql => sql.trim()), 'write');
  }

  try {
    const password = 'local-test-password';
    const owner = await request('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner', password });
    assert.equal(owner.status, 200, JSON.stringify(owner.body));
    const student = await request('signup', { username: 'student', password });
    const peer = await request('signup', { username: 'peer', password });
    assert.equal(student.status, 200);
    assert.equal(peer.status, 200);
    assert.equal((await request('lesson', undefined, student.cookie, { day: 36 })).body.lesson.day, 36);
    const quiz = await request('quiz', { answers: Array(15).fill(0) }, student.cookie, { day: 4 });
    assert.equal(quiz.status, 200);
    assert.ok(quiz.body.reviewCount > 0);
    assert.equal((await request('review', undefined, peer.cookie)).body.pending, 0);
    await database.execute('UPDATE review_cards SET due_day = 1');
    const review = await request('review', undefined, student.cookie);
    assert.equal(review.body.due.length, 3);
    const assessment = { id: review.body.due[0].id, recalled: true };
    assert.equal((await request('review', assessment, peer.cookie)).status, 409);
    assert.equal((await request('review', assessment, student.cookie)).body.completed, 1);
    assert.equal((await request('review', assessment, student.cookie)).status, 409);
    assert.equal((await request('profile', { displayName: 'A Learner', birthDate: '2000-05-11' }, student.cookie)).status, 200);
    assert.equal((await request('save', { activity: '1:practice', draft: 'private', status: 'passed' }, student.cookie)).status, 200);
    assert.equal((await request('submit', { activity: '1:practice', text: 'print(42)' }, student.cookie)).status, 404);
    assert.equal((await request('me', undefined, student.cookie)).body.user.birthDate, '2000-05-11');
    assert.equal((await request('me', undefined, student.cookie)).body.user.currentStreak, 1);
    assert.deepEqual((await request('work', undefined, peer.cookie)).body, {});
    assert.equal((await request('owner', undefined, peer.cookie)).status, 403);
    assert.equal((await request('certificate', {}, student.cookie)).status, 409);
    const dashboard = (await request('owner', undefined, owner.cookie)).body;
    assert.equal(dashboard.totalAccounts, 2);
    assert.equal(dashboard.signedInAccounts, 2);
    assert.equal(dashboard.learners.find(learner => learner.username === 'student').displayName, 'A Learner');
    assert.equal(dashboard.trend.length, 14);
    assert.equal(dashboard.trend.reduce((sum, entry) => sum + entry.completions, 0), 1);
    assert.equal(dashboard.lessons.length, 36);
    assert.doesNotMatch(JSON.stringify(dashboard), /2000-05-11|private|password/);
  } finally { database.close(); }
});
