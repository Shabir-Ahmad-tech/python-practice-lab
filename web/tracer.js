const isSeq = v => v && typeof v === 'object' && Array.isArray(v.items);
const isDict = v => v && typeof v === 'object' && Array.isArray(v.__dict__);

function formatVal(v) {
  if (v === null) return 'None';
  if (typeof v === 'boolean') return v ? 'True' : 'False';
  if (typeof v === 'string') return JSON.stringify(v);
  if (isSeq(v)) return '[' + v.items.map(formatVal).join(', ') + ']';
  if (isDict(v)) return '{' + v.__dict__.map(([k, val]) => `${JSON.stringify(k)}: ${formatVal(val)}`).join(', ') + '}';
  return String(v);
}

function findActiveIndices(steps, stepIndex) {
  // Track which index of each sequence a loop variable is visiting by scanning forward.
  const step = steps[stepIndex];
  if (!step) return {};
  const seqs = Object.entries(step.locals).filter(([, v]) => isSeq(v));
  const scalars = Object.entries(step.locals).filter(([, v]) => !isSeq(v) && !isDict(v));
  const result = {};

  for (const [seqName, seqVal] of seqs) {
    const items = seqVal.items;
    if (!items.length) continue;
    let bestVar = null;
    let bestIdx = -1;

    // Prefer variable whose name is singular of seqName or appears in the active line
    const candidates = scalars.filter(([name, val]) =>
      name !== 'total' && name !== 'count' && name !== 'sum' && items.some(item => item === val)
    );
    if (!candidates.length) continue;

    candidates.sort(([a], [b]) => {
      const aMatch = seqName.startsWith(a) || a.startsWith(seqName.slice(0, 3)) ? 0 : 1;
      const bMatch = seqName.startsWith(b) || b.startsWith(seqName.slice(0, 3)) ? 0 : 1;
      return aMatch - bMatch;
    });

    bestVar = candidates[0][0];
    // Count how many times bestVar has changed value while matching elements of seqName up to stepIndex
    let cursor = -1;
    let prevVal = Symbol('unset');
    for (let i = 0; i <= stepIndex; i++) {
      const loc = steps[i].locals;
      if (!(bestVar in loc) || !(seqName in loc) || !isSeq(loc[seqName])) continue;
      const val = loc[bestVar];
      if (val !== prevVal) {
        const nextIdx = loc[seqName].items.indexOf(val, cursor + 1);
        cursor = nextIdx !== -1 ? nextIdx : loc[seqName].items.indexOf(val);
        prevVal = val;
      }
    }
    bestIdx = cursor;
    if (bestIdx >= 0) result[seqName] = { varName: bestVar, index: bestIdx };
  }
  return result;
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

export function createTracer({ container, editor, execute, getInput }) {
  container.innerHTML = `
    <div class="tracer-panel">
      <div class="tracer-head">
        <span class="eyebrow">Live 2D trace</span>
        <div class="tracer-predict">
          <label for="tracer-guess">Predict output</label>
          <input id="tracer-guess" type="text" placeholder="e.g. 12" autocomplete="off" spellcheck="false">
          <span class="tracer-guess-badge" id="tracer-guess-badge" hidden></span>
        </div>
      </div>
      <div class="tracer-controls controls">
        <button type="button" class="button primary" id="trace-step">Step</button>
        <button type="button" class="button" id="trace-back" disabled>Back</button>
        <button type="button" class="button" id="trace-play">Play</button>
        <button type="button" class="button" id="trace-reset" disabled>Reset</button>
        <span class="tracer-counter" id="trace-counter">Click Step to trace</span>
      </div>
      <div class="tracer-stage" id="trace-stage" hidden>
        <div class="tracer-code" id="trace-code" aria-label="Executed lines"></div>
        <canvas class="tracer-canvas" id="trace-canvas" width="520" height="220"></canvas>
      </div>
      <p class="tracer-error" id="trace-error" role="status" hidden></p>
    </div>
  `;

  const stepBtn = container.querySelector('#trace-step');
  const backBtn = container.querySelector('#trace-back');
  const playBtn = container.querySelector('#trace-play');
  const resetBtn = container.querySelector('#trace-reset');
  const counter = container.querySelector('#trace-counter');
  const stage = container.querySelector('#trace-stage');
  const codeBox = container.querySelector('#trace-code');
  const canvas = container.querySelector('#trace-canvas');
  const errorBox = container.querySelector('#trace-error');
  const guessInput = container.querySelector('#tracer-guess');
  const guessBadge = container.querySelector('#tracer-guess-badge');

  let tracedCode = null;
  let steps = [];
  let idx = -1;
  let playTimer = null;
  let animFrame = null;
  let animProgress = 1;
  let animStart = 0;
  let prevLocals = {};
  const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  function stopPlay() {
    if (playTimer) {
      clearInterval(playTimer);
      playTimer = null;
      playBtn.textContent = 'Play';
    }
  }

  function updateGuessBadge() {
    const guess = guessInput.value.trim();
    if (!guess || idx < 0 || !steps.length) {
      guessBadge.hidden = true;
      return;
    }
    const finalOut = (steps.at(-1)?.stdout ?? '').trim().replace(/\r\n/g, '\n');
    const normGuess = guess.replace(/\\n/g, '\n').trim();
    const atEnd = idx === steps.length - 1;
    if (!atEnd) {
      guessBadge.hidden = false;
      guessBadge.dataset.match = 'pending';
      guessBadge.textContent = 'Stepping…';
      return;
    }
    const matched = normGuess === finalOut;
    guessBadge.hidden = false;
    guessBadge.dataset.match = matched ? 'yes' : 'no';
    guessBadge.textContent = matched ? 'Matches output' : `Actual: ${finalOut || '(none)'}`;
  }

  function renderCodeHighlight(activeLine) {
    const lines = (tracedCode || editor.value).split('\n');
    codeBox.innerHTML = '';
    lines.forEach((line, i) => {
      const row = document.createElement('div');
      row.className = 'tracer-line' + (i + 1 === activeLine ? ' is-active' : '');
      const num = document.createElement('span');
      num.className = 'tracer-ln';
      num.textContent = String(i + 1);
      const text = document.createElement('code');
      text.textContent = line || ' ';
      row.append(num, text);
      codeBox.append(row);
    });
    const activeEl = codeBox.querySelector('.is-active');
    if (activeEl) activeEl.scrollIntoView({ block: 'nearest' });
  }

  function drawCanvas() {
    if (idx < 0 || !steps[idx]) return;
    const step = steps[idx];
    const seqs = Object.entries(step.locals).filter(([, v]) => isSeq(v));
    const scalars = Object.entries(step.locals).filter(([, v]) => !isSeq(v) && !isDict(v));
    const dicts = Object.entries(step.locals).filter(([, v]) => isDict(v));
    const activeSeqs = findActiveIndices(steps, idx);

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(300, canvas.clientWidth || 520);
    const seqRows = seqs.length;
    const scalarRows = Math.ceil((scalars.length + dicts.length) / Math.max(2, Math.floor((width - 24) / 140)));
    const height = Math.max(170, 26 + seqRows * 74 + Math.max(1, scalarRows) * 58 + 44);

    if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      canvas.style.height = height + 'px';
    }

    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);

    // Subtle dot grid background
    ctx.fillStyle = '#f8faf5';
    roundRect(ctx, 0, 0, width, height, 10);
    ctx.fill();
    ctx.strokeStyle = '#d7ded5';
    ctx.lineWidth = 1;
    ctx.stroke();

    let y = 16;
    const pulse = Math.sin(Math.min(1, animProgress) * Math.PI);

    // 1. Draw sequence strips (lists/tuples)
    for (const [name, seq] of seqs) {
      const active = activeSeqs[name];
      ctx.fillStyle = '#4f625a';
      ctx.font = '600 11px "DM Mono", monospace';
      ctx.textBaseline = 'top';
      ctx.fillText(name, 14, y + 8);

      let x = 14 + Math.max(66, ctx.measureText(name).width + 14);
      const cellW = Math.min(54, Math.max(36, Math.floor((width - x - 16) / Math.max(1, seq.items.length)) - 6));
      const cellH = 34;

      seq.items.forEach((item, i) => {
        const isLit = active && active.index === i;
        const lift = isLit ? -3 * pulse : 0;
        const cx = x + i * (cellW + 6);
        const cy = y + 2 + lift;

        ctx.fillStyle = isLit ? '#d5f484' : '#ffffff';
        roundRect(ctx, cx, cy, cellW, cellH, 7);
        ctx.fill();
        ctx.strokeStyle = isLit ? '#275e43' : '#c6d2c4';
        ctx.lineWidth = isLit ? 2 : 1;
        ctx.stroke();

        ctx.fillStyle = '#172724';
        ctx.font = '600 13px "DM Mono", monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(item).slice(0, 6), cx + cellW / 2, cy + cellH / 2);

        ctx.fillStyle = isLit ? '#275e43' : '#6c7d75';
        ctx.font = '500 10px "DM Mono", monospace';
        ctx.textBaseline = 'top';
        ctx.fillText(String(i), cx + cellW / 2, y + cellH + 6);

        if (isLit) {
          ctx.fillStyle = '#275e43';
          ctx.font = '700 10px "DM Mono", monospace';
          ctx.fillText(active.varName, cx + cellW / 2, y - 12);
        }
        ctx.textAlign = 'left';
      });
      y += 68;
    }

    // 2. Draw scalar & dict cards
    const cards = [...scalars, ...dicts];
    const cols = Math.max(2, Math.floor((width - 24) / 145));
    const cardW = Math.floor((width - 28 - (cols - 1) * 10) / cols);
    const cardH = 48;

    cards.forEach(([name, val], i) => {
      const col = i % cols;
      const row = Math.floor(i / cols);
      const cx = 14 + col * (cardW + 10);
      const cy = y + row * (cardH + 10);
      const prev = prevLocals[name];
      const changed = idx > 0 && JSON.stringify(prev) !== JSON.stringify(val);

      ctx.fillStyle = changed ? '#eef9d4' : '#ffffff';
      roundRect(ctx, cx, cy, cardW, cardH, 8);
      ctx.fill();
      ctx.strokeStyle = changed ? '#275e43' : '#d7ded5';
      ctx.lineWidth = changed ? 2 : 1;
      ctx.stroke();

      ctx.fillStyle = '#4f625a';
      ctx.font = '500 11px "DM Mono", monospace';
      ctx.textBaseline = 'top';
      ctx.fillText(name.slice(0, 14), cx + 10, cy + 7);

      ctx.fillStyle = '#172724';
      ctx.font = '700 14px "DM Mono", monospace';
      const valText = formatVal(val).slice(0, 14);
      ctx.fillText(valText, cx + 10, cy + 24);

      if (changed && typeof prev === 'number' && typeof val === 'number') {
        const diff = val - prev;
        const badge = (diff >= 0 ? '+' : '') + diff;
        ctx.fillStyle = '#275e43';
        ctx.font = '700 11px "DM Mono", monospace';
        ctx.textAlign = 'right';
        ctx.fillText(`${prev} → ${val} (${badge})`, cx + cardW - 10, cy + 8);
        ctx.textAlign = 'left';
      }
    });

    y += Math.max(1, Math.ceil(cards.length / cols)) * (cardH + 10) + 4;

    // 3. Output strip at bottom of canvas
    const outText = step.stdout ? step.stdout.trimEnd().replace(/\n/g, ' · ') : '(no output yet)';
    ctx.fillStyle = '#152621';
    roundRect(ctx, 14, y, width - 28, 30, 6);
    ctx.fill();
    ctx.fillStyle = step.stdout ? '#d5f484' : '#89a094';
    ctx.font = '500 12px "DM Mono", monospace';
    ctx.textBaseline = 'middle';
    ctx.fillText('out: ' + outText.slice(0, Math.floor((width - 60) / 7.5)), 24, y + 15);
  }

  function animateTo(newIdx) {
    prevLocals = idx >= 0 && steps[idx] ? steps[idx].locals : {};
    idx = newIdx;
    const step = steps[idx];
    stage.hidden = false;
    renderCodeHighlight(step.line);
    counter.textContent = `Step ${idx + 1} of ${steps.length}`;
    backBtn.disabled = idx <= 0;
    resetBtn.disabled = false;
    stepBtn.disabled = idx >= steps.length - 1;
    if (idx >= steps.length - 1) stopPlay();
    updateGuessBadge();

    if (animFrame) cancelAnimationFrame(animFrame);
    if (reducedMotion()) {
      animProgress = 1;
      drawCanvas();
      return;
    }
    animProgress = 0;
    animStart = performance.now();
    const tick = now => {
      animProgress = Math.min(1, (now - animStart) / 260);
      drawCanvas();
      if (animProgress < 1) animFrame = requestAnimationFrame(tick);
    };
    animFrame = requestAnimationFrame(tick);
  }

  async function ensureTrace() {
    const code = editor.value;
    if (tracedCode === code && steps.length) return true;
    stopPlay();
    errorBox.hidden = true;
    stepBtn.disabled = true;
    playBtn.disabled = true;
    counter.textContent = 'Tracing…';
    try {
      const result = await execute({ code, input: getInput?.() || '', trace: true });
      if (!result.success) {
        errorBox.textContent = result.error || 'Could not trace this code.';
        errorBox.hidden = false;
        counter.textContent = 'Fix syntax/error to step';
        return false;
      }
      tracedCode = code;
      steps = result.trace || [];
      if (!steps.length) {
        errorBox.textContent = 'No executable lines found.';
        errorBox.hidden = false;
        counter.textContent = 'Nothing to step';
        return false;
      }
      idx = -1;
      return true;
    } catch (err) {
      errorBox.textContent = err.message;
      errorBox.hidden = false;
      counter.textContent = 'Trace failed';
      return false;
    } finally {
      stepBtn.disabled = false;
      playBtn.disabled = false;
    }
  }

  function reset() {
    stopPlay();
    idx = -1;
    tracedCode = null;
    steps = [];
    stage.hidden = true;
    errorBox.hidden = true;
    backBtn.disabled = true;
    resetBtn.disabled = true;
    stepBtn.disabled = false;
    counter.textContent = 'Click Step to trace';
    updateGuessBadge();
  }

  stepBtn.addEventListener('click', async () => {
    stopPlay();
    if (!(await ensureTrace())) return;
    if (idx < steps.length - 1) animateTo(idx + 1);
  });

  backBtn.addEventListener('click', () => {
    stopPlay();
    if (idx > 0) animateTo(idx - 1);
  });

  playBtn.addEventListener('click', async () => {
    if (playTimer) {
      stopPlay();
      return;
    }
    if (!(await ensureTrace())) return;
    if (idx >= steps.length - 1) idx = -1;
    playBtn.textContent = 'Pause';
    if (idx < steps.length - 1) animateTo(idx + 1);
    playTimer = setInterval(() => {
      if (idx < steps.length - 1) animateTo(idx + 1);
      else stopPlay();
    }, 850);
  });

  resetBtn.addEventListener('click', reset);
  editor.addEventListener('input', () => {
    if (tracedCode !== null && editor.value !== tracedCode) reset();
  });
  guessInput.addEventListener('input', updateGuessBadge);

  return () => stopPlay();
}
