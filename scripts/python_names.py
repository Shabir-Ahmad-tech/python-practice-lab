"""Writes web/python-names.js: what the code editor suggests and explains. Run: python -B scripts/python_names.py"""
import builtins
import collections
import datetime
import importlib
import inspect
import io
import json
import keyword
import pathlib
import re
import sqlite3
from pathlib import Path

# Modules the lessons use. Their public names are suggested after "math." and "from math import".
MODULES = '''abc argparse asyncio base64 bisect collections concurrent.futures configparser contextlib copy csv dataclasses datetime
decimal enum fractions functools hashlib heapq hmac io ipaddress itertools json logging math operator os os.path pathlib random re
secrets shlex sqlite3 statistics string struct sys textwrap threading time timeit tomllib types typing unicodedata unittest
unittest.mock urllib.parse zlib'''.split()

TYPES = {
    'str': str, 'list': list, 'dict': dict, 'set': set, 'tuple': tuple, 'bytes': bytes, 'file': io.TextIOWrapper, 'Path': pathlib.Path,
    'datetime': datetime.datetime, 'date': datetime.date, 'timedelta': datetime.timedelta, 'Counter': collections.Counter,
    'deque': collections.deque, 'defaultdict': collections.defaultdict, 'Connection': sqlite3.Connection, 'Cursor': sqlite3.Cursor,
    'Match': re.Match, 'Pattern': re.Pattern,
}

# On this computer's Python but not in the one that runs in the browser, so never suggested.
MISSING = {owner: set(names.split()) for owner, names in {
    'heapq': 'heapify_max heappop_max heappush_max heappushpop_max heapreplace_max',
    'functools': 'Placeholder',
    'typing': 'evaluate_forward_ref',
    'Path': 'copy copy_into info move move_into',
    'io': 'Reader Writer',
    'date': 'strptime',
    'asyncio': 'IocpProactor ProactorEventLoop capture_call_graph format_call_graph future_add_to_awaited_by '
               'future_discard_from_awaited_by print_call_graph FrameCallGraphEntry FutureCallGraph',
    'concurrent.futures': 'InterpreterPoolExecutor',
    'configparser': 'InvalidWriteError UnnamedSectionDisabledError',
    'decimal': 'IEEEContext IEEE_CONTEXT_MAX_BITS',
    'hashlib': 'pbkdf2_hmac',
    'operator': 'is_none is_not_none',
    'os': 'get_handle_inheritable get_terminal_size lchmod link listdrives listmounts listvolumes readinto reload_environ '
          'set_handle_inheritable startfile',
    'os.path': 'ALLOW_MISSING isreserved',
    'sys': 'dllhandle getwindowsversion is_remote_debug_enabled remote_exec winver',
    'threading': 'get_native_id',
    'time': 'thread_time thread_time_ns',
}.items()}

