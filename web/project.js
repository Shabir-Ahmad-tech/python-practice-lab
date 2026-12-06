const sampleName = 'readings.csv';
const sampleCsv = 'item,quantity\nWire,1\nTape,0\n,2\n"USB, short",4\nTape,three\n';
const duplicateCsv = 'item,quantity\n Tape ,0\nWire,1\n wire ,2\nTape,4\nTAPE,3\n';

const checkpoints = [
  {
    title: 'Start the validator',
    day: 11,
    lesson: 'Day 11 · Functions',
    setup: 'Start with a blank validator.py. Write one function called validate_rows(rows). Each row is a dictionary with item and quantity strings. Use the example to predict the result before you write code.',
    criteria: [
      'Return a dictionary with valid and errors lists. Take rows in order and count them starting at 1.',
      'Strip leading and trailing spaces from both fields. A valid item is nonempty. A valid quantity contains only digits 0–9 and converts to an integer greater than zero.',
      'Put valid rows in valid as dictionaries with item and integer quantity. Put one entry per problem in errors with row, field and code. Use required for a blank item and positive_integer for a bad quantity. For a row with both problems, list the item problem first.',
      'Keep validate_rows independent of input(), print() and opening files. An empty input list returns two empty lists.',
    ],
    example: {
      title: 'Example input and result',
      body: `Input
[{"item": " Wire ", "quantity": " 1 "},
 {"item": " ", "quantity": "zero"}]

Result
{"valid": [{"item": "Wire", "quantity": 1}],
 "errors": [{"row": 2, "field": "item", "code": "required"},
            {"row": 2, "field": "quantity", "code": "positive_integer"}]}`,
    },
    reflection: 'Why is it useful for validate_rows to return a value instead of printing the result?',
    runCheck: `from runpy import run_path
validate_rows = run_path('validator.py')['validate_rows']
rows = [{'item': ' Wire ', 'quantity': ' 1 '}, {'item': ' ', 'quantity': 'zero'}]
expected = {'valid': [{'item': 'Wire', 'quantity': 1}], 'errors': [
    {'row': 2, 'field': 'item', 'code': 'required'},
    {'row': 2, 'field': 'quantity', 'code': 'positive_integer'},
]}
actual = validate_rows(rows)
assert actual == expected, f'Example input returned {actual!r}'
assert validate_rows([]) == {'valid': [], 'errors': []}, 'Empty input should return two empty lists.'`,
  },
  {
    title: 'Read a CSV file',
    day: 19,
    lesson: 'Day 19 · File handling',
    setup: 'Continue in validator.py. Write load_rows(path) to turn CSV records into dictionaries. Use the standard library csv module so that a comma inside a quoted field stays part of that field. Assume files have the header item,quantity and two fields per record.',
    criteria: [
      'load_rows(path) returns a list of dictionaries with item and quantity strings. Use the file’s header for keys.',
      'Run python validator.py readings.csv and print a report using your original validate_rows function. Keep the command-line code under an if __name__ == "__main__" guard so other files can import your functions.',
      'The sample reports two valid items, Wire with quantity 1 and USB, short with quantity 4. It reports quantity errors on records 2 and 5 and an item error on record 3. Count records after the header.',
      'Try a CSV with only the header. Its report has two empty lists.',
    ],
    files: { [sampleName]: sampleCsv },
    reflection: 'What goes wrong if you use split(",") on the quoted item in record 4?',
    runCheck: `from runpy import run_path
module = run_path('validator.py')
rows = module['load_rows']('readings.csv')
assert isinstance(rows, list), 'load_rows should return a list.'
assert len(rows) == 5, f'The sample has five records, got {len(rows)}.'
assert rows[0] == {'item': 'Wire', 'quantity': '1'}, 'The loader should return strings.'
actual = module['validate_rows'](rows)
expected = {'valid': [{'item': 'Wire', 'quantity': 1}, {'item': 'USB, short', 'quantity': 4}], 'errors': [
    {'row': 2, 'field': 'quantity', 'code': 'positive_integer'},
    {'row': 3, 'field': 'item', 'code': 'required'},
    {'row': 5, 'field': 'quantity', 'code': 'positive_integer'},
]}
assert actual == expected, f'The sample returned {actual!r}'`,
  },
  {
    title: 'Write your own tests',
    day: 20,
    lesson: 'Day 20 · Package manager',
    setup: 'Create test_validator.py beside validator.py. Install pytest in a project virtual environment using the terminal. Import your functions and write small tests with a separate scenario in each.',
    criteria: [
      'Assert the exact result for a trimmed valid row, a row with both errors, and an empty list.',
      'Add a test for the sample CSV that checks the quoted item and the numbered errors. Keep readings.csv beside validator.py.',
      'Run pytest with your virtual environment’s Python. Intentionally change the validator to accept zero, run the tests and identify the failed assertion. Restore the rule and rerun the tests.',
    ],
    files: { [sampleName]: sampleCsv },
    example: {
      title: 'Local setup and checks',
      body: String.raw`python -m venv .venv

Windows PowerShell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q

macOS or Linux
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest -q`,
    },
    reflection: 'Which assertion caught the zero bug, and what did its failure show?',
  },
  {
    title: 'Build an API endpoint',
    day: 29,
    lesson: 'Day 29 · FastAPI',
    setup: 'In app.py, add a FastAPI POST /validate route. Define a typed request body with rows, a list of objects whose item and quantity fields are required strings. Pass those rows to validate_rows.',
    criteria: [
      'Start the server and open http://127.0.0.1:8001/docs. Expand POST /validate, select Try it out, and submit the sample request. Expect HTTP 200 with Wire accepted and an item error for row 2.',
      'Submit {"rows": [{"item": "Wire"}]} and expect HTTP 422. Submit {"rows": []} and expect HTTP 200 with empty valid and errors lists.',
      'Run the validator tests again. Add an API test that checks the status and report for the sample request, and one that checks the 422 response.',
    ],
    example: {
      title: 'Local setup and server',
      body: String.raw`Windows PowerShell
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn httpx
.\.venv\Scripts\python.exe -m uvicorn app:app --port 8001

macOS or Linux
.venv/bin/python -m pip install fastapi uvicorn httpx
.venv/bin/python -m uvicorn app:app --port 8001`,
    },
    files: { 'request.json': '{"rows": [{"item": "Wire", "quantity": "1"}, {"item": "", "quantity": "2"}]}\n' },
    reflection: 'Why does a missing quantity field get a 422, while a blank item in a well-formed row gets a 200 with a row error?',
  },
  {
    title: 'Handle a changed requirement',
    setup: 'The inventory team now wants unique item names. Write a test for the new behavior first and observe it fail. Then change the shared validator so both the command line and API follow the new rule.',
    criteria: [
      'Duplicate item names are equal after trimming spaces and ignoring case. Keep the earliest otherwise valid row. Skip invalid rows when deciding which names are already used. Preserve the kept item’s display spelling.',
      'Report later otherwise valid duplicates as an item error with code duplicate. Keep the original validation rules and row numbers.',
      'Duplicate item sample results include Wire with quantity 1 and Tape with quantity 4. Row 1 has the usual quantity error. Rows 3 and 5 have duplicate errors.',
      'Run all tests and demonstrate the new rule once using the CSV command and once using the API. Include both results in your verification notes.',
    ],
    files: { 'duplicates.csv': duplicateCsv },
    reflection: 'Where did you place the duplicate rule so both entry points use it, and how did your tests check that an invalid row leaves the name available?',
  },
];

