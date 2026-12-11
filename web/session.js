// Who is signed in, their saved work, and every request to the server.

import { report } from './problems.js';

const guestKey = 'python-practice-lab-guest-v2';
const visitorKey = 'python-practice-lab-visitor';

function remember(key, value) {
  try { localStorage.setItem(key, value); } catch { /* storage is off or full */ }
}
function recall(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}

// Without an account, work stays in this browser.
function readGuest() {
  try { return JSON.parse(recall(guestKey)) || {}; } catch { return {}; }
}
export const guest = readGuest();

export let user = null;
export let work = guest;

export async function api(path, body) {
  let response;
  try {
    response = await fetch(`/api/${path}`, body === undefined ? { credentials: 'same-origin' } : {
      method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    });
  } catch {
    throw Object.assign(new Error('Could not reach the lab. Check your connection and try again.'), { status: 0 });
  }
  // A proxy or host error page is not JSON; show a readable message instead of a parse error.
  let data = {};
  try { data = await response.json(); } catch {}
  if (!response.ok) {
    const fallback = response.status === 429 ? 'Too many attempts. Wait a few minutes and try again.'
      : response.status >= 500 ? 'The lab is temporarily unavailable. Try again shortly.' : 'The request failed.';
    const error = Object.assign(new Error(data.error || fallback), { status: response.status, code: data.code });
    if (data.code === 'signin_required' && user) {
      setAccount(null, guest);
      dispatchEvent(new Event('session-ended'));
    }
    if (response.status >= 500 && path !== 'problem') report(`The server answered ${path.split('?')[0]} with error ${response.status}`);
    throw error;
  }
  return data;
}

export function setAccount(account, activity) {
  user = account;
  work = activity;
  remember(visitorKey, user ? (user.admin ? 'owner' : 'learner') : '');
  dispatchEvent(new Event('account-changed'));
}

// Whether this browser was last signed in, and as what, to decide what to load first.
export const lastVisitor = () => recall(visitorKey) || '';

export async function refreshAccount() {
  const { user: account, work: activity } = await api('me');
  setAccount(account, account ? activity : guest);
}

// Saves part of the record for one activity, such as 12:ex-3.
export async function save(activity, fields) {
  const account = user;
  const records = work;
  if (account) await api('save', { activity, ...fields });
  records[activity] = { ...records[activity], ...fields };
  if (!account) remember(guestKey, JSON.stringify(guest));
}

export async function signOut() {
  await api('logout', {});
  setAccount(null, guest);
}

// ---------- drafts ----------
// Code that has not been checked yet is kept in this browser.
const draftKey = activity => `python-practice-lab:${user?.username || 'guest'}:${activity}`;
export const readDraft = activity => recall(draftKey(activity));
export const keepDraft = (activity, code) => remember(draftKey(activity), code);
export function forgetDraft(activity) {
  try { localStorage.removeItem(draftKey(activity)); } catch { /* storage is off */ }
}
// After an account is deleted, nothing of it stays in this browser.
export function forgetAllDrafts() {
  try {
    const prefix = draftKey('');
    Object.keys(localStorage).filter(key => key.startsWith(prefix)).forEach(key => localStorage.removeItem(key));
  } catch { /* storage is off */ }
}
