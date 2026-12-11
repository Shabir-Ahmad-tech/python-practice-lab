// Turns Python's error messages into plain English for beginners. It only reads the message and
// the learner's code, so it works instantly and never guesses beyond what Python reported.

// Python's report without the lines about how this site runs code.
export function cleanError(error) {
  const kept = [];
  let internal = false;
  for (const line of String(error ?? '').replace(/^PythonError: /, '').split('\n')) {
    if (/^ {2}File "/.test(line)) internal = /^ {2}File "[^"]*[\\/]_pyodide[\\/]/.test(line);
    else if (!/^ /.test(line)) internal = false;
    if (!internal) kept.push(line.replace(/^( {2}File )"<exec>"/, '$1"your code"'));
  }
  return kept.join('\n').trim();
}

const nameOf = { str: 'text', int: 'a whole number', float: 'a decimal number', list: 'a list', dict: 'a dictionary', tuple: 'a tuple',
  set: 'a set', bool: 'True or False', NoneType: '`None` (nothing)', function: 'a function', range: 'a range' };
const kindOf = type => nameOf[type] ?? `a \`${type}\` object`;
const capital = text => text[0].toUpperCase() + text.slice(1);
const nothing = 'This often happens when a function has no `return`, or when you save the result of something like `.sort()`, `.append()`, or `print()`, which give back nothing.';

// One letter missing, extra, or different, or two neighbours swapped.
function nearlySame(a, b) {
  if (a.toLowerCase() === b.toLowerCase()) return true;
  let start = 0;
  while (start < a.length && a[start] === b[start]) start++;
  const [x, y] = [a.slice(start), b.slice(start)];
  return x.slice(1) === y || x === y.slice(1) || x.slice(1) === y.slice(1) || (x.length > 1 && x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2));
}

const words = code => new Set(code.match(/[A-Za-z_]\w*/g) ?? []);

// Each rule: [pattern for the message, what it means]. The first match wins.
const rules = {
  NameError: [
    [/name '(.+?)' is not defined\. Did you forget to import '(.+?)'/, ([, , module]) => ['A module is missing', `\`${module}\` has to be imported first. Put \`import ${module}\` at the top of your code.`]],
    [/name '(.+?)' is not defined(?:\. Did you mean: '(.+?)')?/, ([, name, guess], { code, source }) => {
      // Python also suggests loosely similar words, such as help for hello. Only pass on close ones.
      if (guess && (nearlySame(name, guess) || (name.length > 3 && words(code).has(guess)))) {
        return ['A name is misspelled', `Python doesn’t know \`${name}\`. Did you mean \`${guess}\`?${name.toLowerCase() === guess.toLowerCase() ? ' Capital letters matter in Python.' : ''}`];
      }
      const text = new RegExp(`print\\(\\s*${name}\\s*\\)`).test(source) ? ` If you want to show the word itself, put quotes around it: \`"${name}"\`.` : '';
      return ['Python doesn’t know this name', `\`${name}\` hasn’t been given a value yet. Create it on a line above this one, and check the spelling.${text}`];
    }],
  ],
  UnboundLocalError: [
    [/variable '(.+?)'/, ([, name]) => ['This variable has no value here yet', `Inside this function, \`${name}\` is used before it gets a value. Assigning to a name inside a function makes a new variable there. Pass \`${name}\` in as a parameter, or give it a value first.`]],
  ],
  IndentationError: [
    [/expected an indented block after (?:'(.+?)' statement|(.+?)) on line (\d+)/, ([, keyword, other, line]) => ['This line needs to be indented', `The ${keyword ? `\`${keyword}\`` : other} on line ${line} needs something inside it. Add 4 spaces at the start of this line.`]],
    [/unexpected indent/, () => ['There are extra spaces at the start', 'This line is pushed in, but nothing above it starts a block. Remove the spaces at the start of the line.']],
    [/unindent does not match/, () => ['The indentation doesn’t line up', 'This line’s spaces don’t match any line above it. Lines in the same block need exactly the same number of spaces. Use 4 for each level.']],
  ],
  TabError: [[/./, () => ['Tabs and spaces are mixed', 'Some lines start with a tab and others with spaces. They can look the same, but Python treats them differently. Delete the space at the start of this line and type spaces instead.']]],
  SyntaxError: [
    [/expected ':'/, () => ['A colon is missing', 'Lines that start with `if`, `for`, `while`, `def`, `else`, and similar words must end with a colon `:`.']],
    [/'(.)' was never closed/, ([, open]) => ['A bracket is never closed', `This \`${open}\` has no matching \`${{ '(': ')', '[': ']', '{': '}' }[open]}\`. Count the brackets on this line and add the missing one.`]],
    [/unmatched '(.)'/, ([, close]) => ['There is an extra bracket', `This \`${close}\` doesn’t match an opening bracket. Remove it, or add the missing opening one.`]],
    [/closing parenthesis '(.)' does not match opening parenthesis '(.)'/, ([, close, open]) => ['The brackets don’t match', `You opened with \`${open}\` but closed with \`${close}\`. Use the matching pair.`]],
    [/unterminated (?:triple-quoted )?(f-)?string literal/, () => ['A quote is missing', 'Text must start and end with the same kind of quote. Add the missing quote at the end of the text.']],
    [/f-string: expecting '}'/, () => ['A curly bracket is missing', 'Inside an f-string, every `{` needs a matching `}`.']],
    [/Missing parentheses in call to 'print'/, () => ['print needs brackets', 'Write `print("hi")` with round brackets. Code without them is from an old version of Python.']],
    [/Maybe you meant '==' /, () => ['One equals sign or two?', 'A single `=` stores a value. To compare two values, use `==`. If you meant to store a value, the variable name goes on the left.']],
    [/cannot assign to/, () => ['The left side must be a name', 'To store a value, put the variable name on the left and the value on the right, like `age = 5`.']],
    [/Perhaps you forgot a comma/, () => ['Something is missing between two values', 'Look for a missing comma between items, or a missing `+` or quote.']],
    [/'(return|yield|await|break|continue)' .*outside|'(break|continue)' not properly in loop/, ([, first, second]) => {
      const word = first ?? second;
      return [`\`${word}\` is in the wrong place`, /break|continue/.test(word) ? `\`${word}\` only works inside a loop. Check that it’s indented under a \`for\` or \`while\`.` : `\`${word}\` only works inside a function. Check that it’s indented under a \`def\`.`];
    }],
    [/invalid (?:non-printable )?character/, () => ['Python can’t read a character', 'This can happen when code is copied from a website or document. Retype the quotes, dashes, and spaces on this line.']],
    [/invalid decimal literal/, () => ['A name can’t start with a number', 'Variable names must start with a letter or `_`. Use `player1`, not `1player`.']],
    [/invalid syntax/, (match, { source }) => {
      const start = source.trim().match(/^(else|elif|except|finally)\b/)?.[1];
      if (start) return [`\`${start}\` has nothing to belong to`, `\`${start}\` must line up with ${start === 'else' || start === 'elif' ? 'an `if`' : 'a `try`'} above it. Check the indentation, and that no other line sits between the two blocks.`];
      const reserved = source.match(/^\s*(False|None|True|and|as|assert|async|await|break|class|continue|def|del|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)\s*=/)?.[1];
      if (reserved) return ['This name is reserved', `\`${reserved}\` is a word Python uses itself, so it can’t be a variable name. Choose another name, such as \`${reserved.toLowerCase()}_name\`.`];
      return ['Python can’t read this line', 'Something is missing or out of place. Check for an unfinished calculation, a missing bracket, quote, or comma, and look at the end of the line above too.'];
    }],
    [/./, () => ['Python can’t read this line', 'Check the brackets, quotes, colons, and commas on this line and the line above.']],
  ],
  TypeError: [
    [/can only concatenate str \(not "(.+?)"\)/, ([, type]) => ['Text and another type don’t join', `You’re using \`+\` to join text to ${kindOf(type)}. Use an f-string like \`f"Age: {age}"\`, or turn the value into text with \`str(...)\`.`]],
    [/can only concatenate (\w+) \(not "(.+?)"\)/, ([, left, right]) => ['These can’t be joined', `\`+\` can join ${kindOf(left)} only to another of the same kind, not to ${kindOf(right)}.`]],
    [/unsupported operand type\(s\) for (.+?): '(.+?)' and '(.+?)'/, ([, sign, left, right]) => [`\`${sign}\` doesn’t work here`, left === 'NoneType' || right === 'NoneType' ? `One of the two values is \`None\` (nothing). ${nothing}`
      : `You’re using \`${sign}\` with ${kindOf(left)} and ${kindOf(right)}.${[left, right].includes('str') ? ' If the text is really a number, convert it with `int(...)` or `float(...)` first.' : ''}`]],
    [/can't multiply sequence by non-int of type '(.+?)'/, () => ['These can’t be multiplied', 'You can repeat text or a list only with a whole number. If your values are numbers stored as text, convert them with `int(...)` or `float(...)` first.']],
    [/'(.+?)' not supported between instances of '(.+?)' and '(.+?)'/, ([, sign, left, right]) => ['These can’t be compared', `\`${sign}\` can’t compare ${kindOf(left)} with ${kindOf(right)}.${[left, right].includes('str') ? ' Remember that `input()` always gives you text, so convert it with `int(...)` first.' : ''}`]],
    [/'(.+?)' object is not callable/, ([, type], { source }) => {
      const called = source.match(/([A-Za-z_]\w*)\s*\(/)?.[1];
      return ['This isn’t a function', `Round brackets \`()\` run a function, but this is ${kindOf(type)}. ${called && /^(print|list|str|sum|max|min|len|input|int|dict|set|range|type)$/.test(called) ? `Your code probably has a variable named \`${called}\`, which hides Python’s own \`${called}()\`. Rename the variable.` : 'For an item in a list, use square brackets `[]`. To multiply, use `*`.'}`];
    }],
    [/'NoneType' object is not (subscriptable|iterable)|object of type 'NoneType' has no len/, () => ['This value is None', `The value is \`None\` (nothing), so there’s nothing to look inside. ${nothing}`]],
    [/'(.+?)' object is not subscriptable/, ([, type]) => ['Square brackets don’t work here', `Square brackets \`[]\` pick an item out of a list, dictionary, or text, but this is ${kindOf(type)}.`]],
    [/'(.+?)' object is not iterable/, ([, type]) => ['There’s nothing to loop over', `Python needs a group of items here, such as a list or text, but this is ${kindOf(type)}.${type === 'int' ? ' To repeat something a number of times, use `range(...)`.' : ''}`]],
    [/object of type '(.+?)' has no len/, ([, type]) => ['This has no length', `\`len()\` counts items in a list or letters in text, but this is ${kindOf(type)}.`]],
    [/(.+?)\(\) missing (\d+) required (?:positional|keyword-only) arguments?: (.+)/, ([, name, count, names]) => ['A value is missing', `\`${name}()\` needs ${count === '1' ? 'one more value' : `${count} more values`}: ${names.replace(/'(.+?)'/g, '`$1`')}. Add ${count === '1' ? 'it' : 'them'} inside the brackets when you call it.`]],
    [/(\w+)\.(\w+)\(\) takes 0 positional arguments but 1 was given/, ([, , method]) => ['This method needs self', `Methods in a class need \`self\` as their first parameter: \`def ${method}(self):\`.`]],
    [/(.+?)\(\) takes (.+?) positional arguments? but (\d+) (?:was|were) given/, ([, name, takes, given], { error }) => ['Too many values', `\`${name}()\` accepts ${takes.replace(/^0$/, 'no values').replace(/^1$/, '1 value').replace(/^(from .+|[2-9]|\d\d+)$/, '$1 values')}, but got ${given}.${/\.\w+\(\) takes/.test(error) ? ' For a method, Python counts the object itself as the first one.' : ''}`]],
    [/(.+?)\(\) got an unexpected keyword argument '(.+?)'/, ([, name, argument]) => ['That parameter doesn’t exist', `\`${name}()\` has no parameter called \`${argument}\`. Check the spelling where the function is defined.`]],
    [/(list|string|tuple) indices must be integers(?: or slices)?, not '?(\w+)/, ([, type, given]) => ['The position must be a whole number', `Items in ${type === 'string' ? 'text' : `a ${type}`} are picked by position, such as \`[0]\`, but you used ${kindOf(given)}.${given === 'str' ? ' Only dictionaries are looked up with text.' : ''}`]],
    [/'(str|tuple)' object does not support item assignment/, ([, type]) => [`${type === 'str' ? 'Text' : 'A tuple'} can’t be changed in place`, type === 'str' ? 'Build new text instead, for example with `.replace(...)` or by joining pieces together.' : 'Use a list if you need to change the items.']],
    [/unhashable type: '(.+?)'/, ([, type]) => ['This can’t be a key', `${capital(kindOf(type))} can change, so it can’t be a dictionary key or go in a set. Use text, a number, or a tuple.`]],
  ],
  ValueError: [
    [/invalid literal for int\(\) with base 10: '(.*)'/, ([, text]) => ['This text isn’t a whole number', /^\s*-?\d+\.\d+\s*$/.test(text) ? `\`int()\` can’t read the decimal number \`"${text}"\`. Use \`float(...)\` instead.` : text.trim() ? `\`int()\` got \`"${text}"\`, which it can’t turn into a number. Check where that text comes from.` : '`int()` got empty text. Check where that text comes from.']],
    [/could not convert string to float: '(.*)'/, ([, text]) => ['This text isn’t a number', `\`float()\` got \`"${text}"\`, which it can’t turn into a number.`]],
    [/too many values to unpack \(expected (\d+)/, ([, count]) => ['More values than names', `There are ${count} names on the left, but more values on the right. Use the same number of each.`]],
    [/not enough values to unpack \(expected (?:at least )?(\d+), got (\d+)\)/, ([, count, got]) => ['Fewer values than names', `There are ${count} names on the left, but only ${got} ${got === '1' ? 'value' : 'values'} on the right. Use the same number of each.`]],
    [/list\.remove\(x\): x not in list|is not in list/, () => ['That item isn’t in the list', 'Check with `if item in my_list:` before you remove or look for it.']],
  ],
  IndexError: [[/(list|string|tuple)?.*index out of range/, () => ['That position doesn’t exist', 'Counting starts at 0, so a list of 3 items has positions 0, 1, and 2. Use `[-1]` for the last item, and check that the list isn’t empty.']]],
  KeyError: [[/([^]+)/, ([, key]) => ['That key isn’t in the dictionary', `There’s no key ${key.length < 60 ? `\`${key}\`` : 'like that'}. Check the spelling and capital letters, or use \`.get(...)\`, which gives \`None\` when a key is missing.`]]],
  AttributeError: [
    [/'NoneType' object has no attribute '(.+?)'/, ([, name]) => ['This value is None', `You’re using \`.${name}\` on \`None\` (nothing). ${nothing}`]],
    [/'list' object has no attribute '(push|add)'/, () => ['Lists use append', 'To add an item to the end of a list, use `.append(...)`.']],
    [/(?:'(.+?)' object|module '(.+?)'|type object '(.+?)') has no attribute '(.+?)'(?:\. Did you mean: '(.+?)')?/, ([, type, module, cls, name, guess]) => [`\`.${name}\` doesn’t exist`,
      `${module ? `The \`${module}\` module` : cls ? `The class \`${cls}\`` : capital(kindOf(type))} has nothing called \`${name}\`.${guess ? ` Did you mean \`${guess}\`?` : ' Check the spelling, and that the value is the type you expect.'}`]],
  ],
  ZeroDivisionError: [[/./, () => ['You divided by zero', 'Nothing can be divided by 0. Check the value after the `/`, `//`, or `%`, and use an `if` to skip the calculation when it’s 0.']]],
  ModuleNotFoundError: [[/No module named '(.+?)'/, ([, name]) => ['This module isn’t available', `Python can’t find \`${name}\`. Check the spelling. Some modules don’t work in the browser.`]]],
  ImportError: [[/cannot import name '(.+?)' from '(.+?)'/, ([, name, module]) => ['That name isn’t in the module', `\`${module}\` has nothing called \`${name}\`. Check the spelling and capital letters.`]]],
  FileNotFoundError: [[/No such file or directory: '(.+?)'/, ([, name]) => ['The file wasn’t found', `There’s no file called \`${name}\` here. Check the name, or create the file first with \`open("${name}", "w")\`.`]]],
  RecursionError: [[/./, () => ['The function never stops calling itself', 'Add a stopping case: an `if` that returns without calling the function again, and make sure each call gets closer to it.']]],
  EOFError: [[/./, () => ['There’s nothing to read', '`input()` waits for someone to type, but there’s no keyboard input here. Use a variable with a sample value instead.']]],
  AssertionError: [[/./, () => ['A check failed', 'An `assert` line expected something to be true, and it wasn’t. Compare the value you have with the value it expects.']]],
};

// Returns { title, text, line } or null when Python's own words are the best explanation.
export function explainError(error, code = '') {
  const lines = String(error ?? '').split('\n');
  let last = -1;
  let found;
  lines.forEach((line, index) => {
    const match = line.match(/^([A-Z]\w*)(?:: ([^]*))?$/);
    if (match && (Object.hasOwn(rules, match[1]) || /(?:Error|Exception)$/.test(match[1])) && match[1] !== 'PythonError') { last = index; found = match; }
  });
  if (!found) return null;
  const numbers = [...lines.slice(0, last).join('\n').matchAll(/^ {2}File "(?:<exec>|your code)", line (\d+)/gm)];
  const source = code.split('\n');
  const line = Number(numbers.at(-1)?.[1]) || null;
  const known = line && line <= source.length ? line : null;
  const message = found[2] ?? '';
  const context = { code, error: message, source: known ? source[known - 1] : '' };
  for (const [pattern, describe] of rules[found[1]] ?? []) {
    const match = (message || found[1]).match(pattern);
    if (match) {
      const [title, text] = describe(match, context);
      return { title, text, line: known };
    }
  }
  return null;
}
