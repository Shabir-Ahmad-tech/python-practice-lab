import assert from 'node:assert/strict';
import test from 'node:test';
import { browserName, tidy, worthReporting } from '../web/problems.js';

test('Error reports never carry a one-time code', () => {
  assert.equal(tidy('Failed at https://lab.example/app.js?x=1#recover/ana/ABCD-EFGH (line 3)'), 'Failed at https://lab.example/app.js (line 3)');
  assert.equal(tidy('x'.repeat(900)).length, 300);
  assert.equal(tidy(undefined), '');
});

test('Browsers get a readable name', () => {
  const names = {
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36': 'Chrome 143 on Windows',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0': 'Edge 143 on Windows',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1': 'Safari 26 on iPhone or iPad',
    'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36': 'Chrome 143 on Android',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:145.0) Gecko/20100101 Firefox/145.0': 'Firefox 145 on Mac',
    'something else': 'Unknown browser on another device',
  };
  for (const [agent, name] of Object.entries(names)) assert.equal(browserName(agent), name);
});

test('Browser extensions and harmless notices are left out', () => {
  const site = 'https://lab.example';
  assert.ok(worthReporting('x is not defined', `${site}/app.js`, site));
  assert.ok(worthReporting('x is not defined', '', site));
  assert.ok(!worthReporting('x is not defined', 'chrome-extension://abc/inject.js', site));
  assert.ok(!worthReporting('x is not defined', 'https://elsewhere.example/a.js', site));
  assert.ok(!worthReporting('Script error.', '', site));
  assert.ok(!worthReporting('ResizeObserver loop completed with undelivered notifications.', `${site}/a.js`, site));
});
