r"""Professional Python, first half: robust code, modeling data, and testing."""

from dsl import blanks, chapter, choice, code, fix, lesson, order, predict, step

ROBUST = chapter(
    'Robust code',
    'Report problems clearly, record what your program does, and track down bugs methodically.',
    [
        lesson(
            'Designing your own exceptions',
            ['Create an exception class for your program', 'Group related errors under one parent', 'Keep the original cause with raise from'],
            [
                'A built-in `ValueError` says little about *your* program. Define your own with `class PaymentError(Exception): pass`, and callers can catch exactly that problem.',
                'Give related errors a shared parent. `except PaymentError` then catches every kind of payment problem, while `except CardDeclined` catches only one.',
                'When one error leads to another, write `raise ConfigError("...") from error`. Python keeps the original in `__cause__`, so nobody loses the real reason.',
            ],
            '''
            class PaymentError(Exception):
                """Something went wrong with a payment."""

            class CardDeclined(PaymentError):
                pass

            class LimitExceeded(PaymentError):
                def __init__(self, amount, limit):
                    super().__init__(f"{amount} is over the limit of {limit}")
                    self.amount = amount

            def pay(amount, card="ok"):
                if card == "expired":
                    raise CardDeclined("card has expired")
                if amount > 500:
                    raise LimitExceeded(amount, 500)
                return f"paid {amount}"

            for args in [(20,), (20, "expired"), (900,)]:
                try:
                    print(pay(*args))
                except PaymentError as error:
                    print(type(error).__name__, "-", error)
            ''',
            [
                code('Errors for a login form', [
                    step('Define `SignupError(Exception)` and two subclasses of it: `NameTaken` and `WeakPassword`.',
                         ("issubclass(var('NameTaken'), var('SignupError')) and issubclass(var('WeakPassword'), var('SignupError'))", 'class NameTaken(SignupError): pass'),
                         ("issubclass(var('SignupError'), Exception)", 'SignupError itself should inherit from Exception.')),
                    step('Define `sign_up(name, password)`. Raise `NameTaken` if the name is in `USERS` and `WeakPassword` if the password has fewer than 8 characters. Otherwise add the name to `USERS`.',
                         (r"has(r'raise\s+NameTaken') and has(r'raise\s+WeakPassword')", 'Use raise NameTaken(...) and raise WeakPassword(...).'),
                         ("(call('sign_up', 'checker', 'longenough'), 'checker' in var('USERS'))[1]", 'When both checks pass: USERS.add(name)')),
                    step('Try every pair in `attempts` and print either `NAME ok` or `NAME` followed by the error’s class name. Use one `except` clause.',
                         ("lines[-3:] == ['ada NameTaken', 'lin WeakPassword', 'sam ok']", 'except SignupError as error: print(name, type(error).__name__)'),
                         ("count(r'\\bexcept\\b') == 1", 'Catching the parent class SignupError handles both errors.')),
                ], '''
                USERS = {"ada"}
                attempts = [("ada", "longenough"), ("lin", "short"), ("sam", "correct-horse")]
                ''', '''
                USERS = {"ada"}
                attempts = [("ada", "longenough"), ("lin", "short"), ("sam", "correct-horse")]

                class SignupError(Exception):
                    pass

                class NameTaken(SignupError):
                    pass

                class WeakPassword(SignupError):
                    pass

                def sign_up(name, password):
                    if name in USERS:
                        raise NameTaken(f"{name} is already in use")
                    if len(password) < 8:
                        raise WeakPassword("use at least 8 characters")
                    USERS.add(name)

                for name, password in attempts:
                    try:
                        sign_up(name, password)
                        print(name, "ok")
                    except SignupError as error:
                        print(name, type(error).__name__)
                '''),
                blanks('Keep the cause', [
                    step('When the port is not a number, raise `ConfigError` and keep the `ValueError` as its cause.',
                         ("lines[0] == 'bad port: eighty'", 'Raise ConfigError with the message f"bad port: {text}".'),
                         ("lines[1] == 'caused by ValueError'", 'Finish the raise line with: from error')),
                ], '''
                class ConfigError(Exception):
                    pass

                def read_port(text):
                    try:
                        return int(text)
                    except ValueError as error:
                        raise ____(f"bad port: {text}") ____ error

                try:
                    read_port("eighty")
                except ConfigError as error:
                    print(error)
                    print("caused by", type(error.__cause__).__name__)
                ''', '''
                class ConfigError(Exception):
                    pass

                def read_port(text):
                    try:
                        return int(text)
                    except ValueError as error:
                        raise ConfigError(f"bad port: {text}") from error

                try:
                    read_port("eighty")
                except ConfigError as error:
                    print(error)
                    print("caused by", type(error.__cause__).__name__)
                '''),
                predict('''
                class AppError(Exception): pass
                class NotFound(AppError): pass

                try:
                    raise NotFound("page")
                except AppError as error:
                    print("app", error)
                except NotFound as error:
                    print("missing", error)
                ''', 'app page', ['missing page', 'app page\nmissing page', 'page'], 'The first matching clause wins, and a NotFound is an AppError. Put the specific clause first.'),
                choice('Why give all errors of a library one shared parent class?', 'Callers can catch them all with a single except clause',
                       ['Python requires it', 'It makes raising faster', 'It stops errors from being raised'], 'Callers still have the choice of catching one specific subclass.'),
            ], minutes=12),
        lesson(
            'Logging instead of print',
            ['Use the five log levels', 'Set the level and format once', 'Log exceptions with their details'],
            [
                '`print` is for your program’s output. For messages about what the program is *doing*, use the `logging` module: each message has a **level**, and you decide in one place which levels you want to see.',
                'The levels are `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`. With `level=logging.INFO`, debug messages are skipped.',
                'Create one logger per file with `logging.getLogger(__name__)`, and call `logging.basicConfig(...)` once at the start of the program. Here we send the log to `sys.stdout` so that you can see it; `force=True` replaces any earlier set-up.',
            ],
            '''
            import logging
            import sys

            logging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True,
                                format="%(levelname)s %(name)s: %(message)s")
            log = logging.getLogger("shop")

            def checkout(cart):
                log.debug("cart is %s", cart)
                if not cart:
                    log.warning("empty cart")
                    return 0
                total = sum(cart.values())
                log.info("sold %d items for %.2f", len(cart), total)
                return total

            checkout({"tea": 3.5, "mug": 8})
            checkout({})
            ''',
            [
                blanks('Pick the right level', [
                    step('Show messages from `WARNING` upwards only.',
                         ("not any('starting' in line for line in lines)", 'level=logging.WARNING hides INFO and DEBUG messages.')),
                    step('Report the low disk as a warning and the failed backup as an error.',
                         ("lines == ['WARNING disk 91% full', 'ERROR backup failed']", 'Use log.warning(...) and log.error(...).')),
                ], '''
                import logging
                import sys

                logging.basicConfig(level=logging.____, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")
                log = logging.getLogger("backup")

                log.info("starting")
                log.____("disk %d%% full", 91)
                log.____("backup failed")
                ''', '''
                import logging
                import sys

                logging.basicConfig(level=logging.WARNING, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")
                log = logging.getLogger("backup")

                log.info("starting")
                log.warning("disk %d%% full", 91)
                log.error("backup failed")
                '''),
                code('An importer that keeps going', [
                    step('Define `load_prices(rows)` that returns a dictionary of name to `float` price for the rows that are valid, such as `"tea=3.5"`.',
                         ("call('load_prices', ['tea=3.5', 'mug=8']) == {'tea': 3.5, 'mug': 8.0}", 'name, _, price = row.partition("="), then prices[name] = float(price)')),
                    step('When a price cannot be converted, log a warning `skipped ROW` and carry on with the next row.',
                         ("call('load_prices', ['tea=3.5', 'mug=?']) == {'tea': 3.5}", 'Put try/except ValueError inside the loop, around the conversion.'),
                         ("'WARNING skipped mug=?' in lines", 'log.warning("skipped %s", row)')),
                    step('At the end, log an info message `loaded N prices`. Call the function with `rows`.',
                         ("lines[-1] == 'INFO loaded 2 prices'", 'log.info("loaded %d prices", len(prices))')),
                ], '''
                import logging
                import sys

                logging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")
                log = logging.getLogger("importer")
                rows = ["tea=3.5", "mug=?", "pen=1.2"]
                ''', '''
                import logging
                import sys

                logging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")
                log = logging.getLogger("importer")
                rows = ["tea=3.5", "mug=?", "pen=1.2"]

                def load_prices(rows):
                    prices = {}
                    for row in rows:
                        name, _, price = row.partition("=")
                        try:
                            prices[name] = float(price)
                        except ValueError:
                            log.warning("skipped %s", row)
                    log.info("loaded %d prices", len(prices))
                    return prices

                load_prices(rows)
                '''),
                predict('''
                import logging, sys
                logging.basicConfig(level=logging.ERROR, stream=sys.stdout, force=True, format="%(message)s")
                logging.info("one")
                logging.warning("two")
                logging.critical("three")
                ''', 'three', ['two\nthree', 'one\ntwo\nthree', 'one'], 'Only ERROR and higher are shown, and CRITICAL is higher than ERROR.'),
                choice('Inside an except block, what does log.exception("failed") do?', 'Logs the message at ERROR level together with the traceback',
                       ['Raises the exception again', 'Hides the exception from the log', 'Stops the program'], 'It is the easiest way to keep all the details of an error you have caught.'),
            ], minutes=11),
        lesson(
            'Debugging methodically',
            ['Follow a method instead of guessing', 'Inspect values with f"{x=}" and breakpoint()', 'Recognise classic Python bugs'],
            [
                'Good debugging is a small experiment: **reproduce** the bug with the smallest input you can, make a **guess**, **check** that one guess, and only then fix it.',
                '`print(f"{total=}")` shows a name and its value. On your own computer, `breakpoint()` pauses the program so that you can look around: `n` runs the next line, `p name` prints a value, `c` continues, and `q` quits.',
                'Read a traceback from the bottom up. The last line says *what* went wrong, and the lines above it say *where*.',
            ],
            '''
            def average(numbers):
                total = 0
                for number in numbers:
                    total += number
                    print(f"{number=} {total=}")
                return total / len(numbers)

            print(f"{average([4, 8])=}")

            def add_tag(tag, tags=[]):
                tags.append(tag)
                return tags

            print(add_tag("new"))
            print(add_tag("sale"), "<- where did the first tag come from?")
            ''',
            [
                fix('The list that remembers', [
                    step('Each call to `add_tag` without a list should start with an empty one. Fix the default value.',
                         ("call('add_tag', 'a') == ['a'] and call('add_tag', 'b') == ['b']", 'A default value is created once, when def runs. Use tags=None and create the list inside.')),
                    step('Adding to a list you pass in must still work.',
                         ("call('add_tag', 'b', ['a']) == ['a', 'b']", 'if tags is None: tags = []')),
                ], '''
                def add_tag(tag, tags=[]):
                    tags.append(tag)
                    return tags

                print(add_tag("new"))
                print(add_tag("sale"))
                ''', '''
                def add_tag(tag, tags=None):
                    if tags is None:
                        tags = []
                    tags.append(tag)
                    return tags

                print(add_tag("new"))
                print(add_tag("sale"))
                '''),
                fix('Skipped items and a wrong total', [
                    step('`drop_negatives` misses some values. Find out why, and make it return a new list without changing the original.',
                         ("call('drop_negatives', [1, -2, -3, 4]) == [1, 4]", 'Removing from a list while looping over it skips the next item. Build a new list instead.'),
                         ("(lambda data: (call('drop_negatives', data), data)[1] == [1, -2])([1, -2])", 'Return a new list and leave the original alone.')),
                    step('`last_three_total` should add up the last three values.',
                         ("call('last_three_total', [10, 1, 2, 3]) == 6", 'Print the slice with f"{values[-3:-1]=}". The end of a slice is not included.')),
                ], '''
                def drop_negatives(values):
                    for value in values:
                        if value < 0:
                            values.remove(value)
                    return values

                def last_three_total(values):
                    return sum(values[-3:-1])

                print(drop_negatives([1, -2, -3, 4]))
                print(last_three_total([10, 1, 2, 3]))
                ''', '''
                def drop_negatives(values):
                    return [value for value in values if value >= 0]

                def last_three_total(values):
                    return sum(values[-3:])

                print(drop_negatives([1, -2, -3, 4]))
                print(last_three_total([10, 1, 2, 3]))
                '''),
                predict('''
                row = [0] * 2
                grid = [row] * 2
                grid[0][0] = 5
                print(grid)
                ''', '[[5, 0], [5, 0]]', ['[[5, 0], [0, 0]]', '[[5, 5], [0, 0]]', '[[0, 0], [0, 0]]'], 'Both rows are the same list object. Use [[0] * 2 for _ in range(2)] instead.'),
                choice('A report is wrong for one customer out of 5,000. What is the best first step?', 'Reproduce the problem with just that customer’s data',
                       ['Rewrite the report', 'Change lines until the result looks right', 'Add try/except around the code'], 'A small case that fails every time makes every later step quicker.'),
            ], minutes=12),
    ],
    [
        ('How do you define your own exception?', 'class AppError(Exception): pass', ['def AppError(): raise', 'AppError = raise Exception', 'exception AppError: pass'], 'An exception is a class that inherits from Exception.'),
        ('What does this code print?', 'caught B', ['caught A', 'B', 'An error'], 'B is a subclass of A, so except A catches it.', 'class A(Exception): pass\nclass B(A): pass\ntry:\n    raise B("B")\nexcept A as error:\n    print("caught", error)'),
        ('What does "raise NewError() from error" do?', 'Keeps the original error as the cause of the new one', ['Raises both errors at once', 'Hides the original error', 'Runs the code again'], 'The original is stored in __cause__ and shown in the traceback.'),
        ('What does this code print?', 'KeyError', ['ValueError', 'None', 'LookupError'], '__cause__ holds the original exception.', 'try:\n    try:\n        {}["x"]\n    except KeyError as error:\n        raise ValueError("no x") from error\nexcept ValueError as error:\n    print(type(error.__cause__).__name__)'),
        ('Which messages are shown with level=logging.WARNING?', 'WARNING, ERROR, and CRITICAL', ['Only WARNING', 'DEBUG, INFO, and WARNING', 'All of them'], 'The level is a minimum.'),
        ('What does this code print?', 'INFO hi', ['hi', 'DEBUG hi', 'INFO'], 'The format puts the level name in front of the message.', 'import logging, sys\nlogging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")\nlogging.info("hi")'),
        ('What does this code print?', 'n=3', ['3', 'n', '{n=3}'], 'The = inside an f-string shows the expression and its value.', 'n = 3\nprint(f"{n=}")'),
        ('What does this code print?', '[1, 2]', ['[2]', '[1]', '[1] [2]'], 'The default list is created once and shared between calls.', 'def add(x, items=[]):\n    items.append(x)\n    return items\nadd(1)\nprint(add(2))'),
        ('Where in a traceback do you find what went wrong?', 'On the last line', ['On the first line', 'In the middle', 'In the file name'], 'The last line has the error type and message. The lines above show the path to it.'),
        ('Why is a bare "except: pass" dangerous?', 'It hides every error, including bugs you did not expect', ['It is a syntax error', 'It slows the program down', 'It only works inside functions'], 'Catch the specific errors you can deal with, and log the rest.'),
    ],
    [
        ('Own exceptions', 'class AppError(Exception): pass\nclass NotFound(AppError): pass\ntry:\n    raise NotFound("user 7")\nexcept AppError as error:\n    print(type(error).__name__, error)', 'A shared parent lets callers catch them all.'),
        ('raise from', 'class ConfigError(Exception): pass\ntry:\n    try:\n        int("x")\n    except ValueError as error:\n        raise ConfigError("bad number") from error\nexcept ConfigError as error:\n    print(repr(error.__cause__))', 'Keeps the original reason.'),
        ('Logging', 'import logging, sys\nlogging.basicConfig(level=logging.INFO, stream=sys.stdout, force=True, format="%(levelname)s %(message)s")\nlogging.getLogger("app").info("ready")', 'DEBUG < INFO < WARNING < ERROR < CRITICAL.'),
        ('Inspect values', 'price, count = 3, 4\nprint(f"{price * count=}")', 'On your computer, breakpoint() pauses the program.'),
        ('Safe default', 'def add(x, items=None):\n    items = [] if items is None else items\n    items.append(x)\n    return items\nprint(add(1), add(2))', 'Never use a list or dictionary as a default value.'),
    ],
)

