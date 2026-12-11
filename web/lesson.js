// Opening a lesson: its pages to read, its exercises, and the summary at the end.

import { catalog, findChapter, findLesson, findPath, lessonUrl, loadLesson, required, taskUrl } from './catalog.js';
import { codeKeys, editor, runInto } from './editor.js';
import { choiceCard, codingCard, orderCard, typeLabels } from './exercises.js';
import { celebrate } from './motion.js';
import { locked, passed } from './progress.js';
import { warm } from './python.js';
import { showSignIn } from './sign-in.js';
import { stepThrough } from './stepper.js';
import { bind, count, currentPage, escape, inline, isCurrent, leaveFor, main, show, showError, showLoading } from './ui.js';

export async function showLesson(id, part) {
  const summary = findLesson(id);
  if (!summary) { leaveFor('#home'); return; }
  if (locked(summary)) { showSignIn(location.hash, summary); return; }
  const page = currentPage();
  showLoading('Loading lesson…');
  let lesson;
  try { lesson = await loadLesson(summary); } catch (error) {
    if (isCurrent(page)) showError(error, '<a class="back" href="#home">← Home</a>');
    return;
  }
  if (!isCurrent(page)) return;
  if (part === 'done') { lessonDone(summary, lesson); return; }
  const index = Math.min(Math.max(Number(part) || 0, 0), lesson.cards.length - 1);
  const card = lesson.cards[index];
  const frame = {
    header: lessonHeader(summary, lesson, index),
    nav: canContinue => lessonNav(summary, lesson, index, canContinue),
  };
  if (card.type === 'concept') conceptCard(summary, lesson, index, card, frame);
  else if (card.type === 'order') orderCard(summary, card, frame);
  else if (card.type === 'predict' || card.type === 'choice') choiceCard(summary, card, frame);
  else codingCard(summary, card, frame);
  warm([...new Set(lesson.cards.flatMap(item => item.packages ?? []))]);
}

function lessonHeader(summary, lesson, index) {
  const chapter = findChapter(summary.chapter);
  const path = findPath(summary.path);
  const steps = lesson.cards.map((card, position) => {
    const state = card.type === 'concept' ? (position < index ? 'done' : '') : passed(summary, card) ? 'done' : '';
    const label = card.type === 'concept' ? (card.heading || 'Learn') : (card.optional ? 'Bonus: ' : '') + (typeLabels[card.type] || 'Exercise');
    return `<li><a href="${lessonUrl(summary, position)}" data-state="${state}" ${position === index ? 'aria-current="step"' : ''} title="${escape(label)}"><span class="sr-only">${escape(label)}</span></a></li>`;
  }).join('');
  return `<header class="lesson-top">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="#path/${path.id}">${escape(path.title)}</a><span aria-hidden="true">›</span>
      <span>${chapter ? `Chapter ${chapter.number}: ${escape(chapter.title)}` : 'Portfolio project'}</span></nav>
    <div class="lesson-title-row"><h1>${escape(summary.title)}</h1><span class="lesson-time">${summary.minutes} min</span></div>
    <ol class="lesson-steps" aria-label="Lesson progress">${steps}</ol></header>`;
}

function lessonNav(summary, lesson, index, canContinue) {
  const previous = index > 0 ? `<a class="button" href="${lessonUrl(summary, index - 1)}">← Back</a>` : '<span></span>';
  const last = index === lesson.cards.length - 1;
  const target = last ? lessonUrl(summary, 'done') : lessonUrl(summary, index + 1);
  const label = last ? 'Finish lesson' : lesson.cards[index + 1].optional ? 'Bonus challenge' : 'Next';
  return `<nav class="lesson-nav" aria-label="Lesson navigation">${previous}
    <a class="action" id="next-card" href="${target}"${canContinue ? '' : ' data-pending'}>${label} →</a></nav>`;
}

