"""Advanced Python, days 37–42. Outputs are produced by compile.py, never typed here."""

from textwrap import dedent


def C(text):
    return dedent(text).strip('\n')


DAYS = [
    # ------------------------------------------------------------------ 37
    {
        'day': 37,
        'title': 'Iterators and generators',
        'summary': 'Produce values one at a time with yield and build lazy pipelines that never hold a whole dataset in memory.',
        'source': 'https://docs.python.org/3/howto/functional.html#generators',
        'guide': {
            'concept': 'An iterator hands out values one at a time and remembers where it stopped. A generator function is the simplest way to write one.',
            'build': 'Lazy pipelines that batch, filter, and summarize streams of data without building large lists.',
            'check': 'Ask whether an iterator is used twice. A generator is exhausted after one full pass.',
            'ideas': [
                'iter() and next() drive every for loop.',
                'yield pauses a function and resumes it on the next request.',
                'Generator expressions and yield from build memory-friendly pipelines.',
            ],
        },
        'example': C('''
            def squares(limit):
                for number in range(limit):
                    yield number * number

            print(list(squares(5)))
        '''),
        'traceTitle': 'Pause and resume a generator',
        'trace': [
            ['gen = countdown(3)', 'Nothing runs yet'],
            ['next(gen)', "Prints 'starting', then yields 3"],
            ['next(gen)', 'Resumes after yield, yields 2'],
            ['next(gen)', 'Yields 1'],
            ['next(gen)', 'StopIteration · the for loop ends'],
        ],
        'topics': [
            {
                'title': 'The iterator protocol',
                'text': [
                    'Every `for` loop quietly does two things. It calls `iter()` on the collection to get an iterator, then calls `next()` on that iterator until it raises `StopIteration`. You can drive the same protocol by hand to see exactly what a loop sees.',
                    'An iterator only moves forward. Once a value has been handed out it is gone from that iterator, which is why `list(it)` below returns only what is left. Pass a default to `next(it, default)` to avoid the exception when you are not sure anything remains.',
                ],
                'code': C('''
                    readings = [3, 8, 5]
                    it = iter(readings)
                    print(next(it))
                    print(next(it))
                    print(list(it))
                    print(next(it, 'done'))
                '''),
                'variation': 'Call next(it) without a default on the last line and read the exception name.',
                'check': ['After list(it) has consumed the rest, what does next(it, "done") return?',
                          ['"done"', '5', 'The first reading again'],
                          'The iterator is exhausted, so next() returns the default you supplied.'],
                'practice': {
                    'prompt': 'Use one iterator to print the first two tickets, then print how many tickets remain in that same iterator.',
                    'starter': "tickets = ['A1', 'A2', 'A3', 'A4']\n# Create an iterator and use next() twice.",
                    'solution': "tickets = ['A1', 'A2', 'A3', 'A4']\nit = iter(tickets)\nprint(next(it))\nprint(next(it))\nprint(len(list(it)))",
                    'hint': 'Store iter(tickets) in a variable. list(it) collects only what the iterator has not handed out yet.',
                },
            },
            {
                'title': 'Generator functions with yield',
                'text': [
                    'A function that contains `yield` becomes a generator function. Calling it does not run the body. It returns a generator object, and the body runs only when someone asks for the next value.',
                    'Each `yield` hands one value out and freezes the function, local variables included. The next request resumes on the line after the `yield`. When the function returns, the generator raises `StopIteration` and the loop ends.',
                ],
                'code': C('''
                    def countdown(start):
                        print('starting')
                        while start > 0:
                            yield start
                            start -= 1

                    gen = countdown(3)
                    print('created')
                    for value in gen:
                        print(value)
                '''),
                'variation': "Move print('starting') below the loop and predict when it appears.",
                'check': ['Why does "created" print before "starting"?',
                          ['Calling a generator function does not run its body yet',
                           'print() inside generators is delayed by Python',
                           'The for loop runs the body twice'],
                          'The body begins only when the loop asks for the first value.'],
                'practice': {
                    'prompt': 'Write a generator function evens(limit) that yields every even number from 0 up to and including limit. Print list(evens(8)).',
                    'starter': 'def evens(limit):\n    # Yield 0, 2, 4, ... up to limit.\n    pass\n\nprint(list(evens(8)))',
                    'solution': 'def evens(limit):\n    for number in range(0, limit + 1, 2):\n        yield number\n\nprint(list(evens(8)))',
                    'hint': 'range(0, limit + 1, 2) includes the limit when it is even. yield each number inside the loop.',
                },
            },
            {
                'title': 'Lazy pipelines with generator expressions',
                'text': [
                    'A generator expression looks like a list comprehension with parentheses. It produces values on demand, so `sum(n * n for n in range(10**6))` never builds a million-item list. You can feed one generator into another to form a pipeline where each item flows through every step before the next item starts.',
                    'The cost of laziness is that a generator can be consumed only once. In the example the second `sum(large)` is zero because the pipeline was already drained. Build a new pipeline, or store a list, when you need the values twice.',
                ],
                'code': C('''
                    lines = ['12', 'oops', '7', '', '30']
                    numbers = (int(line) for line in lines if line.isdigit())
                    large = (n for n in numbers if n > 10)
                    print(sum(large))
                    print(sum(large))
                '''),
                'variation': 'Wrap the last step in list(...) and print sum() twice again.',
                'check': ['Why is the second sum zero?',
                          ['The generator was exhausted by the first sum',
                           'sum() resets numbers to zero',
                           'Empty strings count as zero'],
                          'Generators produce each value once. The first sum consumed all of them.'],
                'practice': {
                    'prompt': 'Use a generator expression inside max() to print the length of the longest word.',
                    'starter': "words = ['iter', 'generator', 'yield', 'next']\n# Print the longest length.",
                    'solution': "words = ['iter', 'generator', 'yield', 'next']\nprint(max(len(word) for word in words))",
                    'hint': 'max(len(word) for word in words) needs no extra brackets inside the call.',
                },
            },
            {
                'title': 'Iterable classes and yield from',
                'text': [
                    'A class becomes iterable when `__iter__` returns an iterator. Writing `__iter__` as a generator is the shortest way to do that, and because each call creates a fresh generator, the object can be looped over again and again.',
                    '`yield from iterable` hands out every value of another iterable before continuing. It removes the need for an inner loop and is ideal for flattening nested data or delegating to helper generators. Membership tests such as `in` also work on any iterable class.',
                ],
                'code': C('''
                    class Playlist:
                        def __init__(self, *songs):
                            self.songs = songs

                        def __iter__(self):
                            yield from self.songs

                    mix = Playlist('Intro', 'Verse', 'Outro')
                    print(list(mix))
                    print(list(mix))
                    print('Verse' in mix)
                '''),
                'variation': 'Return iter(self.songs) from __iter__ instead and confirm the behaviour is the same.',
                'check': ['Why can a Playlist be listed twice when a generator cannot?',
                          ['Each loop calls __iter__, which creates a new generator',
                           'Playlists store a copy of every generator',
                           'list() resets generators automatically'],
                          'An iterable makes a fresh iterator on every iter() call.'],
                'practice': {
                    'prompt': 'Write a generator flatten(groups) that uses yield from to produce every number in the nested lists. Print the flattened list.',
                    'starter': 'def flatten(groups):\n    pass\n\nprint(list(flatten([[1, 2], [3], [4, 5]])))',
                    'solution': 'def flatten(groups):\n    for group in groups:\n        yield from group\n\nprint(list(flatten([[1, 2], [3], [4, 5]])))',
                    'hint': 'Loop over groups and use yield from group for each inner list.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Batch a stream of records',
                'prompt': 'Write a generator batches(items, size) that yields lists of at most size items, in order. Print each batch from the starter data on its own line.',
                'starter': 'def batches(items, size):\n    # Yield lists of up to size items.\n    pass\n\nfor batch in batches(list(range(1, 8)), 3):\n    print(batch)',
                'solution': 'def batches(items, size):\n    for start in range(0, len(items), size):\n        yield items[start:start + size]\n\nfor batch in batches(list(range(1, 8)), 3):\n    print(batch)',
                'hint': 'Step through start positions with range(0, len(items), size) and yield a slice each time.',
            },
            {
                'id': 'exercise-2', 'title': 'Stream a running average',
                'prompt': 'Write a generator running_average(values) that yields the average of all values seen so far, rounded to two decimals. Print each yielded average on its own line.',
                'starter': 'def running_average(values):\n    pass\n\nfor average in running_average([10, 20, 60, 5]):\n    print(average)',
                'solution': 'def running_average(values):\n    total = 0\n    for count, value in enumerate(values, start=1):\n        total += value\n        yield round(total / count, 2)\n\nfor average in running_average([10, 20, 60, 5]):\n    print(average)',
                'hint': 'Keep a running total. enumerate(values, start=1) gives you the count of values seen so far.',
            },
            {
                'id': 'project', 'title': 'Build a log-processing pipeline',
                'prompt': "Write two generators. parse(lines) yields (level, message) pairs by splitting each line at its first space. problems(entries) yields only WARN and ERROR entries. Chain them, print each problem as 'LEVEL: message', then print 'Problems: N'.",
                'starter': "lines = ['INFO boot', 'WARN disk 91%', 'ERROR db timeout', 'INFO ready', 'ERROR db timeout']\n\n# Write parse() and problems(), then chain them.",
                'solution': C('''
                    lines = ['INFO boot', 'WARN disk 91%', 'ERROR db timeout', 'INFO ready', 'ERROR db timeout']

                    def parse(lines):
                        for line in lines:
                            level, _, message = line.partition(' ')
                            yield level, message

                    def problems(entries):
                        for level, message in entries:
                            if level in ('WARN', 'ERROR'):
                                yield level, message

                    count = 0
                    for level, message in problems(parse(lines)):
                        count += 1
                        print(f'{level}: {message}')
                    print('Problems:', count)
                '''),
                'hint': "str.partition(' ') splits at the first space only, so messages keep their own spaces.",
            },
            {
                'id': 'challenge', 'title': 'Challenge · An endless ID generator', 'optional': True,
                'prompt': "Write an infinite generator ids(prefix) that yields 'PREFIX-001', 'PREFIX-002', and so on forever. Print the first four IDs for prefix 'T' without creating an infinite loop.",
                'starter': 'def ids(prefix):\n    pass\n\n# Print the first four IDs.',
                'solution': C('''
                    from itertools import islice

                    def ids(prefix):
                        number = 1
                        while True:
                            yield f'{prefix}-{number:03d}'
                            number += 1

                    for value in islice(ids('T'), 4):
                        print(value)
                '''),
                'hint': "A while True loop is safe inside a generator because it pauses at every yield. Use itertools.islice or zip(range(4), ...) to take only four. Format with :03d for zero padding.",
            },
        ],
    },
    # ------------------------------------------------------------------ 38
    {
        'day': 38,
        'title': 'Closures and decorators',
        'summary': 'Treat functions as values, capture state in closures, and wrap behaviour around any function with decorators.',
        'source': 'https://docs.python.org/3/glossary.html#term-decorator',
        'guide': {
            'concept': 'Functions are objects. An inner function can remember variables from the function that created it, and a decorator uses that to wrap extra behaviour around another function.',
            'build': 'Counters, caches, retry logic, and audit logs that attach to functions without changing their code.',
            'check': 'Confirm the decorated function still returns the same value and keeps its __name__.',
            'ideas': [
                'Closures remember the variables they were created with.',
                'nonlocal lets an inner function update captured state.',
                'Decorators wrap functions; functools.wraps keeps their identity.',
            ],
        },
        'example': C('''
            def make_adder(amount):
                def add(value):
                    return value + amount
                return add

            add_five = make_adder(5)
            print(add_five(10))
        '''),
        'traceTitle': 'Follow a decorated call',
        'trace': [
            ['@shout', 'greet = shout(greet)'],
            ["greet('ada')", 'Calls wrapper(\'ada\')'],
            ['func(*args)', "Original returns 'hello ada'"],
            ['.upper() + "!"', "'HELLO ADA!'"],
        ],
        'topics': [
            {
                'title': 'Functions that build functions',
                'text': [
                    'In Python a function is an object like any other. You can store it in a variable, pass it as an argument, or return it from another function. When an inner function uses a variable from the enclosing function, Python keeps that variable alive for as long as the inner function exists. The pair is called a closure.',
                    'Each call to the outer function creates a separate closure with its own captured values. That is why `double` and `triple` below behave differently even though they share the same code.',
                ],
                'code': C('''
                    def make_multiplier(factor):
                        def multiply(value):
                            return value * factor
                        return multiply

                    double = make_multiplier(2)
                    triple = make_multiplier(3)
                    print(double(5), triple(5))
                    print(double.__name__)
                '''),
                'variation': 'Create a make_multiplier(10) closure and call it with 7.',
                'check': ['What does a closure remember?',
                          ['Variables from the function that created it',
                           'Every value it has ever returned',
                           'Only global variables'],
                          'The inner function keeps the enclosing variables it uses.'],
                'practice': {
                    'prompt': "Write make_greeter(greeting) that returns a function taking a name and returning 'GREETING, NAME!'. Print the result for 'Hi' and 'Ada'.",
                    'starter': "def make_greeter(greeting):\n    pass\n\nprint(make_greeter('Hi')('Ada'))",
                    'solution': "def make_greeter(greeting):\n    def greet(name):\n        return f'{greeting}, {name}!'\n    return greet\n\nprint(make_greeter('Hi')('Ada'))",
                    'hint': 'Define greet(name) inside make_greeter and return greet itself, without calling it.',
                },
            },
            {
                'title': 'Keeping state with nonlocal',
                'text': [
                    'Reading a captured variable needs nothing special, but assigning to it would normally create a new local variable. Declare it `nonlocal` to update the variable in the enclosing function instead.',
                    'This gives you private state without a class: nothing outside the closure can change `count` directly. Each new counter starts from zero because it captures its own variable.',
                ],
                'code': C('''
                    def make_counter():
                        count = 0
                        def increment():
                            nonlocal count
                            count += 1
                            return count
                        return increment

                    clicks = make_counter()
                    clicks()
                    clicks()
                    print(clicks())
                    other = make_counter()
                    print(other())
                '''),
                'variation': 'Remove the nonlocal line and read the error that appears.',
                'check': ['Without nonlocal, what does count += 1 inside increment() do?',
                          ['Raises UnboundLocalError because count becomes a local variable',
                           'Updates the outer count anyway',
                           'Creates a new global count'],
                          'Assignment makes a name local unless it is declared nonlocal or global.'],
                'practice': {
                    'prompt': 'Write make_accumulator() that returns add(n), which adds n to a running total and returns the total. Call it with 5 and then print the result of calling it with 7.',
                    'starter': 'def make_accumulator():\n    pass\n\nacc = make_accumulator()\nacc(5)\nprint(acc(7))',
                    'solution': 'def make_accumulator():\n    total = 0\n    def add(n):\n        nonlocal total\n        total += n\n        return total\n    return add\n\nacc = make_accumulator()\nacc(5)\nprint(acc(7))',
                    'hint': 'Start total at 0 in the outer function and declare nonlocal total inside add.',
                },
            },
            {
                'title': 'Writing a decorator',
                'text': [
                    'A decorator is a function that takes a function and returns a replacement, usually a `wrapper` that calls the original. The `@shout` line is shorthand for `greet = shout(greet)`. Accept `*args, **kwargs` in the wrapper so it works with any signature.',
                    'Without `functools.wraps`, the wrapped function would report its name as `wrapper`, which confuses debugging tools, tracebacks, and documentation. Always apply `@functools.wraps(func)` to the wrapper.',
                ],
                'code': C('''
                    import functools

                    def shout(func):
                        @functools.wraps(func)
                        def wrapper(*args, **kwargs):
                            return func(*args, **kwargs).upper() + '!'
                        return wrapper

                    @shout
                    def greet(name):
                        return f'hello {name}'

                    print(greet('ada'))
                    print(greet.__name__)
                '''),
                'variation': 'Delete the @functools.wraps line and print greet.__name__ again.',
                'check': ['What does @shout above def greet mean?',
                          ['greet = shout(greet)', 'shout = greet(shout)', 'greet runs shout every time it is defined'],
                          'Decorator syntax passes the function to the decorator and rebinds the name.'],
                'practice': {
                    'prompt': "Write a decorator bracket that wraps a function's string result in square brackets. Decorate label(text), which returns text.title(), and print label('done').",
                    'starter': "import functools\n\n# Write bracket here.\n\ndef label(text):\n    return text.title()\n\nprint(label('done'))",
                    'solution': "import functools\n\ndef bracket(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        return f'[{func(*args, **kwargs)}]'\n    return wrapper\n\n@bracket\ndef label(text):\n    return text.title()\n\nprint(label('done'))",
                    'hint': 'Return f"[{func(*args, **kwargs)}]" from the wrapper and put @bracket above def label.',
                },
            },
            {
                'title': 'Decorators that take arguments',
                'text': [
                    'To configure a decorator, as in `@retry(times=3)`, add one more layer. The outer function receives the settings and returns the real decorator, which receives the function and returns the wrapper. Three nested functions may look odd at first, but each has one job.',
                    'Retry logic is a classic use: the wrapper tries the call, catches only the errors worth retrying, and gives up after a limit. Catching a specific exception type keeps real bugs visible.',
                ],
                'code': C('''
                    import functools

                    def retry(times):
                        def decorator(func):
                            @functools.wraps(func)
                            def wrapper(*args, **kwargs):
                                for attempt in range(1, times + 1):
                                    try:
                                        return func(*args, **kwargs)
                                    except ValueError:
                                        print(f'attempt {attempt} failed')
                                return None
                            return wrapper
                        return decorator

                    responses = iter(['bad', 'bad', '42'])

                    @retry(times=3)
                    def read_number():
                        return int(next(responses))

                    print(read_number())
                '''),
                'variation': 'Change times to 2 and predict the final printed value.',
                'check': ['In @retry(times=3), what does retry(times=3) return?',
                          ['The decorator that will receive the function', 'The wrapped function', 'The number 3'],
                          'retry() builds and returns the decorator; Python then calls it with the function.'],
                'practice': {
                    'prompt': "Write a decorator factory prefix(text) that adds text before a function's result. Decorate status() with @prefix('>> ') and print status().",
                    'starter': "import functools\n\n# Write prefix(text) here.\n\ndef status():\n    return 'ok'\n\nprint(status())",
                    'solution': "import functools\n\ndef prefix(text):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n            return text + func(*args, **kwargs)\n        return wrapper\n    return decorator\n\n@prefix('>> ')\ndef status():\n    return 'ok'\n\nprint(status())",
                    'hint': 'prefix returns decorator, decorator returns wrapper, and wrapper returns text + func(...).',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Count calls with a decorator',
                'prompt': 'Write a decorator counted that records how many times a function has been called in a wrapper.calls attribute and keeps the original name. Decorate add so the starter prints the last result, the call count, and the name.',
                'starter': 'import functools\n\n# Write counted here and decorate add.\n\ndef add(a, b):\n    return a + b\n\nadd(1, 2)\nadd(3, 4)\nprint(add(5, 6))\nprint(add.calls)\nprint(add.__name__)',
                'solution': 'import functools\n\ndef counted(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        wrapper.calls += 1\n        return func(*args, **kwargs)\n    wrapper.calls = 0\n    return wrapper\n\n@counted\ndef add(a, b):\n    return a + b\n\nadd(1, 2)\nadd(3, 4)\nprint(add(5, 6))\nprint(add.calls)\nprint(add.__name__)',
                'hint': 'Functions can hold attributes. Set wrapper.calls = 0 before returning wrapper, and increase it inside.',
            },
            {
                'id': 'exercise-2', 'title': 'Memoize an expensive function',
                'prompt': 'Write a decorator memo that stores results in a wrapper.cache dictionary keyed by the arguments. Decorate fib, print fib(30), then print how many entries the cache holds.',
                'starter': 'import functools\n\n# Write memo here.\n\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n\nprint(fib(30))\nprint(len(fib.cache))',
                'solution': 'import functools\n\ndef memo(func):\n    @functools.wraps(func)\n    def wrapper(*args):\n        if args not in wrapper.cache:\n            wrapper.cache[args] = func(*args)\n        return wrapper.cache[args]\n    wrapper.cache = {}\n    return wrapper\n\n@memo\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n\nprint(fib(30))\nprint(len(fib.cache))',
                'hint': 'Use the args tuple as the dictionary key. The recursive calls go through the decorated name, so they are cached too.',
            },
            {
                'id': 'project', 'title': 'Add an audit log to a bank account',
                'prompt': "Write a decorator audit that appends one line to log for every call: 'name(args) -> result', or 'name(args) !! ExceptionName' when the call raises (then re-raise). Decorate deposit and withdraw, run the starter calls, print every log line, then the final balance.",
                'starter': C('''
                    import functools

                    log = []
                    # Write audit here, then decorate both functions.

                    def deposit(balance, amount):
                        return balance + amount

                    def withdraw(balance, amount):
                        if amount > balance:
                            raise ValueError('insufficient funds')
                        return balance - amount

                    balance = deposit(100, 50)
                    balance = withdraw(balance, 30)
                    try:
                        balance = withdraw(balance, 500)
                    except ValueError:
                        pass
                    for line in log:
                        print(line)
                    print(balance)
                '''),
                'solution': C('''
                    import functools

                    log = []

                    def audit(func):
                        @functools.wraps(func)
                        def wrapper(*args):
                            try:
                                result = func(*args)
                            except Exception as error:
                                log.append(f'{func.__name__}{args} !! {type(error).__name__}')
                                raise
                            log.append(f'{func.__name__}{args} -> {result}')
                            return result
                        return wrapper

                    @audit
                    def deposit(balance, amount):
                        return balance + amount

                    @audit
                    def withdraw(balance, amount):
                        if amount > balance:
                            raise ValueError('insufficient funds')
                        return balance - amount

                    balance = deposit(100, 50)
                    balance = withdraw(balance, 30)
                    try:
                        balance = withdraw(balance, 500)
                    except ValueError:
                        pass
                    for line in log:
                        print(line)
                    print(balance)
                '''),
                'hint': 'f"{func.__name__}{args}" prints the tuple of arguments. A bare raise inside except re-raises the same error.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Enforce type hints at runtime', 'optional': True,
                'prompt': "Write a decorator enforce_types that checks every argument against the function's annotations using inspect.signature(func).bind(...). On a mismatch raise TypeError('NAME must be TYPE'). Print total(3, 4), then catch the error from total(3, '4') and print 'TypeError: ' plus its message.",
                'starter': "import functools\nimport inspect\n\n# Write enforce_types here.\n\ndef total(a: int, b: int) -> int:\n    return a + b\n\nprint(total(3, 4))",
                'solution': C('''
                    import functools
                    import inspect

                    def enforce_types(func):
                        signature = inspect.signature(func)
                        @functools.wraps(func)
                        def wrapper(*args, **kwargs):
                            bound = signature.bind(*args, **kwargs)
                            for name, value in bound.arguments.items():
                                expected = func.__annotations__.get(name)
                                if expected is not None and not isinstance(value, expected):
                                    raise TypeError(f'{name} must be {expected.__name__}')
                            return func(*args, **kwargs)
                        return wrapper

                    @enforce_types
                    def total(a: int, b: int) -> int:
                        return a + b

                    print(total(3, 4))
                    try:
                        total(3, '4')
                    except TypeError as error:
                        print('TypeError:', error)
                '''),
                'hint': 'bound.arguments maps each parameter name to the value passed. Look its type up in func.__annotations__.',
            },
        ],
    },
    # ------------------------------------------------------------------ 39
    {
        'day': 39,
        'title': 'Context managers',
        'summary': 'Guarantee cleanup with with-statements and write your own context managers for files, settings, and transactions.',
        'source': 'https://docs.python.org/3/library/contextlib.html',
        'guide': {
            'concept': 'A context manager sets something up when a with-block starts and always cleans it up when the block ends, even if an exception is raised.',
            'build': 'Safe file writers, temporary settings, transactions that commit or roll back, and nested resources.',
            'check': 'Raise an exception inside the with-block and confirm the cleanup still runs.',
            'ideas': [
                '__enter__ and __exit__ define the setup and cleanup.',
                '@contextmanager turns a generator into a context manager.',
                'suppress and ExitStack handle common patterns for you.',
            ],
        },
        'example': C('''
            with open('greeting.txt', 'w', encoding='utf-8') as file:
                file.write('hello')

            with open('greeting.txt', encoding='utf-8') as file:
                print(file.read(), file.closed)
            print(file.closed)
        '''),
        'traceTitle': 'Follow a with-block that fails',
        'trace': [
            ["with Tag('ul'):", "__enter__ prints '<ul>'"],
            ['raise ValueError', 'The block stops early'],
            ['__exit__(ValueError, ...)', "Still prints '</ul>'"],
            ['return False', 'The error continues to the caller'],
        ],
        'topics': [
            {
                'title': 'Why with matters',
                'text': [
                    'Resources such as files, network connections, and locks must be released when you are done. A `with` block does that automatically: when the block finishes, normally or because of an exception, Python calls the cleanup code.',
                    'The example raises an error halfway through reading. The file is closed anyway, which is exactly the guarantee that hand-written `close()` calls cannot give.',
                ],
                'code': C('''
                    with open('notes.txt', 'w', encoding='utf-8') as file:
                        file.write('first line\\n')
                    print(file.closed)

                    try:
                        with open('notes.txt', encoding='utf-8') as file:
                            print(file.readline().strip())
                            raise RuntimeError('boom')
                    except RuntimeError:
                        print('closed after error:', file.closed)
                '''),
                'variation': 'Rewrite the first block with open() and close() but no with, then raise before close().',
                'check': ['When does a with-block close its file?',
                          ['Whenever the block ends, including by an exception', 'Only when the block finishes normally', 'When the program exits'],
                          'Cleanup runs on every exit path.'],
                'practice': {
                    'prompt': "Write two lines to todo.txt with a with-block, then read the file in a second with-block and print how many lines it has.",
                    'starter': "# Write 'buy milk' and 'call mom' on separate lines, then count them.",
                    'solution': "with open('todo.txt', 'w', encoding='utf-8') as file:\n    file.write('buy milk\\ncall mom\\n')\n\nwith open('todo.txt', encoding='utf-8') as file:\n    print(len(file.readlines()))",
                    'hint': 'End each line with \\n. readlines() returns one string per line.',
                },
            },
            {
                'title': 'Writing __enter__ and __exit__',
                'text': [
                    'Any object with `__enter__` and `__exit__` methods can be used in a `with` statement. `__enter__` runs first and its return value is bound by `as`. `__exit__` always runs at the end and receives the exception type, value, and traceback, or three `None` values when the block succeeded.',
                    'Return `False` (or nothing) from `__exit__` to let an exception continue. Returning `True` swallows it, which you should do only for errors you have deliberately handled.',
                ],
                'code': C('''
                    class Tag:
                        def __init__(self, name):
                            self.name = name

                        def __enter__(self):
                            print(f'<{self.name}>')
                            return self

                        def __exit__(self, exc_type, exc, traceback):
                            print(f'</{self.name}>')
                            return False

                    with Tag('ul'):
                        with Tag('li'):
                            print('item')
                '''),
                'variation': "Add a third nested Tag('b') around the print and predict the order of the closing tags.",
                'check': ['What does __exit__ receive when the block ended without an error?',
                          ['Three None values', 'The value returned by __enter__', 'Nothing at all'],
                          'exc_type, exc, and traceback are all None on success.'],
                'practice': {
                    'prompt': "Write a class Banner whose __enter__ prints '=== start ===' and whose __exit__ prints '=== end ==='. Print 'working' inside a with Banner(): block.",
                    'starter': 'class Banner:\n    pass\n\nwith Banner():\n    print(\'working\')',
                    'solution': "class Banner:\n    def __enter__(self):\n        print('=== start ===')\n        return self\n\n    def __exit__(self, exc_type, exc, traceback):\n        print('=== end ===')\n        return False\n\nwith Banner():\n    print('working')",
                    'hint': '__exit__ needs four parameters: self plus the three exception details.',
                },
            },
            {
                'title': 'Context managers from generators',
                'text': [
                    '`contextlib.contextmanager` turns a generator into a context manager. The code before `yield` is the setup, the yielded value is what `as` receives, and the code after `yield` is the cleanup.',
                    'Put the cleanup in a `finally` block. Otherwise an exception raised inside the with-block would skip it. The example temporarily changes a setting and always restores the old value.',
                ],
                'code': C('''
                    from contextlib import contextmanager

                    @contextmanager
                    def temporary_setting(settings, key, value):
                        old = settings[key]
                        settings[key] = value
                        try:
                            yield settings
                        finally:
                            settings[key] = old

                    config = {'debug': False}
                    with temporary_setting(config, 'debug', True) as active:
                        print('inside:', active['debug'])
                    print('after:', config['debug'])
                '''),
                'variation': "Raise an error inside the with-block, catch it outside, and print config['debug'].",
                'check': ['Why is the restore step inside finally?',
                          ['So it runs even if the with-block raises', 'Because yield cannot appear in try', 'To make the generator faster'],
                          'finally runs on every exit path, including exceptions.'],
                'practice': {
                    'prompt': "Use @contextmanager to write announce(name), which prints 'start NAME' before the block and 'end NAME' after it, even on errors. Print 'run' inside with announce('build'):.",
                    'starter': "from contextlib import contextmanager\n\n# Write announce here.\n\nwith announce('build'):\n    print('run')",
                    'solution': "from contextlib import contextmanager\n\n@contextmanager\ndef announce(name):\n    print(f'start {name}')\n    try:\n        yield\n    finally:\n        print(f'end {name}')\n\nwith announce('build'):\n    print('run')",
                    'hint': 'A bare yield is fine when the block does not need a value.',
                },
            },
            {
                'title': 'suppress and ExitStack',
                'text': [
                    '`contextlib.suppress(SomeError)` ignores one kind of exception for the duration of a block. It reads better than an empty `except` and makes the intent obvious.',
                    '`ExitStack` manages a number of context managers that you only know at run time. Everything you enter is cleaned up in reverse order when the stack closes, just like nested with-blocks.',
                ],
                'code': C('''
                    from contextlib import ExitStack, suppress

                    with suppress(KeyError):
                        print({}['missing'])
                    print('kept going')

                    class Resource:
                        def __init__(self, name):
                            self.name = name
                        def __enter__(self):
                            print('open', self.name)
                            return self
                        def __exit__(self, *details):
                            print('close', self.name)

                    with ExitStack() as stack:
                        for name in ['a', 'b']:
                            stack.enter_context(Resource(name))
                        print('using both')
                '''),
                'variation': "Add a third resource 'c' and predict the closing order.",
                'check': ['In which order does ExitStack clean up resources?',
                          ['Reverse order of entry', 'The order they were entered', 'Alphabetical order'],
                          'Like nested with-blocks, the last resource opened is the first closed.'],
                'practice': {
                    'prompt': 'Add up the values that convert to int. Use suppress(ValueError) inside the loop so bad values are skipped, then print the total.',
                    'starter': "from contextlib import suppress\n\nvalues = ['4', 'x', '6', '']\ntotal = 0\n# Add each convertible value.\nprint(total)",
                    'solution': "from contextlib import suppress\n\nvalues = ['4', 'x', '6', '']\ntotal = 0\nfor value in values:\n    with suppress(ValueError):\n        total += int(value)\nprint(total)",
                    'hint': 'Put the with suppress(ValueError): block inside the for loop so one bad value does not stop the others.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Commit or roll back a transaction',
                'prompt': "Write a class Transaction. When its with-block finishes normally, print 'commit'. When the block raises ValueError, print 'rollback' and suppress the error. Other errors should still propagate.",
                'starter': "class Transaction:\n    pass\n\nwith Transaction():\n    pass\n\nwith Transaction():\n    raise ValueError('bad row')\n\nprint('done')",
                'solution': "class Transaction:\n    def __enter__(self):\n        return self\n\n    def __exit__(self, exc_type, exc, traceback):\n        if exc_type is None:\n            print('commit')\n            return False\n        print('rollback')\n        return issubclass(exc_type, ValueError)\n\nwith Transaction():\n    pass\n\nwith Transaction():\n    raise ValueError('bad row')\n\nprint('done')",
                'hint': 'Check exc_type in __exit__. Returning True suppresses the error, so return True only for ValueError.',
            },
            {
                'id': 'exercise-2', 'title': 'Capture printed output',
                'prompt': 'Use contextlib.redirect_stdout with an io.StringIO buffer to capture what report() prints. After the block, print the captured text in upper case without its trailing newline.',
                'starter': "import io\nfrom contextlib import redirect_stdout\n\ndef report():\n    print('hello from report')\n\n# Capture report() and print it in upper case.",
                'solution': "import io\nfrom contextlib import redirect_stdout\n\ndef report():\n    print('hello from report')\n\nbuffer = io.StringIO()\nwith redirect_stdout(buffer):\n    report()\nprint(buffer.getvalue().strip().upper())",
                'hint': 'buffer.getvalue() returns everything printed inside the block.',
            },
            {
                'id': 'project', 'title': 'Write files atomically',
                'prompt': "Write a @contextmanager atomic_write(path) that yields a file opened on path + '.tmp'. On success it replaces path with the temporary file using os.replace. On an error it deletes the temporary file and re-raises, leaving the original untouched. Run the starter steps and print the file contents and whether a .tmp file remains.",
                'starter': C('''
                    import os
                    from contextlib import contextmanager

                    # Write atomic_write(path) here.

                    with atomic_write('config.txt') as file:
                        file.write('v1')
                    try:
                        with atomic_write('config.txt') as file:
                            file.write('v2 half written')
                            raise RuntimeError('crash')
                    except RuntimeError:
                        pass
                    with open('config.txt', encoding='utf-8') as file:
                        print(file.read())
                    print(os.path.exists('config.txt.tmp'))
                '''),
                'solution': C('''
                    import os
                    from contextlib import contextmanager

                    @contextmanager
                    def atomic_write(path):
                        temporary = path + '.tmp'
                        file = open(temporary, 'w', encoding='utf-8')
                        try:
                            yield file
                        except BaseException:
                            file.close()
                            os.remove(temporary)
                            raise
                        else:
                            file.close()
                            os.replace(temporary, path)

                    with atomic_write('config.txt') as file:
                        file.write('v1')
                    try:
                        with atomic_write('config.txt') as file:
                            file.write('v2 half written')
                            raise RuntimeError('crash')
                    except RuntimeError:
                        pass
                    with open('config.txt', encoding='utf-8') as file:
                        print(file.read())
                    print(os.path.exists('config.txt.tmp'))
                '''),
                'hint': 'Use try/except/else around the yield. Close the file before os.replace or os.remove.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · An indenting context manager', 'optional': True,
                'prompt': 'Write a class Indenter. Each with-block on the same Indenter adds one level, and say(text) prints the text with two spaces per level, starting at level 0 outside any block. Reproduce the starter output exactly.',
                'starter': "class Indenter:\n    pass\n\nout = Indenter()\nwith out:\n    out.say('hi')\n    with out:\n        out.say('nested')\n        with out:\n            out.say('deeper')\n    out.say('back')",
                'solution': "class Indenter:\n    def __init__(self):\n        self.level = -1\n\n    def __enter__(self):\n        self.level += 1\n        return self\n\n    def __exit__(self, *details):\n        self.level -= 1\n\n    def say(self, text):\n        print('  ' * self.level + text)\n\nout = Indenter()\nwith out:\n    out.say('hi')\n    with out:\n        out.say('nested')\n        with out:\n            out.say('deeper')\n    out.say('back')",
                'hint': 'Store the level on the instance. __enter__ increases it and __exit__ decreases it. Starting at -1 makes the first block level 0.',
            },
        ],
    },
    # ------------------------------------------------------------------ 40
    {
        'day': 40,
        'title': 'Object-oriented design in depth',
        'summary': 'Use inheritance, special methods, and properties to build classes that feel like built-in Python types.',
        'source': 'https://docs.python.org/3/reference/datamodel.html#special-method-names',
        'guide': {
            'concept': 'Special methods such as __repr__, __add__, and __len__ let your objects work with print(), +, len(), sorting, and for loops. Inheritance shares behaviour; properties protect state.',
            'build': 'Money, vectors, accounts, and an inventory that behave like native Python objects.',
            'check': 'Print repr() of every object you create. A good repr shows how to rebuild it.',
            'ideas': [
                'super() extends a parent method instead of copying it.',
                'Special methods connect your class to operators and built-ins.',
                'Properties validate data while keeping attribute syntax.',
            ],
        },
        'example': C('''
            class Point:
                def __init__(self, x, y):
                    self.x, self.y = x, y

                def __repr__(self):
                    return f'Point({self.x}, {self.y})'

            print([Point(1, 2), Point(3, 4)])
        '''),
        'traceTitle': 'How Python evaluates a + b',
        'trace': [
            ['Money(250) + Money(199)', 'Python calls Money(250).__add__(Money(199))'],
            ['__add__ returns', 'Money(449)'],
            ['print(total)', 'Uses __str__ → $4.49'],
            ['repr(total)', 'Uses __repr__ → Money(449)'],
        ],
        'topics': [
            {
                'title': 'Inheritance and super()',
                'text': [
                    'A subclass inherits every method of its parent and can override any of them. Use `super()` to call the parent version, so the shared logic lives in one place. `super().__init__(...)` is the standard way to let the parent set up its own attributes.',
                    '`isinstance(obj, Parent)` is true for subclasses too, which means code written for the parent automatically accepts the children. That is the foundation of polymorphism.',
                ],
                'code': C('''
                    class Account:
                        def __init__(self, owner, balance=0):
                            self.owner = owner
                            self.balance = balance

                        def describe(self):
                            return f'{self.owner}: {self.balance}'

                    class Savings(Account):
                        def __init__(self, owner, balance=0, rate=0.02):
                            super().__init__(owner, balance)
                            self.rate = rate

                        def describe(self):
                            return super().describe() + f' at {self.rate:.0%}'

                    savings = Savings('Ada', 100)
                    print(savings.describe())
                    print(isinstance(savings, Account), issubclass(Savings, Account))
                '''),
                'variation': 'Remove the super().__init__ call and see which attribute is missing.',
                'check': ['What does super().describe() call inside Savings?',
                          ["Account's describe method", "Savings's describe method again", 'A built-in describe function'],
                          'super() finds the next class in the inheritance chain.'],
                'practice': {
                    'prompt': "Create Shape with area() returning 0, and Square(Shape) whose area() returns side squared. Print the class name and area of Square(3) as 'Square 9'.",
                    'starter': 'class Shape:\n    def area(self):\n        return 0\n\n# Write Square here.\n',
                    'solution': "class Shape:\n    def area(self):\n        return 0\n\nclass Square(Shape):\n    def __init__(self, side):\n        self.side = side\n\n    def area(self):\n        return self.side ** 2\n\nsquare = Square(3)\nprint(type(square).__name__, square.area())",
                    'hint': 'type(obj).__name__ gives the class name as text.',
                },
            },
            {
                'title': 'Special methods for operators and printing',
                'text': [
                    '`__repr__` returns an unambiguous developer view, ideally text that could rebuild the object. `__str__` returns the friendly version used by `print()`. Lists display their items with `__repr__`.',
                    'Operators map to methods: `+` calls `__add__`, `==` calls `__eq__`, and `<` calls `__lt__`. Defining `__lt__` is enough for `sorted()`, `min()`, and `max()` to work on your objects.',
                ],
                'code': C('''
                    class Money:
                        def __init__(self, cents):
                            self.cents = cents

                        def __repr__(self):
                            return f'Money({self.cents})'

                        def __str__(self):
                            return f'${self.cents / 100:.2f}'

                        def __add__(self, other):
                            return Money(self.cents + other.cents)

                        def __eq__(self, other):
                            return isinstance(other, Money) and self.cents == other.cents

                        def __lt__(self, other):
                            return self.cents < other.cents

                    total = Money(250) + Money(199)
                    print(total)
                    print(repr(total))
                    print(sorted([Money(5), Money(1), Money(3)]))
                    print(Money(5) == Money(5))
                '''),
                'variation': 'Remove __eq__ and print Money(5) == Money(5) again.',
                'check': ['Which method does print(total) use?',
                          ['__str__', '__repr__', '__add__'],
                          'print() prefers __str__ and falls back to __repr__.'],
                'practice': {
                    'prompt': 'Write a Vector class with x and y, an __add__ that adds component-wise, and a __repr__ like Vector(4, 6). Print Vector(1, 2) + Vector(3, 4).',
                    'starter': 'class Vector:\n    pass\n\nprint(Vector(1, 2) + Vector(3, 4))',
                    'solution': "class Vector:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\n    def __add__(self, other):\n        return Vector(self.x + other.x, self.y + other.y)\n\n    def __repr__(self):\n        return f'Vector({self.x}, {self.y})'\n\nprint(Vector(1, 2) + Vector(3, 4))",
                    'hint': '__add__ should return a new Vector rather than changing self.',
                },
            },
            {
                'title': 'Properties that protect state',
                'text': [
                    'A property looks like an attribute to the caller but runs code underneath. Use a getter to compute values on demand and a setter to validate assignments. The real value is usually stored with a leading underscore by convention.',
                    'Because `__init__` assigns through the property, validation applies from the very first value. Callers never need to remember special setter methods.',
                ],
                'code': C('''
                    class Thermostat:
                        def __init__(self, celsius):
                            self.celsius = celsius

                        @property
                        def celsius(self):
                            return self._celsius

                        @celsius.setter
                        def celsius(self, value):
                            if not -30 <= value <= 45:
                                raise ValueError('out of range')
                            self._celsius = value

                        @property
                        def fahrenheit(self):
                            return self._celsius * 9 / 5 + 32

                    thermostat = Thermostat(20)
                    print(thermostat.fahrenheit)
                    try:
                        thermostat.celsius = 80
                    except ValueError as error:
                        print('rejected:', error)
                    print(thermostat.celsius)
                '''),
                'variation': 'Try thermostat.fahrenheit = 50 and read the error. Why is it read-only?',
                'check': ['Why does Thermostat(80) fail?',
                          ['__init__ assigns through the validating setter', 'Python limits numbers to 45', 'fahrenheit cannot exceed 100'],
                          'self.celsius = celsius in __init__ runs the setter.'],
                'practice': {
                    'prompt': 'Write a Rect class with width and height attributes and a read-only area property. Print the area, change width to 5, and print the area again.',
                    'starter': 'class Rect:\n    pass\n\nrect = Rect(3, 4)\nprint(rect.area)\nrect.width = 5\nprint(rect.area)',
                    'solution': 'class Rect:\n    def __init__(self, width, height):\n        self.width = width\n        self.height = height\n\n    @property\n    def area(self):\n        return self.width * self.height\n\nrect = Rect(3, 4)\nprint(rect.area)\nrect.width = 5\nprint(rect.area)',
                    'hint': 'A property recalculates each time it is read, so it always reflects the current width.',
                },
            },
            {
                'title': 'Container protocols and alternative constructors',
                'text': [
                    'Define `__len__` and `__getitem__` and your class supports `len()`, indexing, slicing, `in`, and `for` loops. Python falls back to `__getitem__` for iteration and membership when `__iter__` and `__contains__` are missing.',
                    'A `@classmethod` receives the class instead of an instance, which makes it ideal for alternative constructors such as `from_text`. Using `cls(...)` instead of the class name keeps it working for subclasses.',
                ],
                'code': C('''
                    class Deck:
                        def __init__(self, cards):
                            self._cards = list(cards)

                        @classmethod
                        def from_text(cls, text):
                            return cls(text.split(','))

                        def __len__(self):
                            return len(self._cards)

                        def __getitem__(self, index):
                            return self._cards[index]

                    deck = Deck.from_text('A,K,Q,J')
                    print(len(deck))
                    print(deck[0], deck[-1])
                    print(deck[1:3])
                    print('Q' in deck)
                    print(' '.join(deck))
                '''),
                'variation': 'Add reversed(deck) to the output. Which methods does it need?',
                'check': ['Which call creates a Deck without passing a list?',
                          ["Deck.from_text('A,K')", "Deck['A,K']", "len('A,K')"],
                          'The classmethod parses text and calls cls(...) for you.'],
                'practice': {
                    'prompt': "Write a Bag class that stores items and supports len() and the in operator through __len__ and __contains__. Print len(bag) and whether 'pen' is in it.",
                    'starter': "class Bag:\n    def __init__(self, *items):\n        self.items = list(items)\n\nbag = Bag('pen', 'cup', 'pen')\nprint(len(bag), 'pen' in bag)",
                    'solution': "class Bag:\n    def __init__(self, *items):\n        self.items = list(items)\n\n    def __len__(self):\n        return len(self.items)\n\n    def __contains__(self, item):\n        return item in self.items\n\nbag = Bag('pen', 'cup', 'pen')\nprint(len(bag), 'pen' in bag)",
                    'hint': '__contains__ receives the item being searched for and returns True or False.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Run a polymorphic payroll',
                'prompt': "Create Employee(name) with a pay() method, Hourly(name, rate, hours), and Salaried(name, annual) paying a twelfth of the annual salary. Print 'NAME: PAY' with two decimals for each employee, then 'Total: SUM'.",
                'starter': "# Write Employee, Hourly, and Salaried.\n\nstaff = [Hourly('Mina', 20, 40), Salaried('Jon', 60000), Hourly('Ravi', 18.5, 10)]",
                'solution': "class Employee:\n    def __init__(self, name):\n        self.name = name\n\n    def pay(self):\n        raise NotImplementedError\n\nclass Hourly(Employee):\n    def __init__(self, name, rate, hours):\n        super().__init__(name)\n        self.rate, self.hours = rate, hours\n\n    def pay(self):\n        return self.rate * self.hours\n\nclass Salaried(Employee):\n    def __init__(self, name, annual):\n        super().__init__(name)\n        self.annual = annual\n\n    def pay(self):\n        return self.annual / 12\n\nstaff = [Hourly('Mina', 20, 40), Salaried('Jon', 60000), Hourly('Ravi', 18.5, 10)]\ntotal = 0\nfor person in staff:\n    amount = person.pay()\n    total += amount\n    print(f'{person.name}: {amount:.2f}')\nprint(f'Total: {total:.2f}')",
                'hint': 'The loop only calls pay(). Each subclass decides how pay is calculated.',
            },
            {
                'id': 'exercise-2', 'title': 'Build an exact fraction type',
                'prompt': "Write Ratio(numerator, denominator) that stores the fraction in lowest terms using math.gcd. Support + with __add__, == with __eq__, and print as 'n/d'. Print Ratio(1, 4) + Ratio(1, 4), then Ratio(2, 4) == Ratio(1, 2), then Ratio(1, 3) + Ratio(1, 6).",
                'starter': 'import math\n\nclass Ratio:\n    pass\n',
                'solution': "import math\n\nclass Ratio:\n    def __init__(self, numerator, denominator):\n        divisor = math.gcd(numerator, denominator)\n        self.n = numerator // divisor\n        self.d = denominator // divisor\n\n    def __add__(self, other):\n        return Ratio(self.n * other.d + other.n * self.d, self.d * other.d)\n\n    def __eq__(self, other):\n        return (self.n, self.d) == (other.n, other.d)\n\n    def __str__(self):\n        return f'{self.n}/{self.d}'\n\nprint(Ratio(1, 4) + Ratio(1, 4))\nprint(Ratio(2, 4) == Ratio(1, 2))\nprint(Ratio(1, 3) + Ratio(1, 6))",
                'hint': 'a/b + c/d = (a*d + c*b) / (b*d). Reduce inside __init__ so every Ratio is normalized.',
            },
            {
                'id': 'project', 'title': 'Model an inventory',
                'prompt': "Write Product(name, price, quantity) with a value property and a repr like Product('pens', 1.5, 40). Write Inventory with add(), __len__, __iter__, __contains__ by product name, and most_valuable(). Print len, whether 'ink' is stocked, each product repr, the most valuable product's name, and the total value with two decimals.",
                'starter': "# Write Product and Inventory.\n\nstock = Inventory()\nstock.add(Product('pens', 1.5, 40))\nstock.add(Product('paper', 4.25, 12))\nstock.add(Product('ink', 22.0, 3))",
                'solution': "class Product:\n    def __init__(self, name, price, quantity):\n        self.name, self.price, self.quantity = name, price, quantity\n\n    @property\n    def value(self):\n        return self.price * self.quantity\n\n    def __repr__(self):\n        return f'Product({self.name!r}, {self.price}, {self.quantity})'\n\nclass Inventory:\n    def __init__(self):\n        self._products = []\n\n    def add(self, product):\n        self._products.append(product)\n\n    def __len__(self):\n        return len(self._products)\n\n    def __iter__(self):\n        return iter(self._products)\n\n    def __contains__(self, name):\n        return any(product.name == name for product in self._products)\n\n    def most_valuable(self):\n        return max(self._products, key=lambda product: product.value)\n\nstock = Inventory()\nstock.add(Product('pens', 1.5, 40))\nstock.add(Product('paper', 4.25, 12))\nstock.add(Product('ink', 22.0, 3))\nprint(len(stock))\nprint('ink' in stock)\nfor product in stock:\n    print(repr(product))\nprint(stock.most_valuable().name)\nprint(f'{sum(product.value for product in stock):.2f}')",
                'hint': "Use {self.name!r} in __repr__ so the name appears with quotes. max(..., key=...) finds the highest value.",
            },
            {
                'id': 'challenge', 'title': 'Challenge · Hashable, ordered points', 'optional': True,
                'prompt': 'Write Point(x, y) with __eq__ and __hash__ so equal points collapse in a set, and use functools.total_ordering with __lt__ (compare by distance from the origin, then x) so points sort. Print the number of unique points and the sorted unique points.',
                'starter': 'from functools import total_ordering\n\n# Write Point here.\n\npoints = [Point(3, 4), Point(1, 1), Point(3, 4), Point(0, 2), Point(4, 3)]',
                'solution': "from functools import total_ordering\n\n@total_ordering\nclass Point:\n    def __init__(self, x, y):\n        self.x, self.y = x, y\n\n    def _key(self):\n        return (self.x ** 2 + self.y ** 2, self.x)\n\n    def __eq__(self, other):\n        return (self.x, self.y) == (other.x, other.y)\n\n    def __hash__(self):\n        return hash((self.x, self.y))\n\n    def __lt__(self, other):\n        return self._key() < other._key()\n\n    def __repr__(self):\n        return f'Point({self.x}, {self.y})'\n\npoints = [Point(3, 4), Point(1, 1), Point(3, 4), Point(0, 2), Point(4, 3)]\nunique = set(points)\nprint(len(unique))\nprint(sorted(unique))",
                'hint': 'Objects that are equal must have equal hashes. Hash the same tuple you compare in __eq__.',
            },
        ],
    },
    # ------------------------------------------------------------------ 41
    {
        'day': 41,
        'title': 'Dataclasses, enums, and type hints',
        'summary': 'Describe data precisely with type hints, remove boilerplate with dataclasses, and replace magic strings with enums.',
        'source': 'https://docs.python.org/3/library/dataclasses.html',
        'guide': {
            'concept': 'Type hints document what a function expects. Dataclasses generate __init__, __repr__, and __eq__ from annotated fields, and enums give a fixed set of named values.',
            'build': 'Typed records for orders, versions, and a task board with statuses that cannot be misspelled.',
            'check': 'Print each dataclass. The generated repr shows every field, which makes mistakes easy to spot.',
            'ideas': [
                'Type hints describe intent; tools check them, Python does not.',
                '@dataclass writes the boring methods for you.',
                'Enums replace fragile strings with named constants.',
            ],
        },
        'example': C('''
            from dataclasses import dataclass

            @dataclass
            class Book:
                title: str
                pages: int

            print(Book('Dune', 412))
        '''),
        'traceTitle': 'What @dataclass generates',
        'trace': [
            ['title: str, priority: int = 3', 'Two annotated fields'],
            ['__init__', 'Task(title, priority=3)'],
            ['__repr__', "Task(title='Write tests', priority=1)"],
            ['__eq__', 'Equal when all fields are equal'],
        ],
        'topics': [
            {
                'title': 'Type hints',
                'text': [
                    'Annotations such as `prices: list[float]` and `-> float` say what a function expects and returns. Editors use them for autocompletion and tools such as mypy use them to find bugs before the code runs.',
                    'Python itself does not enforce hints at run time. The last call below passes integers and still works. Treat hints as precise documentation that machines can check.',
                ],
                'code': C('''
                    def total_price(prices: list[float], tax: float = 0.1) -> float:
                        return round(sum(prices) * (1 + tax), 2)

                    print(total_price([10.0, 5.5]))
                    print(total_price.__annotations__['return'])
                    print(total_price([1, 2], tax=0))
                '''),
                'variation': "Call total_price(['a']) and read the error. Which line actually fails?",
                'check': ['What happens when you pass the wrong type to an annotated function?',
                          ['Python runs it anyway; hints are not enforced', 'Python raises TypeError before calling it', 'The value is converted automatically'],
                          'Hints are for people and tools. Run-time checks must be written explicitly.'],
                'practice': {
                    'prompt': "Write initials(names: list[str]) -> str that returns the first letter of each name joined together. Print initials(['Grace', 'Hopper']).",
                    'starter': "def initials(names):\n    pass\n\nprint(initials(['Grace', 'Hopper']))",
                    'solution': "def initials(names: list[str]) -> str:\n    return ''.join(name[0] for name in names)\n\nprint(initials(['Grace', 'Hopper']))",
                    'hint': "''.join(...) combines the first letters with no separator.",
                },
            },
            {
                'title': 'Dataclasses',
                'text': [
                    '`@dataclass` reads the annotated class attributes and writes `__init__`, `__repr__`, and `__eq__` for you. A ten-line record class becomes three lines, and the repr shows every field.',
                    'Never use a mutable value such as `[]` as a default: it would be shared by every instance. Use `field(default_factory=list)` so each object gets its own list.',
                ],
                'code': C('''
                    from dataclasses import dataclass, field

                    @dataclass
                    class Task:
                        title: str
                        priority: int = 3
                        tags: list[str] = field(default_factory=list)

                    first = Task('Write tests', 1)
                    second = Task('Write tests', 1)
                    print(first)
                    print(first == second)
                    first.tags.append('qa')
                    print(second.tags)
                '''),
                'variation': 'Add a done: bool = False field and print a Task again.',
                'check': ['Why use field(default_factory=list) for tags?',
                          ['So each Task gets its own new list', 'Because dataclasses forbid lists', 'To make tags read-only'],
                          'A shared mutable default would leak changes between instances.'],
                'practice': {
                    'prompt': 'Create a dataclass Point with x and y and a method distance() returning the distance from the origin. Print Point(3, 4), then its distance.',
                    'starter': 'from dataclasses import dataclass\n\n# Write Point here.\n',
                    'solution': 'from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: float\n    y: float\n\n    def distance(self) -> float:\n        return (self.x ** 2 + self.y ** 2) ** 0.5\n\npoint = Point(3, 4)\nprint(point)\nprint(point.distance())',
                    'hint': 'Dataclasses can have ordinary methods. ** 0.5 is a square root.',
                },
            },
            {
                'title': 'Frozen, ordered, and validated dataclasses',
                'text': [
                    '`frozen=True` makes instances immutable, so they are safe to share and can be used as dictionary keys. `order=True` generates comparison methods that compare fields in order, which is perfect for version numbers.',
                    '`__post_init__` runs right after the generated `__init__`. Use it to validate or normalize fields so an invalid object can never exist.',
                ],
                'code': C('''
                    from dataclasses import dataclass

                    @dataclass(frozen=True, order=True)
                    class Version:
                        major: int
                        minor: int = 0
                        patch: int = 0

                        @classmethod
                        def parse(cls, text: str) -> 'Version':
                            return cls(*map(int, text.split('.')))

                    versions = [Version.parse(text) for text in ['1.10.0', '1.2.5', '0.9.9']]
                    print(max(versions))
                    print(sorted(versions)[0])
                    try:
                        versions[0].major = 2
                    except Exception as error:
                        print(type(error).__name__)
                '''),
                'variation': "Compare the strings '1.10.0' and '1.2.5' with max(). Why do versions need numbers?",
                'check': ['Why is 1.10.0 larger than 1.2.5 here?',
                          ['Fields are compared as integers, and 10 > 2', 'Longer strings are always larger', 'max() reads the patch number first'],
                          'order=True compares (major, minor, patch) tuples of integers.'],
                'practice': {
                    'prompt': "Write a dataclass Temperature(celsius: float) whose __post_init__ raises ValueError below -273.15. Print Temperature(25), then try Temperature(-300) and print 'invalid' when it fails.",
                    'starter': 'from dataclasses import dataclass\n\n# Write Temperature here.\n',
                    'solution': "from dataclasses import dataclass\n\n@dataclass\nclass Temperature:\n    celsius: float\n\n    def __post_init__(self):\n        if self.celsius < -273.15:\n            raise ValueError('below absolute zero')\n\nprint(Temperature(25))\ntry:\n    Temperature(-300)\nexcept ValueError:\n    print('invalid')",
                    'hint': '__post_init__ takes only self. The fields are already set when it runs.',
                },
            },
            {
                'title': 'Enums',
                'text': [
                    "An `Enum` defines a fixed set of named values. Using `Status.DONE` instead of the string `'done'` means a typo becomes an immediate `AttributeError` rather than a silent bug. `auto()` numbers the members for you.",
                    "Members have a `.name` and a `.value`, compare by identity with `is`, iterate in definition order, and can be looked up by name with `Status['DONE']` or by value with `Status(3)`.",
                ],
                'code': C('''
                    from enum import Enum, auto

                    class Status(Enum):
                        TODO = auto()
                        DOING = auto()
                        DONE = auto()

                    def advance(status: Status) -> Status:
                        order = list(Status)
                        index = order.index(status)
                        return order[min(index + 1, len(order) - 1)]

                    status = advance(Status.TODO)
                    print(status, status.name, status.value)
                    print(advance(Status.DONE) is Status.DONE)
                    print(Status['DONE'])
                '''),
                'variation': 'Print Status(1) and Status.TODO == 1. Are they what you expected?',
                'check': ['What is the advantage of Status.DONE over the string "done"?',
                          ['A misspelling fails immediately instead of silently', 'Enums use less memory than strings', 'Enums can be changed at run time'],
                          'Only defined members exist, so typos raise an error.'],
                'practice': {
                    'prompt': 'Create an Enum Coin with PENNY = 1, NICKEL = 5, and DIME = 10. Print the total value of the purse.',
                    'starter': 'from enum import Enum\n\n# Write Coin here.\n\npurse = [Coin.DIME, Coin.PENNY, Coin.DIME, Coin.NICKEL]',
                    'solution': 'from enum import Enum\n\nclass Coin(Enum):\n    PENNY = 1\n    NICKEL = 5\n    DIME = 10\n\npurse = [Coin.DIME, Coin.PENNY, Coin.DIME, Coin.NICKEL]\nprint(sum(coin.value for coin in purse))',
                    'hint': 'Add up coin.value for each member in the list.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Total an order of line items',
                'prompt': "Create a dataclass LineItem(name: str, quantity: int, unit_price: float) with a subtotal property. Print each item as 'NAME xQTY = SUBTOTAL' with two decimals, then 'Order total: TOTAL'.",
                'starter': "from dataclasses import dataclass\n\n# Write LineItem.\n\nitems = [LineItem('notebook', 3, 2.5), LineItem('pen', 10, 0.99), LineItem('bag', 1, 24.0)]",
                'solution': "from dataclasses import dataclass\n\n@dataclass\nclass LineItem:\n    name: str\n    quantity: int\n    unit_price: float\n\n    @property\n    def subtotal(self) -> float:\n        return self.quantity * self.unit_price\n\nitems = [LineItem('notebook', 3, 2.5), LineItem('pen', 10, 0.99), LineItem('bag', 1, 24.0)]\nfor item in items:\n    print(f'{item.name} x{item.quantity} = {item.subtotal:.2f}')\nprint(f'Order total: {sum(item.subtotal for item in items):.2f}')",
                'hint': 'A property works inside a dataclass just like in a normal class.',
            },
            {
                'id': 'exercise-2', 'title': 'Sort tasks by an enum priority',
                'prompt': 'Create Priority(Enum) with LOW = 1, MEDIUM = 2, HIGH = 3 and a dataclass Ticket(title, priority). Sort the tickets from highest to lowest priority, breaking ties alphabetically by title, and print "PRIORITY  title" lines using the member name.',
                'starter': "from dataclasses import dataclass\nfrom enum import Enum\n\n# Write Priority and Ticket.\n\ntickets = [Ticket('update docs', Priority.LOW), Ticket('fix login', Priority.HIGH),\n           Ticket('add tests', Priority.MEDIUM), Ticket('patch crash', Priority.HIGH)]",
                'solution': "from dataclasses import dataclass\nfrom enum import Enum\n\nclass Priority(Enum):\n    LOW = 1\n    MEDIUM = 2\n    HIGH = 3\n\n@dataclass\nclass Ticket:\n    title: str\n    priority: Priority\n\ntickets = [Ticket('update docs', Priority.LOW), Ticket('fix login', Priority.HIGH),\n           Ticket('add tests', Priority.MEDIUM), Ticket('patch crash', Priority.HIGH)]\nfor ticket in sorted(tickets, key=lambda t: (-t.priority.value, t.title)):\n    print(f'{ticket.priority.name}  {ticket.title}')",
                'hint': 'Sort with key=lambda t: (-t.priority.value, t.title). The minus sign reverses only the priority.',
            },
            {
                'id': 'project', 'title': 'Build a typed task board',
                'prompt': "Use Status(Enum) with TODO, DOING, DONE, a dataclass Card(title: str, points: int, status: Status = Status.TODO), and a Board dataclass holding a list of cards. Give Board move(title, status) and points_by_status() returning a dict in enum order. Apply the starter moves and print 'STATUS: points' for each status, then the completion percentage as a whole number.",
                'starter': C('''
                    from dataclasses import dataclass, field
                    from enum import Enum

                    # Write Status, Card, and Board.

                    board = Board([Card('login page', 5), Card('api client', 8), Card('docs', 2), Card('tests', 3)])
                    board.move('login page', Status.DONE)
                    board.move('api client', Status.DOING)
                    board.move('tests', Status.DONE)
                '''),
                'solution': C('''
                    from dataclasses import dataclass, field
                    from enum import Enum

                    class Status(Enum):
                        TODO = 'todo'
                        DOING = 'doing'
                        DONE = 'done'

                    @dataclass
                    class Card:
                        title: str
                        points: int
                        status: Status = Status.TODO

                    @dataclass
                    class Board:
                        cards: list[Card] = field(default_factory=list)

                        def move(self, title: str, status: Status) -> None:
                            for card in self.cards:
                                if card.title == title:
                                    card.status = status
                                    return
                            raise KeyError(title)

                        def points_by_status(self) -> dict[Status, int]:
                            totals = {status: 0 for status in Status}
                            for card in self.cards:
                                totals[card.status] += card.points
                            return totals

                    board = Board([Card('login page', 5), Card('api client', 8), Card('docs', 2), Card('tests', 3)])
                    board.move('login page', Status.DONE)
                    board.move('api client', Status.DOING)
                    board.move('tests', Status.DONE)
                    totals = board.points_by_status()
                    for status, points in totals.items():
                        print(f'{status.name}: {points}')
                    print(f'{round(totals[Status.DONE] / sum(totals.values()) * 100)}% complete')
                '''),
                'hint': 'Start the totals dict with {status: 0 for status in Status} so every status appears, in order.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Round-trip dataclasses through JSON', 'optional': True,
                'prompt': 'Convert a list of Order dataclasses to a JSON string with dataclasses.asdict, print it, then rebuild the orders from that JSON with Order(**data) and print whether the rebuilt list equals the original.',
                'starter': "import json\nfrom dataclasses import asdict, dataclass\n\n@dataclass\nclass Order:\n    id: int\n    customer: str\n    total: float\n\norders = [Order(1, 'Ada', 19.5), Order(2, 'Lin', 7.25)]",
                'solution': "import json\nfrom dataclasses import asdict, dataclass\n\n@dataclass\nclass Order:\n    id: int\n    customer: str\n    total: float\n\norders = [Order(1, 'Ada', 19.5), Order(2, 'Lin', 7.25)]\ntext = json.dumps([asdict(order) for order in orders])\nprint(text)\nrebuilt = [Order(**data) for data in json.loads(text)]\nprint(rebuilt == orders)",
                'hint': 'asdict(order) returns a plain dictionary that json.dumps understands. ** unpacks a dictionary into keyword arguments.',
            },
        ],
    },
    # ------------------------------------------------------------------ 42
    {
        'day': 42,
        'title': 'The standard library toolbox',
        'summary': 'Solve everyday problems in a few lines with collections, itertools, and functools instead of writing loops from scratch.',
        'source': 'https://docs.python.org/3/library/itertools.html',
        'guide': {
            'concept': "Python's standard library already contains fast, tested building blocks for counting, grouping, windowing, and caching. Knowing them is a large part of writing professional Python.",
            'build': 'Word counters, sliding windows, grouped reports, an LRU cache, and a sales analytics summary.',
            'check': 'Compare the toolbox version with a hand-written loop on a tiny input to confirm they agree.',
            'ideas': [
                'Counter, defaultdict, namedtuple, and deque cover common data shapes.',
                'itertools combines, slices, and groups iterables lazily.',
                'functools caches, pre-fills, and folds functions.',
            ],
        },
        'example': C('''
            from collections import Counter

            print(Counter('banana').most_common(2))
        '''),
        'traceTitle': 'Group consecutive rows with groupby',
        'trace': [
            ["('fruit', 'apple')", "New key 'fruit' starts a group"],
            ["('fruit', 'pear')", 'Same key, same group'],
            ["('veg', 'kale')", "Key changes: new group 'veg'"],
            ['Sort first', 'groupby only merges neighbouring rows'],
        ],
        'topics': [
            {
                'title': 'Counter and defaultdict',
                'text': [
                    '`Counter` counts hashable items in one line and `most_common(n)` returns the top entries. Counters can also be added and subtracted, which makes comparing two tallies easy.',
                    '`defaultdict(list)` creates a missing key with an empty list the first time you touch it, so grouping needs no `if key not in` checks. Convert it with `dict()` when printing for a cleaner display.',
                ],
                'code': C('''
                    from collections import Counter, defaultdict

                    words = 'the cat and the hat and the bat'.split()
                    counts = Counter(words)
                    print(counts.most_common(2))

                    by_letter = defaultdict(list)
                    for word in words:
                        by_letter[word[0]].append(word)
                    print(dict(by_letter))
                '''),
                'variation': "Print counts['dog']. What does a Counter return for a missing key?",
                'check': ['What does defaultdict(list) do when you read a missing key?',
                          ['Creates it with an empty list', 'Raises KeyError', 'Returns None without storing anything'],
                          'The factory, list, builds the default value and stores it.'],
                'practice': {
                    'prompt': "Use Counter to print the single most common letter in 'mississippi' together with its count.",
                    'starter': "from collections import Counter\n\nword = 'mississippi'",
                    'solution': "from collections import Counter\n\nword = 'mississippi'\nprint(Counter(word).most_common(1))",
                    'hint': 'most_common(1) returns a list containing one (letter, count) pair.',
                },
            },
            {
                'title': 'namedtuple and deque',
                'text': [
                    'A `namedtuple` is a lightweight, immutable record whose fields are readable by name. It is still a tuple, so it unpacks, compares, and sorts like one.',
                    '`deque` is a double-ended queue with fast appends and pops on both sides. With `maxlen`, it keeps only the most recent items, which is perfect for sliding windows and recent-history buffers.',
                ],
                'code': C('''
                    from collections import deque, namedtuple

                    Reading = namedtuple('Reading', 'sensor value')
                    reading = Reading('t1', 21.5)
                    print(reading.sensor, reading.value, reading)

                    recent = deque(maxlen=3)
                    for value in [5, 8, 2, 9, 4]:
                        recent.append(value)
                    print(list(recent))
                    recent.appendleft(0)
                    print(list(recent))
                '''),
                'variation': 'Call recent.rotate(1) and print the deque.',
                'check': ['What happens when you append to a full deque(maxlen=3)?',
                          ['The oldest item on the other end is dropped', 'It raises an error', 'It grows to four items'],
                          'A bounded deque discards from the opposite end.'],
                'practice': {
                    'prompt': 'Feed the readings into a deque with maxlen=2 and print the window as a list after every append.',
                    'starter': 'from collections import deque\n\nreadings = [1, 2, 3]',
                    'solution': 'from collections import deque\n\nreadings = [1, 2, 3]\nwindow = deque(maxlen=2)\nfor value in readings:\n    window.append(value)\n    print(list(window))',
                    'hint': 'Create the deque once, before the loop.',
                },
            },
            {
                'title': 'itertools',
                'text': [
                    '`itertools` provides lazy building blocks: `chain` joins iterables, `islice` takes a slice of any iterator (even an infinite `count`), `accumulate` produces running totals, and `combinations` lists every pairing.',
                    '`groupby` groups consecutive items with the same key. It only merges neighbours, so sort the data by the same key first. Each group is itself an iterator that you must consume before moving on.',
                ],
                'code': C('''
                    from itertools import accumulate, chain, combinations, count, groupby, islice

                    print(list(chain([1, 2], (3, 4))))
                    print(list(islice(count(10, 5), 3)))
                    print(list(accumulate([3, 1, 4])))
                    print([''.join(pair) for pair in combinations('ABC', 2)])
                    rows = [('fruit', 'apple'), ('fruit', 'pear'), ('veg', 'kale')]
                    for kind, group in groupby(rows, key=lambda row: row[0]):
                        print(kind, [name for _, name in group])
                '''),
                'variation': 'Move the veg row to the front of rows and predict the groupby output.',
                'check': ['Why should you usually sort before groupby?',
                          ['groupby only joins neighbouring items with equal keys', 'groupby requires sorted keys or it fails', 'Sorting makes the groups immutable'],
                          'Unsorted data produces several groups for the same key.'],
                'practice': {
                    'prompt': 'Use itertools.pairwise to print the list of differences between consecutive readings.',
                    'starter': 'from itertools import pairwise\n\nreadings = [3, 7, 4, 10]',
                    'solution': 'from itertools import pairwise\n\nreadings = [3, 7, 4, 10]\nprint([b - a for a, b in pairwise(readings)])',
                    'hint': 'pairwise yields (first, second), (second, third), and so on.',
                },
            },
            {
                'title': 'functools',
                'text': [
                    '`lru_cache` remembers results for each set of arguments, turning a slow recursive function into a fast one with a single line. `cache_info()` shows how often the cache helped.',
                    '`partial` pre-fills some arguments to create a simpler function, and `reduce` folds a sequence into one value. Combined with the `operator` module they replace many small lambdas.',
                ],
                'code': C('''
                    import operator
                    from functools import lru_cache, partial, reduce

                    @lru_cache(maxsize=None)
                    def ways(steps):
                        if steps <= 1:
                            return 1
                        return ways(steps - 1) + ways(steps - 2)

                    print(ways(40))
                    print(ways.cache_info().hits)

                    to_binary = partial(int, base=2)
                    print(to_binary('1011'))
                    print(reduce(operator.mul, [2, 3, 4]))
                '''),
                'variation': 'Remove @lru_cache and try ways(30). Notice how much longer it takes.',
                'check': ['What does partial(int, base=2) create?',
                          ['A new function that parses binary text', 'An integer equal to 2', 'A cached copy of int'],
                          'partial fixes base=2 so you only pass the text.'],
                'practice': {
                    'prompt': 'Use functools.partial with the built-in pow to create square, then print square(9).',
                    'starter': 'from functools import partial\n\n# Create square with partial.',
                    'solution': 'from functools import partial\n\nsquare = partial(pow, exp=2)\nprint(square(9))',
                    'hint': 'pow accepts base and exp as keyword arguments, so partial(pow, exp=2) works.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Find the top words',
                'prompt': "Ignoring case and the punctuation .,!?, print the three most common words as 'word count', one per line.",
                'starter': "from collections import Counter\n\ntext = 'The quick fox! The lazy dog. The fox, the dog, and THE end?'",
                'solution': "from collections import Counter\n\ntext = 'The quick fox! The lazy dog. The fox, the dog, and THE end?'\nfor mark in '.,!?':\n    text = text.replace(mark, '')\nfor word, count in Counter(text.lower().split()).most_common(3):\n    print(word, count)",
                'hint': 'Remove the punctuation, lower-case the text, then split it into words for Counter.',
            },
            {
                'id': 'exercise-2', 'title': 'Total transactions per day',
                'prompt': "Sort the transactions by date, group them with itertools.groupby, and print 'DATE: TOTAL' for each day in date order.",
                'starter': "from itertools import groupby\n\ntransactions = [('2026-03-02', 40), ('2026-03-01', 15), ('2026-03-02', 5), ('2026-03-01', 20), ('2026-03-03', 9)]",
                'solution': "from itertools import groupby\n\ntransactions = [('2026-03-02', 40), ('2026-03-01', 15), ('2026-03-02', 5), ('2026-03-01', 20), ('2026-03-03', 9)]\nordered = sorted(transactions, key=lambda row: row[0])\nfor day, rows in groupby(ordered, key=lambda row: row[0]):\n    print(f'{day}: {sum(amount for _, amount in rows)}')",
                'hint': 'Sort and group with the same key function.',
            },
            {
                'id': 'project', 'title': 'Analyze sales with the standard library',
                'prompt': "Store each sale as a namedtuple Sale(region, product, amount). Print revenue per region in alphabetical order as 'REGION: TOTAL', the most frequently sold product as 'Top product: NAME (N sales)', and the running revenue in input order as a list using itertools.accumulate.",
                'starter': "from collections import Counter, defaultdict, namedtuple\nfrom itertools import accumulate\n\nrows = [('north', 'tea', 12), ('south', 'coffee', 20), ('north', 'coffee', 18), ('east', 'tea', 7), ('south', 'tea', 9)]",
                'solution': "from collections import Counter, defaultdict, namedtuple\nfrom itertools import accumulate\n\nrows = [('north', 'tea', 12), ('south', 'coffee', 20), ('north', 'coffee', 18), ('east', 'tea', 7), ('south', 'tea', 9)]\nSale = namedtuple('Sale', 'region product amount')\nsales = [Sale(*row) for row in rows]\nrevenue = defaultdict(int)\nfor sale in sales:\n    revenue[sale.region] += sale.amount\nfor region in sorted(revenue):\n    print(f'{region}: {revenue[region]}')\nproduct, count = Counter(sale.product for sale in sales).most_common(1)[0]\nprint(f'Top product: {product} ({count} sales)')\nprint(list(accumulate(sale.amount for sale in sales)))",
                'hint': 'Sale(*row) unpacks each tuple into the three fields.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Build an LRU cache', 'optional': True,
                'prompt': "Write LRUCache(capacity) using collections.OrderedDict with get(key) returning None when missing and put(key, value) evicting the least recently used key when full. Run the starter operations and print the result of each get followed by the final keys as a list.",
                'starter': "from collections import OrderedDict\n\nclass LRUCache:\n    pass\n\ncache = LRUCache(2)\ncache.put('a', 1)\ncache.put('b', 2)\nprint(cache.get('a'))\ncache.put('c', 3)\nprint(cache.get('b'))\nprint(cache.get('c'))",
                'solution': "from collections import OrderedDict\n\nclass LRUCache:\n    def __init__(self, capacity):\n        self.capacity = capacity\n        self.items = OrderedDict()\n\n    def get(self, key):\n        if key not in self.items:\n            return None\n        self.items.move_to_end(key)\n        return self.items[key]\n\n    def put(self, key, value):\n        self.items[key] = value\n        self.items.move_to_end(key)\n        if len(self.items) > self.capacity:\n            self.items.popitem(last=False)\n\ncache = LRUCache(2)\ncache.put('a', 1)\ncache.put('b', 2)\nprint(cache.get('a'))\ncache.put('c', 3)\nprint(cache.get('b'))\nprint(cache.get('c'))\nprint(list(cache.items))",
                'hint': 'move_to_end marks a key as recently used. popitem(last=False) removes the oldest one.',
            },
        ],
    },
]
