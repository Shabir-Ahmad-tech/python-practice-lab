r"""Intermediate Python, second half: lazy iteration, context managers, and working with text."""

from dsl import blanks, chapter, choice, code, fix, lesson, order, predict, step

LAZY = chapter(
    'Iterators, generators, and context managers',
    'See what a for loop really does, produce values one at a time, and clean up safely with the with statement.',
    [
        lesson(
            'Iterators and the iterator protocol',
            ['Tell an iterable from an iterator', 'Step through values with iter() and next()', 'Write a class that works in a for loop'],
            [
                'A list is an **iterable**: something you can loop over. When a `for` loop starts, Python calls `iter()` on it to get an **iterator**, a small object that remembers how far it has got.',
                '`next(iterator)` returns the next value. When nothing is left, it raises `StopIteration`. A `for` loop catches that for you and simply ends.',
                'Your own class joins in by defining `__iter__` (return the iterator) and `__next__` (return the next value, or raise `StopIteration`).',
            ],
            '''
            colors = ["red", "green"]
            walker = iter(colors)
            print(next(walker))
            print(next(walker))
            print(next(walker, "nothing left"))

            class Countdown:
                def __init__(self, start):
                    self.current = start

                def __iter__(self):
                    return self

                def __next__(self):
                    if self.current == 0:
                        raise StopIteration
                    self.current -= 1
                    return self.current + 1

            for n in Countdown(3):
                print(n)
            ''',
            [
                blanks('Step through a playlist', [
                    step('Make an iterator called `player` from `songs`.',
                         ("calls('iter') and type(var('player')).__name__ == 'list_iterator'", 'Use player = iter(songs).')),
                    step('Use `next()` to take the first song and store it in `now_playing`.',
                         ("var('now_playing') == 'Intro'", 'now_playing = next(player)')),
                    step('Loop over `player` to print what is left. The first song must not appear again.',
                         ("lines == ['Now: Intro', 'Up next: Sunrise', 'Up next: Finale']", 'Loop over player, not songs: the iterator remembers that Intro is already taken.')),
                ], '''
                songs = ["Intro", "Sunrise", "Finale"]
                player = ____(songs)
                now_playing = ____(player)
                print("Now:", now_playing)
                for song in ____:
                    print("Up next:", song)
                ''', '''
                songs = ["Intro", "Sunrise", "Finale"]
                player = iter(songs)
                now_playing = next(player)
                print("Now:", now_playing)
                for song in player:
                    print("Up next:", song)
                '''),
                code('An iterator of even numbers', [
                    step('Define a class `Evens` whose `__init__(self, limit)` stores the limit and sets `self.current = 0`.',
                         ("call('Evens', 6).limit == 6 and call('Evens', 6).current == 0", 'Set self.limit = limit and self.current = 0.')),
                    step('Add `__iter__`, which returns the object itself.',
                         ("(lambda e: iter(e) is e)(call('Evens', 6))", '__iter__ only needs: return self')),
                    step('Add `__next__`: move `current` up by 2 and return it, or raise `StopIteration` once it would pass the limit.',
                         ("list(call('Evens', 6)) == [2, 4, 6]", 'First check: if self.current + 2 > self.limit: raise StopIteration'),
                         ("list(call('Evens', 1)) == []", 'A limit of 1 should give no values at all.')),
                    step('Print `list(Evens(10))` and then `sum(Evens(10))`.',
                         ("lines[-2:] == ['[2, 4, 6, 8, 10]', '30']", 'Anything that accepts an iterable, such as list() and sum(), now works with your class.')),
                ], '# Write the Evens class\n', '''
                class Evens:
                    def __init__(self, limit):
                        self.limit = limit
                        self.current = 0

                    def __iter__(self):
                        return self

                    def __next__(self):
                        if self.current + 2 > self.limit:
                            raise StopIteration
                        self.current += 2
                        return self.current

                print(list(Evens(10)))
                print(sum(Evens(10)))
                ''', hint='Look back at Countdown in the example. Evens has the same three methods, but counts up in twos.'),
                predict('''
                numbers = iter([1, 2, 3, 4])
                next(numbers)
                print(sum(numbers), sum(numbers))
                ''', '9 0', ['9 9', '10 10', '10 0'], 'next() used up the 1. The first sum takes 2 + 3 + 4, and then the iterator is empty.'),
                choice('What does a for loop do when next() raises StopIteration?', 'It ends normally',
                       ['It crashes with StopIteration', 'It starts again from the beginning', 'It returns None for the missing value'],
                       'StopIteration is the agreed signal for "no more values", and for handles it for you.'),
            ], minutes=10),
        lesson(
            'Generators and yield',
            ['Write a generator function with yield', 'Understand when its code runs', 'Produce an endless sequence safely'],
            [
                'Writing an iterator class takes three methods. A **generator function** does the same job with one keyword: use `yield` where you would hand out a value.',
                'Calling a generator function does not run its body. It returns a generator. Each `next()` runs the code up to the following `yield`, hands over that value, and **pauses** there with all its variables intact.',
                'Because values are made only when asked for, a generator can even be endless. Just make sure something stops asking, such as `break` or `itertools.islice`.',
            ],
            '''
            def countdown(n):
                print("starting")
                while n > 0:
                    yield n
                    n -= 1

            timer = countdown(3)
            print("nothing has run yet")
            print(next(timer))
            print(list(timer))

            def naturals():
                n = 1
                while True:
                    yield n
                    n += 1

            for n in naturals():
                if n > 4:
                    break
                print(n, end=" ")
            ''',
            [
                blanks('Your first generator', [
                    step('Complete `squares(limit)` so that it yields 1, 4, 9, … up to `limit` squared.',
                         ("list(call('squares', 4)) == [1, 4, 9, 16]", 'Loop over range(1, limit + 1) and yield n * n.'),
                         ("uses('Yield')", 'Use yield, not return: return would stop after the first value.')),
                    step('Print the squares up to 5 as a list.',
                         ("'[1, 4, 9, 16, 25]' in lines", 'print(list(squares(5)))')),
                ], '''
                def squares(limit):
                    for n in range(1, ____):
                        ____ n * n

                print(list(squares(5)))
                ''', '''
                def squares(limit):
                    for n in range(1, limit + 1):
                        yield n * n

                print(list(squares(5)))
                '''),
                code('Batches and running averages', [
                    step('Write a generator `batches(items, size)` that yields the list `items` in slices of `size`. The last batch may be shorter.',
                         ("list(call('batches', [1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]", 'for start in range(0, len(items), size): yield items[start:start + size]'),
                         ("type(call('batches', [1], 1)).__name__ == 'generator'", 'Use yield so that batches returns a generator.')),
                    step('Write a generator `running_average(numbers)` that yields the average of the values seen so far, rounded to 1 decimal.',
                         ("list(call('running_average', [10, 20, 60])) == [10.0, 15.0, 30.0]", 'Keep a total, count with enumerate(numbers, start=1), and yield round(total / count, 1).')),
                    step('Print each batch of `orders` in threes on its own line, then print the running averages of `ratings` as a list.',
                         ("lines[-4:] == ['[101, 102, 103]', '[104, 105, 106]', '[107]', '[4.0, 4.5, 4.0]']", 'for batch in batches(orders, 3): print(batch), then print(list(running_average(ratings))).')),
                ], 'orders = [101, 102, 103, 104, 105, 106, 107]\nratings = [4, 5, 3]\n', '''
                orders = [101, 102, 103, 104, 105, 106, 107]
                ratings = [4, 5, 3]

                def batches(items, size):
                    for start in range(0, len(items), size):
                        yield items[start:start + size]

                def running_average(numbers):
                    total = 0
                    for count, number in enumerate(numbers, start=1):
                        total += number
                        yield round(total / count, 1)

                for batch in batches(orders, 3):
                    print(batch)
                print(list(running_average(ratings)))
                '''),
                predict('''
                def steps():
                    print("A")
                    yield 1
                    print("B")
                    yield 2

                walk = steps()
                print("start")
                print(next(walk))
                ''', 'start\nA\n1', ['A\nstart\n1', 'start\n1', 'start\nA\nB\n1'], 'Calling steps() runs nothing. next() runs up to the first yield, so B is never reached.'),
                order('Arrange a generator that yields only the long words, then print them.', '''
                def long_words(words):
                    for word in words:
                        if len(word) > 3:
                            yield word
                print(list(long_words(["tea", "coffee", "milk"])))
                ''', 'The loop visits every word, the if filters them, and yield hands over those that pass.'),
            ], minutes=11),
        lesson(
            'Lazy pipelines and itertools',
            ['Write generator expressions', 'Chain lazy steps into a pipeline', 'Use islice, chain, and groupby from itertools'],
            [
                'Swap a comprehension’s square brackets for round ones and you get a **generator expression**: `(n * n for n in numbers)`. It computes values only when asked, so it uses almost no memory.',
                'Generators chain nicely: one cleans the lines, the next filters them, the last adds them up. Each item flows through the whole **pipeline** before the next one starts.',
                'The `itertools` module has ready-made lazy tools. `islice(items, n)` takes the first `n` values, `chain(a, b)` joins iterables, `count(start)` counts forever, and `groupby` groups neighbours that share a key (sort first).',
            ],
            '''
            from itertools import chain, count, groupby, islice

            lines = ["12", "", "7", "oops", "30"]
            cleaned = (line.strip() for line in lines)
            numbers = (int(line) for line in cleaned if line.isdigit())
            print(sum(numbers))

            print(list(islice(count(10), 3)))
            print(list(chain("ab", [1, 2])))

            words = sorted(["bear", "ant", "bee", "ape"])
            for letter, group in groupby(words, key=lambda word: word[0]):
                print(letter, list(group))
            ''',
            [
                code('A log pipeline', [
                    step('Create a generator expression `errors` with the lines of `LOG` that start with `"ERROR"`.',
                         ("uses('GeneratorExp')", 'Use round brackets: errors = (line for line in LOG if line.startswith("ERROR"))'),
                         ("type(var('errors')).__name__ == 'generator'", 'errors should be a generator, not a list.')),
                    step('Create a second generator expression `messages` that takes each error and keeps only the text after `": "`.',
                         ("type(var('messages')).__name__ == 'generator'", 'messages = (line.split(": ")[1] for line in errors)')),
                    step('Use `islice` to print a list of the first two messages.',
                         ("calls('islice')", 'Import it with: from itertools import islice'),
                         ("lines == [\"['disk full', 'timeout']\"]", 'print(list(islice(messages, 2)))')),
                ], '''
                LOG = [
                    "INFO: started",
                    "ERROR: disk full",
                    "INFO: retrying",
                    "ERROR: timeout",
                    "ERROR: no route",
                ]
                ''', '''
                from itertools import islice

                LOG = [
                    "INFO: started",
                    "ERROR: disk full",
                    "INFO: retrying",
                    "ERROR: timeout",
                    "ERROR: no route",
                ]
                errors = (line for line in LOG if line.startswith("ERROR"))
                messages = (line.split(": ")[1] for line in errors)
                print(list(islice(messages, 2)))
                '''),
                fix('Groups that come out twice', [
                    step('The report shows `fruit` twice. Fix it so that each category appears once, in alphabetical order.',
                         ("[line.split(':')[0] for line in lines] == ['fruit', 'veg']", 'groupby only joins neighbours. Sort the items by the same key first.')),
                    step('Each category should list all its products.',
                         ("lines == ['fruit: apple, pear', 'veg: leek']", 'groupby(sorted(items, key=category), key=category)')),
                ], '''
                from itertools import groupby

                items = [("fruit", "apple"), ("veg", "leek"), ("fruit", "pear")]

                def category(item):
                    return item[0]

                for name, group in groupby(items, key=category):
                    print(name + ": " + ", ".join(product for _, product in group))
                ''', '''
                from itertools import groupby

                items = [("fruit", "apple"), ("veg", "leek"), ("fruit", "pear")]

                def category(item):
                    return item[0]

                for name, group in groupby(sorted(items, key=category), key=category):
                    print(name + ": " + ", ".join(product for _, product in group))
                ''', intro='`groupby` starts a new group every time the key changes.'),
                predict('''
                from itertools import chain, islice

                print(list(islice(chain([1, 2], [3, 4], [5]), 1, 4)))
                ''', '[2, 3, 4]', ['[1, 2, 3, 4]', '[1, 2, 3]', '[[3, 4]]'], 'chain gives 1 2 3 4 5, and islice with (1, 4) works like the slice [1:4].'),
                choice('When is a generator expression a better choice than a list comprehension?', 'When you go through the values once and there may be very many',
                       ['When you need to index into the result', 'When you need to loop over it several times', 'When you need its length'],
                       'A generator can only be used once and has no length or indexes, but it never holds all the values in memory.'),
            ], minutes=11),
        lesson(
            'Context managers',
            ['Know what with guarantees', 'Write a context manager with @contextmanager', 'Write one as a class with __enter__ and __exit__'],
            [
                '`with open(...) as file:` closes the file even if the code inside fails. Any object that can do this is a **context manager**: it has a set-up step and a clean-up step that always runs.',
                'The quickest way to write one is `@contextmanager` from `contextlib`. Code before `yield` is the set-up, the yielded value is what `as` receives, and code after it is the clean-up. Put the `yield` inside `try` and the clean-up in `finally`.',
                'As a class, `__enter__` does the set-up and returns the `as` value, and `__exit__` does the clean-up. If `__exit__` returns a true value, the error is swallowed, so normally return nothing.',
            ],
            '''
            from contextlib import contextmanager

            @contextmanager
            def section(title):
                print(f"<{title}>")
                try:
                    yield title.upper()
                finally:
                    print(f"</{title}>")

            with section("menu") as name:
                print("inside", name)

            try:
                with section("broken"):
                    raise ValueError("something failed")
            except ValueError as error:
                print("caught:", error)
            ''',
            [
                blanks('A temporary setting', [
                    step('Complete `temporary(settings, key, value)`: it sets a new value, pauses for the `with` block, and then restores the old value.',
                         ("uses('Yield') and calls('temporary')", 'The gap inside try is the keyword yield.'),
                         ("lines[:2] == ['during: dark', 'after: light']", 'In finally, put old back: settings[key] = old')),
                    step('The old value must come back even when the block fails.',
                         ("lines[-1] == 'after error: light'", 'Clean-up belongs in finally, so it runs after errors too.')),
                ], '''
                from contextlib import contextmanager

                @contextmanager
                def temporary(settings, key, value):
                    old = settings[key]
                    settings[key] = value
                    try:
                        ____
                    ____:
                        settings[key] = ____

                settings = {"theme": "light"}
                with temporary(settings, "theme", "dark"):
                    print("during:", settings["theme"])
                print("after:", settings["theme"])
                try:
                    with temporary(settings, "theme", "blue"):
                        raise RuntimeError("oops")
                except RuntimeError:
                    print("after error:", settings["theme"])
                ''', '''
                from contextlib import contextmanager

                @contextmanager
                def temporary(settings, key, value):
                    old = settings[key]
                    settings[key] = value
                    try:
                        yield
                    finally:
                        settings[key] = old

                settings = {"theme": "light"}
                with temporary(settings, "theme", "dark"):
                    print("during:", settings["theme"])
                print("after:", settings["theme"])
                try:
                    with temporary(settings, "theme", "blue"):
                        raise RuntimeError("oops")
                except RuntimeError:
                    print("after error:", settings["theme"])
                '''),
                code('Commit or roll back', [
                    step('Define a class `Transaction` whose `__init__(self, account)` stores a dictionary such as `{"balance": 100}`.',
                         ("call('Transaction', {'balance': 1}).account == {'balance': 1}", 'self.account = account')),
                    step('Add `__enter__`: save a copy of the account in `self.saved` and return the account.',
                         ("(lambda t: t.__enter__() is t.account and t.saved == {'balance': 5} and t.saved is not t.account)(call('Transaction', {'balance': 5}))", 'self.saved = dict(self.account), then return self.account')),
                    step('Add `__exit__(self, exc_type, exc, tb)`: if there was an error (`exc_type` is not `None`), put the saved values back. Do not hide the error.',
                         ("(lambda t: (t.__enter__().update(balance=0), t.__exit__(ValueError, ValueError(), None), t.account['balance'])[-1])(call('Transaction', {'balance': 5})) == 5", 'if exc_type is not None: self.account.update(self.saved)'),
                         ("(lambda t: (t.__enter__().update(balance=0), t.__exit__(None, None, None), t.account['balance'])[-1])(call('Transaction', {'balance': 5})) == 0", 'With no error, keep the new values.'),
                         ("(lambda t: (t.__enter__(), not t.__exit__(ValueError, ValueError(), None))[-1])(call('Transaction', {'balance': 5}))", 'Returning True would swallow the error. Return nothing.')),
                    step('Run the two withdrawals in the starter and check that the output is `70` and then `rolled back to 70`.',
                         ("lines[-2:] == ['70', 'rolled back to 70']", 'Keep the starter code below your class.')),
                ], '''
                # Write the Transaction class here


                account = {"balance": 100}
                with Transaction(account) as acc:
                    acc["balance"] -= 30
                print(account["balance"])

                try:
                    with Transaction(account) as acc:
                        acc["balance"] -= 500
                        if acc["balance"] < 0:
                            raise ValueError("not enough money")
                except ValueError:
                    print("rolled back to", account["balance"])
                ''', '''
                class Transaction:
                    def __init__(self, account):
                        self.account = account

                    def __enter__(self):
                        self.saved = dict(self.account)
                        return self.account

                    def __exit__(self, exc_type, exc, tb):
                        if exc_type is not None:
                            self.account.update(self.saved)


                account = {"balance": 100}
                with Transaction(account) as acc:
                    acc["balance"] -= 30
                print(account["balance"])

                try:
                    with Transaction(account) as acc:
                        acc["balance"] -= 500
                        if acc["balance"] < 0:
                            raise ValueError("not enough money")
                except ValueError:
                    print("rolled back to", account["balance"])
                '''),
                predict('''
                from contextlib import contextmanager

                @contextmanager
                def door():
                    print("open")
                    yield "room"
                    print("close")

                with door() as place:
                    print(place)
                ''', 'open\nroom\nclose', ['open\nclose\nroom', 'room\nopen\nclose', 'open\nNone\nclose'], 'Set-up runs first, the with block runs at the yield, and the clean-up runs last.'),
                choice('What happens if __exit__ returns True after an error in the with block?', 'The error is swallowed and the program carries on',
                       ['The error is raised twice', 'The block runs again', 'Nothing changes; the return value is ignored'],
                       'A true return value means "I dealt with it". Return nothing unless you really want to hide the error.'),
            ], minutes=12),
    ],
    [
        ('What does this code print?', '1 2', ['1 1', '2 3', '[1] [2]'], 'Each next() moves the same iterator on by one.', 'it = iter([1, 2, 3])\nprint(next(it), next(it))'),
        ('What signals that an iterator has no more values?', 'It raises StopIteration', ['It returns None', 'It returns False', 'It raises IndexError'], 'next() raises StopIteration, which for loops catch.'),
        ('What does this code print?', '[1, 2] []', ['[1, 2] [1, 2]', '[] []', '[1, 2] None'], 'A generator can only be gone through once.', 'g = (n for n in [1, 2])\nprint(list(g), list(g))'),
        ('What happens when you call a generator function?', 'You get a generator; its body has not run yet', ['Its body runs to the end', 'Its body runs up to the first yield', 'It returns the first value'], 'The body only starts on the first next().'),
        ('What does this code print?', '[0, 2, 4]', ['[0, 1, 2]', '[2, 4, 6]', '0'], 'It yields n * 2 for n = 0, 1, 2.', 'def doubles(k):\n    for n in range(k):\n        yield n * 2\nprint(list(doubles(3)))'),
        ('What does this code print?', '[5, 6, 7]', ['[0, 1, 2]', '[5, 8]', '[5, 6]'], 'count(5) is endless; islice takes the first three values.', 'from itertools import count, islice\nprint(list(islice(count(5), 3)))'),
        ('Why should you usually sort before using itertools.groupby?', 'It only groups neighbouring items with the same key', ['It raises an error on unsorted data', 'Sorting makes it lazy', 'It removes duplicates otherwise'], 'A new group starts every time the key changes.'),
        ('What does this code print?', "['a', 'b', 'c']", ["[['a', 'b'], ['c']]", "['ab', 'c']", "['c', 'a', 'b']"], 'chain joins the iterables one after the other.', 'from itertools import chain\nprint(list(chain(["a", "b"], ["c"])))'),
        ('In a @contextmanager function, where does the clean-up code go?', 'In a finally block after the yield', ['Before the yield', 'In a return statement', 'In __init__'], 'finally makes sure it runs even when the with block fails.'),
        ('What does this code print?', 'in\nbody\nout', ['in\nout\nbody', 'body\nin\nout', 'in\nbody'], '__enter__ runs first and __exit__ runs last.', 'class C:\n    def __enter__(self):\n        print("in")\n    def __exit__(self, *details):\n        print("out")\nwith C():\n    print("body")'),
    ],
    [
        ('iter and next', 'it = iter("ab")\nprint(next(it), next(it), next(it, "done"))', 'The second argument of next() is returned when nothing is left.'),
        ('Generator function', 'def up_to(n):\n    for i in range(1, n + 1):\n        yield i\nprint(list(up_to(3)))', 'yield hands over a value and pauses.'),
        ('yield from', 'def flatten(rows):\n    for row in rows:\n        yield from row\nprint(list(flatten([[1, 2], [3]])))', 'Yields every item of another iterable.'),
        ('Generator expression', 'print(sum(n * n for n in range(4)))', 'A lazy comprehension in round brackets.'),
        ('itertools', 'from itertools import chain, count, islice\nprint(list(islice(count(1), 3)), list(chain([1], [2])))', 'Also groupby (sort first), product, and pairwise.'),
        ('Context manager', 'from contextlib import contextmanager\n@contextmanager\ndef tag(name):\n    print(f"<{name}>")\n    try:\n        yield\n    finally:\n        print(f"</{name}>")\nwith tag("p"):\n    print("hi")', 'Set up, yield, then clean up in finally.'),
    ],
)