# Clearer words for what beginners meet first: name: (how to call it, what it does).
PLAIN = {
    'print': ('print(value, ..., sep=" ", end="\\n")', 'Shows values on the screen.'),
    'input': ('input(prompt="")', 'Asks the user to type something and gives it back as text.'),
    'len': ('len(value)', 'Counts the items in a list, or the characters in text.'),
    'range': ('range(start, stop, step)', 'Whole numbers from start up to, but not including, stop.'),
    'int': ('int(value)', 'Turns text or a decimal into a whole number.'),
    'float': ('float(value)', 'Turns text or a whole number into a decimal number.'),
    'str': ('str(value)', 'Turns any value into text.'),
    'bool': ('bool(value)', 'True or False. Empty values and zero are False.'),
    'list': ('list(items)', 'Makes a list from other items.'),
    'dict': ('dict(key=value)', 'Makes a dictionary of keys and values.'),
    'set': ('set(items)', 'Makes a set, which keeps each item only once.'),
    'tuple': ('tuple(items)', 'Makes a tuple: a list that can’t change.'),
    'type': ('type(value)', 'Tells you what kind of value something is.'),
    'sum': ('sum(numbers)', 'Adds all the numbers together.'),
    'min': ('min(values)', 'The smallest value.'),
    'max': ('max(values)', 'The largest value.'),
    'abs': ('abs(number)', 'The distance from zero, so never negative.'),
    'round': ('round(number, digits)', 'Rounds a number to this many decimal places.'),
    'sorted': ('sorted(items, key=None, reverse=False)', 'A new list with the items in order.'),
    'reversed': ('reversed(items)', 'Goes through the items from last to first.'),
    'enumerate': ('enumerate(items, start=0)', 'Goes through items together with their position.'),
    'zip': ('zip(first, second)', 'Goes through two or more lists side by side.'),
    'map': ('map(function, items)', 'Uses a function on every item.'),
    'filter': ('filter(function, items)', 'Keeps only the items where the function says True.'),
    'any': ('any(items)', 'True if at least one item is true.'),
    'all': ('all(items)', 'True if every item is true.'),
    'open': ('open(path, mode="r", encoding=None)', 'Opens a file. Use it with "with" so it closes by itself.'),
    'isinstance': ('isinstance(value, type)', 'Checks whether a value is of this type.'),
    'super': ('super()', 'Reaches the methods of the parent class.'),
    'str.upper': ('upper()', 'A copy in CAPITAL letters.'),
    'str.lower': ('lower()', 'A copy in small letters.'),
    'str.title': ('title()', 'A copy With Each Word Capitalised.'),
    'str.capitalize': ('capitalize()', 'A copy with only the first letter capital.'),
    'str.strip': ('strip()', 'A copy without spaces at the start and end.'),
    'str.split': ('split(separator)', 'Cuts the text into a list, at spaces unless you say otherwise.'),
    'str.join': ('join(items)', 'Glues a list of texts together, with this text between them.'),
    'str.replace': ('replace(old, new)', 'A copy with old replaced by new.'),
    'str.find': ('find(text)', 'The position of the text, or -1 if it isn’t there.'),
    'str.count': ('count(text)', 'How many times the text appears.'),
    'str.startswith': ('startswith(text)', 'True if it begins with this text.'),
    'str.endswith': ('endswith(text)', 'True if it ends with this text.'),
    'str.isdigit': ('isdigit()', 'True if every character is a digit.'),
    'list.append': ('append(item)', 'Adds one item to the end.'),
    'list.extend': ('extend(items)', 'Adds every item of another list to the end.'),
    'list.insert': ('insert(position, item)', 'Puts an item at this position.'),
    'list.remove': ('remove(item)', 'Removes the first item that equals this one.'),
    'list.pop': ('pop(position)', 'Takes out an item and gives it to you. The last one unless you say otherwise.'),
    'list.sort': ('sort(key=None, reverse=False)', 'Puts this list in order. It gives back nothing.'),
    'list.reverse': ('reverse()', 'Turns this list around. It gives back nothing.'),
    'list.index': ('index(item)', 'The position of the first item that equals this one.'),
    'list.count': ('count(item)', 'How many times the item appears.'),
    'list.clear': ('clear()', 'Removes every item.'),
    'list.copy': ('copy()', 'A separate copy of the list.'),
    'dict.get': ('get(key, default=None)', 'The value for a key, or the default if the key is missing.'),
    'dict.keys': ('keys()', 'All the keys.'),
    'dict.values': ('values()', 'All the values.'),
    'dict.items': ('items()', 'Every key together with its value.'),
    'dict.pop': ('pop(key, default)', 'Removes a key and gives you its value.'),
    'dict.update': ('update(other)', 'Adds or replaces keys from another dictionary.'),
    'dict.setdefault': ('setdefault(key, default)', 'The value for a key, added first if it is missing.'),
    'set.add': ('add(item)', 'Adds an item, if it isn’t there already.'),
    'set.remove': ('remove(item)', 'Removes an item. An error if it isn’t there.'),
    'set.discard': ('discard(item)', 'Removes an item if it is there.'),
    'random.randint': ('randint(a, b)', 'A random whole number from a to b, both included.'),
    'random.choice': ('choice(items)', 'One item picked at random.'),
    'random.shuffle': ('shuffle(items)', 'Mixes up a list. It gives back nothing.'),
    'random.random': ('random()', 'A random decimal number from 0 up to 1.'),
    'math.sqrt': ('sqrt(number)', 'The square root.'),
    'math.floor': ('floor(number)', 'Rounds down to a whole number.'),
    'math.ceil': ('ceil(number)', 'Rounds up to a whole number.'),
    'math.pi': ('', 'The number π, about 3.14159.'),
    'json.dumps': ('dumps(value, indent=None)', 'Turns a Python value into JSON text.'),
    'json.loads': ('loads(text)', 'Turns JSON text into a Python value.'),
    'time.sleep': ('sleep(seconds)', 'Waits for this many seconds.'),
}


