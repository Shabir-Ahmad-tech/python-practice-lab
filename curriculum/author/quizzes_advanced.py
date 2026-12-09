"""Quizzes for days 37–48: five easy, five medium, then five hard questions per day.

Each entry is (question, correct answer, [three wrong answers], explanation[, code]).
The correct answer is listed first here; compile.py shuffles the choices. When code is
given, compile.py runs it and requires the printed output to equal the correct answer.
"""

from textwrap import dedent


def C(text):
    return dedent(text).strip('\n')


OUT = 'What does this code print?'

QUIZZES = {
    37: [
        ('Which built-in gets an iterator from a list?', 'iter()', ['next()', 'list()', 'yield'], 'iter() asks an iterable for its iterator.'),
        ('Which keyword turns a function into a generator function?', 'yield', ['return', 'async', 'lambda'], 'Any function containing yield returns a generator when called.'),
        ('What does calling a generator function do first?', 'Returns a generator object without running the body',
         ['Runs the body to the end', 'Raises StopIteration', 'Returns a list of every value'], 'The body starts only when the first value is requested.'),
        ('Which expression sums a million squares without building a list?', 'sum(n * n for n in range(10**6))',
         ['sum([n * n for n in range(10**6)])', 'sum(list(n * n for n in range(10**6)))', 'sum({n * n for n in range(10**6)})'], 'A generator expression produces one value at a time.'),
        ('What signals that an iterator has no more values?', 'It raises StopIteration', ['It returns None forever', 'It returns -1', 'It restarts from the beginning'],
         'for loops catch StopIteration to know when to stop.'),
        (OUT, '[0, 2, 4] []', ['[0, 2, 4] [0, 2, 4]', '[] []', '[0, 1, 2] []'], 'A generator expression is exhausted after one pass.',
         'gen = (n * 2 for n in range(3))\nprint(list(gen), list(gen))'),
        ('What does yield from items do inside a generator?', 'Yields each value of items in turn', ['Returns items as one list', 'Copies items into a tuple', 'Stops the generator early'],
         'It delegates to another iterable without an explicit loop.'),
        ('A class becomes iterable when it defines which method?', '__iter__', ['__len__', '__call__', '__repr__'], 'for loops call __iter__ to get an iterator.'),
        (OUT, '[1]', ['[1, 5]', '[5]', '[]'], 'A return value ends a generator but is not yielded.',
         C('''
            def g():
                yield 1
                return 5

            print(list(g()))
         ''')),
        ('Why is looping over a file object usually better than calling readlines()?', 'It reads lazily, one line at a time',
         ['It sorts the lines', 'It removes newline characters', 'It is the only way to read text files'], 'Lazy reading keeps memory use small for big files.'),
        (OUT, '[(1, 2), (3, 4)]', ['[(1, 1), (2, 2), (3, 3), (4, 4)]', '[(1, 2), (2, 3), (3, 4)]', '[]'],
         'Both arguments to zip share one iterator, so each pair takes two consecutive items.', 'it = iter([1, 2, 3, 4])\nprint(list(zip(it, it)))'),
        (OUT, '1 40', ['1 10', '4 40', '1 None'], 'send(4) resumes the generator and makes the paused yield expression evaluate to 4.',
         C('''
            def gen():
                x = yield 1
                yield x * 10

            g = gen()
            print(next(g), g.send(4))
         ''')),
        ('Which statement about iterables and iterators is true?', 'Every iterator is iterable: iter(it) returns it',
         ['Every iterable is an iterator', 'Lists are iterators', 'Iterators can be rewound with reset()'], 'Iterators implement __iter__ by returning themselves.'),
        (OUT, '[10, 20, 30, 40]', ['[10, 20, 30]', '[]', 'TypeError'], 'The generator reads the list lazily, after the append.',
         'nums = [1, 2, 3]\ngen = (n * 10 for n in nums)\nnums.append(4)\nprint(list(gen))'),
        ('What does any(n > 2 for n in values) do when the first value is 5?', 'Stops after checking the first value',
         ['Checks every value anyway', 'Builds a full list first', 'Raises an error'], 'any() short-circuits, and the generator produces nothing more.'),
    ],
    38: [
        ('What is a closure?', 'An inner function that remembers variables from its enclosing function',
         ['A function that closes files', 'A function with no parameters', 'A class with one method'], 'The captured variables stay alive with the inner function.'),
        ('What does @shout above def greet mean?', 'greet = shout(greet)', ['shout = greet(shout)', 'greet is called once when defined', 'shout is imported into greet'],
         'Decorator syntax passes the function to the decorator and rebinds the name.'),
        ('Why use functools.wraps in a decorator?', "To keep the original function's name and docstring",
         ['To make the wrapper run faster', 'To allow keyword arguments', 'To cache the result'], 'Without it, the wrapped function reports itself as wrapper.'),
        ('Which statement lets an inner function reassign a variable from its enclosing function?', 'nonlocal', ['global', 'static', 'outer'],
         'nonlocal targets the nearest enclosing function scope.'),
        ('Why does a wrapper usually accept *args and **kwargs?', 'So it can forward any arguments to the original function',
         ['Because decorators require exactly two parameters', 'To ignore the arguments', 'To convert arguments to strings'], 'The wrapper should not care about the signature it wraps.'),
        (OUT, '10 15', ['5 5', '10 10', '15 15'], 'Each closure captured its own factor.',
         C('''
            def make(factor):
                return lambda value: value * factor

            double, triple = make(2), make(3)
            print(double(5), triple(5))
         ''')),
        ('In @retry(times=3), what does retry(times=3) return?', 'The decorator that receives the function', ['The wrapped function', 'The number 3', 'None'],
         'A decorator with arguments needs one extra layer.'),
        (OUT, '3', ['1', '0', 'UnboundLocalError'], 'nonlocal makes each call update the same captured count.',
         C('''
            def counter():
                count = 0
                def step():
                    nonlocal count
                    count += 1
                    return count
                return step

            tick = counter()
            tick(); tick()
            print(tick())
         ''')),
        ('When two decorators are stacked, which is applied to the function first?', 'The one closest to def', ['The top one', 'They are applied together', 'Whichever is shorter'],
         'Decorators apply bottom-up; the top one wraps the result.'),
        ('What is a good use for a decorator?', 'Adding logging or timing around many functions', ['Declaring a variable type', 'Creating a list', 'Importing a module'],
         'Decorators add cross-cutting behaviour without editing each function.'),
        (OUT, '[2, 2, 2]', ['[0, 1, 2]', '[0, 0, 0]', '[1, 2, 3]'], 'Each lambda looks up i when it is called, after the loop has finished with i = 2.',
         'funcs = [lambda: i for i in range(3)]\nprint([f() for f in funcs])'),
        ('How do you fix the late-binding loop problem in [lambda: i for i in range(3)]?', 'Bind the current value with a default: lambda i=i: i',
         ['Use global i', 'Use nonlocal i', 'Call the lambda twice'], 'Default values are evaluated when the lambda is created.'),
        (OUT, '<b><i>hi</i></b>', ['<i><b>hi</b></i>', '<b>hi</b>', 'hi'], 'italic wraps first; bold wraps that result.',
         C('''
            def bold(f):
                return lambda: f'<b>{f()}</b>'

            def italic(f):
                return lambda: f'<i>{f()}</i>'

            @bold
            @italic
            def text():
                return 'hi'

            print(text())
         ''')),
        (OUT, 'wrapper', ['shout', 'greet', 'None'], 'Without functools.wraps the decorated function takes the wrapper’s name.',
         C('''
            def shout(func):
                def wrapper():
                    return func().upper()
                return wrapper

            @shout
            def greet():
                return 'hi'

            print(greet.__name__)
         ''')),
        ('When does the code in a decorator body (outside the wrapper) run?', 'Once, when the decorated function is defined', ['Every time the function is called', 'Only when an error occurs', 'Never'],
         'Decoration happens at definition time; only the wrapper runs on each call.'),
    ],
    39: [
        ('What does a with statement guarantee?', 'Cleanup runs when the block ends, even after an exception',
         ['The block never raises errors', 'The block runs twice', 'Variables inside are deleted'], 'That is the purpose of context managers.'),
        ('Which two methods make a class usable in a with statement?', '__enter__ and __exit__', ['__init__ and __del__', '__open__ and __close__', '__start__ and __stop__'],
         'Python calls them at the start and end of the block.'),
        ('What is bound by as in with open(path) as file?', 'The value returned by __enter__', ['The value returned by __exit__', 'The path string', 'Always None'],
         'For files, __enter__ returns the file itself.'),
        ('Which decorator turns a generator into a context manager?', 'contextlib.contextmanager', ['functools.wraps', 'staticmethod', 'property'],
         'The code before yield is setup and after yield is cleanup.'),
        ('What does contextlib.suppress(KeyError) do?', 'Ignores KeyError raised inside the block', ['Raises KeyError on purpose', 'Deletes missing keys', 'Logs every KeyError'],
         'Other exceptions still propagate.'),
        ('What should __exit__ return to let an exception continue to the caller?', 'False or None', ['True', 'The exception', 'self'],
         'Returning True suppresses the exception.'),
        (OUT, 'open\nbody\nclose', ['open\nclose\nbody', 'body\nopen\nclose', 'open\nbody'], '__enter__ runs first and __exit__ runs last.',
         C('''
            class Box:
                def __enter__(self):
                    print('open')
                def __exit__(self, *details):
                    print('close')

            with Box():
                print('body')
         ''')),
        ('In a @contextmanager generator, why put the cleanup after yield in a finally block?', 'So it runs even if the with-block raises',
         ['yield cannot appear outside finally', 'It makes the generator reusable', 'finally runs before yield'], 'An exception is thrown into the generator at the yield.'),
        ('In which order does ExitStack clean up the contexts you entered?', 'Reverse order of entry', ['Order of entry', 'Random order', 'Alphabetical order'],
         'Like nested with-blocks, last in is first out.'),
        ('Which is the safest way to make sure a file is closed?', 'with open(path) as file:', ['file = open(path) and hope', 'del file', 'file.flush()'],
         'with closes it on every exit path.'),
        (OUT, 'handled\nafter', ['after', 'handled', 'ValueError'], '__exit__ returned True, so the error was suppressed.',
         C('''
            class Guard:
                def __enter__(self):
                    return self
                def __exit__(self, exc_type, exc, tb):
                    if exc_type:
                        print('handled')
                    return True

            with Guard():
                raise ValueError('x')
            print('after')
         ''')),
        (OUT, 'restored: False', ['restored: True', 'KeyError', 'restored: None'], 'finally restores the old value even though the block raised.',
         C('''
            from contextlib import contextmanager

            settings = {'debug': False}

            @contextmanager
            def debug_mode():
                settings['debug'] = True
                try:
                    yield
                finally:
                    settings['debug'] = False

            try:
                with debug_mode():
                    raise RuntimeError
            except RuntimeError:
                pass
            print('restored:', settings['debug'])
         ''')),
        (OUT, 'a b\nclose b\nclose a', ['a b\nclose a\nclose b', 'close a\nclose b\na b', 'a b'], 'ExitStack unwinds in reverse order.',
         C('''
            from contextlib import ExitStack

            class R:
                def __init__(self, name):
                    self.name = name
                def __enter__(self):
                    return self.name
                def __exit__(self, *details):
                    print('close', self.name)

            with ExitStack() as stack:
                names = [stack.enter_context(R(n)) for n in 'ab']
                print(*names)
         ''')),
        ('What does __exit__ receive as its three extra arguments after an exception?', 'The exception type, the exception, and the traceback',
         ['Three None values', 'The return value of __enter__ three times', 'The file, the mode, and the encoding'], 'They describe the exception that ended the block.'),
        ('Why is os.replace useful for an atomic file write?', 'It swaps the finished temporary file into place in one step',
         ['It compresses the file', 'It appends to the original file', 'It locks the file forever'], 'Readers see either the old file or the complete new one.'),
    ],
    40: [
        ('Which call runs the parent class version of a method?', 'super().method()', ['parent.method()', 'self.parent()', 'base()'], 'super() finds the next class in the method resolution order.'),
        ('Which method does print(obj) use first?', '__str__', ['__repr__', '__print__', '__format__'], 'print() uses __str__, falling back to __repr__.'),
        ('Which method makes a + b work for your objects?', '__add__', ['__plus__', '__sum__', '__concat__'], 'Operators map to special methods.'),
        ('What does @property let you do?', 'Run code when an attribute is read, using attribute syntax', ['Make a method static', 'Delete an attribute', 'Copy an object'],
         'Callers write obj.area, not obj.area().'),
        ('What does isinstance(savings, Account) return when Savings inherits from Account?', 'True', ['False', 'Account', 'TypeError'],
         'Instances of a subclass are also instances of the parent.'),
        (OUT, '[P(1), P(2), P(3)]', ['[P(3), P(1), P(2)]', 'TypeError', '[3, 1, 2]'], '__lt__ lets sorted() compare the objects, and lists display items with __repr__.',
         C('''
            class P:
                def __init__(self, v):
                    self.v = v
                def __lt__(self, other):
                    return self.v < other.v
                def __repr__(self):
                    return f'P({self.v})'

            print(sorted([P(3), P(1), P(2)]))
         ''')),
        ('Which methods are enough for len(), indexing, and for loops on a container class?', '__len__ and __getitem__', ['__init__ and __str__', '__iter__ only', '__eq__ and __hash__'],
         'Python falls back to __getitem__ for iteration.'),
        ('Why do alternative constructors use @classmethod and cls(...)?', 'So they also build the right type for subclasses',
         ['Because __init__ cannot take arguments', 'To make them private', 'To avoid using self'], 'cls is whichever class the method was called on.'),
        (OUT, 'False', ['True', 'TypeError', 'None'], 'Without __eq__, == compares identity, and these are two different objects.',
         C('''
            class Money:
                def __init__(self, cents):
                    self.cents = cents

            print(Money(5) == Money(5))
         ''')),
        ('What is a good __repr__ for a Point(1, 2)?', 'Point(1, 2)', ['A point', '<object>', '1'], 'An ideal repr looks like code that recreates the object.'),
        ('If you define __eq__ for objects you want to put in a set, what else must you define?', '__hash__, consistent with __eq__', ['__lt__', '__len__', '__iter__'],
         'Defining __eq__ alone makes instances unhashable.'),
        (OUT, 'B A', ['A B', 'B', 'A A'], 'B.hello runs first and then calls the parent version through super().',
         C('''
            class A:
                def hello(self):
                    return 'A'

            class B(A):
                def hello(self):
                    return 'B ' + super().hello()

            print(B().hello())
         ''')),
        (OUT, 'rejected 20', ['20 rejected', '80', 'rejected 80'], 'The setter refused 80, so the stored value stayed 20.',
         C('''
            class T:
                def __init__(self, c):
                    self.c = c
                @property
                def c(self):
                    return self._c
                @c.setter
                def c(self, value):
                    if value > 45:
                        raise ValueError
                    self._c = value

            t = T(20)
            try:
                t.c = 80
            except ValueError:
                print('rejected', t.c)
         ''')),
        ('What does functools.total_ordering do?', 'Fills in the other comparison methods from __eq__ and one ordering method',
         ['Sorts a list in place', 'Makes objects immutable', 'Adds __hash__ automatically'], 'You write __lt__; it provides <=, >, and >=.'),
        ('Why prefer composition over a deep inheritance tree in many designs?', 'Parts can be swapped and combined without creating a subclass for every mix',
         ['Composition runs faster', 'Inheritance is deprecated', 'Composition avoids writing methods'], 'Has-a relationships are often more flexible than is-a.'),
    ],
    41: [
        ('Does Python enforce type hints when a function is called?', 'No, they are not checked at run time', ['Yes, always', 'Only for integers', 'Only inside classes'],
         'Tools such as mypy check them; Python does not.'),
        ('Which methods does @dataclass generate by default?', '__init__, __repr__, and __eq__', ['__hash__ only', '__iter__ and __len__', '__add__ and __sub__'],
         'More can be enabled with options such as order=True.'),
        ('How do you give a dataclass field a new empty list for each instance?', 'field(default_factory=list)', ['= []', '= list', '= None, then hope'],
         'A shared [] default would be reused by every instance.'),
        ('What does frozen=True do to a dataclass?', 'Makes its instances immutable', ['Makes it faster to import', 'Prevents subclasses', 'Sorts its fields'],
         'Assigning a field raises FrozenInstanceError.'),
        ('Why use Status.DONE instead of the string "done"?', 'A misspelled member fails immediately instead of silently',
         ['Enums are shorter to type', 'Strings cannot be compared', 'Enums are mutable'], 'Only defined members exist.'),
        (OUT, 'True', ['False', 'TypeError', 'None'], 'Dataclasses compare field by field.',
         C('''
            from dataclasses import dataclass

            @dataclass
            class Point:
                x: int
                y: int

            print(Point(1, 2) == Point(1, 2))
         ''')),
        (OUT, 'Color.RED RED 1', ['RED 1 Color.RED', '1 RED Color.RED', 'Color.RED 1 RED'], 'str() of a member is Class.NAME; .name and .value give the parts.',
         C('''
            from enum import Enum

            class Color(Enum):
                RED = 1

            c = Color.RED
            print(c, c.name, c.value)
         ''')),
        ('When does __post_init__ run?', 'Right after the generated __init__ has set the fields', ['Before __init__', 'When the object is printed', 'When the object is deleted'],
         'It is the place for validation and derived fields.'),
        ('What does order=True add to a dataclass?', 'Comparison methods that compare fields in order', ['A sort() method', 'An index attribute', 'Ordering of the fields alphabetically'],
         'Instances can then be sorted and compared with < and >.'),
        ('What does list[str] mean in an annotation?', 'A list whose items are strings', ['A string made of lists', 'Exactly one string', 'Any iterable'],
         'Built-in generics describe the item type.'),
        (OUT, '[]', ["['qa']", 'None', 'AttributeError'], 'default_factory gives each Task its own list.',
         C('''
            from dataclasses import dataclass, field

            @dataclass
            class Task:
                tags: list = field(default_factory=list)

            a, b = Task(), Task()
            a.tags.append('qa')
            print(b.tags)
         ''')),
        (OUT, 'Version(major=1, minor=10)', ['Version(major=1, minor=9)', 'Version(major=1, minor=2)', 'TypeError'], 'Integer fields compare numerically, and 10 > 9 > 2.',
         C('''
            from dataclasses import dataclass

            @dataclass(order=True, frozen=True)
            class Version:
                major: int
                minor: int

            print(max(Version(1, 9), Version(1, 10), Version(1, 2)))
         ''')),
        (OUT, 'Level.HIGH', ['Level.LOW', '3', 'KeyError'], 'Calling the enum with a value looks the member up by value.',
         C('''
            from enum import Enum

            class Level(Enum):
                LOW = 1
                HIGH = 3

            print(Level(3))
         ''')),
        ('Which call converts a dataclass instance to a plain dictionary?', 'dataclasses.asdict(obj)', ['dict(obj)', 'obj.to_dict()', 'json.loads(obj)'],
         'asdict also converts nested dataclasses recursively.'),
        ('Why is a frozen dataclass allowed as a dictionary key while a normal one is not?', 'frozen=True with eq=True generates a __hash__',
         ['Frozen classes are strings', 'Normal dataclasses have no __eq__', 'Dictionary keys must be enums'], 'Mutable objects with __eq__ are deliberately unhashable.'),
    ],
    42: [
        ("What does Counter('banana').most_common(1) return?", "[('a', 3)]", ["[('b', 1)]", "('a', 3)", "{'a': 3}"], 'most_common returns a list of (item, count) pairs.'),
        ('What does defaultdict(list) do when you access a missing key?', 'Creates the key with an empty list', ['Raises KeyError', 'Returns None', 'Returns an empty string'],
         'The factory builds the default value.'),
        ('Which collection gives fast appends and pops at both ends?', 'deque', ['list', 'tuple', 'str'], 'Lists are slow to pop from the front.'),
        ('Which itertools function joins several iterables one after another?', 'chain', ['zip', 'groupby', 'cycle'], 'chain([1, 2], [3]) yields 1, 2, 3.'),
        ('What does lru_cache do?', 'Remembers results for arguments it has seen', ['Clears memory', 'Runs the function in parallel', 'Logs each call'],
         'Repeated calls with the same arguments return the stored result.'),
        (OUT, '[2, 9, 4]', ['[5, 8, 2]', '[5, 8, 2, 9, 4]', '[4]'], 'A deque with maxlen keeps only the newest items.',
         'from collections import deque\n\nd = deque(maxlen=3)\nfor v in [5, 8, 2, 9, 4]:\n    d.append(v)\nprint(list(d))'),
        (OUT, '[3, 4, 8]', ['[3, 1, 4]', '[8]', '[1, 4, 3]'], 'accumulate yields running totals.', 'from itertools import accumulate\n\nprint(list(accumulate([3, 1, 4])))'),
        ('Why should data usually be sorted before itertools.groupby?', 'groupby only merges neighbouring items with equal keys',
         ['groupby raises an error on unsorted data', 'Sorting makes groups immutable', 'groupby only works on numbers'], 'Unsorted data can create several groups for the same key.'),
        (OUT, '11', ['1011', '2', 'ValueError'], "partial pre-fills base=2, so int parses '1011' as binary.",
         "from functools import partial\n\nto_int = partial(int, base=2)\nprint(to_int('1011'))"),
        ('What is a namedtuple?', 'An immutable tuple whose fields can be read by name', ['A dictionary with sorted keys', 'A mutable list with names', 'A class decorator'],
         'It unpacks and compares like a normal tuple.'),
        (OUT, "['a', 'b'] ['c'] ['a']", ["['a', 'b', 'a'] ['c']", "['a', 'a', 'b'] ['c']", "['a'] ['b'] ['c'] ['a']"], 'groupby starts a new group whenever the key changes.',
         C('''
            from itertools import groupby

            groups = [list(g) for _, g in groupby('abca', key=lambda ch: ch in 'ab')]
            print(*groups)
         ''')),
        (OUT, "Counter({'a': 2})", ["Counter({'a': 3, 'b': 1})", "Counter({'a': 2, 'b': -1})", "Counter({'b': 1})"], 'Counter subtraction drops counts that are zero or negative.',
         "from collections import Counter\n\nprint(Counter('aaab') - Counter('ab'))"),
        (OUT, '3', ['6', '1', '0'], 'combinations of 3 items taken 2 at a time gives 3 pairs.', "from itertools import combinations\n\nprint(len(list(combinations('ABC', 2))))"),
        ('What does OrderedDict.move_to_end(key) help implement?', 'A least-recently-used cache', ['A stack overflow check', 'Binary search', 'String formatting'],
         'Moving used keys to the end leaves the oldest at the front.'),
        (OUT, '24', ['9', '10', '234'], 'reduce folds the list with multiplication: 2 * 3 * 4.',
         'import operator\nfrom functools import reduce\n\nprint(reduce(operator.mul, [2, 3, 4]))'),
    ],
    43: [
        ('What does a failing assert statement raise?', 'AssertionError', ['ValueError', 'TestError', 'SyntaxError'], 'An assert with a false condition raises AssertionError.'),
        ('How does unittest discover tests inside a TestCase?', 'It runs methods whose names start with test', ['It runs every method', 'It runs methods with @test', 'It runs only __init__'],
         'Helper methods without the prefix are not run as tests.'),
        ('Which assertion checks that a call raises ValueError?', 'with self.assertRaises(ValueError):', ['self.assertError(ValueError)', 'assert ValueError', 'self.raises(ValueError)'],
         'assertRaises is used as a context manager around the call.'),
        ('What is the purpose of setUp in a TestCase?', 'Create fresh objects before each test', ['Run after all tests', 'Skip slow tests', 'Install packages'],
         'Each test starts from a known state.'),
        ('Which command runs unittest tests in a project from the terminal?', 'python -m unittest', ['python unittest.py', 'pip test', 'python -m pip test'],
         'It discovers test files automatically.'),
        ('Why are assertions a poor choice for validating user input in production code?', 'They are removed when Python runs with -O',
         ['They cannot show messages', 'They only work in tests', 'They slow the program down'], 'Optimized mode skips assert statements.'),
        ('What is the difference between a failure and an error in unittest?', 'A failure is a wrong result; an error is an unexpected exception',
         ['They mean the same thing', 'Errors are warnings', 'Failures stop the whole suite'], 'Both make the run unsuccessful, but they point to different problems.'),
        ('What does self.subTest(...) help with?', 'Reporting each case of a loop separately', ['Skipping a test', 'Running tests in parallel', 'Creating fake objects'],
         'One failing case does not hide the others.'),
        ('What does a doctest compare?', 'The output of each >>> example with the text below it', ['The docstring with the function name', 'Two functions with each other', 'Type hints with values'],
         'Examples must match exactly.'),
        ('Which inputs are most likely to reveal bugs?', 'Edge cases such as empty, zero, and boundary values', ['Only typical values', 'Very long variable names', 'Values copied from the output'],
         'Bugs cluster at the edges.'),
        (OUT, '2 False', ['2 True', '1 False', '3 False'], 'Two tests ran and one failed.',
         C('''
            import io
            import unittest

            class T(unittest.TestCase):
                def test_ok(self):
                    self.assertEqual(1 + 1, 2)
                def test_bad(self):
                    self.assertEqual(1 + 1, 3)

            suite = unittest.defaultTestLoader.loadTestsFromTestCase(T)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
            print(result.testsRun, result.wasSuccessful())
         ''')),
        ('Why replace a real email sender with a fake in a test?', 'The test stays fast, offline, and can inspect what would be sent',
         ['Fakes are required by unittest', 'Real senders cannot be imported', 'To make the test fail'], 'Fakes isolate the behaviour you are testing.'),
        ('What makes a test trustworthy?', 'It fails when the behaviour it checks is broken', ['It never fails', 'It prints a lot of output', 'It copies the expected value from the output'],
         'Break the code on purpose to see the test catch it.'),
        (OUT, '0 1', ['1 0', '0 0', '1 1'], 'Dividing by len([]) raises ZeroDivisionError, which counts as an error, not a failure.',
         C('''
            import io
            import unittest

            class T(unittest.TestCase):
                def test_empty(self):
                    values = []
                    self.assertEqual(sum(values) / len(values), 0)

            suite = unittest.defaultTestLoader.loadTestsFromTestCase(T)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
            print(len(result.failures), len(result.errors))
         ''')),
        ('In test-driven development, what do you write first?', 'A failing test that describes the behaviour you want', ['The full implementation', 'The documentation', 'The deployment script'],
         'Red, green, refactor: test first, then code, then tidy up.'),
    ],
    44: [
        ('Why create a base exception class such as AppError?', 'Callers can catch all of your expected errors in one place',
         ['Python requires it', 'It makes errors faster', 'It hides every bug'], 'Specific subclasses can still be caught individually.'),
        ('What does raise ConfigError(...) from error do?', 'Raises a new error and stores the original as its cause', ['Discards the original error', 'Retries the operation', 'Logs the error'],
         'The cause appears in the traceback and in __cause__.'),
        ('Which logging level is the most severe of these?', 'CRITICAL', ['ERROR', 'WARNING', 'INFO'], 'The order is DEBUG, INFO, WARNING, ERROR, CRITICAL.'),
        ("What does print(f'{total=}') show when total is 21?", 'total=21', ['21', "{'total': 21}", 'total'], 'The = specifier prints the expression and its value.'),
        ('Why is an empty except: clause dangerous?', 'It hides every error, including real bugs', ['It is slower', 'It only catches KeyError', 'It is a syntax error'],
         'Catch the specific exceptions you can handle.'),
        ('A logger is set to WARNING. Which call is shown?', "logger.error('db down')", ["logger.info('started')", "logger.debug('x=1')", 'None of them'],
         'Messages below the logger level are ignored.'),
        (OUT, 'ValueError', ['KeyError', 'ConfigError', 'None'], '__cause__ holds the exception passed after from.',
         C('''
            class ConfigError(Exception):
                pass

            try:
                try:
                    int('x')
                except ValueError as error:
                    raise ConfigError('bad') from error
            except ConfigError as error:
                print(type(error.__cause__).__name__)
         ''')),
        ("Why write logger.info('order %s', order_id) instead of an f-string?", 'Formatting is skipped when INFO is disabled', ['f-strings are not allowed', 'It changes the level', 'It sorts the log'],
         'Lazy formatting avoids wasted work.'),
        ('What does traceback.format_exc() return?', 'The current exception’s traceback as text', ['The exception object', 'A list of variables', 'None, always'],
         'Useful for logging an error without stopping.'),
        (OUT, 'NotFound - user 7', ['AppError - user 7', 'user 7', 'NotFound'], 'except AppError catches the subclass; type() shows its real class.',
         C('''
            class AppError(Exception):
                pass

            class NotFound(AppError):
                pass

            try:
                raise NotFound('user 7')
            except AppError as error:
                print(type(error).__name__, '-', error)
         ''')),
        ('What do except* clauses handle?', 'Matching exceptions inside an ExceptionGroup', ['Every exception at once', 'Only syntax errors', 'Exceptions raised in loops'],
         'Each clause receives the subgroup that matches.'),
        (OUT, 'cleanup\ncaught', ['caught\ncleanup', 'cleanup', 'caught'], 'finally runs before the exception reaches the outer handler.',
         C('''
            try:
                try:
                    raise KeyError
                finally:
                    print('cleanup')
            except KeyError:
                print('caught')
         ''')),
        ('Why should a library usually log through logging.getLogger(__name__) instead of print()?', 'Applications can configure, filter, or silence it',
         ['print() is deprecated', 'getLogger is faster', 'print cannot show numbers'], 'The application decides where library logs go.'),
        (OUT, 'None', ['ValueError', 'KeyError', 'error'], 'raise ... from None hides the original cause.',
         C('''
            try:
                try:
                    {}['k']
                except KeyError:
                    raise ValueError('missing') from None
            except ValueError as error:
                print(error.__cause__)
         ''')),
        ('What is the best first step when hunting a bug?', 'Reproduce it with the smallest input that still fails', ['Rewrite the module', 'Add try/except everywhere', 'Upgrade Python'],
         'A tiny failing case usually makes the cause visible.'),
    ],
    45: [
        ('What does calling an async def function return?', 'A coroutine object that has not started', ['The final result', 'A thread', 'None'], 'It must be awaited or scheduled to run.'),
        ('What does await do?', 'Pauses the coroutine until the awaited result is ready', ['Blocks the whole program', 'Creates a thread', 'Ends the program'],
         'The event loop runs other work while waiting.'),
        ('Which function runs several coroutines concurrently and collects their results?', 'asyncio.gather', ['asyncio.sleep', 'time.sleep', 'asyncio.Queue'],
         'gather waits for all of them.'),
        ('Inside async code, which call waits without blocking other tasks?', 'await asyncio.sleep(1)', ['time.sleep(1)', 'input()', 'while True: pass'],
         'time.sleep blocks the whole event loop.'),
        ('How do you start async code from a normal script?', 'asyncio.run(main())', ['main()', 'await main() at module level in a .py file', 'threading.run(main)'],
         'asyncio.run creates and runs the event loop.'),
        (OUT, "['a', 'b']", ["['b', 'a']", "['a']", 'None'], 'gather returns results in argument order, not completion order.',
         C('''
            import asyncio

            async def job(name, delay):
                await asyncio.sleep(delay)
                return name

            print(await asyncio.gather(job('a', 0.03), job('b', 0.01)))
         ''')),
        ('Three tasks sleep for 0.05, 0.03, and 0.01 seconds under gather. About how long does gather take?', 'About 0.05 seconds', ['About 0.09 seconds', 'About 0.01 seconds', 'About 0.15 seconds'],
         'Concurrent waits overlap, so the slowest one sets the total.'),
        ('What does asyncio.wait_for(coro, timeout) do when time runs out?', 'Cancels the coroutine and raises TimeoutError', ['Returns None', 'Waits forever', 'Restarts the coroutine'],
         'Always decide on a fallback.'),
        ('What does an asyncio.Semaphore(2) limit?', 'How many coroutines can be inside its block at once', ['How many times a coroutine runs', 'The number of threads', 'The size of a queue'],
         'Others wait for a free slot.'),
        ('What does asyncio.create_task(coro) do?', 'Schedules the coroutine to run in the background right away', ['Runs it synchronously', 'Deletes it', 'Converts it to a thread'],
         'Await the task later to get its result.'),
        (OUT, 'start\nother work\ndone', ['start\ndone\nother work', 'other work\nstart\ndone', 'start\nother work'], 'The task starts at the first await point, then main continues while it sleeps.',
         C('''
            import asyncio

            async def job():
                print('start')
                await asyncio.sleep(0.01)
                print('done')

            task = asyncio.create_task(job())
            await asyncio.sleep(0)
            print('other work')
            await task
         ''')),
        (OUT, 'fallback', ['slow', 'TimeoutError', 'None'], 'The work takes longer than the timeout, so the except branch runs.',
         C('''
            import asyncio

            async def slow():
                await asyncio.sleep(1)
                return 'slow'

            try:
                print(await asyncio.wait_for(slow(), timeout=0.02))
            except TimeoutError:
                print('fallback')
         ''')),
        ('Which kind of work benefits most from asyncio?', 'Many tasks that wait on network or disk', ['Heavy number crunching on one CPU core', 'A single short calculation', 'Sorting a small list'],
         'Async shines when tasks spend their time waiting.'),
        (OUT, '[3, 2, 1]', ['[1, 2, 3]', '[]', 'TypeError'], 'An async comprehension collects values from an async generator.',
         C('''
            import asyncio

            async def down(n):
                while n:
                    await asyncio.sleep(0)
                    yield n
                    n -= 1

            print([v async for v in down(3)])
         ''')),
        ('What does queue.join() wait for in an asyncio.Queue?', 'Every item put on the queue to be marked task_done()', ['The queue to be deleted', 'The first item only', 'All consumers to be cancelled'],
         'Consumers must call task_done() after each item.'),
    ],
    46: [
        ('What is the Big-O complexity of searching an unsorted list item by item?', 'O(n)', ['O(1)', 'O(log n)', 'O(n²)'], 'In the worst case every item is checked.'),
        ('Which collection has average O(1) membership tests?', 'set', ['list', 'tuple', 'str'], 'Sets use hashing.'),
        ('What does binary search require?', 'Sorted data', ['Unique values', 'A dictionary', 'Strings only'], 'It discards half of the sorted range each step.'),
        ('How many comparisons does binary search need for about a million items?', 'About 20', ['About 1,000,000', 'About 1,000', 'Exactly 2'], 'log₂(1,000,000) is about 20.'),
        ('Two nested loops over the same n items usually run how many times?', 'n * n', ['n', '2 * n', 'log n'], 'That is O(n²) growth.'),
        (OUT, '[3, 1, 2]', ['[1, 2, 3]', '[3, 1, 3, 2, 1]', '{1, 2, 3}'], 'dict.fromkeys keeps the first occurrence of each value, in order.',
         'print(list(dict.fromkeys([3, 1, 3, 2, 1])))'),
        (OUT, '[99, 95]', ['[95, 99]', '[61, 72]', '99'], 'nlargest returns the k largest items, largest first.',
         'import heapq\n\nprint(heapq.nlargest(2, [72, 95, 61, 99]))'),
        ('What does memoization trade to gain speed?', 'Memory, to store results already computed', ['Accuracy', 'Readability of the output', 'The ability to use recursion'],
         'Repeated work is replaced by lookups.'),
        ('Why compare relative timeit results rather than absolute numbers?', 'Absolute times depend on the machine and its load', ['timeit is random', 'Absolute times are always zero', 'timeit only measures memory'],
         'The ratio between versions is what matters.'),
        ('Which is the most effective first optimization?', 'A better algorithm or data structure', ['Shorter variable names', 'Removing comments', 'Using fewer functions'],
         'Changing O(n²) to O(n) beats any micro-optimization.'),
        (OUT, '2', ['1', '3', '0'], 'bisect_left finds the index where 25 would be inserted to keep the list sorted.',
         'import bisect\n\nprint(bisect.bisect_left([10, 20, 30], 25))'),
        ('What is the complexity of checking x in a_list inside a loop over another list of n items?', 'O(n * m)', ['O(n)', 'O(1)', 'O(log n)'],
         'Each of n iterations scans up to m items. Converting the inner list to a set makes it O(n).'),
        (OUT, '1', ['0', '3', '2'], 'heappop removes the smallest item from a min-heap.',
         'import heapq\n\nheap = [5, 1, 3]\nheapq.heapify(heap)\nprint(heapq.heappop(heap))'),
        ('Why is slow_fib(30) much slower than a memoized version?', 'It recomputes the same subproblems an exponential number of times',
         ['Recursion is always slow', 'Integers get too large', 'Python limits recursion to 30 calls'], 'Memoization computes each value once.'),
        ('How does a sliding window compute each next window sum in O(1)?', 'Add the entering value and subtract the leaving one', ['Re-sum the whole window', 'Sort the window', 'Use binary search'],
         'Only two values change between neighbouring windows.'),
    ],
    47: [
        ('What is dependency injection?', 'Passing an object the collaborators it needs instead of creating them inside',
         ['Importing every module at the top', 'Inheriting from many classes', 'Injecting code at run time'], 'It makes swapping and testing easy.'),
        ('What happens when you try to instantiate an ABC that still has abstract methods?', 'TypeError', ['It works normally', 'ValueError', 'The methods are filled with pass'],
         'All abstract methods must be implemented first.'),
        ('What does a typing.Protocol describe?', 'The methods an object must have, without requiring inheritance', ['A network protocol', 'A list of tests', 'A decorator'],
         'It formalizes duck typing.'),
        ('In the strategy pattern, what varies?', 'The algorithm chosen at run time', ['The class name', 'The number of arguments', 'The module path'],
         'Each strategy is interchangeable.'),
        ('What does an event bus let a publisher avoid?', 'Knowing which handlers react to its events', ['Using functions', 'Passing data', 'Handling errors'],
         'Publishers and subscribers stay decoupled.'),
        (OUT, 'member 108.0', ['member 120', 'regular 120', 'member 12.0'], 'The registry looks up the member strategy and applies 10% off.',
         C('''
            PRICING = {'regular': lambda t: t, 'member': lambda t: t * 0.9}

            def checkout(total, plan):
                return PRICING[plan](total)

            print('member', checkout(120, 'member'))
         ''')),
        ('Why is a dictionary of functions often enough for the strategy pattern in Python?', 'Functions are objects that can be stored and passed around',
         ['Python has no classes', 'Dictionaries run faster than classes', 'Strategies must be lambdas'], 'No interface class is needed for simple cases.'),
        ('What does the repository pattern separate?', 'Data storage from business rules', ['Tests from code', 'Front end from CSS', 'Strings from numbers'],
         'The service asks the repository; it does not touch the database directly.'),
        ('Which is an example of composition?', 'A Notifier that has a sender object', ['A Square that is a Rectangle', 'A function that calls itself', 'A list of numbers'],
         'Has-a rather than is-a.'),
        ('What makes a registering decorator convenient for plugins?', 'New plugins add themselves when they are defined', ['It removes old plugins', 'It sorts plugins by speed', 'It runs plugins in parallel'],
         'No central if/elif list needs editing.'),
        (OUT, 'receipt #7\npoints +12', ['points +12\nreceipt #7', 'receipt #7', '[]'], 'Handlers run in subscription order.',
         C('''
            handlers = {}

            def subscribe(event, fn):
                handlers.setdefault(event, []).append(fn)

            subscribe('paid', lambda order, amount: f'receipt #{order}')
            subscribe('paid', lambda order, amount: f'points +{amount // 10}')
            for message in [h(order=7, amount=125) for h in handlers['paid']]:
                print(message)
         ''')),
        (OUT, 'Hello\nHello world', ['Hello world\nHello', 'Hello world', 'Hello'], 'Undo pops the most recent command and reverses it.',
         C('''
            text = ['']
            history = []

            def run(extra):
                text[0] += extra
                history.append(extra)

            def undo():
                extra = history.pop()
                text[0] = text[0][:-len(extra)]

            run('Hello'); run(' world'); run('!')
            undo(); undo()
            print(text[0])
            run(' world')
            print(text[0])
         ''')),
        ('Which design is easiest to unit test?', 'A service that receives its storage and clock as parameters', ['A class that reads global variables', 'A function that calls the network directly', 'A module that runs code on import'],
         'Injected dependencies can be faked.'),
        ('What problem does the command pattern solve well?', 'Undo and redo of user actions', ['Sorting large lists', 'Parsing JSON', 'Network timeouts'],
         'Each command knows how to reverse itself.'),
        ('Why can deep inheritance hierarchies become hard to change?', 'A change in a base class ripples into every subclass',
         ['Python limits inheritance depth to three', 'Subclasses cannot override methods', 'Inheritance disables testing'], 'Tight coupling makes changes risky.'),
    ],
    48: [
        ('What should a capstone domain model capture first?', 'The main nouns, their data, and their states', ['The colour scheme', 'The deployment server', 'Variable naming rules'],
         'Model the domain before writing the rules.'),
        ('Why compute remaining seats as a property instead of storing it?', 'It cannot drift out of sync with the tickets', ['Properties use less memory', 'Integers cannot be stored', 'It is required by dataclasses'],
         'One source of truth prevents inconsistent data.'),
        ('Where should business rules live?', 'In one service layer that every change goes through', ['Spread across the user interface', 'In the tests only', 'In global variables'],
         'A single place means every path enforces the rules.'),
        ('Which structure is a natural first-come, first-served waitlist?', 'collections.deque', ['set', 'dict', 'frozenset'], 'append at the back, popleft from the front.'),
        ('Why raise specific exceptions such as SoldOut and LimitExceeded?', 'Callers and tests can tell the failures apart', ['They are faster than Exception', 'Python requires subclasses', 'They are hidden from tracebacks'],
         'Specific errors make handling and testing precise.'),
        ('Why validate every rule before changing any state?', 'A rejected request then leaves nothing half-changed', ['Validation is faster afterwards', 'Python forbids changes before checks', 'It reduces memory use'],
         'Clean failures keep data consistent.'),
        (OUT, '3 7', ['10 0', '7 3', '5 5'], 'Only active tickets count as sold.',
         C('''
            tickets = [('ada', 3, 'active'), ('lin', 2, 'refunded')]
            sold = sum(seats for _, seats, status in tickets if status == 'active')
            print(sold, 10 - sold)
         ''')),
        ('Why does the box office receive a publish function instead of sending emails itself?', 'Other features can react to events without changing the box office',
         ['Email is impossible in Python', 'Functions run faster than methods', 'To avoid writing tests'], 'Events decouple notifications from rules.'),
        ('What should a test for a rejected purchase also check?', 'That remaining seats did not change', ['That the test ran quickly', 'That an email was sent', 'That the event name changed'],
         'Rejections must not have side effects.'),
        ("What is the first step when building the capstone?", 'Model the data, then add rules, then the service, then tests', ['Write all tests last', 'Design the logo', 'Optimize the loops'],
         'Build in layers and test as you go.'),
        (OUT, "kai ['mo']", ["mo ['kai']", "kai ['kai', 'mo']", "['kai', 'mo']"], 'popleft serves the earliest person in the queue.',
         "from collections import deque\n\nwaitlist = deque(['kai', 'mo'])\nprint(waitlist.popleft(), list(waitlist))"),
        (OUT, 'LimitExceeded', ['SoldOut', 'BookingError', 'ok'], 'The limit check runs before the availability check.',
         C('''
            class BookingError(Exception): pass
            class SoldOut(BookingError): pass
            class LimitExceeded(BookingError): pass

            def buy(remaining, owned, seats, limit=4):
                if owned + seats > limit:
                    raise LimitExceeded
                if seats > remaining:
                    raise SoldOut
                return 'ok'

            try:
                print(buy(1, 3, 2))
            except BookingError as error:
                print(type(error).__name__)
         ''')),
        ('Why give each unittest test a fresh BoxOffice in setUp?', 'Tests must not depend on each other’s leftover state',
         ['setUp makes tests run in parallel', 'BoxOffice can only be used once', 'To share data between tests'], 'Independent tests can run in any order.'),
        ('Refunding a ticket should be allowed for which user?', 'Only the buyer of that ticket', ['Anyone who asks', 'Only the first waitlisted person', 'Nobody once sold'],
         'Ownership checks protect other people’s tickets.'),
        ('What turns a working script into professional software?', 'Clear structure, explicit errors, and tests that prove the behaviour',
         ['More comments on every line', 'Longer functions', 'Avoiding all classes'], 'Those are the habits this course has built.'),
    ],
}
