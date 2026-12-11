// What the code editor suggests while you type, and what it explains about a name.
// It reads the code as written, without running it, so it stays silent when it isn't sure.

import { localCompletionSource, snippetCompletion, syntaxTree } from './codemirror.js';
import { python } from './python-names.js';

const kinds = { f: 'function', c: 'class', m: 'module', v: 'variable' };

// What you get back from calling these, so that the dot after them can be completed.
const results = {
  input: 'str', str: 'str', repr: 'str', chr: 'str', format: 'str', list: 'list', sorted: 'list', dir: 'list', dict: 'dict', vars: 'dict',
  set: 'set', tuple: 'tuple', bytes: 'bytes', open: 'file', 'pathlib.Path': 'Path', 'datetime.datetime': 'datetime', 'datetime.date': 'date',
  'datetime.timedelta': 'timedelta', 'collections.Counter': 'Counter', 'collections.deque': 'deque', 'collections.defaultdict': 'defaultdict',
  'sqlite3.connect': 'Connection', 're.compile': 'Pattern', 're.search': 'Match', 're.match': 'Match', 're.fullmatch': 'Match',
  're.findall': 'list', 're.split': 'list', 're.sub': 'str', 'json.dumps': 'str', 'random.sample': 'list', 'random.choices': 'list',
  'copy.copy': '', 'str.split': 'list', 'str.rsplit': 'list', 'str.splitlines': 'list', 'str.encode': 'bytes', 'str.partition': 'tuple',
  'bytes.decode': 'str', 'file.read': 'str', 'file.readline': 'str', 'file.readlines': 'list', 'Path.read_text': 'str', 'Path.open': 'file',
  'Path.with_suffix': 'Path', 'Path.with_name': 'Path', 'Path.resolve': 'Path', 'Path.absolute': 'Path', 'Connection.cursor': 'Cursor',
  'Connection.execute': 'Cursor', 'Cursor.execute': 'Cursor', 'Cursor.fetchall': 'list', 'Match.group': 'str', 'Match.groups': 'tuple',
  'datetime.strftime': 'str', 'datetime.isoformat': 'str', 'datetime.date': 'date', 'date.strftime': 'str', 'date.isoformat': 'str',
  'Counter.most_common': 'list', 'list.copy': 'list', 'dict.copy': 'dict', 'set.copy': 'set', 'set.union': 'set', 'set.intersection': 'set',
  'datetime.datetime.now': 'datetime', 'datetime.datetime.strptime': 'datetime', 'datetime.date.today': 'date', 'pathlib.Path.cwd': 'Path',
};
for (const name of ['capitalize', 'casefold', 'center', 'format', 'join', 'ljust', 'lower', 'lstrip', 'removeprefix', 'removesuffix',
  'replace', 'rjust', 'rstrip', 'strip', 'swapcase', 'title', 'upper', 'zfill']) results[`str.${name}`] = 'str';

const literals = {
  String: 'str', FormatString: 'str', ContinuedString: 'str', ArrayExpression: 'list', ArrayComprehensionExpression: 'list',
  DictionaryExpression: 'dict', DictionaryComprehensionExpression: 'dict', SetExpression: 'set', SetComprehensionExpression: 'set', TupleExpression: 'tuple',
};

// ---------- reading the learner's code ----------
const text = (state, node) => state.sliceDoc(node.from, node.to);

function everyNode(state, names, visit) {
  syntaxTree(state).iterate({ enter: node => { if (names.includes(node.name)) visit(node.node); } });
}

