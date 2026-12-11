// The owner dashboard. Loaded only for the owner, so nobody else downloads it.

import { catalog, findExercise, findLesson, taskUrl } from './catalog.js';
import { dashboardHeading, metric, profilePicture } from './dashboard.js';
import { api } from './session.js';
import { bind, busy, copyText, currentPage, downloadFile, escape, formatDate, isCurrent, main, show, showError, showLoading } from './ui.js';

// ---------- loading the report ----------
// Fetched ahead of time when the owner opens the site, so the dashboard opens without a wait.
const freshFor = 5 * 60 * 1000;
let ready;

export function prepareReport() {
  ready = { at: Date.now(), report: api('owner') };
  ready.report.catch(() => { ready = null; });
}

function takeReport() {
  if (!ready || Date.now() - ready.at > freshFor) prepareReport();
  const { report } = ready;
  ready = null;
  return report;
}

export async function showOwner(notice = '') {
  const page = currentPage();
  showLoading('Loading owner dashboard…');
  try {
    const report = await takeReport();
    if (isCurrent(page)) drawReport(report, notice);
  } catch (error) {
    if (isCurrent(page)) showError(error);
  }
}

function drawReport(data, notice) {
  const average = data.totalAccounts
    ? Math.round(data.learners.reduce((sum, learner) => sum + learner.completedDays, 0) / data.totalAccounts / catalog.lessons.length * 100) : 0;
  show(`<section class="account-panel dashboard owner-dashboard">
    ${dashboardHeading('Owner dashboard', 'Learner activity', 'Track sign-ins and see how learners move through the course.', '<button id="refresh-owner" class="button">Refresh</button>')}
    <p class="banner" role="status" id="owner-notice">${escape(notice)}</p>
    <dl class="account-metrics owner-metrics">${metric('Learner accounts', data.totalAccounts)}
      ${metric('Signed-in learners', data.signedInAccounts, 'Accounts with a valid session')}
      ${metric('Active this week', data.activeThisWeek, 'Signed in or studied in the past 7 days')}
      ${metric('Total sign-ins', data.totalSignIns)}
      ${metric('Average course progress', average + '%', 'Lessons complete per learner')}
      ${metric('Certificates issued', data.certificatesIssued)}</dl>
    ${problemSection(data.problems)}
    ${helpSection(data)}
    <div class="owner-report-grid">
      <section class="panel account-panel-section" aria-labelledby="owner-activity-title">
        <div class="owner-section-heading"><div><h2 id="owner-activity-title">Daily activity</h2><p>Last 14 days · UTC</p></div>
          <label>Metric<select id="owner-trend-metric">${Object.entries(trendLabels).map(([value, label]) => `<option value="${value}">${label}</option>`).join('')}</select></label></div>
        <div id="owner-trend">${trendMarkup(data.trend, 'activeLearners')}</div>
        <p class="owner-report-note">Sign-in, signup, and first completion history starts with this dashboard update. Study days include earlier records.</p>
      </section>
      <section class="panel account-panel-section" aria-labelledby="owner-lesson-title">
        <div class="owner-section-heading"><div><h2 id="owner-lesson-title">Lesson progress</h2><p>See which lessons learners finish.</p></div>
          <label>Path<select id="owner-lesson-stage"><option value="all">All lessons</option>
            ${catalog.paths.map(path => `<option value="${path.id}">${escape(path.title)}</option>`).join('')}</select></label></div>
        <div class="owner-table-wrap owner-lessons-scroll" tabindex="0" role="region" aria-label="Lesson progress table">
          <table class="owner-table"><thead><tr><th scope="col">Lesson</th><th scope="col">Started</th><th scope="col">Complete</th><th scope="col">Rate</th></tr></thead>
          <tbody id="owner-lesson-rows">${lessonRows(data.lessons, 'all')}</tbody></table>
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
  bindReport(data);
  bind('#refresh-owner', 'click', () => showOwner());
  bindProblems();
}

function bindReport(data) {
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
    results.innerHTML = learnerRows(visible);
    results.closest('.owner-table-wrap').hidden = !visible.length;
    empty.hidden = Boolean(visible.length);
    summary.textContent = `Showing ${visible.length} of ${data.learners.length} learners`;
    csv.disabled = !visible.length;
  };

  bind('#owner-help', 'click', event => {
    const button = event.target.closest('[data-resolve]');
    if (!button) return;
    const list = event.currentTarget;
    void busy(button, main.querySelector('#owner-help-status'), async () => {
      await api('owner-resolve', { id: Number(button.dataset.resolve) });
      button.closest('li').remove();
      main.querySelector('#owner-help-empty').hidden = Boolean(list.children.length);
    });
  });
  bind('#owner-trend-metric', 'change', event => {
    main.querySelector('#owner-trend').innerHTML = trendMarkup(data.trend, event.target.value);
  });
  bind('#owner-lesson-stage', 'change', event => {
    main.querySelector('#owner-lesson-rows').innerHTML = lessonRows(data.lessons, event.target.value);
  });
  search.addEventListener('input', updateLearners);
  filter.addEventListener('change', updateLearners);
  csv.addEventListener('click', () => downloadCsv(visible));
  results.addEventListener('click', event => {
    const button = event.target.closest('[data-owner-learner]');
    if (!button) return;
    const learner = learners.get(button.dataset.ownerLearner);
    if (!learner) return;
    dialog.innerHTML = learnerDetails(learner);
    bindReset(learner.username);
    bindDelete(learner.username);
    dialog.showModal();
  });
  updateLearners();
}

// ---------- daily activity ----------
const trendLabels = {
  activeLearners: 'Learners who studied',
  signIns: 'Sign-ins',
  newLearners: 'New accounts',
  completions: 'First activity completions',
};

const dayLabel = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', timeZone: 'UTC' });

function trendMarkup(trend, metricName) {
  const values = trend.map(row => row[metricName]);
  const peak = Math.max(...values);
  const max = Math.max(2, Math.ceil(peak / 2) * 2);
  const dates = trend.map(row => dayLabel.format(new Date(row.date + 'T00:00:00Z')));
  const label = trendLabels[metricName];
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

// ---------- lessons ----------
function lessonRows(lessons, path) {
  const visible = lessons.filter(({ day }) => path === 'all' || findLesson(day).path === path);
  return visible.map(({ day, started, completed }) => {
    const { number, title } = findLesson(day);
    const rate = started ? Math.round(completed / started * 100) : null;
    return `<tr><th scope="row"><small>Lesson ${number}</small>${escape(title)}</th><td>${escape(started)}</td><td>${escape(completed)}</td>
      <td>${rate === null ? '—' : `<span class="owner-rate"><progress value="${rate}" max="100" aria-label="Completion rate for lesson ${number}"></progress>${rate}%</span>`}</td></tr>`;
  }).join('');
}

// ---------- learners ----------
function learnerRows(learners) {
  return learners.map(learner => `<tr>
    <th scope="row"><div class="owner-learner-identity">${learnerPicture(learner, true)}<div>
      <button type="button" class="owner-learner-link" data-owner-learner="${escape(learner.username)}">${escape(learner.displayName || learner.username)}</button>
      ${learner.displayName ? `<small>@${escape(learner.username)}</small>` : ''}</div></div></th>
    <td><span class="owner-badge" data-active="${learner.active}">${learner.signedIn ? 'Signed in' : learner.active ? 'Active this week' : 'Inactive this week'}</span></td>
    <td>${escape(formatDate(learner.lastLogin))}</td>
    <td><span class="owner-progress-count">${escape(learner.completedDays)} / ${catalog.lessons.length}</span>
      <progress value="${escape(learner.completedDays)}" max="${catalog.lessons.length}" aria-label="Lessons complete"></progress></td>
    <td>${learner.certified ? 'Issued' : learner.finalProjectComplete ? 'Capstone complete' : '—'}</td>
  </tr>`).join('');
}

function learnerPicture(learner, lazy = false) {
  const source = learner.hasAvatar ? '/api/owner-picture?username=' + encodeURIComponent(learner.username) : '';
  return profilePicture(learner, source, lazy);
}

function learnerDetails(learner) {
  const started = new Set(learner.startedDayNumbers);
  const completed = new Set(learner.completedDayNumbers);
  return `<header class="owner-dialog-header">
      <div class="dashboard-identity">${learnerPicture(learner)}<div><h2 id="owner-learner-title">${escape(learner.displayName || learner.username)}</h2><p>@${escape(learner.username)}</p></div></div>
      <form method="dialog"><button class="button" autofocus>Close</button></form>
    </header>
    <dl class="account-metrics">
      ${metric('Lessons complete', `${learner.completedDays} / ${catalog.lessons.length}`)}
      ${metric('Activities complete', learner.completedActivities)}
      ${metric('Total sign-ins', learner.signIns)}
      ${metric('Joined', formatDate(learner.createdAt))}
      ${metric('Last sign-in', formatDate(learner.lastLogin))}
      ${metric('Last day studied', learner.lastStudyDay || '—')}
      ${metric('Final project', learner.finalProjectComplete ? 'Complete' : 'Pending')}
      ${metric('Certificate', learner.certified ? 'Issued' : 'Pending', learner.certified ? formatDate(learner.certificateIssuedAt) : '')}
    </dl>
    <div class="owner-reset"><h3>Forgotten password</h3>
      <p>Create a link that lets this learner choose a new password. It works once, for 24 hours. Only send it if you’re sure who is asking.</p>
      <button type="button" class="button" id="owner-reset">Create reset link</button>
      <div id="owner-reset-result" hidden><label class="field">Reset link<input id="owner-reset-link" readonly></label>
        <button type="button" class="button" id="owner-reset-copy">Copy link</button></div>
      <p class="banner" role="status" id="owner-reset-status"></p></div>
    <details class="danger-zone"><summary>Delete this learner</summary>
      <p>This erases the account and all of its progress, results, and notes for good. It can’t be undone.</p>
      <form id="owner-delete">
        <label class="field">Type ${escape(learner.username)} to confirm<input name="username" required maxlength="30" autocomplete="off" autocapitalize="none" spellcheck="false"></label>
        <button class="button danger" disabled>Delete for good</button><p class="banner" role="alert" id="owner-delete-status"></p>
      </form></details>
    <h3>Lesson-by-lesson progress</h3>
    <ol class="owner-day-list">${catalog.lessons.map(lesson => {
      const status = completed.has(lesson.day) ? 'Complete' : started.has(lesson.day) ? 'In progress' : 'No reviews complete';
      return `<li data-complete="${completed.has(lesson.day)}"><span class="owner-day-number">${String(lesson.number).padStart(2, '0')}</span>
        <strong>${escape(lesson.title)}</strong><span>${status}</span></li>`;
    }).join('')}</ol>`;
}

function bindReset(username) {
  const status = main.querySelector('#owner-reset-status');
  const link = main.querySelector('#owner-reset-link');
  bind('#owner-reset', 'click', event => {
    const button = event.currentTarget;
    void busy(button, status, async () => {
      const reset = await api('owner-reset', { username });
      link.value = `${location.origin}${location.pathname}#recover/${reset.username}/${reset.code}`;
      main.querySelector('#owner-reset-result').hidden = false;
      button.textContent = 'Create a new link';
      status.textContent = 'Ready to send. Any earlier link for this learner has stopped working.';
    });
  });
  bind('#owner-reset-copy', 'click', () => { link.select(); void copyText(link.value, status); });
}