MODELING = chapter(
    'Modeling data',
    'Describe your data precisely with type hints, dataclasses, enums, and properties.',
    [
        lesson(
            'Type hints',
            ['Annotate parameters, return values, and variables', 'Describe collections and optional values', 'Know what hints do and do not do'],
            [
                '**Type hints** say which types you expect: `def area(width: float, height: float) -> float:`. Editors use them to complete your code and point out mistakes as you type.',
                'Describe what is inside a collection with square brackets: `list[str]`, `dict[str, float]`, `tuple[int, int]`. Write `str | None` for a value that may be missing.',
                'Python does **not** check hints when the program runs. A separate tool such as `mypy` or your editor does that. You still need to validate data from users.',
            ],
            '''
            def find_price(prices: dict[str, float], name: str) -> float | None:
                return prices.get(name)

            def total(names: list[str], prices: dict[str, float]) -> float:
                result = 0.0
                for name in names:
                    price = find_price(prices, name)
                    if price is not None:
                        result += price
                return result

            menu: dict[str, float] = {"tea": 2.5, "cake": 4.0}
            print(total(["tea", "cake", "soup"], menu))
            print(total.__annotations__["return"])

            def double(n: int) -> int:
                return n * 2

            print(double("ha"), "<- not checked when the program runs")
            ''',
            [
                code('Annotate a small module', [
                    step('Add hints to `initials`: it takes a `str` and returns a `str`.',
                         ("var('initials').__annotations__ == {'name': str, 'return': str}", 'def initials(name: str) -> str:')),
                    step('Add hints to `longest`: it takes a list of strings and returns a string, or `None` for an empty list.',
                         ("var('longest').__annotations__.get('words') == list[str]", 'words: list[str]'),
                         ("var('longest').__annotations__.get('return') == (str | None)", '-> str | None')),
                    step('Write `count_words(text)` with full hints. It returns a dictionary that maps each word to how often it appears.',
                         ("var('count_words').__annotations__ == {'text': str, 'return': dict[str, int]}", 'def count_words(text: str) -> dict[str, int]:'),
                         ("call('count_words', 'a b a') == {'a': 2, 'b': 1}", 'counts[word] = counts.get(word, 0) + 1')),
                ], '''
                def initials(name):
                    return "".join(part[0] for part in name.split())

                def longest(words):
                    return max(words, key=len) if words else None

                # Write count_words here
                ''', '''
                def initials(name: str) -> str:
                    return "".join(part[0] for part in name.split())

                def longest(words: list[str]) -> str | None:
                    return max(words, key=len) if words else None

                def count_words(text: str) -> dict[str, int]:
                    counts: dict[str, int] = {}
                    for word in text.split():
                        counts[word] = counts.get(word, 0) + 1
                    return counts

                print(initials("Ada Lovelace"), longest(["a", "abc"]), count_words("a b a"))
                '''),
                predict('''
                def repeat(text: str, times: int) -> str:
                    return text * times

                print(repeat(3, 4))
                ''', '12', ['3333', 'A TypeError', '34'], 'Hints are not enforced, so Python simply computes 3 * 4.'),
                choice('Which hint fits a function that returns a user’s name, or nothing when the user is unknown?', 'str | None',
                       ['str', 'None', 'list[str]'], 'It reminds every caller to deal with the None case.'),
            ], minutes=10),
        lesson(
            'Dataclasses',
            ['Replace boilerplate classes with @dataclass', 'Use defaults and field(default_factory=...)', 'Validate, freeze, and order your data'],
            [
                '`@dataclass` writes the repetitive methods for you. List the fields with their types, and you get `__init__`, `__repr__`, and `__eq__` for free.',
                'For a list or dictionary as a default, write `field(default_factory=list)`, so that every object gets its own. Check values in `__post_init__`, which runs straight after the generated `__init__`.',
                '`@dataclass(frozen=True)` makes objects that cannot be changed and can be used as dictionary keys. `order=True` adds `<` and `>`, comparing the fields from top to bottom.',
            ],
            '''
            from dataclasses import dataclass, field, replace

            @dataclass
            class Order:
                customer: str
                items: list[str] = field(default_factory=list)
                discount: float = 0.0

                def __post_init__(self):
                    if not 0 <= self.discount < 1:
                        raise ValueError("discount must be from 0 up to 1")

            first = Order("Ada")
            first.items.append("tea")
            print(first)
            print(Order("Ada") == Order("Ada"), Order("Lin").items)

            @dataclass(frozen=True, order=True)
            class Version:
                major: int
                minor: int

            print(max(Version(1, 9), Version(2, 0)), replace(Version(1, 9), minor=10))
            ''',
            [
                blanks('From class to dataclass', [
                    step('Turn `Product` into a dataclass.',
                         ("hasattr(var('Product'), '__dataclass_fields__')", 'Import dataclass and write @dataclass above the class.')),
                    step('Give `tags` a new empty list for every product.',
                         ("(lambda P: P('a', 1).tags == [] and P('a', 1).tags is not P('b', 1).tags)(var('Product'))", 'tags: list[str] = field(default_factory=list)')),
                    step('Check the printed result.',
                         ("lines == [\"Product(name='mug', price=8.0, tags=['new'])\", 'True']", 'The repr and == are generated by @dataclass.')),
                ], '''
                from dataclasses import dataclass, field

                @____
                class Product:
                    name: str
                    price: float
                    tags: list[str] = field(____=list)

                mug = Product("mug", 8.0)
                mug.tags.append("new")
                print(mug)
                print(Product("pen", 1.2) == Product("pen", 1.2))
                ''', '''
                from dataclasses import dataclass, field

                @dataclass
                class Product:
                    name: str
                    price: float
                    tags: list[str] = field(default_factory=list)

                mug = Product("mug", 8.0)
                mug.tags.append("new")
                print(mug)
                print(Product("pen", 1.2) == Product("pen", 1.2))
                '''),
                code('Line items and invoices', [
                    step('Define a **frozen** dataclass `LineItem` with `name: str`, `price: float`, and `quantity: int = 1`.',
                         ("call('LineItem', 'pen', 1.5).quantity == 1 and var('LineItem').__dataclass_params__.frozen", 'Write @dataclass(frozen=True) above the class.')),
                    step('Add a method `total()` that returns price times quantity.',
                         ("call('LineItem', 'pen', 1.5, 4).total() == 6.0", 'return self.price * self.quantity')),
                    step('In `__post_init__`, raise `ValueError` when the quantity is below 1.',
                         ("has(r'def __post_init__') and has(r'raise\\s+ValueError')", 'if self.quantity < 1: raise ValueError("...")'),
                         ("lines[0] == 'rejected'", 'LineItem("pen", 1.5, 0) should raise ValueError.')),
                    step('Define a dataclass `Invoice` with `customer: str` and `items`, a list that starts empty. Its `total()` adds up all the items.',
                         ("(lambda inv: (inv.items.append(call('LineItem', 'a', 2.0, 3)), inv.items.append(call('LineItem', 'b', 1.0)), inv.total())[-1])(call('Invoice', 'Ada')) == 7.0", 'sum(item.total() for item in self.items)'),
                         ("lines[-1] == 'Ada owes 11.0'", 'Keep the starter code at the bottom.')),
                ], '''
                from dataclasses import dataclass, field

                # Write LineItem and Invoice here


                try:
                    LineItem("pen", 1.5, 0)
                except ValueError:
                    print("rejected")
                invoice = Invoice("Ada")
                invoice.items += [LineItem("pen", 1.5, 2), LineItem("mug", 8.0)]
                print(invoice.customer, "owes", invoice.total())
                ''', '''
                from dataclasses import dataclass, field

                @dataclass(frozen=True)
                class LineItem:
                    name: str
                    price: float
                    quantity: int = 1

                    def __post_init__(self):
                        if self.quantity < 1:
                            raise ValueError("quantity must be at least 1")

                    def total(self) -> float:
                        return self.price * self.quantity

                @dataclass
                class Invoice:
                    customer: str
                    items: list[LineItem] = field(default_factory=list)

                    def total(self) -> float:
                        return sum(item.total() for item in self.items)


                try:
                    LineItem("pen", 1.5, 0)
                except ValueError:
                    print("rejected")
                invoice = Invoice("Ada")
                invoice.items += [LineItem("pen", 1.5, 2), LineItem("mug", 8.0)]
                print(invoice.customer, "owes", invoice.total())
                '''),
                predict('''
                from dataclasses import dataclass

                @dataclass(order=True)
                class Task:
                    priority: int
                    name: str

                print(min(Task(2, "a"), Task(1, "z")).name)
                ''', 'z', ['a', '1', "Task(priority=1, name='z')"], 'Fields are compared in order, so the lower priority decides.'),
                choice('Why does @dataclass refuse "tags: list = []"?', 'Every object would share the same list',
                       ['Lists cannot be dataclass fields', 'Lists have no type', 'The list would be frozen'], 'Use field(default_factory=list) to make a new list for each object.'),
            ], minutes=13),
        lesson(
            'Enums and properties',
            ['Replace loose strings with an Enum', 'Compute or protect attributes with @property', 'Combine both in one model'],
            [
                'If a status can only be `"open"` or `"closed"`, a typing mistake such as `"opne"` goes unnoticed. An **Enum** lists the allowed values: `Status.OPEN`. A misspelled name is an error straight away.',
                'Read an enum member with `.name` and `.value`, look one up with `Status("open")`, and loop over the class to get all of them.',
                '`@property` makes a method look like an attribute: `order.total` without brackets. Add a **setter** with `@total.setter` when you want to check a value before storing it.',
            ],
            '''
            from enum import Enum

            class Status(Enum):
                OPEN = "open"
                DONE = "done"

            print(Status.OPEN, Status.OPEN.value, Status("done").name)
            print([status.value for status in Status])

            class Thermostat:
                def __init__(self, celsius):
                    self.celsius = celsius

                @property
                def celsius(self):
                    return self._celsius

                @celsius.setter
                def celsius(self, value):
                    if not 5 <= value <= 30:
                        raise ValueError(f"{value} is out of range")
                    self._celsius = value

                @property
                def fahrenheit(self):
                    return self._celsius * 9 / 5 + 32

            room = Thermostat(20)
            room.celsius = 25
            print(room.fahrenheit)
            try:
                room.celsius = 90
            except ValueError as error:
                print("rejected:", error)
            ''',
            [
                code('A ticket with a status', [
                    step('Define an Enum `Status` with the members `OPEN = "open"`, `IN_PROGRESS = "in progress"`, and `DONE = "done"`.',
                         ("[s.value for s in var('Status')] == ['open', 'in progress', 'done'] and var('Status')['OPEN'].value == 'open'", 'class Status(Enum): and then one line per member.')),
                    step('Define a class `Ticket` whose `__init__(self, title)` stores the title and sets `status` to `Status.OPEN`.',
                         ("call('Ticket', 'x').status is var('Status').OPEN", 'self.status = Status.OPEN')),
                    step('Add a property `is_finished` that is `True` only when the status is `DONE`.',
                         ("isinstance(var('Ticket').__dict__.get('is_finished'), property)", 'Put @property above def is_finished(self).'),
                         ("call('Ticket', 'x').is_finished is False", 'return self.status is Status.DONE')),
                    step('Add a method `advance()` that moves from open to in progress to done, and stays at done.',
                         ("(lambda t: (t.advance(), t.status.value, t.advance(), t.is_finished, t.advance(), t.is_finished))(call('Ticket', 'x')) == (None, 'in progress', None, True, None, True)", 'Keep the order in a list: steps = list(Status). Move to the next one if there is one.')),
                ], 'from enum import Enum\n\n# Write Status and Ticket\n', '''
                from enum import Enum

                class Status(Enum):
                    OPEN = "open"
                    IN_PROGRESS = "in progress"
                    DONE = "done"

                class Ticket:
                    def __init__(self, title):
                        self.title = title
                        self.status = Status.OPEN

                    @property
                    def is_finished(self):
                        return self.status is Status.DONE

                    def advance(self):
                        steps = list(Status)
                        position = steps.index(self.status)
                        self.status = steps[min(position + 1, len(steps) - 1)]

                ticket = Ticket("Fix login")
                ticket.advance()
                print(ticket.status, ticket.is_finished)
                '''),
                fix('A balance anyone can break', [
                    step('Setting a negative balance must raise `ValueError`. Add the missing setter.',
                         ("lines[-1] == 'rejected, balance is 50'", '@balance.setter, then def balance(self, value): with a check before storing.')),
                    step('Setting a valid balance must work.',
                         ("(lambda a: (setattr(a, 'balance', 70), a.balance)[1])(call('Account', 10)) == 70", 'Store the checked value in self._balance.')),
                ], '''
                class Account:
                    def __init__(self, balance):
                        self._balance = balance

                    @property
                    def balance(self):
                        return self._balance

                account = Account(10)
                account.balance = 50
                try:
                    account.balance = -5
                except ValueError:
                    print("rejected, balance is", account.balance)
                ''', '''
                class Account:
                    def __init__(self, balance):
                        self._balance = balance

                    @property
                    def balance(self):
                        return self._balance

                    @balance.setter
                    def balance(self, value):
                        if value < 0:
                            raise ValueError("balance cannot be negative")
                        self._balance = value

                account = Account(10)
                account.balance = 50
                try:
                    account.balance = -5
                except ValueError:
                    print("rejected, balance is", account.balance)
                '''),
                predict('''
                from enum import Enum

                class Size(Enum):
                    S = 1
                    M = 2

                print(Size(2).name, Size.S == 1)
                ''', 'M False', ['M True', '2 False', 'Size.M True'], 'Size(2) finds the member by value. A plain Enum member is not equal to its value.'),
                choice('When is a property better than a stored attribute?', 'When the value can always be computed from other attributes',
                       ['When the value never changes', 'When the class has no methods', 'When you need a faster attribute'], 'A computed value can never get out of step with the data it depends on.'),
            ], minutes=13),
    ],
    [
        ('Does Python check type hints while the program runs?', 'No, they are for people, editors, and tools such as mypy', ['Yes, it raises a TypeError', 'Only for built-in types', 'Only inside classes'], 'Hints are stored but not enforced.'),
        ('Which hint describes a dictionary from names to ages?', 'dict[str, int]', ['dict(str, int)', 'dict[int, str]', 'list[str, int]'], 'The key type comes first, then the value type.'),
        ('What does "int | None" mean?', 'An int, or None', ['An int that is never None', 'A list of ints', 'Zero'], 'Use it for values that may be missing.'),
        ('What does this code print?', 'P(x=1, y=0)', ['P(1, 0)', '<P object>', 'P(x=1)'], 'A dataclass generates a helpful repr, defaults included.', 'from dataclasses import dataclass\n@dataclass\nclass P:\n    x: int\n    y: int = 0\nprint(P(1))'),
        ('What does this code print?', 'True False', ['False False', 'True True', 'False True'], 'A dataclass compares fields, but they are still two objects.', 'from dataclasses import dataclass\n@dataclass\nclass P:\n    x: int\na, b = P(1), P(1)\nprint(a == b, a is b)'),
        ('What does frozen=True do?', 'Fields cannot be changed after creation', ['The class cannot be subclassed', 'Objects are stored on disk', 'Methods cannot be called'], 'Assigning to a field raises FrozenInstanceError.'),
        ('Which method runs straight after a dataclass’s generated __init__?', '__post_init__', ['__after__', '__new__', '__validate__'], 'It is the place for checks.'),
        ('What does this code print?', 'RED', ['Color.RED', '1', 'red'], '.name is the member’s name.', 'from enum import Enum\nclass Color(Enum):\n    RED = 1\nprint(Color(1).name)'),
        ('What does this code print?', '12', ['An error', '<property object>', '34'], 'A property is read without brackets.', 'class Box:\n    w, h = 3, 4\n    @property\n    def area(self):\n        return self.w * self.h\nprint(Box().area)'),
        ('Why use an Enum instead of plain strings for a status?', 'A misspelled member is an error straight away', ['Enums use less code', 'Strings cannot be compared', 'Enums can be changed at any time'], 'Status.OPNE raises AttributeError, while "opne" goes unnoticed.'),
    ],
    [
        ('Type hints', 'def find(ages: dict[str, int], name: str) -> int | None:\n    return ages.get(name)\nprint(find({"Ada": 36}, "Lin"))', 'Checked by editors and mypy, not by Python.'),
        ('Dataclass', 'from dataclasses import dataclass, field\n@dataclass\nclass Cart:\n    owner: str\n    items: list[str] = field(default_factory=list)\nprint(Cart("Ada"))', 'Generates __init__, __repr__, and __eq__.'),
        ('Frozen and ordered', 'from dataclasses import dataclass\n@dataclass(frozen=True, order=True)\nclass V:\n    major: int\n    minor: int\nprint(sorted([V(2, 0), V(1, 5)])[0])', 'Cannot be changed; can be compared and used as a key.'),
        ('Enum', 'from enum import Enum\nclass Status(Enum):\n    OPEN = "open"\n    DONE = "done"\nprint(Status("done").name, len(Status))', 'A fixed set of named values.'),
        ('Property with a setter', 'class User:\n    @property\n    def name(self):\n        return self._name\n    @name.setter\n    def name(self, value):\n        self._name = value.strip()\nu = User()\nu.name = " Ada "\nprint(u.name)', 'Clean or check a value when it is set.'),
    ],
)

