// Every kind of exercise. Review pages reuse the question parts without the rest of the lesson.

import { activityOf } from './catalog.js';
import { bindStuck, codeKeys, editor, missed, runInto, stuckForm } from './editor.js';
import { celebrate, glide } from './motion.js';
import { pass, passed, schedule, XP_PER_TASK } from './progress.js';
import { forgetDraft, keepDraft, readDraft, work } from './session.js';
import { stepThrough } from './stepper.js';
import { bind, busy, codeBlock, escape, flash, inline, main, show } from './ui.js';

export const typeLabels = {
  code: 'Guided exercise', blanks: 'Fill in the blanks', fix: 'Fix the bug',
  predict: 'Predict the output', order: 'Put the code in order', choice: 'Quick check',
};

// What happens after an answer in a lesson. The first try decides when the exercise comes back for review.
function answered(summary, card, onPass = () => {}) {
  const activity = activityOf(summary, card);
  let firstTry = true;
  return async correct => {
    if (!correct) {
      missed(summary, card);
      if (firstTry) schedule(activity, false);
      firstTry = false;
      return;
    }
    onPass();
    if (!passed(summary, card)) {
      await pass(summary, card);
      celebrate(rightAnswer(), `+${XP_PER_TASK} XP`);
      if (firstTry) schedule(activity, true);
    }
    allowNext();
  };
}

export const rightAnswer = () => main.querySelector('.choice[data-state="pass"], #output');

function allowNext() {
  const next = main.querySelector('#next-card[data-pending]');
  next?.removeAttribute('data-pending');
  next?.classList.add('ready');
}

// ---------- writing code ----------
export function codingCard(summary, card, frame) {
  const activity = activityOf(summary, card);
  const record = work[activity] || {};
  const checks = card.steps.flatMap(step => step.checks);
  let failures = 0;
  show(`${frame.header}<div class="lesson-grid">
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
      ${editor('code', readDraft(activity) ?? record.draft ?? card.starter, 'solution.py')}
      <div class="controls"><button class="button" id="run">Run</button><button class="button primary" id="check">Check my work</button>
        <button class="button" id="steps">Step through</button>
        <button class="button" id="reset">Reset</button></div>
      <pre class="output" id="output" role="status">${record.status ? 'You passed this exercise. Feel free to experiment.' : 'Run your code, then press Check my work.'}</pre>
      <p class="banner" id="message" role="status"></p></section></div>
    ${frame.nav(Boolean(record.status || card.optional))}`);
  const area = main.querySelector('#code');
  const output = main.querySelector('#output');
  const message = main.querySelector('#message');
  codeKeys(area);
  bindStuck(summary, card);
  area.addEventListener('input', () => keepDraft(activity, area.value));
  const request = withChecks => ({ code: area.value, packages: card.packages, files: card.files, checks: withChecks ? checks : undefined });
  bind('#run', 'click', () => runInto(output, request(false)));
  bind('#steps', 'click', event => stepThrough(main.querySelector('.code-panel'), event.currentTarget, request(false)));
  bind('#reset', 'click', () => { area.value = card.starter; forgetDraft(activity); });
  // Marks each step, and shows why the first failing check in it failed. Returns whether all passed.
  const markSteps = results => {
    let offset = 0;
    return card.steps.map((step, position) => {
      const failed = results.slice(offset, offset + step.checks.length).indexOf(false);
      offset += step.checks.length;
      const item = main.querySelector(`[data-step="${position}"]`);
      item.dataset.state = failed === -1 ? 'pass' : 'fail';
      item.querySelector('.step-feedback').textContent = failed === -1 ? '' : step.messages[failed];
      return failed === -1;
    }).every(Boolean);
  };
  const wrong = text => {
    message.textContent = text;
    missed(summary, card);
    if (++failures >= 2) main.querySelector('#solution').hidden = false;
  };
  bind('#check', 'click', event => void busy(event.currentTarget, message, async () => {
    if (card.type === 'blanks' && area.value.includes('____')) {
      output.dataset.result = 'fail';
      output.textContent = 'Replace every ____ with code first.';
      return;
    }
    const result = await runInto(output, request(true));
    if (!result || !area.isConnected) return;
    if (!result.success) {
      main.querySelectorAll('[data-step]').forEach(item => { item.dataset.state = ''; });
      wrong('Your code stopped with an error. Fix it, then check again.');
    } else if (!markSteps(result.checks)) {
      wrong('Not quite yet. Look at the steps marked with a cross.');
    } else {
      output.dataset.result = 'pass';
      const first = await pass(summary, card, { draft: area.value });
      if (!area.isConnected) return;
      flash(message, first ? `Great work! +${XP_PER_TASK} XP` : 'All steps pass.');
      if (first) celebrate(message, `+${XP_PER_TASK} XP`);
      main.querySelector('#solution').hidden = false;
      main.querySelector('.lesson-steps [aria-current]').dataset.state = 'done';
      allowNext();
    }
  }));
}

// ---------- picking an answer ----------

