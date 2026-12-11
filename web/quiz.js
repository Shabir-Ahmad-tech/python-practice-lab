// Chapter quizzes and cheat sheets. The server grades quizzes, so the answers are never in the page.

import { findChapter, findLesson, findPath, lessonUrl } from './catalog.js';
import { addXp, locked } from './progress.js';
import { api } from './session.js';
import { showSignIn } from './sign-in.js';
import { bind, busy, codeBlock, count, currentPage, escape, inline, isCurrent, leaveFor, main, show, showError, showLoading } from './ui.js';

export const choiceInputs = (name, choices) => choices.map((choice, position) =>
  `<label><input type="radio" name="${name}" value="${position}"><span>${escape(choice)}</span></label>`).join('');

export async function showQuiz(number) {
  const chapter = findChapter(number);
  if (!chapter) { leaveFor('#home'); return; }
  const first = findLesson(chapter.lessons[0]);
  if (locked(first)) { showSignIn(location.hash, first); return; }
  const page = currentPage();
  showLoading('Loading quiz…');
  let data;
  try { data = await api('quiz?day=' + chapter.quiz); } catch (error) {
    if (isCurrent(page)) showError(error, `<a class="back" href="#path/${first.path}">← Back</a>`);
    return;
  }
  if (!isCurrent(page)) return;
  const { record } = data;
  show(`<a class="back" href="#path/${first.path}">← ${escape(findPath(first.path).title)}</a>
    <header class="quiz-heading" data-enter><p class="eyebrow">Chapter ${chapter.number} quiz</p><h1>${escape(chapter.title)}</h1>
      <p>${data.questions.length} questions. Choose one answer each, then check your score and read the explanations.</p>
      ${record ? `<p class="quiz-history">Best ${record.bestScore}/${data.questions.length} · ${count(record.attempts, 'attempt')}</p>` : ''}</header>
    <form id="quiz-form" class="quiz-form">${data.questions.map((item, index) => {
      const [question, ...code] = item.question.split('\n\n');
      return `<fieldset class="panel quiz-question" data-question="${index}"><legend><span>${index + 1}.</span> ${inline(question)}</legend>
        ${code.length ? codeBlock(code.join('\n\n')) : ''}
        <div class="quiz-choices">${choiceInputs('q' + index, item.choices)}</div>
        <p class="quiz-explanation" hidden></p></fieldset>`;
    }).join('')}
      <div class="controls"><button class="button primary" id="quiz-submit">Check answers</button></div>
      <p class="banner" id="quiz-status" role="status"></p></form>
    <section id="quiz-results" class="panel quiz-results" hidden></section>`);
  const form = main.querySelector('#quiz-form');
  form.addEventListener('submit', event => {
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
    void busy(event.submitter, status, async () => {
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
      const nextChapter = findChapter(chapter.number + 1);
      report.innerHTML = `<h2>${result.score} of ${total} correct</h2>
        <p>${result.score === total ? 'Perfect score!' : result.score >= total * 0.7 ? 'Solid — review the explanations for the ones you missed.' : 'Revisit the lessons and the cheat sheet, then try again.'}</p>
        <div class="controls"><a class="button" href="#cheatsheet/${chapter.number}">Cheat sheet</a>
        ${nextChapter?.path === first.path ? `<a class="action" href="${lessonUrl(findLesson(nextChapter.lessons[0]))}">Start chapter ${nextChapter.number} →</a>` : `<a class="action" href="#path/${first.path}">Back to the path →</a>`}</div>`;
      report.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  });
}

export function showCheatsheet(number) {
  const chapter = findChapter(number);
  if (!chapter) { leaveFor('#home'); return; }
  show(`<a class="back" href="#path/${chapter.path}">← ${escape(findPath(chapter.path).title)}</a>
    <header class="quiz-heading"><p class="eyebrow">Chapter ${chapter.number} cheat sheet</p><h1>${escape(chapter.title)}</h1>
      <div class="controls"><button class="button" id="print-sheet">Print or save as PDF</button></div></header>
    <div class="sheet-grid">${chapter.cheatsheet.map(item => `<section class="panel sheet-item"><h2>${escape(item.title)}</h2>
      ${codeBlock(item.code)}<p>${inline(item.note)}</p></section>`).join('')}</div>`);
  bind('#print-sheet', 'click', () => window.print());
}
