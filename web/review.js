import { codeForCase } from './lesson-reader.js';

const formatDay = day => new Date(`${day}T00:00:00Z`).toLocaleDateString(undefined, {
  weekday: 'long', month: 'short', day: 'numeric', timeZone: 'UTC',
});

const normalize = value => String(value ?? '').replace(/\r\n/g, '\n').trim();

export function showReview({ main, show, escape, data, execute, submit }) {
  function render(queue) {
    const card = queue.due[0];
    const isPreview = location.hash.includes('preview=1');
    let content;
    if (!queue.signedIn) {
      content = `<section class="panel quiz-results"><h2>Save your review queue</h2>
        <p>Sign in before a quiz or coding check to save concepts and bugs for later practice.</p>
        <div class="controls"><a class="button primary" href="#account">Sign in or create an account</a></div></section>`;
    } else if (!card) {
      const heading = queue.completed ? 'Review complete for today' : 'No prompts due today';
      const message = queue.nextDue ? `Next review ${escape(formatDay(queue.nextDue))}.`
        : 'Missed quiz topics and coding checks appear here when they are due.';
      const previewLink = queue.nextDue && !isPreview
        ? '<a class="button" href="#review/preview=1">Preview upcoming (+2d)</a>'
        : '';
      content = `<section class="panel quiz-results"><h2>${heading}</h2><p>${message}</p>
        <div class="controls"><a class="button primary" href="#">Continue learning</a>${previewLink}</div></section>`;
    } else if (card.kind === 'coding') {
      content = `<article class="panel quiz-question" id="review-card">
        <p class="eyebrow">Day ${card.day} · Coding review <span aria-hidden="true">·</span> ${queue.due.length} remaining</p>
        <h2 tabindex="-1">${escape(card.title)}</h2>
        <p>${escape(card.prompt)}</p>
        <div class="review-io">
          <div><span class="eyebrow">Sample input</span><pre><code>${escape(card.sampleInput)}</code></pre></div>
          <div><span class="eyebrow">Expected output</span><pre><code>${escape(card.expected)}</code></pre></div>
        </div>
        <div class="workspace book-editor">
          <div class="terminal-head"><span>review.py</span><span>Python</span></div>
          <textarea id="review-code" class="editor" rows="6" maxlength="4000" spellcheck="false" autocapitalize="off" autocomplete="off">${escape(card.starter || '')}</textarea>
        </div>
        <details class="hint" id="review-hint"><summary>Show hint</summary><p>${escape(card.hint || '')}</p></details>
        <div class="controls">
          <button class="button" id="review-run" type="button">Run Python</button>
          <button class="button primary" id="review-check" type="button">Check answer</button>
          <button class="button" id="review-skip" type="button">Practice again later</button>
        </div>
        <pre class="output book-output" id="review-output" role="status">Output appears here.</pre>
        <p class="banner" id="review-status" role="status"></p>
      </article>`;
    } else {
      content = `<article class="panel quiz-question" id="review-card">
        <p class="eyebrow">Day ${card.day} <span aria-hidden="true">·</span> ${queue.due.length} remaining today</p>
        <h2 tabindex="-1">${escape(card.title)}</h2>
        <p>${escape(card.prompt)}</p>
        ${card.starter ? `<pre><code>${escape(card.starter)}</code></pre>` : ''}
        <label for="review-answer">Your answer</label>
        <textarea id="review-answer" rows="4" maxlength="2000" spellcheck="false"></textarea>
        <div class="controls"><button class="button primary" id="review-reveal" type="button" aria-controls="review-reference" aria-expanded="false">Show reference</button></div>
        <section id="review-reference" hidden><h3 tabindex="-1">Reference answer</h3>
          <pre><code>${escape(card.expected)}</code></pre>
          <p id="review-assessment">Count it as recalled if your answer and reasoning agree.</p>
          <div class="controls"><button class="button primary" type="button" data-recalled="true">I recalled it</button>
            <button class="button" type="button" data-recalled="false">Practice again</button></div></section>
        <p class="banner" id="review-status" role="status"></p>
      </article>`;
    }
    show(`<section class="quiz-page"><a class="back" href="#">← Lessons</a>
      <header class="quiz-heading"><h1>Quick review</h1>
        <p>Short prompts from missed quiz topics and coding checks. Solve from memory first.</p></header>${content}</section>`);
    if (!card) return;

    const panel = main.querySelector('#review-card');
    const feedback = panel.querySelector('#review-status');

    if (card.kind === 'coding') {
      const editor = panel.querySelector('#review-code');
      const output = panel.querySelector('#review-output');
      const runBtn = panel.querySelector('#review-run');
      const checkBtn = panel.querySelector('#review-check');
      const skipBtn = panel.querySelector('#review-skip');
      let hintUsed = false;
      panel.querySelector('#review-hint')?.addEventListener('toggle', e => {
        if (e.target.open) hintUsed = true;
      });

      const setBusy = value => {
        editor.readOnly = value;
        runBtn.disabled = value;
        checkBtn.disabled = value;
        skipBtn.disabled = value;
      };

      async function run(grade) {
        const code = editor.value;
        if (!code.trim()) {
          output.textContent = 'Write some Python code first.';
          editor.focus();
          return;
        }
        setBusy(true);
        output.dataset.result = '';
        output.textContent = 'Starting Python…';
        try {
          const result = await execute({ code });
          if (!output.isConnected) return;
          if (!result.success) throw new Error(result.error || 'Python could not run this code.');
          const actual = normalize(result.output);
          if (!grade) {
            output.dataset.result = 'ran';
            output.textContent = actual || 'Finished without printed output.';
            return;
          }
          if (actual !== normalize(card.expected)) {
            output.dataset.result = 'fail';
            output.textContent = (actual || '(no output)') + '\n\nExpected ' + card.expected + '. Try again or open the hint.';
            return;
          }
          for (const [i, check] of (card.cases || []).entries()) {
            output.textContent = `Sample passed. Checking case ${i + 2}…`;
            const alt = await execute({ code: codeForCase(code, check) });
            if (!output.isConnected) return;
            if (!alt.success || normalize(alt.output) !== normalize(check.expected)) {
              output.dataset.result = 'fail';
              output.textContent = `Sample passed, but failed: ${check.label}.\n${check.hint || ''}`;
              return;
            }
          }
          output.dataset.result = 'pass';
          output.textContent = actual + '\n\n✓ Passed' + (hintUsed ? ' (with hint).' : ' independently!');
          const remaining = await submit({ id: card.id, recalled: true, hintUsed });
          if (!panel.isConnected) return;
          render(remaining);
          const heading = main.querySelector('.quiz-page h2');
          heading.setAttribute('tabindex', '-1');
          heading.focus();
        } catch (err) {
          output.dataset.result = 'fail';
          output.textContent = err.message;
        } finally {
          if (panel.isConnected) setBusy(false);
        }
      }

      runBtn.addEventListener('click', () => run(false));
      checkBtn.addEventListener('click', () => run(true));
      skipBtn.addEventListener('click', async () => {
        setBusy(true);
        try {
          const remaining = await submit({ id: card.id, recalled: false, hintUsed });
          if (panel.isConnected) render(remaining);
        } catch (err) {
          feedback.textContent = err.message;
          setBusy(false);
        }
      });
      return;
    }

    const answer = panel.querySelector('#review-answer');
    const reveal = panel.querySelector('#review-reveal');
    const reference = panel.querySelector('#review-reference');
    const buttons = [...panel.querySelectorAll('[data-recalled]')];
    reveal.addEventListener('click', () => {
      reference.hidden = false;
      reveal.hidden = true;
      reveal.setAttribute('aria-expanded', 'true');
      answer.readOnly = true;
      if (!answer.value.trim()) {
        buttons[0].hidden = true;
        panel.querySelector('#review-assessment').textContent = 'Mark it for another try tomorrow.';
      }
      reference.querySelector('h3').focus();
    });

    buttons.forEach(button => button.addEventListener('click', async () => {
      buttons.forEach(item => { item.disabled = true; });
      try {
        const remaining = await submit({ id: card.id, recalled: button.dataset.recalled === 'true' });
        if (!panel.isConnected) return;
        render(remaining);
        const heading = main.querySelector('.quiz-page h2');
        heading.setAttribute('tabindex', '-1');
        heading.focus();
      } catch (error) {
        feedback.textContent = error.message;
        buttons.forEach(item => { item.disabled = false; });
      }
    }));
  }
  render(data);
}
