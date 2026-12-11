// Spaced review of finished exercises, and the placement test.

import { catalog, findExercise, lessonUrl, loadLesson } from './catalog.js';
import { bindChoices, bindOrder, choiceMarkup, orderMarkup, rightAnswer } from './exercises.js';
import { celebrate } from './motion.js';
import { addXp, dueReviews, locked, nextLesson, schedule, updateState } from './progress.js';
import { choiceInputs } from './quiz.js';
import { bind, codeBlock, count, currentPage, escape, inline, isCurrent, main, show, showLoading } from './ui.js';

export async function showReview() {
  const due = dueReviews().slice(0, 10);
  if (!due.length) {
    show(`<a class="back" href="#home">← Home</a><section class="panel lesson-done"><p class="eyebrow">Review</p><h1>Nothing due right now</h1>
      <p>Every quick check, prediction, and ordering exercise you finish comes back here after 1, 3, 7, 16, and 35 days. Miss one and it starts again tomorrow.</p>
      <a class="action" href="${lessonUrl(nextLesson())}">Continue learning →</a></section>`);
    return;
  }
  const page = currentPage();
  showLoading('Preparing your review…');
  const items = (await Promise.all(due.map(prepare))).filter(Boolean);
  if (!isCurrent(page)) return;
  let position = 0;
  let correctCount = 0;
  const next = () => {
    if (position >= items.length) {
      show(`<section class="panel lesson-done"><div class="done-mark" aria-hidden="true">✓</div><p class="eyebrow">Review complete</p>
        <h1>${correctCount} of ${items.length} remembered</h1><p>Items you missed will come back tomorrow.</p>
        <a class="action" href="#home">Back home →</a></section>`);
      return;
    }
    const { activity, lesson, card } = items[position];
    const isOrder = card.type === 'order';
    show(`<a class="back" href="#home">← Home</a><header class="lesson-top"><p class="eyebrow">Review ${position + 1} of ${items.length} · from “${escape(lesson.title)}”</p></header>
      ${isOrder ? orderMarkup(card, false, true) : choiceMarkup(card, false, true)}<nav class="lesson-nav"><span></span><button class="action" id="review-next" type="button" hidden>Next →</button></nav>`);
    let answered = false;
    const onAnswer = correct => {
      if (answered) return;
      answered = true;
      schedule(activity, correct);
      if (correct) { correctCount++; addXp(2, true); celebrate(rightAnswer(), '+2 XP'); }
      main.querySelector('#review-next').hidden = false;
    };
    if (isOrder) bindOrder(card, onAnswer); else bindChoices(card, onAnswer);
    bind('#review-next', 'click', () => { position++; next(); });
  };
  next();
}

// Loads one exercise, or nothing if it was removed or cannot be opened.
async function prepare(activity) {
  const found = findExercise(activity);
  if (!found || locked(found.lesson)) return null;
  try {
    const { cards } = await loadLesson(found.lesson);
    return { activity, lesson: found.lesson, card: cards.find(card => card.id === found.task.id) };
  } catch { return null; }
}

// ---------- placement test ----------
export function showPlacement() {
  const { chapters, placement } = catalog;
  show(`<a class="back" href="#home">← Home</a>
    <header class="quiz-heading" data-enter><p class="eyebrow">Placement test</p><h1>Find your starting point</h1>
      <p>${placement.length} questions about Python Fundamentals and Intermediate Python. Answer what you can and choose “I don’t know” for the rest — guessing only makes the result less useful.</p></header>
    <form id="placement-form" class="quiz-form">${placement.map((item, index) => `<fieldset class="panel quiz-question" data-question="${index}">
      <legend><span>${index + 1}.</span> ${inline(item.question)}</legend>${item.code ? codeBlock(item.code) : ''}
      <div class="quiz-choices">${choiceInputs('p' + index, item.choices)}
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
    // Only skip a chapter when every earlier chapter is known too: gaps usually mean shaky basics.
    const placed = [];
    for (const chapter of chapters) {
      if (!byChapter.has(chapter.number)) continue;
      if (!byChapter.get(chapter.number)) break;
      placed.push(chapter);
    }
    updateState(next => { next.placed = placed.map(chapter => chapter.quiz); });
    const start = catalog.lessons.find(lesson => lesson.chapter > placed.length) ?? catalog.lessons[0];
    show(`<section class="panel lesson-done" data-enter><p class="eyebrow">Placement result</p>
      <h1>${placed.length ? `You can skip ${count(placed.length, 'chapter')}` : 'Start from the beginning'}</h1>
      <p>${placed.length ? `You showed you know: ${placed.map(chapter => `“${escape(chapter.title)}”`).join(', ')}. Those chapters stay open if you want a refresher; they are marked “Tested out”.`
        : 'That is a great place to start — the first lessons move quickly if some of it is familiar.'}</p>
      <div class="hero-actions"><a class="action" href="${lessonUrl(start)}">Start with ${escape(start.title)} →</a><a class="button" href="#home">Home</a></div></section>`);
  });
}
