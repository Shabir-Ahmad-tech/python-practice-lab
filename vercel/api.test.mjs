import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { createVercelApi } from '../api/index.mjs';
import { openDatabase } from './database.mjs';

test('Vercel route works as a guest and scopes the database to signed-in learners', async () => {
  const env = {};
  const database = openDatabase({ TURSO_DATABASE_URL: ':memory:' });
  const api = createVercelApi(env, () => database);
  const origin = 'https://practice.example';
  const request = async (action, body, cookie) => {
    const response = await api.fetch(new Request(`${origin}/api/index?labAction=${action}`, {
      method: body ? 'POST' : 'GET', body: body ? JSON.stringify(body) : undefined,
      headers: { Origin: origin, 'Content-Type': 'application/json', ...(cookie ? { Cookie: cookie } : {}) },
    }));
    return { status: response.status, body: await response.json(), cookie: response.headers.get('Set-Cookie')?.split(';')[0] };
  };
  assert.deepEqual((await request('me')).body, { user: null });
  assert.equal((await request('signup', {})).status, 503);

  env.TURSO_DATABASE_URL = ':memory:';
  env.TURSO_AUTH_TOKEN = 'local-test';
  env.ADMIN_SETUP_CODE = 'temporary-test-owner-code';
  const migration = await readFile(new URL('../drizzle/0000_practice_lab.sql', import.meta.url), 'utf8');
  await database.batch(migration.split('--> statement-breakpoint').map(sql => sql.trim()), 'write');

  try {
    const password = 'local-test-password';
    const owner = await request('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner', password });
    assert.equal(owner.status, 200, JSON.stringify(owner.body));
    const student = await request('signup', { username: 'student', password });
    const peer = await request('signup', { username: 'peer', password });
    assert.equal(student.status, 200);
    assert.equal(peer.status, 200);
    const invite = (await request('invite', {}, owner.cookie)).body.invite;
    assert.equal((await request('join', { invite }, student.cookie)).status, 200);
    assert.equal((await request('save', { activity: '1:practice', draft: 'private', status: 'passed' }, student.cookie)).status, 200);
    assert.equal((await request('submit', { activity: '1:practice', text: 'print(42)' }, student.cookie)).status, 200);
    assert.deepEqual((await request('work', undefined, peer.cookie)).body, {});
    assert.equal((await request('class', undefined, peer.cookie)).status, 403);
    const record = (await request('class', undefined, owner.cookie)).body.students[0].work[0];
    assert.deepEqual(record, { activity: '1:practice', status: 'passed', submitted: 'print(42)' });
  } finally { database.close(); }
});