def signature(name, value):
    try:
        found = inspect.signature(value)
    except (TypeError, ValueError):
        return ''
    shown = []
    for parameter in found.parameters.values():
        if parameter.name in ('self', 'cls') and not shown:
            continue
        star = {inspect.Parameter.VAR_POSITIONAL: '*', inspect.Parameter.VAR_KEYWORD: '**'}.get(parameter.kind, '')
        default = '' if parameter.default is inspect.Parameter.empty else f'={parameter.default!r}'
        if len(default) > 24 or ' at 0x' in default or '<' in default:
            default = '=…'
        shown.append(star + parameter.name + default)
    text = f'{name}({", ".join(shown)})'
    return text if len(text) <= 110 else text[:text.rindex(',', 0, 104)] + ', …)'


def first_sentence(value):
    text = re.sub(r'\s+', ' ', (inspect.getdoc(value) or '').split('\n\n')[0]).strip()
    if re.match(r'\w+\(', text) or text.startswith('Built-in immutable'):
        return ''
    text = re.split(r'(?<=[a-z)\]])\. ', text)[0].rstrip('.')
    return '' if not text else text + '.' if len(text) <= 130 else text[:text.rindex(' ', 0, 126)] + ' …'


def describe(owner, name, value):
    """[kind, how to call it, what it does]: f is a function, c a class, m a module, and v any other value."""
    kind = 'c' if inspect.isclass(value) else 'm' if inspect.ismodule(value) else 'f' if callable(value) else 'v'
    if f'{owner}.{name}' in PLAIN or owner == '' and name in PLAIN:
        return [kind, *PLAIN[f'{owner}.{name}' if owner else name], 1]  # the 1 puts it near the top
    documented = kind in 'fcm' or isinstance(value, property) or inspect.isdatadescriptor(value)
    return [kind, signature(name, value) if kind in 'fc' else '', first_sentence(value) if documented else '']


def members(owner, value):
    names = getattr(value, '__all__', None) if inspect.ismodule(value) else None
    if names is None:
        names = [name for name in dir(value) if not (inspect.ismodule(value) and inspect.ismodule(getattr(value, name)) and f'{owner}.{name}' not in MODULES)]
    skip = MISSING.get(owner, set())
    return {name: describe(owner, name, inspect.getattr_static(value, name) if owner in TYPES and isinstance(inspect.getattr_static(value, name), property) else getattr(value, name))
            for name in sorted(names) if not re.match(r'_|O_|P_|EX_|SQLITE_', name) and name not in skip and hasattr(value, name)}


def main():
    hidden = {'copyright', 'credits', 'exit', 'license', 'quit', 'aiter', 'anext', 'breakpoint', 'compile', 'memoryview', 'WindowsError'}
    data = {
        'keywords': keyword.kwlist + ['match', 'case'],
        'builtins': {name: describe('', name, getattr(builtins, name)) for name in dir(builtins) if not name.startswith('_')
                     and name not in hidden and name not in keyword.kwlist},
        'types': {name: members(name, value) for name, value in TYPES.items()},
        'modules': {name: members(name, importlib.import_module(name)) for name in MODULES},
    }
    target = Path(__file__).resolve().parents[1] / 'web' / 'python-names.js'
    target.write_text('// Written by scripts/python_names.py. Each name has its kind, how to call it, and what it does.\n'
                      f'export const python = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};\n', encoding='utf-8', newline='\n')
    print(f'{target.name}: {target.stat().st_size // 1024} KB, {sum(map(len, data["modules"].values()))} module names')


if __name__ == '__main__':
    main()
