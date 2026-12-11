import { countPage } from './analytics.js';
import { createCourse } from './course.js';

const main = document.querySelector('#main');
const localKey = 'python-practice-lab-guest-v2';
const channel = 'python-practice-lab';
const pythonFiles = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';   // also in python-worker.js
const number = day => String(day).padStart(2, '0');
const key = (day, task) => `${day.day}:${task.id}`;
const escape = value => String(value ?? '').replace(/[&<>"']/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[character]);
let catalog;
let course = [];
let learning;
let user;
let work = {};
let guest = {};
let renderId = 0;
let frame;
let frameReady;
let activeRun;
let runId = 0;
let ownerReport;

try { guest = JSON.parse(localStorage.getItem(localKey)) || {}; } catch { guest = {}; }

async function api(path, body) {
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
    if (data.code === 'signin_required' && user) sessionEnded();
    throw error;
  }
  return data;
}

// The session expired or was revoked (for example, a password change elsewhere):
// switch to guest mode and ask the learner to sign in again, returning them here after.
function sessionEnded() {
  setAccount(null, guest);
  renderId++;
  showSignIn(location.hash, null, 'Your session has ended. Sign in again to continue.');
}

function show(html) {
  main.innerHTML = `<div class="shell">${html}</div>`;
}

function bind(selector, event, handler) {
  main.querySelector(selector)?.addEventListener(event, handler);
}

function setAccount(account, activity) {
  user = account;
  work = activity;
  if (!user?.admin) ownerReport = null;
  try { localStorage.setItem(visitorKey, user ? (user.admin ? 'owner' : 'learner') : ''); } catch {}
  document.querySelector('#account-link').textContent = user ? 'My account' : 'Sign in';
  // The owner link is added only for the owner, so it is not sitting hidden in everyone's page.
  document.querySelector('#owner-link')?.remove();
  if (user?.admin) {
    document.querySelector('#account-link').insertAdjacentHTML('afterend', '<a href="#owner" id="owner-link">Owner dashboard</a>');
  }
}

// Remembers only whether this browser was last signed in, and as what, to decide what to load first.
const visitorKey = 'python-practice-lab-visitor';
function lastVisitor() {
  try { return localStorage.getItem(visitorKey) || ''; } catch { return ''; }
}

// Loads the owner's report ahead of time, so the dashboard opens without a wait.
function prepareOwnerReport() {
  ownerReport = { at: Date.now(), data: api('owner') };
  ownerReport.data.catch(() => { ownerReport = null; });
}

function takeOwnerReport() {
  if (!ownerReport || Date.now() - ownerReport.at > 300000) prepareOwnerReport();
  const { data } = ownerReport;
  ownerReport = null;
  return data;
}

async function refreshAccount() {
  const { user: account, work: activity } = await api('me');
  setAccount(account, account ? activity : guest);
}

async function save(day, task, fields) {
  const activity = key(day, task);
  const account = user;
  const records = work;
  if (account) await api('save', { activity, ...fields });
  records[activity] = { ...records[activity], ...fields };
  if (!account) {
    try { localStorage.setItem(localKey, JSON.stringify(guest)); } catch {}
  }
}

const freeActivity = activity => {
  const day = Number(activity.split(':', 1)[0]);
  return day === 0 || Boolean(course.find(lesson => lesson.day === day)?.free);
};
const corePaths = () => catalog.paths.filter(path => path.kind === 'core');
const coreLessons = () => corePaths().flatMap(path => learning.lessonsOf(path));
const points = () => learning.totalXp();

function flash(element, text) {
  element.textContent = text;
  element.classList.remove('flash');
  void element.offsetWidth;
  element.classList.add('flash');
}

function prepareFrame() {
  if (frame) return frameReady;
  frame = document.createElement('iframe');
  frame.title = 'Python execution sandbox';
  frame.className = 'runner-frame';
  frame.setAttribute('sandbox', 'allow-scripts');
  frame.src = '/runner.html';
  frameReady = new Promise((resolve, reject) => {
    const current = frame;
    const timer = setTimeout(() => {
      removeEventListener('message', ready);
      current.remove();
      if (frame === current) frame = null;
      reject(new Error('The Python sandbox did not load. Try again.'));
    }, 8000);
    function ready(event) {
      if (event.source !== current.contentWindow || event.data?.channel !== channel || !event.data.frameReady) return;
      clearTimeout(timer);
      removeEventListener('message', ready);
      resolve();
    }
    addEventListener('message', ready);
  });
  document.body.append(frame);
  return frameReady;
}

function cancel(message) {
  if (!activeRun) return;
  frame?.contentWindow.postMessage({ channel, cancel: true }, '*');
  clearTimeout(activeRun.timer);
  activeRun.reject(new Error(message));
  activeRun = null;
}

function execute(run) {
  cancel('Run replaced.');
  return new Promise((resolve, reject) => {
    const id = ++runId;
    activeRun = { id, resolve, reject, timer: setTimeout(() => cancel('Python took too long to start. Try again.'), 90000) };
    prepareFrame().then(() => {
      if (activeRun?.id === id) frame.contentWindow.postMessage({ channel, id, run }, '*');
    }).catch(error => { if (activeRun?.id === id) cancel(error.message); });
  });
}

// Starts Python in the background when a lesson opens, so it is usually ready before Run is pressed.
function warm(packages) {
  if (navigator.connection?.saveData) return;
  const begin = () => prepareFrame().then(() => frame.contentWindow.postMessage({ channel, warm: true, packages }, '*')).catch(() => {});
  if (window.requestIdleCallback) requestIdleCallback(begin, { timeout: 1500 });
  else setTimeout(begin, 300);
}

// The sandbox cannot use the browser cache, so it asks the page for Python's files. Only files
// from that one folder are fetched, and the page never runs them.
async function downloadForSandbox({ key, url, integrity }) {
  const target = frame.contentWindow;
  let body = null;
  let type = '';
  try {
    if (!new URL(url).href.startsWith(pythonFiles)) throw new Error('Not a Python file.');
    const response = await fetch(url, { credentials: 'omit', ...(integrity ? { integrity } : {}) });
    if (response.ok) {
      type = response.headers.get('Content-Type') || 'application/octet-stream';
      body = await response.arrayBuffer();
    }
  } catch {}
  target.postMessage({ channel, downloaded: { key, body, type } }, '*', body ? [body] : []);
}

addEventListener('message', event => {
  const result = event.data;
  if (event.source && event.source === frame?.contentWindow && result?.channel === channel && result.download) {
    void downloadForSandbox(result.download);
    return;
  }
  if (event.source !== frame?.contentWindow || result?.channel !== channel || !activeRun || result.id !== activeRun.id) return;
  clearTimeout(activeRun.timer);
  if (result.ready) {
    activeRun.timer = setTimeout(() => cancel('Execution stopped after 8 seconds. Check for an infinite loop.'), 8000);
  } else {
    activeRun.resolve(result);
    activeRun = null;
  }
});

document.querySelector('.skip').addEventListener('click', event => {
  event.preventDefault();
  main.focus();
  main.scrollIntoView();
});


function authForm(mode, notice = '') {
  const signup = mode === 'signup';
  const usernameRules = '3–30 letters, numbers, dots, hyphens, or underscores';
  return `<form id="auth" data-mode="${mode}">
    <h2 class="auth-heading">${signup ? 'Create a free account' : 'Sign in to your account'}</h2>
    <label class="field">Username
      ${signup ? `<small id="username-rules">${usernameRules}</small>` : ''}
      <input name="username" required autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false"
        ${signup ? `minlength="3" maxlength="30" pattern="[A-Za-z0-9_.\\-]{3,30}" title="${usernameRules}" aria-describedby="username-rules"` : 'maxlength="254"'}></label>
    <label class="field">Password
      ${signup ? '<small id="password-rules">At least 10 characters. A short phrase is easy to remember.</small>' : ''}
      <input name="password" required type="password" maxlength="128"
        ${signup ? 'minlength="10" autocomplete="new-password" aria-describedby="password-rules"' : 'autocomplete="current-password"'}></label>
    ${signup ? '<label class="field">Repeat password<input name="confirmPassword" required type="password" minlength="10" maxlength="128" autocomplete="new-password"></label>' : ''}
    <label class="auth-reveal"><input type="checkbox" id="reveal-password"> Show password</label>
    <div class="controls"><button class="button primary" type="submit">${signup ? 'Create account' : 'Sign in'}</button></div>
    ${signup ? '' : '<p class="auth-switch"><a href="#recover">Forgot your password?</a></p>'}
    <p class="auth-switch">${signup ? 'Already have an account?' : 'New here?'}
      <button class="text-button" type="button" id="auth-mode">${signup ? 'Sign in instead' : 'Create an account'}</button></p>
    <p class="banner" role="alert" id="message">${escape(notice)}</p>
  </form>`;
}

function showSignIn(destination, lesson, notice = '', mode = 'login') {
  const title = lesson ? `Continue with “${lesson.title}”` : mode === 'signup' ? 'Create your account' : 'Sign in';
  show(`<section class="account-panel" aria-labelledby="sign-in-title">
    <a class="back" href="#home">← Home</a>
    <div class="account-lock panel">
      <div><p class="eyebrow">Python Practice Lab</p><h1 id="sign-in-title">${title}</h1>
            <p>The first two chapters are open to everyone. Sign in or create a free account to unlock every path, project, quiz, and review, and to save your progress.</p></div>
      ${authForm(mode, notice)}
    </div>
  </section>`);
  const form = main.querySelector('#auth');
  const username = form.elements.username;
  const passwords = () => [...form.querySelectorAll('input[type=password], input[data-revealed]')];
  bind('#auth-mode', 'click', () => {
    const typed = username.value;
    showSignIn(destination, lesson, '', mode === 'signup' ? 'login' : 'signup');
    const next = main.querySelector('#auth [name=username]');
    next.value = typed;
    next.focus();
  });
  bind('#reveal-password', 'change', event => {
    for (const input of passwords()) {
      input.type = event.currentTarget.checked ? 'text' : 'password';
      input.toggleAttribute('data-revealed', event.currentTarget.checked);
    }
  });
  bind('#auth', 'submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button[type=submit]');
    const status = form.querySelector('#message');
    const fields = Object.fromEntries(new FormData(form));
    fields.username = fields.username.trim();
    status.textContent = '';
    if (mode === 'signup' && fields.password !== fields.confirmPassword) {
      status.textContent = 'The passwords do not match.';
      form.elements.confirmPassword.focus();
      return;
    }
    delete fields.confirmPassword;
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    try {
      const { recoveryCode } = await api(mode, fields);
      await refreshAccount();
      if (!form.isConnected) { render(); return; }
      // Hide the password from the page before moving on.
      form.reset();
      const next = user?.admin && (!destination || destination === '#account') ? '#owner' : destination || '#account';
      if (recoveryCode) showRecoveryCode(recoveryCode, next);
      else if (user && !user.admin && !user.hasRecoveryCode) offerRecoveryCode(fields.password, next);
      else leaveFor(next);
    } catch (error) {
      status.textContent = error.message;
      if (mode === 'login' && error.status === 401) {
        form.elements.password.value = '';
        form.elements.password.focus();
      }
    } finally {
      button.disabled = false;
      button.removeAttribute('aria-busy');
    }
  });
}

