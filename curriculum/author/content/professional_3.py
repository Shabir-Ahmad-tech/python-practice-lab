r"""Professional Python, deep dives: nine lessons on topics that need more than a paragraph.

DEEP_DIVES maps a chapter title to the lessons added at its end, with one cheat sheet entry for each.
Every lesson here has three extra Learn pages: worked example, going deeper, and common mistakes.
"""

from dsl import blanks, code, extra, fix, lesson, page, predict, choice, step
from extras_professional import arjan, video
from resources import corey, docs, fcc, rp

DECORATORS = lesson(
    'Decorators with arguments',
    ['Write a decorator that takes settings', 'Retry work that fails now and then', 'Stack decorators in the right order'],
    [
        'You already know `@timed`. Real projects also need settings: `@retry(times=3)`. That takes **one more layer**: a function that receives the settings and returns the decorator.',
        'Read it from the outside in. `retry(times=3)` runs first and returns `decorator`. Python then calls `decorator(func)`, which returns `wrapper`. Later, every call to your function runs `wrapper`.',
        'So there are three functions: the outer one knows the **settings**, the middle one knows the **function**, and the inner one knows the **arguments** of each call.',
        'Retrying is a classic use. Networks fail for a moment and then recover, so trying again often works. Retry only errors that can go away by themselves, and always set a limit.',
    ],
    '''
    import functools

    def retry(times, only=Exception):
        def decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                for attempt in range(1, times + 1):
                    try:
                        return func(*args, **kwargs)
                    except only as error:
                        print(f"attempt {attempt} failed: {error}")
                        if attempt == times:
                            raise
            return wrapper
        return decorator

    answers = iter(["timeout", "timeout", "42 users"])

    @retry(times=3, only=ConnectionError)
    def load_users():
        answer = next(answers)
        if answer == "timeout":
            raise ConnectionError(answer)
        return answer

    print(load_users())
    print(load_users.__name__)
    ''',
    [
        blanks('Repeat a function', [
            step('Complete the three layers of `repeat(times)`, so that the decorated function runs that many times.',
                 ("(lambda box: (var('repeat')(3)(lambda: box.append(1))(), len(box))[1])([]) == 3", 'decorator returns wrapper, and repeat returns decorator.')),
            step('`cheer` should keep its own name.',
                 ("lines == ['Go Ada!', 'Go Ada!', 'cheer']", 'Use functools.wraps(func) on the wrapper.')),
        ], '''
        import functools

        def repeat(times):
            def decorator(func):
                @functools.____(func)
                def wrapper(*args, **kwargs):
                    for _ in range(____):
                        result = func(*args, **kwargs)
                    return result
                return ____
            return ____

        @repeat(times=2)
        def cheer(name):
            print(f"Go {name}!")

        cheer("Ada")
        print(cheer.__name__)
        ''', '''
        import functools

        def repeat(times):
            def decorator(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    for _ in range(times):
                        result = func(*args, **kwargs)
                    return result
                return wrapper
            return decorator

        @repeat(times=2)
        def cheer(name):
            print(f"Go {name}!")

        cheer("Ada")
        print(cheer.__name__)
        '''),
        code('Only for the right role', [
            step('Write `requires(role)`, a decorator for functions whose first argument is a user dictionary such as `{"name": "ada", "role": "admin"}`. If the role matches, run the function and return its result.',
                 ("var('requires')('admin')(lambda user, x: x * 2)({'role': 'admin'}, 4) == 8", 'def wrapper(user, *args, **kwargs): check user["role"], then return func(user, *args, **kwargs)')),
            step('If the role does not match, raise `PermissionError` with a message such as `delete_user needs role admin`.',
                 ("has(r'raise\\s+PermissionError')", 'raise PermissionError(f"{func.__name__} needs role {role}")'),
                 ("'delete_user needs role admin' in lines", 'Use func.__name__ for the name of the function.')),
            step('Decorate `delete_user` so that only an `admin` can use it. The starter then tries it with both users.',
                 ("lines == ['deleted lin', 'delete_user needs role admin']", 'Write @requires("admin") above def delete_user.'),
                 ("var('delete_user').__name__ == 'delete_user'", 'Do not forget functools.wraps.')),
        ], '''
        import functools

        # Write requires(role) here


        def delete_user(user, name):
            return f"deleted {name}"

        for user in [{"name": "ada", "role": "admin"}, {"name": "sam", "role": "guest"}]:
            try:
                print(delete_user(user, "lin"))
            except PermissionError as error:
                print(error)
        ''', '''
        import functools

        def requires(role):
            def decorator(func):
                @functools.wraps(func)
                def wrapper(user, *args, **kwargs):
                    if user["role"] != role:
                        raise PermissionError(f"{func.__name__} needs role {role}")
                    return func(user, *args, **kwargs)
                return wrapper
            return decorator

        @requires("admin")
        def delete_user(user, name):
            return f"deleted {name}"

        for user in [{"name": "ada", "role": "admin"}, {"name": "sam", "role": "guest"}]:
            try:
                print(delete_user(user, "lin"))
            except PermissionError as error:
                print(error)
        '''),
        predict('''
        def tag(name):
            def decorator(func):
                def wrapper():
                    return f"<{name}>{func()}</{name}>"
                return wrapper
            return decorator

        @tag("b")
        @tag("i")
        def word():
            return "hi"

        print(word())
        ''', '<b><i>hi</i></b>', ['<i><b>hi</b></i>', '<b>hi</b>', '<bi>hi</bi>'], 'The decorator closest to the function is applied first, so b wraps the result of i.'),
        choice('What is @retry(times=3) above def load() short for?', 'load = retry(times=3)(load)',
               ['load = retry(load, times=3)', 'retry(times=3, load)', 'load = retry(load)(times=3)'], 'First the settings, then the function.'),
    ], minutes=16)

GENERICS = lesson(
    'Generics, TypedDict, and Literal',
    ['Write functions and classes that work for any type', 'Describe dictionaries with TypedDict', 'Limit values with Literal'],
    [
        'What does `first(items)` return? If you pass a list of strings, a string; with numbers, a number. `Any` would throw that knowledge away. A **type parameter** keeps it: `def first[T](items: list[T]) -> T`. `T` stands for "whatever type you pass in".',
        'Classes can have type parameters too. `class Stack[T]` describes a stack in which every item has the same type, so `Stack[int]` holds only numbers. The square-bracket syntax needs Python 3.12 or later; older code uses `TypeVar`.',
        'A `TypedDict` describes a dictionary with fixed keys, such as data from a JSON API. At run time it is an ordinary dictionary; your editor checks the keys and the types.',
        '`Literal["asc", "desc"]` allows only those exact values. Your editor marks `"ascending"` as a mistake before you run anything.',
    ],
    '''
    from typing import Literal, NotRequired, TypedDict

    def first[T](items: list[T], default: T) -> T:
        return items[0] if items else default

    class User(TypedDict):
        name: str
        age: int
        email: NotRequired[str]

    def sort_users(users: list[User], order: Literal["asc", "desc"] = "asc") -> list[User]:
        return sorted(users, key=lambda user: user["age"], reverse=order == "desc")

    people: list[User] = [{"name": "Ada", "age": 36}, {"name": "Lin", "age": 29, "email": "lin@example.com"}]
    print(first([user["name"] for user in sort_users(people)], "nobody"))
    print(first([], 0))
    print(type(people[0]).__name__, User.__required_keys__ == {"name", "age"})
    ''',
    [
        code('A typed stack', [
            step('Write a generic class `Stack[T]` that starts with an empty list `items`, and a method `push(item: T) -> None`.',
                 ("len(var('Stack').__type_params__) == 1", 'class Stack[T]:'),
                 ("(lambda s: (s.push(1), s.items)[1])(call('Stack')) == [1]", 'self.items: list[T] = [] in __init__')),
            step('Add `pop() -> T`, which removes and returns the last item, and raises `IndexError("stack is empty")` if there is none.',
                 ("(lambda s: (s.push(1), s.push(2), s.pop(), s.pop()))(call('Stack')) == (None, None, 2, 1)", 'return self.items.pop()'),
                 ("'stack is empty' in lines", 'if not self.items: raise IndexError("stack is empty")')),
            step('Add `peek(default: T) -> T`, which returns the last item without removing it, or the default.',
                 ("(lambda s: (s.peek(0), s.push(5), s.peek(0), len(s.items)))(call('Stack')) == (0, None, 5, 1)", 'return self.items[-1] if self.items else default')),
        ], '''
        # Write Stack[T] here


        pages = Stack[str]()
        pages.push("home")
        pages.push("news")
        print(pages.pop(), pages.peek("none"), pages.pop())
        try:
            pages.pop()
        except IndexError as error:
            print(error)
        ''', '''
        class Stack[T]:
            def __init__(self) -> None:
                self.items: list[T] = []

            def push(self, item: T) -> None:
                self.items.append(item)

            def pop(self) -> T:
                if not self.items:
                    raise IndexError("stack is empty")
                return self.items.pop()

            def peek(self, default: T) -> T:
                return self.items[-1] if self.items else default


        pages = Stack[str]()
        pages.push("home")
        pages.push("news")
        print(pages.pop(), pages.peek("none"), pages.pop())
        try:
            pages.pop()
        except IndexError as error:
            print(error)
        '''),
        code('Check data against a TypedDict', [
            step('Define a `TypedDict` called `Product` with `name: str`, `price: float`, and an optional `tags: list[str]`.',
                 ("var('Product').__required_keys__ == {'name', 'price'} and var('Product').__optional_keys__ == {'tags'}", 'tags: NotRequired[list[str]]')),
            step('A `TypedDict` checks nothing while the program runs, so write `parse_product(data: dict) -> Product`. It raises `ValueError` listing the missing required keys in alphabetical order, such as `missing: price`.',
                 ("has(r'raise\\s+ValueError')", 'missing = Product.__required_keys__ - data.keys()'),
                 ("'missing: name, price' in lines", '"missing: " + ", ".join(sorted(missing))')),
            step('Otherwise return a dictionary with the name, the price converted to `float`, and the tags, or an empty list if there are none.',
                 ("call('parse_product', {'name': 'mug', 'price': '8'}) == {'name': 'mug', 'price': 8.0, 'tags': []}", 'return {"name": data["name"], "price": float(data["price"]), "tags": data.get("tags", [])}')),
        ], '''
        from typing import NotRequired, TypedDict

        # Write Product and parse_product here


        for data in [{"name": "mug", "price": "8", "tags": ["new"]}, {"tags": []}]:
            try:
                print(parse_product(data))
            except ValueError as error:
                print(error)
        ''', '''
        from typing import NotRequired, TypedDict

        class Product(TypedDict):
            name: str
            price: float
            tags: NotRequired[list[str]]

        def parse_product(data: dict) -> Product:
            missing = Product.__required_keys__ - data.keys()
            if missing:
                raise ValueError("missing: " + ", ".join(sorted(missing)))
            return {"name": data["name"], "price": float(data["price"]), "tags": data.get("tags", [])}


        for data in [{"name": "mug", "price": "8", "tags": ["new"]}, {"tags": []}]:
            try:
                print(parse_product(data))
            except ValueError as error:
                print(error)
        '''),
        choice('What does T tell the reader in def last[T](items: list[T]) -> T?', 'The result has the same type as the items in the list',
               ['The function only works with text', 'The result can be any unrelated type', 'T must be defined before the call'], 'That link between input and output is the reason for using generics instead of Any.'),
        choice('You receive JSON with fixed keys and want your editor to check them. The code must keep working with plain dictionaries. What fits best?', 'TypedDict',
               ['Literal', 'A generic class', 'Enum'], 'A TypedDict is an ordinary dictionary when the program runs.'),
    ], minutes=16)

