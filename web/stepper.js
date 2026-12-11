// "Step through": replays a program that python-worker.js has recorded, one step at a time.
// It shows the line that runs next, every variable, the active functions, and the output so far.

import { cleanError } from './errors.js';

export function createStepper({ execute, escape, errorHelp }) {
  const HIDDEN = ':scope > .workspace, :scope > .code-view, :scope > .controls, :scope > .output, :scope > .chart, :scope > .banner, :scope > .error-help';
  const tick = text => `<code>${escape(text)}</code>`;

  // ---------- values ----------
  const same = (a, b) => JSON.stringify(a, (key, part) => key === 'id' ? undefined : part)
    === JSON.stringify(b, (key, part) => key === 'id' ? undefined : part);

  function sharedIds(frames) {
    const seen = new Map();
    const visit = value => {
      if (typeof value === 'string') return;
      if (value.id) {
        seen.set(value.id, (seen.get(value.id) || 0) + 1);
        if (seen.get(value.id) > 1) return; // its parts are the same objects too
      }
      const named = value.kind === 'dict' || value.kind === 'object';
      for (const item of value.items) visit(named ? item[1] : item);
    };
    for (const frame of frames) for (const [, value] of frame.vars) visit(value);
    return new Map([...seen].filter(([, count]) => count > 1).map(([id], index) => [id, String.fromCharCode(65 + index % 26)]));
  }

  // `before` is the value one step earlier, or undefined if it is new. Changed parts are marked.
  function drawValue(value, before, shared, isNew) {
    if (typeof value === 'string') {
      return `<span class="step-text"${isNew || value !== before ? ' data-changed' : ''}>${escape(value)}</span>`;
    }
    const old = !isNew && typeof before === 'object' && before.kind === value.kind ? before : null;
    const tag = shared.has(value.id)
      ? `<span class="step-shared" title="Everything marked ${shared.get(value.id)} is one and the same object">same ${shared.get(value.id)}</span>` : '';
    const more = value.size > value.items.length ? `<span class="step-more">… ${value.size - value.items.length} more</span>` : '';
    const changed = isNew || !old || old.size !== value.size;
    let body;
    if (value.kind === 'dict' || value.kind === 'object') {
      const earlier = new Map(old?.items || []);
      body = value.items.map(([name, item]) => `<div class="step-row"><span class="step-key">${escape(name)}</span>${
        drawValue(item, earlier.get(name), shared, !earlier.has(name))}</div>`).join('');
      body = `<div class="step-rows">${body}${more}</div>`;
    } else {
      const ordered = value.kind !== 'set';
      const texts = new Set(old?.items.filter(item => typeof item === 'string'));
      body = value.items.map((item, index) => {
        const earlier = ordered ? old?.items[index] : texts.has(item) ? item : undefined;
        return `<div class="step-cell">${drawValue(item, earlier, shared, earlier === undefined)}${ordered ? `<small>${index}</small>` : ''}</div>`;
      }).join('');
      body = `<div class="step-cells">${body}${more}</div>`;
    }
    const empty = value.size ? body : '<span class="step-more">empty</span>';
    return `<div class="step-box"${changed ? ' data-changed' : ''}><span class="step-kind">${escape(value.name)}${tag}</span>${empty}</div>`;
  }

  function drawFrames(step, previous) {
    const shared = sharedIds(step.frames);
    return step.frames.map((frame, index) => {
      const earlier = previous?.frames[index];
      const before = new Map(earlier && earlier.title === frame.title && previous.skipped === step.skipped ? earlier.vars : []);
      const active = index === step.frames.length - 1;
      const gap = index === 1 && step.skipped ? `<p class="step-gap">… ${step.skipped} more calls …</p>` : '';
      if (!frame.title && !frame.vars.length && step.frames.length > 1) return gap;
      const rows = frame.vars.map(([name, value]) => `<div class="step-var"${before.has(name) && same(before.get(name), value) ? '' : ' data-changed'}>
        <span class="step-name">${escape(name)}</span>${drawValue(value, before.get(name), shared, !before.has(name))}</div>`).join('');
      return `${gap}<section class="step-frame"${active ? ' data-active' : ''}>
        <h4>${frame.title ? `Inside ${tick(frame.title + '()')}` : 'Variables'}</h4>${rows || '<p class="step-more">No variables yet</p>'}</section>`;
    }).join('');
  }

  function explain(step) {
    const name = tick((step.frames.at(-1).title || 'program') + (step.frames.at(-1).title ? '()' : ''));
    const value = typeof step.value === 'string' ? step.value : step.value && `a ${step.value.name}`;
    if (step.event === 'call') return `${name} starts. Line ${step.line} runs next.`;
    if (step.event === 'return') return value === 'None' ? `${name} ends.` : `${name} returns ${tick(value)}.`;
    if (step.event === 'yield') return `${name} hands out ${tick(value)} and pauses.`;
    if (step.event === 'error') return `Line ${step.line} raises an error: ${tick(step.text)}`;
    if (step.event === 'end') return 'The program has finished.';
    return `Line ${step.line} runs next.`;
  }

  // ---------- the viewer ----------
  function view(panel, host, code, result, close) {
    const { steps, truncated } = JSON.parse(result.trace);
    const lines = code.replace(/\s+$/, '').split('\n');
    const lastLines = Math.min(6, Math.max(1, result.output.trimEnd().split('\n').length));
    panel.innerHTML = `
      <div class="step-bar"><button type="button" class="button" data-go="-1">← Back</button>
        <button type="button" class="button primary" data-go="1">Next step →</button>
        <input type="range" min="0" max="${steps.length - 1}" value="0" aria-label="Step">
        <span class="step-count"></span><button type="button" class="button step-close">Close</button></div>
      <p class="step-message" role="status"></p>
      <div class="step-code" tabindex="0" aria-label="Your program">${lines.map((line, index) =>
        `<div class="step-line"><span>${index + 1}</span><code>${escape(line) || ' '}</code></div>`).join('')}</div>
      <h3 class="step-title">Printed so far</h3><pre class="output step-output" style="min-height:calc(${lastLines} * 1.6em + 1.6rem)"></pre>
      <div class="step-frames"></div>`;
    const find = selector => panel.querySelector(selector);
    const slider = find('input');
    const listing = find('.step-code');
    const rows = [...listing.children];
    let current = 0;

    function go(position) {
      current = Math.min(Math.max(position, 0), steps.length - 1);
      const step = steps[current];
      const last = current === steps.length - 1;
      slider.value = current;
      slider.setAttribute('aria-valuetext', `Step ${current + 1} of ${steps.length}`);
      find('.step-count').textContent = `${current + 1} / ${steps.length}`;
      find('[data-go="-1"]').setAttribute('aria-disabled', current === 0); // stays focusable, for the arrow keys
      find('[data-go="1"]').setAttribute('aria-disabled', last);
      find('.step-message').innerHTML = explain(step) + (last && truncated
        ? ` <strong>The recording stops here</strong>, after ${steps.length} steps. Press Run to see the whole program, or try it with smaller data.` : '');
      find('.step-message').dataset.event = step.event;
      rows.forEach((row, index) => { row.toggleAttribute('data-current', index + 1 === step.line); });
      const row = rows[step.line - 1];
      if (row) {
        const top = row.offsetTop - listing.offsetTop;
        if (top < listing.scrollTop + 20 || top > listing.scrollTop + listing.clientHeight - 50) listing.scrollTop = top - listing.clientHeight / 2;
      }
      find('.step-output').textContent = result.output.slice(0, step.printed);
      find('.step-frames').innerHTML = drawFrames(step, steps[current - 1]);
    }

    panel.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (button?.dataset.go) go(current + Number(button.dataset.go));
      else if (button?.classList.contains('step-close')) close();
    });
    slider.addEventListener('input', () => go(Number(slider.value)));
    panel.addEventListener('keydown', event => {
      if (event.target === slider || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
      event.preventDefault();
      go(current + (event.key === 'ArrowRight' ? 1 : -1));
    });
    go(0);
    find('[data-go="1"]').focus({ preventScroll: true });
  }

  // Opens the viewer inside `host`, in place of the editor. `button` gets the focus back.
  return async function stepThrough(host, button, request) {
    const covered = [...host.querySelectorAll(HIDDEN)].filter(item => !item.hidden);
    const panel = document.createElement('div');
    panel.className = 'stepper';
    const close = () => {
      panel.remove();
      covered.forEach(item => { item.hidden = false; });
      button.hidden = false;
      button.focus({ preventScroll: true });
    };
    const fail = (text, help = '') => {
      panel.innerHTML = `<pre class="output" data-result="fail" role="alert">${escape(text)}</pre>${help}<button type="button" class="button">Back</button>`;
      panel.querySelector('[data-line]')?.remove();
      panel.querySelector('button').addEventListener('click', close);
      panel.querySelector('button').focus({ preventScroll: true });
    };
    panel.innerHTML = '<p class="loading" role="status">Recording every step…</p>';
    covered.forEach(item => { item.hidden = true; });
    button.hidden = true;
    host.append(panel);
    try {
      const result = await execute({ ...request, trace: true });
      if (!panel.isConnected) return;
      if (result.startup) fail('Python could not load. Check your connection and try again.');
      else if (!result.trace || result.trace.endsWith('"steps": []}')) fail(result.error ? cleanError(result.error) : 'There is nothing to step through.', result.error ? errorHelp(result.error, request.code) : '');
      else view(panel, host, request.code, result, close);
    } catch (error) { if (panel.isConnected) fail(error.message); }
  };
}
