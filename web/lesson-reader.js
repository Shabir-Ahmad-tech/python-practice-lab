import { createTracer } from './tracer.js';
import { icon } from './icons.js';

export const reviewIds = ['exercise-1', 'exercise-2', 'project'];
const labels = ['Exercise 1', 'Exercise 2', 'Project'];
const topicUrl = (day, index) => '#day/' + day + '/learn/topic-' + (index + 1);
const practiceUrl = (day, id) => '#day/' + day + '/practice/' + id;
const projectCheckpoints = { 11: 1, 19: 2, 20: 3, 29: 4 };
const isLocal = item => item.local || item.kind === 'local' || (item.language && item.language.toLowerCase() !== 'python');
const normalize = value => value.replace(/\r\n/g, '\n').trim();

export function assessmentLabel(record) {
  if (!record?.status) return 'Not checked yet.';
  const a = record.assessment;
  if (!a) return 'Previously completed · assessment details unavailable.';
  if (a.kind === 'local') return 'Local work recorded by you.';
  const result = a.kind === 'tests' ? `${a.checks} checks passed in this browser` : 'Sample output matched';
  return result + (a.hintUsed ? ' · with hints.' : ' · no hints opened in that attempt.');
}

function read(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}

function write(key, value) {
  try { localStorage.setItem(key, value); } catch {}
}

function remove(key) {
  try { localStorage.removeItem(key); } catch {}
}

function draftSnapshot(key, base) {
  const legacy = read(key);
  const local = read(key + ':draft');
  let snapshot = null;
  try { snapshot = JSON.parse(local); } catch {}
  if (typeof snapshot?.draft !== 'string') snapshot = legacy === null ? null : { draft: legacy, base: null };
  const dirty = snapshot && snapshot.draft !== base;
  const current = dirty && snapshot.base === base ? snapshot.draft : null;
  const conflict = dirty && snapshot.base !== base ? snapshot.draft : read(key + ':recovery');
  return { draft: current ?? base, conflict: conflict === base ? null : conflict };
}

export function codeForCase(code, check) {
  if (!check) return code;
  const assignmentCode = Object.entries(check.assignments || {}).map(([name, expression]) => `${name} = ${expression}`).join('\n');
  return `import ast
import contextlib
import io

exercise = ast.parse(${JSON.stringify(code)}, filename="solution.py")
replacements = {entry.targets[0].id: entry.value for entry in ast.parse(${JSON.stringify(assignmentCode)}).body}

def initial_assignment(entry, name):
    if isinstance(entry, ast.AnnAssign) and entry.value is not None:
        target = entry.target
    elif isinstance(entry, ast.Assign) and len(entry.targets) == 1:
        target = entry.targets[0]
    else:
        return False
    if not isinstance(target, ast.Name) or target.id != name:
        return False
    return not any(isinstance(node, ast.Name) and node.id == name for node in ast.walk(entry.value))

for name, value in replacements.items():
    entry = next((node for node in exercise.body if initial_assignment(node, name)), None)
    if entry is None:
        # Support the introductory tuple-unpacking starter without requiring
        # learners to rewrite a correct assignment into a particular shape.
        unpacked = [(node, i) for node in ast.walk(exercise)
                    if isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], (ast.Tuple, ast.List))
                    and isinstance(node.value, (ast.Tuple, ast.List))
                    for i, target in enumerate(node.targets[0].elts)
                    if isinstance(target, ast.Name) and target.id == name]
        if len(unpacked) == 1:
            node, i = unpacked[0]
            node.value.elts[i] = ast.copy_location(value, node.value.elts[i])
            continue
        candidates = [node for node in ast.walk(exercise) if initial_assignment(node, name)]
        if len(candidates) != 1:
            raise ValueError(f"Keep one starter assignment for {name} before using it.")
        entry = candidates[0]
    entry.value = ast.copy_location(value, entry.value)

scope = {"__name__": "__main__"}
solution = compile(ast.fix_missing_locations(exercise), "solution.py", "exec")
calls = ${JSON.stringify(check.call || '')}
if calls:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(solution, scope)
    exec(calls, scope)
else:
    exec(solution, scope)`;
}

