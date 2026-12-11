// The home page, and the page for each path.

import { catalog, corePaths, findChapter, findLesson, findPath, lessonsOf, lessonUrl, required } from './catalog.js';
import {
  complete, dueReviews, earnedToday, GOALS, locked, nextIn, nextLesson, passed, placedChapters, started, state, totalXp, updateState,
} from './progress.js';
import { user } from './session.js';
import { bind, count, escape, main, percent, show } from './ui.js';

export function showHome() {
  const next = nextLesson();
  const reviews = dueReviews().length;
  const { chapters, lessons, paths } = catalog;
  const anyProgress = lessons.some(started);
  const specials = paths.filter(path => path.kind !== 'core');
  const chapter = findChapter(next.chapter);
  show(`<section class="home-hero" data-enter>
    <div><p class="eyebrow">${lessons.length} lessons · ${chapters.length} chapters · ${paths.length} paths</p>
      <h1>${user ? `Welcome back, ${escape(user.displayName || user.username)}.` : 'Learn Python by writing it.'}</h1>
      <p>Short lessons, instant feedback on every step, and real projects — from your first <code>print()</code> to tested, professional code.</p>
      <div class="hero-actions"><a class="action" href="${lessonUrl(next)}">${anyProgress ? 'Continue' : 'Start learning'}: ${escape(next.title)} →</a>
        ${anyProgress ? '' : '<a class="button" href="#placement">Already know some Python? Take the placement test</a>'}</div>
      ${user ? '' : '<p class="hero-access">The first two chapters are free. Create an account to unlock everything and save progress.</p>'}
    </div>
    <div class="home-side">${goalRing()}
      <a class="panel review-card" href="#review"><strong>${reviews ? `${count(reviews, 'review item')} due` : 'Review'}</strong>
        <span>${reviews ? 'Keep what you learned fresh — a few minutes is enough.' : 'Finished exercises come back here on a schedule so you remember them.'}</span></a>
      <div class="panel xp-card"><strong>${totalXp()} XP</strong><span>${count(lessons.filter(complete).length, 'lesson')} complete${chapter ? ` · Up next: ${escape(chapter.title)}` : ''}</span></div>
    </div>
  </section>
  <section aria-labelledby="core-title"><div class="section-head"><h2 id="core-title">Career path: Python Developer</h2>
    <p>Complete the three core paths in order to earn your certificate.</p></div>
    <div class="path-grid">${corePaths().map((path, index) => pathCard(path, index + 1)).join('')}</div></section>
  ${specials.length ? `<section aria-labelledby="special-title"><div class="section-head"><h2 id="special-title">Specializations</h2>
    <p>Apply your Python to a field you care about.</p></div>
    <div class="path-grid">${specials.map(path => pathCard(path)).join('')}</div></section>` : ''}`);
  bindGoal();
}

function bindGoal() {
  bind('#goal-select', 'change', event => {
    updateState(next => { next.goal = Number(event.target.value); });
    main.querySelector('.goal-card').outerHTML = goalRing();
    bindGoal();
    main.querySelector('#goal-select').focus();
  });
}

function goalRing() {
  const goal = state().goal || GOALS[0];
  const earned = earnedToday();
  const share = Math.min(100, percent(earned, goal));
  return `<section class="panel goal-card" aria-labelledby="goal-title">
    <div class="goal-ring" style="--share:${share}%"><span>${earned}<small>/${goal} XP</small></span></div>
    <div><h2 id="goal-title">Daily goal</h2><p>${earned >= goal ? 'Goal reached today. Nice work!' : `${goal - earned} XP to go today.`}</p>
      <label class="goal-picker">Goal <select id="goal-select">${GOALS.map(value => `<option value="${value}"${value === goal ? ' selected' : ''}>${value} XP a day</option>`).join('')}</select></label></div>
  </section>`;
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

// ---------- one path ----------
export function showPath(id) {
  const path = findPath(id);
  if (!path) { showHome(); return; }
  const items = lessonsOf(path);
  const done = items.filter(complete).length;
  const placed = placedChapters();
  const project = findLesson(path.project);
  const next = nextIn(items) ?? items[0];
  show(`<a class="back" href="#home">← All paths</a>
    <header class="path-header" data-enter><div><p class="eyebrow"><span class="level-badge" data-level="${escape(path.level)}">${escape(path.level)}</span> ${path.kind === 'core' ? 'Core path' : 'Specialization'}</p>
      <h1>${escape(path.title)}</h1><p>${escape(path.summary)}</p>
      <div class="hero-actions"><a class="action" href="${lessonUrl(next)}">${done ? 'Continue' : 'Start'} with ${escape(next.title)} →</a>
        ${path.docs ? `<a class="button" href="${escape(path.docs)}" target="_blank" rel="noopener noreferrer">Official documentation ↗</a>` : ''}</div></div>
      <div class="path-progress"><strong>${percent(done, items.length)}%</strong><span>${done} of ${items.length} lessons</span>
        <progress value="${done}" max="${items.length}" aria-label="Path progress"></progress></div>
    </header>
    <ol class="chapter-list">${path.chapters.map(number => {
      const chapter = findChapter(number);
      const chapterLessons = chapter.lessons.map(findLesson);
      const finished = chapterLessons.filter(complete).length;
      return `<li class="panel chapter-card" data-stage="${number % 8}">
        <div class="chapter-head"><div><p class="eyebrow">Chapter ${number}${placed.has(number) ? ' · <span class="tested-out">Tested out</span>' : ''}</p>
          <h2>${escape(chapter.title)}</h2><p>${escape(chapter.summary)}</p></div>
          <span class="chapter-count">${finished}/${chapterLessons.length}</span></div>
        <ol class="lesson-list">${chapterLessons.map(lessonRow).join('')}</ol>
        <div class="chapter-tools"><a class="button" href="#quiz/${number}">Chapter quiz</a><a class="button" href="#cheatsheet/${number}">Cheat sheet</a></div>
      </li>`;
    }).join('')}
    <li class="panel chapter-card project-card"><div class="chapter-head"><div><p class="eyebrow">Portfolio project</p>
      <h2>${escape(project.title)}</h2><p>Bring the whole path together in one guided project you can show others.</p></div></div>
      <ol class="lesson-list">${lessonRow(project)}</ol></li></ol>`);
}

function lessonRow(lesson) {
  const finished = complete(lesson);
  const solved = required(lesson).filter(task => passed(lesson, task)).length;
  const status = locked(lesson) ? 'Sign in to unlock' : finished ? '✓ Complete' : solved ? `${solved}/${required(lesson).length} exercises` : `${lesson.minutes} min`;
  return `<li><a class="lesson-row${finished ? ' done' : ''}${locked(lesson) ? ' locked' : ''}" href="${lessonUrl(lesson)}">
    <span class="lesson-number">${finished ? '✓' : lesson.number}</span><span class="lesson-name">${escape(lesson.title)}</span>
    <span class="lesson-status">${status}</span></a></li>`;
}
