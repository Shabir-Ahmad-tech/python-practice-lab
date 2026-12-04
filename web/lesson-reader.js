import { topicDrills } from './topic-drills.js';

export const reviewIds = ['exercise-1', 'exercise-2', 'project'];
const labels = ['Exercise 1', 'Exercise 2', 'Project'];
const topicUrl = (day, index) => '#day/' + day + '/learn/topic-' + (index + 1);
const practiceUrl = (day, id) => '#day/' + day + '/practice/' + id;
const isLocal = item => item.local || item.kind === 'local' || (item.language && item.language.toLowerCase() !== 'python');
const normalize = value => value.replace(/\r\n/g, '\n').trim();

function read(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}

function write(key, value) {
  try { localStorage.setItem(key, value); } catch {}
}

function inline(value, escape) {
  return String(value).split(/(\x60[^\x60]+\x60)/g).map(part => part.startsWith('\x60') && part.endsWith('\x60')
    ? '<code>' + escape(part.slice(1, -1)) + '</code>' : escape(part)).join('');
}

function pagesFor(day, topics) {
  const pages = topics.flatMap((topic, index) => {
    const url = topicUrl(day.day, index);
    const drill = topicDrills[day.day]?.[index];
    const practice = drill
      ? { ...topic, ...drill, local: false, language: 'Python', code: drill.starter ?? topic.code, output: drill.expected }
      : { local: true, reference: topic.code, language: topic.language,
          prompt: topic.code ? 'Try the example with the tools described on the topic page. Change one part and record the result.'
            : 'Explain this idea in your own words and give an example of where you would use it.',
          hint: topic.check?.[3] || 'Describe your starting point, the step you took, and the result you observed.' };
    return [
      { url, title: topic.title, label: 'Topic ' + (index + 1) + ' of ' + topics.length, topic, activity: topic, reading: true },
      { url: url + '/exercise', title: topic.title, label: 'Topic practice', topic, activity: practice },
    ];
  });
  for (const [index, id] of reviewIds.entries()) {
    const task = day.tasks.find(task => task.id === id);
    if (task) pages.push({ url: practiceUrl(day.day, id), title: task.title, label: labels[index], task,
      activity: { ...task, code: task.starter, output: task.expected } });
  }
  return pages;
}

export function showBook({ main, show, escape, execute, cancel, save, work, username, day, topics, references }, url) {
  const pages = pagesFor(day, topics);
  const index = Math.max(0, pages.findIndex(page => page.url === url));
  const page = pages[index];
  if (!page) return;
  const activity = page.activity;
  const record = page.task ? work[day.day + ':' + page.task.id] || {} : {};
  const draftKey = 'python-practice-lab-book-v1:' + (username || 'guest') + ':' + page.url;
  const starter = activity.code || '';
  const draft = read(draftKey) ?? record.draft ?? (isLocal(activity) ? '' : starter);
  const next = pages[index + 1];
  const previous = pages[index - 1];
  const nextUrl = next?.url || (day.day < 30 ? '#day/' + (day.day + 1) + '/learn' : '#course');
  const nextLabel = next?.label === 'Topic practice' ? 'Practice this topic'
    : next?.reading ? 'Next topic' : next?.label || (day.day < 30 ? 'Next lesson' : 'Course map');
  const choices = page.reading ? activity.check : null;
  const lessonText = page.reading ? activity.text : activity.prompt.split('\n').filter(Boolean);
  const visual = page.reading ? walkThrough(day, page.topic.title) : null;
  const linkTo = (target, label, primary = false) => '<a class="' + (primary ? 'action' : 'button')
    + '" href="' + escape(target) + '">' + escape(label) + '</a>';

  show('<div class="book"><a class="back" href="#course">← Course map</a>'
    + '<header class="book-header"><div><p class="eyebrow">Day ' + String(day.day).padStart(2, '0') + ' · ' + escape(day.title)
    + '</p><h1>' + escape(page.title) + '</h1><p class="book-position">' + escape(page.label) + '</p></div>'
    + '<div class="book-header-actions"><details class="book-contents"><summary>Lesson contents</summary><nav aria-label="Lesson contents"><ol>'
    + pages.filter(item => item.reading || item.task).map(item => '<li><a href="' + escape(item.url) + '"'
      + (item === page || (item.reading && item.topic === page.topic) ? ' aria-current="location"' : '') + '>'
      + escape(item.task ? item.label + ' · ' + item.title : item.title) + '</a></li>').join('')
    + '</ol><a href="#day/' + day.day + '/practice/all">More practice activities →</a></nav></details>'
    + '<button class="button book-jump" type="button" data-book-jump>Go to workspace ↓</button></div></header>'
    + '<progress class="book-progress" value="' + (index + 1) + '" max="' + pages.length + '" aria-label="Position in lesson"></progress>'
    + '<div class="book-spread"><section class="panel book-reading" aria-labelledby="book-reading-title" data-enter>'
    + '<h2 id="book-reading-title">' + (page.reading ? 'Learn' : 'Your task') + '</h2><div class="chapter-text">'
    + lessonText.map(text => '<p>' + inline(text, escape) + '</p>').join('') + '</div>'
    + (visual ? visualMarkup(visual[0], visual[1].length, escape) : '')
    + (choices ? checkpointMarkup(choices, escape) : '')
    + details('Show hint', activity.hint, escape)
    + details('How to verify', activity.verify, escape)
    + (activity.input ? details('Example input', activity.input, escape, true) : '')
    + (page.reading ? '<details class="book-references"><summary>Further reading</summary><ul><li><a href="' + escape(day.source)
      + '" target="_blank" rel="noopener noreferrer">Original lesson ↗</a></li>' + references.map(([id, name]) =>
        '<li><a href="#sheets/' + escape(id) + '">' + escape(name) + ' cheat sheet</a></li>').join('') + '</ul></details>' : '')
    + '</section><section class="panel book-workbench" id="book-workspace" aria-labelledby="book-workspace-title" tabindex="-1">'
    + workspaceMarkup(activity, page.reading, draft, record.status || read(draftKey + ':done'), escape)
    + '</section></div><nav class="day-nav book-navigation" aria-label="Lesson page navigation"><span>'
    + (previous ? linkTo(previous.url, '← Previous') : day.day > 1 ? linkTo('#day/' + (day.day - 1) + '/learn', '← Previous lesson') : '')
    + '</span>' + linkTo(nextUrl, nextLabel + ' →', true) + '</nav></div>');
  const body = main.querySelector('.book');
  const workspace = body.querySelector('#book-workspace');
  body.querySelector('[data-book-jump]').addEventListener('click', () => {
    workspace.focus({ preventScroll: true });
    workspace.scrollIntoView({ block: 'start' });
  });
  bindWorkspace({ workspace, activity, starter, draftKey, execute, cancel,
    save: page.task ? fields => save(day, page.task, fields) : null });
  if (choices) bindCheckpoint(body, choices);
  if (visual) return bindVisual(body, visual[1]);
}