function inline(value, escape) {
  return String(value).split(/(\x60[^\x60]+\x60)/g).map(part => part.startsWith('\x60') && part.endsWith('\x60')
    ? '<code>' + escape(part.slice(1, -1)) + '</code>' : escape(part)).join('');
}

function topicPracticeFor(topic) {
  const drill = topic.practice;
  if (drill) {
    return { ...topic, ...drill, local: false, language: 'Python', code: drill.starter ?? topic.code,
      output: drill.expected, variation: undefined };
  }
  if (topic.variation && topic.code && !isLocal(topic)) {
    return { ...topic, prompt: topic.variation, variation: undefined, output: undefined };
  }
  return { local: true, reference: topic.code, language: topic.language,
    prompt: topic.variation ?? (topic.code ? 'Try the example with the tools described on the topic page. Change one part and record the result.'
      : 'Explain this idea in your own words and give an example of where you would use it.'),
    hint: topic.check?.[3] || 'Describe your starting point, the step you took, and the result you observed.' };
}

function pagesFor(day, topics, worked, finalDay) {
  const chunkSize = 2;
  const totalChunks = Math.max(1, Math.ceil(topics.length / chunkSize));
  const pages = [];
  for (let start = 0; start < topics.length; start += chunkSize) {
    const chunkTopics = topics.slice(start, start + chunkSize);
    const chunkIndex = Math.floor(start / chunkSize);
    const first = chunkTopics[0];
    pages.push({
      url: topicUrl(day.day, start),
      title: first.title,
      label: totalChunks > 1 ? `Part ${chunkIndex + 1} of ${totalChunks} · Lesson flow` : 'Lesson flow',
      topic: first,
      activity: first,
      reading: true,
      flowTopics: chunkTopics,
      flowOffset: start,
    });
  }
  for (const [index, topic] of worked.entries()) {
    pages.push({ url: '#day/' + day.day + '/learn/worked-' + (index + 1),
      title: topic.title, label: 'Worked example ' + (index + 1),
      topic, activity: topic, reading: true, worked: true });
  }
  const debugTask = day.tasks.find(task => task.id === 'debug');
  if (debugTask) {
    pages.push({ url: practiceUrl(day.day, 'debug'), title: debugTask.title, label: 'Fix the bug', task: debugTask,
      activity: { ...debugTask, code: debugTask.starter, output: debugTask.expected } });
  }
  for (const [index, id] of reviewIds.entries()) {
    const task = day.tasks.find(task => task.id === id);
    if (task) pages.push({ url: practiceUrl(day.day, id), title: task.title, label: id === 'project' && day.day === finalDay ? 'Final project' : labels[index], task,
      activity: { ...task, code: task.starter, output: task.expected } });
  }
  return pages;
}

