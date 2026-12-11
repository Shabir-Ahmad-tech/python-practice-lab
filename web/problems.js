// Tells the owner when a page breaks: what went wrong, on which page, and in which browser. Never who.
// index.html loads this before app.js, so it also notices when app.js itself cannot start.

import { pageFor } from './analytics.js';

const perVisit = 5;
const sent = new Set();

// Addresses lose everything after ? or #, where a reset link carries its code.
export const tidy = message => String(message ?? '').replace(/\bhttps?:\/\/[^\s)'"]+/g, url => url.split(/[?#]/)[0]).replace(/\s+/g, ' ').trim().slice(0, 300);

export function browserName(agent) {
  const [, name, version] = agent.match(/(Edg|OPR|SamsungBrowser|FxiOS|CriOS)\/(\d+)/) ?? agent.match(/(Firefox|Chrome)\/(\d+)/) ?? agent.match(/(Version)\/(\d+).*Safari/) ?? [];
  const names = { Edg: 'Edge', OPR: 'Opera', SamsungBrowser: 'Samsung Internet', FxiOS: 'Firefox', CriOS: 'Chrome', Version: 'Safari' };
  const device = /iPhone|iPad/.test(agent) ? 'iPhone or iPad' : /Android/.test(agent) ? 'Android' : /Windows/.test(agent) ? 'Windows' : /Mac OS/.test(agent) ? 'Mac' : 'another device';
  return `${name ? `${names[name] ?? name} ${version}` : 'Unknown browser'} on ${device}`;
}

// Mistakes in browser extensions and harmless notices are not this site's problems.
export const worthReporting = (message, source, origin) => Boolean(message) && !/^Script error\.?$|ResizeObserver loop/.test(message)
  && !/(chrome|moz|safari-web)-extension:/.test(source) && (!source || source.includes(origin));

export function report(text) {
  const message = tidy(text);
  if (!message || sent.has(message) || sent.size >= perVisit) return;
  sent.add(message);
  const page = pageFor(location.hash)?.path ?? (location.hash.startsWith('#owner') ? '/owner' : '/recover');
  fetch('/api/problem', {
    method: 'POST', credentials: 'same-origin', keepalive: true, headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ page, message, browser: browserName(navigator.userAgent) }),
  }).catch(() => {});
}

// Just after an update, a browser can get one old file among the new ones. Loading again fixes it.
const mixedVersions = /does not provide an export|Importing binding name|doesn't provide an export|ambiguous indirect export/;
function reloadOnce() {
  try {
    if (Date.now() - Number(sessionStorage.getItem('reloaded-at')) < 60000) return false;
    sessionStorage.setItem('reloaded-at', Date.now());
  } catch { return false; }
  setTimeout(() => location.reload(), 1500);
  return true;
}

if (globalThis.addEventListener && globalThis.document) {
  addEventListener('error', event => {
    if (mixedVersions.test(event.message) && reloadOnce()) return;
    if (worthReporting(event.message, `${event.filename} ${event.error?.stack ?? ''}`, location.origin)) report(event.message);
  });
  addEventListener('unhandledrejection', ({ reason }) => {
    if (reason instanceof Error && reason.status === undefined && worthReporting(reason.message, reason.stack ?? '', location.origin)) report(`${reason.name}: ${reason.message}`);
  });
}