function details(label, value, escape, pre = false) {
  if (value === undefined || value === null || value === '') return '';
  return '<details class="hint"><summary>' + label + '</summary>' + (pre
    ? '<pre class="book-static">' + escape(value) + '</pre>' : '<p>' + inline(value, escape) + '</p>') + '</details>';
}

function workspaceMarkup(activity, reading, draft, completed, escape) {
  const local = isLocal(activity);
  const code = activity.reference ?? (local ? activity.code : null);
  const expected = activity.output === undefined ? '' : details('Expected output', activity.output || '(no printed output)', escape, true);
  const heading = '<h2 id="book-workspace-title">' + (local ? (reading ? 'Example workspace' : 'Verification workspace') : 'Python workspace') + '</h2>';
  const reference = code ? '<div class="terminal book-reference"><div class="terminal-head"><span>'
    + escape(activity.language || 'Python') + '</span></div><pre>' + escape(code) + '</pre></div>' : '';
  if (local && reading && code) return heading + '<p>Use the local tools described in the lesson for this example.</p>' + reference + expected;
  const editor = '<label class="book-editor-label" for="book-editor">' + (local ? 'Your result and verification notes' : 'Editable code') + '</label>'
    + '<textarea id="book-editor" class="' + (local ? 'notes' : 'editor') + '" spellcheck="false" autocapitalize="off"'
    + ' maxlength="' + (local ? '4000' : '22000') + '">' + escape(draft) + '</textarea>';
  const output = '<pre class="output book-output" id="book-output" role="status">'
    + (completed ? 'Previously completed.' : local ? 'Your notes can be saved here.' : 'Output appears here.') + '</pre>';
  if (local) return heading + reference + editor + '<div class="controls"><button id="book-save" class="button">Save notes</button>'
    + '<button id="book-check" class="button primary">Record completion</button></div>' + output;
  const files = Object.entries(activity.files || {});
  return heading + '<div class="workspace book-editor"><div class="terminal-head"><span>solution.py</span><span>Python</span></div>'
    + editor + '</div>' + (files.length ? '<details class="hint"><summary>Starter files</summary>' + files.map(([name, value]) =>
      '<strong>' + escape(name) + '</strong><pre class="book-static">' + escape(value) + '</pre>').join('') + '</details>' : '')
    + '<div class="controls"><button id="book-run" class="button' + (reading ? ' primary' : '') + '">Run Python</button>'
    + (reading || activity.output === undefined ? '' : '<button id="book-check" class="button primary">Check answer</button>')
    + '<button id="book-stop" class="button" hidden>Stop</button><button id="book-reset" class="button">Reset</button></div>' + output + expected;
}