// The button works only once the exact username is typed, so nobody is deleted by a stray click.
function bindDelete(username) {
  const form = main.querySelector('#owner-delete');
  const button = form.querySelector('button');
  form.addEventListener('input', () => { button.disabled = form.elements.username.value.trim() !== username; });
  form.addEventListener('submit', event => {
    event.preventDefault();
    void busy(button, form.querySelector('#owner-delete-status'), async () => {
      await api('owner-delete', { username });
      if (!form.isConnected) return;
      main.querySelector('#owner-learner-dialog').close();
      await showOwner(`@${username} and everything about them was deleted.`);
    });
  });
}

function downloadCsv(learners) {
  const timestamp = seconds => seconds ? new Date(seconds * 1000).toISOString() : '';
  const rows = [
    ['Username', 'Display name', 'Joined UTC', 'Last sign-in UTC', 'Last day studied UTC', 'Sign-ins', 'Signed in',
      'Active this week', 'Activities complete', 'Lessons complete', 'Capstone complete', 'Certificate issued UTC'],
    ...learners.map(learner => [
      learner.username, learner.displayName, timestamp(learner.createdAt),
      timestamp(learner.lastLogin), learner.lastStudyDay,
      learner.signIns, learner.signedIn, learner.active, learner.completedActivities,
      learner.completedDays, learner.finalProjectComplete,
      timestamp(learner.certificateIssuedAt),
    ]),
  ];
  // A spreadsheet would run text that starts like a formula, so that text gets a quote in front.
  const cell = value => {
    const text = String(value ?? '');
    const safe = /^[\s\uFEFF]*[=+\-@＝＋－＠]|^[\t\r\n]/u.test(text) ? "'" + text : text;
    return '"' + safe.replaceAll('"', '""') + '"';
  };
  const report = rows.map(row => row.map(cell).join(',')).join('\r\n');
  downloadFile('python-practice-lab-learners-' + new Date().toISOString().slice(0, 10) + '.csv', 'text/csv;charset=utf-8', '\uFEFF' + report);
}

