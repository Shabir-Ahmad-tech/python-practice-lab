// Small helpers for drawing pages. Anything a person typed goes through escape() or inline().

import { report } from './problems.js';

export const main = document.querySelector('#main');

export const escape = value => String(value ?? '').replace(/[&<>"']/g, character => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[character]);

// Our own lesson text, with `code`, **bold**, and *emphasis*.
export const inline = text => escape(text).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  .replace(/(^|[\s(])\*([A-Za-z][^*<]*[A-Za-z?!])\*(?![\w*])/g, '$1<em>$2</em>'); // not *args or 2 * 3

export const codeBlock = source => `<pre class="code-view"><code>${escape(source)}</code></pre>`;
export const percent = (done, total) => total ? Math.round(done / total * 100) : 0;
export const count = (number, one, many = one + 's') => `${number} ${number === 1 ? one : many}`;

export function show(html) {
  main.innerHTML = `<div class="shell">${html}</div>`;
}

export const showLoading = text => show(`<p class="loading" role="status">${escape(text)}</p>`);
// An error without a status is a mistake in the code, so the owner hears about it.
export function showError(error, back = '') {
  if (error.status === undefined) report(`${error.name}: ${error.message}`);
  show(`${back}<p role="alert">${escape(error.message)}</p>`);
}

export function bind(selector, event, handler) {
  main.querySelector(selector)?.addEventListener(event, handler);
}

// Runs `action` with its buttons switched off, and shows any problem in `status`.
export async function busy(buttons, status, action) {
  const list = [buttons].flat();
  list.forEach(button => { button.disabled = true; });
  status.textContent = '';
  try { await action(); } catch (error) { status.textContent = error.message; }
  finally { list.forEach(button => { button.disabled = false; }); }
}

export function flash(element, text) {
  element.textContent = text;
  element.classList.remove('flash');
  void element.offsetWidth;
  element.classList.add('flash');
}

// ---------- moving between pages ----------
// Each page drawn gets a number. After waiting for the server, a page checks that the visitor is
// still on it before drawing.
let pageNumber = 0;
export const startPage = () => ++pageNumber;
export const currentPage = () => pageNumber;
export const isCurrent = page => page === pageNumber;

// Draws the page for the address again, after the account or the address changed without a click.
export const redraw = () => dispatchEvent(new Event('hashchange'));
export function leaveFor(destination) {
  history.replaceState(null, '', destination);
  redraw();
}

// ---------- copying and saving ----------
export async function copyText(text, status) {
  try {
    await navigator.clipboard.writeText(text);
    status.textContent = 'Copied.';
  } catch { status.textContent = 'Copying is blocked in this browser. Select the text and copy it yourself.'; }
}

export function downloadFile(name, type, content) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = Object.assign(document.createElement('a'), { href: url, download: name });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

const fullDate = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' });
export const formatDate = epoch => epoch ? fullDate.format(new Date(epoch * 1000)) : '—';