RUNNER = '''
def run_tests(case):
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    for test, details in result.failures + result.errors:
        print("FAILED", test.id().split(".")[-1])
    print(result.testsRun - len(result.failures) - len(result.errors), "of", result.testsRun, "passed")
    return result
'''

# True when the learner's test case fails after `name` is replaced by a broken version.
CATCHES = ("(lambda real: (ns.update({{'{name}': {broken}}}), call('run_tests', var('{case}')).wasSuccessful(), "
           "ns.update({{'{name}': real}}))[1] is False)(var('{name}'))")

TESTING = chapter(
    'Testing',
    'Prove that your code works, catch bugs the moment they appear, and change code without fear.',
    [
        lesson(
            'Your first unit tests',
            ['Arrange, act, assert', 'Write tests with unittest.TestCase', 'Read a test report'],
            [
                'A **test** runs your code with known input and checks the result for you. The quickest kind is `assert slugify("A B") == "a-b"`: it does nothing when true and raises `AssertionError` when false.',
                'The `unittest` module organises tests. Make a subclass of `unittest.TestCase` and write methods whose names start with `test_`. Inside, use checks such as `self.assertEqual(result, expected)`.',
                'A good test has three parts: **arrange** the data, **act** by calling the code, and **assert** the result.',
                'On your own computer you would run `python -m unittest`, or the popular `pytest`. In this lab, a small `run_tests` helper prints the report instead.',
            ],
            '''
            import io
            import unittest

            def slugify(title):
                return title.strip().lower().replace(" ", "-")

            class SlugifyTests(unittest.TestCase):
                def test_replaces_spaces(self):
                    title = "Hello Big World"          # arrange
                    result = slugify(title)            # act
                    self.assertEqual(result, "hello-big-world")  # assert

                def test_strips_the_ends(self):
                    self.assertEqual(slugify("  Hi "), "hi")

                def test_squeezes_spaces(self):
                    self.assertEqual(slugify("a  b"), "a-b")
            ''' + '\n'.join(' ' * 12 + line if line else '' for line in RUNNER.split('\n')) + '''
            run_tests(SlugifyTests)
            ''',
            [
                code('Test a price function', [
                    step('In `PriceTests`, write `test_no_discount`: `final_price(10)` should equal `10`.',
                         ("hasattr(var('PriceTests'), 'test_no_discount')", 'def test_no_discount(self): self.assertEqual(final_price(10), 10)')),
                    step('Write `test_discount`: `final_price(200, 25)` should equal `150`.',
                         ("hasattr(var('PriceTests'), 'test_discount')", 'self.assertEqual(final_price(200, 25), 150)'),
                         (CATCHES.format(name='final_price', case='PriceTests', broken='lambda price, percent=0: price'), 'Your tests should fail when the discount is ignored.')),
                    step('Write `test_rounds_to_cents`: `final_price(9.99, 15)` should equal `8.49`.',
                         ("hasattr(var('PriceTests'), 'test_rounds_to_cents')", 'self.assertEqual(final_price(9.99, 15), 8.49)'),
                         (CATCHES.format(name='final_price', case='PriceTests', broken='lambda price, percent=0: price * (1 - percent / 100)'), 'Your tests should fail when the result is not rounded.')),
                    step('Run the tests. All three should pass.',
                         ("lines[-1] == '3 of 3 passed'", 'Keep run_tests(PriceTests) as the last line.')),
                ], '''
                import io
                import unittest

                def final_price(price, percent=0):
                    return round(price * (1 - percent / 100), 2)

                class PriceTests(unittest.TestCase):
                    pass  # write your tests here
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(PriceTests)
                ''', '''
                import io
                import unittest

                def final_price(price, percent=0):
                    return round(price * (1 - percent / 100), 2)

                class PriceTests(unittest.TestCase):
                    def test_no_discount(self):
                        self.assertEqual(final_price(10), 10)

                    def test_discount(self):
                        self.assertEqual(final_price(200, 25), 150)

                    def test_rounds_to_cents(self):
                        self.assertEqual(final_price(9.99, 15), 8.49)
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(PriceTests)
                ''', intro='Your tests are themselves tested: each check swaps in a broken `final_price` and makes sure that your tests notice.'),
                order('Arrange a test in the order arrange, act, assert.', '''
                cart = [3, 4]
                total = sum(cart)
                assert total == 7, "wrong total"
                print("passed")
                ''', 'Set up the data, run the code, check the result, and only then report success.'),
                predict('''
                def is_even(n):
                    return n % 2 == 0

                try:
                    assert is_even(4)
                    assert is_even(3), "3 is odd"
                    print("all good")
                except AssertionError as error:
                    print("failed:", error)
                ''', 'failed: 3 is odd', ['all good', 'failed: 4 is even', 'all good\nfailed: 3 is odd'], 'The first assert passes silently. The second fails and carries its message.'),
                choice('How does unittest find the tests in a TestCase class?', 'It runs every method whose name starts with test',
                       ['It runs every method', 'It runs the methods listed in __init__', 'It runs methods that contain an assert'], 'A method called check_price would never run, and nothing would warn you.'),
            ], minutes=13),
        lesson(
            'Edge cases and expected errors',
            ['Choose inputs that break code', 'Test that errors are raised', 'Cover many cases with setUp and subTest'],
            [
                'Bugs live at the edges. For every function, ask: what about empty, zero, one, negative, very large, and exactly on the limit?',
                '`with self.assertRaises(ValueError):` passes only if the block raises that error. Testing the failures matters as much as testing the successes.',
                '`setUp(self)` runs before each test and gives it fresh objects. `self.subTest(...)` runs many inputs in one test and reports each failure separately.',
            ],
            '''
            import io
            import unittest

            def grade(score):
                if not 0 <= score <= 100:
                    raise ValueError("score must be 0 to 100")
                return "pass" if score >= 50 else "fail"

            class GradeTests(unittest.TestCase):
                def test_edges(self):
                    cases = [(0, "fail"), (49, "fail"), (50, "pass"), (100, "pass")]
                    for score, expected in cases:
                        with self.subTest(score=score):
                            self.assertEqual(grade(score), expected)

                def test_out_of_range(self):
                    for score in (-1, 101):
                        with self.subTest(score=score), self.assertRaises(ValueError):
                            grade(score)
            ''' + '\n'.join(' ' * 12 + line if line else '' for line in RUNNER.split('\n')) + '''
            run_tests(GradeTests)
            ''',
            [
                code('Break the age check', [
                    step('Write `test_limits`: 17 is not allowed, while 18 and 65 are.',
                         (CATCHES.format(name='can_join', case='JoinTests', broken='lambda age, real=var(\'can_join\'): age != 18 and real(age)'), 'Check that can_join(18) is True. The exact limit is where bugs hide.'),
                         (CATCHES.format(name='can_join', case='JoinTests', broken='lambda age, real=var(\'can_join\'): age == 17 or real(age)'), 'Check that can_join(17) is False.')),
                    step('Write `test_negative_age`: `can_join(-1)` must raise `ValueError`.',
                         ("calls('assertRaises')", 'with self.assertRaises(ValueError): can_join(-1)'),
                         (CATCHES.format(name='can_join', case='JoinTests', broken='lambda age: age >= 18'), 'Your tests should fail when negative ages are accepted quietly.')),
                    step('Run the tests. They should all pass.',
                         ("lines[-1] == '2 of 2 passed'", 'Write exactly the two tests, and keep run_tests(JoinTests) at the end.')),
                ], '''
                import io
                import unittest

                def can_join(age):
                    if age < 0:
                        raise ValueError("age cannot be negative")
                    return age >= 18

                class JoinTests(unittest.TestCase):
                    pass  # write your tests here
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(JoinTests)
                ''', '''
                import io
                import unittest

                def can_join(age):
                    if age < 0:
                        raise ValueError("age cannot be negative")
                    return age >= 18

                class JoinTests(unittest.TestCase):
                    def test_limits(self):
                        for age, expected in [(17, False), (18, True), (65, True)]:
                            with self.subTest(age=age):
                                self.assertEqual(can_join(age), expected)

                    def test_negative_age(self):
                        with self.assertRaises(ValueError):
                            can_join(-1)
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(JoinTests)
                '''),
                fix('Let the tests guide you', [
                    step('Two tests fail. Fix `average` so that an empty list gives `0`.',
                         ("call('average', []) == 0", 'if not numbers: return 0')),
                    step('Fix the result for ordinary lists too. Do not change the tests.',
                         ("call('average', [1, 2]) == 1.5", 'The operator // throws away the decimals. Use /.'),
                         ("lines[-1] == '3 of 3 passed'", 'All three tests should pass.')),
                ], '''
                import io
                import unittest

                def average(numbers):
                    return sum(numbers) // len(numbers)

                class AverageTests(unittest.TestCase):
                    def test_one_number(self):
                        self.assertEqual(average([4]), 4)

                    def test_decimals(self):
                        self.assertEqual(average([1, 2]), 1.5)

                    def test_empty(self):
                        self.assertEqual(average([]), 0)
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(AverageTests)
                ''', '''
                import io
                import unittest

                def average(numbers):
                    if not numbers:
                        return 0
                    return sum(numbers) / len(numbers)

                class AverageTests(unittest.TestCase):
                    def test_one_number(self):
                        self.assertEqual(average([4]), 4)

                    def test_decimals(self):
                        self.assertEqual(average([1, 2]), 1.5)

                    def test_empty(self):
                        self.assertEqual(average([]), 0)
                ''' + '\n'.join(' ' * 16 + line if line else '' for line in RUNNER.split('\n')) + '''
                run_tests(AverageTests)
                '''),
                choice('A shop gives free delivery for orders of 50 or more. Which inputs test this best?', '49.99, 50, and 50.01',
                       ['10, 20, and 30', '100, 200, and 300', '0, 1, and 1000000'], 'Values just below, on, and just above the limit catch a > that should have been >=.'),
            ], minutes=13),
        lesson(
            'Fakes and mocks',
            ['Make code testable by passing in what it needs', 'Write a simple fake', 'Record calls with unittest.mock.Mock'],
            [
                'Some code is awkward to test: it sends emails, reads the clock, or calls a website. The trick is to **pass those parts in** as arguments, so that a test can hand over a stand-in.',
                'A **fake** is a tiny stand-in you write yourself, such as a function that adds messages to a list instead of sending them.',
                'A **mock** from `unittest.mock` records how it was used. Set `mock.return_value` to choose the answer, then check `mock.assert_called_once_with(...)`.',
            ],
            '''
            from unittest.mock import Mock

            def remind(users, today, send):
                count = 0
                for name, due in users.items():
                    if due <= today:
                        send(name, "Your book is due")
                        count += 1
                return count

            users = {"ada": 10, "lin": 20}

            outbox = []
            remind(users, 15, lambda name, text: outbox.append(name))
            print("fake recorded", outbox)

            send = Mock()
            print(remind(users, 15, send))
            send.assert_called_once_with("ada", "Your book is due")
            print("mock was called", send.call_count, "time")

            get_rate = Mock(return_value=1.25)
            print(get_rate("EUR"), get_rate.call_args)
            ''',
            [
                fix('Make the greeting testable', [
                    step('`greeting` reads the real clock, so its result depends on when you run it. Give it a parameter `hour` and use that instead.',
                         ("call('greeting', 9) == 'Good morning' and call('greeting', 15) == 'Good afternoon'", 'def greeting(hour): and remove the line that reads the clock.')),
                    step('Print the greeting for 9 and then for 20.',
                         ("lines == ['Good morning', 'Good afternoon']", 'print(greeting(9)) and print(greeting(20))')),
                ], '''
                from datetime import datetime

                def greeting():
                    hour = datetime.now().hour
                    return "Good morning" if hour < 12 else "Good afternoon"

                print(greeting())
                ''', '''
                def greeting(hour):
                    return "Good morning" if hour < 12 else "Good afternoon"

                print(greeting(9))
                print(greeting(20))
                ''', intro='The caller can still pass `datetime.now().hour`. Tests pass whatever hour they need.'),
                code('Test a currency converter', [
                    step('Define `convert(amount, currency, get_rate)` that returns the amount times `get_rate(currency)`, rounded to 2 decimals.',
                         ("call('convert', 10, 'EUR', lambda c: 1.234) == 12.34", 'return round(amount * get_rate(currency), 2)')),
                    step('Create a `Mock` called `get_rate` that returns `1.5`. Use it to convert 20 `"EUR"`, and print the result.',
                         ("type(var('get_rate')).__name__ == 'Mock' and var('get_rate').return_value == 1.5", 'get_rate = Mock(return_value=1.5)'),
                         ("'30.0' in lines", 'print(convert(20, "EUR", get_rate))')),
                    step('Check that the mock was called exactly once, with `"EUR"`. Then print `rate looked up once`.',
                         ("calls('assert_called_once_with') and lines[-1] == 'rate looked up once'", 'get_rate.assert_called_once_with("EUR")')),
                ], 'from unittest.mock import Mock\n\n# Write convert and test it with a mock\n', '''
                from unittest.mock import Mock

                def convert(amount, currency, get_rate):
                    return round(amount * get_rate(currency), 2)

                get_rate = Mock(return_value=1.5)
                print(convert(20, "EUR", get_rate))
                get_rate.assert_called_once_with("EUR")
                print("rate looked up once")
                '''),
                predict('''
                from unittest.mock import Mock

                save = Mock(return_value="ok")
                save("a")
                print(save("b"), save.call_count)
                ''', 'ok 2', ['ok 1', 'b 2', 'None 2'], 'A mock always gives its return_value and counts every call.'),
                choice('Why pass send_email into a function as an argument?', 'A test can pass a fake, so no real email is sent',
                       ['It makes sending faster', 'Python cannot import email functions', 'It encrypts the message'], 'This is called dependency injection. You will use it again in the design chapter.'),
            ], minutes=12),
    ],
    [
        ('What does a true assert statement do?', 'Nothing; the program carries on', ['Prints True', 'Ends the program', 'Returns True'], 'Only a false condition raises AssertionError.'),
        ('Which method name will unittest run as a test?', 'test_total', ['total_test', 'check_total', 'Total'], 'The name must start with test.'),
        ('What are the three parts of a good test?', 'Arrange, act, assert', ['Import, print, return', 'Open, read, close', 'Try, except, finally'], 'Set up, run, and check.'),
        ('Which call checks that two values are equal in a TestCase?', 'self.assertEqual(a, b)', ['self.equal(a, b)', 'self.assertSame(a == b)', 'assertEqual(self, a = b)'], 'assertEqual shows both values when it fails.'),
        ('What does "with self.assertRaises(ValueError):" check?', 'That the block raises ValueError', ['That the block raises nothing', 'That ValueError exists', 'That the block returns an error'], 'If nothing is raised, the test fails.'),
        ('When does setUp run?', 'Before each test method', ['Once, after all tests', 'Only when a test fails', 'When the file is imported'], 'Every test starts with fresh objects.'),
        ('A rule says "18 or older". Which input is the most important to test?', '18', ['30', '100', '0'], 'Mistakes between > and >= only show at the limit itself.'),
        ('What does this code print?', '7 1', ['7 0', 'None 1', '1 7'], 'The mock returns 7 and counts its calls.', 'from unittest.mock import Mock\nm = Mock(return_value=7)\nprint(m(), m.call_count)'),
        ('What is a fake?', 'A simple stand-in used in place of a real part during tests', ['A test that never fails', 'A copy of the test file', 'A function without a return value'], 'For example, a list that collects emails.'),
        ('You find a bug. What should you write first?', 'A test that fails because of the bug', ['A comment about the bug', 'A try/except around it', 'A new version of the function'], 'When the test passes, you know the bug is fixed, and that it stays fixed.'),
    ],
    [
        ('assert', 'def double(n):\n    return n * 2\nassert double(2) == 4, "double is wrong"\nprint("ok")', 'The smallest possible test.'),
        ('TestCase', 'import io, unittest\nclass T(unittest.TestCase):\n    def test_sum(self):\n        self.assertEqual(sum([1, 2]), 3)\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(T)\nprint(unittest.TextTestRunner(stream=io.StringIO()).run(suite).wasSuccessful())', 'On your computer: python -m unittest'),
        ('Expect an error', 'import unittest\ncase = unittest.TestCase()\nwith case.assertRaises(ValueError):\n    int("x")\nprint("raised as expected")', 'Also assertTrue, assertIn, and assertAlmostEqual for floats.'),
        ('Mock', 'from unittest.mock import Mock\nsend = Mock(return_value="sent")\nprint(send("hi"))\nsend.assert_called_once_with("hi")', 'Records calls and returns what you choose.'),
    ],
)

CHAPTERS = [ROBUST, MODELING, TESTING]
