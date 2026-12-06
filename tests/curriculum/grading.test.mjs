import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { codeForCase } from '../../web/lesson-reader.js';

const curriculum = JSON.parse(readFileSync(new URL('../../curriculum/lessons.json', import.meta.url), 'utf8'));
const python = process.env.PYTHON || 'python';
const run = (code, args = ['-']) => spawnSync(python, args, { input: code, encoding: 'utf8' });
const output = result => result.stdout.replace(/\r\n/g, '\n').trim();

const solutions = {
  4: "print('-'.join(heading.lower().split()))",
  5: 'revised = queue[:3]\nrevised[1] = "quartz"\nprint(revised)\nprint(queue)',
  6: 'combined = record + (suffix,)\nprint(combined)\nprint(len(combined))',
  7: 'unique = set(badges)\nunique.add("Mira")\nunique.discard("Inez")\nprint(len(unique))\nprint(sorted(unique))',
  8: 'stock["folders"] += folders_delivered\nstock["clips"] = clips_delivered\nprint(len(stock))\nprint(stock["folders"], stock["clips"])\nprint(stock.get("tape", 0))',
  9: 'if length_cm < 40:\n    print("short")\nelif length_cm <= 60:\n    print("standard")\nelse:\n    print("long")',
  10: 'while step <= limit:\n    visited.append(step)\n    step += 2\nprint(visited)\nprint(sum(visited))',
  11: 'return price * quantity + delivery',
  12: 'from statistics import mean, median\nprint(f"{mean(readings):.1f}")\nprint(f"{median(readings):.1f}")',
  36: `logs = pd.read_csv(StringIO(csv))
logs['wait'] = pd.to_numeric(logs['wait'], errors='coerce')
usable = logs.dropna(subset=['wait'])
train, held_out = usable.iloc[:3], usable.iloc[3:]
x_train, y_train = train[['pending']], train['wait']
x_test, y_test = held_out[['pending']], held_out['wait']
baseline = DummyRegressor(strategy='mean').fit(np.zeros((len(train), 1)), y_train)
model = make_pipeline(SimpleImputer(strategy='median'), LinearRegression()).fit(x_train, y_train)
predictions = model.predict(x_test)
print(len(train), len(held_out))
print(f'{mean_absolute_error(y_test, baseline.predict(np.zeros((len(held_out), 1)))):.1f}')
print(f'{mean_absolute_error(y_test, predictions):.1f}')
print(f'{model.predict(pd.DataFrame({"pending": [6]}))[0]:.1f}')
print(f'{max(abs(y_test - predictions)):.1f}')`,
};

function solutionFor(day, starter, answer) {
  if (day === 11) return starter.replace('pass', answer);
  if (day === 36) return starter.replace(/# Read and audit[^\n]*/, answer);
  return starter + '\n' + answer;
}

for (const day of Object.keys(solutions).map(Number)) {
  test(`Day ${day} accepts computed answers and rejects the sample-only output`, t => {
    const activity = curriculum[day].lesson.tasks.find(task => task.id !== 'debug' && task.cases);
    if (day === 36) {
      const probe = run('', ['-c', 'import numpy, pandas, sklearn']);
      if (!probe.error && probe.status !== 0) return t.skip('The final project requires numpy, pandas, and scikit-learn.');
    }
    assert.ok(activity.cases.length >= 2);
    const solved = solutionFor(day, activity.starter, solutions[day]);
    const hardcoded = day === 11
      ? activity.starter.replace('pass', 'return 8 if quantity == 1 else 23')
      : activity.starter.split('\n').filter(line => !line.startsWith('print(')).join('\n')
        + '\nprint(' + JSON.stringify(activity.expected) + ')';
    for (const code of [solved, hardcoded]) {
      const sample = run(code);
      assert.equal(sample.status, 0, sample.error?.message || sample.stderr);
      assert.equal(output(sample), activity.expected);
    }
    let sampleOnlyFailures = 0;
    for (const check of activity.cases) {
      const correct = run(codeForCase(solved, check));
      assert.equal(correct.status, 0, correct.error?.message || correct.stderr);
      assert.equal(output(correct), check.expected, check.label);
      const fixedOutput = run(codeForCase(hardcoded, check));
      assert.equal(fixedOutput.status, 0, fixedOutput.error?.message || fixedOutput.stderr);
      if (output(fixedOutput) !== check.expected) sampleOnlyFailures++;
    }
    assert.ok(sampleOnlyFailures > 0, 'Sample-only code passed every check.');
  });
}

test('Every lesson opening has executable Python or a dedicated browser example', () => {
  for (const { lesson, topics } of Object.values(curriculum)) {
    const first = topics[0];
    const example = first.browserExample || first;
    assert.ok(example.code?.trim(), `Day ${lesson.day} has no first example`);
    assert.ok(!example.local && (!example.language || example.language === 'Python'), `Day ${lesson.day} needs a browser example`);
    const compiled = run('compile(' + JSON.stringify(example.code) + ', "opening.py", "exec")');
    assert.equal(compiled.status, 0, compiled.error?.message || compiled.stderr);
  }
});

test('Alternate inputs work when starter data is inside main', () => {
  const check = curriculum[10].lesson.tasks.find(task => task.id !== 'debug' && task.cases).cases[0];
  const script = `def main():
    step = 3
    limit: int = 9
    visited = []
    while step <= limit:
        visited.append(step)
        step = step + 2
    print(visited)
    print(sum(visited))

if __name__ == '__main__':
    main()`;
  const result = run(codeForCase(script, check));
  assert.equal(result.status, 0, result.error?.message || result.stderr);
  assert.equal(output(result), check.expected);
});
