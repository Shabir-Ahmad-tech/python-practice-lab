// The learning experience: paths, lessons with checked exercises, chapter quizzes,
// cheat sheets, spaced review, a placement test, and a daily XP goal.
// app.js owns accounts, certificates, and the owner dashboard and passes in `lab`.

import { cleanError, explainError } from './errors.js';
import { createStepper } from './stepper.js';

const XP_PER_TASK = 10;
const REVIEW_DAYS = [1, 3, 7, 16, 35];
const GOALS = [20, 50, 100];
const typeLabels = {
  code: 'Guided exercise', blanks: 'Fill in the blanks', fix: 'Fix the bug',
  predict: 'Predict the output', order: 'Put the code in order', choice: 'Quick check',
};

export function createCourse(lab) {
  const { main, show, escape, api, execute, cancel, bind, flash } = lab;
  const { paths, chapters, lessons, placement } = lab.catalog;
  const lessonById = new Map(lessons.map(item => [item.day, item]));
  const chapterByNumber = new Map(chapters.map(item => [item.number, item]));
  const pathById = new Map(paths.map(item => [item.id, item]));
  const cache = new Map();
  const stepThrough = createStepper({ ...lab, errorHelp: (error, code) => errorHelp(error, code) });

  // ---------- progress, XP, and the learner's saved state ----------
  const work = () => lab.work();
  const passed = (lesson, id) => Boolean(work()[lesson.day + ':' + id]?.status);
  const required = lesson => lesson.tasks.filter(task => !task.optional);
  const locked = lesson => !lab.user() && !lesson.free;
  const complete = lesson => !locked(lesson) && required(lesson).every(task => passed(lesson, task.id));
  const started = lesson => lesson.tasks.some(task => passed(lesson, task.id));
  const lessonsOf = path => [...path.chapters.flatMap(number => chapterByNumber.get(number).lessons), path.project].map(id => lessonById.get(id));
  const totalXp = () => Object.values(work()).filter(record => record?.status).length * XP_PER_TASK + (state().bonusXp || 0);
  const today = () => new Date().toISOString().slice(0, 10);
  const dayIndex = () => Math.floor(Date.now() / 86400000);

  function state() {
    try { return JSON.parse(work()['0:state']?.draft || '{}'); } catch { return {}; }
  }

  let saving = Promise.resolve();
  function updateState(change) {
    const next = state();
    change(next);
    const draft = JSON.stringify(next);
    saving = saving.then(() => lab.save({ day: 0 }, { id: 'state' }, { draft })).catch(() => {});
    return next;
  }

  function addXp(amount, bonus = false) {
    updateState(next => {
      next.xp = Object.fromEntries(Object.entries(next.xp || {}).filter(([date]) => date >= daysAgo(30)));
      next.xp[today()] = (next.xp[today()] || 0) + amount;
      if (bonus) next.bonusXp = (next.bonusXp || 0) + amount;
    });
  }

  const daysAgo = count => new Date(Date.now() - count * 86400000).toISOString().slice(0, 10);

  function schedule(key, correct) {
    updateState(next => {
      next.review ||= {};
      const [box] = next.review[key] || [0];
      const level = correct ? Math.min(box + 1, REVIEW_DAYS.length) : 1;
      next.review[key] = [level, dayIndex() + REVIEW_DAYS[level - 1]];
    });
  }

  const dueReviews = () => Object.entries(state().review || {}).filter(([, [, due]]) => due <= dayIndex()).map(([key]) => key);

  // Chapters skipped by the placement test, saved by quiz ID because chapter numbers can change.
  const placedChapters = () => {
    const saved = new Set(state().placed || []);
    return new Set(chapters.filter(chapter => saved.has(chapter.quiz)).map(chapter => chapter.number));
  };

  function nextLesson() {
    const placed = placedChapters();
    const core = paths.filter(path => path.kind === 'core').flatMap(lessonsOf);
    return core.find(lesson => !complete(lesson) && !placed.has(lesson.chapter)) ?? core.find(lesson => !complete(lesson)) ?? core.at(-1);
  }

  // ---------- small rendering helpers ----------
  const inline = text => escape(text).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*([A-Za-z][^*<]*[A-Za-z?!])\*(?![\w*])/g, '$1<em>$2</em>'); // not *args or 2 * 3
  const paragraphs = list => list.map(text => `<p>${inline(text)}</p>`).join('');
  const percent = (done, total) => total ? Math.round(done / total * 100) : 0;
  // `day` is a lesson's permanent ID (progress is saved under it); `number` is its position in the course.
  const lessonUrl = (lesson, card) => '#lesson/' + lesson.day + (card ? '/' + card : '');
  const codeBlock = source => `<pre class="code-view"><code>${escape(source)}</code></pre>`;

  function editor(id, value, label) {
    return `<div class="workspace"><div class="terminal-head"><span>${escape(label)}</span><span>Python</span></div>
      <textarea class="editor" id="${id}" aria-label="${escape(label)}" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" maxlength="22000">${escape(value)}</textarea></div>`;
  }

  // Tab inserts four spaces and Enter keeps the indentation, as in a code editor.
  function codeKeys(area) {
    area.addEventListener('keydown', event => {
      const { selectionStart: start, selectionEnd: end, value } = area;
      if (event.key === 'Tab' && !event.shiftKey) {
        event.preventDefault();
        area.setRangeText('    ', start, end, 'end');
      } else if (event.key === 'Enter') {
        const line = value.slice(value.lastIndexOf('\n', start - 1) + 1, start);
        const indent = line.match(/^\s*/)[0] + (line.trimEnd().endsWith(':') ? '    ' : '');
        if (!indent) return;
        event.preventDefault();
        area.setRangeText('\n' + indent, start, end, 'end');
      }
    });
  }

  // A plain-English explanation to show under Python's own message.
  function errorHelp(error, code) {
    const help = explainError(error, code);
    if (!help) return '';
    return `<div class="error-help" role="status"><strong>${inline(help.title)}</strong><p>${inline(help.text)}</p>
      ${help.line ? `<button type="button" class="text-button" data-line="${help.line}">Show me line ${help.line}</button>` : ''}</div>`;
  }

  function selectLine(area, line) {
    const rows = area.value.split('\n');
    const start = rows.slice(0, line - 1).reduce((total, row) => total + row.length + 1, 0);
    area.focus();
    area.setSelectionRange(start, start + (rows[line - 1]?.length ?? 0));
    const height = parseFloat(getComputedStyle(area).lineHeight) || 20;
    area.scrollTop = Math.max(0, (line - 3) * height);
  }

  // Counts a wrong answer, so the owner can see which exercises are hard. Never interrupts the learner.
  function missed(summary, card) {
    const user = lab.user();
    if (user && !user.admin && !passed(summary, card.id)) api('attempt', { activity: summary.day + ':' + card.id }).catch(() => {});
  }

  const stuckForm = () => `<details class="hint stuck"><summary>I’m stuck</summary>${stuckContent()}</details>`;

  const stuckContent = () => !lab.user() ? `<p><a href="#account">Sign in or create a free account</a> to send a note about what’s confusing.</p>`
    : lab.user().admin ? `<p>Learners can send you a note from here. Their notes appear in your <a href="#owner">owner dashboard</a>.</p>`
    : `<form id="stuck-form"><label class="field">What’s confusing?<textarea name="message" required maxlength="1000" rows="3"></textarea></label>
      <p class="muted">Your username, your note, and any code you’ve written here go to the person who runs this course. You won’t get a reply on this page, but it helps them fix the lesson.</p>
      <button class="button">Send note</button><p class="banner" role="status" id="stuck-status"></p></form>`;

  function bindStuck(summary, card) {
    bind('#stuck-form', 'submit', async event => {
      event.preventDefault();
      const form = event.currentTarget;
      const button = form.querySelector('button');
      const status = form.querySelector('#stuck-status');
      button.disabled = true;
      try {
        await api('help', { activity: summary.day + ':' + card.id, message: form.elements.message.value, code: main.querySelector('#code')?.value ?? '' });
        form.reset();
        status.textContent = 'Sent. Thank you! You can carry on and come back to this exercise later.';
      } catch (error) { status.textContent = error.message; }
      finally { button.disabled = false; }
    });
  }

  async function runInto(output, request) {
    output.dataset.result = '';
    output.textContent = 'Running…';
    const chart = output.parentElement.querySelector('.chart');
    chart?.remove();
    output.parentElement.querySelector('.error-help')?.remove();
    try {
      const result = await execute(request);
      if (!output.isConnected) return null;
      if (result.startup) {
        output.dataset.result = 'fail';
        output.textContent = 'Python could not load. Check your connection and try again.';
        return null;
      }
      const text = (result.output ?? '').trim();
      output.textContent = result.success ? text || 'Finished without printing anything.' : (text ? text + '\n' : '') + cleanError(result.error);
      output.dataset.result = result.success ? '' : 'fail';
      if (!result.success) {
        output.insertAdjacentHTML('afterend', errorHelp(result.error, request.code));
        const area = output.parentElement.querySelector('textarea.editor');
        const show = output.parentElement.querySelector('.error-help [data-line]');
        if (area) show?.addEventListener('click', () => selectLine(area, Number(show.dataset.line)));
        else show?.remove();
      }
      if (result.plot) output.insertAdjacentHTML('afterend', `<img class="chart" alt="Chart drawn by your code" src="data:image/png;base64,${result.plot}">`);
      return result;
    } catch (error) {
      output.dataset.result = 'fail';
      output.textContent = error.message;
      return null;
    }
  }

  function goalRing() {
    const goal = state().goal || GOALS[0];
    const earned = state().xp?.[today()] || 0;
    const share = Math.min(100, percent(earned, goal));
    return `<section class="panel goal-card" aria-labelledby="goal-title">
      <div class="goal-ring" style="--share:${share}%"><span>${earned}<small>/${goal} XP</small></span></div>
      <div><h2 id="goal-title">Daily goal</h2><p>${earned >= goal ? 'Goal reached today. Nice work!' : `${goal - earned} XP to go today.`}</p>
        <label class="goal-picker">Goal <select id="goal-select">${GOALS.map(value => `<option value="${value}"${value === goal ? ' selected' : ''}>${value} XP a day</option>`).join('')}</select></label></div>
    </section>`;
  }

  // ---------- home ----------
  function home() {
    const next = nextLesson();
    const reviews = dueReviews().length;
    const anyProgress = lessons.some(started);
    const user = lab.user();
    const core = paths.filter(path => path.kind === 'core');
    const specials = paths.filter(path => path.kind !== 'core');
    const chapter = chapterByNumber.get(next.chapter);
    show(`<section class="home-hero" data-enter>
      <div><p class="eyebrow">${lessons.length} lessons · ${chapters.length} chapters · ${paths.length} paths</p>
        <h1>${user ? `Welcome back, ${escape(user.displayName || user.username)}.` : 'Learn Python by writing it.'}</h1>
        <p>Short lessons, instant feedback on every step, and real projects — from your first <code>print()</code> to tested, professional code.</p>
        <div class="hero-actions"><a class="action" href="${lessonUrl(next)}">${anyProgress ? 'Continue' : 'Start learning'}: ${escape(next.title)} →</a>
          ${anyProgress ? '' : '<a class="button" href="#placement">Already know some Python? Take the placement test</a>'}</div>
        ${user ? '' : '<p class="hero-access">The first two chapters are free. Create an account to unlock everything and save progress.</p>'}
      </div>
      <div class="home-side">${goalRing()}
        <a class="panel review-card" href="#review"><strong>${reviews ? `${reviews} review ${reviews === 1 ? 'item' : 'items'} due` : 'Review'}</strong>
          <span>${reviews ? 'Keep what you learned fresh — a few minutes is enough.' : 'Finished exercises come back here on a schedule so you remember them.'}</span></a>
        <div class="panel xp-card"><strong>${totalXp()} XP</strong><span>${(done => `${done} ${done === 1 ? 'lesson' : 'lessons'}`)(lessons.filter(complete).length)} complete${chapter ? ` · Up next: ${escape(chapter.title)}` : ''}</span></div>
      </div>
    </section>
    <section aria-labelledby="core-title"><div class="section-head"><h2 id="core-title">Career path: Python Developer</h2>
      <p>Complete the three core paths in order to earn your certificate.</p></div>
      <div class="path-grid">${core.map((path, index) => pathCard(path, index + 1)).join('')}</div></section>
    ${specials.length ? `<section aria-labelledby="special-title"><div class="section-head"><h2 id="special-title">Specializations</h2>
      <p>Apply your Python to a field you care about.</p></div>
      <div class="path-grid">${specials.map(path => pathCard(path)).join('')}</div></section>` : ''}`);
    bind('#goal-select', 'change', event => {
      updateState(next => { next.goal = Number(event.target.value); });
      home();
    });
  }

  function pathCard(path, step) {
    const items = lessonsOf(path);
    const done = items.filter(complete).length;
    return `<a class="path-card" href="#path/${path.id}" data-level="${escape(path.level)}">
      <span class="path-top">${step ? `<span class="path-step">${step}</span>` : ''}<span class="level-badge" data-level="${escape(path.level)}">${escape(path.level)}</span></span>
      <strong>${escape(path.title)}</strong><span class="path-summary">${escape(path.summary)}</span>
      <span class="path-meta">${path.chapters.length} chapters · ${items.length} lessons</span>
      <progress value="${done}" max="${items.length}" aria-label="${escape(path.title)} progress"></progress>
      <span class="path-meta">${done ? `${percent(done, items.length)}% complete` : 'Not started'}</span></a>`;
  }

  // ---------- path page ----------
  function showPath(id) {
    const path = pathById.get(id);
    if (!path) { home(); return; }
    const items = lessonsOf(path);
    const done = items.filter(complete).length;
    const placed = placedChapters();
    const project = lessonById.get(path.project);
    const next = items.find(lesson => !complete(lesson) && !placed.has(lesson.chapter)) ?? items.find(lesson => !complete(lesson)) ?? items[0];
    show(`<a class="back" href="#home">← All paths</a>
      <header class="path-header" data-enter><div><p class="eyebrow"><span class="level-badge" data-level="${escape(path.level)}">${escape(path.level)}</span> ${path.kind === 'core' ? 'Core path' : 'Specialization'}</p>
        <h1>${escape(path.title)}</h1><p>${escape(path.summary)}</p>
        <div class="hero-actions"><a class="action" href="${lessonUrl(next)}">${done ? 'Continue' : 'Start'} with ${escape(next.title)} →</a>
          ${path.docs ? `<a class="button" href="${escape(path.docs)}" target="_blank" rel="noopener noreferrer">Official documentation ↗</a>` : ''}</div></div>
        <div class="path-progress"><strong>${percent(done, items.length)}%</strong><span>${done} of ${items.length} lessons</span>
          <progress value="${done}" max="${items.length}" aria-label="Path progress"></progress></div>
      </header>
      <ol class="chapter-list">${path.chapters.map(number => {
        const chapter = chapterByNumber.get(number);
        const chapterLessons = chapter.lessons.map(lessonId => lessonById.get(lessonId));
        const finished = chapterLessons.filter(complete).length;
        return `<li class="panel chapter-card" data-stage="${number % 8}">
          <div class="chapter-head"><div><p class="eyebrow">Chapter ${number}${placed.has(number) ? ' · <span class="tested-out">Tested out</span>' : ''}</p>
            <h2>${escape(chapter.title)}</h2><p>${escape(chapter.summary)}</p></div>
            <span class="chapter-count">${finished}/${chapterLessons.length}</span></div>
          <ol class="lesson-list">${chapterLessons.map(lesson => lessonRow(lesson)).join('')}</ol>
          <div class="chapter-tools"><a class="button" href="#quiz/${number}">Chapter quiz</a><a class="button" href="#cheatsheet/${number}">Cheat sheet</a></div>
        </li>`;
      }).join('')}
      <li class="panel chapter-card project-card"><div class="chapter-head"><div><p class="eyebrow">Portfolio project</p>
        <h2>${escape(project.title)}</h2><p>Bring the whole path together in one guided project you can show others.</p></div></div>
        <ol class="lesson-list">${lessonRow(project)}</ol></li></ol>`);
  }

  function lessonRow(lesson) {
    const finished = complete(lesson);
    const count = required(lesson).filter(task => passed(lesson, task.id)).length;
    const status = locked(lesson) ? 'Sign in to unlock' : finished ? '✓ Complete' : count ? `${count}/${required(lesson).length} exercises` : `${lesson.minutes} min`;
    return `<li><a class="lesson-row${finished ? ' done' : ''}${locked(lesson) ? ' locked' : ''}" href="${lessonUrl(lesson)}">
      <span class="lesson-number">${finished ? '✓' : lesson.number}</span><span class="lesson-name">${escape(lesson.title)}</span>
      <span class="lesson-status">${status}</span></a></li>`;
  }

  // ---------- lessons ----------
  async function loadLesson(id) {
    if (!cache.has(id)) cache.set(id, api('lesson?day=' + id).then(data => data.lesson));
    try { return await cache.get(id); } catch (error) {
      cache.delete(id);
      throw error;
    }
  }

  async function showLesson(renderId, id, part) {
    const summary = lessonById.get(Number(id));
    if (!summary) { home(); return; }
    if (locked(summary)) { lab.signIn(location.hash, summary); return; }
    show('<p class="loading" role="status">Loading lesson…</p>');
    let lesson;
    try { lesson = await loadLesson(summary.day); } catch (error) {
      if (!lab.current(renderId)) return;
      if (error.status === 401) { lab.signIn(location.hash, summary); return; }
      show(`<a class="back" href="#home">← Home</a><p role="alert">${escape(error.message)}</p>`);
      return;
    }
    if (!lab.current(renderId)) return;
    if (part === 'done') { lessonDone(summary); return; }
    const index = Math.min(Math.max(Number(part) || 0, 0), lesson.cards.length - 1);
    renderCard(summary, lesson, index);
    lab.warm([...new Set(lesson.cards.flatMap(card => card.packages ?? []))]);
  }

  function lessonHeader(summary, lesson, index) {
    const chapter = chapterByNumber.get(summary.chapter);
    const path = pathById.get(summary.path);
    const steps = lesson.cards.map((card, position) => {
      const state = card.type === 'concept' ? (position < index ? 'done' : '') : passed(summary, card.id) ? 'done' : '';
      const label = card.type === 'concept' ? (card.heading || 'Learn') : (card.optional ? 'Bonus: ' : '') + (typeLabels[card.type] || 'Exercise');
      return `<li><a href="${lessonUrl(summary, position)}" data-state="${state}" ${position === index ? 'aria-current="step"' : ''} title="${escape(label)}"><span class="sr-only">${escape(label)}</span></a></li>`;
    }).join('');
    return `<header class="lesson-top">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="#path/${path.id}">${escape(path.title)}</a><span aria-hidden="true">›</span>
        <span>${chapter ? `Chapter ${chapter.number}: ${escape(chapter.title)}` : 'Portfolio project'}</span></nav>
      <div class="lesson-title-row"><h1>${escape(summary.title)}</h1><span class="lesson-time">${summary.minutes} min</span></div>
      <ol class="lesson-steps" aria-label="Lesson progress">${steps}</ol></header>`;
  }

  function lessonNav(summary, lesson, index, canContinue = true) {
    const previous = index > 0 ? `<a class="button" href="${lessonUrl(summary, index - 1)}">← Back</a>` : '<span></span>';
    const last = index === lesson.cards.length - 1;
    const target = last ? lessonUrl(summary, 'done') : lessonUrl(summary, index + 1);
    const label = last ? 'Finish lesson' : lesson.cards[index + 1].optional ? 'Bonus challenge' : 'Next';
    return `<nav class="lesson-nav" aria-label="Lesson navigation">${previous}
      <a class="action" id="next-card" href="${target}"${canContinue ? '' : ' data-pending'}>${label} →</a></nav>`;
  }

  function renderCard(summary, lesson, index) {
    const card = lesson.cards[index];
    const header = lessonHeader(summary, lesson, index);
    if (card.type === 'concept') conceptCard(summary, lesson, index, card, header);
    else if (['code', 'blanks', 'fix'].includes(card.type)) codingCard(summary, lesson, index, card, header);
    else if (card.type === 'order') orderCard(summary, lesson, index, card, header);
    else choiceCard(summary, lesson, index, card, header);
  }

  function conceptCard(summary, lesson, index, card, header) {
    const pages = lesson.cards.filter(item => item.type === 'concept').length;
    const lastPage = index === pages - 1;
    show(`${header}<div class="lesson-grid">
      <section class="panel learn-panel" data-enter>
        <p class="eyebrow">Learn · page ${index + 1} of ${pages}</p><h2>${escape(card.heading || 'Learn')}</h2>
        ${index === 0 ? `<div class="learn-goals"><strong>In this lesson you will</strong><ul>${summary.goals.map(goal => `<li>${inline(goal)}</li>`).join('')}</ul></div>` : ''}
        <div class="chapter-text">${paragraphs(card.text)}</div>
        ${lastPage ? resourceList(summary, 'Go deeper (optional, free)') : ''}</section>
      <section class="panel code-panel"><h2>Try it</h2><p>Run the example, then change something and run it again.</p>
        ${editor('code', card.code, 'example.py')}
        <div class="controls"><button class="button primary" id="run">Run</button><button class="button" id="steps">Step through</button><button class="button" id="reset">Reset</button></div>
        <pre class="output" id="output" role="status">Press Run to see the output, or Step through to watch each line work.</pre></section></div>
      ${lessonNav(summary, lesson, index)}`);
    const area = main.querySelector('#code');
    codeKeys(area);
    bind('#run', 'click', () => runInto(main.querySelector('#output'), { code: area.value, packages: card.packages }));
    bind('#steps', 'click', event => stepThrough(main.querySelector('.code-panel'), event.currentTarget, { code: area.value, packages: card.packages }));
    bind('#reset', 'click', () => { area.value = card.code; });
  }

  const resourceKinds = { video: 'Video', docs: 'Docs', article: 'Article', course: 'Course', practice: 'Practice' };

  function resourceList(summary, title) {
    if (!summary.resources?.length) return '';
    return `<section class="resources" aria-label="${escape(title)}"><h3>${escape(title)}</h3><ul>${summary.resources.map(item =>
      `<li><span class="resource-kind" data-kind="${escape(item.kind)}">${resourceKinds[item.kind] || 'Link'}</span>
        <a href="${escape(item.url)}" target="_blank" rel="noopener noreferrer">${escape(item.title)}<span class="sr-only"> (opens in a new tab)</span> ↗</a></li>`).join('')}</ul></section>`;
  }

  function codingCard(summary, lesson, index, card, header) {
    const record = work()[summary.day + ':' + card.id] || {};
    const draftKey = 'python-practice-lab:' + (lab.user()?.username || 'guest') + ':' + summary.day + ':' + card.id;
    let draft;
    try { draft = localStorage.getItem(draftKey); } catch {}
    const checks = card.steps.flatMap(step => step.checks);
    let failures = 0;
    show(`${header}<div class="lesson-grid">
      <section class="panel learn-panel" data-enter>
        <p class="eyebrow">${card.optional ? 'Bonus challenge · ' : ''}${typeLabels[card.type]}</p><h2>${escape(card.title)}</h2>
        ${card.intro ? `<p>${inline(card.intro)}</p>` : ''}
        <h3 class="steps-title">Instructions</h3>
        <ol class="task-steps">${card.steps.map((step, position) => `<li data-step="${position}" data-state="${record.status ? 'pass' : ''}">
          <span class="step-mark" aria-hidden="true"></span><div><p>${inline(step.text)}</p><p class="step-feedback" role="status"></p></div></li>`).join('')}</ol>
        ${card.hint ? `<details class="hint"><summary>Get a hint</summary><p>${inline(card.hint)}</p></details>` : ''}
        <details class="hint"><summary>Expected output</summary><pre class="output">${escape(card.expected)}</pre></details>
        <details class="hint solution" id="solution"${record.status ? '' : ' hidden'}><summary>Show the solution</summary>${codeBlock(card.solution)}</details>
        ${stuckForm()}
      </section>
      <section class="panel code-panel">
        ${editor('code', draft ?? record.draft ?? card.starter, 'solution.py')}
        <div class="controls"><button class="button" id="run">Run</button><button class="button primary" id="check">Check my work</button>
          <button class="button" id="steps">Step through</button>
          <button class="button" id="reset">Reset</button></div>
        <pre class="output" id="output" role="status">${record.status ? 'You passed this exercise. Feel free to experiment.' : 'Run your code, then press Check my work.'}</pre>
        <p class="banner" id="message" role="status"></p></section></div>
      ${lessonNav(summary, lesson, index, Boolean(record.status || card.optional))}`);
    const area = main.querySelector('#code');
    const output = main.querySelector('#output');
    const message = main.querySelector('#message');
    codeKeys(area);
    bindStuck(summary, card);
    area.addEventListener('input', () => { try { localStorage.setItem(draftKey, area.value); } catch {} });
    const request = withChecks => ({ code: area.value, packages: card.packages, files: card.files, checks: withChecks ? checks : undefined });
    bind('#run', 'click', () => runInto(output, request(false)));
    bind('#steps', 'click', event => stepThrough(main.querySelector('.code-panel'), event.currentTarget, request(false)));
    bind('#reset', 'click', () => { area.value = card.starter; try { localStorage.removeItem(draftKey); } catch {} });
    bind('#check', 'click', async event => {
      const button = event.currentTarget;
      button.disabled = true;
      message.textContent = '';
      try {
        if (card.type === 'blanks' && area.value.includes('____')) {
          output.dataset.result = 'fail';
          output.textContent = 'Replace every ____ with code first.';
          return;
        }
        const result = await runInto(output, request(true));
        if (!result || !main.contains(button)) return;
        const items = [...main.querySelectorAll('[data-step]')];
        if (!result.success) {
          items.forEach(item => { item.dataset.state = ''; });
          message.textContent = 'Your code stopped with an error. Fix it, then check again.';
          failures++;
          missed(summary, card);
        } else {
          let offset = 0;
          let allPassed = true;
          card.steps.forEach((step, position) => {
            const outcomes = result.checks.slice(offset, offset + step.checks.length);
            offset += step.checks.length;
            const failed = outcomes.indexOf(false);
            items[position].dataset.state = failed === -1 ? 'pass' : 'fail';
            items[position].querySelector('.step-feedback').textContent = failed === -1 ? '' : step.messages[failed];
            if (failed !== -1) allPassed = false;
          });
          if (allPassed) {
            output.dataset.result = 'pass';
            const first = !passed(summary, card.id);
            await lab.save(summary, card, { draft: area.value, status: 'passed' });
            if (first) addXp(XP_PER_TASK);
            flash(message, first ? `Great work! +${XP_PER_TASK} XP` : 'All steps pass.');
            main.querySelector('#solution').hidden = false;
            main.querySelector('#next-card')?.removeAttribute('data-pending');
            main.querySelectorAll('.lesson-steps [aria-current]').forEach(step => { step.dataset.state = 'done'; });
          } else {
            failures++;
            missed(summary, card);
            message.textContent = 'Not quite yet. Look at the steps marked with a cross.';
          }
        }
        if (failures >= 2) main.querySelector('#solution').hidden = false;
      } catch (error) { message.textContent = error.message; }
      finally { button.disabled = false; }
    });
  }

  // predict and choice: pick one answer, see why, retry if wrong.
  function choiceCard(summary, lesson, index, card, header, review) {
    const done = !review && passed(summary, card.id);
    const body = `<section class="panel quick-card" data-enter>
        <p class="eyebrow">${card.optional ? 'Bonus · ' : ''}${typeLabels[card.type]}</p>
        <h2>${card.type === 'predict' ? 'What does this code print?' : inline(card.question)}</h2>
        ${card.code ? codeBlock(card.code) : ''}
        <div class="choice-list" role="group" aria-label="Answers">${card.choices.map((choice, position) =>
          `<button type="button" class="choice" data-choice="${position}"${done && position === card.correct ? ' data-state="pass"' : ''}><span>${String.fromCharCode(65 + position)}</span><code>${escape(choice)}</code></button>`).join('')}</div>
        <p class="explanation" id="explanation" role="status">${done ? inline(card.explanation) : ''}</p>
        ${card.type === 'predict' && !review ? `<button type="button" class="button" id="steps"${done ? '' : ' hidden'}>See it step by step</button>` : ''}${review ? '' : stuckForm()}</section>`;
    if (review) return body;
    show(`${header}${body}${lessonNav(summary, lesson, index, Boolean(done || card.optional))}`);
    if (card.type === 'predict') bind('#steps', 'click', event => stepThrough(main.querySelector('.quick-card'), event.currentTarget, { code: card.code, packages: card.packages }));
    bindChoices(summary, card, false);
    bindStuck(summary, card);
  }

  function bindChoices(summary, card, review, onAnswer) {
    let firstTry = true;
    for (const button of main.querySelectorAll('[data-choice]')) {
      button.addEventListener('click', async () => {
        const correct = Number(button.dataset.choice) === card.correct;
        button.dataset.state = correct ? 'pass' : 'fail';
        main.querySelector('#explanation').innerHTML = (correct ? '<strong>Correct.</strong> ' : '<strong>Not quite — try another answer.</strong> ') + (correct ? inline(card.explanation) : '');
        if (review) { onAnswer?.(correct); return; }
        if (!correct) {
          missed(summary, card);
          if (firstTry) schedule(summary.day + ':' + card.id, false);
          firstTry = false;
          return;
        }
        main.querySelectorAll('[data-choice]').forEach(item => { item.disabled = true; });
        main.querySelector('#steps')?.removeAttribute('hidden');
        if (!passed(summary, card.id)) {
          await lab.save(summary, card, { status: 'passed' });
          addXp(XP_PER_TASK);
          if (firstTry) schedule(summary.day + ':' + card.id, true);
        }
        main.querySelector('#next-card')?.removeAttribute('data-pending');
      });
    }
  }

  // order: move lines with buttons (keyboard friendly) or by dragging.
  function orderCard(summary, lesson, index, card, header, review) {
    const done = !review && passed(summary, card.id);
    const lines = done ? card.solution.split('\n') : [...card.lines];
    const body = `<section class="panel quick-card" data-enter>
        <p class="eyebrow">${typeLabels.order}</p><h2>${inline(card.prompt)}</h2>
        <p class="muted">Use the arrows or drag lines into place. Indentation is already correct.</p>
        <ol class="order-list" id="order-list">${lines.map(line => orderLine(line)).join('')}</ol>
        <div class="controls"><button class="button primary" id="check-order">Check order</button></div>
        <pre class="output" id="output" role="status">${done ? escape(card.expected) : 'Arrange the lines, then check.'}</pre>
        <p class="explanation" id="explanation" role="status">${done ? inline(card.explanation) : ''}</p>${review ? '' : stuckForm()}</section>`;
    if (review) return body;
    show(`${header}${body}${lessonNav(summary, lesson, index, done)}`);
    bindOrder(summary, card, false);
    bindStuck(summary, card);
  }

  const orderLine = line => `<li draggable="true" data-line="${escape(line)}"><code>${escape(line)}</code>
    <span class="order-moves"><button type="button" class="icon-button" data-move="-1" aria-label="Move line up">↑</button><button type="button" class="icon-button" data-move="1" aria-label="Move line down">↓</button></span></li>`;

  function bindOrder(summary, card, review, onAnswer) {
    const list = main.querySelector('#order-list');
    let dragged;
    list.addEventListener('click', event => {
      const button = event.target.closest('[data-move]');
      if (!button) return;
      const item = button.closest('li');
      const sibling = button.dataset.move === '-1' ? item.previousElementSibling : item.nextElementSibling;
      if (!sibling) return;
      if (button.dataset.move === '-1') sibling.before(item); else sibling.after(item);
      item.querySelector(`[data-move="${button.dataset.move}"]`).focus();
    });
    list.addEventListener('dragstart', event => { dragged = event.target.closest('li'); });
    list.addEventListener('dragover', event => {
      event.preventDefault();
      const over = event.target.closest('li');
      if (!over || over === dragged) return;
      const box = over.getBoundingClientRect();
      if (event.clientY < box.top + box.height / 2) over.before(dragged); else over.after(dragged);
    });
    let firstTry = true;
    bind('#check-order', 'click', async event => {
      const button = event.currentTarget;
      const source = [...list.children].map(item => item.dataset.line).join('\n');
      const output = main.querySelector('#output');
      button.disabled = true;
      try {
        let correct = source === card.solution;
        if (!correct) {
          const result = await runInto(output, { code: source, packages: card.packages });
          correct = Boolean(result?.success) && (result.output ?? '').trim() === card.expected.trim();
        } else output.textContent = card.expected;
        output.dataset.result = correct ? 'pass' : 'fail';
        main.querySelector('#explanation').innerHTML = correct ? '<strong>Correct.</strong> ' + inline(card.explanation)
          : '<strong>Not quite.</strong> That order does not produce the expected result. Think about what must exist before it is used.';
        if (review) { onAnswer?.(correct); return; }
        if (!correct) {
          missed(summary, card);
          if (firstTry) schedule(summary.day + ':' + card.id, false);
          firstTry = false;
          return;
        }
        if (!passed(summary, card.id)) {
          await lab.save(summary, card, { status: 'passed' });
          addXp(XP_PER_TASK);
          if (firstTry) schedule(summary.day + ':' + card.id, true);
        }
        main.querySelector('#next-card')?.removeAttribute('data-pending');
      } finally { if (button.isConnected) button.disabled = false; }
    });
  }

  function lessonDone(summary) {
    const chapter = chapterByNumber.get(summary.chapter);
    const missing = required(summary).filter(task => !passed(summary, task.id));
    const position = chapter ? chapter.lessons.indexOf(summary.day) : -1;
    const lastInChapter = chapter && position === chapter.lessons.length - 1;
    const next = lessons.find(lesson => lesson.number === summary.number + 1);
    show(`<section class="panel lesson-done" data-enter>
      ${missing.length ? `<p class="eyebrow">Almost there</p><h1>${escape(summary.title)}</h1>
        <p>${missing.length} ${missing.length === 1 ? 'exercise is' : 'exercises are'} still open:</p>
        <ul>${missing.map(task => `<li><a href="${lessonUrl(summary, (summary.learn || 1) + summary.tasks.indexOf(task))}">${escape(task.title)}</a></li>`).join('')}</ul>`
        : `<div class="done-mark" aria-hidden="true">✓</div><p class="eyebrow">Lesson complete</p><h1>${escape(summary.title)}</h1>
        <p>You practised: ${summary.goals.map(goal => inline(goal)).join(' · ')}</p>`}
      <div class="hero-actions">
        ${lastInChapter ? `<a class="action" href="#quiz/${chapter.number}">Take the chapter quiz →</a><a class="button" href="#cheatsheet/${chapter.number}">Open the cheat sheet</a>` : ''}
        ${next && !lastInChapter ? `<a class="action" href="${lessonUrl(next)}">Next lesson: ${escape(next.title)} →</a>` : ''}
        <a class="button" href="#path/${summary.path}">Back to the path</a></div>
      ${resourceList(summary, 'Keep learning: free videos and reading')}</section>`);
  }

  // ---------- chapter quiz ----------
  async function showQuiz(renderId, number) {
    const chapter = chapterByNumber.get(Number(number));
    if (!chapter) { home(); return; }
    const first = lessonById.get(chapter.lessons[0]);
    if (locked(first)) { lab.signIn(location.hash, first); return; }
    show('<p class="loading" role="status">Loading quiz…</p>');
    let data;
    try { data = await api('quiz?day=' + chapter.quiz); } catch (error) {
      if (lab.current(renderId)) show(`<a class="back" href="#path/${first.path}">← Back</a><p role="alert">${escape(error.message)}</p>`);
      return;
    }
    if (!lab.current(renderId)) return;
    const record = data.record;
    show(`<a class="back" href="#path/${first.path}">← ${escape(pathById.get(first.path).title)}</a>
      <header class="quiz-heading" data-enter><p class="eyebrow">Chapter ${chapter.number} quiz</p><h1>${escape(chapter.title)}</h1>
        <p>${data.questions.length} questions. Choose one answer each, then check your score and read the explanations.</p>
        ${record ? `<p class="quiz-history">Best ${record.bestScore}/${data.questions.length} · ${record.attempts} ${record.attempts === 1 ? 'attempt' : 'attempts'}</p>` : ''}</header>
      <form id="quiz-form" class="quiz-form">${data.questions.map((item, index) => {
        const [question, ...code] = item.question.split('\n\n');
        return `<fieldset class="panel quiz-question" data-question="${index}"><legend><span>${index + 1}.</span> ${inline(question)}</legend>
          ${code.length ? codeBlock(code.join('\n\n')) : ''}
          <div class="quiz-choices">${item.choices.map((choice, position) => `<label><input type="radio" name="q${index}" value="${position}"><span>${escape(choice)}</span></label>`).join('')}</div>
          <p class="quiz-explanation" hidden></p></fieldset>`;
      }).join('')}
        <div class="controls"><button class="button primary" id="quiz-submit">Check answers</button></div>
        <p class="banner" id="quiz-status" role="status"></p></form>
      <section id="quiz-results" class="panel quiz-results" hidden></section>`);
    const form = main.querySelector('#quiz-form');
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const values = new FormData(form);
      const answers = data.questions.map((_, index) => values.get('q' + index));
      const missing = answers.findIndex(answer => answer === null);
      const status = main.querySelector('#quiz-status');
      if (missing !== -1) {
        status.textContent = `Answer question ${missing + 1} first.`;
        form.querySelector(`[data-question="${missing}"] input`).focus();
        return;
      }
      const button = event.submitter;
      button.disabled = true;
      try {
        const result = await api('quiz?day=' + chapter.quiz, { answers: answers.map(Number) });
        result.results.forEach(({ correct, correctIndex, explanation }, index) => {
          const field = form.querySelector(`[data-question="${index}"]`);
          field.dataset.result = correct ? 'pass' : 'fail';
          const note = field.querySelector('.quiz-explanation');
          note.hidden = false;
          note.textContent = (correct ? 'Correct. ' : `Correct answer: ${data.questions[index].choices[correctIndex]}. `) + explanation;
        });
        const previousBest = record?.bestScore ?? 0;
        if (result.score > previousBest) addXp((result.score - previousBest) * 2, true);
        const report = main.querySelector('#quiz-results');
        report.hidden = false;
        const total = data.questions.length;
        const nextChapter = chapterByNumber.get(chapter.number + 1);
        report.innerHTML = `<h2>${result.score} of ${total} correct</h2>
          <p>${result.score === total ? 'Perfect score!' : result.score >= total * 0.7 ? 'Solid — review the explanations for the ones you missed.' : 'Revisit the lessons and the cheat sheet, then try again.'}</p>
          <div class="controls"><a class="button" href="#cheatsheet/${chapter.number}">Cheat sheet</a>
          ${nextChapter && nextChapter.path === first.path ? `<a class="action" href="${lessonUrl(lessonById.get(nextChapter.lessons[0]))}">Start chapter ${nextChapter.number} →</a>` : `<a class="action" href="#path/${first.path}">Back to the path →</a>`}</div>`;
        report.scrollIntoView({ behavior: 'smooth', block: 'center' });
      } catch (error) { status.textContent = error.message; }
      finally { button.disabled = false; }
    });
  }

  // ---------- cheat sheet ----------
  function showCheatsheet(number) {
    const chapter = chapterByNumber.get(Number(number));
    if (!chapter) { home(); return; }
    show(`<a class="back" href="#path/${chapter.path}">← ${escape(pathById.get(chapter.path).title)}</a>
      <header class="quiz-heading"><p class="eyebrow">Chapter ${chapter.number} cheat sheet</p><h1>${escape(chapter.title)}</h1>
        <div class="controls"><button class="button" id="print-sheet">Print or save as PDF</button></div></header>
      <div class="sheet-grid">${chapter.cheatsheet.map(item => `<section class="panel sheet-item"><h2>${escape(item.title)}</h2>
        ${codeBlock(item.code)}<p>${inline(item.note)}</p></section>`).join('')}</div>`);
    bind('#print-sheet', 'click', () => window.print());
  }

  // ---------- spaced review ----------
  async function showReview(renderId) {
    const keys = dueReviews().slice(0, 10);
    if (!keys.length) {
      show(`<a class="back" href="#home">← Home</a><section class="panel lesson-done"><p class="eyebrow">Review</p><h1>Nothing due right now</h1>
        <p>Every quick check, prediction, and ordering exercise you finish comes back here after 1, 3, 7, 16, and 35 days. Miss one and it starts again tomorrow.</p>
        <a class="action" href="${lessonUrl(nextLesson())}">Continue learning →</a></section>`);
      return;
    }
    show('<p class="loading" role="status">Preparing your review…</p>');
    const found = await Promise.all(keys.map(async key => {
      const [lessonId, cardId] = key.split(':');
      const summary = lessonById.get(Number(lessonId));
      if (!summary || locked(summary)) return null;
      try {
        const lesson = await loadLesson(summary.day);
        const card = lesson.cards.find(item => item.id === cardId);
        return card ? { key, summary, card } : null;
      } catch { return null; }
    }));
    const items = found.filter(Boolean);
    if (!lab.current(renderId)) return;
    let position = 0;
    let correctCount = 0;
    const next = () => {
      if (position >= items.length) {
        show(`<section class="panel lesson-done"><div class="done-mark" aria-hidden="true">✓</div><p class="eyebrow">Review complete</p>
          <h1>${correctCount} of ${items.length} remembered</h1><p>Items you missed will come back tomorrow.</p>
          <a class="action" href="#home">Back home →</a></section>`);
        return;
      }
      const { key, summary, card } = items[position];
      const body = card.type === 'order' ? orderCard(summary, null, 0, card, '', true) : choiceCard(summary, null, 0, card, '', true);
      show(`<a class="back" href="#home">← Home</a><header class="lesson-top"><p class="eyebrow">Review ${position + 1} of ${items.length} · from “${escape(summary.title)}”</p></header>
        ${body}<nav class="lesson-nav"><span></span><button class="action" id="review-next" type="button" hidden>Next →</button></nav>`);
      let answered = false;
      const onAnswer = correct => {
        if (answered) return;
        answered = true;
        schedule(key, correct);
        if (correct) { correctCount++; addXp(2, true); }
        main.querySelector('#review-next').hidden = false;
      };
      if (card.type === 'order') bindOrder(summary, card, true, onAnswer); else bindChoices(summary, card, true, onAnswer);
      bind('#review-next', 'click', () => { position++; next(); });
    };
    next();
  }

  // ---------- placement test ----------
  function showPlacement() {
    show(`<a class="back" href="#home">← Home</a>
      <header class="quiz-heading" data-enter><p class="eyebrow">Placement test</p><h1>Find your starting point</h1>
        <p>${placement.length} questions about Python Fundamentals and Intermediate Python. Answer what you can and choose “I don’t know” for the rest — guessing only makes the result less useful.</p></header>
      <form id="placement-form" class="quiz-form">${placement.map((item, index) => `<fieldset class="panel quiz-question" data-question="${index}">
        <legend><span>${index + 1}.</span> ${inline(item.question)}</legend>${item.code ? codeBlock(item.code) : ''}
        <div class="quiz-choices">${item.choices.map((choice, position) => `<label><input type="radio" name="p${index}" value="${position}"><span>${escape(choice)}</span></label>`).join('')}
          <label><input type="radio" name="p${index}" value="-1" checked><span>I don’t know</span></label></div></fieldset>`).join('')}
        <div class="controls"><button class="button primary">See my result</button></div></form>`);
    bind('#placement-form', 'submit', event => {
      event.preventDefault();
      const values = new FormData(event.currentTarget);
      const byChapter = new Map();
      placement.forEach((item, index) => {
        const right = Number(values.get('p' + index)) === item.correct;
        byChapter.set(item.chapter, (byChapter.get(item.chapter) ?? true) && right);
      });
      const known = [...byChapter].filter(([, right]) => right).map(([number]) => number).sort((a, b) => a - b);
      // Only skip a chapter when every earlier chapter is known too: gaps usually mean shaky basics.
      const placed = [];
      for (const chapter of chapters) {
        if (!byChapter.has(chapter.number)) continue;
        if (!known.includes(chapter.number)) break;
        placed.push(chapter.number);
      }
      updateState(next => { next.placed = placed.map(number => chapterByNumber.get(number).quiz); });
      const start = nextLessonAfter(placed);
      show(`<section class="panel lesson-done" data-enter><p class="eyebrow">Placement result</p>
        <h1>${placed.length ? `You can skip ${placed.length} ${placed.length === 1 ? 'chapter' : 'chapters'}` : 'Start from the beginning'}</h1>
        <p>${placed.length ? `You showed you know: ${placed.map(number => `“${escape(chapterByNumber.get(number).title)}”`).join(', ')}. Those chapters stay open if you want a refresher; they are marked “Tested out”.`
          : 'That is a great place to start — the first lessons move quickly if some of it is familiar.'}</p>
        <div class="hero-actions"><a class="action" href="${lessonUrl(start)}">Start with ${escape(start.title)} →</a><a class="button" href="#home">Home</a></div></section>`);
    });
  }

  function nextLessonAfter(placed) {
    const skip = new Set(placed);
    return lessons.find(lesson => lesson.chapter && !skip.has(lesson.chapter)) ?? lessons[0];
  }

  return { home, showPath, showLesson, showQuiz, showCheatsheet, showReview, showPlacement, complete, required, lessonsOf, totalXp, cancelRun: () => cancel('Run stopped when you left the page.') };
}