DESCRIPTORS = lesson(
    'Descriptors and class hooks',
    ['Write reusable validation as a descriptor', 'Understand how attribute access works', 'React to new subclasses with __init_subclass__'],
    [
        'A property protects **one** attribute of **one** class. If ten attributes need the same check, you would write ten properties. A **descriptor** is a property you can reuse.',
        'A descriptor is a class with `__get__` and `__set__`. Put an object of it in a class body, as in `price = Positive()`. From then on, `item.price` calls `__get__` and `item.price = 5` calls `__set__`.',
        'Python also calls `__set_name__(owner, name)` while it creates the class. That tells the descriptor which attribute it is responsible for.',
        '`__init_subclass__` runs whenever somebody makes a subclass of yours. It is a simple way to register or check classes. Django, SQLAlchemy, and other large libraries are built on ideas like these.',
    ],
    '''
    class Positive:
        def __set_name__(self, owner, name):
            self.name = name
            self.slot = "_" + name

        def __get__(self, instance, owner):
            if instance is None:
                return self
            return getattr(instance, self.slot)

        def __set__(self, instance, value):
            if value <= 0:
                raise ValueError(f"{self.name} must be positive, not {value}")
            setattr(instance, self.slot, value)

    class Box:
        width = Positive()
        height = Positive()

        def __init__(self, width, height):
            self.width = width
            self.height = height

    box = Box(3, 4)
    print(box.width * box.height, vars(box))
    try:
        box.height = -1
    except ValueError as error:
        print(error)

    class Plugin:
        registry = {}

        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__(**kwargs)
            Plugin.registry[cls.__name__.lower()] = cls

    class Csv(Plugin): pass
    class Json(Plugin): pass
    print(sorted(Plugin.registry))
    ''',
    [
        code('A range check you can reuse', [
            step('Write a descriptor class `Between(low, high)` with `__init__` and `__set_name__`, which stores the attribute name.',
                 ("call('Between', 1, 5).low == 1 and call('Between', 1, 5).high == 5", 'self.low, self.high = low, high'),
                 ("defines('__set_name__')", 'def __set_name__(self, owner, name): self.name = name; self.slot = "_" + name')),
            step('Add `__get__`, which returns the stored value. Store it on the *instance*, under another name such as `_rating`.',
                 ("(lambda a, b: (a.rating, b.rating))(call('Review', 2, 10), call('Review', 4, 20)) == (2, 4)", 'return getattr(instance, self.slot)')),
            step('Add `__set__`, which raises `ValueError` with a message such as `rating must be from 1 to 5` when the value is out of range.',
                 ("'rating must be from 1 to 5' in lines and 'length must be from 1 to 500' in lines", 'f"{self.name} must be from {self.low} to {self.high}"')),
        ], '''
        # Write the descriptor class Between here


        class Review:
            rating = Between(1, 5)
            length = Between(1, 500)

            def __init__(self, rating, length):
                self.rating = rating
                self.length = length

        print(Review(4, 120).rating)
        for rating, length in [(9, 120), (3, 0)]:
            try:
                Review(rating, length)
            except ValueError as error:
                print(error)
        ''', '''
        class Between:
            def __init__(self, low, high):
                self.low, self.high = low, high

            def __set_name__(self, owner, name):
                self.name = name
                self.slot = "_" + name

            def __get__(self, instance, owner):
                if instance is None:
                    return self
                return getattr(instance, self.slot)

            def __set__(self, instance, value):
                if not self.low <= value <= self.high:
                    raise ValueError(f"{self.name} must be from {self.low} to {self.high}")
                setattr(instance, self.slot, value)


        class Review:
            rating = Between(1, 5)
            length = Between(1, 500)

            def __init__(self, rating, length):
                self.rating = rating
                self.length = length

        print(Review(4, 120).rating)
        for rating, length in [(9, 120), (3, 0)]:
            try:
                Review(rating, length)
            except ValueError as error:
                print(error)
        '''),
        code('Exporters that register themselves', [
            step('In `Exporter`, write `__init_subclass__(cls, extension, **kwargs)`, which stores each subclass in `Exporter.kinds` under its extension.',
                 ("sorted(var('Exporter').kinds) == ['csv', 'txt']", 'super().__init_subclass__(**kwargs), then Exporter.kinds[extension] = cls')),
            step('Write `export(filename, rows)`, which takes the extension from the file name, creates the matching exporter, and returns `exporter.render(rows)`.',
                 ("call('export', 'a.csv', [['x', 'y']]) == 'x,y' and call('export', 'a.txt', [['x', 'y']]) == 'x y'", 'extension = filename.rpartition(".")[2], then Exporter.kinds[extension]().render(rows)')),
            step('For an unknown extension, raise `ValueError` with the message `cannot export .pdf`.',
                 ("lines[-1] == 'cannot export .pdf'", 'if extension not in Exporter.kinds: raise ValueError(f"cannot export .{extension}")')),
        ], '''
        class Exporter:
            kinds = {}

            # Write __init_subclass__ here


        class CsvExporter(Exporter, extension="csv"):
            def render(self, rows):
                return "\\n".join(",".join(row) for row in rows)

        class TextExporter(Exporter, extension="txt"):
            def render(self, rows):
                return "\\n".join(" ".join(row) for row in rows)

        # Write export(filename, rows) here


        for filename in ["report.csv", "report.txt", "report.pdf"]:
            try:
                print(export(filename, [["tea", "2.50"]]))
            except ValueError as error:
                print(error)
        ''', '''
        class Exporter:
            kinds = {}

            def __init_subclass__(cls, extension, **kwargs):
                super().__init_subclass__(**kwargs)
                Exporter.kinds[extension] = cls


        class CsvExporter(Exporter, extension="csv"):
            def render(self, rows):
                return "\\n".join(",".join(row) for row in rows)

        class TextExporter(Exporter, extension="txt"):
            def render(self, rows):
                return "\\n".join(" ".join(row) for row in rows)

        def export(filename, rows):
            extension = filename.rpartition(".")[2]
            if extension not in Exporter.kinds:
                raise ValueError(f"cannot export .{extension}")
            return Exporter.kinds[extension]().render(rows)


        for filename in ["report.csv", "report.txt", "report.pdf"]:
            try:
                print(export(filename, [["tea", "2.50"]]))
            except ValueError as error:
                print(error)
        '''),
        predict('''
        class Loud:
            def __get__(self, instance, owner):
                return "get"

            def __set__(self, instance, value):
                print("set", value)

        class Thing:
            x = Loud()

        thing = Thing()
        thing.x = 5
        print(thing.x)
        ''', 'set 5\nget', ['5', 'set 5\n5', 'get'], 'Both reading and writing go through the descriptor. This one never stores the value.'),
        choice('When is a descriptor better than a property?', 'When several attributes or classes need the same behaviour',
               ['When one attribute needs a check', 'When the class has no attributes', 'Whenever you want faster code'], 'For a single attribute, a property is simpler and easier to read.'),
    ], minutes=18)

PATCHING = lesson(
    'Patching and test design',
    ['Replace a function during a test with patch', 'Know where to patch', 'Recognise what makes a good test'],
    [
        'Passing in dependencies is the cleanest way to test. But sometimes the code calls `random.choice` or `time.time` directly, and you cannot change it. `unittest.mock.patch` swaps a name for a mock and puts the original back afterwards.',
        '`with patch("random.choice", return_value="heads"):` names the target as text: the module, a dot, and the attribute. `patch.object(thing, "method")` does the same for an object you already have.',
        'The golden rule is: **patch where the name is looked up**. If `shop.py` says `from rates import get_rate`, then patch `shop.get_rate`, because that is the name that `shop` uses.',
        'Good tests check **behaviour**, not the way the code works inside. If you can rewrite a function without changing its results, its tests should still pass.',
    ],
    '''
    import random
    import time
    from unittest.mock import patch

    def flip():
        return "win" if random.choice(["heads", "tails"]) == "heads" else "lose"

    with patch("random.choice", return_value="heads"):
        print(flip(), flip(), flip())

    with patch("random.choice", side_effect=["tails", "heads"]) as fake:
        print(flip(), flip(), "after", fake.call_count, "calls")

    def is_expired(created, lifetime=60):
        return time.time() - created > lifetime

    with patch("time.time", return_value=1000):
        print(is_expired(900), is_expired(950))

    print("restored:", time.time() != 1000)
    ''',
    [
        blanks('Control the dice', [
            step('Patch `random.randint` so that it always returns 6, and check the winning text.',
                 ("lines[0] == 'You rolled 6: jackpot!'", 'with patch("random.randint", return_value=6):')),
            step('Then make it return 2 and after that 6, using `side_effect`.',
                 ("lines[1:] == ['You rolled 2', 'You rolled 6: jackpot!']", 'side_effect=[2, 6] gives one value for each call.')),
        ], '''
        import random
        from unittest.mock import patch

        def roll():
            number = random.randint(1, 6)
            return f"You rolled {number}" + (": jackpot!" if number == 6 else "")

        with patch("random.____", return_value=____):
            print(roll())

        with patch("random.randint", ____=[2, 6]):
            print(roll())
            print(roll())
        ''', '''
        import random
        from unittest.mock import patch

        def roll():
            number = random.randint(1, 6)
            return f"You rolled {number}" + (": jackpot!" if number == 6 else "")

        with patch("random.randint", return_value=6):
            print(roll())

        with patch("random.randint", side_effect=[2, 6]):
            print(roll())
            print(roll())
        '''),
        code('Test a discount that depends on the clock', [
            step('In `HappyHourTests`, write `test_during`: patch `time.localtime` so that `tm_hour` is 17, and check that `price(10)` is `5`.',
                 ("hasattr(var('HappyHourTests'), 'test_during')", 'with patch("time.localtime", return_value=Mock(tm_hour=17)): self.assertEqual(price(10), 5)'),
                 ("calls('patch')", 'Use patch from unittest.mock.')),
            step('Write `test_edges`: the discount starts at 17 and has ended by 19. Check that 16 and 19 give the full price, and that 18 gives half.',
                 ("hasattr(var('HappyHourTests'), 'test_edges')", 'Loop over [(16, 10), (18, 5), (19, 10)] with subTest, and patch inside the loop.'),
                 ("(lambda real: (ns.update(price=lambda amount: amount / 2 if 17 <= __import__('time').localtime().tm_hour <= 19 else amount), call('run_tests', var('HappyHourTests')).wasSuccessful(), ns.update(price=real))[1] is False)(var('price'))", 'Your tests should fail if the discount still applies at 19.'),
                 ("(lambda real: (ns.update(price=lambda amount: amount / 2 if 16 <= __import__('time').localtime().tm_hour < 19 else amount), call('run_tests', var('HappyHourTests')).wasSuccessful(), ns.update(price=real))[1] is False)(var('price'))", 'Your tests should fail if the discount already applies at 16.')),
            step('Run the tests. Both should pass, whatever the time is now.',
                 ("lines[-1] == '2 of 2 passed'", 'Keep run_tests(HappyHourTests) at the end.')),
        ], '''
        import io
        import time
        import unittest
        from unittest.mock import Mock, patch

        def price(amount):
            hour = time.localtime().tm_hour
            return amount / 2 if 17 <= hour < 19 else amount

        class HappyHourTests(unittest.TestCase):
            pass  # write your tests here

        def run_tests(case):
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
            print(result.testsRun - len(result.failures) - len(result.errors), "of", result.testsRun, "passed")
            return result

        run_tests(HappyHourTests)
        ''', '''
        import io
        import time
        import unittest
        from unittest.mock import Mock, patch

        def price(amount):
            hour = time.localtime().tm_hour
            return amount / 2 if 17 <= hour < 19 else amount

        class HappyHourTests(unittest.TestCase):
            def test_during(self):
                with patch("time.localtime", return_value=Mock(tm_hour=17)):
                    self.assertEqual(price(10), 5)

            def test_edges(self):
                for hour, expected in [(16, 10), (18, 5), (19, 10)]:
                    with self.subTest(hour=hour), patch("time.localtime", return_value=Mock(tm_hour=hour)):
                        self.assertEqual(price(10), expected)

        def run_tests(case):
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
            print(result.testsRun - len(result.failures) - len(result.errors), "of", result.testsRun, "passed")
            return result

        run_tests(HappyHourTests)
        '''),
        choice('shop.py contains "from rates import get_rate". Which target should a test of shop.py patch?', '"shop.get_rate"',
               ['"rates.get_rate"', '"get_rate"', '"shop.rates.get_rate"'], 'After the import, shop has its own name get_rate. Patching rates would not change it.'),
        choice('Which test is most likely to survive a rewrite of the code?', 'One that checks the returned total for a given cart',
               ['One that checks that a private helper was called twice', 'One that checks the name of a local variable', 'One that checks the order of the internal steps'], 'Test what the code promises, not how it gets there.'),
    ], minutes=16)

