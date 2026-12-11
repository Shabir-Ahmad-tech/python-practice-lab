// The code editor, running code from it, explaining errors, and asking for help.

import { activityOf } from './catalog.js';
import { cleanError, explainError } from './errors.js';
import { report } from './problems.js';
import { passed } from './progress.js';
import { execute } from './python.js';
import { api, user } from './session.js';
import { bind, busy, escape, inline, main } from './ui.js';

export function editor(id, value, label) {
  return `<div class="workspace"><div class="terminal-head"><span>${escape(label)}</span><span class="editor-keys">Python</span></div>
    <textarea class="editor" id="${id}" aria-label="${escape(label)}" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" maxlength="22000">${escape(value)}</textarea></div>`;
}

// The code box on this page. It starts as a plain text box, so it works at once, and becomes the
// coloured editor when that has loaded. If it cannot load, the plain box simply stays.
export function codeBox(changed = () => {}) {
  const area = main.querySelector('#code');
  let rich;
  area.addEventListener('keydown', event => plainKeys(area, event));
  area.addEventListener('input', () => changed(area.value));
  import('./code-editor.js').then(({ mountEditor }) => {
    if (!area.isConnected) return;
    rich = mountEditor(area, changed, () => main.querySelector('#run')?.click());
    if (matchMedia('(hover: hover)').matches) main.querySelector('.editor-keys').textContent = 'Tab completes · Ctrl + Enter runs';
  }).catch(() => {});
  return {
    get value() { return area.value; },
    set value(code) { if (rich) rich.set(code); else area.value = code; },
    markLine: line => rich?.markLine(line),
    selectLine: line => rich ? rich.selectLine(line) : selectLine(area, line),
  };
}

// In the plain box, Tab inserts four spaces and Enter keeps the indentation.
function plainKeys(area, event) {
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
  } else return;
  area.dispatchEvent(new Event('input'));
}

// A plain-English explanation to show under Python's own message.
export function errorHelp(error, code) {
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

// Runs the code in `box` and shows what it printed. Returns the result, or null if Python could not run it.
export async function runInto(output, request, box) {
  output.dataset.result = 'running';
  output.textContent = 'Running…';
  box.markLine(null);
  output.parentElement.querySelectorAll('.chart, .error-help').forEach(item => item.remove());
  try {
    const result = await execute(request);
    if (!output.isConnected) return null;
    if (result.startup) {
      report('Python could not load');
      output.dataset.result = 'fail';
      output.textContent = 'Python could not load. Check your connection and try again.';
      return null;
    }
    const text = (result.output ?? '').trim();
    output.textContent = result.success ? text || 'Finished without printing anything.' : (text ? text + '\n' : '') + cleanError(result.error);
    output.dataset.result = result.success ? '' : 'fail';
    if (!result.success) {
      output.insertAdjacentHTML('afterend', errorHelp(result.error, request.code));
      const show = output.parentElement.querySelector('.error-help [data-line]');
      const line = Number(show?.dataset.line);
      if (line && box.value === request.code) box.markLine(line);
      show?.addEventListener('click', () => box.selectLine(line));
    }
    if (result.plot) output.insertAdjacentHTML('afterend', `<img class="chart" alt="Chart drawn by your code" src="data:image/png;base64,${result.plot}">`);
    return result;
  } catch (error) {
    output.dataset.result = 'fail';
    output.textContent = error.message;
    return null;
  }
}

// Counts a wrong answer, so the owner can see which exercises are hard. Never interrupts the learner.
export function missed(lesson, card) {
  if (user && !user.admin && !passed(lesson, card)) api('attempt', { activity: activityOf(lesson, card) }).catch(() => {});
}

// ---------- "I'm stuck" ----------
export const stuckForm = () => `<details class="hint stuck"><summary>I’m stuck</summary>${
  !user ? '<p><a href="#account">Sign in or create a free account</a> to send a note about what’s confusing.</p>'
    : user.admin ? '<p>Learners can send you a note from here. Their notes appear in your <a href="#owner">owner dashboard</a>.</p>'
      : `<form id="stuck-form"><label class="field">What’s confusing?<textarea name="message" required maxlength="1000" rows="3"></textarea></label>
    <p class="muted">Your username, your note, and any code you’ve written here go to the person who runs this course. You won’t get a reply on this page, but it helps them fix the lesson.</p>
    <button class="button">Send note</button><p class="banner" role="status" id="stuck-status"></p></form>`}</details>`;

export function bindStuck(lesson, card) {
  bind('#stuck-form', 'submit', event => {
    event.preventDefault();
    const form = event.currentTarget;
    const status = form.querySelector('#stuck-status');
    void busy(form.querySelector('button'), status, async () => {
      await api('help', { activity: activityOf(lesson, card), message: form.elements.message.value, code: main.querySelector('#code')?.value ?? '' });
      form.reset();
      status.textContent = 'Sent. Thank you! You can carry on and come back to this exercise later.';
    });
  });
}
