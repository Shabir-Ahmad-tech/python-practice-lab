import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { createVercelApi } from '../api/index.mjs';
import { openDatabase } from './database.mjs';

const { lessons } = JSON.parse(await readFile(new URL('../curriculum/catalog.json', import.meta.url), 'utf8'));
const freeLesson = lessons.findLast(lesson => lesson.free).day;
const lockedLesson = lessons.at(-1).day;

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
  assert.equal((await request('catalog')).body.lessons.length, lessons.length);
  assert.equal((await request('lesson', undefined, '', { day: freeLesson })).body.lesson.day, freeLesson);
  assert.equal((await request('lesson', undefined, '', { day: lockedLesson })).status, 401);
  assert.equal((await request('signup', {})).status, 503);

  env.TURSO_DATABASE_URL = ':memory:';
  env.TURSO_AUTH_TOKEN = 'local-test';
  env.ADMIN_SETUP_CODE = 'temporary-test-owner-code';
  for (const file of ['0000_practice_lab.sql', '0001_learner_accounts.sql', '0002_account_details.sql', '0003_owner_reporting.sql', '0004_quiz_results.sql']) {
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
    assert.equal((await request('lesson', undefined, student.cookie, { day: lockedLesson })).body.lesson.day, lockedLesson);
    assert.equal((await request('profile', { displayName: 'A Learner', birthDate: '2000-05-11' }, student.cookie)).status, 200);
    assert.equal((await request('save', { activity: '1:ex-1', draft: 'private', status: 'passed' }, student.cookie)).status, 200);
    assert.equal((await request('submit', { activity: '1:ex-1', text: 'print(42)' }, student.cookie)).status, 404);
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
    assert.equal(dashboard.lessons.length, lessons.length);
    assert.doesNotMatch(JSON.stringify(dashboard), /2000-05-11|private|password/);
  } finally { database.close(); }
});
