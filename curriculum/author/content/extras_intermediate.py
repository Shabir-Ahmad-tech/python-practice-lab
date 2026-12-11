"""Extra Learn pages (worked example + common mistakes) and free resources for Intermediate Python."""

from dsl import extra, page
from resources import OOP_FULL, corey, cs50, docs, rp, w3

EXTRAS = {
    'enumerate() and zip()': extra([
        page('Worked example: marking a quiz', [
            'Three parallel lists — questions, answers, and guesses — are walked together with `zip`. Wrapping that in `enumerate(..., start=1)` adds a question number.',
            'Notice the brackets in `for number, (question, answer, guess) in ...`: each item from enumerate is a pair of (number, tuple-from-zip), and we unpack both levels at once.',
            '`score += guess == answer` works because `True` counts as 1 and `False` as 0.',
        ], '''
        questions = ["2 + 2", "3 * 3", "10 / 4"]
        answers = [4, 9, 2.5]
        guesses = [4, 6, 2.5]
        score = 0
        for number, (question, answer, guess) in enumerate(zip(questions, answers, guesses), start=1):
            mark = "right" if guess == answer else "wrong"
            score += guess == answer
            print(f"Q{number}: {question} = {guess} ({mark})")
        print(f"Score: {score}/{len(questions)}")
        '''),
        page('Common mistakes', [
            '**Uneven lists are silently cut short.** If the lengths must match, pass `strict=True` and Python raises a `ValueError` instead.',
            '**A zip (like map and filter) can only be used once.** The second `list(pairs)` is empty. Store the result in a list if you need it twice.',
        ], '''
        names = ["Ada", "Lin", "Sam"]
        ages = [36, 29]
        print(list(zip(names, ages)))
        try:
            list(zip(names, ages, strict=True))
        except ValueError as error:
            print("ValueError:", error)
        pairs = zip(names, ages)
        print(list(pairs))
        print(list(pairs))
        '''),
    ], [
        corey('jTYiNjvnHZY', 'Iterators and iterables, what they are and how they work'),
        docs('library/functions.html#enumerate', 'enumerate()'),
        docs('library/functions.html#zip', 'zip()'),
        rp('python-enumerate', 'Python enumerate(): simplify loops that need counters'),
        rp('python-zip-function', 'Using the Python zip() function for parallel iteration'),
        w3('ref_func_enumerate', 'enumerate()'),
    ], search='python enumerate and zip explained'),

    'List comprehensions': extra([
        page('Worked example: loop vs comprehension', [
            'The first half builds a list the long way: an empty list, a loop, an `if`, and `append`. The comprehension on the next line does exactly the same thing.',
            'To translate a loop, read it in this order: **what to add** (`w.upper()`), **the loop** (`for w in words`), **the filter** (`if len(w) > 2`).',
            'Two `for` clauses flatten a list of lists — read them left to right, just like nested loops.',
        ], '''
        words = ["Python", "is", "a", "joy", "to", "learn"]
        long_words = []
        for w in words:
            if len(w) > 2:
                long_words.append(w.upper())
        print(long_words)
        print([w.upper() for w in words if len(w) > 2])
        matrix = [[1, 2], [3, 4], [5, 6]]
        print([n for row in matrix for n in row])
        '''),
        page('Common mistakes', [
            '**Where the `if` goes**: a filter (`if` alone) goes at the end; a choice between two values (`if … else`) goes at the front.',
            '**Comprehensions are for building lists**, not for printing or other side effects — use a plain loop for those.',
            '**Readability first**: if a comprehension does not fit comfortably on one line, a loop is often better.',
        ], '''
        nums = [1, 2, 3, 4]
        print(["even" if n % 2 == 0 else "odd" for n in nums])
        print([n for n in nums if n % 2 == 0])
        try:
            eval("[n for n in nums if n % 2 == 0 else 0]")
        except SyntaxError as error:
            print("SyntaxError:", error.msg)
        for n in nums:
            print(n, end=" ")
        print()
        '''),
    ], [
        corey('3dt4OGnU5sM', 'Comprehensions, how they work and why you should use them'),
        docs('tutorial/datastructures.html#list-comprehensions', 'list comprehensions'),
        rp('list-comprehension-python', 'When to use a list comprehension in Python'),
        w3('python_lists_comprehension', 'list comprehension'),
    ], search='python list comprehension tutorial'),

    'Dictionary and set comprehensions': extra([
        page('Worked example: transforming a price list', [
            'Each comprehension here does one job: add VAT to every price, swap keys and values, and collect the distinct word lengths.',
            'The last line counts words with a dictionary comprehension. It works, but it is slow for big texts — `collections.Counter`, coming in the next chapter, is the better tool.',
        ], '''
        prices = {"tea": 3.5, "cake": 4.0, "scone": 2.75}
        with_vat = {item: round(p * 1.2, 2) for item, p in prices.items()}
        print(with_vat)
        print({p: item for item, p in prices.items()})
        sentence = "the cat sat on the mat"
        words = sentence.split()
        print(sorted({len(w) for w in words}))
        print(sorted({w: words.count(w) for w in set(words)}.items()))
        '''),
        page('Common mistakes', [
            '**Duplicate keys**: if two items produce the same key, the last one wins without any warning.',
            '**The colon decides the type**: braces with `key: value` make a dictionary, without a colon a set.',
        ], '''
        names = ["ada", "lin", "Ada"]
        print({n.lower(): n for n in names})
        print(sorted({n for n in names}))
        print({n: len(n) for n in names})
        print(type({n: 1 for n in names}).__name__, type({n for n in names}).__name__)
        '''),
    ], [
        corey('3dt4OGnU5sM', 'Comprehensions, how they work and why you should use them'),
        docs('tutorial/datastructures.html#dictionaries', 'dictionaries (including dict comprehensions)'),
        rp('python-dictionary-comprehension', 'Python dictionary comprehensions'),
        rp('python-sets', 'Sets in Python'),
    ], search='python dictionary comprehension set comprehension'),

    'Sorting with key, lambda, any, and all': extra([
        page('Worked example: ranking books', [
            'A key function can return a **tuple** to sort by several things: `(-rating, title)` sorts by rating, highest first, and breaks ties alphabetically.',
            '`min` and `max` take the same `key=`, and `any`/`all` answer yes-or-no questions about the whole list.',
        ], '''
        books = [
            {"title": "Ubik", "year": 1969, "rating": 4.3},
            {"title": "Emma", "year": 1815, "rating": 4.0},
            {"title": "Dune", "year": 1965, "rating": 4.3},
        ]
        for b in sorted(books, key=lambda b: (-b["rating"], b["title"])):
            print(b["rating"], b["title"])
        print("Oldest:", min(books, key=lambda b: b["year"])["title"])
        print(any(b["year"] < 1900 for b in books), all(b["rating"] >= 4 for b in books))
        '''),
        page('Common mistakes', [
            '**Capital letters sort first** by default. Use `key=str.lower` for alphabetical order.',
            '**Pass the function, do not call it**: `key=len`, not `key=len()`.',
            '**Name your lambdas with def instead**: `square = lambda n: n * n` works, but a `def` gives better error messages and a docstring.',
        ], '''
        names = ["bob", "Alice", "carol"]
        print(sorted(names))
        print(sorted(names, key=str.lower))
        print(sorted(names, key=len))
        try:
            sorted(names, key=len())
        except TypeError as error:
            print("TypeError:", error)

        def square(n):
            return n * n

        print(square(4))
        '''),
    ], [
        corey('D3JvDWO-BY4', 'Sorting lists, tuples, and objects'),
        docs('howto/sorting.html', 'sorting techniques (key functions)'),
        docs('library/functions.html#any', 'any() and all()'),
        rp('python-lambda', 'How to use Python lambda functions'),
        rp('any-python', 'How to use any() in Python'),
        w3('python_lambda', 'Python lambda'),
    ], search='python sorted key lambda tutorial'),

    'Importing modules': extra([
        page('Worked example: three ways to import', [
            '`import math` keeps names under their module (`math.gcd`) — clear about where things come from. `import random as rnd` shortens a long name. `from statistics import mean` brings in just what you need.',
            '`dir(module)` lists everything a module offers — a quick way to explore.',
            'Your own files are modules too. Code under `if __name__ == "__main__":` only runs when the file is run directly, not when it is imported.',
        ], '''
        import math
        import random as rnd
        from statistics import mean, median

        print(math.gcd(12, 18), math.factorial(5))
        rnd.seed(3)
        print(1 <= rnd.randint(1, 10) <= 10)
        print(mean([3, 5, 10]), median([3, 5, 10]))
        print([name for name in dir(math) if not name.startswith("_")][:6])
        print(__name__)
        '''),
        page('Common mistakes', [
            '**`from module import *`** dumps every name into your file, so readers cannot tell where `sqrt` came from, and names can clash. Import what you use.',
            '**Naming your own file `random.py` or `math.py`** hides the real module — then `import random` loads your file instead!',
            '**Typos in module names** raise `ModuleNotFoundError`.',
        ], '''
        from math import sqrt
        print(sqrt(9))
        try:
            import maths
        except ModuleNotFoundError as error:
            print("ModuleNotFoundError:", error)
        '''),
    ], [
        corey('CqvZ3vGoGs0', 'Import modules and exploring the standard library'),
        corey('sugvnHA7ElY', 'if __name__ == "__main__"'),
        docs('tutorial/modules.html', 'modules'),
        rp('python-import', 'Python import: advanced techniques and tips'),
        rp('python-modules-packages', 'Python modules and packages'),
        w3('python_modules', 'Python modules'),
        cs50(4),
    ], search='python import modules tutorial'),

    'random and statistics': extra([
        page('Worked example: simulating dice', [
            'Simulation answers questions that are hard to calculate: what does the total of two dice usually look like? Roll them 1,000 times and summarise.',
            'The seed makes the "random" rolls the same every run, so you can compare your results with someone else’s.',
            '`stdev` (standard deviation) measures how spread out the results are.',
        ], '''
        import random
        import statistics

        random.seed(2026)
        rolls = [random.randint(1, 6) + random.randint(1, 6) for _ in range(1000)]
        print("mean:", round(statistics.mean(rolls), 2))
        print("most common total:", statistics.mode(rolls))
        print("spread (stdev):", round(statistics.stdev(rolls), 2))
        print("lowest, highest:", min(rolls), max(rolls))
        '''),
        page('Common mistakes', [
            '**`random.shuffle` changes the list in place and returns `None`.** Do not assign its result.',
            '**`randint(a, b)` includes both ends**, unlike `range`.',
            '**Statistics on empty data** raises `StatisticsError` — check you have data first.',
        ], '''
        import random
        import statistics

        cards = ["A", "K", "Q"]
        result = random.shuffle(cards)
        print(result, sorted(cards))
        random.seed(1)
        print(sorted({random.randint(1, 3) for _ in range(50)}))
        try:
            statistics.mean([])
        except statistics.StatisticsError as error:
            print("StatisticsError:", error)
        '''),
    ], [
        corey('KzqSDvzOFNA', 'Generate random numbers and data using the random module'),
        docs('library/random.html', 'the random module'),
        docs('library/statistics.html', 'the statistics module'),
        rp('python-random', 'Generating random data in Python'),
        w3('module_statistics', 'the statistics module'),
        cs50(4),
    ], search='python random module tutorial'),

    'Dates and times': extra([
        page('Worked example: a course schedule', [
            '`timedelta(weeks=week)` steps forward one week at a time, so the loop prints four weekly session dates.',
            'Format codes: `%a` short weekday, `%d` day, `%b` short month. `isoformat()` gives the sortable `YYYY-MM-DD` form.',
        ], '''
        from datetime import date, timedelta

        start = date(2026, 3, 2)
        print("Sessions:")
        for week in range(4):
            session = start + timedelta(weeks=week)
            print(f"  {session:%a %d %b}")
        deadline = date(2026, 6, 30)
        print((deadline - start).days, "days to the deadline")
        print(start.isoformat(), start.strftime("%A"))
        '''),
        page('Common mistakes', [
            '**Invalid dates are rejected**: 30 February raises a `ValueError` — which is exactly what you want.',
            '**Comparing date strings** only works for the zero-padded ISO format. `"2026-10-01" < "2026-9-30"` gives the wrong answer; compare date objects instead.',
            '**The format must match the text exactly** in `strptime`.',
        ], '''
        from datetime import date, datetime

        try:
            date(2026, 2, 30)
        except ValueError as error:
            print("ValueError:", error)
        print("2026-10-01" < "2026-9-30")
        print(date(2026, 10, 1) < date(2026, 9, 30))
        try:
            datetime.strptime("03/01/2026", "%Y-%m-%d")
        except ValueError as error:
            print("ValueError:", error)
        print(datetime.strptime("03/01/2026", "%m/%d/%Y").date())
        '''),
    ], [
        corey('eirjjyP2qcQ', 'Datetime module: dates, times, timedeltas, and timezones'),
        docs('library/datetime.html', 'the datetime module'),
        rp('python-datetime', 'Using Python datetime to work with dates and times'),
        w3('python_datetime', 'Python dates'),
        cs50(4),
    ], search='python datetime timedelta tutorial'),

    'The collections module': extra([
        page('Worked example: analysing orders', [
            'A `namedtuple` makes each order readable: `o.item` instead of `o[1]`.',
            'A `Counter` can add up quantities, not just count items: `items[o.item] += o.qty`. A `defaultdict(list)` groups items by customer without any "if the key exists" checks.',
        ], '''
        from collections import Counter, defaultdict, namedtuple

        Order = namedtuple("Order", "customer item qty")
        orders = [Order("ada", "tea", 2), Order("lin", "cake", 1), Order("ada", "cake", 3), Order("sam", "tea", 1)]
        items = Counter()
        for o in orders:
            items[o.item] += o.qty
        print(items.most_common())
        by_customer = defaultdict(list)
        for o in orders:
            by_customer[o.customer].append(o.item)
        print(dict(by_customer))
        print(orders[0], orders[0].qty)
        '''),
        page('Common mistakes', [
            '**Reading a missing key from a defaultdict creates it.** Use `in` to check without creating.',
            '**Counters never raise KeyError** — a missing item counts as 0. Counters can even be added together.',
        ], '''
        from collections import Counter, defaultdict

        groups = defaultdict(list)
        print("x" in groups)
        groups["x"]
        print(dict(groups))
        c = Counter("hello")
        print(c["z"], c["l"])
        print(Counter("aab") + Counter("bc"))
        '''),
    ], [
        corey('GfxJYp9_nJA', 'Namedtuple, when and why you should use namedtuples'),
        docs('library/collections.html', 'the collections module'),
        rp('python-collections-module', 'Python’s collections: a buffet of specialized data types'),
        rp('python-counter', 'Python’s Counter'),
        rp('python-defaultdict', 'Using the Python defaultdict type'),
    ], search='python collections counter defaultdict'),

    'Classes and instances': extra([
        page('Worked example: pets', [
            'One class, many instances. Each `Pet` has its own `name`, `species`, and `age`, and a `describe` method that uses them.',
            'Changing one pet’s age does not affect the other — each instance keeps its own data.',
        ], '''
        class Pet:
            def __init__(self, name, species, age):
                self.name = name
                self.species = species
                self.age = age

            def describe(self):
                return f"{self.name} is a {self.age}-year-old {self.species}"

        pets = [Pet("Rex", "dog", 3), Pet("Tom", "cat", 5)]
        for pet in pets:
            print(pet.describe())
        pets[0].age += 1
        print(pets[0].describe(), "| Tom is still", pets[1].age)
        print(isinstance(pets[0], Pet), type(pets[1]).__name__)
        '''),
        page('Common mistakes', [
            '**Missing arguments**: `Pet()` fails if `__init__` needs a name.',
            '**Reading an attribute that was never set** raises `AttributeError`.',
            '**Class vs instance**: `Pet` is the blueprint; `Pet("Rex")` is one object built from it.',
        ], '''
        class Pet:
            def __init__(self, name):
                self.name = name

        try:
            Pet()
        except TypeError as error:
            print("TypeError:", error)
        p = Pet("Rex")
        try:
            print(p.age)
        except AttributeError as error:
            print("AttributeError:", error)
        print(Pet.__name__, p.name)
        '''),
    ], [
        corey('ZDa-Z5JzLYM', 'Python OOP 1: classes and instances'),
        OOP_FULL,
        docs('tutorial/classes.html#a-first-look-at-classes', 'a first look at classes'),
        rp('python-classes', 'Python classes: the power of object-oriented programming'),
        w3('python_classes', 'classes and objects'),
        cs50(8),
    ], search='python classes and objects tutorial'),

    'Methods and state': extra([
        page('Worked example: a thermostat with undo', [
            'The thermostat protects its own data: `set` refuses values out of range, and it remembers old targets so `undo` can restore them.',
            'Follow the state: start 20 → set 22 (history [20]) → 40 is refused → set 18 (history [20, 22]) → undo goes back to 22.',
        ], '''
        class Thermostat:
            def __init__(self, target=20):
                self.target = target
                self.history = []

            def set(self, value):
                if not 5 <= value <= 30:
                    print(f"  {value} is out of range; keeping {self.target}")
                    return
                self.history.append(self.target)
                self.target = value

            def undo(self):
                if self.history:
                    self.target = self.history.pop()

        t = Thermostat()
        t.set(22)
        t.set(40)
        t.set(18)
        t.undo()
        print(t.target, t.history)
        '''),
        page('Common mistakes', [
            '**A list defined in the class body is shared by every instance.** That is a class attribute. Create per-object data in `__init__` with `self`.',
        ], '''
        class Team:
            members = []

            def add(self, name):
                self.members.append(name)

        a, b = Team(), Team()
        a.add("Ada")
        print("shared:", b.members)

        class Team:
            def __init__(self):
                self.members = []

            def add(self, name):
                self.members.append(name)

        a, b = Team(), Team()
        a.add("Ada")
        print("separate:", b.members)
        '''),
    ], [
        corey('BJ-VvGyQxho', 'Python OOP 2: class variables'),
        corey('rq8cL2XMM5M', 'Python OOP 3: classmethods and staticmethods'),
        docs('tutorial/classes.html#a-first-look-at-classes', 'classes: instance objects and methods'),
        rp('python3-object-oriented-programming', 'Object-oriented programming in Python'),
        cs50(8),
    ], search='python class methods instance attributes'),

    'Special methods': extra([
        page('Worked example: comparable temperatures', [
            'With `__lt__` (less than), `min`, `max`, and `sorted` all work on your objects automatically.',
            '`__repr__` is used inside lists and for debugging; `__str__` is the friendly version `print` shows.',
        ], '''
        class Temperature:
            def __init__(self, celsius):
                self.celsius = celsius

            def __repr__(self):
                return f"Temperature({self.celsius})"

            def __str__(self):
                return f"{self.celsius:.1f} C"

            def __eq__(self, other):
                return self.celsius == other.celsius

            def __lt__(self, other):
                return self.celsius < other.celsius

        readings = [Temperature(21.5), Temperature(18), Temperature(25.25)]
        print(readings)
        print(min(readings), max(readings))
        print(sorted(readings))
        print(Temperature(18) == Temperature(18.0))
        '''),
        page('Common mistakes', [
            '**Without `__eq__`, `==` checks identity**: two separate objects with identical data are not equal.',
            '**`__repr__` and `__str__` must return a string**, not print one.',
        ], '''
        class Point:
            def __init__(self, x, y):
                self.x, self.y = x, y

        print(Point(1, 2) == Point(1, 2))

        class Point:
            def __init__(self, x, y):
                self.x, self.y = x, y

            def __eq__(self, other):
                return (self.x, self.y) == (other.x, other.y)

            def __repr__(self):
                return f"Point({self.x}, {self.y})"

        print(Point(1, 2) == Point(1, 2), [Point(1, 2)])
        '''),
    ], [
        corey('3ohzBxoFHAY', 'Python OOP 5: special (magic/dunder) methods'),
        corey('5cvM-crlDvg', 'str() vs repr()'),
        docs('reference/datamodel.html#special-method-names', 'special method names'),
        rp('python-repr-vs-str', 'When should you use .__repr__() vs .__str__()?'),
        rp('operator-function-overloading', 'Operator and function overloading in custom classes'),
    ], search='python dunder magic methods tutorial'),

    'Inheritance and super()': extra([
        page('Worked example: shapes', [
            '`Shape.describe` calls `self.area()`. Each subclass supplies its own `area`, so the same `describe` works for every shape — this is called **polymorphism**.',
            '`Square` builds on `Rectangle` (a square is a rectangle with equal sides), passing the side twice to `super().__init__`.',
        ], '''
        class Shape:
            def __init__(self, name):
                self.name = name

            def area(self):
                return 0

            def describe(self):
                return f"{self.name} with area {self.area():.2f}"

        class Rectangle(Shape):
            def __init__(self, width, height):
                super().__init__("rectangle")
                self.width, self.height = width, height

            def area(self):
                return self.width * self.height

        class Square(Rectangle):
            def __init__(self, side):
                super().__init__(side, side)
                self.name = "square"

        for shape in [Shape("blob"), Rectangle(2, 3), Square(4)]:
            print(shape.describe())
        print([cls.__name__ for cls in Square.__mro__])
        '''),
        page('Common mistakes', [
            '**Forgetting `super().__init__`** in a subclass means the parent’s setup never runs, so attributes such as `name` are missing.',
        ], '''
        class Animal:
            def __init__(self, name):
                self.name = name

        class Dog(Animal):
            def __init__(self, name, breed):
                self.breed = breed

        try:
            print(Dog("Rex", "collie").name)
        except AttributeError as error:
            print("AttributeError:", error)

        class Dog(Animal):
            def __init__(self, name, breed):
                super().__init__(name)
                self.breed = breed

        print(Dog("Rex", "collie").name)
        '''),
    ], [
        corey('RSl87lqOXDE', 'Python OOP 4: inheritance, creating subclasses'),
        docs('tutorial/classes.html#inheritance', 'inheritance'),
        rp('python-super', 'Supercharge your classes with super()'),
        rp('inheritance-composition-python', 'Inheritance and composition'),
        w3('python_inheritance', 'Python inheritance'),
        cs50(8),
    ], search='python inheritance super tutorial'),

    '*args and **kwargs': extra([
        page('Worked example: a flexible logger', [
            '`log` takes a level, then any number of message parts (`*messages`), an optional keyword-only `sep`, and any extra context (`**context`).',
            'The last call shows the reverse: `*values` spreads a tuple into positional arguments and `**details` spreads a dictionary into keyword arguments.',
        ], '''
        def log(level, *messages, sep=" ", **context):
            text = sep.join(str(m) for m in messages)
            extras = ", ".join(f"{k}={v}" for k, v in context.items())
            print(f"[{level}] {text}" + (f" ({extras})" if extras else ""))

        log("INFO", "server", "started")
        log("WARN", "disk", 91, "% full", sep="", host="web1")
        values = ("ERROR", "timeout")
        details = {"retry": 3}
        log(*values, **details)
        '''),
        page('Common mistakes', [
            '**Parameters after `*args` are keyword-only.** `f(1, 2, 3, 4)` puts every extra number into args; `b` can only be set with `b=`.',
            '**Giving the same parameter twice** (by position and by keyword) is a `TypeError`.',
        ], '''
        def f(a, *args, b=0, **kwargs):
            return a, args, b, kwargs

        print(f(1, 2, 3, b=4, c=5))
        print(f(1, 2, 3, 4))
        try:
            f(1, a=2)
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('9Os0o3wzS_I', 'Functions (including *args and **kwargs)'),
        docs('tutorial/controlflow.html#arbitrary-argument-lists', 'arbitrary argument lists'),
        docs('tutorial/controlflow.html#unpacking-argument-lists', 'unpacking argument lists'),
        rp('python-kwargs-and-args', 'Python args and kwargs: demystified'),
        w3('python_args_kwargs', '*args and **kwargs'),
    ], search='python args kwargs explained'),

    'Functions as values': extra([
        page('Worked example: unit converters', [
            'The converters live in a dictionary, so adding a new unit means adding one entry — no new `if` branch.',
            '`apply_twice` receives a function as an argument and calls it. Functions that take or return functions are called **higher-order functions**.',
        ], '''
        def to_f(c):
            return c * 9 / 5 + 32

        def to_k(c):
            return c + 273.15

        converters = {"F": to_f, "K": to_k}
        for unit, convert in converters.items():
            print(unit, [round(convert(c), 1) for c in (0, 21.5, 100)])

        def apply_twice(func, value):
            return func(func(value))

        print(apply_twice(to_f, 0))
        print(list(map(str.title, ["ada", "lin"])), list(filter(lambda n: n > 0, [-2, 3, 0, 7])))
        '''),
        page('Common mistakes', [
            '**`shout` vs `shout("hi")`**: the first is the function itself, the second is the value it returns.',
            '**`map` and `filter` are lazy and single-use.** Printing one shows an object, not results, and after one pass it is empty.',
        ], '''
        def shout(text):
            return text.upper()

        print(callable(shout), shout("hi"))
        numbers = map(int, ["1", "2"])
        print(type(numbers).__name__)
        print(list(numbers))
        print(list(numbers))
        '''),
    ], [
        corey('kr0mpwqttM0', 'Programming terms: first-class functions'),
        docs('library/functions.html#map', 'map()'),
        docs('library/functions.html#filter', 'filter()'),
        rp('python-map-function', 'Python’s map(): processing iterables without a loop'),
        rp('python-filter-function', 'Python’s filter(): extract values from iterables'),
        w3('ref_func_map', 'map()'),
    ], search='python first class functions map filter'),

    'Closures': extra([
        page('Worked example: discount factories', [
            '`make_discount(10)` returns a brand-new function that remembers `percent = 10`. Calling the factory again makes another function with its own value.',
            'Python stores the remembered values in the function’s `__closure__` — you can peek at them, as the last line does.',
        ], '''
        def make_discount(percent):
            def apply(price):
                return round(price * (1 - percent / 100), 2)
            return apply

        student = make_discount(10)
        staff = make_discount(25)
        for price in (20, 49.99):
            print(price, student(price), staff(price))
        print(student.__closure__[0].cell_contents)
        '''),
        page('Common mistakes', [
            '**Closures created in a loop all see the final value** of the loop variable, because they look it up when they run. Capture the current value with a default argument.',
        ], '''
        funcs = []
        for n in range(3):
            funcs.append(lambda: n)
        print([f() for f in funcs])
        funcs = []
        for n in range(3):
            funcs.append(lambda n=n: n)
        print([f() for f in funcs])
        '''),
    ], [
        corey('swU3c34d2NQ', 'Programming terms: closures'),
        corey('QVdf0LgmICw', 'Variable scope: the LEGB rule, global and nonlocal'),
        docs('reference/simple_stmts.html#the-nonlocal-statement', 'the nonlocal statement'),
        rp('inner-functions-what-are-they-good-for', 'Python inner functions: what are they good for?'),
        rp('python-closure', 'Python closures: common use cases and examples'),
    ], search='python closures explained'),

    'Decorators': extra([
        page('Worked example: a caching decorator', [
            '`remember` wraps a function with a cache: the first call computes the answer, later calls with the same argument return the stored one. `calls` shows how many real computations happened.',
            'The standard library already ships this idea as `functools.lru_cache`, which turns a slow recursive Fibonacci into an instant one.',
        ], '''
        import functools

        def remember(func):
            cache = {}

            @functools.wraps(func)
            def wrapper(n):
                if n not in cache:
                    cache[n] = func(n)
                return cache[n]
            return wrapper

        calls = 0

        @remember
        def slow_square(n):
            global calls
            calls += 1
            return n * n

        print([slow_square(n) for n in (3, 4, 3, 3, 4)], "computed", calls, "times")
        print(slow_square.__name__)

        @functools.lru_cache
        def fib(n):
            return n if n < 2 else fib(n - 1) + fib(n - 2)

        print(fib(80))
        '''),
        page('Common mistakes', [
            '**Forgetting to return the result** inside the wrapper makes every decorated function return `None`.',
            '**Forgetting `functools.wraps`** renames your function to "wrapper", which confuses error messages and documentation.',
        ], '''
        def broken(func):
            def wrapper(*args, **kwargs):
                func(*args, **kwargs)
            return wrapper

        @broken
        def add(a, b):
            return a + b

        print(add(2, 3))
        print(add.__name__)
        '''),
    ], [
        corey('FsAPt_9Bf3U', 'Decorators, dynamically alter the functionality of your functions'),
        corey('KlBPCzcQNU8', 'Decorators with arguments'),
        docs('library/functools.html#functools.wraps', 'functools.wraps'),
        docs('glossary.html#term-decorator', 'glossary: decorator'),
        rp('primer-on-python-decorators', 'Primer on Python decorators'),
        w3('python_decorators', 'Python decorators'),
    ], search='python decorators tutorial'),

    'Project: Library inventory manager': extra([
        page('Plan your classes', [
            'Before writing code, decide **what objects exist** and **what each one is responsible for**.',
            'A `Book` knows its own details and how many copies there are. A `Library` owns many books and answers questions about them: add, check out, what is available, which decades.',
            'The example sketches that design with empty method bodies. It runs — it just does not do anything yet. Grow it one method at a time and test each.',
        ], '''
        class Book:
            def __init__(self, title, author, year, copies=1):
                ...

        class Library:
            def __init__(self):
                self.books = {}

            def add(self, book): ...
            def checkout(self, title): ...
            def available(self): ...
            def by_decade(self): ...

        print("Library has", len(Library().books), "books so far")
        '''),
    ], [
        OOP_FULL,
        corey('ZDa-Z5JzLYM', 'Python OOP 1: classes and instances'),
        docs('tutorial/classes.html', 'classes'),
        rp('python3-object-oriented-programming', 'Object-oriented programming in Python'),
        cs50(8),
    ], search='python oop project inventory system'),
}