ALGORITHMS = lesson(
    'Recursion and binary search',
    ['Write a recursive function with a base case', 'Work through nested data', 'Search sorted data in O(log n) steps'],
    [
        'A **recursive** function calls itself on a smaller version of the problem. It needs two parts: a **base case** that is answered directly, and a **recursive step** that moves towards it.',
        'Trust the smaller call. To add up a nested list, you only decide what to do with *one* item: add a number, or ask `deep_sum` to handle a list. You do not have to follow every level in your head.',
        'Recursion shines when the data is nested: folders in folders, comments with replies, JSON. For a simple count, a loop is clearer. Python also stops after about 1,000 nested calls.',
        '**Binary search** looks in the middle of sorted data and throws away the half that cannot contain the answer. A million items need about 20 looks. The difficult part is the limits, so decide exactly what `low` and `high` mean.',
    ],
    '''
    def deep_sum(items):
        total = 0
        for item in items:
            if isinstance(item, list):
                total += deep_sum(item)     # a smaller problem of the same kind
            else:
                total += item               # base case: a plain number
        return total

    print(deep_sum([1, [2, 3, [4]], [], 5]))

    def binary_search(values, target):
        low, high = 0, len(values) - 1      # the answer, if any, is in low..high
        while low <= high:
            middle = (low + high) // 2
            print("looking at", values[middle])
            if values[middle] == target:
                return middle
            if values[middle] < target:
                low = middle + 1
            else:
                high = middle - 1
        return None

    print("position", binary_search([2, 5, 8, 12, 16, 23, 38, 56], 23))
    ''',
    [
        code('Work through a folder tree', [
            step('A folder is a dictionary, and a file is its size as a number. Define `total_size(folder)`, which adds up all the files, however deeply nested.',
                 ("call('total_size', {'a': 1, 'b': {'c': 2, 'd': {'e': 3}}}) == 6 and call('total_size', {}) == 0", 'For each value: if it is a dict, add total_size(value), otherwise add the value.')),
            step('Define `find_files(folder, ending, path="")`, which returns the full paths, such as `docs/cv.pdf`, of all files whose name ends with `ending`.',
                 ("call('find_files', {'x.py': 1, 'src': {'y.py': 2, 'z.txt': 3}}, '.py') == ['x.py', 'src/y.py']", 'For a folder: found += find_files(value, ending, path + name + "/")')),
            step('Print the total size of `home`, and then its `.pdf` files.',
                 ("lines == ['1270', \"['docs/cv.pdf', 'docs/old/cv.pdf']\"]", 'print(total_size(home)) and print(find_files(home, ".pdf"))')),
        ], '''
        home = {
            "notes.txt": 20,
            "docs": {"cv.pdf": 300, "old": {"cv.pdf": 250, "draft.txt": 100}},
            "photos": {"cat.jpg": 600},
        }
        ''', '''
        home = {
            "notes.txt": 20,
            "docs": {"cv.pdf": 300, "old": {"cv.pdf": 250, "draft.txt": 100}},
            "photos": {"cat.jpg": 600},
        }

        def total_size(folder):
            total = 0
            for value in folder.values():
                total += total_size(value) if isinstance(value, dict) else value
            return total

        def find_files(folder, ending, path=""):
            found = []
            for name, value in folder.items():
                if isinstance(value, dict):
                    found += find_files(value, ending, path + name + "/")
                elif name.endswith(ending):
                    found.append(path + name)
            return found

        print(total_size(home))
        print(find_files(home, ".pdf"))
        '''),
        fix('A search that misses', [
            step('This binary search cannot find the last item. Correct its limits.',
                 ("call('search', [1, 3, 5], 5) == 2 and call('search', [4], 4) == 0", 'high = len(values) - 1 is a position that still counts, so the loop must go on while low <= high.')),
            step('It must also return `None` when the value is missing, for small, large, and in-between values.',
                 ("[call('search', [1, 3, 5], n) for n in (0, 4, 9)] == [None, None, None]", 'Always move past the middle: low = middle + 1 or high = middle - 1.')),
            step('Every value in a longer list must be found.',
                 ("all(call('search', list(range(0, 100, 3)), n) == n // 3 for n in range(0, 100, 3))", 'Test several lists by hand, with 1, 2, and 3 items.')),
        ], '''
        def search(values, target):
            low, high = 0, len(values) - 1
            while low < high:
                middle = (low + high) // 2
                if values[middle] == target:
                    return middle
                if values[middle] < target:
                    low = middle + 1
                else:
                    high = middle - 1
            return None

        print(search([1, 3, 5], 5))
        ''', '''
        def search(values, target):
            low, high = 0, len(values) - 1
            while low <= high:
                middle = (low + high) // 2
                if values[middle] == target:
                    return middle
                if values[middle] < target:
                    low = middle + 1
                else:
                    high = middle - 1
            return None

        print(search([1, 3, 5], 5))
        '''),
        predict('''
        def mystery(n):
            if n == 0:
                return ""
            return mystery(n // 2) + str(n % 2)

        print(mystery(6))
        ''', '110', ['011', '6', '3'], 'mystery(6) is mystery(3) + "0", and mystery(3) is mystery(1) + "1". The result is 6 in binary.'),
        choice('What happens when a recursive function has no base case?', 'It calls itself until Python raises RecursionError',
               ['It returns None', 'It runs once', 'Python refuses to define it'], 'Each call waits for the next one, and Python limits how many can wait.'),
    ], minutes=18)

PROFILING = lesson(
    'Profiling a real program',
    ['Find the slow function with cProfile', 'Compare solutions fairly with timeit', 'Follow a routine for optimizing'],
    [
        'Last time you measured one function. In a real program you first need to know **which** function to look at. A **profiler** watches the whole run and reports, for every function, how often it was called and how long it took.',
        'Two columns matter most. `tottime` is the time spent in the function itself. `cumtime` also includes everything it called. A high `ncalls` is often the real clue: why is this called 50,000 times?',
        'On your computer, run `python -m cProfile -s cumtime app.py`. Inside a program, use `cProfile.Profile()`, as in the example. We print only the number of calls, because times differ on every computer.',
        'Follow a routine: **measure**, change **one** thing, measure again, and run your tests. Stop when it is fast enough.',
    ],
    '''
    import cProfile
    import pstats

    def is_prime(n):
        return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))

    def slow_report(numbers):
        return [n for n in numbers if is_prime(n) and n in [p for p in numbers if is_prime(p)]]

    def call_counts(func, *args):
        profiler = cProfile.Profile()
        profiler.enable()
        func(*args)
        profiler.disable()
        stats = pstats.Stats(profiler).stats
        return {name: data[1] for (file, line, name), data in stats.items() if not name.startswith("<")}

    counts = call_counts(slow_report, range(50))
    print("is_prime was called", counts["is_prime"], "times for 50 numbers")

    def fast_report(numbers):
        return [n for n in numbers if is_prime(n)]

    print("now", call_counts(fast_report, range(50))["is_prime"], "times")
    print("same result:", slow_report(range(50)) == fast_report(range(50)))
    ''',
    [
        code('Remove the hidden loop', [
            step('`report` calls `load_rate` for every order. Rewrite it so that every currency is loaded only once. The result must stay the same.',
                 ("call('report', var('orders')) == 76.0", 'The total is the sum of amount * rate.'),
                 ("(lambda before: (call('report', var('orders')), var('loads') - before)[1])(var('loads')) == 2", 'Build the rates first: rates = {c: load_rate(c) for c in {currency for currency, _ in orders}}')),
            step('Print the total and then `loads`, the number of times a rate was loaded.',
                 ("lines[-1] == '76.0 2'", 'There are two different currencies, so loads should be 2. Keep the last line of the starter.')),
        ], '''
        loads = 0

        def load_rate(currency):
            global loads
            loads += 1          # a slow web request in real life
            return {"EUR": 2.0, "GBP": 3.0}[currency]

        orders = [("EUR", 10), ("GBP", 5), ("EUR", 1), ("GBP", 8), ("EUR", 2), ("GBP", 1), ("EUR", 4)]

        def report(orders):
            total = 0
            for currency, amount in orders:
                total += amount * load_rate(currency)
            return total

        print(report(orders), loads)
        ''', '''
        loads = 0

        def load_rate(currency):
            global loads
            loads += 1          # a slow web request in real life
            return {"EUR": 2.0, "GBP": 3.0}[currency]

        orders = [("EUR", 10), ("GBP", 5), ("EUR", 1), ("GBP", 8), ("EUR", 2), ("GBP", 1), ("EUR", 4)]

        def report(orders):
            rates = {currency: load_rate(currency) for currency in {currency for currency, _ in orders}}
            return sum(amount * rates[currency] for currency, amount in orders)

        print(report(orders), loads)
        '''),
        code('Find the busiest function', [
            step('Define `busiest(func, *args)`. Profile the call with `cProfile.Profile()`.',
                 ("calls('Profile') and calls('enable') and calls('disable')", 'profiler.enable(), then func(*args), then profiler.disable()')),
            step('Read `pstats.Stats(profiler).stats` and return the name of the function with the most calls, among those defined in this program. Their names are in `NAMES`.',
                 ("call('busiest', var('checkout'), 3) == 'round_price'", 'The keys are (file, line, name), and data[1] is the number of calls.')),
            step('Print `busiest(checkout, 10)`.',
                 ("lines[-1] == 'round_price'", 'print(busiest(checkout, 10))')),
        ], '''
        import cProfile
        import pstats

        NAMES = {"checkout", "add_tax", "round_price"}

        def round_price(price):
            return round(price, 2)

        def add_tax(price):
            return round_price(round_price(price) * 1.2)

        def checkout(items):
            return round_price(sum(add_tax(n) for n in range(items)))
        ''', '''
        import cProfile
        import pstats

        NAMES = {"checkout", "add_tax", "round_price"}

        def round_price(price):
            return round(price, 2)

        def add_tax(price):
            return round_price(round_price(price) * 1.2)

        def checkout(items):
            return round_price(sum(add_tax(n) for n in range(items)))

        def busiest(func, *args):
            profiler = cProfile.Profile()
            profiler.enable()
            func(*args)
            profiler.disable()
            stats = pstats.Stats(profiler).stats
            counts = {name: data[1] for (_, _, name), data in stats.items() if name in NAMES}
            return max(counts, key=counts.get)

        print(busiest(checkout, 10))
        '''),
        choice('In a profile, main() has a cumtime of 9 s and a tottime of 0.01 s. What does this mean?', 'The time is spent in functions that main() calls',
               ['main() itself is slow', 'main() was called 9 times', 'The profiler made a mistake'], 'tottime leaves out the functions it calls. Follow the high cumtime down until tottime is high as well.'),
        choice('Function A takes 90% of the time, and B takes 2%. You can make either of them twice as fast. What is the gain?', 'A saves about 45% of the total, B about 1%',
               ['Both save 50%', 'B saves more, because it is smaller', 'A saves 90%'], 'That is why you measure before choosing what to improve.'),
    ], minutes=16)

