import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { codeForCase } from '../../web/lesson-reader.js';
import { references, referenceCode } from '../../curriculum/reference-solutions.js';

const lessons = JSON.parse(readFileSync(new URL('../../curriculum/lessons.json', import.meta.url)));
test('Every required Python activity checks behavior beyond its sample', () => {
  for (const { lesson } of Object.values(lessons)) {
    for (const task of lesson.tasks.filter(t => t.kind === 'python' && ['exercise-1', 'exercise-2', 'project'].includes(t.id))) {
      assert.ok(task.cases?.length, `${lesson.day}:${task.id} needs behavioral checks`);
      assert.ok(task.cases.some(c => c.expected !== task.expected || c.call), `${lesson.day}:${task.id} only repeats the sample`);
    }
  }
});

test('Authored reference solutions pass their samples and all new cases', () => {
  const checks = [];
  for (const [key, ref] of Object.entries(references)) {
    const [day, id] = key.split(':');
    const task = lessons[day].lesson.tasks.find(t => t.id === id);
    const code = referenceCode(task, ref);
    checks.push({ key, code, expected: task.expected, files: task.files });
    for (const check of task.cases || []) checks.push({ key: key + ' ' + check.label, code: codeForCase(code, check), expected: check.expected, files: task.files });
  }
  const harness = `import os, sys, json, io, tempfile, contextlib, traceback
checks = json.loads(sys.stdin.read())
failures = []
for check in checks:
    with tempfile.TemporaryDirectory() as folder:
        original = os.getcwd()
        os.chdir(folder)
        sys.path.insert(0, folder)
        try:
            for name, contents in (check.get('files') or {}).items():
                with open(name, 'w', encoding='utf-8') as f: f.write(contents)
            for module in ['packing_tools', 'lab_distance']: sys.modules.pop(module, None)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exec(check['code'], {'__name__':'__main__'})
            if output.getvalue().strip() != check['expected'].strip():
                failures.append(check['key'] + ': expected ' + repr(check['expected']) + ', got ' + repr(output.getvalue()))
        except Exception:
            failures.append(check['key'] + ': ' + traceback.format_exc())
        finally:
            if 'matplotlib.pyplot' in sys.modules: sys.modules['matplotlib.pyplot'].close('all')
            sys.path.remove(folder)
            os.chdir(original)
print('Checked', len(checks), 'sample and behavior executions')
print('\\n'.join(failures))
sys.exit(bool(failures))`;
  const result = spawnSync(process.env.PYTHON || 'python', ['-c', harness], { input: JSON.stringify(checks), encoding: 'utf8', env: { ...process.env, MPLBACKEND: 'Agg' }, timeout: 180000 });
  assert.equal(result.status, 0, result.error?.message || result.stdout + result.stderr);
});

test('Nested loops cannot pass by printing the sample seat codes', () => {
  const task = lessons[10].lesson.tasks.find(t => t.id === 'exercise-2');
  assert.ok(task.cases?.length, 'Missing nested-loop behavior checks');
  for (const check of task.cases) {
    const code = task.starter + '\nprint(' + JSON.stringify(task.expected) + ')';
    const result = spawnSync(process.env.PYTHON || 'python', ['-'], { input: codeForCase(code, check), encoding: 'utf8' });
    assert.ok(result.status !== 0 || result.stdout.trim() !== check.expected.trim());
  }
});