export function showBook({ main, show, escape, execute, cancel, save, queueReview, onCelebrate, xp = 0, work, username, day, topics, worked = [], trace, nextDay, finalDay }, url) {
  const pages = pagesFor(day, topics, worked, finalDay);
  const exerciseMatch = /^#day\/\d+\/learn\/topic-(\d+)\/exercise$/.exec(url);
  let index = pages.findIndex(page => page.url === url);
  let page;
  if (exerciseMatch) {
    const topicIdx = Math.max(0, Math.min(topics.length - 1, Number(exerciseMatch[1]) - 1));
    const topic = topics[topicIdx];
    const chunkStart = Math.floor(topicIdx / 2) * 2;
    index = Math.max(0, pages.findIndex(p => p.flowOffset === chunkStart));
    page = { url, title: topic.title, label: 'Topic practice', topic, activity: topicPracticeFor(topic) };
  } else {
    if (index === -1) {
      const topicMatch = /^#day\/\d+\/learn\/topic-(\d+)$/.exec(url);
      if (topicMatch) {
        const topicIdx = Math.max(0, Math.min(topics.length - 1, Number(topicMatch[1]) - 1));
        const chunkStart = Math.floor(topicIdx / 2) * 2;
        index = Math.max(0, pages.findIndex(p => p.flowOffset === chunkStart));
      } else {
        index = 0;
      }
    }
    page = pages[index];
  }
  if (!page) return;
  const original = page.activity;
  const browserExample = page.reading ? original.browserExample : null;
  const localReference = browserExample && isLocal(original) ? original : null;
  const activity = browserExample ? { ...original, ...browserExample, language: 'Python', local: false,
    output: browserExample.output, variation: localReference ? undefined : original.variation } : original;
  const record = page.task ? work[day.day + ':' + page.task.id] || {} : {};
  const draftKey = 'python-practice-lab-book-v1:' + (username || 'guest') + ':' + page.url;
  const starter = isLocal(activity) ? '' : activity.code || '';
  const base = record.draft ?? null;
  const snapshot = page.task ? draftSnapshot(draftKey, base) : { draft: read(draftKey), conflict: null };
  const draft = snapshot.draft ?? starter;
  const next = pages[index + 1];
  const previous = pages[index - 1];
  const quizUrl = '#day/' + day.day + '/quiz';
  const beforeReviews = !page.task && next?.task?.id === 'exercise-1';
  const nextUrl = beforeReviews ? quizUrl : next?.url || (nextDay ? '#day/' + nextDay + '/learn' : '#course');
  const nextLabel = beforeReviews ? 'Take the lesson quiz' : next?.label === 'Topic practice' ? 'Practice this topic'
    : next?.flowTopics ? 'Next part'
    : next?.worked ? next.label : next?.reading ? 'Next topic'
      : next?.label || (nextDay ? 'Next lesson' : 'Course map');
  const choices = page.reading ? activity.check : null;
  const lessonText = page.reading ? activity.text : activity.prompt.split('\n').filter(Boolean);
  const visual = page.reading && !page.worked ? page.topic.trace || (index === 0 ? trace : null) : null;
  const opensExample = page.reading && activity.code && !isLocal(activity);
  const firstExample = index === 0 && opensExample;
  const flowTopics = page.flowTopics || [];
  const flowMode = Boolean(page.reading && flowTopics.length);
  const flowOffset = page.flowOffset ?? 0;
  const projectCheckpoint = index === 0 && projectCheckpoints[day.day];
  const linkTo = (target, label, primary = false) => '<a class="' + (primary ? 'action' : 'button')
    + '" href="' + escape(target) + '">' + escape(label) + '</a>';

  const flowSections = flowMode ? flowTopics.map((topic, idx) => {
    const globalIdx = flowOffset + idx;
    const snippet = topic.browserExample || (!isLocal(topic) && topic.code ? topic : null);
    return '<section class="flow-section">'
      + '<h3><span class="flow-num">' + (globalIdx + 1) + '</span>' + escape(topic.title) + '</h3>'
      + '<div class="chapter-text">' + topic.text.map(text => '<p>' + inline(text, escape) + '</p>').join('') + '</div>'
      + (snippet ? '<div class="flow-actions"><button type="button" class="button" data-load-snippet="' + globalIdx + '">▶ Try in editor</button>'
        + (globalIdx === 0 ? '<a class="button" href="' + escape(topicUrl(day.day, 0) + '/exercise') + '">Practice this topic</a>' : '')
        + '</div>' : '')
      + (topic.check ? checkpointMarkup(topic.check, escape) : '')
      + '</section>';
  }).join('') : '';

  const reading = '<section class="panel book-reading" aria-labelledby="book-reading-title" data-enter>'
    + '<h2 id="book-reading-title">' + (flowMode ? 'Lesson flow' : page.reading ? 'Learn' : 'Your task') + '</h2>'
    + (flowMode
      ? '<p class="flow-lead">Read straight through at your own pace and click <strong>▶ Try in editor</strong> on any section to run and tweak the code on the right.</p>' + flowSections
      : '<div class="chapter-text">' + lessonText.map(text => '<p>' + inline(text, escape) + '</p>').join('') + '</div>')
    + (visual ? visualMarkup(visual[0], visual[1].length, escape) : '')
    + (!flowMode && choices ? checkpointMarkup(choices, escape) : '')
    + (activity.variation ? '<section class="book-variation"><h3>Try a variation</h3><p>'
      + inline(activity.variation, escape) + '</p></section>' : '')
    + (Array.isArray(activity.hints) ? hintsMarkup(activity.hints, escape) : details('Show hint', activity.hint, escape))
    + details('How to verify', activity.verify, escape)
    + (activity.input ? details('Example input', activity.input, escape, true) : '')
    + (projectCheckpoint ? '<p><a href="#build/' + projectCheckpoint + '">Try the course project →</a></p>' : '')
    + (index === 0 && day.tasks.some(task => task.id === 'debug')
      ? '<p class="book-pilot-link"><a class="action" href="' + practiceUrl(day.day, 'debug') + '">Ready? Fix the bug challenge →</a></p>' : '')
    + (page.reading ? '<details class="book-references"><summary>Further reading</summary><ul>'
      + (day.documentation ? '<li><a href="' + escape(day.documentation) + '" target="_blank" rel="noopener noreferrer">FastAPI tutorial ↗</a></li>' : '')
      + '<li><a href="' + escape(day.source)
      + '" target="_blank" rel="noopener noreferrer">' + (day.topics ? 'Documentation' : 'Original lesson') + ' ↗</a></li></ul></details>' : '')
    + '</section>';
  const workbench = '<section class="panel book-workbench" id="book-workspace" aria-labelledby="book-workspace-title" tabindex="-1">'
    + workspaceMarkup({ activity, reading: page.reading, draft, base, localReference, canSave: Boolean(page.task),
      completed: record.status || (!page.task && read(draftKey + ':done')), assessment: page.task ? assessmentLabel(record) : '', conflict: snapshot.conflict,
      signedIn: Boolean(username), escape })
    + '</section>';
  show('<div class="book"><a class="back" href="#course">← Course map</a>'
    + '<header class="book-header"><div><p class="eyebrow">Day ' + String(day.day).padStart(2, '0') + ' · ' + escape(day.title)
    + '</p><h1>' + escape(page.title) + '</h1><p class="book-position">' + escape(page.label) + '</p></div>'
    + '<div class="book-header-actions"><span class="hud-pill book-xp-pill">' + icon('progress') + ' ' + xp + ' XP</span>'
    + (page.reading ? '<a class="button" href="' + practiceUrl(day.day, day.tasks.some(t => t.id === 'debug') ? 'debug' : 'exercise-1') + '">' + icon('code') + ' Jump to challenge</a>' : '')
    + '<details class="book-contents"><summary>Lesson contents</summary><nav aria-label="Lesson contents"><ol>'
    + pages.filter(item => item.reading || item.task).map(item => (item.task?.id === 'exercise-1'
      ? '<li><a href="' + quizUrl + '">Lesson quiz</a></li>' : '') + '<li><a href="' + escape(item.url) + '"'
      + (item === page || (item.reading && item.topic === page.topic) ? ' aria-current="location"' : '') + '>'
      + escape(item.task || item.worked ? item.label + ' · ' + item.title : item.title) + '</a></li>').join('')
    + '</ol><a href="#day/' + day.day + '/practice/all">More practice activities →</a></nav></details>'
    + (firstExample ? '' : '<button class="button book-jump" type="button" data-book-jump>'
      + (opensExample ? 'Open example' : 'Go to workspace') + ' ↓</button>') + '</div></header>'
    + '<progress class="book-progress" value="' + (index + 1) + '" max="' + pages.length + '" aria-label="Position in lesson"></progress>'
    + '<div class="book-spread">' + (firstExample ? workbench + reading : reading + workbench)
    + '</div><nav class="day-nav book-navigation" aria-label="Lesson page navigation"><span>'
    + (page.task?.id === 'exercise-1' ? linkTo(quizUrl, '← Lesson quiz') : previous ? linkTo(previous.url, '← Previous')
      : day.day > 1 ? linkTo('#day/' + (day.day - 1) + '/learn', '← Previous lesson') : '')
    + '</span>' + linkTo(nextUrl, nextLabel + ' →', true) + '</nav></div>');
  const body = main.querySelector('.book');
  const workspace = body.querySelector('#book-workspace');
  body.querySelector('[data-book-jump]')?.addEventListener('click', () => {
    workspace.focus({ preventScroll: true });
    workspace.scrollIntoView({ block: 'start' });
  });
  const stopTracer = bindWorkspace({ workspace, activity, starter, draftKey, snapshot, base, signedIn: Boolean(username), execute, cancel,
    save: page.task ? fields => save(day, page.task, fields) : null,
    onReviewTrigger: page.task ? info => queueReview?.({ day: day.day, taskId: page.task.id, ...info }) : null,
    onCelebrate,
    body });
  if (choices) bindCheckpoint(body, choices, onCelebrate);
  if (flowMode) {
    const checkedTopics = flowTopics.filter(t => t.check);
    body.querySelectorAll('.flow-section .chapter-check').forEach((fieldset, idx) => {
      if (checkedTopics[idx]?.check) bindCheckpoint(fieldset, checkedTopics[idx].check, onCelebrate);
    });
    const editorEl = workspace.querySelector('#book-editor');
    const outputEl = workspace.querySelector('#book-output');
    body.querySelectorAll('[data-load-snippet]').forEach(btn => {
      btn.addEventListener('click', () => {
        const topic = topics[Number(btn.dataset.loadSnippet)];
        const snippet = topic?.browserExample || topic;
        if (editorEl && snippet?.code) {
          editorEl.value = snippet.code;
          editorEl.dispatchEvent(new Event('input', { bubbles: true }));
          if (outputEl) {
            outputEl.dataset.result = '';
            outputEl.textContent = 'Snippet loaded! Click Run example to see it work.';
          }
          editorEl.focus();
        }
      });
    });
  }
  const stopVisual = visual ? bindVisual(body, visual[1]) : null;
  if (stopTracer || stopVisual) return () => { stopTracer?.(); stopVisual?.(); };
}