TASK_GROUPS = lesson(
    'Task groups and async iteration',
    ['Keep tasks together with asyncio.TaskGroup', 'Produce values over time with async generators', 'Write an async context manager'],
    [
        'With `gather`, the other tasks carry on when one fails. `async with asyncio.TaskGroup() as group:` is safer: if one task fails, the rest are **cancelled**, and the block ends only when every task has finished. Nothing is left running by accident.',
        'Errors from a task group arrive together in an `ExceptionGroup`. Catch them with `except*`, which picks out the errors of one type.',
        'An **async generator** is an `async def` with `yield`. It can wait between values, for example for the next page of results. Loop over it with `async for`.',
        'Connections have to be opened and closed, and both can involve waiting. `@asynccontextmanager` works like `@contextmanager`, and you use it with `async with`.',
    ],
    '''
    import asyncio
    from contextlib import asynccontextmanager

    async def fetch(page):
        await asyncio.sleep(0.01 * page)
        if page == 13:
            raise ValueError("page 13 does not exist")
        return f"page {page}"

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(n)) for n in (2, 1)]
    print([task.result() for task in tasks])

    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fetch(13))
            slow = group.create_task(fetch(50))
    except* ValueError as errors:
        print("failed:", errors.exceptions[0], "| the other was cancelled:", slow.cancelled())

    async def pages(last):
        for n in range(1, last + 1):
            yield await fetch(n)

    async for page in pages(3):
        print("got", page)

    @asynccontextmanager
    async def connection(name):
        print("open", name)
        try:
            yield name.upper()
        finally:
            print("close", name)

    async with connection("db") as db:
        print("using", db)
    ''',
    [
        code('Load a dashboard', [
            step('Write a coroutine `dashboard(parts)` that loads all the parts at once with `asyncio.TaskGroup` and `load(part)`.',
                 ("calls('TaskGroup')", 'async with asyncio.TaskGroup() as group:'),
                 ("calls('create_task')", 'group.create_task(load(part)) for each part')),
            step('Return a dictionary from each part to its result.',
                 ("lines[0] == \"{'news': 'NEWS', 'mail': 'MAIL'}\"", 'After the block: {part: task.result() for part, task in tasks.items()}')),
            step('If any part fails with a `ConnectionError`, print `dashboard failed: ads` with the message of the first error, and return an empty dictionary.',
                 ("lines[1:] == ['dashboard failed: ads', '{}']", 'except* ConnectionError as errors: the first one is errors.exceptions[0]. Put the return after the except* block, because return is not allowed inside it.')),
        ], '''
        import asyncio

        async def load(part):
            await asyncio.sleep(0.01)
            if part == "ads":
                raise ConnectionError(part)
            return part.upper()

        # Write dashboard(parts) here


        print(await dashboard(["news", "mail"]))
        print(await dashboard(["news", "ads"]))
        ''', '''
        import asyncio

        async def load(part):
            await asyncio.sleep(0.01)
            if part == "ads":
                raise ConnectionError(part)
            return part.upper()

        async def dashboard(parts):
            tasks = {}
            failed = False
            try:
                async with asyncio.TaskGroup() as group:
                    for part in parts:
                        tasks[part] = group.create_task(load(part))
            except* ConnectionError as errors:
                print("dashboard failed:", errors.exceptions[0])
                failed = True
            if failed:
                return {}
            return {part: task.result() for part, task in tasks.items()}


        print(await dashboard(["news", "mail"]))
        print(await dashboard(["news", "ads"]))
        '''),
        code('Read results page by page', [
            step('`get_page(n)` returns a list of items and whether there are more pages. Write an async generator `all_items()` that yields every item, page after page, starting at page 1.',
                 ("__import__('inspect').isasyncgenfunction(var('all_items'))", 'async def all_items(): with yield inside.'),
                 ("calls('get_page')", 'items, more = await get_page(number)')),
            step('Stop after the last page.',
                 ("var('requested', [])[:3] == [1, 2, 3] and 4 not in var('requested')", 'Leave the loop when more is False.')),
            step('Use `async for` to print every item that contains the letter `e`.',
                 ("uses('AsyncFor')", 'async for item in all_items():'),
                 ("lines == ['apple', 'cherry', 'elderberry']", 'if "e" in item: print(item)')),
        ], '''
        import asyncio

        PAGES = {1: ["apple", "banana"], 2: ["cherry", "fig"], 3: ["elderberry"]}
        requested = []

        async def get_page(number):
            requested.append(number)
            await asyncio.sleep(0.01)
            return PAGES[number], number < len(PAGES)
        ''', '''
        import asyncio

        PAGES = {1: ["apple", "banana"], 2: ["cherry", "fig"], 3: ["elderberry"]}
        requested = []

        async def get_page(number):
            requested.append(number)
            await asyncio.sleep(0.01)
            return PAGES[number], number < len(PAGES)

        async def all_items():
            number, more = 1, True
            while more:
                items, more = await get_page(number)
                for item in items:
                    yield item
                number += 1

        async for item in all_items():
            if "e" in item:
                print(item)
        ''', hint='Keep a page number and the flag more. Loop while more is True, and yield the items one at a time.'),
        choice('One task in a TaskGroup raises an error. What happens to the others?', 'They are cancelled, and the error is raised when the block ends',
               ['They carry on in the background', 'They are started again', 'Nothing, the error is ignored'], 'No task can outlive its group.'),
        choice('Why use an async generator for a paged API instead of returning one big list?', 'You can use the first items while later pages have not been loaded yet',
               ['It makes the server faster', 'Lists cannot hold results from async code', 'It loads all the pages at once'], 'And if you stop early, the remaining pages are never requested.'),
    ], minutes=18)

ARCHITECTURE = lesson(
    'Layers: repository and service',
    ['Separate storage, rules, and presentation', 'Hide storage behind a repository', 'Swap the storage without touching the rules'],
    [
        'Small scripts mix everything: they read a file, apply rules, and print. As they grow, every change risks breaking something else. **Layers** keep these jobs apart.',
        'A **repository** knows how to store and find things, and nothing else. A **service** knows the rules, such as "an email address can be used only once". The **outer layer**, such as a web page or the command line, turns input into calls and results into text.',
        'Dependencies point inwards: the outer layer uses the service, and the service uses a repository. The service never knows whether the data is in memory, in a file, or in a database.',
        'The reward: you can test all the rules with an in-memory repository in milliseconds, and move from a file to a database by writing a single new class.',
    ],
    '''
    from dataclasses import dataclass

    @dataclass
    class User:
        email: str
        name: str

    class MemoryUsers:                       # storage
        def __init__(self):
            self._users = {}

        def get(self, email):
            return self._users.get(email)

        def add(self, user):
            self._users[user.email] = user

    class EmailTaken(Exception):
        pass

    class Accounts:                          # rules
        def __init__(self, users):
            self.users = users

        def register(self, email, name):
            email = email.strip().lower()
            if self.users.get(email):
                raise EmailTaken(email)
            user = User(email, name)
            self.users.add(user)
            return user

    def handle(accounts, line):              # outer layer: text in, text out
        email, name = line.split(",")
        try:
            return f"welcome {accounts.register(email, name).name}"
        except EmailTaken as error:
            return f"error: {error} is already registered"

    accounts = Accounts(MemoryUsers())
    for line in ["Ada@example.com,Ada", "ada@example.com ,Impostor"]:
        print(handle(accounts, line))
    ''',
    [
        code('From memory to a file', [
            step('Write `JsonNotes(path)`, a repository with `add(title, text)` and `all()`. `all()` returns a dictionary of all notes, and an empty one if the file does not exist yet.',
                 ("(lambda r: r.all())(call('JsonNotes', 'never-created.json')) == {}", 'if not self.path.exists(): return {}'),
                 ("(lambda r: (r.add('a', '1'), r.add('b', '2'), r.all())[-1])(call('JsonNotes', 'check.json')) == {'a': '1', 'b': '2'}", 'Read all the notes, add the new one, and write everything back with json.dumps.')),
            step('A new `JsonNotes` object for the same file must see the saved notes.',
                 ("(call('JsonNotes', 'check2.json').add('x', 'y'), call('JsonNotes', 'check2.json').all())[1] == {'x': 'y'}", 'Keep nothing in the object except the path.')),
            step('Do not change `Notebook`. Use it with `MemoryNotes` and with `JsonNotes("notes.json")`, as the starter does.',
                 ("lines == ['MemoryNotes: 2 notes, longest: plan', 'JsonNotes: 2 notes, longest: plan']", 'Both repositories need the same two methods.')),
        ], '''
        import json
        from pathlib import Path

        class MemoryNotes:
            def __init__(self):
                self.notes = {}

            def add(self, title, text):
                self.notes[title] = text

            def all(self):
                return dict(self.notes)

        # Write JsonNotes here


        class Notebook:
            def __init__(self, repository):
                self.repository = repository

            def summary(self):
                notes = self.repository.all()
                return f"{len(notes)} notes, longest: {max(notes, key=lambda title: len(notes[title]))}"

        Path("notes.json").unlink(missing_ok=True)
        for repository in [MemoryNotes(), JsonNotes("notes.json")]:
            repository.add("todo", "buy tea")
            repository.add("plan", "learn how to design systems")
            print(f"{type(repository).__name__}: {Notebook(repository).summary()}")
        ''', '''
        import json
        from pathlib import Path

        class MemoryNotes:
            def __init__(self):
                self.notes = {}

            def add(self, title, text):
                self.notes[title] = text

            def all(self):
                return dict(self.notes)

        class JsonNotes:
            def __init__(self, path):
                self.path = Path(path)

            def add(self, title, text):
                notes = self.all()
                notes[title] = text
                self.path.write_text(json.dumps(notes), encoding="utf-8")

            def all(self):
                if not self.path.exists():
                    return {}
                return json.loads(self.path.read_text(encoding="utf-8"))


        class Notebook:
            def __init__(self, repository):
                self.repository = repository

            def summary(self):
                notes = self.repository.all()
                return f"{len(notes)} notes, longest: {max(notes, key=lambda title: len(notes[title]))}"

        Path("notes.json").unlink(missing_ok=True)
        for repository in [MemoryNotes(), JsonNotes("notes.json")]:
            repository.add("todo", "buy tea")
            repository.add("plan", "learn how to design systems")
            print(f"{type(repository).__name__}: {Notebook(repository).summary()}")
        '''),
        code('Put the rules in a service', [
            step('Write a service `Loans(repository)` with `borrow(member, book)`. A book that is already on loan raises `LoanError("BOOK is on loan")`.',
                 ("has(r'class Loans') and 'Dune is on loan' in lines", 'if self.repository.holder(book): raise LoanError(f"{book} is on loan")')),
            step('A member may have at most 2 books. The third raises `LoanError("MEMBER already has 2 books")`.',
                 ("'ada already has 2 books' in lines", 'if len(self.repository.books_of(member)) >= 2: raise LoanError(...)')),
            step('If both rules are met, save the loan in the repository and return `MEMBER borrowed BOOK`.',
                 ("lines == ['ada borrowed Dune', 'Dune is on loan', 'ada borrowed Emma', 'ada already has 2 books']", 'self.repository.save(member, book)')),
            step('Keep printing out of the service, so that a web page could use it too.',
                 ("count(r'\\bprint\\(') == 2", 'Return the text, or raise an error. The loop at the end does the printing.')),
        ], '''
        class LoanError(Exception):
            pass

        class MemoryLoans:
            def __init__(self):
                self.loans = {}

            def holder(self, book):
                return self.loans.get(book)

            def books_of(self, member):
                return [book for book, holder in self.loans.items() if holder == member]

            def save(self, member, book):
                self.loans[book] = member

        # Write the service Loans here


        service = Loans(MemoryLoans())
        for member, book in [("ada", "Dune"), ("lin", "Dune"), ("ada", "Emma"), ("ada", "Ubik")]:
            try:
                print(service.borrow(member, book))
            except LoanError as error:
                print(error)
        ''', '''
        class LoanError(Exception):
            pass

        class MemoryLoans:
            def __init__(self):
                self.loans = {}

            def holder(self, book):
                return self.loans.get(book)

            def books_of(self, member):
                return [book for book, holder in self.loans.items() if holder == member]

            def save(self, member, book):
                self.loans[book] = member

        class Loans:
            LIMIT = 2

            def __init__(self, repository):
                self.repository = repository

            def borrow(self, member, book):
                if self.repository.holder(book):
                    raise LoanError(f"{book} is on loan")
                if len(self.repository.books_of(member)) >= self.LIMIT:
                    raise LoanError(f"{member} already has {self.LIMIT} books")
                self.repository.save(member, book)
                return f"{member} borrowed {book}"


        service = Loans(MemoryLoans())
        for member, book in [("ada", "Dune"), ("lin", "Dune"), ("ada", "Emma"), ("ada", "Ubik")]:
            try:
                print(service.borrow(member, book))
            except LoanError as error:
                print(error)
        '''),
        choice('Where does the rule "orders over 100 ship for free" belong?', 'In the service',
               ['In the repository', 'In the web page', 'In the database table'], 'Then the website, the app, and the tests all follow the same rule.'),
        choice('What should a repository never do?', 'Decide whether a customer may place an order',
               ['Save an order', 'Find an order by its number', 'List all the orders of a customer'], 'That is a business rule. A repository only stores and finds things.'),
    ], minutes=18)

