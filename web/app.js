import { guidedLessons } from './guided.js';
import { showSheets } from './sheets.js';
import { reviewIds, showBook } from './lesson-reader.js';
import { lessons1 } from './lesson-content-1.js';
import { lessons2 } from './lesson-content-2.js';

const lessonContent = { ...lessons1, ...lessons2 };
const lessonReferences = {
  2: [['python', 'Python']],
  4: [['python', 'Python']],
  5: [['python', 'Python']],
  10: [['python', 'Python']],
  24: [['numpy', 'NumPy'], ['scipy', 'SciPy'], ['matplotlib', 'Matplotlib']],
  25: [['pandas', 'Pandas'], ['time-series', 'Pandas Time Series']],
};

const main = document.querySelector('#main');
const localKey = 'python-practice-lab-guest-v1';
const guidedKey = 'python-practice-lab-guided-v1';
const channel = 'python-practice-lab';
const number = day => String(day).padStart(2, '0');
const key = (day, task) => `${day.day}:${task.id}`;
const escape = value => String(value ?? '').replace(/[&<>"']/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[character]);
const link = (url, name) => `<a href="${escape(url)}" target="_blank" rel="noopener noreferrer">${name} ↗</a>`;
let course = [];
let user;
let work = {};
let guest = {};
let guidedWork = {};
let renderId = 0;
let traceTimer;
let stopBookTrace;
let frame;
let frameReady;
let activeRun;
let runId = 0;

try { guest = JSON.parse(localStorage.getItem(localKey)) || {}; } catch { guest = {}; }
try { guidedWork = JSON.parse(localStorage.getItem(guidedKey)) || {}; } catch { guidedWork = {}; }

async function api(path, body) {
  const response = await fetch(`/api/${path}`, body === undefined ? {} : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'The request failed.');
  return data;
}

function show(html) {
  main.innerHTML = `<div class="shell">${html}</div>`;
}

function bind(selector, event, handler) {
  main.querySelector(selector)?.addEventListener(event, handler);
}

async function refreshAccount() {
  ({ user } = await api('me'));
  work = user ? await api('work') : guest;
  document.querySelector('#account-link').textContent = user ? 'My account' : 'Sign in';
  document.querySelector('#class-link').hidden = !user?.admin;
}

async function save(day, task, fields) {
  const activity = key(day, task);
  if (user) await api('save', { activity, ...fields });
  work[activity] = { ...work[activity], ...fields };
  if (!user) localStorage.setItem(localKey, JSON.stringify(guest));
}

function complete(day, records = work) {
  const allReviewDone = reviewIds.every(id => records[day.day + ':' + id]?.status);
  const legacy = day.tasks.filter(task => !task.optional && !reviewIds.includes(task.id));
  return allReviewDone || (legacy.length > 0 && legacy.every(task => records[key(day, task)]?.status));
}

const stages = ['First steps', 'Control flow', 'Work with data', 'Tools and projects', 'Build for the web'];
const stageFor = day => Math.floor((day - 1) / 6);
const passedChallenge = day => work[day.day + ':practice']?.status === 'passed'
  || reviewIds.slice(0, 2).every(id => work[day.day + ':' + id]?.status);
const points = () => Object.values(work).filter(record => record?.status).length * 10;

function dayTabs(day, current) {
  return `<nav class="day-tabs" aria-label="Day ${day.day} pages">
    <a href="#day/${day.day}/learn" ${current === 'learn' ? 'aria-current="page"' : ''}>Learn</a>
    <a href="#day/${day.day}/practice" ${current === 'practice' ? 'aria-current="page"' : ''}>Practice</a>
  </nav>`;
}

function gallery() {
  const done = course.filter(day => complete(day)).length;
  const cleared = course.filter(passedChallenge).length;
  const next = course.find(day => !passedChallenge(day))?.day || course.find(day => !complete(day))?.day || 30;
  const guidedNext = guidedLessons.findIndex((_, index) => !guidedWork[index + 1]?.complete);
  const started = guidedLessons.some((_, index) => guidedWork[index + 1]?.complete);
  show(`<div class="home-workspace"><section class="hero" data-enter>
    <div><div class="eyebrow">30-day interactive course</div><h1>Learn Python<span>by writing it.</span></h1>
    <p>Run real code, check your work, and follow a course from your first expression to your first API.</p>
    <div class="hero-actions"><a class="action" href="#guided/${guidedNext < 0 ? 1 : guidedNext + 1}">${guidedNext < 0 ? 'Revisit guided lessons' : started ? 'Continue learning' : 'Start learning'} <span aria-hidden="true">→</span></a>
    <a class="button" href="#day/${next}/learn">${cleared ? `Continue to day ${next}` : 'Start day 1'}</a></div></div>
    <div class="terminal" aria-label="Animated example of a Python loop">
    <div class="terminal-head"><span>running_total.py</span><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span></div>
    <pre>readings = [2, 4, 6]\ntotal = 0\n\n<span>for</span> reading <span>in</span> readings:\n    total += reading\n\n<span>print</span>(total)</pre>
    <div class="trace-line"><span id="hero-state" aria-live="polite">total = 0</span><button id="hero-step" type="button">Step →</button></div></div>
  </section>
  <section class="guided-overview" aria-labelledby="guided-home-title">
    <div class="course-head"><h2 id="guided-home-title">Start here</h2><span class="progress-label">${guidedLessons.filter((_, index) => guidedWork[index + 1]?.complete).length} / ${guidedLessons.length} guided lessons complete</span></div>
    <div class="guided-tiles">${guidedLessons.map((lesson, index) => `<a href="#guided/${index + 1}" class="guided-tile"><span class="eyebrow">${escape(lesson.topic)}</span><strong>${escape(lesson.title)} <span aria-hidden="true">→</span></strong><span>${escape(lesson.goal)}</span></a>`).join('')}</div>
  </section>
  <aside class="home-explorer" aria-labelledby="finder-title"><div class="panel">
    <h2 id="finder-title">Find a lesson</h2>
    <input type="search" class="finder-search" id="lesson-finder" aria-label="Search lessons" placeholder="Try slicing or loops" maxlength="80">
    <p class="finder-status" id="finder-status" role="status"></p><ul class="finder-results" id="finder-results"></ul>
    <a class="finder-shortcut" href="#sheets">Browse cheat sheets →</a>
  </div></aside>
  <section class="home-curriculum" aria-labelledby="curriculum"><div class="course-head"><h2 id="curriculum">Course map</h2><span class="progress-label">${done} / 30 days complete</span></div>
  <div class="course-progress"><strong>${points()} XP</strong><span>${cleared} / 30 coding challenges passed</span><progress value="${cleared}" max="30" aria-label="Coding challenges passed"></progress></div>
  ${stages.map((name, index) => {
    const days = course.filter(day => stageFor(day.day) === index);
    const wins = days.filter(passedChallenge).length;
    return `<section class="stage" data-stage="${index}" aria-labelledby="stage-${index}">
      <div class="stage-head"><h3 id="stage-${index}">${name}</h3><span>${wins} / ${days.length} challenges passed</span></div>
      <div class="path">${days.map(day => {
        const finished = complete(day);
        const cleared = passedChallenge(day);
        return `<a class="day ${finished ? 'done' : ''}" href="#day/${day.day}/learn">
          <span class="day-top"><span class="day-node">${number(day.day)}</span><span>${finished ? '✓ Complete' : cleared ? '✓ Challenge passed' : '↗'}</span></span><strong>${escape(day.title)}</strong></a>`;
      }).join('')}</div></section>`;
  }).join('')}</section></div>`);
  setupLessonFinder(next);
  const states = ['total = 0', 'reading = 2 → total = 2', 'reading = 4 → total = 6', 'reading = 6 → total = 12', 'output → 12'];
  let index = 0;
  bind('#hero-step', 'click', () => {
    index = (index + 1) % states.length;
    flash(main.querySelector('#hero-state'), states[index]);
    main.querySelector('#hero-step').textContent = index === states.length - 1 ? 'Restart ↻' : 'Step →';
  });
}

function saveGuided(index, fields) {
  guidedWork[index] = { ...guidedWork[index], ...fields };
  try { localStorage.setItem(guidedKey, JSON.stringify(guidedWork)); } catch {}
}

function showGuided(index) {
  const lesson = guidedLessons[index - 1];
  const draft = guidedWork[index] || {};
  const next = guidedLessons[index];
  show(`<a class="back" href="#course">← Course map</a>
    <header class="guided-header" data-enter>
      <div class="eyebrow">Start here · Lesson ${index} of ${guidedLessons.length}</div>
      <h1 class="lesson-title">${escape(lesson.title)}</h1><p>${escape(lesson.goal)}</p>
      <nav class="guided-nav" aria-label="Guided lessons">${guidedLessons.map((item, offset) => `<a href="#guided/${offset + 1}" ${index === offset + 1 ? 'aria-current="page"' : ''}>${escape(item.title)}</a>`).join('')}</nav>
    </header>
    <div class="guided-layout" data-enter>
      <section class="panel guided-walkthrough" aria-labelledby="walkthrough-title">
        <h2 id="walkthrough-title">Watch the code run</h2>
        <div class="guided-predict"><p>What will this print?</p>
          <div class="controls">${lesson.prediction.map(answer => `<button type="button" class="button" data-guess="${escape(answer)}" aria-pressed="false">${escape(answer)}</button>`).join('')}</div>
          <p id="guided-prediction" class="guided-feedback" role="status"></p>
        </div>
        <div class="terminal guided-code">
          <div class="terminal-head"><span>café_example.py</span><span>Example walkthrough</span></div>
          <ol aria-label="Example code">${lesson.example.map((line, offset) => `<li data-line="${offset + 1}"><code>${escape(line)}</code></li>`).join('')}</ol>
        </div>
        <div class="controls guided-controls">
          <button type="button" id="guided-previous" class="button">Previous line</button>
          <button type="button" id="guided-next" class="button primary">Next line</button>
          <button type="button" id="guided-play" class="button">Play</button>
        </div>
      </section>
      <section class="panel guided-inspector" aria-labelledby="inspector-title">
        <h2 id="inspector-title">What changes</h2>
        <p id="guided-step"></p><progress id="guided-progress" max="${lesson.steps.length}" aria-label="Walkthrough progress"></progress>
        <div id="guided-state" aria-live="polite"></div>
      </section>
    </div>
    <div class="guided-practice">
      <section class="panel">
        <h2>Change the example</h2><p>${escape(lesson.experiment)}</p>
        <label class="field">Example code<textarea id="guided-example" class="editor" spellcheck="false" maxlength="22000">${escape(draft.example ?? lesson.example.join('\n'))}</textarea></label>
        ${lesson.input ? `<label class="field">Program input <input id="guided-input" maxlength="100" value="${escape(draft.input ?? lesson.input)}"></label>` : ''}
        <div class="controls"><button id="guided-run" type="button" class="button">Run example</button></div>
        <pre id="guided-output" class="output" role="status">Output appears here.</pre>
      </section>
      <section class="panel">
        <h2>Try it yourself</h2><p>${escape(lesson.prompt)}</p>
        <label class="field">Your solution<textarea id="guided-solution" class="editor" spellcheck="false" maxlength="22000">${escape(draft.solution ?? lesson.starter)}</textarea></label>
        <div class="controls"><button id="guided-check" type="button" class="button primary">Check my code</button><button id="guided-hint" type="button" class="button">Show a hint</button></div>
        <p id="guided-hint-text" class="guided-feedback" role="status"></p>
        <div id="guided-result" class="guided-results" role="status">${draft.complete ? 'Lesson complete on this device.' : ''}</div>
      </section>
    </div>
    <div class="day-nav"><a class="button" href="#course">Course map</a>
      <a class="action" href="${next ? `#guided/${index + 1}` : '#day/4/learn'}">${next ? `Next lesson · ${escape(next.title)}` : 'Continue with strings'} →</a></div>`);

  let stepIndex = 0;
  const previous = main.querySelector('#guided-previous');
  const nextLine = main.querySelector('#guided-next');
  const play = main.querySelector('#guided-play');
  const state = main.querySelector('#guided-state');
  function drawStep() {
    const step = lesson.steps[stepIndex];
    for (const line of main.querySelectorAll('[data-line]')) {
      if (Number(line.dataset.line) === step.line) line.setAttribute('aria-current', 'step');
      else line.removeAttribute('aria-current');
    }
    previous.disabled = stepIndex === 0;
    nextLine.disabled = stepIndex === lesson.steps.length - 1;
    main.querySelector('#guided-step').textContent = `Line ${step.line} · Step ${stepIndex + 1} of ${lesson.steps.length}`;
    main.querySelector('#guided-progress').value = stepIndex + 1;
    state.innerHTML = `<dl class="guided-values">${Object.entries(step.values).map(([name, value]) =>
      `<div><dt>${escape(name)}</dt><dd>${escape(value)}</dd></div>`).join('')}</dl>
      ${step.condition ? `<p class="guided-condition">${escape(step.condition)}</p>` : ''}
      <p>${escape(step.note)}</p><p class="guided-printed"><strong>Printed output</strong> <code>${escape(step.output ?? 'Nothing yet')}</code></p>`;
    state.classList.remove('flash');
    void state.offsetWidth;
    state.classList.add('flash');
  }
  function pause() {
    clearInterval(traceTimer);
    traceTimer = null;
    play.textContent = 'Play';
  }
  previous.addEventListener('click', () => { pause(); stepIndex--; drawStep(); });
  nextLine.addEventListener('click', () => { pause(); stepIndex++; drawStep(); });
  play.addEventListener('click', () => {
    if (traceTimer) { pause(); return; }
    if (stepIndex === lesson.steps.length - 1) { stepIndex = 0; drawStep(); }
    play.textContent = 'Pause';
    traceTimer = setInterval(() => {
      stepIndex++;
      drawStep();
      if (stepIndex === lesson.steps.length - 1) pause();
    }, 1450);
  });
  drawStep();

  const guesses = main.querySelectorAll('[data-guess]');
  for (const guess of guesses) {
    guess.addEventListener('click', () => {
      for (const option of guesses) option.setAttribute('aria-pressed', String(option === guess));
      main.querySelector('#guided-prediction').textContent = guess.dataset.guess === lesson.answer
        ? `Correct. ${lesson.explanation}`
        : 'Try stepping through the example to see what gets printed.';
    });
  }

  const example = main.querySelector('#guided-example');
  const input = main.querySelector('#guided-input');
  const solution = main.querySelector('#guided-solution');
  for (const [field, name] of [[example, 'example'], [input, 'input'], [solution, 'solution']]) {
    field?.addEventListener('input', () => saveGuided(index, { [name]: field.value }));
  }
  let hintIndex = 0;
  bind('#guided-hint', 'click', event => {
    main.querySelector('#guided-hint-text').textContent = lesson.hints[hintIndex++];
    if (hintIndex === lesson.hints.length) event.currentTarget.disabled = true;
    else event.currentTarget.textContent = 'Show next hint';
  });

  const runButton = main.querySelector('#guided-run');
  const checkButton = main.querySelector('#guided-check');
  async function runGuided(output, run) {
    runButton.disabled = checkButton.disabled = true;
    output.textContent = 'Starting Python…';
    try { await run(); }
    catch (error) { if (output.isConnected) output.textContent = error.message; }
    finally { runButton.disabled = checkButton.disabled = false; }
  }
  const output = main.querySelector('#guided-output');
  runButton.addEventListener('click', () => runGuided(output, async () => {
    const result = await execute({ code: example.value, input: input?.value ?? '' });
    output.textContent = result.success ? result.output.trim() || 'Finished without printing anything.' : result.error;
  }));
  const results = main.querySelector('#guided-result');
  checkButton.addEventListener('click', () => runGuided(results, async () => {
    const code = solution.value;
    const rows = [];
    for (const sample of lesson.cases) {
      const program = sample.setup ? `${sample.setup}\n${code}` : code;
      const result = await execute({ code: program, input: sample.input ?? '' });
      if (!results.isConnected) return;
      if (!result.success) { results.textContent = result.error; return; }
      const actual = result.output.trim();
      if (result.startup) {
        output.dataset.result = 'fail';
        output.textContent = 'Python or its library could not load. Check your connection and try again.';
        return;
      }
      rows.push({ ...sample, actual, passed: actual === sample.expected });
    }
    const passed = rows.every(row => row.passed);
    if (passed) saveGuided(index, { complete: true });
    results.innerHTML = `<p><strong>${passed ? 'Lesson complete' : 'Needs another try'}</strong></p><ul>${rows.map(row =>
      `<li data-pass="${row.passed}"><strong>${escape(row.label)} · ${row.passed ? 'Passed' : 'Try again'}</strong>
      <span>Expected <code>${escape(row.expected)}</code> · Your output <code>${escape(row.actual || '(empty)')}</code></span></li>`).join('')}</ul>`;
  }));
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
    const topics = (lessonContent[day.day] || []).map(section => section.title);
    return { day, topics, search: [day.day, day.title, day.summary, ...day.guide.ideas, ...topics].join(' ').toLowerCase() };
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
  const status = item => work[key(day, item)]?.status ? '✓' : '';
  const completed = () => day.tasks.filter(item => work[key(day, item)]?.status).length;
  show(`<a class="back" href="#course">← Course map</a>
    <header class="lesson-header" data-enter><div class="eyebrow">Day ${number(day.day)} / 30</div>
    <h1 class="lesson-title">${escape(day.title)}</h1>${dayTabs(day, 'practice')}</header>
    <div class="workbench" data-stage="${stageFor(day.day)}"><aside class="panel tasks"><h2>Activities</h2><p class="activity-progress" id="activity-progress">${completed()} / ${day.tasks.length} done · ${points()} XP</p>
    ${day.tasks.length > 6 ? '<input type="search" id="activity-filter" class="activity-filter" aria-label="Filter activities" placeholder="Find an activity" maxlength="80"><p id="activity-filter-result" role="status"></p>' : ''}
    <div class="task-list">${day.tasks.map(item => `<button type="button" data-task="${escape(item.id)}" aria-current="${item.id === task.id}"><span>${escape(item.title)}${item.optional ? ' · optional' : ''}</span><span class="status" data-status="${escape(item.id)}">${status(item)}</span></button>`).join('')}</div>
    <div class="links">${link(day.source, 'Original lesson')}</div></aside>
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
    <div class="controls"><button class="button" id="save">Save draft</button>${user?.joined ? '<button class="button" id="submit">Submit to class</button>' : ''}</div>
    ${current.submitted ? '<p>Your class has a submitted copy.</p>' : ''}<div class="banner" id="message" role="status"></div></section></div>
    <div class="day-nav"><span>${day.day > 1 ? `<a class="button" href="#day/${day.day - 1}">← Previous day</a>` : ''}</span><span>${day.day < 30 ? `<a class="button" href="#day/${day.day + 1}">Next day →</a>` : '<a class="button" href="#course">Back to course →</a>'}</span></div>`);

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
        indicator.textContent = '✓';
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
      const actual = result.output.trim();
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
        output.textContent = passed ? `${actual}\n\n✓ Passed` : `${actual || '(no output)'}\n\nCheck the expected output in the hint and try again.`;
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
  bind('#submit', 'click', async () => {
    if (!draft().trim()) { message.textContent = 'Enter code or verification notes before submitting.'; return; }
    try {
      await api('submit', { activity: key(day, task), text: draft() });
      work[key(day, task)] = { ...work[key(day, task)], submitted: draft() };
      message.textContent = 'Submitted to the class owner.';
    } catch (error) { message.textContent = error.message; }
  });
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

const classDisclosure = 'Your class owner can see your progress after you join and work you submit. Your drafts stay private.';

function authForm() {
  return `<form id="auth"><label class="field">Username<input name="username" required minlength="3" maxlength="30" autocomplete="username"></label>
    <label class="field">Password<input name="password" required type="password" minlength="10" maxlength="128" autocomplete="current-password"></label>
    <div class="controls"><button class="button primary" value="login">Sign in</button><button class="button" value="signup">Create account</button></div></form>`;
}

function account() {
  show(`<div class="account"><h1 class="section-title">${user ? 'Your account' : 'Sign in to save across devices'}</h1>
  <div class="panel">${user ? `<p>Signed in as <strong>${escape(user.username)}</strong>.</p><div class="controls"><button class="button" id="logout">Sign out</button>${Object.keys(guest).length ? '<button class="button" id="import">Import guest progress</button>' : ''}</div>` : authForm()}</div>
  ${user && !user.admin && !user.joined ? `<details class="panel"><summary>Join with an invite code</summary><form id="join"><p>${classDisclosure}</p><label class="field">Invite code<input required name="invite" maxlength="30" autocomplete="off"></label><button class="button primary">Join class</button></form></details>` : user?.joined ? '<p>You’re enrolled in the class.</p>' : ''}
  <p class="banner" role="status" id="message"></p></div>`);
  const report = error => { main.querySelector('#message').textContent = error.message || error; };
  bind('#auth', 'submit', async event => {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    try { await api(event.submitter?.value || 'login', fields); await refreshAccount(); account(); }
    catch (error) { report(error); }
  });
  bind('#logout', 'click', async () => {
    try { await api('logout', {}); await refreshAccount(); account(); } catch (error) { report(error); }
  });
  bind('#join', 'submit', async event => {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    try { await api('join', fields); await refreshAccount(); account(); } catch (error) { report(error); }
  });
  bind('#import', 'click', async () => {
    try {
      const records = Object.entries(guest).filter(([activity]) => !work[activity])
        .map(([activity, { draft, status }]) => ({ activity, draft, status }));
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
      report(`Imported ${records.length} guest activities. Existing account work was kept.`);
    } catch (error) { report(error); }
  });
}

function invitePage(invite) {
  const validFormat = /^[A-Za-z0-9_-]{5,30}$/.test(invite);
  const heading = user?.joined ? 'You’re in the class' : 'Join Python Practice Lab';
  const content = user?.joined ? '<p>You’re enrolled. Your progress is saved to your account.</p>'
    : !validFormat ? '<p>This invite link is incomplete. Ask your class owner for a fresh link.</p>'
    : user?.admin ? '<p>You own this class. Share the invite with your classmates from your dashboard.</p><a class="button primary" href="#class">Class dashboard</a>'
    : user ? `<p>Joining as <strong>${escape(user.username)}</strong>.</p><p>${classDisclosure}</p><button class="button primary" id="accept-invite">Join class</button>`
    : `<p>Sign in or create an account to accept your class invite.</p>${authForm()}`;
  show(`<section class="account"><h1 class="section-title">${heading}</h1><div class="panel">
    ${content}<p class="banner" id="message" role="status"></p>
    <a class="back invite-course" href="#course">${user?.joined ? 'Go to the course →' : 'Browse the course →'}</a></div></section>`);
  const message = main.querySelector('#message');
  const startedAt = location.hash;
  bind('#auth', 'submit', async event => {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api(event.submitter?.value || 'login', fields);
      await refreshAccount();
      if (location.hash === startedAt) invitePage(invite);
      else render();
    } catch (error) { message.textContent = error.message; }
  });
  bind('#accept-invite', 'click', async event => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      await api('join', { invite });
      await refreshAccount();
      if (location.hash === startedAt) {
        history.replaceState(null, '', '#joined');
        invitePage(invite);
      } else render();
    } catch (error) {
      message.textContent = error.message === 'That invite code is invalid.'
        ? 'This invite link is no longer valid. Ask your class owner for a new one.' : error.message;
      button.disabled = false;
    }
  });
}

function ownerSetup() {
  show(`<div class="account"><h1 class="section-title">Set up the class owner</h1>
    <form id="owner-setup" class="panel">
      <label class="field">One-time setup code<input name="code" required type="password" maxlength="128" autocomplete="off"></label>
      <label class="field">Username<input name="username" required minlength="3" maxlength="30" autocomplete="username"></label>
      <label class="field">Your password<input name="password" required type="password" minlength="10" maxlength="128" autocomplete="new-password"></label>
      <button class="button primary">Create owner account</button><p class="banner" id="message" role="status"></p>
    </form></div>`);
  bind('#owner-setup', 'submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = Object.fromEntries(new FormData(form));
    try {
      await api('owner-setup', fields);
      form.reset();
      await refreshAccount();
      location.hash = 'class';
    } catch (error) {
      form.querySelector('#message').textContent = error.message;
    }
  });
}

