"""Professional Python, days 43–48. Outputs are produced by compile.py, never typed here."""

from textwrap import dedent


def C(text):
    return dedent(text).strip('\n')


# In the browser lab, unittest output goes to a buffer so results are deterministic.
RUN_TESTS = C('''
    def run_tests(case):
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
        return unittest.TextTestRunner(stream=io.StringIO()).run(suite)
''')

DAYS = [
    # ------------------------------------------------------------------ 43
    {
        'day': 43,
        'title': 'Testing your code',
        'summary': 'Prove your code works with assertions, unittest test cases, edge-case tests, and doctests.',
        'source': 'https://docs.python.org/3/library/unittest.html',
        'guide': {
            'concept': 'A test runs your code with known inputs and checks the result automatically. Good tests catch bugs the moment they appear and let you change code without fear.',
            'build': 'Test suites for prices, averages, passwords, and a reminder service, written before and after the code.',
            'check': 'Break the code on purpose and confirm at least one test fails. A test that never fails proves nothing.',
            'ideas': [
                'Arrange, act, assert: set up, run, then check.',
                'Test normal cases, edge cases, and error cases.',
                'Fakes replace slow or external parts so tests stay fast.',
            ],
        },
        'example': C('''
            def add(a, b):
                return a + b

            assert add(2, 3) == 5
            assert add(-1, 1) == 0
            print('tests passed')
        '''),
        'traceTitle': 'One test, three steps',
        'trace': [
            ['Arrange', 'cart = Cart(); cart.add(5)'],
            ['Act', 'total = cart.total()'],
            ['Assert', 'assertEqual(total, 5)'],
            ['Result', 'Pass, or a clear failure message'],
        ],
        'topics': [
            {
                'title': 'Assertions as the smallest test',
                'text': [
                    '`assert condition, message` does nothing when the condition is true and raises `AssertionError` when it is false. A few assertions after a function are the quickest way to pin down how it should behave.',
                    'Write the expected value by reasoning about the input, not by copying whatever the code printed. Otherwise the test only confirms the bug. Keep assertions for tests and checks of internal assumptions: they are skipped when Python runs with `-O`, so never use them to validate user input.',
                ],
                'code': C('''
                    def slugify(title):
                        return '-'.join(title.lower().split())

                    assert slugify('Hello World') == 'hello-world'
                    assert slugify('  Many   spaces ') == 'many-spaces'
                    print('all checks passed')
                    try:
                        assert slugify('A B') == 'a_b', 'expected underscores'
                    except AssertionError as error:
                        print('failed:', error)
                '''),
                'variation': "Add an assertion for slugify('Tabs\\tand\\nlines').",
                'check': ['Why should assertions not validate user input in production code?',
                          ['Python skips them when run with -O', 'They are slower than if statements', 'They cannot include messages'],
                          'Optimized mode removes assert statements entirely.'],
                'practice': {
                    'prompt': "Write is_even(n), add assertions for 4, 7, and 0, then print 'ok'.",
                    'starter': 'def is_even(n):\n    pass\n\n# Add three assertions, then print ok.',
                    'solution': "def is_even(n):\n    return n % 2 == 0\n\nassert is_even(4)\nassert not is_even(7)\nassert is_even(0)\nprint('ok')",
                    'hint': 'Use assert not is_even(7) for the odd case. Zero is even.',
                },
            },
            {
                'title': 'unittest test cases',
                'text': [
                    'The `unittest` module organizes tests as methods named `test_...` on a `TestCase` subclass. Assertion methods such as `assertEqual` and `assertRaises` produce clear failure messages that show the expected and actual values.',
                    'In a project you run them with `python -m unittest`. In this lab we load the case into a suite and run it with a quiet runner, then print the summary. The tests are identical either way.',
                ],
                'code': C('''
                    import io
                    import unittest

                    def apply_discount(price, percent):
                        if not 0 <= percent <= 100:
                            raise ValueError('percent must be 0-100')
                        return round(price * (1 - percent / 100), 2)

                    class DiscountTests(unittest.TestCase):
                        def test_basic(self):
                            self.assertEqual(apply_discount(50, 10), 45.0)

                        def test_zero_percent(self):
                            self.assertEqual(apply_discount(20, 0), 20)

                        def test_invalid_percent(self):
                            with self.assertRaises(ValueError):
                                apply_discount(10, 150)

                    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DiscountTests)
                    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
                    print('ran', result.testsRun, 'failures', len(result.failures), 'errors', len(result.errors))
                    print(result.wasSuccessful())
                '''),
                'variation': 'Change the expected value in test_basic to 40 and run again.',
                'check': ['How does unittest find the tests in a TestCase?',
                          ['Methods whose names start with test', 'Every method in the class', 'Methods decorated with @test'],
                          'Only test_ methods are collected.'],
                'practice': {
                    'prompt': 'Write a TestCase with two tests for clamp(value, low, high): one where the value is inside the range and one where it is above. Print the number of tests run and whether they all passed.',
                    'starter': 'import io\nimport unittest\n\ndef clamp(value, low, high):\n    return max(low, min(value, high))\n\n' + RUN_TESTS + '\n\n# Write ClampTests, then print result.testsRun and result.wasSuccessful().',
                    'solution': 'import io\nimport unittest\n\ndef clamp(value, low, high):\n    return max(low, min(value, high))\n\n' + RUN_TESTS + '\n\nclass ClampTests(unittest.TestCase):\n    def test_inside(self):\n        self.assertEqual(clamp(5, 0, 10), 5)\n\n    def test_above(self):\n        self.assertEqual(clamp(15, 0, 10), 10)\n\nresult = run_tests(ClampTests)\nprint(result.testsRun, result.wasSuccessful())',
                    'hint': 'Subclass unittest.TestCase and pass the class to run_tests().',
                },
            },
            {
                'title': 'Edge cases and subTest',
                'text': [
                    'Bugs hide at the edges: empty inputs, single items, zero, negative numbers, and very large values. Write a test for each edge you can think of, especially the ones that make a function divide, index, or loop.',
                    '`self.subTest(...)` runs several related checks inside one test and reports each failure separately. Reading the failure, as the example does, tells you which test broke and why.',
                ],
                'code': C('''
                    import io
                    import unittest

                    def average(values):
                        return sum(values) / len(values)

                    class AverageTests(unittest.TestCase):
                        def test_values(self):
                            for values, expected in [([2, 4], 3), ([5], 5), ([1, 2, 3, 4], 2.5)]:
                                with self.subTest(values=values):
                                    self.assertEqual(average(values), expected)

                        def test_empty(self):
                            self.assertEqual(average([]), 0)

                    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AverageTests)
                    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
                    print('failures:', len(result.failures), 'errors:', len(result.errors))
                    for test, details in result.errors:
                        print(test.id().split('.')[-1], '->', details.strip().splitlines()[-1])
                '''),
                'variation': 'Add ([-2, 2], 0) to the subTest cases.',
                'check': ['Why is test_empty listed as an error rather than a failure?',
                          ['The code raised an exception instead of returning a wrong value', 'Empty lists are not allowed in tests', 'assertEqual cannot compare zero'],
                          'Failures are wrong answers; errors are unexpected exceptions.'],
                'practice': {
                    'prompt': 'Fix average() so an empty list returns 0, then run the tests and print the number of errors.',
                    'starter': 'import io\nimport unittest\n\ndef average(values):\n    return sum(values) / len(values)\n\n' + RUN_TESTS + "\n\nclass AverageTests(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(average([]), 0)\n\n    def test_values(self):\n        self.assertEqual(average([2, 4]), 3)\n\nresult = run_tests(AverageTests)\nprint('errors:', len(result.errors))",
                    'solution': 'import io\nimport unittest\n\ndef average(values):\n    if not values:\n        return 0\n    return sum(values) / len(values)\n\n' + RUN_TESTS + "\n\nclass AverageTests(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(average([]), 0)\n\n    def test_values(self):\n        self.assertEqual(average([2, 4]), 3)\n\nresult = run_tests(AverageTests)\nprint('errors:', len(result.errors))",
                    'hint': 'Return 0 before dividing when the list is empty.',
                },
            },
            {
                'title': 'Doctests: examples that check themselves',
                'text': [
                    'A doctest is an interactive example inside a docstring. The `doctest` module runs every `>>>` line and compares the result with the text below it. The examples document the function and test it at the same time.',
                    'Doctests are best for small, pure functions with readable output. Use `unittest` for anything that needs setup, many cases, or exact error checks.',
                ],
                'code': C('''
                    import doctest

                    def word_count(text):
                        """Count words separated by whitespace.

                        >>> word_count('one two  three')
                        3
                        >>> word_count('')
                        0
                        """
                        return len(text.split())

                    runner = doctest.DocTestRunner()
                    for test in doctest.DocTestFinder().find(word_count, 'word_count', globs={'word_count': word_count}):
                        runner.run(test)
                    results = runner.summarize(verbose=False)
                    print('failed', results.failed, 'attempted', results.attempted)
                '''),
                'variation': 'Change the expected 3 in the docstring to 4 and run it.',
                'check': ['What does doctest compare?',
                          ['The printed result of each >>> line with the text below it', 'The docstring with the function name', 'The return type with the annotation'],
                          'Each example is run and its output is matched exactly.'],
                'practice': {
                    'prompt': "Add two doctest examples to shout(text): shout('hi') returns 'HI!' and shout('') returns '!'. Run them and print how many examples were attempted.",
                    'starter': "import doctest\n\ndef shout(text):\n    \"\"\"Return text in upper case with an exclamation mark.\"\"\"\n    return text.upper() + '!'\n\n# Run the doctests and print results.attempted.",
                    'solution': "import doctest\n\ndef shout(text):\n    \"\"\"Return text in upper case with an exclamation mark.\n\n    >>> shout('hi')\n    'HI!'\n    >>> shout('')\n    '!'\n    \"\"\"\n    return text.upper() + '!'\n\nrunner = doctest.DocTestRunner()\nfor test in doctest.DocTestFinder().find(shout, 'shout', globs={'shout': shout}):\n    runner.run(test)\nprint(runner.summarize(verbose=False).attempted)",
                    'hint': "Strings appear in doctest output with quotes, exactly as the interactive shell shows them.",
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Test a price parser',
                'prompt': "Write three tests for parse_price: '$1,234.50' becomes 1234.5, '  $7 ' becomes 7.0, and 'free' raises ValueError. Print the number of tests run and whether they all passed.",
                'starter': "import io\nimport unittest\n\ndef parse_price(text):\n    return float(text.strip().lstrip('$').replace(',', ''))\n\n" + RUN_TESTS + '\n\n# Write PriceTests here.',
                'solution': "import io\nimport unittest\n\ndef parse_price(text):\n    return float(text.strip().lstrip('$').replace(',', ''))\n\n" + RUN_TESTS + "\n\nclass PriceTests(unittest.TestCase):\n    def test_commas(self):\n        self.assertEqual(parse_price('$1,234.50'), 1234.5)\n\n    def test_spaces(self):\n        self.assertEqual(parse_price('  $7 '), 7.0)\n\n    def test_invalid(self):\n        with self.assertRaises(ValueError):\n            parse_price('free')\n\nresult = run_tests(PriceTests)\nprint(result.testsRun, result.wasSuccessful())",
                'hint': 'Use self.assertRaises(ValueError) as a context manager around the bad call.',
            },
            {
                'id': 'exercise-2', 'title': 'Let the tests find the bug',
                'prompt': 'The tests describe median() correctly, but the function is wrong for even-length lists. Fix median() without changing the tests, then print the number of tests run and whether they passed.',
                'starter': "import io\nimport unittest\n\ndef median(values):\n    ordered = sorted(values)\n    return ordered[len(ordered) // 2]\n\n" + RUN_TESTS + "\n\nclass MedianTests(unittest.TestCase):\n    def test_odd(self):\n        self.assertEqual(median([3, 1, 2]), 2)\n\n    def test_even(self):\n        self.assertEqual(median([4, 1, 3, 2]), 2.5)\n\n    def test_single(self):\n        self.assertEqual(median([7]), 7)\n\nresult = run_tests(MedianTests)\nprint(result.testsRun, result.wasSuccessful())",
                'solution': "import io\nimport unittest\n\ndef median(values):\n    ordered = sorted(values)\n    middle = len(ordered) // 2\n    if len(ordered) % 2:\n        return ordered[middle]\n    return (ordered[middle - 1] + ordered[middle]) / 2\n\n" + RUN_TESTS + "\n\nclass MedianTests(unittest.TestCase):\n    def test_odd(self):\n        self.assertEqual(median([3, 1, 2]), 2)\n\n    def test_even(self):\n        self.assertEqual(median([4, 1, 3, 2]), 2.5)\n\n    def test_single(self):\n        self.assertEqual(median([7]), 7)\n\nresult = run_tests(MedianTests)\nprint(result.testsRun, result.wasSuccessful())",
                'hint': 'For an even count, average the two middle values at indexes middle - 1 and middle.',
            },
            {
                'id': 'project', 'title': 'Test-drive a password checker',
                'prompt': "The tests are written first. Implement strength(password) so that every test passes: under 8 characters is 'weak'; 8 or more characters with both letters and digits is 'strong' when it also has a symbol and 'medium' otherwise; anything else is 'weak'. Print the tests run and whether they passed.",
                'starter': "import io\nimport unittest\n\ndef strength(password):\n    pass\n\n" + RUN_TESTS + "\n\nclass StrengthTests(unittest.TestCase):\n    def test_short(self):\n        self.assertEqual(strength('a1!'), 'weak')\n\n    def test_letters_only(self):\n        self.assertEqual(strength('abcdefghij'), 'weak')\n\n    def test_letters_and_digits(self):\n        self.assertEqual(strength('abcd1234'), 'medium')\n\n    def test_with_symbol(self):\n        self.assertEqual(strength('abcd1234!'), 'strong')\n\nresult = run_tests(StrengthTests)\nprint(result.testsRun, result.wasSuccessful())",
                'solution': "import io\nimport unittest\n\ndef strength(password):\n    if len(password) < 8:\n        return 'weak'\n    has_letter = any(char.isalpha() for char in password)\n    has_digit = any(char.isdigit() for char in password)\n    has_symbol = any(not char.isalnum() for char in password)\n    if not (has_letter and has_digit):\n        return 'weak'\n    return 'strong' if has_symbol else 'medium'\n\n" + RUN_TESTS + "\n\nclass StrengthTests(unittest.TestCase):\n    def test_short(self):\n        self.assertEqual(strength('a1!'), 'weak')\n\n    def test_letters_only(self):\n        self.assertEqual(strength('abcdefghij'), 'weak')\n\n    def test_letters_and_digits(self):\n        self.assertEqual(strength('abcd1234'), 'medium')\n\n    def test_with_symbol(self):\n        self.assertEqual(strength('abcd1234!'), 'strong')\n\nresult = run_tests(StrengthTests)\nprint(result.testsRun, result.wasSuccessful())",
                'hint': 'any(char.isdigit() for char in password) checks for at least one digit. A symbol is a character that is not alphanumeric.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Test with a fake', 'optional': True,
                'prompt': "send_reminders(users, mailer) emails every user whose 'due' flag is True. Write a FakeMailer that records (address, text) pairs instead of sending, write a test that checks exactly the right messages were sent, and print the recorded messages followed by whether the test passed.",
                'starter': "import io\nimport unittest\n\ndef send_reminders(users, mailer):\n    for user in users:\n        if user['due']:\n            mailer.send(user['email'], f\"Hi {user['name']}, your book is due.\")\n\nusers = [{'name': 'Ada', 'email': 'ada@example.com', 'due': True},\n         {'name': 'Lin', 'email': 'lin@example.com', 'due': False},\n         {'name': 'Sam', 'email': 'sam@example.com', 'due': True}]\n\n" + RUN_TESTS + '\n\n# Write FakeMailer and a test.',
                'solution': "import io\nimport unittest\n\ndef send_reminders(users, mailer):\n    for user in users:\n        if user['due']:\n            mailer.send(user['email'], f\"Hi {user['name']}, your book is due.\")\n\nusers = [{'name': 'Ada', 'email': 'ada@example.com', 'due': True},\n         {'name': 'Lin', 'email': 'lin@example.com', 'due': False},\n         {'name': 'Sam', 'email': 'sam@example.com', 'due': True}]\n\n" + RUN_TESTS + "\n\nclass FakeMailer:\n    def __init__(self):\n        self.sent = []\n\n    def send(self, address, text):\n        self.sent.append((address, text))\n\nclass ReminderTests(unittest.TestCase):\n    def test_only_due_users(self):\n        mailer = FakeMailer()\n        send_reminders(users, mailer)\n        self.assertEqual([address for address, _ in mailer.sent], ['ada@example.com', 'sam@example.com'])\n\nmailer = FakeMailer()\nsend_reminders(users, mailer)\nfor address, text in mailer.sent:\n    print(address, '|', text)\nprint(run_tests(ReminderTests).wasSuccessful())",
                'hint': 'The fake only needs a send(address, text) method with the same shape as a real mailer.',
            },
        ],
    },
    # ------------------------------------------------------------------ 44
    {
        'day': 44,
        'title': 'Errors, logging, and debugging',
        'summary': 'Design clear exception hierarchies, chain errors with context, and log what your program does instead of guessing.',
        'source': 'https://docs.python.org/3/howto/logging.html',
        'guide': {
            'concept': 'Professional code fails loudly and helpfully. Custom exceptions name what went wrong, chaining keeps the original cause, and logging leaves a trail you can read later.',
            'build': 'A validated user loader, a config reader that explains failures, and an importer that logs bad rows.',
            'check': 'Trigger every error path on purpose and read the message as if you were a stranger to the code.',
            'ideas': [
                'Custom exception classes make errors specific and catchable.',
                'raise ... from ... keeps the original cause attached.',
                'Logging levels separate routine events from real problems.',
            ],
        },
        'example': C('''
            class OutOfStock(Exception):
                pass

            try:
                raise OutOfStock('pens')
            except OutOfStock as error:
                print('cannot ship:', error)
        '''),
        'traceTitle': 'Follow a chained exception',
        'trace': [
            ["int('eighty')", 'Raises ValueError'],
            ['except ValueError as error', 'Caught inside read_port'],
            ['raise ConfigError(...) from error', 'New, clearer error'],
            ['error.__cause__', 'Still points at the ValueError'],
        ],
        'topics': [
            {
                'title': 'Exception hierarchies',
                'text': [
                    'Define a base exception for your application and specific subclasses for each failure. Callers can catch one precise error, or the base class to handle everything your code raises on purpose, without accidentally hiding real bugs such as a `TypeError`.',
                    'Exceptions are classes, so they can carry extra data. The `field` attribute below lets a form highlight exactly which input was wrong.',
                ],
                'code': C('''
                    class AppError(Exception):
                        """Base class for errors this app raises on purpose."""

                    class ValidationError(AppError):
                        def __init__(self, field, problem):
                            super().__init__(f'{field}: {problem}')
                            self.field = field

                    class NotFoundError(AppError):
                        pass

                    def load_user(users, user_id):
                        if not isinstance(user_id, int):
                            raise ValidationError('user_id', 'must be an integer')
                        if user_id not in users:
                            raise NotFoundError(f'user {user_id} does not exist')
                        return users[user_id]

                    users = {1: 'Ada'}
                    for candidate in [1, 'x', 7]:
                        try:
                            print(load_user(users, candidate))
                        except AppError as error:
                            print(type(error).__name__, '-', error)
                '''),
                'variation': 'Catch only NotFoundError and see which call now stops the program.',
                'check': ['Why catch AppError instead of Exception?',
                          ['It handles expected app errors without hiding unrelated bugs', 'Exception cannot be caught', 'AppError is faster to raise'],
                          'A broad except Exception would also swallow programming mistakes.'],
                'practice': {
                    'prompt': "Create InsufficientFunds(Exception) that stores a shortfall attribute. withdraw(balance, amount) raises it when amount exceeds balance. Catch it and print 'short by N'.",
                    'starter': '# Write InsufficientFunds and withdraw.\n\ntry:\n    withdraw(40, 65)\nexcept InsufficientFunds as error:\n    pass',
                    'solution': "class InsufficientFunds(Exception):\n    def __init__(self, shortfall):\n        super().__init__(f'short by {shortfall}')\n        self.shortfall = shortfall\n\ndef withdraw(balance, amount):\n    if amount > balance:\n        raise InsufficientFunds(amount - balance)\n    return balance - amount\n\ntry:\n    withdraw(40, 65)\nexcept InsufficientFunds as error:\n    print(f'short by {error.shortfall}')",
                    'hint': 'Call super().__init__(message) and then store the extra attribute on self.',
                },
            },
            {
                'title': 'Chaining errors with raise from',
                'text': [
                    'Low-level errors such as `KeyError` or `ValueError` rarely explain the real problem to the caller. Catch them where you have context and raise a clearer error with `raise NewError(...) from error`.',
                    'The original exception is kept in `__cause__` and appears in the traceback under "The above exception was the direct cause of the following exception". Nothing is lost, and the message is far more useful.',
                ],
                'code': C('''
                    class ConfigError(Exception):
                        pass

                    def read_port(settings):
                        try:
                            return int(settings['port'])
                        except (KeyError, ValueError) as error:
                            raise ConfigError('port setting is missing or invalid') from error

                    for settings in [{'port': '8080'}, {'port': 'eighty'}, {}]:
                        try:
                            print(read_port(settings))
                        except ConfigError as error:
                            print(error, '| caused by', type(error.__cause__).__name__)
                '''),
                'variation': 'Replace from error with from None and print error.__cause__.',
                'check': ['Where is the original exception stored after raise ... from error?',
                          ['In the new exception’s __cause__', 'It is discarded', 'In a global variable'],
                          'Chaining preserves the root cause for debugging.'],
                'practice': {
                    'prompt': "Wrap json.loads in load_config(text). When it raises json.JSONDecodeError, raise DataError('config is not valid JSON') from it. Catch DataError and print its message and the name of its cause.",
                    'starter': "import json\n\nclass DataError(Exception):\n    pass\n\n# Write load_config, then call it with '{bad json'.",
                    'solution': "import json\n\nclass DataError(Exception):\n    pass\n\ndef load_config(text):\n    try:\n        return json.loads(text)\n    except json.JSONDecodeError as error:\n        raise DataError('config is not valid JSON') from error\n\ntry:\n    load_config('{bad json')\nexcept DataError as error:\n    print(error)\n    print(type(error.__cause__).__name__)",
                    'hint': 'type(error.__cause__).__name__ gives the original exception class name.',
                },
            },
            {
                'title': 'Logging instead of print',
                'text': [
                    'The `logging` module records events with a level: DEBUG, INFO, WARNING, ERROR, and CRITICAL. A logger set to INFO ignores DEBUG messages, so you can leave detailed logging in the code and switch it on only when you need it.',
                    'Get a named logger with `logging.getLogger(__name__)` in real modules. Pass values as arguments (`logger.info("order %s", order_id)`) rather than formatting the string yourself, so the work is skipped when the level is disabled.',
                ],
                'code': C('''
                    import logging
                    import sys

                    logger = logging.getLogger('lab.orders')
                    logger.handlers.clear()
                    handler = logging.StreamHandler(sys.stdout)
                    handler.setFormatter(logging.Formatter('%(levelname)s %(name)s: %(message)s'))
                    logger.addHandler(handler)
                    logger.setLevel(logging.INFO)
                    logger.propagate = False

                    logger.debug('hidden: below INFO')
                    logger.info('order %s received', 1042)
                    logger.warning('stock low for %s', 'pens')
                    try:
                        1 / 0
                    except ZeroDivisionError:
                        logger.error('could not compute rate')
                '''),
                'variation': 'Set the level to logging.DEBUG and run again.',
                'check': ['Why pass values as arguments instead of using an f-string in logger.debug()?',
                          ['Formatting is skipped when the level is disabled', 'f-strings are not allowed in logging', 'It sorts the log lines'],
                          'Lazy formatting avoids wasted work for messages that are never shown.'],
                'practice': {
                    'prompt': "Configure a logger named 'lab.practice' that writes '%(levelname)s: %(message)s' to sys.stdout at WARNING level. Log 'starting job' at INFO and 'disk almost full' at WARNING.",
                    'starter': "import logging\nimport sys\n\nlogger = logging.getLogger('lab.practice')\nlogger.handlers.clear()\nlogger.propagate = False\n# Add a handler, formatter, and level, then log two messages.",
                    'solution': "import logging\nimport sys\n\nlogger = logging.getLogger('lab.practice')\nlogger.handlers.clear()\nlogger.propagate = False\nhandler = logging.StreamHandler(sys.stdout)\nhandler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))\nlogger.addHandler(handler)\nlogger.setLevel(logging.WARNING)\nlogger.info('starting job')\nlogger.warning('disk almost full')",
                    'hint': 'Only the WARNING message should appear because INFO is below the logger level.',
                },
            },
            {
                'title': 'Debugging techniques',
                'text': [
                    'The `=` specifier in an f-string, as in `f"{total=}"`, prints both the expression and its value, making quick debugging prints self-explaining. `traceback.format_exc()` captures the current exception as text so you can log it without stopping the program.',
                    'For harder bugs, call `breakpoint()` in a local project to pause in the debugger, inspect variables, and step line by line. Reproduce the bug with the smallest possible input first; most bugs become obvious once the input is tiny.',
                ],
                'code': C('''
                    import traceback

                    def ratio(a, b):
                        return a / b

                    for a, b in [(6, 3), (5, 0)]:
                        print(f'{a=} {b=}')
                        try:
                            print(ratio(a, b))
                        except ZeroDivisionError:
                            last_line = traceback.format_exc().strip().splitlines()[-1]
                            print('debug:', last_line)
                '''),
                'variation': "Print f'{a / 2 = }' to see how the spaces are kept.",
                'check': ["What does print(f'{total=}') show when total is 21?",
                          ['total=21', '21', "{'total': 21}"],
                          'The = specifier prints the expression text followed by its value.'],
                'practice': {
                    'prompt': "Compute total as the sum of price * quantity for the cart and print it with the debugging specifier so the output reads 'total=...'.",
                    'starter': 'cart = [(3.5, 2), (1.25, 4)]\n# Compute total and print it with f-string debugging.',
                    'solution': "cart = [(3.5, 2), (1.25, 4)]\ntotal = sum(price * quantity for price, quantity in cart)\nprint(f'{total=}')",
                    'hint': "Write print(f'{total=}') with the equals sign inside the braces.",
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Report every invalid field',
                'prompt': "Write validate(order) that collects a ValidationError(field, problem) for each problem: name must be non-empty, quantity must be a positive int, and email must contain '@'. Raise nothing; return the list. Print each error as 'field: problem', or 'valid' when the list is empty, for both starter orders.",
                'starter': "class ValidationError(Exception):\n    def __init__(self, field, problem):\n        super().__init__(f'{field}: {problem}')\n        self.field = field\n\norders = [{'name': '', 'quantity': 0, 'email': 'ada.example.com'},\n          {'name': 'Lin', 'quantity': 3, 'email': 'lin@example.com'}]",
                'solution': "class ValidationError(Exception):\n    def __init__(self, field, problem):\n        super().__init__(f'{field}: {problem}')\n        self.field = field\n\ndef validate(order):\n    errors = []\n    if not order['name']:\n        errors.append(ValidationError('name', 'is required'))\n    if not isinstance(order['quantity'], int) or order['quantity'] <= 0:\n        errors.append(ValidationError('quantity', 'must be a positive integer'))\n    if '@' not in order['email']:\n        errors.append(ValidationError('email', 'must contain @'))\n    return errors\n\norders = [{'name': '', 'quantity': 0, 'email': 'ada.example.com'},\n          {'name': 'Lin', 'quantity': 3, 'email': 'lin@example.com'}]\nfor order in orders:\n    errors = validate(order)\n    for error in errors:\n        print(error)\n    if not errors:\n        print('valid')",
                'hint': 'Collect errors in a list instead of raising the first one, so the user sees every problem at once.',
            },
            {
                'id': 'exercise-2', 'title': 'Explain a failed lookup',
                'prompt': "Write price_of(catalog, sku). Turn a KeyError into UnknownProduct(f'no product with SKU {sku}') raised from the KeyError. Print the price of 'A1', then catch the error for 'Z9' and print its message followed by the cause's class name.",
                'starter': "class UnknownProduct(Exception):\n    pass\n\ncatalog = {'A1': 4.5, 'B2': 12.0}",
                'solution': "class UnknownProduct(Exception):\n    pass\n\ncatalog = {'A1': 4.5, 'B2': 12.0}\n\ndef price_of(catalog, sku):\n    try:\n        return catalog[sku]\n    except KeyError as error:\n        raise UnknownProduct(f'no product with SKU {sku}') from error\n\nprint(price_of(catalog, 'A1'))\ntry:\n    price_of(catalog, 'Z9')\nexcept UnknownProduct as error:\n    print(error)\n    print(type(error.__cause__).__name__)",
                'hint': 'Use raise UnknownProduct(...) from error inside the except block.',
            },
            {
                'id': 'project', 'title': 'Build a resilient importer',
                'prompt': "Import 'name,age' rows. Log a WARNING 'skipping line N: reason' (1-based line numbers) for each bad row and keep going. If more than max_bad rows fail, raise ImportFailed. Use a logger writing '%(levelname)s: %(message)s' to stdout. Import the first batch with max_bad=2 and print the people, then try the second batch and print 'ImportFailed: ' and the message.",
                'starter': C('''
                    import logging
                    import sys

                    logger = logging.getLogger('lab.importer')
                    logger.handlers.clear()
                    logger.propagate = False

                    class ImportFailed(Exception):
                        pass

                    good_batch = ['Ada,36', 'Lin,abc', 'Sam,29', 'no-comma']
                    bad_batch = ['x', 'y,1,2', 'Zoe,', 'Kai,40']
                '''),
                'solution': C('''
                    import logging
                    import sys

                    logger = logging.getLogger('lab.importer')
                    logger.handlers.clear()
                    logger.propagate = False
                    handler = logging.StreamHandler(sys.stdout)
                    handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
                    logger.addHandler(handler)
                    logger.setLevel(logging.INFO)

                    class ImportFailed(Exception):
                        pass

                    def import_people(lines, max_bad):
                        people, bad = [], 0
                        for number, line in enumerate(lines, start=1):
                            try:
                                name, age = line.split(',')
                                people.append((name, int(age)))
                            except ValueError as error:
                                bad += 1
                                reason = 'expected name,age' if line.count(',') != 1 else 'age is not a number'
                                logger.warning('skipping line %d: %s', number, reason)
                                if bad > max_bad:
                                    raise ImportFailed(f'{bad} bad rows exceeds the limit of {max_bad}') from error
                        return people

                    good_batch = ['Ada,36', 'Lin,abc', 'Sam,29', 'no-comma']
                    bad_batch = ['x', 'y,1,2', 'Zoe,', 'Kai,40']
                    print(import_people(good_batch, max_bad=2))
                    try:
                        import_people(bad_batch, max_bad=2)
                    except ImportFailed as error:
                        print('ImportFailed:', error)
                '''),
                'hint': "line.split(',') unpacking raises ValueError when there are not exactly two parts, and int() raises ValueError for bad ages.",
            },
            {
                'id': 'challenge', 'title': 'Challenge · Handle many errors at once', 'optional': True,
                'prompt': "Validate all records and raise one ExceptionGroup('invalid records', errors) containing a ValueError or KeyError for each bad record. Handle it with except* ValueError and except* KeyError, printing how many errors each branch received.",
                'starter': "records = [{'id': 1, 'qty': 2}, {'id': 2, 'qty': -1}, {'qty': 3}, {'id': 4, 'qty': 'x'}]\n\ndef check(record):\n    if 'id' not in record:\n        raise KeyError('id')\n    if not isinstance(record['qty'], int) or record['qty'] < 0:\n        raise ValueError(f\"bad qty in record {record['id']}\")",
                'solution': "records = [{'id': 1, 'qty': 2}, {'id': 2, 'qty': -1}, {'qty': 3}, {'id': 4, 'qty': 'x'}]\n\ndef check(record):\n    if 'id' not in record:\n        raise KeyError('id')\n    if not isinstance(record['qty'], int) or record['qty'] < 0:\n        raise ValueError(f\"bad qty in record {record['id']}\")\n\ndef validate_all(records):\n    errors = []\n    for record in records:\n        try:\n            check(record)\n        except (KeyError, ValueError) as error:\n            errors.append(error)\n    if errors:\n        raise ExceptionGroup('invalid records', errors)\n\ntry:\n    validate_all(records)\nexcept* ValueError as group:\n    print('value errors:', len(group.exceptions))\nexcept* KeyError as group:\n    print('key errors:', len(group.exceptions))",
                'hint': 'Each except* clause receives an ExceptionGroup containing only the matching errors.',
            },
        ],
    },
    # ------------------------------------------------------------------ 45
    {
        'day': 45,
        'title': 'Asynchronous Python',
        'summary': 'Run many waiting tasks at the same time with async, await, and asyncio, the model behind modern web servers and API clients.',
        'source': 'https://docs.python.org/3/library/asyncio-task.html',
        'guide': {
            'concept': 'While one task waits for a network or a timer, asyncio runs other tasks. Code marked async can pause at each await and let the event loop do something useful.',
            'build': 'Concurrent API calls, timeouts with fallbacks, a rate-limited crawler, and a producer–consumer queue.',
            'check': "Change the delays and confirm the order of completion follows them while gather's results keep their original order.",
            'ideas': [
                'async def creates coroutines; await pauses until a result is ready.',
                'gather runs coroutines concurrently and keeps result order.',
                'Timeouts, semaphores, and queues keep concurrency under control.',
            ],
        },
        'example': C('''
            import asyncio

            async def greet(name):
                await asyncio.sleep(0.01)
                return f'hello {name}'

            print(await greet('async'))
        '''),
        'traceTitle': 'Three downloads, one waiter',
        'trace': [
            ['gather(users 0.05s, orders 0.03s, stock 0.01s)', 'All three start'],
            ['0.01s', 'stock finishes first'],
            ['0.03s', 'orders finishes'],
            ['0.05s', 'users finishes; total ≈ 0.05s, not 0.09s'],
        ],
        'topics': [
            {
                'title': 'Coroutines and await',
                'text': [
                    '`async def` defines a coroutine function. Calling it creates a coroutine object; nothing runs until it is awaited. `await` pauses the current coroutine until the awaited one finishes, letting the event loop run other work in the meantime.',
                    'In a normal script you start everything with `asyncio.run(main())`. This lab, like Jupyter, already runs an event loop, so you can write `await` directly at the top level of your code.',
                ],
                'code': C('''
                    import asyncio

                    async def brew(drink, seconds):
                        print(f'start {drink}')
                        await asyncio.sleep(seconds)
                        print(f'done {drink}')
                        return drink

                    result = await brew('tea', 0.01)
                    print('got', result)
                    pending = brew('coffee', 0.01)
                    print(type(pending).__name__)
                    await pending
                '''),
                'variation': 'Remove the final await pending line. What warning or missing output do you notice?',
                'check': ["What does brew('coffee', 0.01) return before it is awaited?",
                          ['A coroutine object that has not started', "The string 'coffee'", 'None'],
                          'Calling a coroutine function only creates the coroutine.'],
                'practice': {
                    'prompt': "Write async def double_later(n) that sleeps for 0.01 seconds and returns n * 2. Await it with 21 and print the result.",
                    'starter': 'import asyncio\n\n# Write double_later, then await it.',
                    'solution': 'import asyncio\n\nasync def double_later(n):\n    await asyncio.sleep(0.01)\n    return n * 2\n\nprint(await double_later(21))',
                    'hint': 'Use await asyncio.sleep(...), never time.sleep(), inside async code.',
                },
            },
            {
                'title': 'Running coroutines concurrently with gather',
                'text': [
                    '`asyncio.gather(a, b, c)` starts all coroutines together and waits for every one. The total time is roughly the slowest task, not the sum of all of them.',
                    'Tasks finish in whatever order their waits end, but `gather` always returns results in the order you passed the coroutines. That makes it easy to match each result to its request.',
                ],
                'code': C('''
                    import asyncio

                    async def fetch(name, delay):
                        await asyncio.sleep(delay)
                        print('finished', name)
                        return name

                    results = await asyncio.gather(
                        fetch('users', 0.05),
                        fetch('orders', 0.03),
                        fetch('stock', 0.01),
                    )
                    print(results)
                '''),
                'variation': "Swap the delays of users and stock and predict both outputs.",
                'check': ['In which order does gather return its results?',
                          ['The order the coroutines were passed in', 'The order they finished', 'Alphabetical order'],
                          'Completion order can vary; result order does not.'],
                'practice': {
                    'prompt': 'Use asyncio.gather to run price(item) for every item concurrently and print the total of the returned prices.',
                    'starter': "import asyncio\n\nPRICES = {'tea': 3, 'cake': 5, 'jam': 4}\n\nasync def price(item):\n    await asyncio.sleep(0.01)\n    return PRICES[item]\n\nitems = ['tea', 'cake', 'jam']\n# Gather the prices and print their sum.",
                    'solution': "import asyncio\n\nPRICES = {'tea': 3, 'cake': 5, 'jam': 4}\n\nasync def price(item):\n    await asyncio.sleep(0.01)\n    return PRICES[item]\n\nitems = ['tea', 'cake', 'jam']\nprices = await asyncio.gather(*(price(item) for item in items))\nprint(sum(prices))",
                    'hint': 'The * unpacks a generator of coroutines into separate arguments for gather.',
                },
            },
            {
                'title': 'Tasks and timeouts',
                'text': [
                    '`asyncio.create_task()` schedules a coroutine to run in the background immediately and returns a task you can await later. Your code can carry on with other work in the meantime.',
                    '`asyncio.wait_for(coro, timeout)` cancels work that takes too long and raises `TimeoutError`. Always put a timeout on anything that talks to the network, and decide what the fallback should be.',
                ],
                'code': C('''
                    import asyncio

                    async def slow_report():
                        await asyncio.sleep(1)
                        return 'fresh report'

                    try:
                        report = await asyncio.wait_for(slow_report(), timeout=0.05)
                    except TimeoutError:
                        report = 'cached report'
                    print(report)

                    task = asyncio.create_task(asyncio.sleep(0.01, result='background done'))
                    print('task started, doing other work')
                    print(await task)
                '''),
                'variation': 'Raise the timeout to 2 seconds and run it again.',
                'check': ['What does wait_for do when the timeout passes?',
                          ['Cancels the coroutine and raises TimeoutError', 'Returns None silently', 'Waits forever'],
                          'The slow work is cancelled so it cannot pile up.'],
                'practice': {
                    'prompt': "Fetch both quotes with a 0.05-second timeout each. Print the quote, or 'unavailable' when it times out.",
                    'starter': "import asyncio\n\nasync def quote(delay, text):\n    await asyncio.sleep(delay)\n    return text\n\njobs = [(0.01, 'Keep going'), (1, 'Too slow')]\n# Print each quote or 'unavailable'.",
                    'solution': "import asyncio\n\nasync def quote(delay, text):\n    await asyncio.sleep(delay)\n    return text\n\njobs = [(0.01, 'Keep going'), (1, 'Too slow')]\nfor delay, text in jobs:\n    try:\n        print(await asyncio.wait_for(quote(delay, text), timeout=0.05))\n    except TimeoutError:\n        print('unavailable')",
                    'hint': 'Wrap each wait_for call in its own try block.',
                },
            },
            {
                'title': 'Limiting concurrency and async iteration',
                'text': [
                    'Firing a thousand requests at once can overwhelm a server. An `asyncio.Semaphore(n)` lets at most n coroutines into a block at a time; the rest wait their turn. Use it with `async with`.',
                    'An async generator uses `yield` inside `async def`, and you consume it with `async for` or an async comprehension. It is how libraries stream rows from databases or messages from sockets.',
                ],
                'code': C('''
                    import asyncio

                    async def ticker(limit):
                        for number in range(1, limit + 1):
                            await asyncio.sleep(0)
                            yield number

                    gate = asyncio.Semaphore(2)
                    active = 0
                    peak = 0

                    async def download(page):
                        global active, peak
                        async with gate:
                            active += 1
                            peak = max(peak, active)
                            await asyncio.sleep(0.01)
                            active -= 1
                        return page * 10

                    print([number async for number in ticker(3)])
                    print(await asyncio.gather(*(download(page) for page in range(5))))
                    print('peak concurrency:', peak)
                '''),
                'variation': 'Change the semaphore to 4 and predict the peak.',
                'check': ['What does Semaphore(2) guarantee?',
                          ['At most two coroutines are inside the block at once', 'Exactly two coroutines run in total', 'Each coroutine runs twice'],
                          'Others wait until a slot is released.'],
                'practice': {
                    'prompt': 'Write an async generator countdown(n) that yields n down to 1 with asyncio.sleep(0) between values. Collect it with an async comprehension and print the list.',
                    'starter': 'import asyncio\n\n# Write countdown, then print the collected values.',
                    'solution': 'import asyncio\n\nasync def countdown(n):\n    while n > 0:\n        await asyncio.sleep(0)\n        yield n\n        n -= 1\n\nprint([value async for value in countdown(4)])',
                    'hint': '[value async for value in countdown(4)] collects an async generator.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Call three services at once',
                'prompt': "Use asyncio.gather to call the three fake services concurrently. Print each 'service: value' line in the order the services are listed, then the sum of the values.",
                'starter': "import asyncio\n\nasync def call(service, delay, value):\n    await asyncio.sleep(delay)\n    return value\n\nservices = [('weather', 0.03, 21), ('traffic', 0.01, 7), ('news', 0.02, 3)]",
                'solution': "import asyncio\n\nasync def call(service, delay, value):\n    await asyncio.sleep(delay)\n    return value\n\nservices = [('weather', 0.03, 21), ('traffic', 0.01, 7), ('news', 0.02, 3)]\nvalues = await asyncio.gather(*(call(*service) for service in services))\nfor (name, _, _), value in zip(services, values):\n    print(f'{name}: {value}')\nprint(sum(values))",
                'hint': 'zip the original list with gather’s results; both are in the same order.',
            },
            {
                'id': 'exercise-2', 'title': 'Fall back on slow responses',
                'prompt': "Write async fetch_with_fallback(name, delay, timeout=0.05) that returns the fetched text, or 'NAME: cached' when it times out. Gather all three calls and print each result.",
                'starter': "import asyncio\n\nasync def fetch(name, delay):\n    await asyncio.sleep(delay)\n    return f'{name}: live'\n\nrequests = [('home', 0.01), ('search', 0.5), ('cart', 0.02)]",
                'solution': "import asyncio\n\nasync def fetch(name, delay):\n    await asyncio.sleep(delay)\n    return f'{name}: live'\n\nasync def fetch_with_fallback(name, delay, timeout=0.05):\n    try:\n        return await asyncio.wait_for(fetch(name, delay), timeout)\n    except TimeoutError:\n        return f'{name}: cached'\n\nrequests = [('home', 0.01), ('search', 0.5), ('cart', 0.02)]\nfor line in await asyncio.gather(*(fetch_with_fallback(name, delay) for name, delay in requests)):\n    print(line)",
                'hint': 'Put the timeout handling inside each coroutine so one slow request cannot fail the whole gather.',
            },
            {
                'id': 'project', 'title': 'Crawl a site politely',
                'prompt': "Starting from 'home', crawl the fake SITE one level at a time. Fetch every page of a level concurrently with gather, but allow at most 2 fetches at once using a Semaphore. Print 'level N: pages' with the pages sorted, then 'visited K pages' and 'peak concurrency: P'.",
                'starter': "import asyncio\n\nSITE = {\n    'home': ['about', 'blog', 'shop'],\n    'about': ['team'],\n    'blog': ['post-1', 'post-2', 'home'],\n    'shop': ['cart', 'blog'],\n    'team': [], 'post-1': ['post-2'], 'post-2': [], 'cart': [],\n}\n\n# Write fetch(page) with a 0.01 second delay that returns SITE[page].",
                'solution': C('''
                    import asyncio

                    SITE = {
                        'home': ['about', 'blog', 'shop'],
                        'about': ['team'],
                        'blog': ['post-1', 'post-2', 'home'],
                        'shop': ['cart', 'blog'],
                        'team': [], 'post-1': ['post-2'], 'post-2': [], 'cart': [],
                    }
                    gate = asyncio.Semaphore(2)
                    active = peak = 0

                    async def fetch(page):
                        global active, peak
                        async with gate:
                            active += 1
                            peak = max(peak, active)
                            await asyncio.sleep(0.01)
                            active -= 1
                            return SITE[page]

                    visited = {'home'}
                    level, frontier = 0, ['home']
                    while frontier:
                        print(f'level {level}: {", ".join(sorted(frontier))}')
                        pages = await asyncio.gather(*(fetch(page) for page in frontier))
                        frontier = sorted({link for links in pages for link in links} - visited)
                        visited.update(frontier)
                        level += 1
                    print(f'visited {len(visited)} pages')
                    print(f'peak concurrency: {peak}')
                '''),
                'hint': 'Keep a visited set. The next frontier is every link found on this level that has not been visited yet.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Producer and consumers with a queue', 'optional': True,
                'prompt': "A producer puts the jobs on an asyncio.Queue. Two consumer tasks take jobs, wait job * 0.01 seconds, and record 'worker:job'. Use queue.join() to wait for all jobs, then cancel the consumers. Print the total number of processed jobs and the sorted list of processed job numbers.",
                'starter': 'import asyncio\n\njobs = [3, 1, 2, 5, 4]\nprocessed = []\n# Write producer and consumer, start them, and wait with queue.join().',
                'solution': C('''
                    import asyncio

                    jobs = [3, 1, 2, 5, 4]
                    processed = []
                    queue = asyncio.Queue()

                    async def consumer(name):
                        while True:
                            job = await queue.get()
                            await asyncio.sleep(job * 0.01)
                            processed.append(f'{name}:{job}')
                            queue.task_done()

                    for job in jobs:
                        queue.put_nowait(job)
                    workers = [asyncio.create_task(consumer(f'w{number}')) for number in (1, 2)]
                    await queue.join()
                    for worker in workers:
                        worker.cancel()
                    print(len(processed))
                    print(sorted(int(item.split(':')[1]) for item in processed))
                '''),
                'hint': 'Call queue.task_done() after each job so queue.join() knows when everything is finished.',
            },
        ],
    },
    # ------------------------------------------------------------------ 46
    {
        'day': 46,
        'title': 'Performance and algorithms',
        'summary': 'Reason about how code scales with Big-O, pick the right data structure, and make slow code fast without guessing.',
        'source': 'https://wiki.python.org/moin/TimeComplexity',
        'guide': {
            'concept': 'How long code takes depends mostly on how the work grows with the input. Choosing a set instead of a list, or caching repeated work, can turn hours into milliseconds.',
            'build': 'Search comparisons, de-duplication, top-k selection, a two-sum solver, and an optimized report.',
            'check': 'Count operations on a small input and a larger one. If doubling the input quadruples the count, the algorithm is quadratic.',
            'ideas': [
                'Big-O describes growth: O(1), O(log n), O(n), O(n²).',
                'Sets and dicts make membership checks constant time.',
                'Measure first, then optimize the slowest part.',
            ],
        },
        'example': C('''
            values = list(range(10))
            lookup = set(values)
            print(9 in values, 9 in lookup)
        '''),
        'traceTitle': 'Binary search halves the problem',
        'trace': [
            ['1,000,000 items', 'Check the middle'],
            ['500,000 left', 'Check the middle again'],
            ['… 20 steps …', 'Each step halves the range'],
            ['Found', 'log₂(1,000,000) ≈ 20 comparisons'],
        ],
        'topics': [
            {
                'title': 'Big-O by counting steps',
                'text': [
                    'Big-O notation describes how the number of steps grows as the input grows. A linear search checks items one by one, O(n). Binary search on sorted data halves the remaining range each step, O(log n).',
                    'Counting steps, as below, makes the difference concrete without depending on how fast a particular computer is. A million items need a million checks one way and about twenty the other.',
                ],
                'code': C('''
                    def linear_search(items, target):
                        steps = 0
                        for item in items:
                            steps += 1
                            if item == target:
                                break
                        return steps

                    def binary_search(items, target):
                        low, high, steps = 0, len(items) - 1, 0
                        while low <= high:
                            steps += 1
                            middle = (low + high) // 2
                            if items[middle] == target:
                                break
                            if items[middle] < target:
                                low = middle + 1
                            else:
                                high = middle - 1
                        return steps

                    data = list(range(1_000_000))
                    print(linear_search(data, 999_999))
                    print(binary_search(data, 999_999))
                '''),
                'variation': 'Search for 0 with both functions. Which one wins now?',
                'check': ['Why can binary search not be used on an unsorted list?',
                          ['It relies on order to discard half the items', 'It only works on numbers', 'Unsorted lists are too short'],
                          'Without order, the middle value says nothing about where the target is.'],
                'practice': {
                    'prompt': 'Count how many times the inner body runs for every ordered pair (i, j) with i and j in range(n), and for unique pairs with i < j. Print both counts for n = 6.',
                    'starter': 'n = 6\npairs = 0\nunique = 0\n# Use two nested loops.',
                    'solution': 'n = 6\npairs = 0\nunique = 0\nfor i in range(n):\n    for j in range(n):\n        pairs += 1\n        if i < j:\n            unique += 1\nprint(pairs, unique)',
                    'hint': 'Nested loops over n items run n * n times, which is O(n²).',
                },
            },
            {
                'title': 'Choose the right data structure',
                'text': [
                    '`x in a_list` scans every item, O(n). `x in a_set` or `key in a_dict` uses hashing and takes roughly the same time no matter how large the collection is, O(1) on average. When you check membership repeatedly, convert to a set once.',
                    '`timeit` measures small pieces of code by running them many times. Compare relative results rather than absolute times, because those depend on the machine.',
                ],
                'code': C('''
                    import timeit

                    items_list = list(range(20_000))
                    items_set = set(items_list)
                    list_time = timeit.timeit(lambda: 19_999 in items_list, number=200)
                    set_time = timeit.timeit(lambda: 19_999 in items_set, number=200)
                    print('set is faster:', set_time < list_time)
                    print('same answer:', (19_999 in items_list) == (19_999 in items_set))

                    first_seen = list(dict.fromkeys([3, 1, 3, 2, 1]))
                    print(first_seen)
                '''),
                'variation': 'Search for 0 instead of 19_999. Is the list still much slower?',
                'check': ['Which collection gives average O(1) membership checks?',
                          ['set', 'list', 'tuple'],
                          'Sets hash their items to find them directly.'],
                'practice': {
                    'prompt': 'Print the customers in new_orders who are not already in known, keeping their order. Convert known to a set first.',
                    'starter': "known = ['ana', 'ben', 'cy', 'dee']\nnew_orders = ['eve', 'ben', 'fay', 'ana', 'gus']",
                    'solution': "known = ['ana', 'ben', 'cy', 'dee']\nnew_orders = ['eve', 'ben', 'fay', 'ana', 'gus']\nknown_set = set(known)\nprint([name for name in new_orders if name not in known_set])",
                    'hint': 'Build the set once, outside the comprehension.',
                },
            },
            {
                'title': 'Stop repeating work',
                'text': [
                    'The naive recursive Fibonacci recomputes the same values again and again, so its call count grows exponentially. Remembering each answer the first time (memoization) means each value is computed once.',
                    'The same idea appears everywhere: compute something outside a loop instead of inside it, cache expensive lookups, and precompute indexes. Counting calls proves the improvement.',
                ],
                'code': C('''
                    calls = 0

                    def slow_fib(n):
                        global calls
                        calls += 1
                        return n if n < 2 else slow_fib(n - 1) + slow_fib(n - 2)

                    print(slow_fib(20), 'in', calls, 'calls')

                    calls = 0
                    memo = {}

                    def fast_fib(n):
                        global calls
                        calls += 1
                        if n not in memo:
                            memo[n] = n if n < 2 else fast_fib(n - 1) + fast_fib(n - 2)
                        return memo[n]

                    print(fast_fib(20), 'in', calls, 'calls')
                '''),
                'variation': 'Try n = 25 for both and compare how the call counts grow.',
                'check': ['Why is fast_fib so much faster?',
                          ['Each value is computed once and then reused', 'Dictionaries make arithmetic faster', 'It skips odd numbers'],
                          'Memoization removes the repeated subproblems.'],
                'practice': {
                    'prompt': 'The loop recomputes max(values) on every pass. Compute the threshold (half of the maximum) once, then print how many values reach it, followed by the threshold itself.',
                    'starter': 'values = [12, 40, 7, 33, 25, 19, 40, 3]\ncount = 0\nfor value in values:\n    if value >= max(values) / 2:\n        count += 1\nprint(count)',
                    'solution': 'values = [12, 40, 7, 33, 25, 19, 40, 3]\nthreshold = max(values) / 2\ncount = sum(1 for value in values if value >= threshold)\nprint(count, threshold)',
                    'hint': 'Store max(values) / 2 in a variable. Print the count followed by the threshold.',
                },
            },
            {
                'title': 'Heaps and sorting for top-k',
                'text': [
                    'Sorting everything to take the top three is O(n log n). `heapq.nlargest(k, items)` keeps only k candidates and runs in about O(n log k), which matters when n is large and k is small.',
                    'A min-heap of fixed size works the same way by hand: push each value and pop the smallest whenever the heap grows past k. What remains are the k largest values.',
                ],
                'code': C('''
                    import heapq

                    scores = [72, 95, 88, 61, 99, 84]
                    print(heapq.nlargest(3, scores))
                    print(sorted(scores, reverse=True)[:3])

                    heap = []
                    for score in scores:
                        heapq.heappush(heap, score)
                        if len(heap) > 3:
                            heapq.heappop(heap)
                    print(sorted(heap, reverse=True))
                '''),
                'variation': 'Use heapq.nsmallest(2, scores).',
                'check': ['What does heapq.heappop remove from a heap?',
                          ['The smallest item', 'The largest item', 'The last item added'],
                          "Python's heapq is a min-heap."],
                'practice': {
                    'prompt': 'Use heapq.nsmallest with a key to print the names of the two cheapest products.',
                    'starter': "import heapq\n\nproducts = [('lamp', 40), ('pen', 2), ('desk', 150), ('mug', 9)]",
                    'solution': "import heapq\n\nproducts = [('lamp', 40), ('pen', 2), ('desk', 150), ('mug', 9)]\nprint([name for name, _ in heapq.nsmallest(2, products, key=lambda product: product[1])])",
                    'hint': 'key=lambda product: product[1] compares by price.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Solve two-sum in one pass',
                'prompt': 'Return the indexes of the two numbers that add up to target using a dictionary of values already seen, so the list is scanned only once. Print the result for each test case.',
                'starter': 'def two_sum(numbers, target):\n    pass\n\nprint(two_sum([2, 7, 11, 15], 9))\nprint(two_sum([3, 2, 4], 6))\nprint(two_sum([1, 5, 9], 100))',
                'solution': 'def two_sum(numbers, target):\n    seen = {}\n    for index, number in enumerate(numbers):\n        if target - number in seen:\n            return [seen[target - number], index]\n        seen[number] = index\n    return None\n\nprint(two_sum([2, 7, 11, 15], 9))\nprint(two_sum([3, 2, 4], 6))\nprint(two_sum([1, 5, 9], 100))',
                'hint': 'For each number, check whether its complement target - number is already in the dictionary.',
            },
            {
                'id': 'exercise-2', 'title': 'Find duplicates in linear time',
                'prompt': 'Return the sorted list of values that appear more than once, using sets rather than nested loops or list.count().',
                'starter': 'def duplicates(values):\n    pass\n\nprint(duplicates([4, 1, 7, 4, 9, 1, 4]))\nprint(duplicates([1, 2, 3]))',
                'solution': 'def duplicates(values):\n    seen, repeated = set(), set()\n    for value in values:\n        if value in seen:\n            repeated.add(value)\n        seen.add(value)\n    return sorted(repeated)\n\nprint(duplicates([4, 1, 7, 4, 9, 1, 4]))\nprint(duplicates([1, 2, 3]))',
                'hint': 'Keep one set of values seen so far and another of values seen twice.',
            },
            {
                'id': 'project', 'title': 'Optimize a slow report',
                'prompt': 'slow_common is O(n²). Write fast_common with the same output using a set. Print whether both results are equal, the number of common customers, and the first five in order.',
                'starter': "yesterday = [f'c{n}' for n in range(0, 4000, 3)]\ntoday = [f'c{n}' for n in range(0, 4000, 5)]\n\ndef slow_common(a, b):\n    return [customer for customer in a if customer in b]\n\n# Write fast_common.",
                'solution': "yesterday = [f'c{n}' for n in range(0, 4000, 3)]\ntoday = [f'c{n}' for n in range(0, 4000, 5)]\n\ndef slow_common(a, b):\n    return [customer for customer in a if customer in b]\n\ndef fast_common(a, b):\n    lookup = set(b)\n    return [customer for customer in a if customer in lookup]\n\nfast = fast_common(yesterday, today)\nprint(fast == slow_common(yesterday, today))\nprint(len(fast))\nprint(fast[:5])",
                'hint': 'Build set(b) once so each membership check is constant time.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Sliding-window maximum sum', 'optional': True,
                'prompt': 'Find the largest sum of k consecutive values in O(n) by sliding a window: add the new value and subtract the one that leaves. Print the best sum and the starting index of that window for k = 3.',
                'starter': 'values = [4, -1, 2, 7, -3, 8, 1, -6, 5]\nk = 3',
                'solution': 'values = [4, -1, 2, 7, -3, 8, 1, -6, 5]\nk = 3\nwindow = sum(values[:k])\nbest, start = window, 0\nfor index in range(k, len(values)):\n    window += values[index] - values[index - k]\n    if window > best:\n        best, start = window, index - k + 1\nprint(best, start)',
                'hint': 'Each step, add values[index] and subtract values[index - k].',
            },
        ],
    },
    # ------------------------------------------------------------------ 47
    {
        'day': 47,
        'title': 'Design patterns and clean architecture',
        'summary': 'Structure larger programs with composition, abstract interfaces, strategies, and events so they stay easy to change and test.',
        'source': 'https://docs.python.org/3/library/abc.html',
        'guide': {
            'concept': 'Well-designed code depends on small interfaces rather than concrete classes. Swapping an email sender, a pricing rule, or a storage backend should not require rewriting the code that uses it.',
            'build': 'A notifier with pluggable senders, a pricing strategy registry, an event bus, and a repository-backed service.',
            'check': 'Replace one dependency with a fake and confirm the rest of the code still runs unchanged.',
            'ideas': [
                'Composition and dependency injection beat deep inheritance.',
                'ABCs and Protocols describe what an object must do.',
                'Strategies, registries, and events keep features pluggable.',
            ],
        },
        'example': C('''
            def shout(text):
                return text.upper()

            def whisper(text):
                return text.lower()

            for style in (shout, whisper):
                print(style('Hello'))
        '''),
        'traceTitle': 'Publishing an event',
        'trace': [
            ["subscribe('order_paid', receipt)", 'Handler registered'],
            ["subscribe('order_paid', loyalty)", 'Second handler registered'],
            ["publish('order_paid', ...)", 'Both handlers run in order'],
            ['Publisher', 'Never imports either handler'],
        ],
        'topics': [
            {
                'title': 'Composition and dependency injection',
                'text': [
                    "Instead of hard-coding which sender a notifier uses, pass the sender in. This is dependency injection: the object receives its collaborators rather than creating them. Any object with a matching `send` method works, including a fake one in tests.",
                    'Composition ("has a") is usually more flexible than inheritance ("is a"). A Notifier has a sender; it does not need to be an EmailNotifier subclass for every channel.',
                ],
                'code': C('''
                    class EmailSender:
                        def send(self, to, text):
                            return f'email to {to}: {text}'

                    class SmsSender:
                        def send(self, to, text):
                            return f'sms to {to}: {text}'

                    class Notifier:
                        def __init__(self, sender):
                            self.sender = sender

                        def welcome(self, user):
                            return self.sender.send(user, 'Welcome aboard!')

                    print(Notifier(EmailSender()).welcome('ada@example.com'))
                    print(Notifier(SmsSender()).welcome('+15550100'))
                '''),
                'variation': 'Write a ConsoleSender that returns a different format and pass it in.',
                'check': ['What makes Notifier easy to test?',
                          ['Its sender is passed in, so a fake can replace it', 'It inherits from EmailSender', 'It has no methods'],
                          'Injected dependencies can be swapped without changing Notifier.'],
                'practice': {
                    'prompt': "Write a Greeter that receives a clock function in __init__ and greets with 'Good morning' before 12 and 'Good afternoon' otherwise. Inject two fake clocks returning 9 and 15 and print both greetings for 'Lin'.",
                    'starter': 'class Greeter:\n    pass\n',
                    'solution': "class Greeter:\n    def __init__(self, clock):\n        self.clock = clock\n\n    def greet(self, name):\n        part = 'morning' if self.clock() < 12 else 'afternoon'\n        return f'Good {part}, {name}'\n\nprint(Greeter(lambda: 9).greet('Lin'))\nprint(Greeter(lambda: 15).greet('Lin'))",
                    'hint': 'A lambda that returns a fixed hour makes the time predictable.',
                },
            },
            {
                'title': 'Abstract base classes and protocols',
                'text': [
                    'An abstract base class (ABC) declares methods that every subclass must implement. Python refuses to create an instance until all abstract methods exist, so a missing method fails early with a clear error.',
                    "`typing.Protocol` describes an interface structurally: any object with the right methods fits, no inheritance needed. That is Python's duck typing, made visible to type checkers.",
                ],
                'code': C('''
                    from abc import ABC, abstractmethod
                    from typing import Protocol

                    class Shape(ABC):
                        @abstractmethod
                        def area(self) -> float: ...

                    class Circle(Shape):
                        def __init__(self, radius):
                            self.radius = radius

                        def area(self):
                            return round(3.14159 * self.radius ** 2, 2)

                    try:
                        Shape()
                    except TypeError:
                        print('cannot create an abstract Shape')
                    print(Circle(2).area())

                    class Closable(Protocol):
                        def close(self) -> None: ...

                    def shutdown(resources: list[Closable]) -> None:
                        for resource in resources:
                            resource.close()

                    class Socket:
                        def close(self):
                            print('socket closed')

                    class Cache:
                        def close(self):
                            print('cache flushed')

                    shutdown([Socket(), Cache()])
                '''),
                'variation': 'Create a Square(Shape) without area() and try to instantiate it.',
                'check': ['What does a Protocol require of a class?',
                          ['Only that it has the listed methods', 'That it inherits from the Protocol', 'That it is registered with abc'],
                          'Protocols use structural typing.'],
                'practice': {
                    'prompt': 'Create an ABC Storage with abstract save(key, value) and load(key). Implement MemoryStorage with a dict. Save and load one value and print it, then print whether MemoryStorage is a subclass of Storage.',
                    'starter': 'from abc import ABC, abstractmethod\n\n# Write Storage and MemoryStorage.',
                    'solution': "from abc import ABC, abstractmethod\n\nclass Storage(ABC):\n    @abstractmethod\n    def save(self, key, value): ...\n\n    @abstractmethod\n    def load(self, key): ...\n\nclass MemoryStorage(Storage):\n    def __init__(self):\n        self.data = {}\n\n    def save(self, key, value):\n        self.data[key] = value\n\n    def load(self, key):\n        return self.data[key]\n\nstore = MemoryStorage()\nstore.save('theme', 'dark')\nprint(store.load('theme'))\nprint(issubclass(MemoryStorage, Storage))",
                    'hint': 'Decorate both methods with @abstractmethod in Storage and implement both in MemoryStorage.',
                },
            },
            {
                'title': 'Strategies and registries',
                'text': [
                    'The strategy pattern puts each variation of an algorithm in its own function and picks one at run time. In Python, functions are objects, so a dictionary of functions is often all you need.',
                    'A registering decorator adds each strategy to that dictionary as it is defined. Adding a new pricing plan then means writing one decorated function, with no if/elif chain to edit.',
                ],
                'code': C('''
                    PRICING = {}

                    def strategy(name):
                        def register(func):
                            PRICING[name] = func
                            return func
                        return register

                    @strategy('regular')
                    def regular(total):
                        return total

                    @strategy('member')
                    def member(total):
                        return round(total * 0.9, 2)

                    @strategy('bulk')
                    def bulk(total):
                        return total - 15 if total >= 100 else total

                    def checkout(total, plan='regular'):
                        try:
                            return PRICING[plan](total)
                        except KeyError:
                            raise ValueError(f'unknown plan: {plan}') from None

                    for plan in PRICING:
                        print(plan, checkout(120, plan))
                '''),
                'variation': "Add a 'staff' plan with 30% off using only one new function.",
                'check': ['What do you change to add a new pricing plan?',
                          ['Write one new decorated function', 'Edit checkout with another elif', 'Subclass PRICING'],
                          'The registry picks up new strategies automatically.'],
                'practice': {
                    'prompt': "Build a FORMATS registry with a decorator. Register 'upper' and 'title' formatters, then print 'python patterns' in each format in registration order.",
                    'starter': 'FORMATS = {}\n\n# Write the register decorator and two formatters.',
                    'solution': "FORMATS = {}\n\ndef register(name):\n    def decorator(func):\n        FORMATS[name] = func\n        return func\n    return decorator\n\n@register('upper')\ndef upper(text):\n    return text.upper()\n\n@register('title')\ndef title(text):\n    return text.title()\n\nfor name, formatter in FORMATS.items():\n    print(name, formatter('python patterns'))",
                    'hint': 'The decorator stores the function in FORMATS and returns it unchanged.',
                },
            },
            {
                'title': 'Events and observers',
                'text': [
                    'An event bus lets one part of a program announce that something happened without knowing who cares. Handlers subscribe to an event name; publishing calls each of them in turn.',
                    'This keeps modules loosely coupled: the payment code publishes `order_paid`, and receipts, loyalty points, and analytics react independently. Adding a new reaction never touches the payment code.',
                ],
                'code': C('''
                    from collections import defaultdict

                    class EventBus:
                        def __init__(self):
                            self._handlers = defaultdict(list)

                        def subscribe(self, event, handler):
                            self._handlers[event].append(handler)

                        def publish(self, event, **data):
                            return [handler(**data) for handler in self._handlers[event]]

                    bus = EventBus()
                    bus.subscribe('order_paid', lambda order_id, amount: f'receipt for #{order_id}')
                    bus.subscribe('order_paid', lambda order_id, amount: f'loyalty +{amount // 10} points')
                    for message in bus.publish('order_paid', order_id=7, amount=125):
                        print(message)
                    print(bus.publish('unknown_event'))
                '''),
                'variation': 'Subscribe a third handler that returns an analytics message.',
                'check': ['What does the publisher need to know about subscribers?',
                          ['Nothing beyond the event name and data', 'Every handler’s module', 'How many handlers exist'],
                          'Loose coupling is the point of the pattern.'],
                'practice': {
                    'prompt': "Create an EventBus, subscribe two handlers to 'signup' that print 'welcome email to NAME' and 'add NAME to newsletter', then publish signup for 'Mo'.",
                    'starter': 'from collections import defaultdict\n\nclass EventBus:\n    def __init__(self):\n        self._handlers = defaultdict(list)\n\n    def subscribe(self, event, handler):\n        self._handlers[event].append(handler)\n\n    def publish(self, event, **data):\n        for handler in self._handlers[event]:\n            handler(**data)\n\n# Subscribe two handlers and publish one event.',
                    'solution': "from collections import defaultdict\n\nclass EventBus:\n    def __init__(self):\n        self._handlers = defaultdict(list)\n\n    def subscribe(self, event, handler):\n        self._handlers[event].append(handler)\n\n    def publish(self, event, **data):\n        for handler in self._handlers[event]:\n            handler(**data)\n\nbus = EventBus()\nbus.subscribe('signup', lambda name: print(f'welcome email to {name}'))\nbus.subscribe('signup', lambda name: print(f'add {name} to newsletter'))\nbus.publish('signup', name='Mo')",
                    'hint': "Handlers receive the keyword data, so each lambda takes name.",
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Replace if/elif with strategies',
                'prompt': "Rewrite shipping_cost so each method ('standard', 'express', 'pickup') is a separate function in a RATES dictionary. Unknown methods should raise ValueError. Print the cost for each starter order, or 'error: MESSAGE'.",
                'starter': "def shipping_cost(weight, method):\n    if method == 'standard':\n        return 5 + weight * 1.5\n    elif method == 'express':\n        return 12 + weight * 2.5\n    elif method == 'pickup':\n        return 0\n    raise ValueError(f'unknown method: {method}')\n\norders = [(2, 'standard'), (2, 'express'), (8, 'pickup'), (1, 'drone')]",
                'solution': "def standard(weight):\n    return 5 + weight * 1.5\n\ndef express(weight):\n    return 12 + weight * 2.5\n\ndef pickup(weight):\n    return 0\n\nRATES = {'standard': standard, 'express': express, 'pickup': pickup}\n\ndef shipping_cost(weight, method):\n    if method not in RATES:\n        raise ValueError(f'unknown method: {method}')\n    return RATES[method](weight)\n\norders = [(2, 'standard'), (2, 'express'), (8, 'pickup'), (1, 'drone')]\nfor weight, method in orders:\n    try:\n        print(method, shipping_cost(weight, method))\n    except ValueError as error:\n        print('error:', error)",
                'hint': 'Print the method name followed by its cost so each line is easy to read.',
            },
            {
                'id': 'exercise-2', 'title': 'Separate storage from business rules',
                'prompt': "Write InMemoryUserRepository with add(user) and get(email), and a UserService that receives a repository and implements register(email, name), rejecting duplicate emails with ValueError('email already registered'). Register Ada and Lin, try Ada again, then print both stored names and the error message.",
                'starter': '# Write InMemoryUserRepository and UserService.\n',
                'solution': "class InMemoryUserRepository:\n    def __init__(self):\n        self._users = {}\n\n    def add(self, user):\n        self._users[user['email']] = user\n\n    def get(self, email):\n        return self._users.get(email)\n\nclass UserService:\n    def __init__(self, repository):\n        self.repository = repository\n\n    def register(self, email, name):\n        if self.repository.get(email):\n            raise ValueError('email already registered')\n        user = {'email': email, 'name': name}\n        self.repository.add(user)\n        return user\n\nservice = UserService(InMemoryUserRepository())\nservice.register('ada@example.com', 'Ada')\nservice.register('lin@example.com', 'Lin')\ntry:\n    service.register('ada@example.com', 'Ada again')\nexcept ValueError as error:\n    message = str(error)\nfor email in ['ada@example.com', 'lin@example.com']:\n    print(service.repository.get(email)['name'])\nprint(message)",
                'hint': 'The service never touches a dictionary directly; it only calls repository methods.',
            },
            {
                'id': 'project', 'title': 'Build a pluggable notification service',
                'prompt': "Combine the patterns: senders register themselves in a CHANNELS registry by name; NotificationService receives an EventBus and subscribes to 'order_shipped'; on that event it sends through every channel the customer prefers. Use a RecordingSender for 'email' and 'sms' that stores messages. Publish two shipments and print every recorded message, then the total count.",
                'starter': C('''
                    from collections import defaultdict

                    class EventBus:
                        def __init__(self):
                            self._handlers = defaultdict(list)

                        def subscribe(self, event, handler):
                            self._handlers[event].append(handler)

                        def publish(self, event, **data):
                            for handler in self._handlers[event]:
                                handler(**data)

                    customers = {'ada': ['email', 'sms'], 'lin': ['email']}
                    # Write CHANNELS, RecordingSender, and NotificationService.
                '''),
                'solution': C('''
                    from collections import defaultdict

                    class EventBus:
                        def __init__(self):
                            self._handlers = defaultdict(list)

                        def subscribe(self, event, handler):
                            self._handlers[event].append(handler)

                        def publish(self, event, **data):
                            for handler in self._handlers[event]:
                                handler(**data)

                    customers = {'ada': ['email', 'sms'], 'lin': ['email']}
                    CHANNELS = {}

                    class RecordingSender:
                        def __init__(self, channel):
                            self.channel = channel
                            self.sent = []
                            CHANNELS[channel] = self

                        def send(self, customer, text):
                            self.sent.append(f'[{self.channel}] {customer}: {text}')

                    class NotificationService:
                        def __init__(self, bus, customers):
                            self.customers = customers
                            bus.subscribe('order_shipped', self.on_shipped)

                        def on_shipped(self, customer, order_id):
                            for channel in self.customers[customer]:
                                CHANNELS[channel].send(customer, f'order #{order_id} is on its way')

                    RecordingSender('email')
                    RecordingSender('sms')
                    bus = EventBus()
                    NotificationService(bus, customers)
                    bus.publish('order_shipped', customer='ada', order_id=101)
                    bus.publish('order_shipped', customer='lin', order_id=102)
                    messages = [message for sender in CHANNELS.values() for message in sender.sent]
                    for message in messages:
                        print(message)
                    print(len(messages), 'messages')
                '''),
                'hint': 'NotificationService subscribes its own on_shipped method; the bus calls it with the published keyword data.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Undo with the command pattern', 'optional': True,
                'prompt': "Represent each edit to a text document as a command object with do() and undo(). An Editor runs commands, keeps a history, and supports undo(). Run Append('Hello'), Append(' world'), Replace('world', 'there'), print the text, undo twice, and print the text after each undo.",
                'starter': "class Document:\n    def __init__(self):\n        self.text = ''\n\n# Write Append, Replace, and Editor.",
                'solution': "class Document:\n    def __init__(self):\n        self.text = ''\n\nclass Append:\n    def __init__(self, extra):\n        self.extra = extra\n\n    def do(self, document):\n        document.text += self.extra\n\n    def undo(self, document):\n        document.text = document.text[:-len(self.extra)]\n\nclass Replace:\n    def __init__(self, old, new):\n        self.old, self.new = old, new\n        self.previous = None\n\n    def do(self, document):\n        self.previous = document.text\n        document.text = document.text.replace(self.old, self.new)\n\n    def undo(self, document):\n        document.text = self.previous\n\nclass Editor:\n    def __init__(self):\n        self.document = Document()\n        self.history = []\n\n    def run(self, command):\n        command.do(self.document)\n        self.history.append(command)\n\n    def undo(self):\n        self.history.pop().undo(self.document)\n\neditor = Editor()\nfor command in [Append('Hello'), Append(' world'), Replace('world', 'there')]:\n    editor.run(command)\nprint(editor.document.text)\neditor.undo()\nprint(editor.document.text)\neditor.undo()\nprint(editor.document.text)",
                'hint': 'Each command remembers just enough to reverse itself. Undo pops the most recent command.',
            },
        ],
    },
    # ------------------------------------------------------------------ 48
    {
        'day': 48,
        'title': 'Capstone: a tested event-ticketing engine',
        'summary': 'Bring the advanced course together in one realistic project: typed models, business rules, a service layer, events, and tests.',
        'source': 'https://docs.python.org/3/tutorial/classes.html',
        'guide': {
            'concept': 'Real software combines many techniques. A clear domain model, explicit errors, a service that enforces the rules, and tests that prove them make code you can trust and extend.',
            'build': 'A ticketing engine that sells seats, enforces limits, keeps a waitlist, publishes events, and ships with tests.',
            'check': 'For every rule, write one test that passes and one input that should be rejected.',
            'ideas': [
                'Model the domain with dataclasses and enums.',
                'Keep business rules in one service with specific exceptions.',
                'Prove behaviour with tests before calling it done.',
            ],
        },
        'example': C('''
            from dataclasses import dataclass

            @dataclass
            class Event:
                name: str
                capacity: int
                sold: int = 0

                @property
                def remaining(self) -> int:
                    return self.capacity - self.sold

            concert = Event('Jazz night', 100, sold=97)
            print(concert.remaining)
        '''),
        'traceTitle': 'Buying the last seats',
        'trace': [
            ["buy('ada', 2)", 'remaining 3 → 1'],
            ["buy('lin', 2)", 'SoldOut · lin joins the waitlist'],
            ["refund('ada')", '2 seats return'],
            ['Waitlist', "lin is offered the seats; 'seats_released' is published"],
        ],
        'topics': [
            {
                'title': 'Model the domain',
                'text': [
                    'Start a project by naming its nouns and their states. An event has a capacity; a ticket belongs to a buyer and is either active or refunded. Dataclasses and enums turn that description directly into code.',
                    'Derived values such as `remaining` should be computed properties rather than stored numbers. Storing them invites the two values to drift apart.',
                ],
                'code': C('''
                    from dataclasses import dataclass, field
                    from enum import Enum

                    class TicketStatus(Enum):
                        ACTIVE = 'active'
                        REFUNDED = 'refunded'

                    @dataclass
                    class Ticket:
                        buyer: str
                        seats: int
                        status: TicketStatus = TicketStatus.ACTIVE

                    @dataclass
                    class Event:
                        name: str
                        capacity: int
                        tickets: list[Ticket] = field(default_factory=list)

                        @property
                        def sold(self) -> int:
                            return sum(t.seats for t in self.tickets if t.status is TicketStatus.ACTIVE)

                        @property
                        def remaining(self) -> int:
                            return self.capacity - self.sold

                    event = Event('Jazz night', 10)
                    event.tickets.append(Ticket('ada', 3))
                    event.tickets.append(Ticket('lin', 2, TicketStatus.REFUNDED))
                    print(event.sold, event.remaining)
                '''),
                'variation': 'Refund Ada’s ticket by changing its status and print remaining again.',
                'check': ['Why is sold a property instead of a stored number?',
                          ['It is always computed from the tickets, so it cannot drift', 'Properties are faster than attributes', 'Dataclasses cannot store integers'],
                          'A single source of truth avoids inconsistent data.'],
                'practice': {
                    'prompt': 'Create a dataclass Venue(name, rows, seats_per_row) with a capacity property. Print Venue("Hall A", 12, 20).capacity.',
                    'starter': 'from dataclasses import dataclass\n\n# Write Venue here.',
                    'solution': "from dataclasses import dataclass\n\n@dataclass\nclass Venue:\n    name: str\n    rows: int\n    seats_per_row: int\n\n    @property\n    def capacity(self) -> int:\n        return self.rows * self.seats_per_row\n\nprint(Venue('Hall A', 12, 20).capacity)",
                    'hint': 'Capacity is rows multiplied by seats per row.',
                },
            },
            {
                'title': 'Business rules and errors',
                'text': [
                    'Rules belong in one place: a service method that checks them before changing any state. Raise a specific exception for each broken rule so callers and tests can tell them apart.',
                    'Check every rule before mutating anything. If a purchase fails halfway, nothing should have changed. That property is what makes a system predictable.',
                ],
                'code': C('''
                    class BookingError(Exception):
                        pass

                    class SoldOut(BookingError):
                        pass

                    class LimitExceeded(BookingError):
                        pass

                    def check_purchase(remaining, already_owned, seats, limit=4):
                        if seats < 1:
                            raise BookingError('buy at least one seat')
                        if already_owned + seats > limit:
                            raise LimitExceeded(f'limit is {limit} seats per buyer')
                        if seats > remaining:
                            raise SoldOut(f'only {remaining} seats left')

                    for args in [(10, 0, 2), (10, 3, 2), (1, 0, 2), (5, 0, 0)]:
                        try:
                            check_purchase(*args)
                            print(args, 'ok')
                        except BookingError as error:
                            print(args, type(error).__name__, '-', error)
                '''),
                'variation': 'Swap the order of the limit and sold-out checks. Does any outcome change?',
                'check': ['Why validate every rule before changing state?',
                          ['A rejected request should leave nothing half-changed', 'Python requires it', 'It makes exceptions faster'],
                          'Validate first, then mutate, so failures are clean.'],
                'practice': {
                    'prompt': "Write check_refund(ticket_owner, requester, status) that raises PermissionError('not your ticket') or ValueError('already refunded'). Try the three starter cases and print 'ok' or the error class and message.",
                    'starter': "cases = [('ada', 'ada', 'active'), ('ada', 'lin', 'active'), ('ada', 'ada', 'refunded')]\n# Write check_refund and test each case.",
                    'solution': "cases = [('ada', 'ada', 'active'), ('ada', 'lin', 'active'), ('ada', 'ada', 'refunded')]\n\ndef check_refund(ticket_owner, requester, status):\n    if ticket_owner != requester:\n        raise PermissionError('not your ticket')\n    if status == 'refunded':\n        raise ValueError('already refunded')\n\nfor case in cases:\n    try:\n        check_refund(*case)\n        print('ok')\n    except (PermissionError, ValueError) as error:\n        print(type(error).__name__, error)",
                    'hint': 'Catch both exception types in one except clause with a tuple.',
                },
            },
            {
                'title': 'A service layer with a waitlist and events',
                'text': [
                    'The service coordinates the model and the rules. It is the only code that changes tickets, so every rule is enforced on every path. When something interesting happens, it publishes an event instead of calling other features directly.',
                    'A `deque` is a natural waitlist: buyers join at the right and are offered seats from the left, first come first served.',
                ],
                'code': C('''
                    from collections import deque

                    class BoxOffice:
                        def __init__(self, capacity, publish):
                            self.remaining = capacity
                            self.owners = {}
                            self.waitlist = deque()
                            self.publish = publish

                        def buy(self, buyer, seats):
                            if seats > self.remaining:
                                self.waitlist.append(buyer)
                                self.publish('waitlisted', buyer=buyer)
                                return False
                            self.remaining -= seats
                            self.owners[buyer] = self.owners.get(buyer, 0) + seats
                            self.publish('sold', buyer=buyer, seats=seats)
                            return True

                        def refund(self, buyer):
                            seats = self.owners.pop(buyer)
                            self.remaining += seats
                            if self.waitlist:
                                self.publish('seats_released', offer_to=self.waitlist.popleft(), seats=seats)

                    events = []
                    office = BoxOffice(3, lambda name, **data: events.append((name, data)))
                    office.buy('ada', 2)
                    office.buy('lin', 2)
                    office.refund('ada')
                    for name, data in events:
                        print(name, data)
                    print('remaining:', office.remaining)
                '''),
                'variation': "Add a third buyer to the waitlist and refund again. Who is offered the seats?",
                'check': ['Why does the service publish events instead of emailing buyers itself?',
                          ['Other features can react without the service knowing about them', 'Publishing is required by deque', 'Email cannot be sent from a class'],
                          'Events keep the core rules independent from notifications.'],
                'practice': {
                    'prompt': "Use a deque as a waitlist. Add 'kai', 'mo', and 'zoe', serve two people from the front printing 'offer to NAME', then print who is still waiting as a list.",
                    'starter': 'from collections import deque\n\nwaitlist = deque()',
                    'solution': "from collections import deque\n\nwaitlist = deque()\nfor name in ['kai', 'mo', 'zoe']:\n    waitlist.append(name)\nfor _ in range(2):\n    print(f'offer to {waitlist.popleft()}')\nprint(list(waitlist))",
                    'hint': 'append adds at the back; popleft serves from the front.',
                },
            },
            {
                'title': 'Prove it with tests',
                'text': [
                    'A capstone is finished when its rules are tested, not when it first runs. Write one test per rule: the happy path, each rejection, and the interesting sequence of buy, sell out, refund, and waitlist offer.',
                    'Because the box office receives its `publish` function, a test can pass a list-recording fake and assert exactly which events happened, with no email server or database involved.',
                ],
                'code': C('''
                    import io
                    import unittest

                    class Counter:
                        def __init__(self, limit):
                            self.limit, self.value = limit, 0

                        def add(self, amount):
                            if self.value + amount > self.limit:
                                raise OverflowError('limit reached')
                            self.value += amount

                    class CounterTests(unittest.TestCase):
                        def setUp(self):
                            self.counter = Counter(limit=5)

                        def test_adds_within_limit(self):
                            self.counter.add(3)
                            self.assertEqual(self.counter.value, 3)

                        def test_rejects_over_limit_without_changing(self):
                            self.counter.add(4)
                            with self.assertRaises(OverflowError):
                                self.counter.add(2)
                            self.assertEqual(self.counter.value, 4)

                    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CounterTests)
                    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
                    print(result.testsRun, 'tests,', 'passed' if result.wasSuccessful() else 'failed')
                '''),
                'variation': 'Break Counter.add so it updates value before checking, and run the tests again.',
                'check': ['What does setUp do?',
                          ['Runs before each test to create fresh objects', 'Runs once after all tests', 'Marks a test as optional'],
                          'Each test starts from a clean, known state.'],
                'practice': {
                    'prompt': 'Write a test proving that a rejected withdrawal leaves the balance unchanged. Run it and print whether it passed.',
                    'starter': "import io\nimport unittest\n\nclass Wallet:\n    def __init__(self, balance):\n        self.balance = balance\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            raise ValueError('insufficient funds')\n        self.balance -= amount\n\n" + RUN_TESTS + '\n\n# Write WalletTests and print whether it passed.',
                    'solution': "import io\nimport unittest\n\nclass Wallet:\n    def __init__(self, balance):\n        self.balance = balance\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            raise ValueError('insufficient funds')\n        self.balance -= amount\n\n" + RUN_TESTS + "\n\nclass WalletTests(unittest.TestCase):\n    def test_rejected_withdrawal_keeps_balance(self):\n        wallet = Wallet(10)\n        with self.assertRaises(ValueError):\n            wallet.withdraw(50)\n        self.assertEqual(wallet.balance, 10)\n\nprint(run_tests(WalletTests).wasSuccessful())",
                    'hint': 'Assert the error inside assertRaises, then assert the balance after the with-block.',
                },
            },
        ],
        'tasks': [
            {
                'id': 'exercise-1', 'title': 'Model events and tickets',
                'prompt': "Build the model: TicketStatus(Enum) with ACTIVE and REFUNDED; dataclass Ticket(id: int, buyer: str, seats: int, status); dataclass Event(name, capacity, tickets) with sold and remaining properties and seats_owned(buyer). Add the starter tickets, refund ticket 2, and print sold, remaining, and seats_owned('ada').",
                'starter': "from dataclasses import dataclass, field\nfrom enum import Enum\n\n# Write TicketStatus, Ticket, and Event.\n\nevent = Event('Jazz night', 20)\nevent.tickets += [Ticket(1, 'ada', 3), Ticket(2, 'lin', 4), Ticket(3, 'ada', 1)]",
                'solution': "from dataclasses import dataclass, field\nfrom enum import Enum\n\nclass TicketStatus(Enum):\n    ACTIVE = 'active'\n    REFUNDED = 'refunded'\n\n@dataclass\nclass Ticket:\n    id: int\n    buyer: str\n    seats: int\n    status: TicketStatus = TicketStatus.ACTIVE\n\n@dataclass\nclass Event:\n    name: str\n    capacity: int\n    tickets: list[Ticket] = field(default_factory=list)\n\n    def _active(self):\n        return [ticket for ticket in self.tickets if ticket.status is TicketStatus.ACTIVE]\n\n    @property\n    def sold(self) -> int:\n        return sum(ticket.seats for ticket in self._active())\n\n    @property\n    def remaining(self) -> int:\n        return self.capacity - self.sold\n\n    def seats_owned(self, buyer: str) -> int:\n        return sum(ticket.seats for ticket in self._active() if ticket.buyer == buyer)\n\nevent = Event('Jazz night', 20)\nevent.tickets += [Ticket(1, 'ada', 3), Ticket(2, 'lin', 4), Ticket(3, 'ada', 1)]\nevent.tickets[1].status = TicketStatus.REFUNDED\nprint(event.sold, event.remaining, event.seats_owned('ada'))",
                'hint': 'Filter active tickets in one helper and reuse it in every calculation.',
            },
            {
                'id': 'exercise-2', 'title': 'Enforce the booking rules',
                'prompt': "Write BookingError with subclasses SoldOut and LimitExceeded, and buy(event_remaining, owned, seats, limit=4) that raises the right one (check limit before availability) or returns the new remaining count. Print the outcome of each starter request as 'ok N' or 'ErrorName: message'.",
                'starter': 'requests = [(10, 0, 3), (10, 3, 2), (2, 0, 3), (5, 1, 0)]',
                'solution': "class BookingError(Exception):\n    pass\n\nclass SoldOut(BookingError):\n    pass\n\nclass LimitExceeded(BookingError):\n    pass\n\ndef buy(event_remaining, owned, seats, limit=4):\n    if seats < 1:\n        raise BookingError('buy at least one seat')\n    if owned + seats > limit:\n        raise LimitExceeded(f'limit is {limit} seats per buyer')\n    if seats > event_remaining:\n        raise SoldOut(f'only {event_remaining} seats left')\n    return event_remaining - seats\n\nrequests = [(10, 0, 3), (10, 3, 2), (2, 0, 3), (5, 1, 0)]\nfor request in requests:\n    try:\n        print('ok', buy(*request))\n    except BookingError as error:\n        print(f'{type(error).__name__}: {error}')",
                'hint': 'Catch the base class BookingError so all three rule failures are handled by one clause.',
            },
            {
                'id': 'project', 'title': 'Ship the ticketing engine',
                'prompt': "Build a BoxOffice service on top of a dataclass model. Rules: 1–4 seats per buyer in total; a request larger than the remaining seats raises SoldOut and adds the buyer to a FIFO waitlist; refund(ticket_id) by its owner returns the seats and publishes 'seats_released' to the first waitlisted buyer. It publishes 'sold', 'waitlisted', and 'refunded' events through an injected publish function. Write tests for the happy path, the limit, sold out plus waitlist, and refunds by the wrong person. Run the scenario in the starter, print every event as 'name key=value ...', print remaining seats, then print 'N tests passed' or the failures.",
                'starter': C('''
                    import io
                    import unittest
                    from collections import deque
                    from dataclasses import dataclass, field
                    from enum import Enum

                    # 1. Model: TicketStatus, Ticket, Event
                    # 2. Errors: BookingError, SoldOut, LimitExceeded, NotOwner
                    # 3. Service: BoxOffice(event, publish) with buy() and refund()
                    # 4. Tests: BoxOfficeTests

                    def run_tests(case):
                        suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
                        return unittest.TextTestRunner(stream=io.StringIO()).run(suite)

                    # Scenario: capacity 5. ada buys 3, lin buys 2, kai tries 1 (sold out),
                    # lin tries to refund ada's ticket (not owner), ada refunds her ticket.
                '''),
                'solution': C('''
                    import io
                    import unittest
                    from collections import deque
                    from dataclasses import dataclass, field
                    from enum import Enum

                    class TicketStatus(Enum):
                        ACTIVE = 'active'
                        REFUNDED = 'refunded'

                    @dataclass
                    class Ticket:
                        id: int
                        buyer: str
                        seats: int
                        status: TicketStatus = TicketStatus.ACTIVE

                    @dataclass
                    class Event:
                        name: str
                        capacity: int
                        tickets: list[Ticket] = field(default_factory=list)

                        def active(self):
                            return [ticket for ticket in self.tickets if ticket.status is TicketStatus.ACTIVE]

                        @property
                        def remaining(self) -> int:
                            return self.capacity - sum(ticket.seats for ticket in self.active())

                        def owned(self, buyer: str) -> int:
                            return sum(ticket.seats for ticket in self.active() if ticket.buyer == buyer)

                    class BookingError(Exception):
                        pass

                    class SoldOut(BookingError):
                        pass

                    class LimitExceeded(BookingError):
                        pass

                    class NotOwner(BookingError):
                        pass

                    class BoxOffice:
                        LIMIT = 4

                        def __init__(self, event, publish):
                            self.event = event
                            self.publish = publish
                            self.waitlist = deque()

                        def buy(self, buyer, seats):
                            if seats < 1:
                                raise BookingError('buy at least one seat')
                            if self.event.owned(buyer) + seats > self.LIMIT:
                                raise LimitExceeded(f'limit is {self.LIMIT} seats per buyer')
                            if seats > self.event.remaining:
                                self.waitlist.append(buyer)
                                self.publish('waitlisted', buyer=buyer)
                                raise SoldOut(f'only {self.event.remaining} seats left')
                            ticket = Ticket(len(self.event.tickets) + 1, buyer, seats)
                            self.event.tickets.append(ticket)
                            self.publish('sold', ticket=ticket.id, buyer=buyer, seats=seats)
                            return ticket

                        def refund(self, ticket_id, requester):
                            ticket = next((t for t in self.event.active() if t.id == ticket_id), None)
                            if ticket is None:
                                raise BookingError(f'no active ticket {ticket_id}')
                            if ticket.buyer != requester:
                                raise NotOwner('only the buyer can refund a ticket')
                            ticket.status = TicketStatus.REFUNDED
                            self.publish('refunded', ticket=ticket_id, seats=ticket.seats)
                            if self.waitlist:
                                self.publish('seats_released', offer_to=self.waitlist.popleft(), seats=ticket.seats)

                    def run_tests(case):
                        suite = unittest.defaultTestLoader.loadTestsFromTestCase(case)
                        return unittest.TextTestRunner(stream=io.StringIO()).run(suite)

                    class BoxOfficeTests(unittest.TestCase):
                        def setUp(self):
                            self.events = []
                            self.office = BoxOffice(Event('Test', 5), lambda name, **data: self.events.append(name))

                        def test_buy_reduces_remaining(self):
                            self.office.buy('ada', 2)
                            self.assertEqual(self.office.event.remaining, 3)
                            self.assertEqual(self.events, ['sold'])

                        def test_limit_per_buyer(self):
                            self.office.buy('ada', 3)
                            with self.assertRaises(LimitExceeded):
                                self.office.buy('ada', 2)
                            self.assertEqual(self.office.event.remaining, 2)

                        def test_sold_out_joins_waitlist(self):
                            self.office.buy('ada', 4)
                            with self.assertRaises(SoldOut):
                                self.office.buy('lin', 2)
                            self.assertEqual(list(self.office.waitlist), ['lin'])

                        def test_only_owner_can_refund(self):
                            ticket = self.office.buy('ada', 1)
                            with self.assertRaises(NotOwner):
                                self.office.refund(ticket.id, 'lin')
                            self.office.refund(ticket.id, 'ada')
                            self.assertEqual(self.office.event.remaining, 5)

                    log = []
                    office = BoxOffice(Event('Jazz night', 5), lambda name, **data: log.append((name, data)))
                    office.buy('ada', 3)
                    office.buy('lin', 2)
                    for action in (lambda: office.buy('kai', 1), lambda: office.refund(1, 'lin')):
                        try:
                            action()
                        except BookingError as error:
                            log.append(('rejected', {'reason': type(error).__name__}))
                    office.refund(1, 'ada')
                    for name, data in log:
                        print(name, ' '.join(f'{key}={value}' for key, value in data.items()))
                    print('remaining:', office.event.remaining)
                    result = run_tests(BoxOfficeTests)
                    print(f'{result.testsRun} tests passed' if result.wasSuccessful() else result.failures + result.errors)
                '''),
                'hint': 'Build it in the order of the starter comments and run the tests after each step. Validate every rule before appending a ticket.',
            },
            {
                'id': 'challenge', 'title': 'Challenge · Export a sales report', 'optional': True,
                'prompt': "From the sales rows, produce a JSON report with json.dumps(..., indent=2, sort_keys=True): total seats per event, revenue per event rounded to 2 decimals, and the buyer with the most seats overall. Print the JSON.",
                'starter': "import json\nfrom collections import Counter, defaultdict\n\nsales = [('Jazz night', 'ada', 3, 25.0), ('Jazz night', 'lin', 2, 25.0), ('Poetry slam', 'ada', 1, 12.5), ('Poetry slam', 'kai', 4, 12.5)]",
                'solution': "import json\nfrom collections import Counter, defaultdict\n\nsales = [('Jazz night', 'ada', 3, 25.0), ('Jazz night', 'lin', 2, 25.0), ('Poetry slam', 'ada', 1, 12.5), ('Poetry slam', 'kai', 4, 12.5)]\nseats = defaultdict(int)\nrevenue = defaultdict(float)\nbuyers = Counter()\nfor event, buyer, count, price in sales:\n    seats[event] += count\n    revenue[event] += count * price\n    buyers[buyer] += count\nreport = {\n    'seats': dict(seats),\n    'revenue': {event: round(total, 2) for event, total in revenue.items()},\n    'top_buyer': buyers.most_common(1)[0][0],\n}\nprint(json.dumps(report, indent=2, sort_keys=True))",
                'hint': 'Build plain dictionaries first, then serialize once at the end.',
            },
        ],
    },
]
