// Signing in, creating an account, and getting back in with a recovery code.

import { api, refreshAccount, user } from './session.js';
import { bind, busy, copyText, downloadFile, escape, leaveFor, main, redraw, show } from './ui.js';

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
    ${signup ? '<p class="auth-switch">No email needed. See <a href="#privacy">what we keep about you</a>.</p>' : '<p class="auth-switch"><a href="#recover">Forgot your password?</a></p>'}
    <p class="auth-switch">${signup ? 'Already have an account?' : 'New here?'}
      <button class="text-button" type="button" id="auth-mode">${signup ? 'Sign in instead' : 'Create an account'}</button></p>
    <p class="banner" role="alert" id="message">${escape(notice)}</p>
  </form>`;
}

// `destination` is where to go afterwards, and `lesson` the one being unlocked, if any.
export function showSignIn(destination, lesson, notice = '', mode = 'login') {
  const title = lesson ? `Continue with “${lesson.title}”` : mode === 'signup' ? 'Create your account' : 'Sign in';
  show(`<section class="account-panel" aria-labelledby="sign-in-title">
    <a class="back" href="#home">← Home</a>
    <div class="account-lock panel">
      <div><p class="eyebrow">Python Practice Lab</p><h1 id="sign-in-title">${escape(title)}</h1>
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
      if (!form.isConnected) { redraw(); return; }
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

// ---------- recovery codes ----------
// Shown once: the server keeps only a digest, so the code cannot be displayed again.
export function showRecoveryCode(code, next) {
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
  bind('#create-code', 'click', event => void busy(event.currentTarget, main.querySelector('#message'), async () => {
    const { recoveryCode } = await api('recovery-code', { currentPassword });
    showRecoveryCode(recoveryCode, next);
  }));
  bind('#skip-code', 'click', () => leaveFor(next));
  main.focus({ preventScroll: true });
}

// Opened from “Forgot your password?” or from a reset link, which fills in the username and code.
export function showRecover(username = '', code = '') {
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
  bind('#recover', 'submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const status = form.querySelector('#message');
    const { confirmPassword, ...fields } = Object.fromEntries(new FormData(form));
    if (fields.newPassword !== confirmPassword) {
      status.textContent = 'The passwords do not match.';
      form.elements.confirmPassword.focus();
      return;
    }
    void busy(form.querySelector('button'), status, async () => {
      const { recoveryCode } = await api('recover', fields);
      await refreshAccount();
      showRecoveryCode(recoveryCode, '#home');
    });
  });
}
