import { reviewIds, showBook } from './lesson-reader.js';
import { showQuiz } from './quiz.js';
import { showReview } from './review.js';
import { showProject } from './project.js';
import { icon } from './icons.js';

const main = document.querySelector('#main');
const localKey = 'python-practice-lab-guest-v1';
const channel = 'python-practice-lab';
const number = day => String(day).padStart(2, '0');
const key = (day, task) => `${day.day}:${task.id}`;
const escape = value => String(value ?? '').replace(/[&<>"']/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[character]);
const link = (url, name) => `<a href="${escape(url)}" target="_blank" rel="noopener noreferrer">${name} ↗</a>`;
let course = [];
let user;
let work = {};
let guest = {};
let renderId = 0;
let traceTimer;
let stopBookTrace;
let frame;
let frameReady;
let activeRun;
let runId = 0;

try { guest = JSON.parse(localStorage.getItem(localKey)) || {}; } catch { guest = {}; }

async function api(path, body) {
  const response = await fetch(`/api/${path}`, body === undefined ? {} : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  let data = {};
  try { data = await response.json(); } catch { data = {}; }
  if (!response.ok) {
    const error = new Error(data.error || `Request failed (${response.status}). Please try again.`);
    error.status = response.status;
    throw error;
  }
  return data;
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
  document.querySelector('#account-link').textContent = user ? 'My account' : 'Sign in';
  document.querySelector('#owner-link').hidden = !user?.admin;
}

async function refreshAccount() {
  const { user: account } = await api('me');
  const activity = account ? await api('work') : guest;
  setAccount(account, activity);
}

async function save(day, task, fields) {
  const activity = key(day, task);
  const account = user;
  const records = work;
  if (account) await api('save', { activity, ...fields });
  const previous = records[activity];
  const changed = fields.draft !== undefined && fields.draft !== previous?.draft;
  records[activity] = { ...previous, ...(changed ? { status: '', assessment: null } : {}), ...fields };
  if (!account) {
    try { localStorage.setItem(localKey, JSON.stringify(guest)); } catch {}
  }
}

function complete(day) {
  return !locked(day.day) && reviewIds.every(id => work[day.day + ':' + id]?.status);
}

const lessonRoute = /^#day\/([1-9]\d*)(?:\/(?:learn(?:\/(?:topic-\d+(?:\/exercise)?|worked-\d+))?\/?|quiz|practice(?:\/[a-z\d-]+)?))?$/;
const resumeKey = () => 'python-practice-lab-resume:' + (user?.username || ':guest');

function rememberLesson(route) {
  if (!lessonRoute.test(route)) return;
  try { localStorage.setItem(resumeKey(), route); } catch {}
}

function learningDestination(next) {
  let saved;
  try { saved = localStorage.getItem(resumeKey()); } catch {}
  const match = lessonRoute.exec(saved || '');
  if (match && !locked(Number(match[1])) && course.some(day => day.day === Number(match[1]))) return saved;

  const draft = reviewIds.find(id => {
    const record = work[`${next.day}:${id}`];
    return record?.draft && !record.status;
  });
  return `#day/${next.day}/${draft ? `practice/${draft}` : 'learn'}`;
}

const freeDays = 3;
const locked = day => !user && day > freeDays;
const courseActivityDay = activity => Number(activity.split(':', 1)[0]);
const reviewCount = () => course.reduce((total, day) => total + reviewIds.filter(id => work[day.day + ':' + id]?.status).length, 0);

const stages = ['First steps', 'Control flow', 'Work with data', 'Tools and projects', 'Build for the web', 'Python for AI'];
const stageFor = day => Math.floor((day - 1) / 6);
const passedChallenge = day => !locked(day.day) && (work[day.day + ':practice']?.status === 'passed'
  || reviewIds.slice(0, 2).every(id => work[day.day + ':' + id]?.status));
const points = () => Object.entries(work).filter(([activity, record]) => !locked(courseActivityDay(activity)) && record?.status).length * 10;

const ranks = ['Script Novice', 'Bug Hunter', 'Loop Architect', 'Data Crafter', 'Web Builder', 'AI Engineer'];
function levelFor(xp) {
  const level = Math.floor(xp / 50) + 1;
  const rank = ranks[Math.min(ranks.length - 1, Math.floor((level - 1) / 2))];
  const inLevel = xp % 50;
  return { level, rank, inLevel, nextAt: 50 };
}

let combo = 0;
function showXpToast(title, detail = '') {
  let toast = document.querySelector('#xp-toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'xp-toast';
    toast.className = 'xp-toast';
    toast.setAttribute('role', 'status');
    toast.setAttribute('aria-live', 'polite');
    document.body.appendChild(toast);
  }
  toast.innerHTML = `<strong>${icon('check')}${escape(title)}</strong>${detail ? `<span>${escape(detail)}</span>` : ''}`;
  toast.classList.remove('visible');
  void toast.offsetWidth;
  toast.classList.add('visible');
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => toast.classList.remove('visible'), 3400);
}

function dayTabs(day, current) {
  return `<nav class="day-tabs" aria-label="Day ${day.day} pages">
    <a href="#day/${day.day}/learn" ${current === 'learn' ? 'aria-current="page"' : ''}>Learn</a>
    <a href="#day/${day.day}/practice" ${current === 'practice' ? 'aria-current="page"' : ''}>Practice</a>
  </nav>`;
}

function gallery() {
  const done = course.filter(day => complete(day)).length;
  const cleared = course.filter(passedChallenge).length;
  const next = course.find(day => !complete(day)) ?? course.at(-1);
  const destination = learningDestination(next);
  const startLabel = destination === '#day/1/learn' && next.day === 1 ? 'Start day 1'
    : locked(Number(lessonRoute.exec(destination)?.[1])) ? 'Sign in to continue' : 'Continue learning';
  const xp = points();
  const { level, rank, inLevel, nextAt } = levelFor(xp);
  const streak = user?.currentStreak ?? 0;
  const activeStage = stageFor(next.day);
  const questTarget = locked(next.day) ? '#account' : `#day/${next.day}/practice/debug`;
  show(`<div class="home-workspace">
    <section class="player-hud panel" aria-label="Player progress">
      <div class="hud-rank">
        <span class="hud-level">Lv. ${level}</span>
        <div><strong>${escape(rank)}</strong><span>${xp} XP total · ${inLevel}/${nextAt} XP to Lv. ${level + 1}</span></div>
      </div>
      <div class="hud-bar"><progress value="${inLevel}" max="${nextAt}" aria-label="Level progress"></progress></div>
      <div class="hud-stats">
        <span class="hud-pill">${icon('streak')} ${streak}d streak</span>
        <span class="hud-pill">${icon('code')} ${cleared}/${course.length} quests</span>
      </div>
    </section>
    <section class="hero" data-enter>
    <div><div class="eyebrow">Active Quest · Day ${number(next.day)}</div><h1>Learn Python<span>by doing it.</span></h1>
    <p>Skip the wall of text: run real code, squash bugs, and level up one bite-sized mission at a time.</p>
    ${user ? '' : '<p class="hero-access">Days 1–3 are open right away. Sign in anytime to save XP and unlock all 36 days.</p>'}
    <div class="hero-actions"><a class="action" href="${escape(destination)}">${startLabel} <span aria-hidden="true">→</span></a>
      <a class="button" href="${escape(questTarget)}">${icon('bug')} Jump to Bug Fix</a>
      <a class="button" href="#review">Quick review</a></div></div>
    <div class="terminal" aria-label="Animated example of a Python loop">
    <div class="terminal-head"><span>running_total.py</span><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span></div>
    <pre>readings = [2, 4, 6]\ntotal = 0\n\n<span>for</span> reading <span>in</span> readings:\n    total += reading\n\n<span>print</span>(total)</pre>
    <div class="trace-line"><span id="hero-state" aria-live="polite">total = 0</span><button id="hero-step" type="button">Step →</button></div></div>
  </section>
  <aside class="home-explorer" aria-labelledby="finder-title"><div class="panel">
    <h2 id="finder-title">Find a lesson</h2>
    <input type="search" class="finder-search" id="lesson-finder" aria-label="Search lessons" placeholder="Try slicing or loops" maxlength="80">
    <p class="finder-status" id="finder-status" role="status"></p><ul class="finder-results" id="finder-results"></ul>
  </div></aside>
  <section class="home-curriculum" aria-labelledby="curriculum"><div class="course-head"><h2 id="curriculum">Quest Map</h2><span class="progress-label">${done} / ${course.length} days complete</span></div>
  <div class="course-progress"><strong>${xp} XP</strong><span>${cleared} / ${course.length} coding challenges passed</span><progress value="${cleared}" max="${course.length}" aria-label="Coding challenges passed"></progress></div>
  ${stages.map((name, index) => {
    const days = course.filter(day => stageFor(day.day) === index);
    const wins = days.filter(passedChallenge).length;
    const isOpen = index === activeStage;
    return `<details class="stage stage-accordion" data-stage="${index}"${isOpen ? ' open' : ''}>
      <summary class="stage-head"><span class="stage-title-wrap"><strong id="stage-${index}">${index + 1}. ${name}</strong><small>${wins} / ${days.length} cleared</small></span><progress value="${wins}" max="${days.length}" aria-label="${name} progress"></progress></summary>
      <div class="path">${days.map(day => {
        const finished = complete(day);
        const dayCleared = passedChallenge(day);
        return `<a class="day${finished ? ' done' : ''}${locked(day.day) ? ' day-locked' : ''}" href="#day/${day.day}/learn">
          <span class="day-top"><span class="day-node">${number(day.day)}</span><span class="day-state">${locked(day.day) ? icon('lock') + ' Locked' : finished ? icon('check') + ' Complete' : dayCleared ? icon('check') + ' Cleared' : icon('play') + ' Play'}</span></span><strong>${escape(day.title)}</strong></a>`;
      }).join('')}</div></details>`;
  }).join('')}</section></div>`);
  setupLessonFinder(Number(lessonRoute.exec(destination)?.[1]) || next.day);
  const states = ['total = 0', 'reading = 2 → total = 2', 'reading = 4 → total = 6', 'reading = 6 → total = 12', 'output → 12'];
  let index = 0;
  bind('#hero-step', 'click', () => {
    index = (index + 1) % states.length;
    flash(main.querySelector('#hero-state'), states[index]);
    main.querySelector('#hero-step').textContent = index === states.length - 1 ? 'Restart ↻' : 'Step →';
  });
}

function flash(element, text) {
  element.textContent = text;
  element.classList.remove('flash');
  void element.offsetWidth;
  element.classList.add('flash');
}

function setupLessonFinder(next) {
  const input = main.querySelector('#lesson-finder');
  const list = main.querySelector('#finder-results');
  const status = main.querySelector('#finder-status');
  const searchData = course.map(day => {
    const topics = day.topicTitles ?? [];
    return { day, topics, search: [day.day, day.title, day.summary, ...(day.guide?.ideas ?? []), ...topics].join(' ').toLowerCase() };
  });
  const showResults = () => {
    const query = input.value.trim().toLowerCase();
    const words = query ? query.split(/\s+/) : [];
    const matches = query ? searchData.filter(item => words.every(word => item.search.includes(word)))
      : searchData.slice(next - 1, next + 3);
    const shown = matches.slice(0, 6);
    status.textContent = query ? (matches.length > shown.length
      ? 'Showing ' + shown.length + ' of ' + matches.length + ' matches.'
      : matches.length ? matches.length + (matches.length === 1 ? ' lesson found.' : ' lessons found.') : 'No matches. Try a different topic.')
      : 'Pick up from Day ' + next + '.';
    list.innerHTML = shown.map(({ day, topics }) => {
      const topic = query ? topics.find(title => words.every(word => title.toLowerCase().includes(word))) : '';
      const index = topic ? topics.indexOf(topic) : -1;
      const destination = '#day/' + day.day + '/learn' + (topic ? '/topic-' + (index + 1) : '');
      return `<li><a href="${destination}"><span>${number(day.day)}</span>${escape(day.title)}
        ${locked(day.day) ? '<small>Sign in to unlock</small>' : ''}
        ${topic && topic.toLowerCase() !== day.title.toLowerCase() ? `<small>${escape(topic)}</small>` : ''}</a></li>`;
    }).join('');
  };
  input.addEventListener('input', showResults);
  showResults();
}

function setupTrace(day) {
  if (!day.trace) return;
  let step = 0;
  const play = main.querySelector('#trace-play');
  const display = () => {
    const [code, state] = day.trace[step];
    flash(main.querySelector('#trace-state'), `${step + 1}/${day.trace.length}  ${code}  →  ${state}`);
  };
  const advance = () => { step = (step + 1) % day.trace.length; display(); };
  bind('#trace-step', 'click', advance);
  bind('#trace-play', 'click', () => {
    if (traceTimer) {
      clearInterval(traceTimer);
      traceTimer = null;
      play.textContent = 'Play';
    } else {
      advance();
      traceTimer = setInterval(advance, 1100);
      play.textContent = 'Pause';
    }
  });
  display();
}

function traceMarkup(day) {
  return `<div class="trace"><h3>${escape(day.traceTitle)}</h3><code id="trace-state" aria-live="polite"></code><div class="controls"><button class="button" id="trace-step">Step →</button><button class="button" id="trace-play">Play</button></div></div>`;
}

function showPractice(day, taskId) {
  const task = day.tasks.find(item => item.id === taskId) || day.tasks[0];
  const current = work[key(day, task)] || {};
  const hasEditor = task.kind !== 'local';
  const sourceWork = task.kind === 'source';
  const status = item => work[key(day, item)]?.status ? icon('check') + '<span class="icon-label">Completed</span>' : '';
  const completed = () => day.tasks.filter(item => work[key(day, item)]?.status).length;
  show(`<a class="back" href="#course">← Course map</a>
    <header class="lesson-header" data-enter><div class="eyebrow">Day ${number(day.day)} / ${course.length}</div>
    <h1 class="lesson-title">${escape(day.title)}</h1>${dayTabs(day, 'practice')}</header>
    <div class="workbench" data-stage="${stageFor(day.day)}"><aside class="panel tasks"><h2>Activities</h2><p class="activity-progress" id="activity-progress">${completed()} / ${day.tasks.length} done · ${points()} XP</p>
    ${day.tasks.length > 6 ? '<input type="search" id="activity-filter" class="activity-filter" aria-label="Filter activities" placeholder="Find an activity" maxlength="80"><p id="activity-filter-result" role="status"></p>' : ''}
    <div class="task-list">${day.tasks.map(item => `<button type="button" data-task="${escape(item.id)}" aria-current="${item.id === task.id}"><span>${escape(item.title)}${item.optional ? ' · optional' : ''}</span><span class="status" data-status="${escape(item.id)}">${status(item)}</span></button>`).join('')}</div>
    <div class="links">${link(day.source, day.topics ? 'Library documentation' : 'Original lesson')}</div></aside>
    <section class="panel practice">${task.focus ? `<div class="eyebrow activity-label">${escape(task.title)}</div>` : ''}<h2>${escape(task.focus || task.title)}</h2><p>${escape(task.prompt)}</p>
    ${task.id === 'practice' ? `<p class="links"><a href="#day/${day.day}/learn">Review the example in Learn →</a></p>` : ''}
    ${task.source ? `<p class="links">${link(task.source, 'Open this source exercise')}</p>` : ''}
    ${task.verify ? `<p><strong>Verify your work</strong><br>${escape(task.verify)}</p>` : ''}
    ${sourceWork && !task.verify ? `<p><strong>What to record</strong><br>Write down one input or example you tried and what happened. ${escape(day.guide.check)}</p>` : ''}
    ${day.trace && task.id === 'practice' ? traceMarkup(day) : ''}
    ${hasEditor ? `<div class="workspace"><div class="terminal-head"><span>solution.py</span><span>Python</span></div><textarea class="editor" id="code" aria-label="Python code" maxlength="22000" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off">${escape(current.draft ?? task.starter ?? '')}</textarea></div>
      ${sourceWork ? '<details class="hint"><summary>Program input</summary><textarea id="stdin" class="notes" aria-label="Program input, one value per line" placeholder="One input value per line"></textarea></details>' : ''}
      <div class="controls"><button class="button primary" id="run">Run</button>${task.expected !== undefined ? '<button class="button" id="check">Check answer</button>' : ''}<button class="button" id="stop" hidden>Stop</button><button class="button" id="reset">Reset editor</button></div>
      <pre class="output" id="output" role="status">${current.status === 'passed' ? 'Passed on a previous run.' : 'Output appears here.'}</pre>` : ''}
    ${task.hint ? `<details class="hint"><summary>Show a hint</summary><p>${escape(task.hint)}</p><details><summary>Expected output</summary><pre class="output">${escape(task.expected)}</pre></details></details>` : ''}
    ${task.kind !== 'python' ? `<label class="field" for="verification">Verification notes</label><textarea class="notes" id="verification" maxlength="1400" placeholder="What did you run and what result did you get?">${escape(hasEditor ? current.verification : current.draft)}</textarea><div class="controls"><button class="button primary" id="record">${current.status ? 'Update verification' : 'Record completion'}</button></div>` : ''}
    <div class="controls"><button class="button" id="save">Save draft</button></div>
    <div class="banner" id="message" role="status"></div></section></div>
    <div class="day-nav"><span>${day.day > 1 ? `<a class="button" href="#day/${day.day - 1}">← Previous day</a>` : ''}</span><span>${day.day < course.length ? `<a class="button" href="#day/${day.day + 1}">Next day →</a>` : '<a class="button" href="#course">Back to course →</a>'}</span></div>`);

  const taskButtons = [...main.querySelectorAll('[data-task]')];
  for (const button of taskButtons) {
    button.addEventListener('click', () => { location.hash = `day/${day.day}/practice/${button.dataset.task}`; });
  }
  bind('#activity-filter', 'input', ({ target }) => {
    const query = target.value.trim().toLowerCase();
    let matches = 0;
    taskButtons.forEach((button, index) => {
      const item = day.tasks[index];
      const searchable = [item.title, item.focus, item.prompt].join(' ').toLowerCase();
      button.hidden = !searchable.includes(query);
      if (!button.hidden) matches++;
    });
    main.querySelector('#activity-filter-result').textContent = query ? `${matches} ${matches === 1 ? 'activity' : 'activities'} found.` : '';
  });
  const code = main.querySelector('#code');
  const notes = main.querySelector('#verification');
  const message = main.querySelector('#message');
  const draft = () => {
    if (sourceWork && notes.value.trim()) return `${code.value}\n\n# Verification\n${notes.value.trim().split('\n').map(line => `# ${line}`).join('\n')}`;
    return code?.value ?? notes.value;
  };
  const showSaved = async fields => {
    try {
      const earned = fields.status && !work[key(day, task)]?.status;
      await save(day, task, fields);
      if (earned) flash(message, 'Activity complete · +10 XP');
      else message.textContent = fields.status ? 'Completion recorded.' : 'Draft saved.';
      const indicator = main.querySelector(`[data-status="${task.id}"]`);
      if (fields.status && message.isConnected && indicator) {
        indicator.innerHTML = icon('check') + '<span class="icon-label">Completed</span>';
        main.querySelector('#activity-progress').textContent = `${completed()} / ${day.tasks.length} done · ${points()} XP`;
      }
    } catch (error) { message.textContent = error.message; }
  };
  if (sourceWork && current.draft?.includes('\n\n# Verification\n')) {
    const [savedCode, savedNotes] = current.draft.split('\n\n# Verification\n');
    code.value = savedCode;
    notes.value = savedNotes.split('\n').map(line => line.replace(/^# /, '')).join('\n');
  }

  const run = async check => {
    const output = main.querySelector('#output');
    const stop = main.querySelector('#stop');
    const controls = ['#run', '#check'].map(id => main.querySelector(id)).filter(Boolean);
    controls.forEach(button => { button.disabled = true; });
    stop.hidden = false;
    output.dataset.result = '';
    output.textContent = 'Starting Python…';
    const codeAtRun = code.value;
    try {
      const result = await execute({ code: codeAtRun, input: main.querySelector('#stdin')?.value || '', files: task.files, packages: task.packages });
      if (!output.isConnected) return;
      const actual = (result.output ?? '').trim();
      if (result.startup) {
        output.dataset.result = 'fail';
        output.textContent = 'Python or its library could not load. Check your connection and try again.';
        return;
      }
      output.textContent = result.success ? actual || 'Finished without printing anything.' : `${actual ? `${actual}\n` : ''}${result.error}`;
      output.dataset.result = result.success ? '' : 'fail';
      if (result.success && check) {
        const passed = actual === task.expected.trim();
        output.dataset.result = passed ? 'pass' : 'fail';
        output.textContent = passed ? `${actual}\n\nPassed` : `${actual || '(no output)'}\n\nCheck the expected output in the hint and try again.`;
        if (passed) await showSaved({ draft: codeAtRun, status: 'passed' });
      }
    } catch (error) {
      output.dataset.result = 'fail';
      output.textContent = error.message;
    } finally {
      controls.forEach(button => { button.disabled = false; });
      stop.hidden = true;
    }
  };
  bind('#run', 'click', () => run(false));
  bind('#check', 'click', () => run(true));
  bind('#stop', 'click', () => cancel('Run stopped.'));
  bind('#reset', 'click', () => { code.value = task.starter || ''; code.focus(); });
  bind('#save', 'click', () => showSaved({ draft: draft() }));
  bind('#record', 'click', () => notes.value.trim() ? showSaved({ draft: draft(), status: 'recorded' }) : notes.focus());
  if (day.trace && task.id === 'practice') setupTrace(day);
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

addEventListener('message', event => {
  const result = event.data;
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


function authForm() {
  return `<form id="auth" novalidate>
    <label class="field">Username (or owner email for sign in)<input name="username" required minlength="3" maxlength="254" autocomplete="username" autocapitalize="none" spellcheck="false" placeholder="e.g. shabir.ahmad"></label>
    <label class="field">Password<div class="password-row"><input name="password" id="auth-password" required type="password" minlength="10" maxlength="128" autocomplete="current-password" placeholder="At least 10 characters"><button type="button" class="button password-toggle" id="toggle-password" aria-pressed="false">Show</button></div></label>
    <p class="auth-hint">Username: 3–30 letters, numbers, dots, hyphens, or underscores. Password: 10+ characters.</p>
    <div class="controls"><button class="button primary" value="login">Sign in</button><button class="button" value="signup">Create account</button></div>
    <p class="banner" role="status" id="message"></p>
  </form>`;
}

function showSignIn(destination, lesson) {
  const title = lesson ? `Continue with Day ${number(lesson.day)}` : 'Sign in';
  show(`<section class="account-panel" aria-labelledby="sign-in-title">
    <a class="back" href="#course">← Course map</a>
    <div class="account-lock panel">
      <div><p class="eyebrow">Python Practice Lab</p><h1 id="sign-in-title">${title}</h1>
      ${lesson ? `<p class="account-lesson-title">${escape(lesson.title)}</p>` : ''}
      <p>Days 1–3 are open to everyone. Sign in or create a free account to unlock the rest of the course and save your progress.</p>
      ${destination === '#owner' ? '<a class="back" href="#owner/setup">Set up the owner account</a>' : ''}</div>
      ${authForm()}
    </div>
  </section>`);
  bind('#toggle-password', 'click', event => {
    const input = main.querySelector('#auth-password');
    const showPw = input.type === 'password';
    input.type = showPw ? 'text' : 'password';
    event.currentTarget.textContent = showPw ? 'Hide' : 'Show';
    event.currentTarget.setAttribute('aria-pressed', String(showPw));
  });
  bind('#auth', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const buttons = [...form.querySelectorAll('button[value]')];
    const status = form.querySelector('#message');
    const fields = Object.fromEntries(new FormData(form));
    fields.username = String(fields.username || '').trim();
    const mode = event.submitter?.value || 'login';
    status.dataset.state = '';
    if (fields.username.length < 3) {
      status.dataset.state = 'error';
      status.textContent = 'Enter a username with at least 3 characters.';
      form.querySelector('[name=username]').focus();
      return;
    }
    if (String(fields.password || '').length < 10) {
      status.dataset.state = 'error';
      status.textContent = 'Password must be at least 10 characters long.';
      form.querySelector('[name=password]').focus();
      return;
    }
    buttons.forEach(button => { button.disabled = true; });
    status.textContent = mode === 'signup' ? 'Creating account…' : 'Signing in…';
    try {
      await api(mode, fields);
      await refreshAccount();
      showXpToast('Signed in!', `Welcome back, ${fields.username}`);
      if (form.isConnected) {
        history.replaceState(null, '', destination || '#account');
        render();
        main.focus({ preventScroll: true });
      } else {
        render();
      }
    } catch (error) {
      status.dataset.state = 'error';
      status.textContent = error.message;
      buttons.forEach(button => { button.disabled = false; });
    }
  });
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
    .filter(([activity]) => courseActivityDay(activity) >= 1 && courseActivityDay(activity) <= freeDays && !work[activity])
    .map(([activity, { draft, status }]) => ({ activity, draft, status }));
}

function account(message = '') {
  if (!user) { showSignIn(); return; }
  const finished = course.filter(complete).length;
  const next = course.find(day => !complete(day));
  const achievements = [
    ['First lesson', finished >= 1],
    ['Three-day streak', (user.longestStreak ?? 0) >= 3],
    ['Halfway there', finished >= Math.ceil(course.length / 2)],
    ['Course complete', finished === course.length],
  ];
  const progress = next ? `<a class="button primary" href="${escape(learningDestination(next))}">Continue learning <span aria-hidden="true">→</span></a>` : '<a class="button primary" href="#certificate">View certificate →</a>';
  const records = guestRecords();
  show(`<section class="account-panel dashboard">
    ${dashboardHeading('My account', user.displayName || user.username, `Progress for @${user.username}`, progress, profilePicture(user))}
    <dl class="account-metrics">${metric('Course progress', `${finished} / ${course.length}`, 'Lessons complete')}
      ${metric('Experience', `${points()} XP`, '10 XP per completed activity')}
      ${metric('Current streak', dayCount(user.currentStreak ?? 0), 'Complete an activity each day')}
      ${metric('Longest streak', dayCount(user.longestStreak ?? 0))}</dl>
    <section class="panel account-panel-section" aria-labelledby="achievements-title"><h2 id="achievements-title">Achievements</h2>
      <ul class="milestone-list">${achievements.map(([title, earned]) => `<li data-earned="${earned}"><strong>${title}</strong><span>${earned ? 'Earned' : 'In progress'}</span></li>`).join('')}</ul>
    </section>
    <div class="controls"><a class="button" href="#review">Quick review</a><a class="button" href="#build/1">Build a project</a></div>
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
      </section>
    </div>
    <section class="panel account-panel-section certificate-access" aria-labelledby="certificate-title">
      <div><h2 id="certificate-title">Course certificate</h2><p>Complete both exercises and the project on every day, including the final project on Day ${course.at(-1).day}.</p></div>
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
      await api('password', Object.fromEntries(new FormData(form)));
      form.reset();
      status.textContent = 'Password changed.';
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
      <p class="certificate-description">For completing the recorded learning activities and final project in Python Practice Lab.</p>
      <dl class="certificate-meta"><div><dt>Issued</dt><dd>${escape(formatDate(certificate.issuedAt))}</dd></div><div><dt>Certificate ID</dt><dd>${escape(certificate.code)}</dd></div></dl>
    </article>`;
}

async function showCertificate(id) {
  if (!user) { showSignIn('#certificate'); return; }
  show('<p class="loading" role="status">Loading your certificate…</p>');
  try {
    const data = await api('certificate');
    if (id !== renderId) return;
    const checked = reviewCount();
    const total = course.length * reviewIds.length;
    const finalDay = course.at(-1).day;
    const finalProjectDone = Boolean(work[finalDay + ':project']?.status);
    show(`<section class="account-panel dashboard">
      <a class="back" href="#account">← My account</a>
      ${dashboardHeading('Course completion', 'Your certificate', 'A record of completed course activities. Coding checks run in your browser; local work is self-reported. This is not an independently proctored skills assessment.')}
      ${data.certificate ? `<div class="controls"><button class="button primary" id="print-certificate">Print or save PDF</button></div>${certificateMarkup(data.certificate)}`
        : `<div class="panel account-panel-section"><h2>Certificate progress</h2><p>${checked} of ${total} required activities complete.</p>
          <progress value="${checked}" max="${total}" aria-label="Required activities complete"></progress>
          <p><a href="#day/${finalDay}/practice/project">Final project</a> · ${finalProjectDone ? 'Complete' : 'Remaining'}</p>
          <div class="controls">${data.eligible ? '<button class="button primary" id="issue-certificate">Get my certificate</button>' : '<a class="button primary" href="#course">Back to the course</a>'}</div>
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

function ownerSetup() {
  show(`<section class="account-panel"><div class="account-lock panel">
    <div><p class="eyebrow">Python Practice Lab</p><h1>Set up the owner account</h1><p>Use the one-time code configured for this site.</p></div>
    <form id="owner-setup">
      <label class="field">One-time setup code<input name="code" required type="password" maxlength="128" autocomplete="off"></label>
      <label class="field">Username<input name="username" required minlength="3" maxlength="30" autocomplete="username"></label>
      <label class="field">Your password<input name="password" required type="password" minlength="10" maxlength="128" autocomplete="new-password"></label>
      <button class="button primary">Create owner account</button><p class="banner" id="message" role="status"></p>
    </form>
  </div></section>`);
  bind('#owner-setup', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const button = event.submitter;
    button.disabled = true;
    try {
      await api('owner-setup', Object.fromEntries(new FormData(form)));
      await refreshAccount();
      if (form.isConnected) location.hash = 'owner';
    } catch (error) { form.querySelector('#message').textContent = error.message; }
    finally { button.disabled = false; }
  });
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
  const visible = stage === 'all' ? lessons : lessons.filter(lesson => stageFor(lesson.day) === Number(stage));
  if (!visible.length) return '<tr><td colspan="4">Lesson progress will appear here as learners finish reviews.</td></tr>';
  const titles = new Map(course.map(lesson => [lesson.day, lesson.title]));
  return visible.map(({ day, started, completed }) => {
    const rate = started ? Math.round(completed / started * 100) : null;
    return `<tr><th scope="row"><small>Day ${escape(day)}</small>${escape(titles.get(day))}</th><td>${escape(started)}</td><td>${escape(completed)}</td>
      <td>${rate === null ? '—' : `<span class="owner-rate"><progress value="${rate}" max="100" aria-label="Completion rate for Day ${escape(day)}"></progress>${rate}%</span>`}</td></tr>`;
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
    <td>${learner.certified ? 'Issued' : learner.finalProjectComplete ? 'Final project complete' : '—'}</td>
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
    <h3>Lesson-by-lesson progress</h3>
    <ol class="owner-day-list">${course.map(lesson => {
      const status = completed.has(lesson.day) ? 'Complete' : started.has(lesson.day) ? 'In progress' : 'No reviews complete';
      return `<li data-complete="${completed.has(lesson.day)}"><span class="owner-day-number">${number(lesson.day)}</span>
        <strong>${escape(lesson.title)}</strong><span>${status}</span></li>`;
    }).join('')}</ol>`;
}

function downloadOwnerCsv(learners) {
  const rows = [
    ['Username', 'Display name', 'Joined UTC', 'Last sign-in UTC', 'Last day studied UTC', 'Sign-ins', 'Signed in',
      'Active this week', 'Activities complete', 'Lessons complete', 'Final project complete', 'Certificate issued UTC'],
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
  const url = URL.createObjectURL(new Blob(['\uFEFF', report], { type: 'text/csv;charset=utf-8' }));
  const download = document.createElement('a');
  download.href = url;
  download.download = 'python-practice-lab-learners-' + new Date().toISOString().slice(0, 10) + '.csv';
  document.body.append(download);
  download.click();
  download.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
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
    dialog.showModal();
  });
  updateLearners();
}

async function showOwner(id) {
  if (!user) { showSignIn('#owner'); return; }
  if (!user.admin) {
    show('<section class="account-panel"><h1>Owner dashboard</h1><p>This dashboard is available to the site owner.</p><a class="button" href="#account">My account</a></section>');
    return;
  }
  show('<p class="loading" role="status">Loading owner dashboard…</p>');
  try {
    const data = await api('owner');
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
      <div class="owner-report-grid">
        <section class="panel account-panel-section" aria-labelledby="owner-activity-title">
          <div class="owner-section-heading"><div><h2 id="owner-activity-title">Daily activity</h2><p>Last 14 days · UTC</p></div>
            <label>Metric<select id="owner-trend-metric">${Object.entries(ownerTrendLabels).map(([value, label]) => `<option value="${value}">${label}</option>`).join('')}</select></label></div>
          <div id="owner-trend">${ownerTrendMarkup(data.trend, 'activeLearners')}</div>
          <p class="owner-report-note">Sign-in, signup, and first completion history starts with this dashboard update. Study days include earlier records.</p>
        </section>
        <section class="panel account-panel-section" aria-labelledby="owner-lesson-title">
          <div class="owner-section-heading"><div><h2 id="owner-lesson-title">Lesson progress</h2><p>See which lessons learners finish.</p></div>
            <label>Course stage<select id="owner-lesson-stage"><option value="all">All lessons</option>
              ${stages.map((stage, index) => `<option value="${index}">${escape(stage)}</option>`).join('')}</select></label></div>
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

async function loadLesson(id, entry, section, task, detail, destination) {
  if (locked(entry.day)) { showSignIn(destination, entry); return; }
  show('<p class="loading" role="status">Loading lesson…</p>');
  try {
    if (section === 'quiz') {
      const path = 'quiz?day=' + entry.day;
      const data = await api(path);
      if (id === renderId) {
        showQuiz({ main, show, escape, day: entry, data, submit: answers => api(path, { answers }) });
        rememberLesson(destination);
      }
      return;
    }
    const { lesson, topics, worked, trace } = await api(`lesson?day=${entry.day}`);
    if (id !== renderId) return;
    const learning = !section || section === 'learn';
    const activity = section === 'practice' ? task || reviewIds[0] : section;
    if (learning || reviewIds.includes(activity) || activity === 'debug') {
      const root = '#day/' + lesson.day;
      const bookPage = learning ? root + '/learn/' + (task || '') + (detail ? '/' + detail : '') : root + '/practice/' + activity;
      stopBookTrace = showBook({
        main, show, escape, execute, cancel, save,
        queueReview: payload => (user ? api('review-queue', payload).catch(() => {}) : Promise.resolve()),
        onCelebrate: ({ passed, hintUsed }) => {
          if (passed) {
            combo += 1;
            const bonus = hintUsed ? '' : ' · No-Hint Bonus!';
            const streakNote = combo > 1 ? ` · ${combo}x Combo` : '';
            showXpToast(`Challenge Passed! +10 XP${streakNote}`, bonus.replace(/^ · /, ''));
          } else {
            combo = 0;
          }
        },
        xp: points(),
        work, username: user?.username, day: lesson,
        topics, worked, trace, nextDay: course[entry.day]?.day, finalDay: course.at(-1).day,
      }, bookPage);
    } else showPractice(lesson, activity);
    rememberLesson(destination);
  } catch (error) {
    if (id !== renderId) return;
    if (error.status === 401 && entry.day > freeDays) {
      setAccount(null, guest);
      showSignIn(destination, entry);
      return;
    }
    show(`<a class="back" href="#course">← Course map</a><p role="alert">${escape(error.message)}</p>`);
  }
}

async function openReview(id) {
  show('<p class="loading" role="status">Loading your review…</p>');
  try {
    const preview = location.hash.includes('preview=1') ? '?preview=1' : '';
    const data = await api('review' + preview);
    if (id === renderId) showReview({
      main, show, escape, data, execute, cancel,
      submit: assessment => api('review' + preview, assessment),
    });
  } catch (error) {
    if (id === renderId) show(`<a class="back" href="#course">← Course map</a><p role="alert">${escape(error.message)}</p>`);
  }
}

function render() {
  const id = ++renderId;
  clearInterval(traceTimer);
  traceTimer = null;
  stopBookTrace?.();
  stopBookTrace = null;
  cancel('Run stopped when you left the activity.');
  const destination = location.hash;
  const [page, day, section, task, detail] = destination.slice(1).split('/');
  const entry = page === 'day' && /^[0-9]+$/.test(day) ? course.find(item => item.day === Number(day)) : null;
  if (entry) void loadLesson(id, entry, section, task, detail, destination);
  else if (page === 'account') void showAccount(id);
  else if (page === 'review') void openReview(id);
  else if (page === 'build') showProject({ main, show, escape, username: user?.username, execute, cancel }, day);
  else if (page === 'certificate') void showCertificate(id);
  else if (page === 'owner' && day === 'setup') ownerSetup();
  else if (page === 'owner') void showOwner(id);
  else gallery();
  window.scrollTo(0, 0);
}

async function start() {
  try {
    course = await api('catalog');
    try { await refreshAccount(); } catch { setAccount(null, guest); }
    addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); });
    render();
  } catch (error) { show(`<p role="alert">${escape(error.message)}</p>`); }
}

void start();