function hintsMarkup(hints, escape) {
  if (!hints?.length) return '';
  return '<div class="book-hints" data-hints>'
    + hints.map((hint, index) => '<details class="hint" data-hint-step="' + index + '"' + (index > 0 ? ' hidden' : '') + '>'
      + '<summary>Hint ' + (index + 1) + '</summary><p>' + inline(hint, escape) + '</p></details>').join('')
    + '</div>';
}

function details(label, value, escape, pre = false) {
  if (value === undefined || value === null || value === '') return '';
  return '<details class="hint"><summary>' + label + '</summary>' + (pre
    ? '<pre class="book-static">' + escape(value) + '</pre>' : '<p>' + inline(value, escape) + '</p>') + '</details>';
}

function workspaceMarkup({ activity, reading, draft, base, localReference, canSave, completed, assessment, conflict, signedIn, escape }) {
  const local = isLocal(activity);
  const code = activity.reference ?? (local ? activity.code : null);
  const expected = activity.output === undefined ? '' : details('Expected output', activity.output || '(no printed output)', escape, true);
  const heading = '<h2 id="book-workspace-title">' + (reading ? (local ? 'Local example' : 'Python example')
    : local ? 'Verification workspace' : 'Python workspace') + '</h2>';
  const reference = code ? '<div class="terminal book-reference"><div class="terminal-head"><span>'
    + escape(activity.language || 'Python') + '</span></div><pre>' + escape(code) + '</pre></div>' : '';
  if (local && reading && code) return heading + '<p>Use the local tools described in the lesson for this example.</p>' + reference + expected;
  const recovery = conflict === null ? '' : '<div class="book-draft-recovery" id="book-draft-recovery">'
    + '<p>' + (draft === base ? (signedIn ? 'Your account draft is shown. ' : 'Your saved draft is shown. ') : '')
    + 'An earlier draft is available on this device.</p><button type="button" class="button" id="book-restore">Load device draft</button></div>';
  const editor = '<label class="book-editor-label" for="book-editor">' + (local ? 'Your result and verification notes' : 'Editable code') + '</label>'
    + '<textarea id="book-editor" class="' + (local ? 'notes' : 'editor') + '" spellcheck="false" autocapitalize="off"'
    + ' autocomplete="off" wrap="off" maxlength="' + (local ? '4000' : '22000') + '">' + escape(draft) + '</textarea>';
  const output = (local ? '' : '<h3 class="book-output-label" id="book-output-label">Output</h3>')
    + '<pre class="output book-output" id="book-output" role="status"' + (local ? '' : ' aria-labelledby="book-output-label"') + '>'
    + escape(assessment || (completed ? 'Previously completed.' : local ? 'Your notes can be saved here.' : 'Output appears here.')) + '</pre>';
  if (local) return heading + recovery + reference + editor + '<div class="controls"><button id="book-save" class="button">' + (canSave ? 'Save draft' : 'Save notes') + '</button>'
    + '<button id="book-check" class="button primary">Record completion</button></div>' + output;
  const files = Object.entries(activity.files || {});
  const plot = activity.packages?.includes('matplotlib')
    ? '<img id="book-plot" class="book-plot" alt="Chart generated by your Python code" hidden>' : '';
  const controls = '<div class="controls book-run-controls"><button id="book-run" class="button' + (reading ? ' primary' : '') + '">'
    + (reading ? 'Run example' : 'Run Python') + '</button>'
    + (reading || activity.output === undefined ? '' : '<button id="book-check" class="button primary">Check answer</button>')
    + (canSave ? '<button id="book-save" class="button">Save draft</button>' : '')
    + '<button id="book-stop" class="button" hidden>Stop</button><button id="book-reset" class="button">Reset</button></div>';
  const intro = reading ? '<p class="book-workspace-instruction">' + escape(activity.intro || 'Run the example, then change the code and run it again.') + '</p>'
    : activity.cases ? '<p class="book-workspace-instruction">' + (activity.cases.some(check => check.assignments)
      ? 'Keep the starter assignment for each input variable, either at the top of the script or inside your main function. Check answer runs the sample and tries different values.'
      : 'Check answer runs the sample and calls your function with different arguments.') + '</p>' : '';
  const localSetup = localReference ? '<details class="hint"><summary>Run locally</summary><p>Follow the local setup instructions in this topic.</p>'
    + '<pre class="book-static" aria-label="' + escape(localReference.language || 'Python') + ' example">' + escape(localReference.code) + '</pre>'
    + (localReference.variation ? '<p>' + inline(localReference.variation, escape) + '</p>' : '')
    + details('Expected local output', localReference.output, escape, true) + '</details>' : '';
  const bugPicker = activity.bugInputs?.length
    ? '<div class="bug-picker" role="group" aria-label="Pick an input to test"><span class="eyebrow">1. Pick an input that exposes the bug</span><div class="bug-picker-row">'
      + activity.bugInputs.map((item, i) => '<button type="button" class="button" data-bug-input="' + i + '" aria-pressed="false">' + escape(item.label) + '</button>').join('')
      + '</div><p class="bug-picker-note" id="bug-picker-note" role="status"></p></div>'
    : '';
  const tracerBox = activity.interactiveTrace ? '<div id="book-tracer"></div>' : '';
  return heading + intro + recovery + bugPicker + (reading ? controls : '')
    + '<div class="workspace book-editor' + (reading ? ' book-example-editor' : '') + '"><div class="terminal-head"><span>solution.py</span><span>Python</span></div>'
    + editor + '</div>' + tracerBox + (files.length ? '<details class="hint"><summary>Starter files</summary>' + files.map(([name, value]) =>
      '<strong>' + escape(name) + '</strong><pre class="book-static">' + escape(value) + '</pre>').join('') + '</details>' : '')
    + (reading ? '' : controls) + output + plot + expected + localSetup;
}

