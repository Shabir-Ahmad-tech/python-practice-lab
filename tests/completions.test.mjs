// What the code editor suggests and explains. Code is written with | where the cursor is.
import assert from 'node:assert/strict';
import test from 'node:test';

// The site's own packed copy of CodeMirror is what runs in the browser, so test against that.
const { python, EditorState: State, syntaxTree } = await import('../web/codemirror.js');
const { currentCall, explain, suggest } = await import('../web/completions.js');

function at(marked) {
  const pos = marked.indexOf('|');
  const state = State.create({ doc: marked.replace('|', ''), selection: { anchor: pos }, extensions: [python()] });
  return { state, pos };
}
function labels(marked) {
  const { state, pos } = at(marked);
  const context = { state, pos, explicit: false, matchBefore(expression) {
    const line = state.doc.lineAt(pos);
    const found = line.text.slice(0, pos - line.from).match(new RegExp(`(?:${expression.source})$`));
    return found ? { from: pos - found[0].length, to: pos, text: found[0] } : null;
  }, tokenBefore: () => null, aborted: false };
  return suggest(context)?.options.map(item => item.label) ?? null;
}
const has = (marked, ...names) => { const found = labels(marked); for (const name of names) assert.ok(found?.includes(name), `${marked} → ${name}, got ${found?.slice(0, 8)}`); };
const lacks = (marked, ...names) => { const found = labels(marked) ?? []; for (const name of names) assert.ok(!found.includes(name), `${marked} must not offer ${name}`); };

test('Suggests Python words and names from the code', () => {
  has('pr|', 'print', 'for', 'if else');
  has('total = 1\nto|', 'total');
  has('def greet(person):\n    message = 1\n    m|', 'person', 'message', 'greet');
  lacks('def greet(person):\n    pass\np|', 'person');
  has('import random\nra|', 'random', 'range');
  lacks('print(pr|)', 'if else');
});

test('Suggests what belongs after a dot', () => {
  has('name = "Ada"\nname.|', 'upper', 'split');
  lacks('name = "Ada"\nname.|', 'append', 'print');
  has('"hi".up|', 'upper');
  has('name = input("Name? ").strip()\nname.|', 'title');
  has('items = [1, 2]\nitems.ap|', 'append');
  has('items = "a b".split()\nitems.|', 'append');
  has('ages = {"Ada": 3}\nages.|', 'items', 'get');
  has('import math\nmath.|', 'sqrt', 'pi');
  has('import datetime as dt\ndt.datetime.now().|', 'year', 'strftime');
  has('from datetime import datetime\nnow = datetime.now()\nnow.|', 'hour');
  has('import os\nos.path.|', 'join');
  has('with open("a.txt") as file:\n    file.|', 'read', 'write');
  has('import sqlite3\ndb = sqlite3.connect(":memory:")\nrows = db.execute("SELECT 1")\nrows.|', 'fetchall');
  has('def f(thing):\n    thing.|', 'upper', 'append', 'items');
  has('x = 1\nx = []\nx.|', 'append');
});

test('Understands the learner’s own classes', () => {
  const code = 'class Pet:\n    def __init__(self, name):\n        self.name = name\n    def speak(self, loud=False):\n        """Makes a sound."""\n        return 1\n\nclass Dog(Pet):\n    def fetch(self):\n        self.|\n';
  has(code, 'name', 'speak', 'fetch');
  const use = code.replace('self.|', 'pass');
  has(`${use}rex = Dog("Rex")\nrex.|`, 'name', 'speak', 'fetch');
  lacks(`${use}rex = Dog("Rex")\nrex.|`, '__init__', 'upper');
  const { state, pos } = at(`${use}rex = Dog("Rex")\nrex.spe|ak()`);
  assert.deepEqual(explain(state, syntaxTree(state).resolveInner(pos, -1)), ['f', 'speak(loud=False)', 'Makes a sound.']);
});

test('Suggests modules and what is in them', () => {
  has('import ma|', 'math');
  has('import ma|\n', 'math');
  has('from ma|', 'math');
  has('from math import s|', 'sqrt');
  has('from math import pi, s|', 'sqrt');
  lacks('from math import s|', 'print');
});

test('Stays quiet when a suggestion would be in the way', () => {
  for (const code of ['# pr|', '"pr|"', 'text = "pr|', 'def pr|', 'class P|', 'for i|', '12|', '3.|', 'import math as m|', '|', 'x = |']) {
    assert.equal(labels(code), null, code);
  }
});

test('Explains the call around the cursor', () => {
  const call = marked => currentCall(at(marked).state)?.about[1] ?? null;
  assert.match(call('print(|)'), /^print\(value/);
  assert.match(call('round(3.14159, |'), /^round\(number, digits/);
  assert.match(call('print(round(3.1, |))'), /^round/);
  assert.equal(call('def add(a, b=2):\n    return a + b\nadd(|)'), 'add(a, b=2)');
  assert.equal(call('class Pet:\n    def __init__(self, name):\n        self.name = name\nPet(|)'), 'Pet(name)');
  assert.equal(call('print(1)|'), null);
  assert.equal(call('unknown(|)'), null);
});