// ---------- pages to read ----------
function conceptCard(summary, lesson, index, card, frame) {
  const pages = lesson.cards.filter(item => item.type === 'concept').length;
  const lastPage = index === pages - 1;
  show(`${frame.header}<div class="lesson-grid">
    <section class="panel learn-panel" data-enter>
      <p class="eyebrow">Learn · page ${index + 1} of ${pages}</p><h2>${escape(card.heading || 'Learn')}</h2>
      ${index === 0 ? `<div class="learn-goals"><strong>In this lesson you will</strong><ul>${summary.goals.map(goal => `<li>${inline(goal)}</li>`).join('')}</ul></div>` : ''}
      <div class="chapter-text">${card.text.map(text => `<p>${inline(text)}</p>`).join('')}</div>
      ${lastPage ? resourceList(lesson, 'Go deeper (optional, free)') : ''}</section>
    <section class="panel code-panel"><h2>Try it</h2><p>Run the example, then change something and run it again.</p>
      ${editor('code', card.code, 'example.py')}
      <div class="controls"><button class="button primary" id="run">Run</button><button class="button" id="steps">Step through</button><button class="button" id="reset">Reset</button></div>
      <pre class="output" id="output" role="status">Press Run to see the output, or Step through to watch each line work.</pre></section></div>
    ${frame.nav(true)}`);
  const area = main.querySelector('#code');
  codeKeys(area);
  bind('#run', 'click', () => runInto(main.querySelector('#output'), { code: area.value, packages: card.packages }));
  bind('#steps', 'click', event => stepThrough(main.querySelector('.code-panel'), event.currentTarget, { code: area.value, packages: card.packages }));
  bind('#reset', 'click', () => { area.value = card.code; });
}

const resourceKinds = { video: 'Video', docs: 'Docs', article: 'Article', course: 'Course', practice: 'Practice' };

function resourceList(lesson, title) {
  return `<section class="resources" aria-label="${escape(title)}"><h3>${escape(title)}</h3><ul>${lesson.resources.map(item =>
    `<li><span class="resource-kind" data-kind="${escape(item.kind)}">${resourceKinds[item.kind] || 'Link'}</span>
      <a href="${escape(item.url)}" target="_blank" rel="noopener noreferrer">${escape(item.title)}<span class="sr-only"> (opens in a new tab)</span> ↗</a></li>`).join('')}</ul></section>`;
}

// ---------- the end of the lesson ----------
function lessonDone(summary, lesson) {
  const chapter = findChapter(summary.chapter);
  const missing = required(summary).filter(task => !passed(summary, task));
  const lastInChapter = chapter?.lessons.at(-1) === summary.day;
  const next = catalog.lessons[summary.number];   // numbers start at 1
  show(`<section class="panel lesson-done" data-enter>
    ${missing.length ? `<p class="eyebrow">Almost there</p><h1>${escape(summary.title)}</h1>
      <p>${count(missing.length, 'exercise is', 'exercises are')} still open:</p>
      <ul>${missing.map(task => `<li><a href="${taskUrl(summary, task)}">${escape(task.title)}</a></li>`).join('')}</ul>`
      : `<div class="done-mark" aria-hidden="true">✓</div><p class="eyebrow">Lesson complete</p><h1>${escape(summary.title)}</h1>
      <p>You practised: ${summary.goals.map(inline).join(' · ')}</p>`}
    <div class="hero-actions">
      ${lastInChapter ? `<a class="action" href="#quiz/${chapter.number}">Take the chapter quiz →</a><a class="button" href="#cheatsheet/${chapter.number}">Open the cheat sheet</a>` : ''}
      ${next && !lastInChapter ? `<a class="action" href="${lessonUrl(next)}">Next lesson: ${escape(next.title)} →</a>` : ''}
      <a class="button" href="#path/${summary.path}">Back to the path</a></div>
    ${resourceList(lesson, 'Keep learning: free videos and reading')}</section>`);
  celebrate(main.querySelector('.done-mark'));
}