// ---------- where learners get stuck ----------
function exerciseLink(activity, separator) {
  const found = findExercise(activity);
  if (!found) return `${escape(activity)}${separator}<small>Removed exercise</small>`;
  const { lesson, task } = found;
  return `<a href="${taskUrl(lesson, task)}">${escape(task.title)}</a>${separator}<small>${lesson.number}. ${escape(lesson.title)}</small>`;
}

function helpRequestMarkup(request) {
  return `<li data-help="${escape(request.id)}"><p class="help-message">${escape(request.message)}</p>
    <p class="owner-report-note">@${escape(request.username)} · ${escape(formatDate(request.createdAt))} · ${exerciseLink(request.activity, ' in ')}</p>
    ${request.code ? `<details class="hint"><summary>Show their code</summary><pre class="code-view"><code>${escape(request.code)}</code></pre></details>` : ''}
    <button type="button" class="button" data-resolve="${escape(request.id)}">Mark as done</button></li>`;
}

// Pages that broke for a visitor. Nothing is shown while everything works.
function problemSection(problems) {
  if (!problems) return '<p class="banner" role="status">Error alerts are not switched on yet. Run <code>npm run db:setup</code> once to add them.</p>';
  if (!problems.length) return '';
  return `<section class="panel account-panel-section owner-problems" aria-labelledby="owner-problems-title"><h2 id="owner-problems-title">Pages with errors</h2>
    <p class="owner-report-note">Something on these pages broke for a visitor. Send the details to whoever looks after the code.</p>
    <ul class="owner-help">${problems.map(problem => `<li data-problem="${escape(problem.id)}"><p class="help-message">${escape(problem.message)}</p>
      <p class="owner-report-note">${problem.page === '/' ? 'Home page' : escape(problem.page)} · ${escape(problem.total)} ${problem.total === 1 ? 'time' : 'times'} · last on ${escape(formatDate(problem.lastSeen))} · ${escape(problem.browser)}</p>
      <button type="button" class="button" data-fixed="${escape(problem.id)}">Mark as fixed</button></li>`).join('')}</ul><p class="banner" role="status" id="owner-problem-status"></p></section>`;
}