function leaveFor(destination) {
  history.replaceState(null, '', destination);
  render();
  main.focus({ preventScroll: true });
}

// Shown once: the server keeps only a digest, so the code cannot be displayed again.
function showRecoveryCode(code, next) {
  show(`<section class="account-panel recovery" aria-labelledby="recovery-title"><div class="panel">
    <p class="eyebrow">Keep this safe</p><h1 id="recovery-title">Save your recovery code</h1>
    <p>If you forget your password, this code is how you get back into <strong>${escape(user.username)}</strong>. It works once, and you won’t see it again after you leave this page.</p>
    <p class="recovery-code" id="recovery-code">${escape(code)}</p>
    <div class="controls"><button class="button" type="button" id="copy-code">Copy code</button>
      <button class="button" type="button" id="download-code">Download as a file</button></div>
    <p class="banner" role="status" id="message"></p>
    <label class="recovery-saved"><input type="checkbox" id="saved-code"> I’ve saved my recovery code</label>
    <div class="controls"><button class="button primary" type="button" id="recovery-done" disabled>Continue</button></div>
  </div></section>`);
  bind('#copy-code', 'click', () => copyText(code, main.querySelector('#message')));
  bind('#download-code', 'click', () => downloadFile('python-practice-lab-recovery-code.txt', 'text/plain',
    `Python Practice Lab recovery code\r\n\r\nSite: ${location.origin}\r\nUsername: ${user.username}\r\nCode: ${code}\r\n\r\nThis code works once. Keep it private.\r\n`));
  bind('#saved-code', 'change', event => { main.querySelector('#recovery-done').disabled = !event.currentTarget.checked; });
  bind('#recovery-done', 'click', () => leaveFor(next));
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

// Accounts made before recovery codes existed are offered one right after signing in.
function offerRecoveryCode(currentPassword, next) {
  show(`<section class="account-panel recovery" aria-labelledby="recovery-title"><div class="panel">
    <p class="eyebrow">One quick step</p><h1 id="recovery-title">Protect your progress</h1>
    <p>Your account doesn’t have a recovery code yet. With one, you can get back in if you ever forget your password.</p>
    <div class="controls"><button class="button primary" type="button" id="create-code">Create my recovery code</button>
      <button class="button" type="button" id="skip-code">Not now</button></div>
    <p class="banner" role="status" id="message"></p>
  </div></section>`);
  bind('#create-code', 'click', async event => {
    const button = event.currentTarget;
    const status = main.querySelector('#message');
    button.disabled = true;
    try {
      const { recoveryCode } = await api('recovery-code', { currentPassword });
      if (button.isConnected) showRecoveryCode(recoveryCode, next);
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#skip-code', 'click', () => leaveFor(next));
  main.focus({ preventScroll: true });
}

// Opened from “Forgot your password?” or from a reset link, which fills in the username and code.
function showRecover(username = '', code = '') {
  // Take the code out of the address bar and browser history.
  if (code) history.replaceState(null, '', '#recover');
  show(`<section class="account-panel" aria-labelledby="recover-title">
    <a class="back" href="#account">← Sign in</a>
    <div class="account-lock panel">
      <div><p class="eyebrow">Python Practice Lab</p><h1 id="recover-title">Choose a new password</h1>
        <p>${code ? 'Your reset link is ready. Choose a new password to get back to your lessons.' : 'Enter the recovery code you saved when you created your account. Your progress stays exactly as it was.'}</p>
        ${code ? '' : '<p>No code? Ask the person who runs this course for a reset link.</p>'}</div>
      <form id="recover">
        <label class="field">Username<input name="username" required maxlength="30" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" value="${escape(username)}"></label>
        <label class="field">${code ? 'Reset code' : 'Recovery code'}<input name="code" required maxlength="100" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX-XXXX" value="${escape(code)}"></label>
        <label class="field">New password<small>At least 10 characters. A short phrase is easy to remember.</small>
          <input name="newPassword" required type="password" minlength="10" maxlength="128" autocomplete="new-password"></label>
        <label class="field">Repeat new password<input name="confirmPassword" required type="password" minlength="10" maxlength="128" autocomplete="new-password"></label>
        <button class="button primary">Set new password</button><p class="banner" role="alert" id="message"></p>
      </form>
    </div>
  </section>`);
  bind('#recover', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const button = event.submitter ?? form.querySelector('button');
    const status = form.querySelector('#message');
    const { confirmPassword, ...fields } = Object.fromEntries(new FormData(form));
    status.textContent = '';
    if (fields.newPassword !== confirmPassword) {
      status.textContent = 'The passwords do not match.';
      form.elements.confirmPassword.focus();
      return;
    }
    button.disabled = true;
    try {
      const { recoveryCode } = await api('recover', fields);
      await refreshAccount();
      showRecoveryCode(recoveryCode, '#home');
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
}

async function copyText(text, status) {
  try {
    await navigator.clipboard.writeText(text);
    status.textContent = 'Copied.';
  } catch { status.textContent = 'Copying is blocked in this browser. Select the text and copy it yourself.'; }
}

function downloadFile(name, type, content) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = Object.assign(document.createElement('a'), { href: url, download: name });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function metric(label, value, detail = '') {
  return `<div class="account-metric"><dt>${escape(label)}</dt><dd>${escape(value)}</dd>${detail ? `<dd class="account-metric-detail">${escape(detail)}</dd>` : ''}</div>`;
}

const fullDate = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' });
const formatDate = epoch => epoch ? fullDate.format(new Date(epoch * 1000)) : '—';
const dayCount = count => `${count} ${count === 1 ? 'day' : 'days'}`;

function dashboardHeading(kicker, title, description, action = '', picture = '') {
  return `<header class="dashboard-heading">
    <div class="dashboard-identity">${picture}<div><p class="eyebrow">${escape(kicker)}</p><h1>${escape(title)}</h1><p>${escape(description)}</p></div></div>${action}
  </header>`;
}

function profilePicture(account, source = account.avatar, lazy = false) {
  if (source) return `<img class="account-avatar" src="${escape(source)}" alt=""${lazy ? ' loading="lazy"' : ''}>`;
  const initial = [...(account.displayName || account.username)][0].toUpperCase();
  return `<span class="account-avatar account-initial" aria-hidden="true">${escape(initial)}</span>`;
}

async function preparePicture(file) {
  if (!file?.size || file.size > 8 * 1024 * 1024 || !['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    throw new Error('Choose a JPEG, PNG, or WebP image up to 8 MB.');
  }
  const url = URL.createObjectURL(file);
  try {
    const source = new Image();
    source.src = url;
    try { await source.decode(); } catch { throw new Error('The image could not be opened.'); }
    const size = Math.min(source.naturalWidth, source.naturalHeight);
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 256;
    const context = canvas.getContext('2d', { alpha: false });
    context.fillStyle = '#f5f6f1';
    context.fillRect(0, 0, 256, 256);
    context.drawImage(source, (source.naturalWidth - size) / 2, (source.naturalHeight - size) / 2, size, size, 0, 0, 256, 256);
    return canvas.toDataURL('image/jpeg', 0.85);
  } finally { URL.revokeObjectURL(url); }
}

function guestRecords() {
  return Object.entries(guest)
    .filter(([activity]) => freeActivity(activity) && !work[activity])
    .map(([activity, { draft, status }]) => ({ activity, draft, status }));
}

function account(message = '') {
  if (!user) { showSignIn(); return; }
  const finished = course.filter(learning.complete).length;
  const core = coreLessons();
  const coreDone = core.filter(learning.complete).length;
  const pathDone = catalog.paths.filter(path => learning.lessonsOf(path).every(learning.complete));
  const achievements = [
    ['First lesson', finished >= 1],
    ['Three-day streak', (user.longestStreak ?? 0) >= 3],
    ['First path complete', pathDone.length >= 1],
    ['Python Developer', coreDone === core.length],
  ];
  const progress = coreDone < core.length ? '<a class="button primary" href="#home">Continue learning →</a>' : '<a class="button primary" href="#certificate">View certificate →</a>';
  const records = guestRecords();
  show(`<section class="account-panel dashboard">
    ${dashboardHeading('My account', user.displayName || user.username, `Progress for @${user.username}`, progress, profilePicture(user))}
    <dl class="account-metrics">${metric('Lessons complete', `${finished} / ${course.length}`, `${pathDone.length} of ${catalog.paths.length} paths finished`)}
      ${metric('Experience', `${points()} XP`, '10 XP per exercise, plus quiz and review bonuses')}
      ${metric('Current streak', dayCount(user.currentStreak ?? 0), 'Complete an activity each day')}
      ${metric('Longest streak', dayCount(user.longestStreak ?? 0))}</dl>
    <section class="panel account-panel-section" aria-labelledby="achievements-title"><h2 id="achievements-title">Achievements</h2>
      <ul class="milestone-list">${achievements.map(([title, earned]) => `<li data-earned="${earned}"><strong>${title}</strong><span>${earned ? 'Earned' : 'In progress'}</span></li>`).join('')}</ul>
    </section>
    <div class="account-settings">
      <section class="panel account-panel-section" aria-labelledby="profile-title"><h2 id="profile-title">Profile</h2>
        <form id="avatar-form" class="avatar-form">
          <label class="field">Profile picture<input name="picture" type="file" accept="image/jpeg,image/png,image/webp"><small>JPEG, PNG, or WebP up to 8 MB.</small></label>
          <div class="controls"><button class="button" value="save">Save picture</button>
            ${user.avatar ? '<button class="button" value="remove">Remove picture</button>' : ''}</div>
          <p id="avatar-status" class="banner" role="status"></p>
        </form>
        <form id="profile">
          <label class="field">Display name<input name="displayName" maxlength="80" value="${escape(user.displayName)}" autocomplete="name"></label>
          <label class="field">Date of birth <small>Optional and private</small><input name="birthDate" type="date" value="${escape(user.birthDate)}" autocomplete="bday"></label>
          ${user.admin ? `<label class="field">Owner sign-in email<input name="ownerEmail" type="email" maxlength="254" value="${escape(user.ownerEmail)}" autocomplete="email"></label>` : ''}
          <button class="button primary">Save profile</button><p id="profile-status" class="banner" role="status"></p>
        </form>
      </section>
      <section class="panel account-panel-section" aria-labelledby="password-title"><h2 id="password-title">Password</h2>
        <form id="password">
          <label class="field">Current password<input name="currentPassword" required type="password" maxlength="128" autocomplete="current-password"></label>
          <label class="field">New password<input name="newPassword" required minlength="10" maxlength="128" type="password" autocomplete="new-password"></label>
          <button class="button">Change password</button><p id="password-status" class="banner" role="status"></p>
        </form>
        ${user.admin ? '' : `<h2 class="recovery-heading">Recovery code</h2>
        <p>${user.hasRecoveryCode ? 'You have a recovery code. Lost it? Create a new one, and the old one stops working.' : 'You don’t have a recovery code yet. Create one so a forgotten password never costs you your progress.'}</p>
        <form id="new-code">
          <label class="field">Current password<input name="currentPassword" required type="password" maxlength="128" autocomplete="current-password"></label>
          <button class="button">${user.hasRecoveryCode ? 'Create a new code' : 'Create recovery code'}</button><p id="code-status" class="banner" role="status"></p>
        </form>`}
      </section>
    </div>
    <section class="panel account-panel-section certificate-access" aria-labelledby="certificate-title">
      <div><h2 id="certificate-title">Course certificate</h2><p>Finish every exercise in the three core paths — Python Fundamentals, Intermediate Python, and Professional Python — including the capstone project.</p></div>
      <a class="button" href="#certificate">View certificate progress →</a>
    </section>
    <div class="controls"><button class="button" id="logout">Sign out</button>${records.length ? '<button class="button" id="import">Import guest progress</button>' : ''}</div>
    <p class="banner" role="status" id="message">${escape(message)}</p>
  </section>`);

  bind('#avatar-form', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const status = form.querySelector('#avatar-status');
    const buttons = [...form.querySelectorAll('button')];
    const removing = event.submitter?.value === 'remove';
    buttons.forEach(button => { button.disabled = true; });
    try {
      const avatar = removing ? '' : await preparePicture(form.elements.picture.files[0]);
      await api('avatar', { avatar });
      await refreshAccount();
      if (form.isConnected) account(removing ? 'Profile picture removed.' : 'Profile picture saved.');
    } catch (error) { status.textContent = error.message; }
    finally { buttons.forEach(button => { button.disabled = false; }); }
  });
  bind('#profile', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const button = event.submitter;
    const status = form.querySelector('#profile-status');
    button.disabled = true;
    try {
      await api('profile', Object.fromEntries(new FormData(form)));
      await refreshAccount();
      if (form.isConnected) account('Profile saved.');
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#password', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const button = event.submitter;
    const status = form.querySelector('#password-status');
    button.disabled = true;
    try {
      const { recoveryCode } = await api('password', Object.fromEntries(new FormData(form)));
      form.reset();
      status.textContent = 'Password changed.';
      if (recoveryCode && form.isConnected) showRecoveryCode(recoveryCode, '#account');
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#new-code', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const button = event.submitter;
    const status = form.querySelector('#code-status');
    button.disabled = true;
    try {
      const { recoveryCode } = await api('recovery-code', Object.fromEntries(new FormData(form)));
      form.reset();
      if (form.isConnected) showRecoveryCode(recoveryCode, '#account');
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#logout', 'click', async event => {
    const button = event.currentTarget;
    const status = main.querySelector('#message');
    button.disabled = true;
    try {
      await api('logout', {});
      setAccount(null, guest);
      render();
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#import', 'click', async event => {
    const button = event.currentTarget;
    const status = main.querySelector('#message');
    button.disabled = true;
    try {
      let batch = [];
      let size = 0;
      for (const record of records) {
        const bytes = new TextEncoder().encode(JSON.stringify(record)).length;
        if (batch.length === 40 || size + bytes > 400000) {
          await api('import', { records: batch });
          batch = [];
          size = 0;
        }
        batch.push(record);
        size += bytes;
      }
      if (batch.length) await api('import', { records: batch });
      await refreshAccount();
      if (button.isConnected) account(`Imported ${records.length} guest activities.`);
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
}

async function showAccount(id) {
  if (!user) { account(); return; }
  show('<p class="loading" role="status">Loading your account…</p>');
  try {
    await refreshAccount();
    if (id === renderId) account();
  } catch (error) {
    if (id === renderId) show(`<p role="alert">${escape(error.message)}</p>`);
  }
}

function certificateMarkup(certificate) {
  return `<article class="certificate-paper" aria-label="Printable course certificate">
      <div class="certificate-brand"><span class="certificate-mark" aria-hidden="true">&gt;_</span><p class="eyebrow">Python Practice Lab</p></div>
      <h2>Certificate of Completion</h2>
      <p class="certificate-award">Awarded to</p><p class="certificate-name">${escape(certificate.displayName)}</p>
      <p class="certificate-description">For completing the Python Developer career path — Python Fundamentals, Intermediate Python, and Professional Python — and its capstone project.</p>
      <dl class="certificate-meta"><div><dt>Issued</dt><dd>${escape(formatDate(certificate.issuedAt))}</dd></div><div><dt>Certificate ID</dt><dd>${escape(certificate.code)}</dd></div></dl>
    </article>`;
}

async function showCertificate(id) {
  if (!user) { showSignIn('#certificate'); return; }
  show('<p class="loading" role="status">Loading your certificate…</p>');
  try {
    const data = await api('certificate');
    if (id !== renderId) return;
    const requiredTasks = coreLessons().flatMap(lesson => learning.required(lesson).map(task => lesson.day + ':' + task.id));
    const checked = requiredTasks.filter(activity => work[activity]?.status).length;
    const total = requiredTasks.length;
    const finalLesson = catalog.finalProject.split(':')[0];
    const finalProjectDone = Boolean(work[catalog.finalProject]?.status);
    show(`<section class="account-panel dashboard">
      <a class="back" href="#account">← My account</a>
      ${dashboardHeading('Course completion', 'Your certificate', 'Complete the Python Developer career path and its capstone project to earn your certificate.')}
      ${data.certificate ? `<div class="controls"><button class="button primary" id="print-certificate">Print or save PDF</button></div>${certificateMarkup(data.certificate)}`
        : `<div class="panel account-panel-section"><h2>Certificate progress</h2><p>${checked} of ${total} required activities complete.</p>
          <progress value="${checked}" max="${total}" aria-label="Required activities complete"></progress>
          <p><a href="#lesson/${finalLesson}">Capstone project</a> · ${finalProjectDone ? 'Complete' : 'Remaining'}</p>
          <div class="controls">${data.eligible ? '<button class="button primary" id="issue-certificate">Get my certificate</button>' : '<a class="button primary" href="#home">Back to learning</a>'}</div>
          <p id="certificate-status" class="banner" role="status"></p></div>`}
    </section>`);
    bind('#print-certificate', 'click', () => window.print());
    bind('#issue-certificate', 'click', async event => {
      const button = event.currentTarget;
      const status = main.querySelector('#certificate-status');
      button.disabled = true;
      try {
        await api('certificate', {});
        if (id === renderId) await showCertificate(id);
      } catch (error) { status.textContent = error.message; }
      finally { button.disabled = false; }
    });
  } catch (error) {
    if (id === renderId) show(`<p role="alert">${escape(error.message)}</p>`);
  }
}

const ownerTrendLabels = {
  activeLearners: 'Learners who studied',
  signIns: 'Sign-ins',
  newLearners: 'New accounts',
  completions: 'First activity completions',
};
const ownerDayLabel = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', timeZone: 'UTC' });

function ownerTrendMarkup(trend = [], metricName) {
  if (!trend.length) return '<p class="owner-empty">Daily activity will appear here as learners use the course.</p>';
  const values = trend.map(row => Number(row[metricName]) || 0);
  const peak = Math.max(...values);
  const max = Math.max(2, Math.ceil(peak / 2) * 2);
  const dates = trend.map(row => ownerDayLabel.format(new Date(row.date + 'T00:00:00Z')));
  const label = ownerTrendLabels[metricName];
  const total = metricName === 'activeLearners'
    ? `${peak} peak in one day` : `${values.reduce((sum, value) => sum + value, 0)} in this period`;
  const bars = values.map((value, index) => `<div class="owner-trend-column" title="${escape(dates[index])} · ${value}">
    <span style="--bar-height: ${value / max * 100}%"></span></div>`).join('');
  return `<div class="owner-trend-summary"><strong>${escape(label)}</strong><span>${total}</span></div>
    <div class="owner-trend-visual" aria-hidden="true">
      <div class="owner-trend-axis"><span>${max}</span><span>${max / 2}</span><span>0</span></div>
      <div class="owner-trend-bars" style="--days: ${trend.length}">${bars}</div>
      <div class="owner-trend-dates"><span>${escape(dates[0])}</span><span>${escape(dates.at(-1))}</span></div>
    </div>
    ${peak ? '' : '<p class="owner-empty">No activity for this metric during the selected period.</p>'}
    <details class="owner-trend-table"><summary>View daily counts</summary>
      <table class="owner-table"><thead><tr><th scope="col">Date (UTC)</th><th scope="col">${escape(label)}</th></tr></thead>
      <tbody>${trend.map((row, index) => `<tr><th scope="row"><time datetime="${escape(row.date)}">${escape(dates[index])}</time></th><td>${values[index]}</td></tr>`).join('')}</tbody>
      </table></details>`;
}

function ownerLessonRows(lessons = [], stage) {
  const pathOf = new Map(course.map(lesson => [lesson.day, lesson.path]));
  const visible = stage === 'all' ? lessons : lessons.filter(lesson => pathOf.get(lesson.day) === stage);
  if (!visible.length) return '<tr><td colspan="4">Lesson progress will appear here as learners finish reviews.</td></tr>';
  const info = new Map(course.map(lesson => [lesson.day, lesson]));
  return visible.map(({ day, started, completed }) => {
    const rate = started ? Math.round(completed / started * 100) : null;
    return `<tr><th scope="row"><small>Lesson ${escape(info.get(day).number)}</small>${escape(info.get(day).title)}</th><td>${escape(started)}</td><td>${escape(completed)}</td>
      <td>${rate === null ? '—' : `<span class="owner-rate"><progress value="${rate}" max="100" aria-label="Completion rate for lesson ${escape(info.get(day).number)}"></progress>${rate}%</span>`}</td></tr>`;
  }).join('');
}

function ownerLearnerRows(learners) {
  return learners.map(learner => `<tr>
    <th scope="row"><div class="owner-learner-identity">${ownerPicture(learner, true)}<div>
      <button type="button" class="owner-learner-link" data-owner-learner="${escape(learner.username)}">${escape(learner.displayName || learner.username)}</button>
      ${learner.displayName ? `<small>@${escape(learner.username)}</small>` : ''}</div></div></th>
    <td><span class="owner-badge" data-active="${Boolean(learner.active)}">${learner.signedIn ? 'Signed in' : learner.active ? 'Active this week' : 'Inactive this week'}</span></td>
    <td>${escape(formatDate(learner.lastLogin))}</td>
    <td><span class="owner-progress-count">${escape(learner.completedDays)} / ${course.length}</span>
      <progress value="${escape(learner.completedDays)}" max="${course.length}" aria-label="Lessons complete"></progress></td>
    <td>${learner.certified ? 'Issued' : learner.finalProjectComplete ? 'Capstone complete' : '—'}</td>
  </tr>`).join('');
}

function ownerPicture(learner, lazy = false) {
  const source = learner.hasAvatar ? '/api/owner-picture?username=' + encodeURIComponent(learner.username) : '';
  return profilePicture(learner, source, lazy);
}

function ownerLearnerDetails(learner) {
  const started = new Set(learner.startedDayNumbers);
  const completed = new Set(learner.completedDayNumbers);
  return `<header class="owner-dialog-header">
      <div class="dashboard-identity">${ownerPicture(learner)}<div><h2 id="owner-learner-title">${escape(learner.displayName || learner.username)}</h2><p>@${escape(learner.username)}</p></div></div>
      <form method="dialog"><button class="button" autofocus>Close</button></form>
    </header>
    <dl class="account-metrics">
      ${metric('Lessons complete', `${learner.completedDays} / ${course.length}`)}
      ${metric('Activities complete', learner.completedActivities ?? 0)}
      ${metric('Total sign-ins', learner.signIns)}
      ${metric('Joined', formatDate(learner.createdAt))}
      ${metric('Last sign-in', formatDate(learner.lastLogin))}
      ${metric('Last day studied', learner.lastStudyDay || '—')}
      ${metric('Final project', learner.finalProjectComplete ? 'Complete' : 'Pending')}
      ${metric('Certificate', learner.certified ? 'Issued' : 'Pending', learner.certified && learner.certificateIssuedAt ? formatDate(learner.certificateIssuedAt) : '')}
    </dl>
    <div class="owner-reset"><h3>Forgotten password</h3>
      <p>Create a link that lets this learner choose a new password. It works once, for 24 hours. Only send it if you’re sure who is asking.</p>
      <button type="button" class="button" id="owner-reset">Create reset link</button>
      <div id="owner-reset-result" hidden><label class="field">Reset link<input id="owner-reset-link" readonly></label>
        <button type="button" class="button" id="owner-reset-copy">Copy link</button></div>
      <p class="banner" role="status" id="owner-reset-status"></p></div>
    <h3>Lesson-by-lesson progress</h3>
    <ol class="owner-day-list">${course.map(lesson => {
      const status = completed.has(lesson.day) ? 'Complete' : started.has(lesson.day) ? 'In progress' : 'No reviews complete';
      return `<li data-complete="${completed.has(lesson.day)}"><span class="owner-day-number">${number(lesson.number)}</span>
        <strong>${escape(lesson.title)}</strong><span>${status}</span></li>`;
    }).join('')}</ol>`;
}

function downloadOwnerCsv(learners) {
  const rows = [
    ['Username', 'Display name', 'Joined UTC', 'Last sign-in UTC', 'Last day studied UTC', 'Sign-ins', 'Signed in',
      'Active this week', 'Activities complete', 'Lessons complete', 'Capstone complete', 'Certificate issued UTC'],
    ...learners.map(learner => [
      learner.username, learner.displayName, learner.createdAt ? new Date(learner.createdAt * 1000).toISOString() : '',
      learner.lastLogin ? new Date(learner.lastLogin * 1000).toISOString() : '', learner.lastStudyDay,
      learner.signIns, Boolean(learner.signedIn), Boolean(learner.active), learner.completedActivities,
      learner.completedDays, Boolean(learner.finalProjectComplete),
      learner.certificateIssuedAt ? new Date(learner.certificateIssuedAt * 1000).toISOString() : '',
    ]),
  ];
  const cell = value => {
    const text = String(value ?? '');
    const safe = /^[\s\uFEFF]*[=+\-@＝＋－＠]|^[\t\r\n]/u.test(text) ? "'" + text : text;
    return '"' + safe.replaceAll('"', '""') + '"';
  };
  const report = rows.map(row => row.map(cell).join(',')).join('\r\n');
  downloadFile('python-practice-lab-learners-' + new Date().toISOString().slice(0, 10) + '.csv', 'text/csv;charset=utf-8', '\uFEFF' + report);
}

// Finds an exercise from its saved ID, such as 12:ex-3.
function exerciseFor(activity) {
  const [day, id] = activity.split(':');
  const lesson = course.find(item => item.day === Number(day));
  const position = lesson?.tasks.findIndex(task => task.id === id) ?? -1;
  if (position < 0) return { title: activity, lesson: 'Removed exercise', url: '#owner' };
  return { title: lesson.tasks[position].title, lesson: `${lesson.number}. ${lesson.title}`, url: `#lesson/${day}/${(lesson.learn || 1) + position}` };
}

function helpRequestMarkup(request) {
  const exercise = exerciseFor(request.activity);
  return `<li data-help="${escape(request.id)}"><p class="help-message">${escape(request.message)}</p>
    <p class="owner-report-note">@${escape(request.username)} · ${escape(formatDate(request.createdAt))} · <a href="${exercise.url}">${escape(exercise.title)}</a> in ${escape(exercise.lesson)}</p>
    ${request.code ? `<details class="hint"><summary>Show their code</summary><pre class="code-view"><code>${escape(request.code)}</code></pre></details>` : ''}
    <button type="button" class="button" data-resolve="${escape(request.id)}">Mark as done</button></li>`;
}

function ownerHelpSection(data) {
  return `<div class="owner-report-grid owner-help-grid">
    <section class="panel account-panel-section" aria-labelledby="owner-help-title"><h2 id="owner-help-title">Learners who are stuck</h2>
      <p class="owner-empty" id="owner-help-empty"${data.helpRequests.length ? ' hidden' : ''}>No notes waiting. They appear here when a learner presses “I’m stuck”.</p>
      <ul class="owner-help" id="owner-help">${data.helpRequests.map(helpRequestMarkup).join('')}</ul><p class="banner" role="status" id="owner-help-status"></p></section>
    <section class="panel account-panel-section" aria-labelledby="owner-hard-title"><h2 id="owner-hard-title">Hardest exercises</h2>
      ${data.struggles.length ? `<div class="owner-table-wrap" tabindex="0" role="region" aria-label="Hardest exercises table"><table class="owner-table"><thead><tr>
        <th scope="col">Exercise</th><th scope="col">Got it wrong</th><th scope="col">Still unsolved</th><th scope="col">Wrong tries</th></tr></thead>
        <tbody>${data.struggles.map(row => { const exercise = exerciseFor(row.activity); return `<tr><th scope="row"><a href="${exercise.url}">${escape(exercise.title)}</a><small>${escape(exercise.lesson)}</small></th>
          <td>${escape(row.learners)}</td><td>${escape(row.unsolved)}</td><td>${escape(row.failures)}</td></tr>`; }).join('')}</tbody></table></div>
        <p class="owner-report-note">“Got it wrong” and “Still unsolved” count learners. Guests aren’t included.</p>`
    : '<p class="owner-empty">Exercises that learners get wrong will appear here.</p>'}</section></div>`;
}

function bindOwnerReset(username) {
  const status = main.querySelector('#owner-reset-status');
  const link = main.querySelector('#owner-reset-link');
  bind('#owner-reset', 'click', async event => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      const reset = await api('owner-reset', { username });
      link.value = `${location.origin}${location.pathname}#recover/${reset.username}/${reset.code}`;
      main.querySelector('#owner-reset-result').hidden = false;
      button.textContent = 'Create a new link';
      status.textContent = 'Ready to send. Any earlier link for this learner has stopped working.';
    } catch (error) { status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  bind('#owner-reset-copy', 'click', () => { link.select(); void copyText(link.value, status); });
}

function bindOwnerReports(data) {
  const learners = new Map(data.learners.map(learner => [learner.username, learner]));
  const dialog = main.querySelector('#owner-learner-dialog');
  const search = main.querySelector('#owner-learner-search');
  const filter = main.querySelector('#owner-learner-filter');
  const results = main.querySelector('#owner-learner-results');
  const empty = main.querySelector('#owner-learner-empty');
  const summary = main.querySelector('#owner-learner-count');
  const csv = main.querySelector('#owner-csv');
  let visible = data.learners;

  const updateLearners = () => {
    const term = search.value.trim().toLowerCase();
    const status = filter.value;
    visible = data.learners.filter(learner => {
      const matchesName = [learner.username, learner.displayName].some(name => (name ?? '').toLowerCase().includes(term));
      return matchesName && (status === 'all' || (status === 'inactive' ? !learner.active : learner[status]));
    });
    results.innerHTML = ownerLearnerRows(visible);
    results.closest('.owner-table-wrap').hidden = !visible.length;
    empty.hidden = Boolean(visible.length);
    summary.textContent = `Showing ${visible.length} of ${data.learners.length} learners`;
    csv.disabled = !visible.length;
  };

  bind('#owner-help', 'click', async event => {
    const button = event.target.closest('[data-resolve]');
    if (!button) return;
    const list = event.currentTarget;
    button.disabled = true;
    try {
      await api('owner-resolve', { id: Number(button.dataset.resolve) });
      button.closest('li').remove();
      main.querySelector('#owner-help-empty').hidden = Boolean(list.children.length);
    } catch (error) {
      main.querySelector('#owner-help-status').textContent = error.message;
      button.disabled = false;
    }
  });
  bind('#owner-trend-metric', 'change', event => {
    main.querySelector('#owner-trend').innerHTML = ownerTrendMarkup(data.trend, event.target.value);
  });
  bind('#owner-lesson-stage', 'change', event => {
    main.querySelector('#owner-lesson-rows').innerHTML = ownerLessonRows(data.lessons, event.target.value);
  });
  search.addEventListener('input', updateLearners);
  filter.addEventListener('change', updateLearners);
  csv.addEventListener('click', () => downloadOwnerCsv(visible));
  results.addEventListener('click', event => {
    const button = event.target.closest('[data-owner-learner]');
    if (!button) return;
    const learner = learners.get(button.dataset.ownerLearner);
    if (!learner) return;
    dialog.innerHTML = ownerLearnerDetails(learner);
    bindOwnerReset(learner.username);
    dialog.showModal();
  });
  updateLearners();
}

async function showOwner(id) {
  // Nothing here tells visitors that an owner area exists.
  if (!user) { showSignIn('#owner'); return; }
  if (!user.admin) { learning.home(); return; }
  show('<p class="loading" role="status">Loading owner dashboard…</p>');
  try {
    const data = await takeOwnerReport();
    if (id !== renderId) return;
    const average = data.totalAccounts
      ? Math.round(data.learners.reduce((sum, learner) => sum + learner.completedDays, 0) / data.totalAccounts / course.length * 100) : 0;
    show(`<section class="account-panel dashboard owner-dashboard">
      ${dashboardHeading('Owner dashboard', 'Learner activity', 'Track sign-ins and see how learners move through the course.', '<button id="refresh-owner" class="button">Refresh</button>')}
      <dl class="account-metrics owner-metrics">${metric('Learner accounts', data.totalAccounts)}
        ${metric('Signed-in learners', data.signedInAccounts, 'Accounts with a valid session')}
        ${metric('Active this week', data.activeThisWeek, 'Signed in or studied in the past 7 days')}
        ${metric('Total sign-ins', data.totalSignIns)}
        ${metric('Average course progress', average + '%', 'Lessons complete per learner')}
        ${metric('Certificates issued', data.certificatesIssued)}</dl>
      ${ownerHelpSection(data)}
      <div class="owner-report-grid">
        <section class="panel account-panel-section" aria-labelledby="owner-activity-title">
          <div class="owner-section-heading"><div><h2 id="owner-activity-title">Daily activity</h2><p>Last 14 days · UTC</p></div>
            <label>Metric<select id="owner-trend-metric">${Object.entries(ownerTrendLabels).map(([value, label]) => `<option value="${value}">${label}</option>`).join('')}</select></label></div>
          <div id="owner-trend">${ownerTrendMarkup(data.trend, 'activeLearners')}</div>
          <p class="owner-report-note">Sign-in, signup, and first completion history starts with this dashboard update. Study days include earlier records.</p>
        </section>
        <section class="panel account-panel-section" aria-labelledby="owner-lesson-title">
          <div class="owner-section-heading"><div><h2 id="owner-lesson-title">Lesson progress</h2><p>See which lessons learners finish.</p></div>
            <label>Path<select id="owner-lesson-stage"><option value="all">All lessons</option>
              ${catalog.paths.map(path => `<option value="${path.id}">${escape(path.title)}</option>`).join('')}</select></label></div>
          <div class="owner-table-wrap owner-lessons-scroll" tabindex="0" role="region" aria-label="Lesson progress table">
            <table class="owner-table"><thead><tr><th scope="col">Lesson</th><th scope="col">Started</th><th scope="col">Complete</th><th scope="col">Rate</th></tr></thead>
            <tbody id="owner-lesson-rows">${ownerLessonRows(data.lessons, 'all')}</tbody></table>
          </div>
          <p class="owner-report-note">A lesson starts when a learner completes at least one required activity. The rate compares completions with starts.</p>
        </section>
      </div>
      <section class="panel account-panel-section" aria-labelledby="learners-title">
        <h2 id="learners-title">Learners</h2>
        <div class="owner-learner-tools">
          <label>Search learners<input type="search" id="owner-learner-search" placeholder="Name or username"></label>
          <label>Status<select id="owner-learner-filter"><option value="all">All learners</option><option value="signedIn">Signed in</option>
            <option value="active">Active this week</option><option value="inactive">Inactive this week</option><option value="certified">Certificate issued</option></select></label>
          <button type="button" class="button" id="owner-csv">Export CSV</button>
        </div>
        <p class="owner-report-note" id="owner-learner-count" role="status"></p>
        <p class="owner-empty" id="owner-learner-empty" hidden>${data.learners.length ? 'No learners match these filters.' : 'Learner accounts will appear here when they sign up.'}</p>
        <div class="owner-table-wrap" tabindex="0" role="region" aria-label="Learner results">
          <table class="owner-table owner-learner-table"><thead><tr>
            <th scope="col">Learner</th><th scope="col">Activity</th><th scope="col">Last sign-in</th><th scope="col">Lessons complete</th><th scope="col">Certificate</th>
          </tr></thead><tbody id="owner-learner-results"></tbody></table>
        </div>
      </section>
      <dialog id="owner-learner-dialog" aria-labelledby="owner-learner-title"></dialog>
    </section>`);
    bindOwnerReports(data);
    bind('#refresh-owner', 'click', () => showOwner(id));
  } catch (error) {
    if (id === renderId) show(`<p role="alert">${escape(error.message)}</p>`);
  }
}

function render() {
  const id = ++renderId;
  cancel('Run stopped when you left the page.');
  const destination = location.hash;
  countPage();
  const [page, first, second] = destination.slice(1).split('/');
  if (page === 'lesson' && /^[0-9]+$/.test(first)) void learning.showLesson(id, first, second);
  else if (page === 'path') learning.showPath(first);
  else if (page === 'quiz') void learning.showQuiz(id, first);
  else if (page === 'cheatsheet') learning.showCheatsheet(first);
  else if (page === 'review') void learning.showReview(id);
  else if (page === 'placement') learning.showPlacement();
  else if (page === 'account') void showAccount(id);
  else if (page === 'certificate') void showCertificate(id);
  else if (page === 'recover') showRecover(first, second);
  else if (page === 'owner') void showOwner(id);
  else learning.home();
  window.scrollTo(0, 0);
}

async function start() {
  try {
    const visitor = lastVisitor();
    if (visitor === 'owner') prepareOwnerReport();
    let settled = false;
    const account = refreshAccount().catch(() => setAccount(null, guest)).then(() => { settled = true; });
    catalog = await api('catalog');
    course = catalog.lessons;
    learning = createCourse({
      main, show, escape, api, execute, warm, cancel, bind, flash, catalog, save,
      work: () => work, user: () => user, current: id => id === renderId,
      signIn: (destination, lesson) => showSignIn(destination, lesson),
    });
    addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); });
    // A visitor who was not signed in sees the home page at once, without waiting for the account check.
    if (!visitor && !settled && ['', '#home'].includes(location.hash)) {
      work = guest;
      render();
      await account;
      if (user) render();
      return;
    }
    await account;
    render();
  } catch (error) { show(`<p role="alert">${escape(error.message)}</p>`); }
}

void start();