COMMAND_LINE = lesson(
    'Command-line programs with argparse',
    ['Read options and arguments with argparse', 'Add subcommands', 'Keep main() small and testable'],
    [
        'Many useful tools have no window: you type `convert photo.jpg --width 800`. The `argparse` module reads such a line, converts the values, checks them, and writes the `--help` page for you.',
        '`add_argument("file")` is a **positional** argument that must be given. Names that start with dashes are **options**: `--width` with a value, or a switch such as `--verbose` with `action="store_true"`.',
        'Larger tools have **subcommands**, as in `git add` and `git commit`. `add_subparsers` gives each one its own arguments.',
        'Let `main(argv=None)` take the arguments as a list. `None` means "use the real command line", and tests simply pass a list. In this lab, we always pass a list.',
    ],
    '''
    import argparse

    def build_parser():
        parser = argparse.ArgumentParser(prog="greet", description="Greet somebody.")
        parser.add_argument("name")
        parser.add_argument("--times", type=int, default=1, help="how many times (default: 1)")
        parser.add_argument("--style", choices=["plain", "loud"], default="plain")
        parser.add_argument("-q", "--quiet", action="store_true", help="print nothing")
        return parser

    def main(argv=None):
        args = build_parser().parse_args(argv)
        text = f"Hello, {args.name}!"
        if args.style == "loud":
            text = text.upper()
        if not args.quiet:
            for _ in range(args.times):
                print(text)
        return 0

    main(["Ada"])
    main(["Lin", "--times", "2", "--style", "loud"])
    print("exit code", main(["Sam", "-q"]))
    print(build_parser().parse_args(["Ada", "--times", "3"]))
    ''',
    [
        blanks('A tip calculator', [
            step('Read the bill as a `float`, and `--percent` as an `int` that is 10 unless given.',
                 ("lines[0] == '5.00 each'", 'type=float for bill, and default=10 for --percent.')),
            step('Add a switch `--round` that rounds the tip up.',
                 ("lines[1:] == ['8.00 each', '3.00 each']", 'action="store_true" makes args.round True when the switch is given.')),
        ], '''
        import argparse
        import math

        def main(argv):
            parser = argparse.ArgumentParser(prog="tip")
            parser.add_argument("bill", type=____)
            parser.add_argument("--percent", type=int, default=____)
            parser.add_argument("--people", type=int, default=1)
            parser.add_argument("--round", action="____")
            args = parser.parse_args(argv)
            tip = args.bill * args.percent / 100 / args.people
            if args.round:
                tip = math.ceil(tip)
            print(f"{tip:.2f} each")

        main(["50"])
        main(["80", "--percent", "20", "--people", "2"])
        main(["25", "--round"])
        ''', '''
        import argparse
        import math

        def main(argv):
            parser = argparse.ArgumentParser(prog="tip")
            parser.add_argument("bill", type=float)
            parser.add_argument("--percent", type=int, default=10)
            parser.add_argument("--people", type=int, default=1)
            parser.add_argument("--round", action="store_true")
            args = parser.parse_args(argv)
            tip = args.bill * args.percent / 100 / args.people
            if args.round:
                tip = math.ceil(tip)
            print(f"{tip:.2f} each")

        main(["50"])
        main(["80", "--percent", "20", "--people", "2"])
        main(["25", "--round"])
        '''),
        code('A to-do tool with subcommands', [
            step('In `build_parser()`, create a parser with required subcommands: `add TEXT`, with an option `--priority` (an `int`, 3 by default), and `list`.',
                 ("calls('add_subparsers')", 'commands = parser.add_subparsers(dest="command", required=True)'),
                 ("(lambda a: (a.command, a.text, a.priority))(call('build_parser').parse_args(['add', 'x', '--priority', '1'])) == ('add', 'x', 1)", 'add = commands.add_parser("add"), then add.add_argument(...) twice'),
                 ("call('build_parser').parse_args(['list']).command == 'list'", 'commands.add_parser("list")')),
            step('Write `main(argv, tasks)`. `add` appends `(priority, text)` to `tasks` and prints `added TEXT`.',
                 ("(lambda t: (call('main', ['add', 'tea'], t), t)[1])([]) == [(3, 'tea')]", 'args = build_parser().parse_args(argv), then check args.command')),
            step('`list` prints the tasks sorted by priority, one per line, such as `1 fix login`. Return 0 from `main`.',
                 ("lines == ['added buy tea', 'added fix login', '1 fix login', '3 buy tea']", 'for priority, text in sorted(tasks): print(priority, text)'),
                 ("call('main', ['list'], []) == 0", 'An exit code of 0 means that everything went well.')),
        ], '''
        import argparse

        # Write build_parser() and main(argv, tasks) here


        tasks = []
        main(["add", "buy tea"], tasks)
        main(["add", "fix login", "--priority", "1"], tasks)
        main(["list"], tasks)
        ''', '''
        import argparse

        def build_parser():
            parser = argparse.ArgumentParser(prog="todo")
            commands = parser.add_subparsers(dest="command", required=True)
            add = commands.add_parser("add", help="add a task")
            add.add_argument("text")
            add.add_argument("--priority", type=int, default=3)
            commands.add_parser("list", help="show all tasks")
            return parser

        def main(argv, tasks):
            args = build_parser().parse_args(argv)
            if args.command == "add":
                tasks.append((args.priority, args.text))
                print("added", args.text)
            else:
                for priority, text in sorted(tasks):
                    print(priority, text)
            return 0


        tasks = []
        main(["add", "buy tea"], tasks)
        main(["add", "fix login", "--priority", "1"], tasks)
        main(["list"], tasks)
        '''),
        predict('''
        import argparse

        parser = argparse.ArgumentParser()
        parser.add_argument("files", nargs="+")
        parser.add_argument("--dry-run", action="store_true")
        args = parser.parse_args(["a.txt", "b.txt", "--dry-run"])
        print(len(args.files), args.dry_run)
        ''', '2 True', ['3 True', '2 False', '1 True'], 'nargs="+" collects one or more values in a list. The dash in --dry-run becomes an underscore.'),
        choice('Why should main() take argv as a parameter?', 'Tests can call it with a list, without a real command line',
               ['argparse requires it', 'It makes the program start faster', 'It hides the options from users'], 'With argv=None, argparse uses the real command line.'),
    ], minutes=16)

DEEP_DIVES = {
    'Robust code': ([DECORATORS], [
        ('Decorator with settings', 'import functools\ndef repeat(times):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args):\n            return [func(*args) for _ in range(times)]\n        return wrapper\n    return decorator\n@repeat(2)\ndef hi(name):\n    return "hi " + name\nprint(hi("Ada"))', 'Three layers: settings, function, arguments.')]),
    'Modeling data': ([GENERICS, DESCRIPTORS], [
        ('Generic function', 'def first[T](items: list[T]) -> T:\n    return items[0]\nprint(first(["a", "b"]))', 'The result has the type of the items.'),
        ('Descriptor', 'class Upper:\n    def __set_name__(self, owner, name):\n        self.slot = "_" + name\n    def __get__(self, instance, owner):\n        return getattr(instance, self.slot)\n    def __set__(self, instance, value):\n        setattr(instance, self.slot, value.upper())\nclass Country:\n    code = Upper()\nc = Country()\nc.code = "bd"\nprint(c.code)', 'A property you can reuse.')]),
    'Testing': ([PATCHING], [
        ('patch', 'import random\nfrom unittest.mock import patch\nwith patch("random.randint", return_value=6):\n    print(random.randint(1, 6))', 'Patch the name where it is looked up.')]),
    'Performance': ([ALGORITHMS, PROFILING], [
        ('Recursion', 'def depth(x):\n    return 1 + max(map(depth, x), default=0) if isinstance(x, list) else 0\nprint(depth([1, [2, [3]]]))', 'A base case, plus a step towards it.'),
        ('Binary search', 'from bisect import bisect_left\nvalues = [2, 5, 8]\ni = bisect_left(values, 5)\nprint(i < len(values) and values[i] == 5)', 'Sorted data only. O(log n).')]),
    'Asynchronous Python': ([TASK_GROUPS], [
        ('Task group', 'import asyncio\nasync def double(n):\n    return n * 2\nasync with asyncio.TaskGroup() as group:\n    tasks = [group.create_task(double(n)) for n in (1, 2)]\nprint([t.result() for t in tasks])', 'If one task fails, the others are cancelled.'),
        ('Async generator', 'import asyncio\nasync def ticks(n):\n    for i in range(n):\n        await asyncio.sleep(0)\n        yield i\nprint([i async for i in ticks(3)])', 'Loop over it with async for.')]),
    'Design and packaging': ([ARCHITECTURE, COMMAND_LINE], [
        ('argparse', 'import argparse\nparser = argparse.ArgumentParser()\nparser.add_argument("name")\nparser.add_argument("--times", type=int, default=1)\nprint(parser.parse_args(["Ada", "--times", "2"]))', 'Positional arguments, options, and --help.')]),
}