TEXT = chapter(
    'Working with text',
    'Find patterns with regular expressions, rewrite and parse messy text, and handle accents, emoji, and bytes.',
    [
        lesson(
            'Regular expressions',
            ['Read and write simple patterns', 'Choose between search, fullmatch, and findall', 'Use character classes and quantifiers'],
            [
                r'A **regular expression** (regex) describes the shape of some text. `\d` is any digit, `\w` a letter, digit, or underscore, `\s` whitespace, `.` any character, and `[abc]` any one of those listed.',
                r'A **quantifier** says how many: `+` one or more, `*` zero or more, `?` zero or one, `{4}` exactly four. So `\d{4}-\d{2}` matches `2025-03`.',
                '`re.search` finds the first match anywhere, `re.fullmatch` needs the whole text to fit, and `re.findall` returns every match as a list. The first two return a match object (read it with `.group()`) or `None`.',
                'Write patterns as **raw strings**, `r"..."`, so that Python leaves the backslashes alone.',
            ],
            r'''
            import re

            text = "Order 66 shipped on 2025-03-14, order 7 on 2025-04-01"
            print(re.findall(r"\d{4}-\d{2}-\d{2}", text))

            found = re.search(r"[Oo]rder \d+", text)
            print(found.group(), found.start())

            print(re.search(r"refund", text))
            print(bool(re.fullmatch(r"\d{5}", "90210")), bool(re.fullmatch(r"\d{5}", "90210-1")))
            ''',
            [
                blanks('Find prices and tags', [
                    step('Complete the pattern so that `prices` holds every price: digits, a dot, then exactly two digits.',
                         ("var('prices') == ['4.50', '12.00']", r'\d+ matches the digits before the dot and \d{2} the two after it.')),
                    step('Complete the pattern so that `tags` holds every hashtag: `#` followed by one or more word characters.',
                         ("var('tags') == ['#lunch', '#team_day']", r'\w matches letters, digits, and underscores. Add + for one or more.')),
                ], r'''
                import re

                note = "Soup 4.50 and pizza 12.00 #lunch #team_day table 7"
                prices = re.findall(r"____\.\d{2}", note)
                tags = re.findall(r"#____", note)
                print(prices)
                print(tags)
                ''', r'''
                import re

                note = "Soup 4.50 and pizza 12.00 #lunch #team_day table 7"
                prices = re.findall(r"\d+\.\d{2}", note)
                tags = re.findall(r"#\w+", note)
                print(prices)
                print(tags)
                '''),
                code('Validate user input', [
                    step('Define `is_username(text)`: `True` for 3 to 12 characters that are all lowercase letters, digits, or underscores.',
                         ("call('is_username', 'ada_99') is True and call('is_username', 'abc') is True", 'return bool(re.fullmatch(r"[a-z0-9_]{3,12}", text))'),
                         ("not any(call('is_username', t) for t in ['ab', 'Ada', 'ada lovelace', 'a' * 13, 'ada!'])", 'Use fullmatch so that the whole text must fit, not just part of it.')),
                    step('Define `is_time(text)`: `True` for 24-hour times from `00:00` to `23:59`.',
                         ("all(call('is_time', t) for t in ['00:00', '09:30', '19:05', '23:59'])", 'Hours are either [01] then a digit, or 2 then [0-3]: ([01]\\d|2[0-3])'),
                         ("not any(call('is_time', t) for t in ['24:00', '9:30', '12:60', '12:345'])", 'Minutes start with 0 to 5: [0-5]\\d')),
                    step('Print the list of entries in `entries` that are valid times.',
                         ("\"['07:45', '23:10']\" in lines", 'print([e for e in entries if is_time(e)])')),
                ], '''
                import re

                entries = ["07:45", "25:00", "23:10", "7:5"]
                ''', r'''
                import re

                entries = ["07:45", "25:00", "23:10", "7:5"]

                def is_username(text):
                    return bool(re.fullmatch(r"[a-z0-9_]{3,12}", text))

                def is_time(text):
                    return bool(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", text))

                print([entry for entry in entries if is_time(entry)])
                ''', hint='The | symbol means "or". Put the two choices for the hours inside round brackets.'),
                predict(r'''
                import re

                print(re.findall(r"\d+", "a1b22c333"))
                ''', "['1', '22', '333']", ["['1', '2', '2', '3', '3', '3']", "[1, 22, 333]", "['1']"], 'The + takes as many digits as it can each time, and the matches are strings.'),
                choice('Which call checks that the whole of text is digits and nothing else?', r're.fullmatch(r"\d+", text)',
                       [r're.search(r"\d+", text)', r're.findall(r"\d+", text)', r're.match(r"\d", text)'],
                       'search and findall are happy with digits anywhere in the text. fullmatch needs all of it to fit.'),
            ], minutes=12),
        lesson(
            'Groups and substitution',
            ['Pull parts out of a match with groups', 'Name your groups', 'Rewrite text with re.sub'],
            [
                r'Round brackets make a **group**: a part of the match you can take out separately. With `(\d+)-(\d+)`, `match.group(1)` is the first part and `match.groups()` gives all of them.',
                '`(?P<year>...)` gives a group a name, so you can write `match["year"]` or get a dictionary from `match.groupdict()`.',
                r'`re.sub(pattern, replacement, text)` replaces every match. The replacement can reuse groups as `\1` or `\g<name>`, or it can be a function that receives the match and returns the new text.',
            ],
            r'''
            import re

            match = re.search(r"(?P<user>\w+)@(?P<site>[\w.]+)", "Write to ada@example.com today")
            print(match.group(0))
            print(match["user"], match.groupdict())

            print(re.findall(r"(\w+)=(\d+)", "width=80 height=24"))

            print(re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", "Due 2025-03-14"))
            print(re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "2 eggs, 10 figs"))
            ''',
            [
                code('Read product codes', [
                    step('Define `parse_code(text)` that uses named groups to turn `"TS-042-XL"` into `{"kind": "TS", "number": "042", "size": "XL"}`.',
                         ("call('parse_code', 'TS-042-XL') == {'kind': 'TS', 'number': '042', 'size': 'XL'}", r'Pattern: (?P<kind>[A-Z]{2})-(?P<number>\d{3})-(?P<size>[A-Z]+), then return match.groupdict().'),
                         (r"has(r'\(\?P<')", 'Name your groups with (?P<name>...).')),
                    step('Return `None` when the code does not fit the pattern.',
                         ("'parse_code' in ns and call('parse_code', 'TS42') is None and call('parse_code', 'TS-042-XL!') is None", 'Use fullmatch, and return match.groupdict() if match else None.')),
                    step('Print the result for every code in `codes`.',
                         ("lines[-2:] == [\"{'kind': 'TS', 'number': '042', 'size': 'XL'}\", 'None']", 'for code in codes: print(parse_code(code))')),
                ], 'import re\n\ncodes = ["TS-042-XL", "unknown"]\n', r'''
                import re

                codes = ["TS-042-XL", "unknown"]

                def parse_code(text):
                    match = re.fullmatch(r"(?P<kind>[A-Z]{2})-(?P<number>\d{3})-(?P<size>[A-Z]+)", text)
                    return match.groupdict() if match else None

                for code in codes:
                    print(parse_code(code))
                '''),
                code('Tidy and hide', [
                    step('Define `squeeze(text)` that replaces every run of whitespace with one space and strips the ends.',
                         ("call('squeeze', '  too   many\\n spaces ') == 'too many spaces'", r're.sub(r"\s+", " ", text).strip()')),
                    step('Define `mask_cards(text)` that turns a card number such as `1234-5678-9012-3456` into `****-****-****-3456`.',
                         ("call('mask_cards', 'Paid with 1234-5678-9012-3456 today') == 'Paid with ****-****-****-3456 today'", r'Match \d{4}-\d{4}-\d{4}-(\d{4}) and reuse the last group as \1.'),
                         ("call('mask_cards', 'Call 555-0100') == 'Call 555-0100'", 'Text without a card number must stay the same.')),
                    step('Print the message with the spaces squeezed and the card hidden.',
                         ("lines[-1] == 'Card 1111-2222-3333-4444 ok'.replace('1111-2222-3333', '****-****-****')", 'print(mask_cards(squeeze(message)))')),
                ], 'import re\n\nmessage = "Card   1111-2222-3333-4444    ok "\n', r'''
                import re

                message = "Card   1111-2222-3333-4444    ok "

                def squeeze(text):
                    return re.sub(r"\s+", " ", text).strip()

                def mask_cards(text):
                    return re.sub(r"\d{4}-\d{4}-\d{4}-(\d{4})", r"****-****-****-\1", text)

                print(mask_cards(squeeze(message)))
                '''),
                predict(r'''
                import re

                print(re.sub(r"(\w+) (\w+)", r"\2 \1", "hello world"))
                ''', 'world hello', ['hello world', r'\2 \1', 'world'], r'\2 is the second word and \1 the first, so they swap places.'),
                choice('What does re.findall return when the pattern has two groups?', 'A list of tuples, one tuple per match',
                       ['A list of full matches', 'A dictionary of groups', 'Only the first group of each match'],
                       'With one group you get a list of strings, with several a list of tuples.'),
            ], minutes=12),
        lesson(
            'Parsing structured text',
            ['Choose between split, partition, and regex', 'Turn lines of text into dictionaries', 'Report bad lines without crashing'],
            [
                '**Parsing** means turning text into data you can work with: numbers, dictionaries, lists. Start with the simplest tool that does the job.',
                '`"key=a=b".partition("=")` splits at the first separator only and always returns three parts. `split(",")` suits fields that never contain a comma. Regex suits lines with a more complicated shape. For real CSV or JSON, use the `csv` and `json` modules.',
                'Real files have blank lines, comments, and mistakes. Decide what to skip, and collect problems together with their line number so that someone can fix them.',
            ],
            r'''
            CONFIG = """
            # server settings
            host = localhost
            port = 8080
            motto = a=b
            """

            settings = {}
            for line in CONFIG.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, _, value = line.partition("=")
                settings[key.strip()] = value.strip()

            print(settings)
            print(int(settings["port"]) + 1)
            ''',
            [
                code('Parse a server log', [
                    step('Define `parse_line(line)` that turns `"09:15 ERROR disk full"` into `{"time": "09:15", "level": "ERROR", "message": "disk full"}`.',
                         ("call('parse_line', '09:15 ERROR disk full') == {'time': '09:15', 'level': 'ERROR', 'message': 'disk full'}", r'Try re.fullmatch(r"(?P<time>\d\d:\d\d) (?P<level>[A-Z]+) (?P<message>.+)", line), or line.split(" ", 2).')),
                    step('Return `None` for a line that does not fit, such as `"???"`.',
                         ("'parse_line' in ns and call('parse_line', '???') is None", 'Check that there was a match before reading its groups.')),
                    step('Go through `LOG` with line numbers from 1. Collect the parsed entries in `entries` and the numbers of the bad lines in `bad`. Skip blank lines.',
                         ("len(var('entries')) == 3 and var('bad') == [3]", 'for number, line in enumerate(LOG.splitlines(), start=1): and use continue for blank lines.')),
                    step('Print `3 entries, bad lines: [3]` and then each error as `09:15 disk full`.',
                         ("lines == ['3 entries, bad lines: [3]', '09:15 disk full', '09:40 timeout']", 'Loop over entries and print those whose level is "ERROR".')),
                ], '''
import re

LOG = """09:00 INFO started
09:15 ERROR disk full
???

09:40 ERROR timeout"""
''', r'''
import re

LOG = """09:00 INFO started
09:15 ERROR disk full
???

09:40 ERROR timeout"""

def parse_line(line):
    match = re.fullmatch(r"(?P<time>\d\d:\d\d) (?P<level>[A-Z]+) (?P<message>.+)", line)
    return match.groupdict() if match else None

entries, bad = [], []
for number, line in enumerate(LOG.splitlines(), start=1):
    if not line:
        continue
    entry = parse_line(line)
    if entry is None:
        bad.append(number)
    else:
        entries.append(entry)

print(f"{len(entries)} entries, bad lines: {bad}")
for entry in entries:
    if entry["level"] == "ERROR":
        print(entry["time"], entry["message"])
'''),
                fix('A value with an equals sign', [
                    step('The program crashes on the `query` line because its value also contains `=`. Make it split only at the first `=`.',
                         ("var('options', {}).get('query') == 'page=2'", 'Use key, _, value = line.partition("="), or line.split("=", 1).')),
                    step('The other option must still be read correctly.',
                         ("var('options', {}) == {'mode': 'fast', 'query': 'page=2'}", 'Both lines should end up in options.')),
                ], '''
                lines = ["mode=fast", "query=page=2"]
                options = {}
                for line in lines:
                    key, value = line.split("=")
                    options[key] = value
                print(options)
                ''', '''
                lines = ["mode=fast", "query=page=2"]
                options = {}
                for line in lines:
                    key, _, value = line.partition("=")
                    options[key] = value
                print(options)
                '''),
                predict('''
                print("a:b:c".partition(":"), "abc".partition(":")[0])
                ''', "('a', ':', 'b:c') abc", ["('a', 'b', 'c') abc", "['a', 'b:c'] abc", "('a:b', ':', 'c') abc"], 'partition splits at the first separator. When there is none, the first part is the whole text.'),
                choice('A CSV file has fields such as "Smith, Ada" in quotes. What should you use to read it?', 'The csv module',
                       ['line.split(",")', 'line.partition(",")', 'A regex that matches commas'],
                       'The comma inside the quotes belongs to the value. The csv module already knows the quoting rules.'),
            ], minutes=13),
        lesson(
            'Unicode and bytes',
            ['Tell text (str) from raw data (bytes)', 'Encode and decode with UTF-8', 'Compare and clean international text'],
            [
                'A `str` is a sequence of **characters** from Unicode, the worldwide catalogue of letters, symbols, and emoji. `ord("A")` gives a character’s number, and `chr(65)` goes back.',
                'Files and networks carry **bytes**: numbers from 0 to 255. `text.encode("utf-8")` turns characters into bytes, and `data.decode("utf-8")` turns them back. One character may need several bytes.',
                'Decoding with the wrong encoding raises an error or produces garbage such as `cafÃ©`. Pass `encoding="utf-8"` to `open()` so that your program behaves the same on every computer.',
                'For comparisons that ignore case, use `.casefold()`. `unicodedata.normalize` makes sure that the same-looking letter is stored in the same way.',
            ],
            '''
            word = "café"
            data = word.encode("utf-8")
            print(data)
            print(len(word), "characters,", len(data), "bytes")
            print(data.decode("utf-8"))
            print(data.decode("latin-1"))
            print(ord("é"), chr(9731))
            print("STRASSE".casefold() == "straße".casefold())
            ''',
            [
                blanks('There and back again', [
                    step('Encode `message` as UTF-8 and store the result in `data`.',
                         ("var('data') == 'Olá 👋'.encode('utf-8')", 'data = message.encode("utf-8")')),
                    step('Decode `data` back to text and store it in `restored`.',
                         ("var('restored') == 'Olá 👋'", 'restored = data.decode("utf-8")')),
                    step('Print the number of characters and then the number of bytes.',
                         ("lines[0] == '5 9'", 'print(len(message), len(data))')),
                ], '''
                message = "Olá 👋"
                data = message.____("utf-8")
                restored = data.____("utf-8")
                print(len(message), len(____))
                print(restored == message)
                ''', '''
                message = "Olá 👋"
                data = message.encode("utf-8")
                restored = data.decode("utf-8")
                print(len(message), len(data))
                print(restored == message)
                '''),
                code('Make web-friendly slugs', [
                    step('Define `strip_accents(text)`: normalize with `unicodedata.normalize("NFKD", text)`, then keep only the characters where `unicodedata.combining(ch)` is 0.',
                         ("call('strip_accents', 'Crème Brûlée') == 'Creme Brulee'", '"".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))')),
                    step('Define `slugify(title)`: strip the accents, casefold, replace every run of characters other than a–z and 0–9 with one `-`, and strip `-` from the ends.',
                         ("call('slugify', 'Crème Brûlée: 5 Tips!') == 'creme-brulee-5-tips'", 're.sub(r"[^a-z0-9]+", "-", text).strip("-")'),
                         ("call('slugify', '  ¿Qué tal?  ') == 'que-tal'", 'Strip the dashes after replacing, not before.')),
                    step('Print the slug of every title in `titles`.',
                         ("lines[-2:] == ['uber-uns', 'cafe-menu-2025']", 'for title in titles: print(slugify(title))')),
                ], 'import re\nimport unicodedata\n\ntitles = ["Über uns", "Café menu (2025)"]\n', '''
                import re
                import unicodedata

                titles = ["Über uns", "Café menu (2025)"]

                def strip_accents(text):
                    decomposed = unicodedata.normalize("NFKD", text)
                    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))

                def slugify(title):
                    text = strip_accents(title).casefold()
                    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")

                for title in titles:
                    print(slugify(title))
                ''', hint='NFKD splits é into a plain e followed by a separate accent character, which you then leave out.'),
                predict('''
                data = "né".encode("utf-8")
                print(len("né"), len(data), data[0])
                ''', '2 3 110', ['2 2 n', '3 3 110', '2 3 n'], 'é needs two bytes in UTF-8. Indexing bytes gives a number, and n is 110.'),
                choice('A file shows "cafÃ©" where you expected "café". What most likely went wrong?', 'UTF-8 bytes were decoded with another encoding',
                       ['The file is damaged and cannot be recovered', 'Python strings cannot hold é', 'The file was opened for writing'],
                       'The two UTF-8 bytes of é were read as two separate characters. Open the file with encoding="utf-8".'),
            ], minutes=12),
    ],
    [
        ('What does this code print?', "['12', '7']", ["['1', '2', '7']", '[12, 7]', "['12']"], r'\d+ takes whole runs of digits, and findall returns strings.', 'import re\nprint(re.findall(r"\\d+", "12 cats, 7 dogs"))'),
        ('What does re.search return when nothing matches?', 'None', ['An empty string', 'False', 'It raises an error'], 'Check the result before calling .group() on it.'),
        ('What does this code print?', 'True False', ['True True', 'False False', 'False True'], 'fullmatch needs the whole text to fit the pattern.', 'import re\nprint(bool(re.search("cat", "concat")), bool(re.fullmatch("cat", "concat")))'),
        ('Why are patterns usually written as r"..." strings?', 'So that Python leaves the backslashes alone', ['So that they run faster', 'To ignore upper and lower case', 'Because re only accepts raw strings'], r'In a raw string, \d and \b reach the regex engine unchanged.'),
        ('What does this code print?', '2025 03', ['2025-03', "('2025', '03')", '03 2025'], 'group(1) and group(2) are the two bracketed parts.', 'import re\nm = re.search(r"(\\d{4})-(\\d{2})", "on 2025-03-14")\nprint(m.group(1), m.group(2))'),
        ('What does this code print?', 'a-b-c', ['a--b---c', 'a-b---c', 'abc'], r'\s+ treats each run of spaces as one match.', 'import re\nprint(re.sub(r"\\s+", "-", "a  b   c"))'),
        ('What does this code print?', "('x', '=', '1=2')", ["('x=1', '=', '2')", "['x', '1', '2']", "('x', '1=2')"], 'partition splits at the first separator and keeps it as the middle part.', 'print("x=1=2".partition("="))'),
        ('Which method turns a str into bytes?', 'encode()', ['decode()', 'bytes()', 'format()'], 'Encode text to bytes; decode bytes to text.'),
        ('What does this code print?', '1 2', ['1 1', '2 2', '2 1'], 'ü is one character but takes two bytes in UTF-8.', 'print(len("ü"), len("ü".encode("utf-8")))'),
        ('Which method is best for comparing text while ignoring case in any language?', 'casefold()', ['lower()', 'upper()', 'title()'], 'casefold also handles special cases such as the German ß.'),
    ],
    [
        ('Find matches', 'import re\ntext = "tel 555-0100"\nprint(re.search(r"\\d+", text).group(), re.findall(r"\\d+", text))', 'search gives the first match or None; findall gives a list.'),
        ('Pattern pieces', 'import re\nprint(re.findall(r"[a-c]\\w*", "apple dog cat"))\nprint(re.fullmatch(r"\\d{2,4}", "123") is not None)', r'\d digit, \w word character, \s space, + one or more, * any number, ? optional, {2,4} a range.'),
        ('Groups', 'import re\nm = re.search(r"(?P<h>\\d+):(?P<m>\\d+)", "at 9:30")\nprint(m["h"], m.groupdict())', '(...) captures a part; (?P<name>...) names it.'),
        ('Substitute', 'import re\nprint(re.sub(r"(\\w+)@\\w+", r"\\1@hidden", "ada@home"))', r'\1 reuses the first group.'),
        ('partition', 'key, _, value = "a=b=c".partition("=")\nprint(key, value)', 'Splits once, at the first separator.'),
        ('Encode and decode', 'data = "é".encode("utf-8")\nprint(data, data.decode("utf-8"))', 'str to bytes and back. Always say utf-8.'),
    ],
)

CHAPTERS = [LAZY, TEXT]