function readRecord(key) {
  try {
    const record = JSON.parse(localStorage.getItem(key));
    return record && typeof record === 'object' ? record : {};
  } catch {
    return {};
  }
}

function downloadLink(name, contents, label) {
  return `<a class="button" href="data:text/plain;charset=utf-8,${encodeURIComponent(String(contents).toWellFormed())}" download="${name}">${label}</a>`;
}

export function showProject({ main, show, escape, username, execute, cancel }, stage) {
  const stageNumber = Number(stage);
  const index = Number.isInteger(stageNumber) && stageNumber >= 1 && stageNumber <= checkpoints.length ? stageNumber - 1 : 0;
  const step = checkpoints[index];
  const projectKey = `python-practice-lab-build-v1:${username ? `account:${username}` : 'guest'}`;
  const recordKey = `${projectKey}:${index + 1}`;
  const record = readRecord(recordKey);
  const priorDraft = index > 0 && readRecord(`${projectKey}:${index}`).draft;
  const filename = index < 2 ? 'validator.py' : index === 2 ? 'test_validator.py' : index === 3 ? 'app.py' : 'validator.py';
  const canRun = Boolean(execute && step.runCheck);
  const html = `<a class="back" href="#course">&larr; Course map</a>
    <header class="lesson-header" data-enter>
      <div class="eyebrow">Guided project</div>
      <h1 class="lesson-title">CSV data quality tool</h1>
      <p>Build a Python tool that finds invalid inventory rows before someone imports them into a spreadsheet.</p>
    </header>
    <div class="workbench project-workbench">
      <aside class="panel tasks">
        <h2>Checkpoints</h2>
        <nav class="task-list" aria-label="Project checkpoints">
          ${checkpoints.map((item, offset) => `<a class="button" href="#build/${offset + 1}" ${offset === index ? 'aria-current="step"' : ''}>${offset + 1}. ${item.title}</a>`).join('')}
        </nav>
      </aside>
      <section class="panel practice" aria-labelledby="project-stage-title">
        <h2 id="project-stage-title">${step.title}</h2>
        ${step.day ? `<p>Start after <a href="#day/${step.day}/learn">${step.lesson}</a>.</p>` : '<p>Start after you can run the validator tests and the API.</p>'}
        <p>${escape(step.setup)}</p>
        <h3>What your program should do</h3>
        <ul>${step.criteria.map(item => `<li>${escape(item)}</li>`).join('')}</ul>
        ${step.example ? `<details class="hint" open><summary>${step.example.title}</summary><pre class="output">${escape(step.example.body)}</pre></details>` : ''}
        ${Object.entries(step.files ?? {}).map(([name, contents]) => `<details class="hint" open><summary>Sample file ${name}</summary><pre class="output">${escape(contents)}</pre><div class="controls">${downloadLink(name, contents, `Download ${name}`)}</div></details>`).join('')}
        <h3>${canRun ? 'Write your code' : 'Work in a local terminal'}</h3>
        <p>${canRun ? 'The browser check runs the sample above against your functions. Try another case yourself before recording completion.' : 'Keep the project files together on your computer. You can save a copy of your current file below.'}</p>
        <div class="workspace"><div class="terminal-head"><span>${filename}</span><span>Python draft</span></div><textarea class="editor" id="project-draft" aria-label="${filename} draft" maxlength="22000" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off">\n${escape(record.draft ?? '')}</textarea></div>
        <div class="controls">
          ${canRun ? '<button class="button primary" id="project-run" type="button">Check the sample</button><button class="button" id="project-stop" type="button" hidden>Stop check</button>' : ''}
          ${index === 1 && priorDraft && !record.draft ? '<button class="button" id="project-copy-draft" type="button">Copy my checkpoint 1 draft here</button>' : ''}
          ${downloadLink(filename, record.draft ?? '', 'Download draft')}
        </div>
        ${canRun ? '<pre class="output" id="project-output" role="status" hidden></pre>' : ''}
        <h3>Record your work</h3>
        <p>Your draft and notes are saved in this browser. You record completion yourself after building and checking the program independently.</p>
        <label class="field" for="project-reflection">${escape(step.reflection)}</label>
        <textarea class="notes" id="project-reflection" maxlength="1400">\n${escape(record.reflection ?? '')}</textarea>
        <label class="field" for="project-evidence">What did you run and what did you observe?</label>
        <textarea class="notes" id="project-evidence" maxlength="1400" placeholder="Include an input and the output or test result you saw.">\n${escape(record.evidence ?? '')}</textarea>
        <div class="controls">
          <button class="button primary" type="button" id="project-record">Record independent completion</button>
          <button class="button" type="button" id="project-clear" ${record.completed ? '' : 'hidden'}>Clear completion</button>
        </div>
        <p id="project-completion">${record.completed ? 'Independent completion recorded by you.' : 'Independent completion has not been recorded.'}</p>
        <p class="banner" id="project-status" role="status"></p>
      </section>
    </div>
    <nav class="day-nav" aria-label="Adjacent checkpoints">
      ${index ? `<a class="button" href="#build/${index}">Previous checkpoint</a>` : '<a class="button" href="#course">Course map</a>'}
      ${index < checkpoints.length - 1 ? `<a class="button" href="#build/${index + 2}">Next checkpoint</a>` : ''}
    </nav>`;

  if (show) show(html);
  else main.innerHTML = html;
  const find = selector => main.querySelector(selector);
  const draft = find('#project-draft');
  const reflection = find('#project-reflection');
  const evidence = find('#project-evidence');
  const status = find('#project-status');
  const completion = find('#project-completion');
  const clear = find('#project-clear');
  const download = find(`a[download="${filename}"]`);
  const copyDraft = find('#project-copy-draft');
  const save = (completed = record.completed ?? false) => {
    try {
      localStorage.setItem(recordKey, JSON.stringify({ draft: draft.value, reflection: reflection.value, evidence: evidence.value, completed }));
      record.completed = completed;
      return true;
    } catch {
      status.textContent = 'Could not save in this browser. Download your draft and copy your notes before leaving.';
      return false;
    }
  };
  for (const field of [draft, reflection, evidence]) {
    field?.addEventListener('input', () => {
      if (save()) status.textContent = '';
    });
  }
  download?.addEventListener('click', () => {
    download.href = `data:text/plain;charset=utf-8,${encodeURIComponent(draft.value.toWellFormed())}`;
  });
  copyDraft?.addEventListener('click', () => {
    if (draft.value) {
      status.textContent = 'Clear the current draft before copying checkpoint 1.';
      return;
    }
    draft.value = priorDraft;
    if (save()) status.textContent = 'Checkpoint 1 copied into this draft.';
    copyDraft.hidden = true;
    draft.focus();
  });
  find('#project-record')?.addEventListener('click', () => {
    if (!reflection.value.trim() || !evidence.value.trim()) {
      status.textContent = 'Add your explanation and verification notes before recording completion.';
      (reflection.value.trim() ? evidence : reflection).focus();
      return;
    }
    if (!save(true)) return;
    completion.textContent = 'Independent completion recorded by you.';
    clear.hidden = false;
    status.textContent = 'Completion saved in this browser.';
  });
  clear?.addEventListener('click', () => {
    if (!save(false)) return;
    completion.textContent = 'Independent completion has not been recorded.';
    clear.hidden = true;
    status.textContent = 'Completion cleared. Your draft and notes are still saved.';
    find('#project-record').focus();
  });
  const run = find('#project-run');
  const stop = find('#project-stop');
  const output = find('#project-output');
  draft?.addEventListener('input', () => {
    if (output && !run.disabled) output.hidden = true;
  });
  stop?.addEventListener('click', () => cancel?.('Sample check stopped.'));
  run?.addEventListener('click', async () => {
    output.hidden = false;
    output.removeAttribute('data-result');
    const code = draft.value;
    if (!code.trim()) {
      output.textContent = 'Write your function in the draft before checking the sample.';
      draft.focus();
      return;
    }
    run.disabled = true;
    stop.hidden = !cancel;
    output.textContent = 'Checking the sample…';
    try {
      const result = await execute({ code: step.runCheck, files: { ...step.files, 'validator.py': code } });
      if (draft.value !== code) {
        output.textContent = 'The draft changed. Check the sample again to test your changes.';
        return;
      }
      output.dataset.result = result.success ? 'pass' : 'fail';
      output.textContent = result.success ? 'Sample check passed.' : [result.error, result.output].filter(Boolean).join('\n') || 'Sample check failed.';
    } catch (error) {
      output.dataset.result = 'fail';
      output.textContent = error.message;
    } finally {
      run.disabled = false;
      stop.hidden = true;
    }
  });
}