def extend(chapters):
    """Add the deep dives to their chapters."""
    by_title = {item['title']: item for item in chapters}
    for title, (lessons, sheet) in DEEP_DIVES.items():
        by_title[title]['lessons'] += lessons
        by_title[title]['cheatsheet'] += sheet
    return chapters


EXTRAS = {
    'Decorators with arguments': extra([
        page('Worked example: a rate limiter', [
            '`limit(calls)` allows a function to run only a certain number of times. Every decorated function gets its own counter, because `decorator` runs once for each function.',
            'The counter is stored on the wrapper, `wrapper.used`, so that other code can read or reset it.',
        ], '''
        import functools

        class TooManyCalls(Exception):
            pass

        def limit(calls):
            def decorator(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    if wrapper.used >= calls:
                        raise TooManyCalls(f"{func.__name__} is limited to {calls} calls")
                    wrapper.used += 1
                    return func(*args, **kwargs)
                wrapper.used = 0
                return wrapper
            return decorator

        @limit(calls=2)
        def search(word):
            return f"results for {word}"

        @limit(calls=1)
        def upload(name):
            return f"uploaded {name}"

        for action in (lambda: search("tea"), lambda: upload("a.png"), lambda: search("mug"), lambda: search("pen")):
            try:
                print(action())
            except TooManyCalls as error:
                print("blocked:", error)
        search.used = 0
        print(search("pen"))
        '''),
        page('Going deeper: waiting longer each time', [
            'If a server is overloaded, retrying at once makes things worse. **Exponential backoff** doubles the wait after each failure: 1, 2, 4, 8 seconds. Real systems add a little random time, so that thousands of clients do not all come back at the same moment.',
            '`sleep` is a parameter here, so you can watch the waiting times without actually waiting. A test would do the same.',
            'A decorator can also work with and without brackets. If it receives the function directly, it applies itself straight away, as `shout` does below.',
        ], '''
        import functools
        import time

        def retry(times=4, first_wait=1, sleep=time.sleep):
            def decorator(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    for attempt in range(times):
                        try:
                            return func(*args, **kwargs)
                        except ConnectionError:
                            if attempt == times - 1:
                                raise
                            sleep(first_wait * 2 ** attempt)
                return wrapper
            return decorator

        @retry(sleep=lambda seconds: print("waiting", seconds, "s"))
        def always_down():
            raise ConnectionError("server is down")

        try:
            always_down()
        except ConnectionError as error:
            print("gave up:", error)

        def shout(func=None, *, mark="!"):
            if func is None:
                return lambda f: shout(f, mark=mark)
            return lambda *args: func(*args).upper() + mark

        @shout
        def one():
            return "plain"

        @shout(mark="?!")
        def two():
            return "with settings"

        print(one(), two())
        '''),
        page('Common mistakes', [
            '**Forgetting the brackets.** With `@retry` instead of `@retry(times=3)`, your function is taken for the first setting. The error appears only later, and looks strange.',
            '**Retrying everything.** A `TypeError` in your code will not go away. Retry only errors such as `ConnectionError` and `TimeoutError`.',
            '**Retrying something that must not happen twice**, such as a payment. Make sure first that repeating it does no harm.',
        ], '''
        def repeat(times):
            def decorator(func):
                def wrapper():
                    return [func() for _ in range(times)]
                return wrapper
            return decorator

        @repeat
        def wrong():
            return "hi"

        @repeat(2)
        def right():
            return "hi"

        print(right())
        try:
            wrong()
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('KlBPCzcQNU8', 'Decorators with arguments'),
        corey('FsAPt_9Bf3U', 'Decorators, dynamically alter the functionality of your functions'),
        docs('library/functools.html#functools.wraps', 'functools.wraps'),
        docs('glossary.html#term-decorator', 'glossary: decorator'),
        rp('primer-on-python-decorators', 'Primer on Python decorators'),
    ], search='python decorator with arguments retry'),

    'Generics, TypedDict, and Literal': extra([
        page('Worked example: a typed result', [
            'Some functions can fail in expected ways. This generic `Result[T]` holds either a value or an error message, and the type of the value is never lost.',
            '`parse_all` works for any type: pass `int` and you get numbers, pass `float` and you get decimals.',
        ], '''
        from collections.abc import Callable
        from dataclasses import dataclass

        @dataclass
        class Result[T]:
            value: T | None = None
            error: str = ""

        def parse[T](text: str, convert: Callable[[str], T]) -> Result[T]:
            try:
                return Result(value=convert(text))
            except ValueError:
                return Result(error=f"cannot read {text!r}")

        def parse_all[T](texts: list[str], convert: Callable[[str], T]) -> tuple[list[T], list[str]]:
            results = [parse(text, convert) for text in texts]
            good = [result.value for result in results if not result.error]
            return good, [result.error for result in results if result.error]

        print(parse("7", int))
        print(parse_all(["1", "x", "3"], int))
        print(parse_all(["1.5", "2"], float))
        '''),
        page('Going deeper: limits and narrowing', [
            'A type parameter can have a **bound**. `T: Shape` means "any type, as long as it is a Shape", so the function may use the methods of `Shape` and still returns the exact type you passed in.',
            'Type checkers also follow your `if` statements. After `if isinstance(value, str)`, the checker knows that `value` is a `str` inside the block. This is called **narrowing**.',
            '`assert_never` makes a checker complain if you forget a case, for example after adding a new value to a `Literal`.',
        ], '''
        from typing import Literal, assert_never

        class Shape:
            def __init__(self, area: float):
                self.area = area

        class Circle(Shape):
            def roll(self) -> str:
                return "rolling"

        def largest[T: Shape](shapes: list[T]) -> T:
            return max(shapes, key=lambda shape: shape.area)

        print(largest([Circle(3), Circle(9)]).roll())

        def size(value: str | list[str] | None) -> int:
            if value is None:
                return 0
            if isinstance(value, str):
                return len(value.strip())
            return sum(size(item) for item in value)

        print(size(" tea "), size(["a", "bcd"]), size(None))

        type Level = Literal["low", "high"]

        def color(level: Level) -> str:
            match level:
                case "low":
                    return "green"
                case "high":
                    return "red"
                case _:
                    assert_never(level)

        print(color("high"))
        '''),
        page('Common mistakes', [
            '**Using `Any` to silence the checker.** It switches off all checks for that value. Use `object` if you truly accept everything.',
            '**Believing that a `TypedDict` checks your data.** It does nothing at run time. Check data from outside yourself.',
            '**Using a type parameter only once.** In `def show[T](x: T) -> None`, `T` connects nothing. Plain `object` says the same.',
        ], '''
        from typing import Literal, TypedDict

        class User(TypedDict):
            name: str
            age: int

        user: User = {"name": 42}      # an editor marks this line, but Python runs it
        print(user)

        def sort(numbers: list[int], order: Literal["asc", "desc"]) -> list[int]:
            return sorted(numbers, reverse=order == "desc")

        print(sort([2, 3, 1], "descending"), "<- wrong order, and no error")
        '''),
    ], [
        video('Tech With Tim', 'QORvB-_mbZ0', 'Python typing, type hints and annotations'),
        arjan('dgBCEB2jVU0', '5 reasons why you should use type hints in Python'),
        docs('library/typing.html#generics', 'generics'),
        docs('library/typing.html#typing.TypedDict', 'TypedDict'),
        docs('library/typing.html#typing.Literal', 'Literal'),
        rp('python-type-checking', 'Python type checking (guide)'),
        ('article', 'mypy: type hints cheat sheet', 'https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html'),
    ], search='python generics typeddict literal typing'),

    'Descriptors and class hooks': extra([
        page('Worked example: a tiny form library', [
            '`Field` converts and checks every value. A `Form` subclass only lists its fields, much like a model in Django.',
            '`__init_subclass__` collects the fields of each form, so the general `__init__` in `Form` can fill in all of them.',
        ], '''
        class Field:
            def __init__(self, convert, check=lambda value: True):
                self.convert, self.check = convert, check

            def __set_name__(self, owner, name):
                self.name = name

            def __get__(self, instance, owner):
                return self if instance is None else instance.__dict__[self.name]

            def __set__(self, instance, value):
                value = self.convert(value)
                if not self.check(value):
                    raise ValueError(f"{self.name}: {value!r} is not allowed")
                instance.__dict__[self.name] = value

        class Form:
            def __init_subclass__(cls, **kwargs):
                super().__init_subclass__(**kwargs)
                cls.fields = [name for name, value in vars(cls).items() if isinstance(value, Field)]

            def __init__(self, **data):
                for name in self.fields:
                    setattr(self, name, data[name])

        class Signup(Form):
            name = Field(str.strip, check=bool)
            age = Field(int, check=lambda n: n >= 18)

        form = Signup(name="  Ada ", age="36")
        print(Signup.fields, form.name, form.age + 1)
        try:
            Signup(name="Kid", age="12")
        except ValueError as error:
            print(error)
        '''),
        page('Going deeper: how Python finds an attribute', [
            'For `thing.x`, Python looks in this order: a descriptor with `__set__` in the class, then the object’s own `__dict__`, then other attributes of the class. `__getattr__` is called only if all of those fail.',
            'Functions are descriptors too. That is how `self` works: `dog.bark` calls `bark.__get__(dog)`, which returns a method with `dog` already filled in.',
            '`functools.cached_property` is a descriptor without `__set__`. After the first use, the result sits in the object’s `__dict__` and is found there first.',
        ], '''
        import functools

        class Dog:
            def __init__(self, name):
                self.name = name

            def bark(self):
                return f"{self.name} barks"

            @functools.cached_property
            def pedigree(self):
                print("(looking up the pedigree)")
                return f"{self.name} of York"

            def __getattr__(self, name):
                return f"no attribute {name!r}"

        rex = Dog("Rex")
        print(Dog.__dict__["bark"].__get__(rex)())
        print(rex.pedigree)
        print(rex.pedigree)
        print(sorted(vars(rex)))
        print(rex.wings)
        '''),
        page('Common mistakes', [
            '**Storing the value on the descriptor.** There is only one descriptor for the whole class, so all objects would share one value. Store it on the instance.',
            '**Reaching for magic too early.** Descriptors and hooks are for libraries and repeated patterns. If a property or a plain function does the job, use that.',
        ], '''
        class Shared:
            def __get__(self, instance, owner):
                return self.value

            def __set__(self, instance, value):
                self.value = value              # wrong: on the descriptor

        class PerObject:
            def __set_name__(self, owner, name):
                self.name = name

            def __get__(self, instance, owner):
                return instance.__dict__[self.name]

            def __set__(self, instance, value):
                instance.__dict__[self.name] = value

        class Cat:
            bad = Shared()
            good = PerObject()

        tom, kit = Cat(), Cat()
        tom.bad, kit.bad = "tom", "kit"
        tom.good, kit.good = "tom", "kit"
        print(tom.bad, kit.bad)
        print(tom.good, kit.good)
        '''),
    ], [
        corey('jCzT9XFZ5bw', 'Python OOP 6: property decorators (the idea behind descriptors)'),
        docs('howto/descriptor.html', 'descriptor guide'),
        docs('reference/datamodel.html#object.__init_subclass__', '__init_subclass__'),
        docs('reference/datamodel.html#object.__set_name__', '__set_name__'),
        rp('python-descriptors', 'Python descriptors: an introduction'),
        rp('python-metaclasses', 'Python metaclasses'),
    ], search='python descriptors explained'),

    'Patching and test design': extra([
        page('Worked example: testing code that calls the web', [
            '`report` calls `fetch_json`, which would use the network. In the test, `patch.dict` and `patch.object` replace the parts we do not want to run.',
            'We test three situations that are hard to produce with a real server: a normal answer, an empty answer, and a failure.',
        ], '''
        import os
        from types import SimpleNamespace
        from unittest.mock import patch

        def fetch_json(url):
            raise RuntimeError("tests must not use the network")

        api = SimpleNamespace(fetch_json=fetch_json)

        def report(city):
            key = os.environ["WEATHER_KEY"]
            try:
                data = api.fetch_json(f"https://weather.example/{city}?key={key}")
            except TimeoutError:
                return "weather is not available"
            return f"{city}: {data['temp']} degrees" if data else f"{city}: no data"

        situations = [{"return_value": {"temp": 21}}, {"return_value": {}}, {"side_effect": TimeoutError}]
        with patch.dict(os.environ, {"WEATHER_KEY": "test-key"}):
            for situation in situations:
                with patch.object(api, "fetch_json", **situation) as fake:
                    print(report("Oslo"))
            print(fake.call_args.args[0])
        print("WEATHER_KEY" in os.environ)
        '''),
        page('Going deeper: how good are your tests?', [
            '**Coverage** tells you which lines your tests ran. On your computer, `pip install coverage`, then `coverage run -m pytest` and `coverage report`. Lines that never run are certainly not tested, but lines that do run may still be wrong.',
            'A stronger question is: *if I break the code, does a test fail?* That is **mutation testing**, and it is how this lab checks the tests you write. The example breaks a function in three ways and sees which changes the tests notice.',
            '**Property-based testing** checks rules instead of examples, such as "decoding what I encoded gives the original", with many random inputs. The library `hypothesis` does this very well.',
        ], '''
        import random

        def tests_pass(shipping):
            return shipping(10) == 5 and shipping(50) == 0 and shipping(49) == 5

        versions = {
            "original": lambda total: 0 if total >= 50 else 5,
            "wrong limit": lambda total: 0 if total > 50 else 5,
            "always free": lambda total: 0,
            "negative bug": lambda total: 0 if total >= 50 or total < 0 else 5,
        }
        for name, version in versions.items():
            print(f"{name}:", "tests pass" if tests_pass(version) else "caught")
        print("so no test covers negative totals yet")

        def encode(text):
            return [(ch, 1) for ch in text]

        def decode(pairs):
            return "".join(ch * n for ch, n in pairs)

        generator = random.Random(1)
        samples = ["".join(generator.choices("ab ", k=generator.randint(0, 8))) for _ in range(200)]
        print("property holds:", all(decode(encode(text)) == text for text in samples))
        '''),
        page('Common mistakes', [
            '**Patching the wrong place.** The module below has its own name for the function, so patching the original changes nothing.',
            '**Too many patches.** If a test needs five of them, the code has too many hidden dependencies. Pass them in instead.',
            '**Tests that pass only sometimes.** Random numbers, real time, and the network make tests unreliable. Control all three.',
        ], '''
        import math
        import sys
        import types
        from unittest.mock import patch

        shop = types.ModuleType("shop")
        exec("from math import sqrt\\ndef side(area):\\n    return sqrt(area)", shop.__dict__)
        sys.modules["shop"] = shop

        with patch("math.sqrt", return_value="fake"):
            print("patched math.sqrt:", shop.side(9))
        with patch("shop.sqrt", return_value="fake"):
            print("patched shop.sqrt:", shop.side(9))
        del sys.modules["shop"]
        '''),
    ], [
        corey('6tNS--WetLI', 'Unit testing with unittest (the last part covers mocking)'),
        fcc('cHYq1MRoyI0', 'Pytest tutorial, how to test Python code'),
        docs('library/unittest.mock.html#unittest.mock.patch', 'patch'),
        docs('library/unittest.mock.html#where-to-patch', 'where to patch'),
        rp('python-mock-library', 'Understanding the Python mock object library'),
    ], search='python mock patch where to patch'),

    'Recursion and binary search': extra([
        page('Worked example: following the calls', [
            'The indentation shows how deep we are. Every call waits for the one below it, and then the answers travel back up.',
            'The second function lists all the ways to arrange some letters. The idea: choose each letter as the first one, and let recursion arrange the rest.',
        ], '''
        def factorial(n, depth=0):
            pad = "  " * depth
            print(f"{pad}factorial({n})")
            result = 1 if n <= 1 else n * factorial(n - 1, depth + 1)
            print(f"{pad}-> {result}")
            return result

        factorial(3)

        def arrangements(letters):
            if len(letters) <= 1:
                return [letters]
            found = []
            for i, letter in enumerate(letters):
                for rest in arrangements(letters[:i] + letters[i + 1:]):
                    found.append(letter + rest)
            return found

        print(arrangements("abc"))
        '''),
        page('Going deeper: divide, sort, and search', [
            '**Merge sort** splits the list in half, sorts both halves, and merges them. Splitting gives about log n levels, each with n steps of work, so it is **O(n log n)**. Python’s own `sorted` is a highly tuned relative of it.',
            'Binary search can find more than positions. If a question is "no, no, no, yes, yes", it finds the **first yes**. Here we look for the smallest ship that can carry all the parcels in time, without trying every size.',
        ], '''
        def merge_sort(values):
            if len(values) <= 1:
                return values
            middle = len(values) // 2
            left, right = merge_sort(values[:middle]), merge_sort(values[middle:])
            merged = []
            while left and right:
                merged.append(left.pop(0) if left[0] <= right[0] else right.pop(0))
            return merged + left + right

        print(merge_sort([5, 2, 9, 1, 5, 6]))

        def days_needed(parcels, size):
            days, load = 1, 0
            for parcel in parcels:
                if load + parcel > size:
                    days, load = days + 1, 0
                load += parcel
            return days

        def smallest_ship(parcels, days):
            low, high, tries = max(parcels), sum(parcels), 0
            while low < high:
                middle = (low + high) // 2
                tries += 1
                if days_needed(parcels, middle) <= days:
                    high = middle            # big enough, but maybe not the smallest
                else:
                    low = middle + 1         # too small
            return low, tries

        size, tries = smallest_ship([3, 2, 2, 4, 1, 4], days=3)
        print("size", size, "found in", tries, "tries")
        '''),
        page('Common mistakes', [
            '**Forgetting to return the result of the recursive call.** The answer is found, and then lost on the way up.',
            '**Recursing too deeply.** Python stops after roughly 1,000 nested calls. For long chains, use a loop or your own stack. Both are shown below.',
            '**Binary search on unsorted data.** It gives wrong answers without any error.',
        ], '''
        def find_wrong(tree, name):
            if tree["name"] == name:
                return tree
            for child in tree["children"]:
                find_wrong(child, name)          # the result is thrown away

        def find(tree, name):
            stack = [tree]                       # our own stack: no depth limit
            while stack:
                node = stack.pop()
                if node["name"] == name:
                    return node
                stack.extend(node["children"])

        tree = {"name": "root", "children": [{"name": "leaf", "children": []}]}
        print(find_wrong(tree, "leaf"))
        print(find(tree, "leaf"))

        manager = {n: n + 1 for n in range(5000)}      # person n reports to person n + 1
        person, levels = 0, 0
        while person in manager:                       # a loop handles any depth
            person, levels = manager[person], levels + 1
        print("the boss is", levels, "levels up")
        '''),
    ], [
        fcc('IJDJ0kBx2LM', 'Recursion in programming, full course'),
        fcc('8hly31xKli0', 'Algorithms and data structures, full course for beginners'),
        docs('library/bisect.html', 'bisect'),
        docs('howto/sorting.html', 'sorting techniques'),
        rp('python-recursion', 'Recursion in Python: an introduction'),
        rp('binary-search-python', 'How to do a binary search in Python'),
        rp('sorting-algorithms-python', 'Sorting algorithms in Python'),
    ], search='recursion and binary search python'),

    'Profiling a real program': extra([
        page('Worked example: three rounds of improvement', [
            'We improve a word counter and count its steps after every change. All three versions give the same answer, and the check at the end proves it.',
            'Round 1 removes repeated work by using a dictionary. Round 2 uses `Counter`, where the loop runs in fast C code. Round 1 gives the big gain. Round 2 makes the code shorter too.',
        ], '''
        from collections import Counter

        text = "the cat saw the dog and the dog saw the cat run".split() * 20
        steps = 0

        def version_0(words):
            global steps
            result = {}
            for word in words:
                count = 0
                for other in words:
                    steps += 1
                    count += other == word
                result[word] = count
            return result

        def version_1(words):
            global steps
            result = {}
            for word in words:
                steps += 1
                result[word] = result.get(word, 0) + 1
            return result

        answers = []
        for version in (version_0, version_1):
            steps = 0
            answers.append(version(text))
            print(version.__name__, "took", f"{steps:,}", "steps")
        answers.append(dict(Counter(text)))
        print("all equal:", answers[0] == answers[1] == answers[2])
        '''),
        page('Going deeper: memory and fair timing', [
            'Speed is not everything. `tracemalloc` measures memory. Adding up a generator needs almost none, because the values never exist all at the same time.',
            'For fair timing, repeat the measurement and take the **minimum**. Other programs can only make your code slower, never faster, so the smallest value is the closest to the truth. `timeit.repeat` does this.',
            '`__slots__`, or `@dataclass(slots=True)`, makes objects smaller. It helps when you have millions of them.',
        ], '''
        import timeit
        import tracemalloc

        def peak_memory(func):
            tracemalloc.start()
            func()
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return peak

        with_list = peak_memory(lambda: sum([n * n for n in range(50_000)]))
        with_generator = peak_memory(lambda: sum(n * n for n in range(50_000)))
        print("the list needs over 100 times more memory:", with_list > 100 * with_generator)

        numbers, lookup = list(range(20_000)), set(range(20_000))
        slow = min(timeit.repeat(lambda: 19_999 in numbers, number=50, repeat=3))
        fast = min(timeit.repeat(lambda: 19_999 in lookup, number=50, repeat=3))
        print("the set is faster:", fast < slow)
        '''),
        page('Common mistakes', [
            '**Measuring with test data that is too small.** With 10 items, everything looks fast. Use realistic sizes.',
            '**Making code unreadable for a tiny gain.** Saving 0.1% of the time is not worth a bug.',
            '**Optimizing without tests.** Fast and wrong is worse than slow and right. Compare the old and new results, as below.',
        ], '''
        def unique_slow(items):
            result = []
            for item in items:
                if item not in result:
                    result.append(item)
            return result

        def unique_set(items):
            return list(set(items))

        def unique_dict(items):
            return list(dict.fromkeys(items))

        data = ["pear", "fig", "pear", "apple", "fig"]
        expected = unique_slow(data)
        print(expected)
        print("dict version is correct:", unique_dict(data) == expected)
        print("set version has the right items:", sorted(unique_set(data)) == sorted(expected))
        print("but a set does not promise to keep the order")
        '''),
    ], [
        video('mCoding', 'm_a0fN48Alw', 'Diagnose slow Python code'),
        docs('library/profile.html', 'the Python profilers'),
        docs('library/timeit.html', 'timeit'),
        docs('library/tracemalloc.html', 'tracemalloc'),
        rp('python-profiling', 'Profiling in Python: how to find performance bottlenecks'),
    ], search='python cprofile snakeviz tutorial'),

    'Task groups and async iteration': extra([
        page('Worked example: a live progress report', [
            'An async generator passes on every result as soon as it is ready, so the caller can show progress. `asyncio.as_completed` gives the tasks in the order in which they finish.',
            'The caller needs a simple `async for` and knows nothing about tasks.',
        ], '''
        import asyncio

        SIZES = {"movie": 3, "song": 1, "photo": 2}

        async def download(name):
            await asyncio.sleep(SIZES[name] * 0.03)
            return name

        async def download_all(names):
            jobs = [download(name) for name in names]
            for count, job in enumerate(asyncio.as_completed(jobs), start=1):
                yield count / len(names), await job

        async for progress, name in download_all(list(SIZES)):
            print(f"{progress:4.0%} {name}")
        '''),
        page('Going deeper: a connection pool', [
            'Opening a connection is slow, so programs keep a few open and share them. This is a **pool**. A queue holds the free connections, and `async with` makes sure that each one is returned, even after an error.',
            'Three tasks share two connections. The third waits until one of them is free. Database libraries work in exactly this way.',
            'You will also meet `asyncio.Lock`, which lets one task at a time into a block. You need it when a task reads a value, awaits something, and then writes the value back.',
        ], '''
        import asyncio
        from contextlib import asynccontextmanager

        class Pool:
            def __init__(self, size):
                self.free = asyncio.Queue()
                for number in range(1, size + 1):
                    self.free.put_nowait(f"connection {number}")

            @asynccontextmanager
            async def connect(self):
                connection = await self.free.get()
                try:
                    yield connection
                finally:
                    self.free.put_nowait(connection)

        pool = Pool(size=2)

        async def query(name):
            async with pool.connect() as connection:
                print(name, "uses", connection)
                await asyncio.sleep(0.02)

        async with asyncio.TaskGroup() as group:
            for name in ("ada", "lin", "sam"):
                group.create_task(query(name))
        print("free again:", pool.free.qsize())

        balance, lock = 0, asyncio.Lock()

        async def deposit(use_lock):
            global balance
            if use_lock:
                async with lock:
                    await deposit(False)
                return
            seen = balance
            await asyncio.sleep(0)
            balance = seen + 1

        for use_lock in (False, True):
            balance = 0
            await asyncio.gather(*(deposit(use_lock) for _ in range(5)))
            print("with a lock:" if use_lock else "without a lock:", balance)
        '''),
        page('Common mistakes', [
            '**Using the results inside the group.** The tasks are finished only after the `async with` block. Read `task.result()` below it.',
            '**Using `for` with an async generator.** It needs `async for`, and an ordinary `for` raises a `TypeError`.',
            '**Catching a group with plain `except ValueError`.** The errors are wrapped in an `ExceptionGroup`. Use `except*`.',
        ], '''
        import asyncio

        async def give(x):
            await asyncio.sleep(0)
            return x

        async with asyncio.TaskGroup() as group:
            task = group.create_task(give(5))
            print("inside, finished:", task.done())
        print("after, result:", task.result())

        async def numbers():
            yield 1

        try:
            for n in numbers():
                pass
        except TypeError:
            print("an async generator needs async for")

        async def bad():
            raise ValueError("broken")

        try:
            async with asyncio.TaskGroup() as group:
                group.create_task(bad())
        except ExceptionGroup as errors:
            print(type(errors).__name__, "with", len(errors.exceptions), "error")
        '''),
    ], [
        corey('oAkLSJNr5zY', 'AsyncIO, complete guide to asynchronous programming with animations'),
        video('Tech With Tim', 'Qb9s3UiMSTA', 'Asyncio in Python, full tutorial'),
        docs('library/asyncio-task.html#task-groups', 'task groups'),
        docs('reference/compound_stmts.html#the-async-for-statement', 'the async for statement'),
        docs('reference/compound_stmts.html#the-async-with-statement', 'the async with statement'),
        rp('async-io-python', 'Python’s asyncio: a hands-on walkthrough'),
    ], search='python asyncio taskgroup async generator'),

    'Layers: repository and service': extra([
        page('Worked example: cleaning up a script', [
            'The first function does everything: it looks after the data, applies the rules, and prints. You cannot test the rule without catching printed text.',
            'After the split, the rule is a method that returns a value. The last two lines test it with no input, no output, and no file.',
        ], '''
        def everything(stock, item, quantity):
            if item not in stock:
                print("unknown item")
            elif stock[item] < quantity:
                print("not enough")
            else:
                stock[item] -= quantity
                print("reserved")

        everything({"mug": 3}, "mug", 2)

        class OutOfStock(Exception):
            pass

        class Stock:                                # storage
            def __init__(self, items):
                self._items = dict(items)

            def count(self, item):
                return self._items.get(item, 0)

            def remove(self, item, quantity):
                self._items[item] -= quantity

        class Reservations:                         # rules
            def __init__(self, stock):
                self.stock = stock

            def reserve(self, item, quantity):
                if self.stock.count(item) < quantity:
                    raise OutOfStock(item)
                self.stock.remove(item, quantity)
                return self.stock.count(item)

        service = Reservations(Stock({"mug": 3}))
        assert service.reserve("mug", 2) == 1
        print("rule tested without any printing")
        '''),
        page('Going deeper: all or nothing', [
            'Moving money takes two changes. If the second fails, the first must be undone. A **unit of work** collects the changes and writes them all at once, or not at all.',
            'Here `with` starts the unit of work on a copy of the data. Only `commit()` copies the result back. Any error on the way leaves the original untouched.',
            'Databases call this a **transaction**. You will meet transactions again in the database lessons.',
        ], '''
        class UnitOfWork:
            def __init__(self, store):
                self.store = store

            def __enter__(self):
                self.accounts = dict(self.store)      # work on a copy
                return self

            def commit(self):
                self.store.update(self.accounts)

            def __exit__(self, *error):
                self.accounts = None                  # not committed? then it is gone

        def transfer(store, source, target, amount):
            with UnitOfWork(store) as work:
                work.accounts[source] -= amount
                if work.accounts[source] < 0:
                    raise ValueError(f"{source} does not have {amount}")
                work.accounts[target] += amount
                work.commit()

        bank = {"ada": 100, "lin": 20}
        transfer(bank, "ada", "lin", 30)
        print(bank)
        for source, target, amount in [("lin", "ada", 500), ("ada", "nobody", 10)]:
            try:
                transfer(bank, source, target, amount)
            except (ValueError, KeyError) as error:
                print(type(error).__name__, error, "->", bank)
        '''),
        page('Common mistakes', [
            '**Letting storage details leak out.** If the service sees JSON, SQL, or file paths, you cannot swap the storage any more.',
            '**A repository with rules in it.** The next repository would need a copy of them.',
            '**Layers for a 30-line script.** Start simple. Split the code when a second way of storing, showing, or testing it appears.',
        ], '''
        class LeakyRepository:
            def find(self, name):
                return '{"name": "ada", "age": "36"}'       # the caller has to know about JSON

        class CleanRepository:
            def find(self, name):
                import json
                data = json.loads('{"name": "ada", "age": "36"}')
                return {"name": data["name"], "age": int(data["age"])}

        def is_adult(repository, name):
            return repository.find(name)["age"] >= 18

        for repository in (LeakyRepository(), CleanRepository()):
            try:
                print(type(repository).__name__, is_adult(repository, "ada"))
            except TypeError:
                print(type(repository).__name__, "leaks raw text to the service")
        '''),
    ], [
        video('Next Day Video', 'DJtef410XaM', 'The clean architecture in Python (conference talk)'),
        arjan('2ejbLVkCndI', 'Dependency inversion vs dependency injection in Python'),
        docs('library/typing.html#typing.Protocol', 'typing.Protocol'),
        ('article', 'Architecture Patterns with Python (free online book): the repository pattern', 'https://www.cosmicpython.com/book/chapter_02_repository.html'),
        ('article', 'Martin Fowler: Repository', 'https://martinfowler.com/eaaCatalog/repository.html'),
        rp('solid-principles-python', 'SOLID design principles in Python'),
    ], search='python repository pattern service layer'),

    'Command-line programs with argparse': extra([
        page('Worked example: your own checks', [
            '`type=` accepts any function. If it raises `ArgumentTypeError`, argparse shows your message and stops with exit code 2.',
            'A failing parser raises `SystemExit`, which normally ends the program. Here we catch it, so that you can see what happened.',
        ], '''
        import argparse
        import contextlib
        import io

        def percentage(text):
            value = int(text.rstrip("%"))
            if not 0 <= value <= 100:
                raise argparse.ArgumentTypeError(f"{value} is not from 0 to 100")
            return value

        def run(argv):
            parser = argparse.ArgumentParser(prog="resize")
            parser.add_argument("file")
            parser.add_argument("--quality", type=percentage, default=80)
            errors = io.StringIO()
            try:
                with contextlib.redirect_stderr(errors):
                    args = parser.parse_args(argv)
            except SystemExit as stop:
                return f"exit {stop.code}: {errors.getvalue().splitlines()[-1]}"
            return f"{args.file} at {args.quality}%"

        print(run(["cat.jpg"]))
        print(run(["cat.jpg", "--quality", "95%"]))
        print(run(["cat.jpg", "--quality", "300"]))
        print(run([]))
        '''),
        page('Going deeper: one function for each subcommand', [
            '`set_defaults(run=function)` connects a subcommand to a function. `main` then simply calls `args.run(args)`, with no `if` chain.',
            'Good tools work well together. They print results to standard output and messages to standard error, and return 0 for success and another number for failure. `raise SystemExit(main())` passes that number to the shell.',
            'In a package, the `[project.scripts]` section of `pyproject.toml` turns `main` into a command you can type anywhere.',
        ], '''
        import argparse
        import sys

        def count(args):
            print(len(args.text.split()), "words")
            return 0

        def find(args):
            if args.word not in args.text:
                print("not found", file=sys.stderr)
                return 1
            print("found at", args.text.index(args.word))
            return 0

        def main(argv=None):
            parser = argparse.ArgumentParser(prog="words")
            commands = parser.add_subparsers(required=True)

            counter = commands.add_parser("count", help="count the words")
            counter.add_argument("text")
            counter.set_defaults(run=count)

            finder = commands.add_parser("find", help="find a word")
            finder.add_argument("word")
            finder.add_argument("text")
            finder.set_defaults(run=find)

            args = parser.parse_args(argv)
            return args.run(args)

        for argv in (["count", "to be or not"], ["find", "or", "to be or not"], ["find", "x", "to be"]):
            print("exit code", main(argv))
        '''),
        page('Common mistakes', [
            '**Using `type=bool`.** `bool("False")` is `True`, because the text is not empty. Use `action="store_true"`.',
            '**Doing all the work in `main()`.** Keep it short: read the arguments, call a function, print the result. Then the function can be tested and reused.',
            '**Putting passwords on the command line.** Other users can see them in the list of running programs. Read them from an environment variable.',
        ], '''
        import argparse

        wrong = argparse.ArgumentParser()
        wrong.add_argument("--backup", type=bool, default=True)
        print("wrong:", wrong.parse_args(["--backup", "False"]).backup)

        right = argparse.ArgumentParser()
        right.add_argument("--backup", action=argparse.BooleanOptionalAction, default=True)
        print("right:", right.parse_args(["--no-backup"]).backup, right.parse_args([]).backup)
        '''),
    ], [
        video('NeuralNine', '88pl8TuuKz0', 'Argument parsing with argparse in Python'),
        video('Johnny Metz', 'cdblJqEUDNo', 'Python tutorial: argparse'),
        docs('howto/argparse.html', 'argparse tutorial'),
        docs('library/argparse.html', 'argparse'),
        rp('command-line-interfaces-python-argparse', 'Build command-line interfaces with Python’s argparse'),
    ], search='python argparse subcommands tutorial'),
}
