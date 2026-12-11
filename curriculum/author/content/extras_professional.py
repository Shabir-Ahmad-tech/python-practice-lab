r"""Extra Learn pages and free resources for Professional Python."""

from dsl import extra, page
from resources import YOUTUBE, corey, cs50, docs, fcc, rp


def arjan(video_id, title):
    return ('video', f'ArjanCodes: {title}', YOUTUBE + video_id)


def video(channel, video_id, title):
    return ('video', f'{channel}: {title}', YOUTUBE + video_id)


EXTRAS = {
    'Designing your own exceptions': extra([
        page('Worked example: an error that carries data', [
            '`OutOfStock` stores the product and the number left as attributes. The code that catches it can then react sensibly, here by offering a smaller order, without picking the message apart.',
            'Notice `else`: it runs only when no error happened, which keeps the `try` block short.',
        ], '''
        class ShopError(Exception):
            """Base class for everything that can go wrong in the shop."""

        class OutOfStock(ShopError):
            def __init__(self, product, left):
                super().__init__(f"only {left} x {product} left")
                self.product = product
                self.left = left

        stock = {"mug": 2}

        def order(product, quantity):
            left = stock.get(product, 0)
            if quantity > left:
                raise OutOfStock(product, left)
            stock[product] -= quantity

        for quantity in (5, 2):
            try:
                order("mug", quantity)
            except OutOfStock as error:
                print(error, "-> offer", error.left, "instead")
            else:
                print("ordered", quantity)
        '''),
        page('Common mistakes', [
            '**Catching the parent before the child.** The first matching `except` wins, so the specific one must come first.',
            '**Returning `None` or `-1` for errors.** The caller can easily forget to check, and the problem shows up much later, far from its cause.',
        ], '''
        def find_bad(users, name):
            return users.get(name)

        def find_good(users, name):
            if name not in users:
                raise LookupError(f"no user called {name!r}")
            return users[name]

        users = {"ada": "ada@example.com"}
        print("send to", find_bad(users, "lin"))
        try:
            print("send to", find_good(users, "lin"))
        except LookupError as error:
            print("stopped early:", error)
        '''),
    ], [
        docs('tutorial/errors.html#user-defined-exceptions', 'user-defined exceptions'),
        docs('tutorial/errors.html#exception-chaining', 'exception chaining'),
        docs('library/exceptions.html#exception-hierarchy', 'the exception hierarchy'),
        corey('C-gEQdGVXbk', '10 Python tips and tricks for writing better code'),
        rp('python-raise-exception', 'Python’s raise: effectively raising exceptions in your code'),
        rp('python-built-in-exceptions', 'Python’s built-in exceptions: a walkthrough with examples'),
    ], search='python custom exceptions raise from tutorial'),

    'Logging instead of print': extra([
        page('Worked example: one logger per part', [
            'Each part of the program has its own named logger, so every line shows where it came from.',
            'You can change the level of a single logger. Here the noisy `db` logger shows only warnings, while `web` shows everything from `INFO` up.',
        ], '''
        import logging
        import sys

        logging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True,
                            format="%(levelname)-7s %(name)-4s %(message)s")
        web, db = logging.getLogger("web"), logging.getLogger("db")
        db.setLevel(logging.WARNING)

        db.info("opened connection")
        web.info("GET /home")
        db.warning("query took %.1f s", 2.5)
        try:
            {}["user"]
        except KeyError as error:
            web.error("missing key: %s", error)
        db.setLevel(logging.NOTSET)
        '''),
        page('Common mistakes', [
            '**Never setting a level.** The default is `WARNING`, so your `info` messages vanish without a word.',
            '**Logging secrets.** Logs are copied and kept for a long time. Never log passwords, tokens, or card numbers.',
            '**Building the text yourself.** Write `log.info("user %s", name)`: the text is only put together if the message is shown.',
        ], '''
        import logging
        import sys

        logging.basicConfig(stream=sys.stdout, force=True, level=logging.WARNING, format="%(message)s")
        logging.info("you will not see this")
        logging.getLogger().setLevel(logging.INFO)
        logging.info("now you do")

        def hide(token):
            return token[:3] + "***"

        logging.info("signed in with token %s", hide("abc123456"))
        '''),
    ], [
        corey('-ARI4Cz-awo', 'Logging basics, logging to files, setting levels, and formatting'),
        corey('jxmzY9soFXg', 'Logging advanced, loggers, handlers, and formatters'),
        docs('howto/logging.html', 'logging guide'),
        docs('library/logging.html', 'logging'),
        rp('python-logging', 'Logging in Python'),
    ], search='python logging tutorial'),

    'Debugging methodically': extra([
        page('Worked example: shrinking the problem', [
            'The total for a big order is wrong. Instead of staring at the code, we try smaller and smaller inputs until one line shows the problem.',
            'One item is right, two *different* items are right, but two of the *same* item are wrong. That tells us where to look: the dictionary is overwritten instead of added to.',
        ], '''
        def count(items):
            result = {}
            for name, quantity in items:
                result[name] = quantity
            return result

        print(f"{count([('tea', 1)])=}")
        print(f"{count([('tea', 1), ('mug', 1)])=}")
        print(f"{count([('tea', 1), ('tea', 1)])=}")

        def count_fixed(items):
            result = {}
            for name, quantity in items:
                result[name] = result.get(name, 0) + quantity
            return result

        print(f"{count_fixed([('tea', 1), ('tea', 1)])=}")
        '''),
        page('Common mistakes', [
            '**Comparing decimals with `==`.** Floats are not exact. Use `math.isclose`, or `round`.',
            '**Copying a list with `=`.** Both names then point to the same list. Use `.copy()`, or `copy.deepcopy` for nested data.',
            '**Changing several things at once.** If the bug disappears, you will not know why. Change one thing, then test.',
        ], '''
        import copy
        import math

        print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))

        original = [[1], [2]]
        same, shallow, deep = original, original.copy(), copy.deepcopy(original)
        original[0].append(99)
        original.append([3])
        print(same)
        print(shallow)
        print(deep)
        '''),
    ], [
        video('TutorialEdge', 'VQjCx3P89yk', 'An introduction to Python debugging with pdb'),
        video('ByteByteGo', 'J8uAiZJMfzQ', 'Debugging like a pro'),
        docs('library/pdb.html', 'pdb, the Python debugger'),
        docs('library/functions.html#breakpoint', 'breakpoint()'),
        rp('python-debugging-pdb', 'Python debugging with pdb'),
        rp('python-traceback', 'Understanding the Python traceback'),
    ], search='python debugging breakpoint pdb tutorial'),

    'Type hints': extra([
        page('Worked example: functions, defaults, and names for types', [
            '`Callable[[float], float]` describes a function that takes a float and returns a float. `type Prices = ...` gives a long type a short name (Python 3.12 and later).',
            'Read the first line of each function aloud: even without the body, you know how to use it. That is the real benefit of hints.',
        ], '''
        from collections.abc import Callable, Iterable

        type Prices = dict[str, float]

        def apply(prices: Prices, change: Callable[[float], float]) -> Prices:
            return {name: round(change(price), 2) for name, price in prices.items()}

        def cheapest(prices: Prices, skip: Iterable[str] = ()) -> str | None:
            left = {name: price for name, price in prices.items() if name not in set(skip)}
            return min(left, key=left.get) if left else None

        menu: Prices = {"tea": 2.5, "cake": 4.0}
        print(apply(menu, lambda price: price * 1.1))
        print(cheapest(menu), cheapest(menu, skip=["tea"]), cheapest({}))
        '''),
        page('Common mistakes', [
            '**Trusting hints to check data from users.** They do nothing while the program runs. Convert and validate it yourself.',
            '**Forgetting the `None` case.** If a function can return `None`, say so, and check before you use the result.',
        ], '''
        def set_age(age: int) -> str:
            return f"age set to {age!r}"

        print(set_age("forty"))

        def set_age_safely(age: int) -> str:
            if not isinstance(age, int):
                raise TypeError(f"age must be an int, not {type(age).__name__}")
            return f"age set to {age!r}"

        try:
            set_age_safely("forty")
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        video('Tech With Tim', 'QORvB-_mbZ0', 'Python typing, type hints and annotations'),
        arjan('dgBCEB2jVU0', '5 reasons why you should use type hints in Python'),
        docs('library/typing.html', 'typing'),
        rp('python-type-checking', 'Python type checking (guide)'),
        ('article', 'mypy: type hints cheat sheet', 'https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html'),
    ], search='python type hints mypy tutorial'),

    'Dataclasses': extra([
        page('Worked example: before and after', [
            'The first class is written by hand. The second gets the same three methods for free, so you only list the fields.',
            '`asdict` turns a dataclass into a dictionary, which is handy for JSON. `Song(**data)` goes back the other way.',
        ], '''
        import json
        from dataclasses import asdict, dataclass

        class SongByHand:
            def __init__(self, title, seconds):
                self.title = title
                self.seconds = seconds

            def __repr__(self):
                return f"SongByHand(title={self.title!r}, seconds={self.seconds!r})"

            def __eq__(self, other):
                return (self.title, self.seconds) == (other.title, other.seconds)

        @dataclass
        class Song:
            title: str
            seconds: int

            @property
            def length(self) -> str:
                return f"{self.seconds // 60}:{self.seconds % 60:02}"

        print(SongByHand("Intro", 95))
        song = Song("Intro", 95)
        print(song, song.length)
        text = json.dumps(asdict(song))
        print(text, Song(**json.loads(text)) == song)
        '''),
        page('Common mistakes', [
            '**Forgetting the type.** `quantity = 1` without `: int` is not a field, so `__init__` ignores it.',
            '**Trying to change a frozen object.** Create a changed copy with `replace` instead.',
        ], '''
        from dataclasses import FrozenInstanceError, dataclass, replace

        @dataclass
        class Item:
            name: str
            quantity = 1

        try:
            Item("pen", 5)
        except TypeError:
            print("quantity is not a field: it has no type")

        @dataclass(frozen=True)
        class Point:
            x: int
            y: int

        start = Point(1, 2)
        try:
            start.x = 10
        except FrozenInstanceError as error:
            print("FrozenInstanceError:", error)
        print(replace(start, x=10), {start: "usable as a key"}[Point(1, 2)])
        '''),
    ], [
        arjan('CvQ7e6yUtnw', 'This is why Python data classes are awesome'),
        arjan('vRVVyl9uaZc', 'If you’re not using Python data classes yet, you should'),
        docs('library/dataclasses.html', 'dataclasses'),
        rp('python-data-classes', 'Data classes in Python'),
    ], search='python dataclasses tutorial'),

    'Enums and properties': extra([
        page('Worked example: which changes are allowed?', [
            'The `NEXT` dictionary lists which status may follow which. The setter checks it, so an order can never jump from new to delivered.',
            '`auto()` numbers the members for you when the exact values do not matter.',
        ], '''
        from enum import Enum, auto

        class Status(Enum):
            NEW = auto()
            PAID = auto()
            DELIVERED = auto()

        NEXT = {Status.NEW: {Status.PAID}, Status.PAID: {Status.DELIVERED}, Status.DELIVERED: set()}

        class Order:
            def __init__(self):
                self._status = Status.NEW

            @property
            def status(self):
                return self._status

            @status.setter
            def status(self, new):
                if new not in NEXT[self._status]:
                    raise ValueError(f"{self._status.name} cannot become {new.name}")
                self._status = new

        order = Order()
        try:
            order.status = Status.DELIVERED
        except ValueError as error:
            print(error)
        order.status = Status.PAID
        print(order.status.name)
        '''),
        page('Common mistakes', [
            '**Comparing an enum member with a string.** `Status.OPEN == "open"` is `False`. Convert the text first with `Status("open")`.',
            '**Using the same name in the property and the attribute.** `self.name = value` inside the `name` setter calls the setter again, without end, until Python gives up with a `RecursionError`. Store the value in `self._name`.',
        ], '''
        from enum import Enum

        class Status(Enum):
            OPEN = "open"

        print(Status.OPEN == "open", Status("open") is Status.OPEN)
        try:
            Status("opne")
        except ValueError as error:
            print("ValueError:", error)

        class User:
            @property
            def name(self):
                return self._name

            @name.setter
            def name(self, value):
                self._name = value.strip()      # self.name = ... here would never end

        user = User()
        user.name = "  Ada "
        print(user.name, vars(user))
        '''),
    ], [
        corey('jCzT9XFZ5bw', 'Python OOP 6: property decorators, getters, setters, and deleters'),
        docs('howto/enum.html', 'Enum guide'),
        docs('library/functions.html#property', 'property()'),
        rp('python-enum', 'Build enumerations of constants with Python’s Enum'),
        rp('python-property', 'Python’s property(): add managed attributes to your classes'),
    ], search='python enum and property decorator tutorial'),

    'Your first unit tests': extra([
        page('Worked example: write the test first', [
            'In **test-driven development** you write the test before the code. It fails at first, which proves that the test can fail. Then you write just enough code to make it pass.',
            'Here the first version of `initials` forgets names with extra spaces. The test finds that at once.',
        ], '''
        def check(initials):
            cases = {"Ada Lovelace": "AL", "grace hopper": "GH", "  Alan   Turing ": "AT"}
            for name, expected in cases.items():
                try:
                    result = initials(name)
                except Exception as error:
                    result = type(error).__name__
                print("pass" if result == expected else f"FAIL {name!r}: got {result!r}")

        print("first version")
        check(lambda name: "".join(part[0] for part in name.split(" ")).upper())
        print("second version")
        check(lambda name: "".join(part[0] for part in name.split()).upper())
        '''),
        page('Common mistakes', [
            '**A test without an assert** always passes, so it proves nothing.',
            '**Copying the formula into the test.** If the formula is wrong, the test is wrong in the same way. Work out the expected value by hand.',
            '**Comparing floats exactly.** Use `assertAlmostEqual`.',
        ], '''
        import unittest

        def add_tax(price):
            return price * 0.2      # bug: this is only the tax

        def useless_test():
            add_tax(100)

        def copied_formula():
            assert add_tax(100) == 100 * 0.2

        useless_test()
        copied_formula()
        print("both tests passed, but the code is wrong")
        try:
            assert add_tax(100) == 120, f"expected 120, got {add_tax(100)}"
        except AssertionError as error:
            print("a real test:", error)
        unittest.TestCase().assertAlmostEqual(0.1 + 0.2, 0.3)
        '''),
    ], [
        corey('6tNS--WetLI', 'Unit testing your code with the unittest module'),
        fcc('cHYq1MRoyI0', 'Pytest tutorial, how to test Python code'),
        docs('library/unittest.html', 'unittest'),
        docs('reference/simple_stmts.html#the-assert-statement', 'the assert statement'),
        rp('python-testing', 'Getting started with testing in Python'),
        cs50(5),
    ], search='python unittest tutorial for beginners'),

    'Edge cases and expected errors': extra([
        page('Worked example: a list of awkward inputs', [
            'Keep a checklist of awkward inputs and run it against every new function: empty, one item, duplicates, negative, and already sorted.',
            'This `median` survives all of them. Take out the line with `sorted` and see which case fails.',
        ], '''
        def median(values):
            if not values:
                raise ValueError("median of nothing")
            ordered = sorted(values)
            middle = len(ordered) // 2
            if len(ordered) % 2:
                return ordered[middle]
            return (ordered[middle - 1] + ordered[middle]) / 2

        cases = [([5], 5), ([3, 1, 2], 2), ([4, 1, 3, 2], 2.5), ([-5, -1, -3], -3), ([7, 7, 7, 1], 7)]
        for values, expected in cases:
            result = median(values)
            print("pass" if result == expected else "FAIL", values, result)
        try:
            median([])
        except ValueError as error:
            print("pass [] raises ValueError:", error)
        '''),
        page('Common mistakes', [
            '**Putting too much inside `assertRaises`.** If an earlier line raises the same error, the test passes for the wrong reason. Keep only the one call inside.',
            '**Tests that depend on each other.** Each test must work alone and in any order. Create fresh data in `setUp`.',
        ], '''
        import unittest

        def withdraw(balance, amount):
            return balance - amount      # bug: never raises ValueError

        case = unittest.TestCase()
        with case.assertRaises(ValueError):
            amount = int("ten")          # this line raises, not withdraw
            withdraw(5, amount)
        print("passed for the wrong reason")

        try:
            with case.assertRaises(ValueError):
                withdraw(5, 10)
        except AssertionError as error:
            print("honest test:", error)
        '''),
    ], [
        corey('6tNS--WetLI', 'Unit testing your code with the unittest module'),
        docs('library/unittest.html#unittest.TestCase.subTest', 'subTest'),
        docs('library/unittest.html', 'unittest'),
        rp('python-unittest', 'Python’s unittest: writing unit tests for your code'),
        rp('pytest-python-testing', 'Effective Python testing with pytest'),
        ('article', 'pytest: get started', 'https://docs.pytest.org/en/stable/getting-started.html'),
    ], search='python unit testing edge cases assertRaises'),

    'Fakes and mocks': extra([
        page('Worked example: testing code that retries', [
            'How do you test what happens when a server fails twice and then works? You cannot order a real one to fail, but a mock can: give `side_effect` a list, and each call takes the next entry. Exceptions in the list are raised.',
            '`sleep` is passed in as well, so the test does not really wait.',
        ], '''
        from unittest.mock import Mock

        def fetch_with_retry(fetch, sleep, attempts=3):
            for attempt in range(1, attempts + 1):
                try:
                    return fetch()
                except ConnectionError:
                    if attempt == attempts:
                        raise
                    sleep(attempt)

        fetch = Mock(side_effect=[ConnectionError, ConnectionError, "page"])
        sleep = Mock()
        print(fetch_with_retry(fetch, sleep))
        print(fetch.call_count, "calls, waited", [call.args[0] for call in sleep.call_args_list])
        '''),
        page('Common mistakes', [
            '**Misspelling an attribute on a mock.** A plain `Mock` accepts anything, so the typing mistake goes unnoticed. `Mock(spec=SomeClass)` allows only what the real class has.',
            '**Mocking everything.** If every part is fake, you only test your mocks. Fake the slow and outside parts, and use real objects for the rest.',
        ], '''
        from unittest.mock import Mock

        class Mailer:
            def send(self, text): ...

        loose = Mock()
        loose.sned("hi")
        print("loose mock accepted a method that does not exist")

        strict = Mock(spec=Mailer)
        strict.send("hi")
        try:
            strict.sned("hi")
        except AttributeError:
            print("strict mock: no such method")
        '''),
    ], [
        corey('6tNS--WetLI', 'Unit testing with unittest (the last part covers mocking)'),
        docs('library/unittest.mock.html', 'unittest.mock'),
        rp('python-mock-library', 'Understanding the Python mock object library'),
    ], search='python unittest mock tutorial'),

    'Big-O: how code slows down': extra([
        page('Worked example: common items, two ways', [
            'Both functions find the names that are in both lists. Instead of timing them, we count the comparisons, which is the same on every computer.',
            'With 300 names in each list, the slow version already takes over 56,000 steps, and the fast one 600.',
        ], '''
        def common_slow(a, b):
            steps, found = 0, []
            for x in a:
                for y in b:
                    steps += 1
                    if x == y:
                        found.append(x)
                        break
            return len(found), steps

        def common_fast(a, b):
            lookup = set(b)                       # one step for each item of b
            found = [x for x in a if x in lookup]  # one step for each item of a
            return len(found), len(a) + len(b)

        for size in (30, 300):
            a, b = list(range(size)), list(range(size // 2, size + size // 2))
            print(size, "slow:", common_slow(a, b), "fast:", common_fast(a, b))
        '''),
        page('Common mistakes', [
            '**Optimizing small inputs.** For 20 items, the simple version is fine. Big-O matters when the data grows.',
            '**Overlooking hidden loops.** `in` on a list, `list.count`, `list.index`, `min`, `sum`, and slices all go through the data.',
        ], '''
        words = "the cat and the dog and the bird".split()

        # list.count goes through the whole list for every word: O(n^2)
        slow = {word: words.count(word) for word in words}

        # one pass: O(n)
        fast = {}
        for word in words:
            fast[word] = fast.get(word, 0) + 1

        print(slow == fast, fast["the"])
        print("steps:", len(words) ** 2, "compared with", len(words))
        '''),
    ], [
        video('CS Dojo', 'D6xkbGLQesk', 'Introduction to Big O notation and time complexity'),
        video('HackerRank', 'v4cd1O4zkGw', 'Big O notation'),
        fcc('8hly31xKli0', 'Algorithms and data structures, full course for beginners'),
        docs('library/stdtypes.html#set-types-set-frozenset', 'set types'),
        ('article', 'Python wiki: time complexity of lists, dictionaries, and sets', 'https://wiki.python.org/moin/TimeComplexity'),
        ('article', 'Big-O cheat sheet', 'https://www.bigocheatsheet.com/'),
    ], search='big o notation python explained'),

    'Choosing data structures': extra([
        page('Worked example: a moving average', [
            'A `deque` with `maxlen` is a sliding window. Each new reading pushes out the oldest one by itself.',
            '`bisect` finds a position in a sorted list in O(log n) steps. It is ideal for ranges such as price bands or grades.',
        ], '''
        from bisect import bisect_right
        from collections import deque

        window = deque(maxlen=3)
        for reading in [10, 12, 20, 13, 9]:
            window.append(reading)
            print(reading, "average of the last", len(window), "is", round(sum(window) / len(window), 1))

        limits = [50, 65, 80]
        grades = ["F", "C", "B", "A"]
        print([grades[bisect_right(limits, score)] for score in (42, 50, 79, 95)])
        '''),
        page('Common mistakes', [
            '**Expecting a heap to look sorted.** Only the first item is guaranteed to be the smallest. Take items out with `heappop` to get them in order.',
            '**Ties in a heap compare the next field.** If that field cannot be compared, such as a dictionary, you get a `TypeError`. Put a counter in between.',
        ], '''
        import heapq
        from itertools import count

        heap = [5, 3, 8, 1]
        heapq.heapify(heap)
        print("first:", heap[0], "in order:", [heapq.heappop(heap) for _ in range(4)])

        tasks = [(1, {"job": "a"})]
        try:
            heapq.heappush(tasks, (1, {"job": "b"}))
        except TypeError:
            print("two dictionaries cannot be compared")

        ticket = count()
        tasks = []
        for job in ("a", "b"):
            heapq.heappush(tasks, (1, next(ticket), {"job": job}))
        print(heapq.heappop(tasks)[2])
        '''),
    ], [
        fcc('pkYVOmU3MgA', 'Data structures and algorithms in Python, full course for beginners'),
        video('Abdul Bari', 'HqPJF2L5h9U', 'Heaps, heap sort, and priority queues'),
        docs('library/heapq.html', 'heapq'),
        docs('library/collections.html#collections.deque', 'collections.deque'),
        rp('python-deque', 'Python’s deque: implement efficient queues and stacks'),
        rp('python-heapq-module', 'The Python heapq module: using heaps and priority queues'),
    ], search='python deque heapq data structures tutorial'),

    'Measuring and caching': extra([
        page('Worked example: find the slow part', [
            'The report has two parts. Counting the calls shows that `exchange_rate` runs once for every order, although there are only two currencies.',
            'One line, `@functools.cache`, reduces six lookups to two. Measuring first told us *where* to put it.',
        ], '''
        import functools

        lookups = 0

        def exchange_rate(currency):
            global lookups
            lookups += 1            # imagine a slow web request here
            return {"EUR": 1.1, "GBP": 1.3}[currency]

        orders = [("EUR", 10), ("GBP", 20), ("EUR", 5), ("EUR", 1), ("GBP", 2), ("EUR", 4)]
        total = sum(amount * exchange_rate(currency) for currency, amount in orders)
        print(round(total, 2), "with", lookups, "lookups")

        lookups = 0
        cached_rate = functools.cache(exchange_rate)
        total = sum(amount * cached_rate(currency) for currency, amount in orders)
        print(round(total, 2), "with", lookups, "lookups")
        print(cached_rate.cache_info())
        '''),
        page('Common mistakes', [
            '**Caching a function that returns a list, and then changing the list.** The cache holds that very list, so the next caller gets your changes. Return a tuple instead.',
            '**Calling a cached function with a list.** Arguments must be hashable. Pass a tuple.',
        ], '''
        import functools

        @functools.cache
        def defaults():
            return ["tea"]

        defaults().append("oops")
        print(defaults())

        @functools.cache
        def total(numbers):
            return sum(numbers)

        try:
            total([1, 2, 3])
        except TypeError:
            print("a list cannot be used as a cache key")
        print(total((1, 2, 3)))
        '''),
    ], [
        video('mCoding', 'DnKxKFXB4NQ', 'The single most useful decorator in Python'),
        video('mCoding', 'm_a0fN48Alw', 'Diagnose slow Python code'),
        docs('library/functools.html#functools.cache', 'functools.cache'),
        docs('library/timeit.html', 'timeit'),
        docs('library/profile.html', 'the Python profilers'),
        rp('lru-cache-python', 'Caching in Python using the LRU cache strategy'),
        rp('python-profiling', 'Profiling in Python: how to find performance bottlenecks'),
    ], search='python profiling and lru_cache tutorial'),

    'Coroutines and await': extra([
        page('Worked example: making breakfast', [
            'One cook can toast bread while the coffee brews: that is concurrency. The coroutines take turns at every `await`.',
            'The first version awaits each step before starting the next. The second starts both and takes only as long as the slowest.',
        ], '''
        import asyncio
        import time

        async def make(what, seconds):
            await asyncio.sleep(seconds)
            return f"{what} is ready"

        async def one_by_one():
            return [await make("coffee", 0.1), await make("toast", 0.1)]

        async def together():
            return await asyncio.gather(make("coffee", 0.1), make("toast", 0.1))

        for plan in (one_by_one, together):
            start = time.perf_counter()
            print(await plan())
            seconds = time.perf_counter() - start
            print(plan.__name__, "took", "about 0.2 s" if seconds >= 0.19 else "about 0.1 s")
        '''),
        page('Common mistakes', [
            '**Forgetting `await`.** You get a coroutine object instead of the result, and its body never runs.',
            '**Expecting `async` alone to make things faster.** Awaiting one thing after the other is still one after the other. Use `gather` or tasks.',
        ], '''
        import asyncio

        async def get_name():
            await asyncio.sleep(0)
            return "Ada"

        forgotten = get_name()
        print(type(forgotten).__name__)
        print(await forgotten)
        '''),
    ], [
        corey('oAkLSJNr5zY', 'AsyncIO, complete guide to asynchronous programming with animations'),
        video('Tech With Tim', 't5Bo1Je9EmE', 'Python asynchronous programming, asyncio and async/await'),
        docs('library/asyncio-task.html', 'coroutines and tasks'),
        docs('library/asyncio-task.html#asyncio.gather', 'asyncio.gather'),
        rp('async-io-python', 'Python’s asyncio: a hands-on walkthrough'),
    ], search='python asyncio async await tutorial'),

    'Tasks, timeouts, and errors': extra([
        page('Worked example: the first answer wins', [
            'Two servers have the same data. We ask both, take whichever answers first, and cancel the other.',
            '`asyncio.as_completed` gives you the results in the order in which they finish. That is useful when you want to show each one as soon as it is ready.',
        ], '''
        import asyncio

        async def ask(server, seconds):
            await asyncio.sleep(seconds)
            return f"answer from {server}"

        tasks = [asyncio.create_task(ask("far", 0.2)), asyncio.create_task(ask("near", 0.02))]
        done, waiting = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        print(done.pop().result())
        for task in waiting:
            task.cancel()
        print("cancelled", len(waiting))

        for finished in asyncio.as_completed([ask("b", 0.06), ask("a", 0.01)]):
            print(await finished)
        '''),
        page('Common mistakes', [
            '**Starting a task and never awaiting it.** The program may end before the task does, and its errors go unnoticed. Keep the task and await it.',
            '**Catching every exception around a task.** Cancelling works by raising `asyncio.CancelledError` inside it. Clean up in `finally` and let the error continue.',
        ], '''
        import asyncio

        async def save():
            try:
                print("saving")
                await asyncio.sleep(10)
                print("saved")
            finally:
                print("closing the file")

        task = asyncio.create_task(save())
        await asyncio.sleep(0.01)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            print("save was cancelled")
        '''),
    ], [
        corey('oAkLSJNr5zY', 'AsyncIO, complete guide to asynchronous programming with animations'),
        video('Tech With Tim', 'Qb9s3UiMSTA', 'Asyncio in Python, full tutorial'),
        docs('library/asyncio-task.html#timeouts', 'timeouts'),
        docs('library/asyncio-task.html', 'coroutines and tasks'),
        rp('python-async-features', 'Getting started with async features in Python'),
    ], search='python asyncio create_task timeout cancel'),

    'Limits and queues': extra([
        page('Worked example: a small crawler', [
            'The crawler starts at one page and adds the links it finds to the queue. The set `seen` makes sure that no page is fetched twice, even though pages link back to each other.',
            'With two workers, two pages are fetched at a time. This is how real crawlers are built, with real requests in place of `sleep`.',
        ], '''
        import asyncio

        SITE = {"/": ["/news", "/shop"], "/news": ["/"], "/shop": ["/shop/mug", "/"], "/shop/mug": []}

        async def crawl(start, workers=2):
            queue, seen = asyncio.Queue(), {start}
            queue.put_nowait(start)

            async def worker():
                while True:
                    page = await queue.get()
                    await asyncio.sleep(0.01)
                    for link in SITE[page]:
                        if link not in seen:
                            seen.add(link)
                            queue.put_nowait(link)
                    queue.task_done()

            tasks = [asyncio.create_task(worker()) for _ in range(workers)]
            await queue.join()
            for task in tasks:
                task.cancel()
            return sorted(seen)

        print(await crawl("/"))
        '''),
        page('Common mistakes', [
            '**Blocking the event loop.** The ticker below should tick while the work goes on. A long calculation never reaches an `await`, so the ticker cannot tick until it is over. `time.sleep` blocks a normal program in the same way.',
            '**Forgetting `task_done()`.** Then `queue.join()` waits for ever.',
        ], '''
        import asyncio
        import time

        async def ticker(log):
            for _ in range(2):
                log.append("tick")
                await asyncio.sleep(0.01)

        async def blocking(log):
            end = time.perf_counter() + 0.05
            while time.perf_counter() < end:      # a long calculation without any await
                pass
            log.append("work done")

        async def friendly(log):
            await asyncio.sleep(0.05)
            log.append("work done")

        for work in (blocking, friendly):
            log = []
            await asyncio.gather(work(log), ticker(log))
            print(work.__name__, log)
        '''),
    ], [
        corey('oAkLSJNr5zY', 'AsyncIO, complete guide to asynchronous programming with animations'),
        video('Tech With Tim', 'Qb9s3UiMSTA', 'Asyncio in Python, full tutorial'),
        docs('library/asyncio-queue.html', 'asyncio queues'),
        docs('library/asyncio-sync.html#semaphore', 'asyncio.Semaphore'),
        rp('python-concurrency', 'Speed up your Python program with concurrency'),
    ], search='python asyncio queue semaphore tutorial'),

    'Dependency injection and protocols': extra([
        page('Worked example: one shop, two ways to pay', [
            '`Checkout` only knows that it gets something with a `charge` method. The card class and the test fake have nothing else in common.',
            'The last line is how a test would use it: the fake records the amounts, and no real money moves.',
        ], '''
        from typing import Protocol

        class Payment(Protocol):
            def charge(self, amount: float) -> bool: ...

        class Card:
            def __init__(self, limit):
                self.limit = limit

            def charge(self, amount):
                return amount <= self.limit

        class FakePayment:
            def __init__(self):
                self.charged = []

            def charge(self, amount):
                self.charged.append(amount)
                return True

        class Checkout:
            def __init__(self, payment: Payment):
                self.payment = payment

            def buy(self, prices):
                return "thank you" if self.payment.charge(sum(prices)) else "payment refused"

        print(Checkout(Card(limit=20)).buy([15, 9]))
        print(Checkout(Card(limit=50)).buy([15, 9]))
        fake = FakePayment()
        print(Checkout(fake).buy([1, 2]), fake.charged)
        '''),
        page('Common mistakes', [
            '**Forgetting one abstract method.** The error appears when you create the object, not when you define the class.',
            '**Adding layers nobody needs.** If there will only ever be one version of something, a plain function is better. Add a Protocol when a second version or a test needs it.',
        ], '''
        from abc import ABC, abstractmethod

        class Exporter(ABC):
            @abstractmethod
            def header(self): ...

            @abstractmethod
            def row(self, data): ...

        class CsvExporter(Exporter):
            def row(self, data):
                return ",".join(data)

        print("defining the class was fine")
        try:
            CsvExporter()
        except TypeError:
            print("missing:", *sorted(CsvExporter.__abstractmethods__))
        '''),
    ], [
        arjan('2ejbLVkCndI', 'Dependency inversion vs dependency injection in Python'),
        arjan('xvb5hGLoK0A', 'Protocol or ABC in Python, when to use which one?'),
        docs('library/typing.html#typing.Protocol', 'typing.Protocol'),
        docs('library/abc.html', 'abc, abstract base classes'),
        rp('python-protocol', 'Python protocols: leveraging structural subtyping'),
        rp('solid-principles-python', 'SOLID design principles in Python'),
    ], search='python dependency injection protocol tutorial'),

    'Strategies, registries, and events': extra([
        page('Worked example: a command line with plug-in commands', [
            'Every command is one function with a decorator. The help text builds itself from the docstrings, so it can never be out of date.',
            'To add a command, you add a function. `run` never changes.',
        ], '''
        COMMANDS = {}

        def command(func):
            COMMANDS[func.__name__] = func
            return func

        @command
        def add(*numbers):
            """add numbers together"""
            return sum(map(float, numbers))

        @command
        def shout(*words):
            """repeat the words in capitals"""
            return " ".join(words).upper()

        @command
        def help(*_):
            """show this list"""
            return "\\n".join(f"  {name}: {func.__doc__}" for name, func in COMMANDS.items())

        def run(line):
            name, *arguments = line.split()
            if name not in COMMANDS:
                return f"unknown command {name!r}, try help"
            return COMMANDS[name](*arguments)

        for line in ["add 2 3.5", "shout hello there", "dance", "help"]:
            print(">", line)
            print(run(line))
        '''),
        page('Common mistakes', [
            '**Calling the function while filling the dictionary.** `{"a": func()}` stores the result. Leave out the brackets to store the function itself.',
            '**Letting one broken listener stop the others.** Catch and log the errors of each listener separately.',
        ], '''
        def greet():
            return "hello"

        wrong, right = {"greet": greet()}, {"greet": greet}
        print(type(wrong["greet"]).__name__, type(right["greet"]).__name__)

        def broken(item):
            raise RuntimeError("printer is offline")

        def emit(listeners, item):
            for listener in listeners:
                try:
                    listener(item)
                except Exception as error:
                    print("listener failed:", error)

        emit([broken, lambda item: print("stock updated for", item)], "mug")
        '''),
    ], [
        arjan('WQ8bNdxREHU', 'The strategy pattern: write better Python code, part 3'),
        arjan('oNalXg67XEE', 'Observer pattern tutorial'),
        docs('glossary.html#term-decorator', 'glossary: decorator'),
        rp('factory-method-python', 'The factory method pattern and its implementation in Python'),
        ('article', 'Refactoring Guru: the strategy pattern', 'https://refactoring.guru/design-patterns/strategy'),
        ('article', 'Refactoring Guru: the observer pattern', 'https://refactoring.guru/design-patterns/observer'),
    ], search='python strategy pattern observer pattern'),

    'Projects, environments, and packaging': extra([
        page('Worked example: a package on disk', [
            'This creates a small package in the lab’s temporary folder and imports from it. A folder with an `__init__.py` is a package, and `from .pricing import total` means "from the module next to this one".',
            '`__init__.py` decides what people see first. Users write `from shoplist import total` without knowing which file it lives in.',
        ], '''
        import importlib
        import sys
        from pathlib import Path

        package = Path("shoplist")
        package.mkdir(exist_ok=True)
        (package / "pricing.py").write_text("def total(prices):\\n    return sum(prices)\\n")
        (package / "__init__.py").write_text("from .pricing import total\\n__version__ = '0.1.0'\\n")

        sys.path.insert(0, ".")
        importlib.invalidate_caches()
        for name in ("shoplist", "shoplist.pricing"):
            sys.modules.pop(name, None)
        import shoplist

        print(shoplist.total([2, 3]), shoplist.__version__)
        print(sorted(path.name for path in package.glob("*.py")))
        '''),
        page('Common mistakes', [
            '**Naming a file after a library.** With your own `random.py` in the folder, `import random` loads your file instead of Python’s.',
            '**Comparing versions as text.** `"1.10" < "1.9"` is true for strings. Compare tuples of numbers.',
            '**Uploading secrets.** Keep passwords and tokens out of the code and out of Git. Read them from environment variables.',
        ], '''
        import os

        print("1.10" < "1.9")

        def version(text):
            return tuple(int(part) for part in text.split("."))

        print(version("1.10") < version("1.9"), version("1.10"))

        token = os.environ.get("SHOP_TOKEN")
        print("token found" if token else "set SHOP_TOKEN before you start the program")
        '''),
    ], [
        corey('Kg1Yvry_Ydk', 'venv, how to use virtual environments'),
        corey('sugvnHA7ElY', 'if __name__ == "__main__"'),
        video('Real Python', 'v6tALyc4C10', 'Packaging your Python code with pyproject.toml'),
        docs('tutorial/venv.html', 'virtual environments and packages'),
        docs('tutorial/modules.html#packages', 'packages'),
        rp('python-pyproject-toml', 'How to manage Python projects with pyproject.toml'),
        ('article', 'Python Packaging Guide: packaging Python projects', 'https://packaging.python.org/en/latest/tutorials/packaging-projects/'),
    ], search='python virtual environment pyproject packaging tutorial'),

    'Capstone: Event ticketing engine': extra([
        page('Plan before you code', [
            'Write down the rules before you write any code: who may buy, how many, what happens when seats run out, and who may return a ticket. Each rule becomes one check and one test.',
            'Decide who does what. `Event` answers questions about its tickets. `BoxOffice` is the only class that changes them, so every rule is checked in a single place.',
            'The example shows how a `deque` and a passed-in `publish` function work together. You will use the same idea for the waiting list.',
        ], '''
        from collections import deque

        waitlist = deque()
        events = []

        def publish(name, **data):
            events.append((name, data))

        for buyer in ("kai", "mo"):
            waitlist.append(buyer)
            publish("waitlisted", buyer=buyer)

        publish("offer", buyer=waitlist.popleft())
        print(*events, sep="\\n")
        print("still waiting:", list(waitlist))
        '''),
    ], [
        arjan('CvQ7e6yUtnw', 'This is why Python data classes are awesome'),
        corey('6tNS--WetLI', 'Unit testing your code with the unittest module'),
        docs('library/dataclasses.html', 'dataclasses'),
        docs('library/unittest.html', 'unittest'),
        rp('python-testing', 'Getting started with testing in Python'),
    ], search='python object oriented project booking system'),
}