function bindWorkspace({ workspace, activity, starter, draftKey, snapshot, base, signedIn, execute, cancel, save, onReviewTrigger, onCelebrate, body }) {
  const editor = workspace.querySelector('#book-editor');
  if (!editor) return null;
  const output = workspace.querySelector('#book-output');
  const plot = workspace.querySelector('#book-plot');
  const stop = workspace.querySelector('#book-stop');
  const buttons = [...workspace.querySelectorAll('button:not(#book-stop)')];
  const tracerMount = workspace.querySelector('#book-tracer');
  const stopTracer = tracerMount
    ? createTracer({ container: tracerMount, editor, execute, getInput: () => activity.input })
    : null;

  let hintUsed = false;
  const hintSteps = [...(body?.querySelectorAll('[data-hint-step]') || [])];
  hintSteps.forEach((el, index) => {
    el.addEventListener('toggle', () => {
      if (el.open) {
        hintUsed = true;
        if (hintSteps[index + 1]) hintSteps[index + 1].hidden = false;
      }
    });
  });
  body?.querySelectorAll('details.hint:not([data-hint-step])').forEach(el => {
    el.addEventListener('toggle', () => { if (el.open) hintUsed = true; });
  });

  if (activity.bugInputs?.length) {
    const note = workspace.querySelector('#bug-picker-note');
    const pickers = [...workspace.querySelectorAll('[data-bug-input]')];
    pickers.forEach(btn => btn.addEventListener('click', () => {
      const item = activity.bugInputs[Number(btn.dataset.bugInput)];
      if (!item) return;
      pickers.forEach(p => p.setAttribute('aria-pressed', String(p === btn)));
      if (/^orders\s*=.*$/m.test(editor.value)) {
        editor.value = editor.value.replace(/^orders\s*=.*$/m, item.assignment);
      } else {
        editor.value = item.assignment + '\n' + editor.value;
      }
      editor.dispatchEvent(new Event('input', { bubbles: true }));
      note.textContent = item.note;
      note.dataset.exposes = String(Boolean(item.exposes));
    }));
  }

  function busy(value) {
    editor.readOnly = value;
    buttons.forEach(button => { button.disabled = value; });
  }

  let recoveryDraft = snapshot.conflict;
  function rememberDraft() {
    if (save) {
      if (recoveryDraft !== null) write(draftKey + ':recovery', recoveryDraft);
      write(draftKey + ':draft', JSON.stringify({ draft: editor.value, base }));
    } else write(draftKey, editor.value);
  }

  async function persistDraft(fields) {
    if (!save) return;
    // Leave the prior recovery copy accessible if another edit is saved instead.
    if (recoveryDraft !== null) write(draftKey + ':recovery', recoveryDraft);
    const pendingSnapshot = JSON.stringify({ draft: fields.draft, base });
    await save(fields);
    base = fields.draft;
    if (read(draftKey) === fields.draft) remove(draftKey);
    if (read(draftKey + ':draft') === pendingSnapshot) remove(draftKey + ':draft');
  }

  editor.addEventListener('input', () => {
    rememberDraft();
    output.dataset.result = '';
    output.textContent = 'Draft changed. Check this version before recording a result.';
  });
  workspace.querySelector('#book-restore')?.addEventListener('click', () => {
    editor.value = recoveryDraft;
    recoveryDraft = null;
    remove(draftKey + ':recovery');
    workspace.querySelector('#book-draft-recovery').hidden = true;
    rememberDraft();
    output.textContent = signedIn ? 'Device draft loaded. Save draft to update your account.' : 'Device draft loaded. Save draft to keep it.';
    editor.focus();
  });
  workspace.querySelector('#book-reset')?.addEventListener('click', () => {
    editor.value = starter;
    rememberDraft();
    output.dataset.result = '';
    output.textContent = 'Output appears here.';
    if (plot) plot.hidden = true;
    editor.focus();
  });
  stop?.addEventListener('click', () => cancel('Run stopped.'));

  async function saveDraft(done) {
    const draft = editor.value;
    if (done && !draft.trim()) {
      output.textContent = 'Add verification notes first.';
      editor.focus();
      return;
    }
    busy(true);
    try {
      rememberDraft();
      if (save) await persistDraft(done ? { draft, status: 'recorded', assessment: { kind: 'local', checks: 0, hintUsed } } : { draft });
      else if (done) write(draftKey + ':done', 'true');
      output.dataset.result = done ? 'pass' : '';
      output.textContent = done ? 'Completion recorded.' : signedIn && save ? 'Draft saved to your account.'
        : save ? 'Draft saved on this device.' : 'Notes saved on this device.';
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
    if (plot) plot.hidden = true;
    output.dataset.result = '';
    output.textContent = 'Starting Python…';
    try {
      const runCode = source => execute({ code: source, input: activity.input, files: activity.files, packages: activity.packages });
      const result = await runCode(code);
      if (!output.isConnected) return;
      if (result.startup) throw new Error('Python could not load. Check your connection and try again.');
      const actual = normalize(result.output ?? '');
      if (!result.success) throw new Error([actual, result.error].filter(Boolean).join('\n') || 'Python could not run this code.');
      if (plot && typeof result.plot === 'string' && result.plot.length < 3000000 && /^[A-Za-z0-9+/]+={0,2}$/.test(result.plot)) {
        plot.src = 'data:image/png;base64,' + result.plot;
        plot.hidden = false;
      }
      if (!grade) {
        output.dataset.result = 'ran';
        output.textContent = actual || (plot && !plot.hidden ? 'Chart ready.' : 'Finished without printed output.');
        if (workspace.querySelector('.book-example-editor') && matchMedia('(max-width: 740px)').matches) {
          output.scrollIntoView({ block: 'nearest' });
        }
        return;
      }
      if (actual !== normalize(activity.output)) {
        output.dataset.result = 'fail';
        output.textContent = (actual || '(no output)') + '\n\nThe sample check needs another try. Compare with the expected output or open the hint.';
        onReviewTrigger?.({ passed: false, hintUsed });
        onCelebrate?.({ passed: false, hintUsed });
        return;
      }
      const checks = activity.cases || [];
      for (const [index, check] of checks.entries()) {
        output.textContent = `Sample passed. Running check ${index + 2} of ${checks.length + 1}…`;
        const alternate = await runCode(codeForCase(code, check));
        if (!output.isConnected) return;
        if (alternate.startup) throw new Error('Python could not load. Check your connection and try again.');
        if (!alternate.success || normalize(alternate.output ?? '') !== normalize(check.expected)) {
          const error = alternate.error?.trim().split('\n').at(-1);
          const failed = error ? '\n' + error : '';
          output.dataset.result = 'fail';
          output.textContent = 'Sample passed. Try again on this check: ' + check.label + '.' + failed + '\n' + check.hint;
          onReviewTrigger?.({ passed: false, hintUsed });
          onCelebrate?.({ passed: false, hintUsed });
          return;
        }
      }
      const assessment = { kind: checks.length ? 'tests' : 'sample', checks: checks.length + 1, hintUsed };
      if (save) await persistDraft({ draft: code, status: 'passed', assessment });
      else write(draftKey + ':done', 'true');
      onReviewTrigger?.({ passed: true, hintUsed });
      onCelebrate?.({ passed: true, hintUsed, saved: Boolean(save) });
      output.dataset.result = 'pass';
      output.textContent = (actual || '(no output)') + '\n\n' + assessmentLabel({ status: 'passed', assessment });
    } catch (error) {
      output.dataset.result = 'fail';
      output.textContent = error.message;
      if (grade) onReviewTrigger?.({ passed: false, hintUsed });
    } finally { busy(false); stop.hidden = true; }
  }

  workspace.querySelector('#book-run')?.addEventListener('click', () => run(false));
  workspace.querySelector('#book-check')?.addEventListener('click', () => isLocal(activity) ? saveDraft(true) : run(true));
  workspace.querySelector('#book-save')?.addEventListener('click', () => saveDraft(false));
  return stopTracer;
}

function checkpointMarkup([question, options], escape) {
  return '<fieldset class="chapter-check"><legend>Quick check</legend><p>' + inline(question, escape)
    + '</p><div class="chapter-answers">' + options.map((option, index) =>
      '<button type="button" data-answer="' + index + '" aria-pressed="false">' + inline(option, escape) + '</button>').join('')
    + '</div><p class="chapter-feedback" role="status"></p></fieldset>';
}

function bindCheckpoint(body, check, onCelebrate) {
  const options = [...body.querySelectorAll('[data-answer]')];
  for (const button of options) button.addEventListener('click', () => {
    const correct = Number(button.dataset.answer) === check[2];
    for (const option of options) {
      option.setAttribute('aria-pressed', String(option === button));
      delete option.dataset.answerResult;
    }
    button.dataset.answerResult = correct ? 'correct' : 'retry';
    body.querySelector('.chapter-feedback').textContent = correct ? 'Correct. ' + check[3] : 'Try again. Review the example.';
    if (correct) onCelebrate?.({ passed: true, hintUsed: false });
  });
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