async function classroom(id) {
  if (!user?.admin) {
    show('<h1 class="section-title">Class dashboard</h1><p>Sign in as the class owner to view enrolled learners.</p>');
    return;
  }
  show('<h1 class="section-title">Class dashboard</h1><p role="status">Loading class progress…</p>');
  try {
    const data = await api('class');
    if (id !== renderId) return;
    const inviteUrl = data.invite ? new URL(`#join/${encodeURIComponent(data.invite)}`, location.href).href : '';
    show(`<section class="class-view"><h1 class="section-title">Class dashboard</h1>
      <div class="panel"><h2>Invite classmates</h2><p>Share a link. Classmates sign in and join from that page.</p>
      ${inviteUrl ? `<div class="invite-row"><label class="field">Class invite link<input id="invite-link" type="url" readonly value="${escape(inviteUrl)}"></label><button class="button primary" id="copy-invite">Copy link</button></div>
      <details class="invite-settings"><summary>Invite settings</summary><p>A new link will invalidate the old one. Classmates who already joined keep their access.</p><button class="button" id="invite">Replace link</button></details>` : '<button class="button primary" id="invite">Create invite link</button>'}
      <p id="message" class="banner" role="status"></p></div>
      <div class="panel"><h2>Enrolled learners</h2>${data.students.length ? data.students.map(student => {
        const statuses = Object.fromEntries(student.work.map(item => [item.activity, item]));
        const days = course.filter(day => complete(day, statuses)).length;
        return `<article><details><summary><strong>${escape(student.username)}</strong> · ${days}/30 days · ${student.work.filter(item => item.status).length} activities recorded</summary>
          ${student.work.map(item => {
            const [dayNo, taskId] = item.activity.split(':');
            const day = course[Number(dayNo) - 1];
            const task = day?.tasks.find(entry => entry.id === taskId);
            return `<details><summary>Day ${number(dayNo)} · ${escape(task?.title || taskId)} · ${item.status === 'passed' ? 'Browser check passed' : item.status ? 'Learner recorded' : 'Submitted'}</summary>${item.submitted ? `<pre>${escape(item.submitted)}</pre>` : '<p>No submission yet.</p>'}</details>`;
          }).join('') || '<p>No class progress recorded yet.</p>'}</details></article>`;
      }).join('') : '<p>No classmates have joined yet.</p>'}</div></section>`);
    bind('#copy-invite', 'click', async () => {
      const message = main.querySelector('#message');
      try {
        await navigator.clipboard.writeText(inviteUrl);
        message.textContent = 'Invite link copied.';
      } catch {
        const input = main.querySelector('#invite-link');
        if (!input) return;
        input.focus();
        input.select();
        message.textContent = 'Invite link selected. Use your device’s copy command.';
      }
    });
    bind('#invite', 'click', async event => {
      const button = event.currentTarget;
      button.disabled = true;
      try { await api('invite', {}); if (id === renderId) await classroom(id); }
      catch (error) {
        if (id === renderId) main.querySelector('#message').textContent = error.message;
        button.disabled = false;
      }
    });
  } catch (error) { if (id === renderId) show(`<p role="alert">${escape(error.message)}</p>`); }
}

