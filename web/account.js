// My account: progress, profile, password, guest progress, and the course certificate.

import { activityOf, catalog, coreLessons, findExercise, lessonsOf, required } from './catalog.js';
import { dashboardHeading, metric, profilePicture } from './dashboard.js';
import { complete, totalXp } from './progress.js';
import { api, guest, refreshAccount, signOut, user, work } from './session.js';
import { showRecoveryCode, showSignIn } from './sign-in.js';
import { bind, busy, count, currentPage, escape, formatDate, isCurrent, main, redraw, show, showError, showLoading } from './ui.js';

export async function showAccount() {
  if (!user) { showSignIn('#account'); return; }
  const page = currentPage();
  showLoading('Loading your account…');
  try {
    await refreshAccount();
    if (!isCurrent(page)) return;
    if (user) drawAccount(); else showSignIn('#account');
  } catch (error) {
    if (isCurrent(page)) showError(error);
  }
}

function drawAccount(message = '') {
  const finished = catalog.lessons.filter(complete).length;
  const core = coreLessons();
  const coreDone = core.filter(complete).length;
  const finishedPaths = catalog.paths.filter(path => lessonsOf(path).every(complete));
  const achievements = [
    ['First lesson', finished >= 1],
    ['Three-day streak', user.longestStreak >= 3],
    ['First path complete', finishedPaths.length >= 1],
    ['Python Developer', coreDone === core.length],
  ];
  const progress = coreDone < core.length ? '<a class="button primary" href="#home">Continue learning →</a>' : '<a class="button primary" href="#certificate">View certificate →</a>';
  const records = guestRecords();
  show(`<section class="account-panel dashboard">
    ${dashboardHeading('My account', user.displayName || user.username, `Progress for @${user.username}`, progress, profilePicture(user))}
    <dl class="account-metrics">${metric('Lessons complete', `${finished} / ${catalog.lessons.length}`, `${finishedPaths.length} of ${catalog.paths.length} paths finished`)}
      ${metric('Experience', `${totalXp()} XP`, '10 XP per exercise, plus quiz and review bonuses')}
      ${metric('Current streak', count(user.currentStreak, 'day'), 'Complete an activity each day')}
      ${metric('Longest streak', count(user.longestStreak, 'day'))}</dl>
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

  bind('#avatar-form', 'submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const removing = event.submitter?.value === 'remove';
    void busy([...form.querySelectorAll('button')], form.querySelector('#avatar-status'), async () => {
      const avatar = removing ? '' : await preparePicture(form.elements.picture.files[0]);
      await api('avatar', { avatar });
      await refreshAccount();
      if (form.isConnected) drawAccount(removing ? 'Profile picture removed.' : 'Profile picture saved.');
    });
  });
  bindForm('#profile', '#profile-status', async (form, fields) => {
    await api('profile', fields);
    await refreshAccount();
    if (form.isConnected) drawAccount('Profile saved.');
  });
  bindForm('#password', '#password-status', async (form, fields, status) => {
    const { recoveryCode } = await api('password', fields);
    form.reset();
    status.textContent = 'Password changed.';
    if (recoveryCode && form.isConnected) showRecoveryCode(recoveryCode, '#account');
  });
  bindForm('#new-code', '#code-status', async (form, fields) => {
    const { recoveryCode } = await api('recovery-code', fields);
    form.reset();
    if (form.isConnected) showRecoveryCode(recoveryCode, '#account');
  });
  const notice = main.querySelector('#message');
  bind('#logout', 'click', event => void busy(event.currentTarget, notice, async () => {
    await signOut();
    redraw();
  }));
  bind('#import', 'click', event => void busy(event.currentTarget, notice, async () => {
    for (const batch of inBatches(records)) await api('import', { records: batch });
    await refreshAccount();
    if (notice.isConnected) drawAccount(`Imported ${count(records.length, 'guest activity', 'guest activities')}.`);
  }));
}

// Sends a form's fields, with its button switched off until the answer arrives.
function bindForm(selector, statusSelector, action) {
  bind(selector, 'submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const status = form.querySelector(statusSelector);
    void busy(event.submitter, status, () => action(form, Object.fromEntries(new FormData(form)), status));
  });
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

// ---------- guest progress ----------
// Work done before signing in that this account does not have yet.
function guestRecords() {
  return Object.entries(guest)
    .filter(([activity]) => !work[activity] && (activity === '0:state' || findExercise(activity)?.lesson.free))
    .map(([activity, { draft, status }]) => ({ activity, draft, status }));
}

// The server takes up to 40 records at a time, and 500 KB.
function inBatches(records) {
  const batches = [];
  let room = 0;
  for (const record of records) {
    const bytes = new TextEncoder().encode(JSON.stringify(record)).length;
    if (!batches.length || batches.at(-1).length === 40 || bytes > room) {
      batches.push([]);
      room = 400000;
    }
    batches.at(-1).push(record);
    room -= bytes;
  }
  return batches;
}

// ---------- certificate ----------
function certificateMarkup(certificate) {
  return `<article class="certificate-paper" aria-label="Printable course certificate">
      <div class="certificate-brand"><span class="certificate-mark" aria-hidden="true">&gt;_</span><p class="eyebrow">Python Practice Lab</p></div>
      <h2>Certificate of Completion</h2>
      <p class="certificate-award">Awarded to</p><p class="certificate-name">${escape(certificate.displayName)}</p>
      <p class="certificate-description">For completing the Python Developer career path — Python Fundamentals, Intermediate Python, and Professional Python — and its capstone project.</p>
      <dl class="certificate-meta"><div><dt>Issued</dt><dd>${escape(formatDate(certificate.issuedAt))}</dd></div><div><dt>Certificate ID</dt><dd>${escape(certificate.code)}</dd></div></dl>
    </article>`;
}

export async function showCertificate() {
  if (!user) { showSignIn('#certificate'); return; }
  const page = currentPage();
  showLoading('Loading your certificate…');
  try {
    const data = await api('certificate');
    if (isCurrent(page)) drawCertificate(data);
  } catch (error) {
    if (isCurrent(page)) showError(error);
  }
}

function drawCertificate(data) {
  const requiredTasks = coreLessons().flatMap(lesson => required(lesson).map(task => activityOf(lesson, task)));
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
  bind('#issue-certificate', 'click', event => {
    const status = main.querySelector('#certificate-status');
    void busy(event.currentTarget, status, async () => {
      const issued = await api('certificate', {});
      if (status.isConnected) drawCertificate(issued);
    });
  });
}