// Names that come from modules: `import math as m` gives m → math, `from math import pi` gives pi → math.pi.
function imports(state) {
  const found = new Map();
  for (const line of state.doc.iterLines()) {
    let match = line.match(/^\s*import\s+(.+)/);
    if (match) {
      for (const part of match[1].split('#')[0].split(',')) {
        const [, name, alias] = part.match(/^\s*([\w.]+)(?:\s+as\s+(\w+))?\s*$/) ?? [];
        if (name) found.set(alias ?? name.split('.')[0], alias ? name : name.split('.')[0]);
      }
    }
    match = line.match(/^\s*from\s+([\w.]+)\s+import\s+\(?([^)#]+)/);
    if (match) {
      for (const part of match[2].split(',')) {
        const [, name, alias] = part.match(/^\s*(\w+)(?:\s+as\s+(\w+))?\s*$/) ?? [];
        if (name) found.set(alias ?? name, `${match[1]}.${name}`);
      }
    }
  }
  return found;
}

function functionOf(state, node) {
  const name = node.getChild('VariableName');
  const parameters = node.getChild('ParamList');
  if (!name) return null;
  const inputs = parameters ? text(state, parameters).slice(1, -1).replace(/\s+/g, ' ').replace(/^(self|cls)\s*(,\s*|$)/, '') : '';
  const first = node.getChild('Body')?.getChild('ExpressionStatement');
  const note = first?.from === node.getChild('Body')?.firstChild?.nextSibling?.from && first?.getChild('String');
  return [text(state, name), ['f', `${text(state, name)}(${inputs})`, note ? text(state, note).replace(/^\w*("""|'''|"|')|("""|'''|"|')$/g, '').trim().split('\n')[0] : '']];
}

// Classes in the code: name → { node, parents, members, call }.
function classes(state) {
  const found = new Map();
  everyNode(state, ['ClassDefinition'], node => {
    const name = node.getChild('VariableName');
    const body = node.getChild('Body');
    if (!name || !body) return;
    const members = {};
    const inside = text(state, body);
    for (const [, attribute] of inside.matchAll(/\bself\.(\w+)\s*(?::[^=\n]+)?=(?!=)/g)) members[attribute] = ['v', '', ''];
    const fields = [];
    for (let child = body.firstChild; child; child = child.nextSibling) {
      const definition = child.name === 'DecoratedStatement' ? child.getChild('FunctionDefinition') : child;
      if (definition?.name === 'FunctionDefinition') {
        const [method, about] = functionOf(state, definition) ?? [];
        if (method) members[method] = /@(property|cached_property)\b/.test(text(state, child).split('\n')[0]) ? ['v', '', about[2]] : about;
      } else if (child.name === 'AssignStatement') {
        const [, field] = text(state, child).match(/^(\w+)\s*[:=]/) ?? [];
        if (field) { members[field] = ['v', '', '']; fields.push(field); }
      }
    }
    const title = text(state, name);
    const inputs = members.__init__ ? members.__init__[1].slice('__init__('.length, -1) : fields.join(', ');
    const parents = node.getChild('ArgList') ? text(state, node.getChild('ArgList')).match(/\w+/g) ?? [] : [];
    found.set(title, { node, parents, members, about: ['c', `${title}(${inputs})`, 'A class in your code.'] });
  });
  return found;
}

function classMembers(known, name, depth = 0) {
  const found = known.get(name);
  if (!found || depth > 5) return {};
  return Object.assign({}, ...found.parents.map(parent => classMembers(known, parent, depth + 1)), found.members);
}

// ---------- working out what a value is ----------
// A type is 'str', 'module:math', 'class:Player' (an object of that class), or 'itself:Player' (the class).
function typeOf(state, node, known, depth = 0) {
  if (!node || depth > 8) return null;
  if (literals[node.name]) return literals[node.name];
  const again = next => typeOf(state, next, known, depth + 1);
  if (node.name === 'ParenthesizedExpression') return again(node.firstChild?.nextSibling);
  if (node.name === 'AwaitExpression') return again(node.lastChild);
  if (node.name === 'CallExpression') {
    const called = fullName(state, node.firstChild, known, depth);
    if (!called) return null;
    if (called.startsWith('itself:')) return `class:${called.slice(7)}`;
    return results[called] || null;
  }
  if (node.name !== 'VariableName' && node.name !== 'MemberExpression' && node.name !== 'self') return null;
  const name = text(state, node);
  if (name === 'self' || name === 'cls') {
    for (let outer = node.parent; outer; outer = outer.parent) {
      if (outer.name === 'ClassDefinition') return `class:${text(state, outer.getChild('VariableName'))}`;
    }
  }
  if (known.classes.has(name)) return `itself:${name}`;
  const path = fullName(state, node, known, depth);
  if (path && python.modules[path]) return `module:${path}`;
  if (path && results[path] && python.types[results[path]]) return results[path]; // datetime.now, Path.cwd
  // The last time this name was given a value above here, or anywhere if it never was.
  let latest;
  everyNode(state, ['AssignStatement', 'WithStatement'], statement => {
    if (latest && statement.from > node.from) return;
    if (statement.name === 'AssignStatement') {
      const target = statement.firstChild;
      if (text(state, target) === name && target.from !== node.from && statement.getChild('AssignOp')) latest = statement.lastChild;
    } else {
      for (let child = statement.firstChild; child; child = child.nextSibling) {
        if (child.name === 'as' && child.nextSibling && text(state, child.nextSibling) === name) latest = child.prevSibling;
      }
    }
  });
  return latest ? again(latest) : null;
}

// 'print', 'math.sqrt', 'str.upper', or 'itself:Player' for what is being called or named.
function fullName(state, node, known, depth = 0) {
  if (!node) return null;
  const name = text(state, node);
  if (node.name === 'VariableName') return known.classes.has(name) ? `itself:${name}` : known.imports.get(name) ?? name;
  if (node.name !== 'MemberExpression') return null;
  const property = node.getChild('PropertyName');
  if (!property) return null;
  const owner = node.firstChild;
  const path = owner.name === 'VariableName' && known.imports.has(text(state, owner)) ? known.imports.get(text(state, owner))
    : owner.name === 'MemberExpression' ? fullName(state, owner, known, depth + 1) : null;
  if (path && (python.modules[path] || results[path])) return `${path}.${text(state, property)}`;
  const type = typeOf(state, owner, known, depth + 1);
  return type ? `${type.replace(/^module:/, '')}.${text(state, property)}` : null;
}

function membersOf(type, known) {
  if (!type) return null;
  if (type.startsWith('module:')) return python.modules[type.slice(7)];
  if (/^(class|itself):/.test(type)) return classMembers(known.classes, type.split(':')[1]);
  return python.types[type];
}

const readCode = state => ({ imports: imports(state), classes: classes(state) });

// ---------- explaining ----------
// Everything known about the name in this node, as [kind, how to call it, what it does], or null.
export function explain(state, node) {
  if (!node) return null;
  const known = readCode(state);
  if (node.name === 'PropertyName' || node.name === 'MemberExpression') {
    const member = node.name === 'PropertyName' ? node.parent : node;
    const property = member.getChild('PropertyName');
    if (!property) return null;
    return lookup(membersOf(typeOf(state, member.firstChild, known), known), text(state, property));
  }
  if (node.name !== 'VariableName') return null;
  const name = text(state, node);
  if (known.classes.has(name)) return known.classes.get(name).about;
  let mine = null;
  everyNode(state, ['FunctionDefinition'], item => {
    const [title, about] = functionOf(state, item) ?? [];
    if (title === name && item.parent.name !== 'Body') mine = about;
  });
  if (mine) return mine;
  const path = known.imports.get(name);
  if (path) return python.modules[path] ? ['m', '', `The ${path} module.`] : lookup(python.modules[path.slice(0, path.lastIndexOf('.'))], name);
  let assigned = false;
  everyNode(state, ['AssignStatement'], item => { assigned ||= text(state, item.firstChild) === name; });
  return assigned ? null : lookup(python.builtins, name);
}
const lookup = (names, name) => names && Object.hasOwn(names, name) ? names[name] : null;

// The small card with how to call something and what it does. Returns null if there is nothing to say.
export function explanationCard([, call, about]) {
  if (!call && !about) return null;
  const card = document.createElement('div');
  card.className = 'cm-about';
  for (const [tag, words] of [['code', call], ['p', about]]) {
    if (words) card.appendChild(document.createElement(tag)).textContent = words;
  }
  return card;
}

// ---------- suggesting ----------
const option = (label, about, boost = 0) => ({ label, type: kinds[about[0]], boost: boost + (about[3] ? 2 : 0), info: about[1] || about[2] ? () => explanationCard(about) : undefined });
const options = (names, boost) => Object.entries(names).filter(([name]) => !name.startsWith('_')).map(([name, about]) => option(name, about, boost));
const same = /^\w*$/;

const patterns = [
  ['def', 'def ${name}(${inputs}):\n    ${}', 'a function'],
  ['for', 'for ${item} in ${items}:\n    ${}', 'repeat for each item'],
  ['for range', 'for ${1:number} in range(${2:10}):\n    ${3}', 'repeat a number of times'],
  ['while', 'while ${condition}:\n    ${}', 'repeat while true'],
  ['if', 'if ${condition}:\n    ${}', 'do this only if'],
  ['if else', 'if ${condition}:\n    ${}\nelse:\n    ${}', 'one thing or the other'],
  ['class', 'class ${Name}:\n    def __init__(self, ${value}):\n        self.${value} = ${value}${}', 'a new type'],
  ['try', 'try:\n    ${}\nexcept ${ValueError}:\n    ${}', 'handle an error'],
  ['with open', 'with open(${"file.txt"}) as ${file}:\n    ${}', 'use a file'],
].map(([label, template, detail]) => snippetCompletion(template, { label, detail, type: 'keyword', boost: 3 }));
const keywords = python.keywords.map(label => ({ label, type: 'keyword', boost: 2 }));
const builtins = options(python.builtins, -1).map(item => /Error|Exception|Warning|Exit|Interrupt/.test(item.label) ? { ...item, boost: -20 } : item);
const modules = Object.keys(python.modules).map(label => ({ label, type: 'module' }));

// For a value of unknown type: names from the learner's own classes, then the most useful methods.
function guesses(known) {
  const found = new Map();
  for (const name of known.classes.keys()) for (const item of options(classMembers(known.classes, name), 5)) found.set(item.label, item);
  for (const type of ['str', 'list', 'dict']) {
    for (const item of options(python.types[type], -5)) if (!found.has(item.label)) found.set(item.label, { ...item, detail: type });
  }
  return [...found.values()];
}

export function suggest(context) {
  const { state, pos } = context;
  const inside = syntaxTree(state).resolveInner(pos, -1);
  if (inside.name === 'Comment' || /String$/.test(inside.name) && pos > inside.from && !(pos === inside.to && /["']$/.test(text(state, inside)) && inside.to - inside.from > 1)) return null;
  const line = state.doc.lineAt(pos);
  const before = line.text.slice(0, pos - line.from);
  const typed = before.match(/\w*$/)[0];
  const from = pos - typed.length;
  const lead = before.slice(0, before.length - typed.length);
  if (/^\d/.test(typed)) return null;

  const module = lead.match(/^\s*from\s+([\w.]+)\s+import\s+\(?(?:[\w\s]+,\s*)*$/);
  if (module) return python.modules[module[1]] ? { from, options: options(python.modules[module[1]]), validFor: same } : null;
  if (/^\s*(from|import)\s+(?:[\w.\s]+,\s*)*[\w.]*$/.test(lead)) {
    const start = line.from + before.search(/[\w.]*$/);
    return { from: start, options: modules, validFor: /^[\w.]*$/ };
  }
  if (lead.endsWith('.')) {
    if (/(^|[^\w.])\d+\.$/.test(lead)) return null;
    const known = readCode(state);
    let node = syntaxTree(state).resolveInner(from - 1, -1);
    while (node.parent && node.parent.to <= from - 1 && /^([)\]}]|ArgList|PropertyName|FormatReplacement|StringStart|StringContent|["'])$/.test(node.name)) node = node.parent;
    const type = typeOf(state, node, known);
    const names = membersOf(type, known);
    return { from, options: names ? options(names) : type ? [] : guesses(known), validFor: same };
  }
  // Nothing to suggest while inventing a new name, and nothing until something is typed.
  if (/\b(def|class|for|as|global|nonlocal|lambda)\s+$/.test(lead) || !typed && !context.explicit) return null;
  const local = localCompletionSource(context)?.options ?? [];
  const known = readCode(state);
  const mine = local.filter(item => item.label !== typed || syntaxTree(state).resolveInner(from, 1).parent?.name !== 'AssignStatement')
    .map(item => ({ ...item, boost: 10, info: () => {
      const about = known.classes.get(item.label)?.about ?? explainName(state, item.label);
      return about ? explanationCard(about) : null;
    } }));
  const names = new Set(mine.map(item => item.label));
  const ready = lead.trim() ? [] : patterns; // whole blocks only make sense at the start of a line
  for (const item of ready) names.add(item.label);
  return { from, options: [...mine, ...ready, ...[...keywords, ...builtins].filter(item => !names.has(item.label))], validFor: same };
}

function explainName(state, name) {
  let about = null;
  everyNode(state, ['FunctionDefinition'], node => {
    const [title, found] = functionOf(state, node) ?? [];
    if (title === name) about = found;
  });
  const path = imports(state).get(name);
  return about ?? (path ? lookup(python.modules[path.slice(0, path.lastIndexOf('.'))], name) : null);
}

// The call the cursor is inside, so its brackets can be explained: { pos, about } or null.
export function currentCall(state) {
  const { head } = state.selection.main;
  for (let node = syntaxTree(state).resolveInner(head, -1); node; node = node.parent) {
    if (node.name === 'ArgList' && node.parent.name === 'CallExpression' && head > node.from && (head < node.to || text(state, node).at(-1) !== ')')) {
      const about = explain(state, node.parent.firstChild);
      return about?.[1] ? { pos: node.parent.from, about } : null;
    }
    if (/Body|Lambda/.test(node.name)) return null;
  }
  return null;
}