function render() {
  const id = ++renderId;
  clearInterval(traceTimer);
  traceTimer = null;
  stopBookTrace?.();
  stopBookTrace = null;
  cancel('Run stopped when you left the activity.');
  const [page, day, section, task, detail] = location.hash.slice(1).split('/');
  const sheetsLink = document.querySelector('#sheets-link');
  if (page === 'sheets') sheetsLink.setAttribute('aria-current', 'true');
  else sheetsLink.removeAttribute('aria-current');
  if (page === 'sheets') {
    showSheets({ main, show, escape, execute }, day);
  }
  else if (page === 'guided' && /^[0-9]+$/.test(day) && guidedLessons[Number(day) - 1]) {
    showGuided(Number(day));
  }
  else if (page === 'day' && /^[0-9]+$/.test(day) && course[Number(day) - 1]) {
    const lesson = course[Number(day) - 1];
    const learning = !section || section === 'learn';
    const activity = section === 'practice' ? task || reviewIds[0] : section;
    if (learning || reviewIds.includes(activity)) {
      const root = '#day/' + lesson.day;
      const bookPage = learning ? root + '/learn/' + (task || '') + (detail ? '/' + detail : '') : root + '/practice/' + activity;
      stopBookTrace = showBook({
        main, show, escape, execute, cancel, save, work, username: user?.username, day: lesson,
        topics: lessonContent[lesson.day], references: lessonReferences[lesson.day] || [],
      }, bookPage);
    } else showPractice(lesson, activity);
  }
  else if (page === 'account') account();
  else if (page === 'join') invitePage(day ?? '');
  else if (page === 'joined' && user?.joined) invitePage('');
  else if (page === 'owner') ownerSetup();
  else if (page === 'class') void classroom(id);
  else gallery();
  window.scrollTo(0, 0);
}

async function start() {
  try {
    const response = await fetch('/course.json');
    if (!response.ok) throw new Error('The lesson catalog is unavailable.');
    course = await response.json();
    try { await refreshAccount(); } catch { user = null; work = guest; }
    addEventListener('hashchange', () => { render(); main.focus({ preventScroll: true }); });
    render();
  } catch (error) { show(`<p role="alert">${escape(error.message)}</p>`); }
}

void start();