export const choiceMarkup = (card, done = false, review = false) => `<section class="panel quick-card" data-enter>
      <p class="eyebrow">${card.optional ? 'Bonus · ' : ''}${typeLabels[card.type]}</p>
      <h2>${card.type === 'predict' ? 'What does this code print?' : inline(card.question)}</h2>
      ${card.code ? codeBlock(card.code) : ''}
      <div class="choice-list" role="group" aria-label="Answers">${card.choices.map((choice, position) =>
        `<button type="button" class="choice" data-choice="${position}"${done && position === card.correct ? ' data-state="pass"' : ''}><span>${String.fromCharCode(65 + position)}</span><code>${escape(choice)}</code></button>`).join('')}</div>
      <p class="explanation" id="explanation" role="status">${done ? inline(card.explanation) : ''}</p>
      ${card.type === 'predict' && !review ? `<button type="button" class="button" id="steps"${done ? '' : ' hidden'}>See it step by step</button>` : ''}${review ? '' : stuckForm()}</section>`;

// predict and choice: pick one answer, see why, retry if wrong.
export function choiceCard(summary, card, frame) {
  const done = passed(summary, card);
  show(`${frame.header}${choiceMarkup(card, done)}${frame.nav(done || Boolean(card.optional))}`);
  bind('#steps', 'click', event => stepThrough(main.querySelector('.quick-card'), event.currentTarget, { code: card.code, packages: card.packages }));
  bindStuck(summary, card);
  bindChoices(card, answered(summary, card, () => {
    main.querySelectorAll('[data-choice]').forEach(item => { item.disabled = true; });
    main.querySelector('#steps')?.removeAttribute('hidden');
  }));
}

// Calls `onAnswer` with whether each answer was right.
export function bindChoices(card, onAnswer) {
  for (const button of main.querySelectorAll('[data-choice]')) {
    button.addEventListener('click', () => {
      const correct = Number(button.dataset.choice) === card.correct;
      button.dataset.state = correct ? 'pass' : 'fail';
      main.querySelector('#explanation').innerHTML = correct ? '<strong>Correct.</strong> ' + inline(card.explanation)
        : '<strong>Not quite — try another answer.</strong>';
      void onAnswer(correct);
    });
  }
}

// ---------- putting lines in order ----------
const orderLine = line => `<li draggable="true" data-line="${escape(line)}"><code>${escape(line)}</code>
  <span class="order-moves"><button type="button" class="icon-button" data-move="-1" aria-label="Move line up">↑</button><button type="button" class="icon-button" data-move="1" aria-label="Move line down">↓</button></span></li>`;

export function orderMarkup(card, done = false, review = false) {
  const lines = done ? card.solution.split('\n') : card.lines;
  return `<section class="panel quick-card" data-enter>
      <p class="eyebrow">${typeLabels.order}</p><h2>${inline(card.prompt)}</h2>
      <p class="muted">Use the arrows or drag lines into place. Indentation is already correct.</p>
      <ol class="order-list" id="order-list">${lines.map(orderLine).join('')}</ol>
      <div class="controls"><button class="button primary" id="check-order">Check order</button></div>
      <pre class="output" id="output" role="status">${done ? escape(card.expected) : 'Arrange the lines, then check.'}</pre>
      <p class="explanation" id="explanation" role="status">${done ? inline(card.explanation) : ''}</p>${review ? '' : stuckForm()}</section>`;
}

// order: move lines with buttons (keyboard friendly) or by dragging.
export function orderCard(summary, card, frame) {
  const done = passed(summary, card);
  show(`${frame.header}${orderMarkup(card, done)}${frame.nav(done)}`);
  bindStuck(summary, card);
  bindOrder(card, answered(summary, card));
}

// Calls `onAnswer` with whether each attempt was right.
export function bindOrder(card, onAnswer) {
  const list = main.querySelector('#order-list');
  let dragged;
  list.addEventListener('click', event => {
    const button = event.target.closest('[data-move]');
    if (!button) return;
    const item = button.closest('li');
    const sibling = button.dataset.move === '-1' ? item.previousElementSibling : item.nextElementSibling;
    if (!sibling) return;
    glide(list, () => { if (button.dataset.move === '-1') sibling.before(item); else sibling.after(item); });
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
  bind('#check-order', 'click', event => {
    const output = main.querySelector('#output');
    const explanation = main.querySelector('#explanation');
    void busy(event.currentTarget, explanation, async () => {
      const code = [...list.children].map(item => item.dataset.line).join('\n');
      let correct = code === card.solution;
      if (correct) output.textContent = card.expected;
      else {
        // Another order is fine if it prints the same thing.
        const result = await runInto(output, { code, packages: card.packages });
        correct = Boolean(result?.success) && (result.output ?? '').trim() === card.expected.trim();
      }
      if (!list.isConnected) return;
      output.dataset.result = correct ? 'pass' : 'fail';
      explanation.innerHTML = correct ? '<strong>Correct.</strong> ' + inline(card.explanation)
        : '<strong>Not quite.</strong> That order does not produce the expected result. Think about what must exist before it is used.';
      await onAnswer(correct);
    });
  });
}
