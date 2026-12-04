import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import test from 'node:test';
import worker from './dist/server/index.js';

function database() {
  const sqlite = new DatabaseSync(':memory:');
  sqlite.exec(readFileSync(new URL('./drizzle/0000_practice_lab.sql', import.meta.url), 'utf8'));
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

test('Hosted API keeps peer data and private drafts out of the class dashboard', async () => {
  const env = { DB: database(), ADMIN_SETUP_CODE: 'one-time-test-code' };
  const url = 'https://practice.example';
  const api = async (path, body, cookie, headers = {}) => {
    const request = new Request(`${url}/api/${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      body: body === undefined ? undefined : JSON.stringify(body),
      headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': '192.0.2.1', ...(cookie ? { Cookie: cookie } : {}), ...headers },
    });
    const response = await worker.fetch(request, env);
    return { status: response.status, data: await response.json(), cookie: response.headers.get('Set-Cookie')?.split(';')[0] };
  };
  const password = 'test-password-123';
  assert.equal((await api('owner-setup', { code: 'incorrect', username: 'owner', password })).status, 403);
  const owner = await api('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner', password });
  assert.equal(owner.status, 200);
  assert.equal((await api('owner-setup', { code: env.ADMIN_SETUP_CODE, username: 'owner2', password })).status, 409);
  const student = await api('signup', { username: 'student', password });
  const peer = await api('signup', { username: 'peer', password });
  const invite = (await api('invite', {}, owner.cookie)).data.invite;
  assert.equal((await api('join', { invite: 'bad' }, student.cookie)).status, 400);
  assert.equal((await api('save', { activity: '1:practice', draft: 'private', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('join', { invite }, student.cookie)).status, 200);
  assert.deepEqual((await api('class', undefined, owner.cookie)).data.students, [{ username: 'student', work: [] }]);
  assert.equal((await api('save', { activity: '20:lab', draft: '   ', status: 'recorded' }, student.cookie)).status, 400);
  assert.equal((await api('save', { activity: '2:practice', draft: 'private', status: 'passed' }, student.cookie)).status, 200);
  assert.equal((await api('submit', { activity: '2:practice', text: 'submitted' }, student.cookie)).status, 200);
  assert.deepEqual((await api('work', undefined, peer.cookie)).data, {});
  assert.equal((await api('class', undefined, peer.cookie)).status, 403);
  assert.equal((await api('save', { activity: '3:practice', draft: 'foreign origin' }, student.cookie, { Origin: 'https://elsewhere.example' })).status, 403);
  assert.deepEqual((await api('class', undefined, owner.cookie)).data.students[0].work,
    [{ activity: '2:practice', status: 'passed', submitted: 'submitted' }]);
  assert.equal((await api('work', undefined, student.cookie)).data['2:practice'].draft, 'private');
  const sandbox = await worker.fetch(new Request(`${url}/runner.html?cache=0`), env);
  assert.match(sandbox.headers.get('Content-Security-Policy'), /worker-src blob:/);
});