function bindWorkspace({ workspace, activity, starter, draftKey, execute, cancel, save }) {
  const editor = workspace.querySelector('#book-editor');
  if (!editor) return;
  const output = workspace.querySelector('#book-output');
  const stop = workspace.querySelector('#book-stop');
  const buttons = [...workspace.querySelectorAll('button:not(#book-stop)')];

  function busy(value) {
    editor.readOnly = value;
    buttons.forEach(button => { button.disabled = value; });
  }

  editor.addEventListener('input', () => write(draftKey, editor.value));
  workspace.querySelector('#book-reset')?.addEventListener('click', () => {
    editor.value = starter;
    write(draftKey, starter);
    output.dataset.result = '';
    output.textContent = 'Output appears here.';
    editor.focus();
  });
  stop?.addEventListener('click', () => cancel('Run stopped.'));

  async function saveNotes(done) {
    const draft = editor.value.trim();
    if (done && !draft) {
      output.textContent = 'Add verification notes first.';
      editor.focus();
      return;
    }
    busy(true);
    try {
      write(draftKey, draft);
      if (save) await save(done ? { draft, status: 'recorded' } : { draft });
      if (done) write(draftKey + ':done', 'true');
      output.dataset.result = done ? 'pass' : '';
      output.textContent = done ? 'Completion recorded.' : 'Notes saved.';
    } catch (error) { output.textContent = error.message; }
    finally { busy(false); }
  }

  async function run(grade) {
    const code = editor.value;
    if (!code.trim()) {
      output.textContent = 'Write some Python code first.';
      editor.focus();
      return;
    }
    busy(true);
    stop.hidden = false;
    output.dataset.result = '';
    output.textContent = 'Starting Python…';
    try {
      const result = await execute({ code, input: activity.input, files: activity.files, packages: activity.packages });
      if (!output.isConnected) return;
      if (result.startup) throw new Error('Python could not load. Check your connection and try again.');
      const actual = normalize(result.output);
      if (!result.success) throw new Error([actual, result.error].filter(Boolean).join('\n') || 'Python could not run this code.');
      if (!grade) {
        output.textContent = actual || 'Finished without printed output.';
        return;
      }
      const correct = actual === normalize(activity.output);
      if (correct && save) await save({ draft: code, status: 'passed' });
      if (correct) write(draftKey + ':done', 'true');
      output.dataset.result = correct ? 'pass' : 'fail';
      output.textContent = (actual || '(no output)') + (correct ? '\n\n✓ Answer passed.'
        : '\n\nTry again. Compare your output with the expected output or open the hint.');
    } catch (error) {
      output.dataset.result = 'fail';
      output.textContent = error.message;
    } finally { busy(false); stop.hidden = true; }
  }

  workspace.querySelector('#book-run')?.addEventListener('click', () => run(false));
  workspace.querySelector('#book-check')?.addEventListener('click', () => isLocal(activity) ? saveNotes(true) : run(true));
  workspace.querySelector('#book-save')?.addEventListener('click', () => saveNotes(false));
}

function checkpointMarkup([question, options], escape) {
  return '<fieldset class="chapter-check"><legend>Quick check</legend><p>' + inline(question, escape)
    + '</p><div class="chapter-answers">' + options.map((option, index) =>
      '<button type="button" data-answer="' + index + '" aria-pressed="false">' + inline(option, escape) + '</button>').join('')
    + '</div><p class="chapter-feedback" role="status"></p></fieldset>';
}

function bindCheckpoint(body, check) {
  const options = [...body.querySelectorAll('[data-answer]')];
  for (const button of options) button.addEventListener('click', () => {
    const correct = Number(button.dataset.answer) === check[2];
    for (const option of options) {
      option.setAttribute('aria-pressed', String(option === button));
      delete option.dataset.answerResult;
    }
    button.dataset.answerResult = correct ? 'correct' : 'retry';
    body.querySelector('.chapter-feedback').textContent = correct ? 'Correct. ' + check[3] : 'Try again. Review the example.';
  });
}

