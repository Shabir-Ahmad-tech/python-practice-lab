import assert from 'node:assert/strict';
import test from 'node:test';
import { pageFor, speedReport, withoutPrivateParts } from '../web/analytics.js';

test('Pages are counted by name, and private pages are never reported', () => {
  assert.deepEqual(pageFor(''), { path: '/', route: '/' });
  assert.deepEqual(pageFor('#lesson/12/3'), { path: '/lesson/12', route: '/lesson/[id]' });
  assert.deepEqual(pageFor('#path/fundamentals'), { path: '/path/fundamentals', route: '/path/[id]' });
  assert.deepEqual(pageFor('#account'), { path: '/account', route: '/account' });
  assert.deepEqual(pageFor('#privacy'), { path: '/privacy', route: '/privacy' });
  assert.deepEqual(pageFor('#anything-else'), { path: '/', route: '/' });
  for (const hash of ['#recover', '#recover/ana/ABCD-EFGH', '#owner']) assert.equal(pageFor(hash), null);
});

test('Codes in an address are removed before anything is sent', () => {
  assert.equal(withoutPrivateParts({ type: 'pageview', url: 'https://lab.example/lesson/1?x=1#recover/ana/ABCD' }).url, 'https://lab.example/lesson/1');
});

test('Speed is not reported from private pages', () => {
  const event = { type: 'vital', url: 'https://lab.example/review#review' };
  assert.equal(speedReport(event, '#review').url, 'https://lab.example/review');
  assert.equal(speedReport(event, '#owner'), null);
  assert.equal(speedReport(event, '#recover/ana/ABCD'), null);
});