function bindProblems() {
  main.querySelectorAll('[data-fixed]').forEach(button => button.addEventListener('click', () => void busy(button, main.querySelector('#owner-problem-status'), async () => {
    await api('owner-problem', { id: Number(button.dataset.fixed) });
    button.closest('li').remove();
    if (!main.querySelector('[data-problem]')) main.querySelector('.owner-problems')?.remove();
  })));
}

function helpSection(data) {
  return `<div class="owner-report-grid owner-help-grid">
    <section class="panel account-panel-section" aria-labelledby="owner-help-title"><h2 id="owner-help-title">Learners who are stuck</h2>
      <p class="owner-empty" id="owner-help-empty"${data.helpRequests.length ? ' hidden' : ''}>No notes waiting. They appear here when a learner presses “I’m stuck”.</p>
      <ul class="owner-help" id="owner-help">${data.helpRequests.map(helpRequestMarkup).join('')}</ul><p class="banner" role="status" id="owner-help-status"></p></section>
    <section class="panel account-panel-section" aria-labelledby="owner-hard-title"><h2 id="owner-hard-title">Hardest exercises</h2>
      ${data.struggles.length ? `<div class="owner-table-wrap" tabindex="0" role="region" aria-label="Hardest exercises table"><table class="owner-table"><thead><tr>
        <th scope="col">Exercise</th><th scope="col">Got it wrong</th><th scope="col">Still unsolved</th><th scope="col">Wrong tries</th></tr></thead>
        <tbody>${data.struggles.map(row => `<tr><th scope="row">${exerciseLink(row.activity, '<br>')}</th>
          <td>${escape(row.learners)}</td><td>${escape(row.unsolved)}</td><td>${escape(row.failures)}</td></tr>`).join('')}</tbody></table></div>
        <p class="owner-report-note">“Got it wrong” and “Still unsolved” count learners. Guests aren’t included.</p>`
    : '<p class="owner-empty">Exercises that learners get wrong will appear here.</p>'}</section></div>`;
}