function walkThrough(day, title) {
  if (day.day === 10 && /while/i.test(title)) return ['Follow a countdown',
    [['count = 3', '3'], ['count -= 1', '2'], ['count -= 1', '1'], ['count -= 1', '0'], ['count > 0', 'False · stop']]];
  if (day.day === 4 && /slic/i.test(title)) return ['Walk through a slice',
    [['word = "python"', 'p · y · t · h · o · n'], ['start = 1', 'Start at y'], ['stop = 4', 'Stop before o'], ['word[1:4]', 'yth']]];
  if (day.day === 9 && /^if\b/i.test(title)) return ['Follow a branch',
    [['score = 72', 'Set the score'], ['score >= 60', 'True'], ['print("pass")', 'pass']]];
  if (day.trace && /for with|append|defining/i.test(title)) return [day.traceTitle, day.trace];
  const demos = {
    7: ['shared|operations', 'Compare two sets', [['A = {1, 2}', 'Left set'], ['B = {2, 3}', 'Right set'], ['A & B', '{2}'], ['A | B', '{1, 2, 3}']]],
    8: ['keys|access', 'Follow a dictionary lookup', [['scores = {"Mina": 8}', 'Key → value'], ['scores["Mina"]', '8'], ['scores.get("Jin", 0)', '0 · default']]],
    13: ['filter', 'Filter a list', [['[2, 5, 8]', 'Start with three values'], ['2 > 4', 'Skip 2'], ['5 > 4', 'Keep 5'], ['8 > 4', 'Keep 8'], ['[n for n in values if n > 4]', '[5, 8]']]],
    16: ['format', 'From text to a date and back', [['"2027-03-04"', 'Input text'], ['strptime(…, "%Y-%m-%d")', 'A datetime object'], ['strftime("%d/%m")', '"04/03"']]],
    17: ['handle exceptions', 'Follow the exception path', [['int("12")', 'Returns 12'], ['int("oops")', 'Raises ValueError'], ['except ValueError:', 'Runs the recovery block']]],
    19: ['JSON', 'Trace JSON conversion', [['\'{"ready": true}\'', 'JSON text'], ['json.loads(text)', 'Python dictionary'], ['data["ready"]', 'True']]],
    21: ['change state', 'Follow an object’s state', [['counter = Counter()', 'Count starts at 0'], ['counter.add()', 'Count becomes 1'], ['counter.add()', 'Count becomes 2']]],
    24: ['along an axis', 'Sum a matrix', [['[[1, 2], [3, 4]]', 'Two rows'], ['grid.sum(axis=0)', '[4, 6] · column totals'], ['grid.sum(axis=1)', '[3, 7] · row totals']]],
    25: ['filter, sort', 'Filter and sort rows', [['cups = [4, 2, 5]', 'Three rows'], ['cups >= 4', 'Keep 4 and 5'], ['sort_values(ascending=False)', '5, 4']]],
    28: ['request and response', 'Follow a request', [['GET /sales', 'Client asks for sales'], ['200 OK', 'Server accepts the request'], ['{"rows": 3}', 'Client receives JSON']]],
  };
  const demo = demos[day.day];
  return demo && new RegExp(demo[0], 'i').test(title) ? [demo[1], demo[2]] : null;
}

function visualMarkup(title, count, escape) {
  return '<section class="book-visual"><h3>' + escape(title) + '</h3>'
    + '<div class="book-visual-state" role="status"><code></code><strong></strong></div>'
    + '<div class="controls"><button class="button" data-visual-prev>Previous step</button>'
    + '<button class="button" data-visual-next>Next step</button><button class="button" data-visual-play>Play</button></div>'
    + '<progress aria-label="Walkthrough progress" max="' + count + '"></progress></section>';
}

function bindVisual(body, frames) {
  const visual = body.querySelector('.book-visual');
  const state = visual.querySelector('.book-visual-state');
  const previous = visual.querySelector('[data-visual-prev]');
  const next = visual.querySelector('[data-visual-next]');
  const play = visual.querySelector('[data-visual-play]');
  let index = 0;
  let timer;
  function draw() {
    [state.querySelector('code').textContent, state.querySelector('strong').textContent] = frames[index];
    previous.disabled = index === 0;
    next.disabled = index === frames.length - 1;
    play.textContent = timer ? 'Pause' : 'Play';
    visual.querySelector('progress').value = index + 1;
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      state.getAnimations().forEach(animation => animation.cancel());
      state.animate([{ opacity: .55, transform: 'translateY(4px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 220 });
    }
  }
  function pause() { clearInterval(timer); timer = null; }
  previous.addEventListener('click', () => { pause(); index--; draw(); });
  next.addEventListener('click', () => { pause(); index++; draw(); });
  play.addEventListener('click', () => {
    if (timer) pause();
    else {
      if (index === frames.length - 1) index = 0;
      timer = setInterval(() => {
        index++;
        if (index === frames.length - 1) pause();
        draw();
      }, 950);
    }
    draw();
  });
  draw();
  return pause;
}
