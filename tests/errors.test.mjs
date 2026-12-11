import assert from 'node:assert/strict';
import test from 'node:test';
import { cleanError, explainError } from '../web/errors.js';

// Messages exactly as Python 3.13 reports them in the browser.
const report = (line, message) => `PythonError: Traceback (most recent call last):
  File "/lib/python313.zip/_pyodide/_base.py", line 597, in eval_code_async
    await CodeRunner(
          ~~~~~~~~~~^
    ...<9 lines>...
    )
    ^
  File "/lib/python313.zip/_pyodide/_base.py", line 411, in run_async
    coroutine = eval(self.code, globals, locals)
  File "<exec>", line ${line}, in <module>
${message}
`;

const cases = [
  ['total = 5\nprint(totl)', 2, "NameError: name 'totl' is not defined. Did you mean: 'total'?", /Did you mean `total`/],
  ['Print("hi")', 1, "NameError: name 'Print' is not defined. Did you mean: 'print'?", /`print`\? Capital letters matter/],
  ['print(hello)', 1, "NameError: name 'hello' is not defined. Did you mean: 'help'?", /put quotes around it: `"hello"`/],
  ['print(math.pi)', 1, "NameError: name 'math' is not defined. Did you forget to import 'math'?", /import math/],
  ['if x > 2\n    pass', 1, "SyntaxError: expected ':'", /colon/],
  ['x = 1\nelse:\n    pass', 2, 'SyntaxError: invalid syntax', /line up with an `if`/],
  ['class = 3', 1, 'SyntaxError: invalid syntax', /Python uses itself/],
  ['for i in x:\nprint(i)', 2, "IndentationError: expected an indented block after 'for' statement on line 1", /`for` on line 1.*4 spaces/],
  ['print("age " + 5)', 1, 'TypeError: can only concatenate str (not "int") to str', /f-string/],
  ['print = "a"\nprint("b")', 2, "TypeError: 'str' object is not callable", /variable named `print`/],
  ['a = [2].sort()\na[0]', 2, "TypeError: 'NoneType' object is not subscriptable", /\.sort\(\)/],
  ['f(1)', 1, "TypeError: f() missing 1 required positional argument: 'b'", /one more value: `b`/],
  ['int("3.5")', 1, "ValueError: invalid literal for int() with base 10: '3.5'", /float\(/],
  ['a[2]', 1, 'IndexError: list index out of range', /starts at 0/],
  ['d["b"]', 1, "KeyError: 'b'", /no key `'b'`/],
  ['"a".uper()', 1, "AttributeError: 'str' object has no attribute 'uper'. Did you mean: 'upper'?", /Did you mean `upper`/],
  ['assert 1 == 2', 1, 'AssertionError', /expected something to be true/],
];

test('Common mistakes are explained in plain English, with the right line', () => {
  for (const [code, line, message, expected] of cases) {
    const help = explainError(report(line, message), code);
    assert.ok(help, message);
    assert.match(help.text, expected, message);
    assert.equal(help.line, line, message);
  }
});

test('Python’s own words stand when there is nothing useful to add', () => {
  assert.equal(explainError(report(1, 'ValueError: Age must be positive')), null);
  assert.equal(explainError(report(1, 'MyError: bad')), null);
  assert.equal(explainError('Execution stopped after 8 seconds.'), null);
  assert.equal(explainError(undefined), null);
});

test('Reports keep the learner’s lines and drop the site’s own', () => {
  assert.equal(cleanError(report(4, 'ZeroDivisionError: division by zero')),
    'Traceback (most recent call last):\n  File "your code", line 4, in <module>\nZeroDivisionError: division by zero');
});
