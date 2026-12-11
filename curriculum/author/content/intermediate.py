"""Intermediate Python, chapters 9–12 and the path project: Pythonic iteration,
the standard library, classes, and functions in depth (tutorial sections 5, 6, 9, 10, 11)."""

from dsl import blanks, chapter, choice, code, fix, lesson, order, predict, project, step

ITERATION = chapter(
    'Pythonic iteration',
    'Write loops the way experienced Python programmers do: enumerate, zip, comprehensions, and key functions.',
    [
        lesson(
            'enumerate() and zip()',
            ['Number items while looping with enumerate()', 'Walk two lists side by side with zip()', 'Build a dictionary from two lists'],
            [
                '`enumerate(items)` gives you (index, item) pairs, so you never need `range(len(items))`. Pass `start=1` to count from 1.',
                '`zip(a, b)` pairs up items from two (or more) sequences: the first with the first, the second with the second. It stops at the end of the shortest one.',
                '`dict(zip(keys, values))` is the quickest way to build a dictionary from two parallel lists.',
            ],
            '''
            names = ["Ada", "Lin", "Sam"]
            scores = [91, 78, 85]
            for rank, name in enumerate(names, start=1):
                print(rank, name)
            for name, score in zip(names, scores):
                print(f"{name}: {score}")
            print(dict(zip(names, scores)))
            ''',
            [
                code('Build a leaderboard', [
                    step('`players = ["Ada", "Lin", "Sam"]` and `points = [120, 95, 140]`. Build a dictionary `table` that maps each player to their points with `zip()`.',
                         ("var('table') == {'Ada': 120, 'Lin': 95, 'Sam': 140}", 'table = dict(zip(players, points))'),
                         ("calls('zip')", 'Use zip() to pair the two lists.')),
                    step('Loop over `players` with `enumerate(..., start=1)` and print lines like `1. Ada - 120`.',
                         ("lines[:3] == ['1. Ada - 120', '2. Lin - 95', '3. Sam - 140']", 'for number, name in enumerate(players, start=1): print(f"{number}. {name} - {table[name]}")'),
                         ("calls('enumerate')", 'Use enumerate() for the numbers.')),
                ], 'players = ["Ada", "Lin", "Sam"]\npoints = [120, 95, 140]\n', '''
                players = ["Ada", "Lin", "Sam"]
                points = [120, 95, 140]
                table = dict(zip(players, points))
                for number, name in enumerate(players, start=1):
                    print(f"{number}. {name} - {table[name]}")
                '''),
                predict('''
                for i, ch in enumerate("abc", start=10):
                    print(i, ch)
                ''', '10 a\n11 b\n12 c', ['0 a\n1 b\n2 c', '1 a\n2 b\n3 c', '10 a\n10 b\n10 c'], 'start sets the first number; it then goes up by one per item.'),
                choice('When zip() gets lists of different lengths, where does it stop?', 'At the end of the shortest one', ['At the end of the longest, filling with None', 'It raises an error', 'At the end of the first list'],
                       'Extra items in the longer list are ignored. Pass strict=True if lengths must match.'),
            ], minutes=8),
        lesson(
            'List comprehensions',
            ['Build a list in one expression', 'Filter with an if clause', 'Know when a plain loop is clearer'],
            [
                'A **list comprehension** builds a new list from another sequence: `[n * n for n in numbers]` reads as "n squared for each n in numbers".',
                'Add a filter at the end: `[n for n in numbers if n > 0]`. To choose between two values, put a conditional expression at the front: `["even" if n % 2 == 0 else "odd" for n in numbers]`.',
                'Comprehensions are great for short transformations. If you need several statements, or the line gets hard to read, use a normal loop.',
            ],
            '''
            numbers = [1, 2, 3, 4, 5, 6]
            squares = [n * n for n in numbers]
            evens = [n for n in numbers if n % 2 == 0]
            labels = ["even" if n % 2 == 0 else "odd" for n in numbers[:3]]
            print(squares)
            print(evens)
            print(labels)
            ''',
            [
                code('Transform a price list', [
                    step('`prices = [19.99, 5.0, 42.5, 12.0]`. Use a list comprehension to build `with_tax`: each price times 1.2, rounded to 2 decimals.',
                         ("var('with_tax') == [23.99, 6.0, 51.0, 14.4]", 'with_tax = [round(p * 1.2, 2) for p in prices]'),
                         ("uses('ListComp')", 'Use a list comprehension, not a loop with append.')),
                    step('Use another comprehension with an `if` clause to build `cheap`, the original prices under 15. Print `with_tax` and `cheap` on one line.',
                         ("var('cheap') == [5.0, 12.0]", 'cheap = [p for p in prices if p < 15]'),
                         ("'[23.99, 6.0, 51.0, 14.4] [5.0, 12.0]' in lines", 'print(with_tax, cheap)')),
                ], 'prices = [19.99, 5.0, 42.5, 12.0]\n', '''
                prices = [19.99, 5.0, 42.5, 12.0]
                with_tax = [round(p * 1.2, 2) for p in prices]
                cheap = [p for p in prices if p < 15]
                print(with_tax, cheap)
                '''),
                fix('Fix the comprehension', [
                    step('Make the program print the length of each word: `[6, 2, 3]`.',
                         ("lines == ['[6, 2, 3]']", 'The expression comes first, then the for clause: [len(w) for w in words].')),
                ], '''
                words = ["Python", "is", "fun"]
                lengths = [for w in words len(w)]
                print(lengths)
                ''', '''
                words = ["Python", "is", "fun"]
                lengths = [len(w) for w in words]
                print(lengths)
                ''', hint='Read it aloud: "len(w) for each w in words".'),
                predict('print([x * 2 for x in range(5) if x % 2])', '[2, 6]', ['[0, 2, 4, 6, 8]', '[1, 3]', '[0, 4, 8]'],
                        'x % 2 is truthy for the odd numbers 1 and 3, which are doubled.'),
            ], minutes=9),
        lesson(
            'Dictionary and set comprehensions',
            ['Build dictionaries with {key: value for ...}', 'Build sets with {value for ...}', 'Filter and transform dictionary items'],
            [
                'Curly braces with a colon make a **dictionary comprehension**: `{word: len(word) for word in words}`.',
                'Curly braces without a colon make a **set comprehension**, which keeps only unique values: `{word[0] for word in words}`.',
                'Loop over `.items()` to transform or filter an existing dictionary: `{k: v for k, v in prices.items() if v < 10}`.',
            ],
            '''
            words = ["apple", "banana", "cherry", "avocado"]
            lengths = {w: len(w) for w in words}
            initials = {w[0] for w in words}
            print(lengths)
            print(sorted(initials))
            prices = {"tea": 3, "cake": 5}
            print({item: price * 2 for item, price in prices.items()})
            ''',
            [
                code('Restock report', [
                    step('`stock = {"apples": 12, "pears": 0, "plums": 7, "kiwis": 0}`. Build `available`, a dictionary of only the items with a count above 0.',
                         ("var('available') == {'apples': 12, 'plums': 7}", '{name: count for name, count in stock.items() if count > 0}'),
                         ("uses('DictComp')", 'Use a dictionary comprehension.')),
                    step('Build `out_of_stock`, a **set** of the names with a count of 0, using a set comprehension.',
                         ("var('out_of_stock') == {'pears', 'kiwis'}", '{name for name, count in stock.items() if count == 0}'),
                         ("uses('SetComp')", 'Use a set comprehension: braces without a colon.')),
                    step('Print `available` and the sorted names in `out_of_stock` on one line.',
                         ("\"{'apples': 12, 'plums': 7} ['kiwis', 'pears']\" in lines", 'print(available, sorted(out_of_stock))')),
                ], 'stock = {"apples": 12, "pears": 0, "plums": 7, "kiwis": 0}\n', '''
                stock = {"apples": 12, "pears": 0, "plums": 7, "kiwis": 0}
                available = {name: count for name, count in stock.items() if count > 0}
                out_of_stock = {name for name, count in stock.items() if count == 0}
                print(available, sorted(out_of_stock))
                '''),
                predict('print({n % 3 for n in range(10)})', '{0, 1, 2}', ['{0, 1, 2, 3}', '[0, 1, 2, 0, 1, 2, 0, 1, 2, 0]', '{1, 2, 3}'],
                        'A set comprehension keeps each remainder only once.'),
                choice('Which expression maps each number in nums to its square?', '{n: n * n for n in nums}', ['[n: n * n for n in nums]', '{n, n * n for n in nums}', 'dict(n * n for n in nums)'],
                       'key: value inside curly braces makes a dictionary comprehension.'),
            ], minutes=9),
        lesson(
            'Sorting with key, lambda, any, and all',
            ['Sort and pick by a key function', 'Write short lambda functions', 'Test a whole collection with any() and all()'],
            [
                '`sorted()`, `min()`, and `max()` accept `key=`, a function that says what to compare: `sorted(words, key=len)` sorts by length, `key=str.lower` ignores case. Add `reverse=True` for descending order.',
                'A **lambda** is a tiny unnamed function written inline: `lambda person: person["age"]`. Use it for short key functions.',
                '`any(...)` is True if at least one item is true; `all(...)` only if every item is. With a generator expression they read like English: `all(score >= 50 for score in scores)`.',
            ],
            '''
            people = [("Ada", 36), ("Lin", 29), ("Sam", 41)]
            print(sorted(people, key=lambda p: p[1]))
            print(sorted(["pear", "Fig", "apple"], key=str.lower))
            print(max(people, key=lambda p: p[1])[0])
            print(any(age > 40 for _, age in people), all(age > 30 for _, age in people))
            ''',
            [
                code('Analyse a product list', [
                    step('Sort `products` by price, most expensive first, into `by_price`. Use a lambda as the key.',
                         ("[p['name'] for p in var('by_price', [])] == ['desk', 'chair', 'lamp']", 'sorted(products, key=lambda p: p["price"], reverse=True)'),
                         ("uses('Lambda')", 'Use a lambda for the key.')),
                    step('Store the name of the cheapest product in `cheapest` using `min()` with a key.',
                         ("var('cheapest') == 'lamp'", 'min(products, key=lambda p: p["price"])["name"]')),
                    step('Use `all()` to set `all_in_stock` (is every stock above 0?) and `any()` to set `any_expensive` (is any price above 100?). Print `cheapest`, `all_in_stock`, and `any_expensive`.',
                         ("var('all_in_stock') is False and var('any_expensive') is True", 'all(p["stock"] > 0 for p in products) and any(p["price"] > 100 for p in products)'),
                         ("'lamp False True' in lines", 'print(cheapest, all_in_stock, any_expensive)')),
                ], '''
                products = [
                    {"name": "lamp", "price": 35, "stock": 4},
                    {"name": "desk", "price": 120, "stock": 0},
                    {"name": "chair", "price": 60, "stock": 9},
                ]
                ''', '''
                products = [
                    {"name": "lamp", "price": 35, "stock": 4},
                    {"name": "desk", "price": 120, "stock": 0},
                    {"name": "chair", "price": 60, "stock": 9},
                ]
                by_price = sorted(products, key=lambda p: p["price"], reverse=True)
                cheapest = min(products, key=lambda p: p["price"])["name"]
                all_in_stock = all(p["stock"] > 0 for p in products)
                any_expensive = any(p["price"] > 100 for p in products)
                print(cheapest, all_in_stock, any_expensive)
                '''),
                predict('print(sorted(["bb", "a", "ccc"], key=len, reverse=True))', "['ccc', 'bb', 'a']", ["['a', 'bb', 'ccc']", "['bb', 'a', 'ccc']", "['ccc', 'a', 'bb']"],
                        'key=len sorts by length; reverse=True puts the longest first.'),
                choice('What does all([]) return?', 'True', ['False', 'None', 'An error'], 'No item is false, so "all are true" holds for an empty collection.'),
            ], minutes=10),
    ],
    [
        ('What does this code print?', "[(0, 'a'), (1, 'b')]", ["['a', 'b']", "[(1, 'a'), (2, 'b')]", '[0, 1]'], 'enumerate yields (index, item) pairs from 0.', 'print(list(enumerate("ab")))'),
        ('What does this code print?', "[(1, 'a'), (2, 'b')]", ["[(1, 'a'), (2, 'b'), (3, None)]", "[1, 'a', 2, 'b']", 'An error'], 'zip stops at the shortest input.', 'print(list(zip([1, 2, 3], "ab")))'),
        ('What does this code print?', '[0, 3]', ['[3]', '[0, 3, 6]', '[1, 2, 4, 5]'], 'Only multiples of 3 below 6 pass the filter.', 'print([n for n in range(6) if n % 3 == 0])'),
        ('What does this code print?', "{'a': 1, 'b': 2}", ["[('a', 1), ('b', 2)]", "{'a', 1, 'b', 2}", "{1: 'a', 2: 'b'}"], 'key: value pairs make a dictionary.', 'print({k: v for k, v in [("a", 1), ("b", 2)]})'),
        ('What is lambda x: x * 2?', 'A small unnamed function', ['A variable holding 2', 'A list of doubled values', 'A loop'], 'lambda creates a function in one expression.'),
        ('What does this code print?', '[2, 3, -5]', ['[-5, 2, 3]', '[2, 3, 5]', '[3, 2, -5]'], 'key=abs compares 3, 5, and 2.', 'print(sorted([3, -5, 2], key=abs))'),
        ('What does this code print?', 'False True', ['True True', 'False False', 'True False'], '0, "", and None are all falsy; 1 and "x" are truthy.', 'print(any([0, "", None]), all([1, "x"]))'),
        ('Which of these is a set comprehension?', '{x for x in items}', ['[x for x in items]', '(x for x in items)', '{x: x for x in items}'], 'Braces without a colon build a set.'),
        ('What does this code print?', "['lo', 'hi']", ["['hi', 'lo']", "['lo', 'lo']", "['hi', 'hi']"], 'The conditional expression picks a value for each n.', 'print(["hi" if n > 1 else "lo" for n in [1, 2]])'),
        ('Why prefer enumerate(items) over range(len(items))?', 'It gives the index and the item together and reads more clearly', ['Python requires it', 'It sorts the items', 'It copies the list first'], 'No indexing needed inside the loop.'),
    ],
    [
        ('enumerate and zip', 'for i, name in enumerate(["a", "b"], start=1):\n    print(i, name)\nprint(dict(zip(["x", "y"], [1, 2])))', 'Index + item; pair parallel sequences.'),
        ('List comprehension', 'nums = [1, 2, 3, 4]\nprint([n * n for n in nums if n % 2 == 0])', '[expression for item in items if condition]'),
        ('Dict and set comprehensions', 'words = ["hi", "hey", "yo"]\nprint({w: len(w) for w in words}, {w[0] for w in words})', '{k: v for ...} and {v for ...}'),
        ('Key functions', 'people = [("Ada", 36), ("Lin", 29)]\nprint(sorted(people, key=lambda p: p[1], reverse=True))', 'key= for sorted, min, max; lambda for short functions.'),
        ('any / all', 'scores = [72, 48, 90]\nprint(any(s < 50 for s in scores), all(s >= 50 for s in scores))', 'At least one true / every one true.'),
    ],
)

STDLIB = chapter(
    'Modules and the standard library',
    'Import code from Python’s “batteries included” standard library: math, random, statistics, datetime, and collections.',
    [
        lesson(
            'Importing modules',
            ['Import a module and use its names', 'Import specific names with from', 'Rename an import with as'],
            [
                'A **module** is a file of Python code you can reuse. `import math` loads the math module; then you write `math.sqrt(16)`.',
                '`from math import sqrt, pi` imports just those names, so you can write `sqrt(16)`. `import statistics as stats` gives a module a shorter name.',
                'Put imports at the top of your file. The standard library has hundreds of modules — the docs at docs.python.org/3/library are worth browsing.',
            ],
            '''
            import math
            from math import sqrt, pi
            import statistics as stats

            print(math.floor(3.7), math.ceil(3.2), sqrt(16), round(pi, 3))
            print(stats.mean([2, 4, 9]))
            ''',
            [
                code('Geometry helpers', [
                    step('Import `math` and define `circle_area(radius)` that returns π × radius², rounded to 2 decimals (use `math.pi`).',
                         ("call('circle_area', 2) == 12.57 and call('circle_area', 1) == 3.14", 'return round(math.pi * radius ** 2, 2)'),
                         (r"has(r'import math|from math import')", 'Import the math module first.')),
                    step('Store the length of the hypotenuse of a 3-by-4 right triangle in `hyp` using `math.hypot(3, 4)`. Print `circle_area(2)` and `hyp`.',
                         ("var('hyp') == 5.0", 'hyp = math.hypot(3, 4)'),
                         ("'12.57 5.0' in lines", 'print(circle_area(2), hyp)')),
                ], '# Import math and write circle_area\n', '''
                import math

                def circle_area(radius):
                    return round(math.pi * radius ** 2, 2)

                hyp = math.hypot(3, 4)
                print(circle_area(2), hyp)
                '''),
                predict('''
                import math
                print(math.floor(-2.5), math.ceil(-2.5))
                ''', '-3 -2', ['-2 -3', '-2 -2', '-3 -3'], 'floor rounds down (towards minus infinity); ceil rounds up.'),
                choice('What is the difference between import math and from math import sqrt?', 'With the first you write math.sqrt; with the second you write sqrt', ['The second imports the whole module twice', 'There is no difference', 'The first only works in functions'],
                       'from ... import brings the name itself into your file.'),
            ], minutes=8),
        lesson(
            'random and statistics',
            ['Summarise numbers with statistics', 'Generate random choices and samples', 'Make randomness repeatable with seed()'],
            [
                '`statistics` gives you `mean`, `median`, `mode`, and `stdev` — no need to write them yourself.',
                '`random` simulates chance: `random.randint(1, 6)` rolls a die, `random.choice(items)` picks one item, `random.sample(items, k)` picks k different ones, and `random.shuffle(items)` reorders a list in place.',
                '`random.seed(42)` makes the sequence repeatable, which is essential for tests and reproducible experiments.',
            ],
            '''
            import random
            import statistics

            data = [4, 8, 8, 5, 10]
            print(statistics.mean(data), statistics.median(data), statistics.mode(data))
            random.seed(42)
            print(random.randint(1, 6), random.choice(["red", "green", "blue"]))
            deck = list(range(1, 6))
            random.shuffle(deck)
            print(sorted(deck) == [1, 2, 3, 4, 5])
            ''',
            [
                code('Summarise test scores', [
                    step('`scores = [72, 88, 95, 61, 88, 79]`. Use the statistics module to set `avg` (mean), `mid` (median), and `common` (mode).',
                         ("isclose(var('avg', 0), 80.5) and var('mid') == 83.5 and var('common') == 88", 'statistics.mean(scores), statistics.median(scores), statistics.mode(scores)'),
                         ("calls('median')", 'Use statistics.median rather than calculating it by hand.')),
                    step('Print `mean 80.5, median 83.5, mode 88`.',
                         ("'mean 80.5, median 83.5, mode 88' in lines", 'f"mean {avg:.1f}, median {mid}, mode {common}"')),
                    step('Use `random.sample` to pick 2 different scores into `pick` and print it.',
                         ("len(var('pick', [])) == 2 and set(var('pick', [])) <= set(var('scores'))", 'pick = random.sample(scores, 2)'),
                         ("calls('sample')", 'Use random.sample.')),
                ], 'import random\nimport statistics\n\nscores = [72, 88, 95, 61, 88, 79]\n', '''
                import random
                import statistics

                scores = [72, 88, 95, 61, 88, 79]
                avg = statistics.mean(scores)
                mid = statistics.median(scores)
                common = statistics.mode(scores)
                print(f"mean {avg:.1f}, median {mid}, mode {common}")
                pick = random.sample(scores, 2)
                print(pick)
                '''),
                predict('''
                import statistics
                print(statistics.median([5, 1, 3, 2]))
                ''', '2.5', ['3', '2', '2.75'], 'Sorted: 1, 2, 3, 5. With an even count, the median is the mean of the middle two.'),
                choice('Why call random.seed(42) before generating values?', 'To make the random results repeatable', ['To make them more random', 'To limit numbers to 42', 'It is required before any random call'],
                       'The same seed produces the same sequence every run.'),
            ], minutes=9),
        lesson(
            'Dates and times',
            ['Create dates and datetimes', 'Do date arithmetic with timedelta', 'Format and parse dates'],
            [
                '`datetime.date(2026, 3, 1)` is a calendar date; `datetime.datetime` adds a time. Avoid storing dates as plain strings — date objects can be compared and subtracted.',
                'A **timedelta** is a duration: `date + timedelta(days=30)`. Subtracting two dates gives a timedelta, and `.days` is the whole number of days.',
                '`strftime` formats (`"%d %b %Y"` → `01 Mar 2026`) and `strptime` parses text into a datetime. The ISO format `2026-03-01` is the safest to store.',
            ],
            '''
            from datetime import date, datetime, timedelta

            start = date(2026, 3, 1)
            print(start + timedelta(days=30))
            print((date(2026, 12, 25) - start).days, "days until the 25th of December")
            moment = datetime(2026, 3, 1, 14, 30)
            print(moment.strftime("%d %b %Y, %H:%M"))
            print(datetime.strptime("2026-07-04", "%Y-%m-%d").date())
            ''',
            [
                code('Calculate a library fine', [
                    step('A book was borrowed on `date(2026, 1, 28)` for 21 days. Store the due date in `due` using `timedelta`.',
                         ("var('due') == __import__('datetime').date(2026, 2, 18)", 'due = date(2026, 1, 28) + timedelta(days=21)')),
                    step('Parse the return date `"2026-02-23"` with `datetime.strptime` into a date called `returned`, and store how many days late it is in `late_days`.',
                         ("var('late_days') == 5", 'returned = datetime.strptime("2026-02-23", "%Y-%m-%d").date(); late_days = (returned - due).days'),
                         ("calls('strptime')", 'Parse the text with datetime.strptime.')),
                    step('The fine is 0.25 per late day. Print `Due 18 Feb 2026, 5 days late, fine 1.25`.',
                         ("'Due 18 Feb 2026, 5 days late, fine 1.25' in lines", 'Use {due:%d %b %Y} inside the f-string and format the fine with :.2f.')),
                ], 'from datetime import date, datetime, timedelta\n', '''
                from datetime import date, datetime, timedelta

                due = date(2026, 1, 28) + timedelta(days=21)
                returned = datetime.strptime("2026-02-23", "%Y-%m-%d").date()
                late_days = (returned - due).days
                print(f"Due {due:%d %b %Y}, {late_days} days late, fine {late_days * 0.25:.2f}")
                '''),
                predict('''
                from datetime import date
                print(date(2026, 1, 1).strftime("%A"))
                ''', 'Thursday', ['Wednesday', 'Friday', 'Monday'], '%A is the full weekday name; 1 January 2026 is a Thursday.'),
                choice('What do you get when you subtract one date from another?', 'A timedelta', ['A date', 'An int', 'A string'], 'Use .days to get the number of days.'),
            ], minutes=10),
        lesson(
            'The collections module',
            ['Count with Counter', 'Group with defaultdict', 'Use namedtuple and deque'],
            [
                '`Counter(items)` counts everything in one step, and `.most_common(n)` returns the top n.',
                '`defaultdict(list)` creates a missing key automatically, so grouping becomes `groups[key].append(item)`.',
                '`namedtuple("Point", "x y")` makes small readable records (`p.x`), and `deque(maxlen=3)` is a fast queue that keeps only the latest items.',
            ],
            '''
            from collections import Counter, defaultdict, namedtuple, deque

            words = "the cat and the hat and the bat".split()
            counts = Counter(words)
            print(counts.most_common(2))
            groups = defaultdict(list)
            for w in words:
                groups[len(w)].append(w)
            print(dict(groups))
            Point = namedtuple("Point", "x y")
            p = Point(3, 4)
            print(p.x + p.y, p)
            recent = deque(maxlen=3)
            for n in range(5):
                recent.append(n)
            print(list(recent))
            ''',
            [
                code('Analyse a web log', [
                    step('Count how often each path (the second word of each line) appears in `log`, using `Counter`. Store it in `paths`.',
                         ("var('paths') == {'/home': 3, '/login': 2, '/about': 1}", 'paths = Counter(line.split()[1] for line in log)'),
                         ("calls('Counter')", 'Use collections.Counter.')),
                    step('Group the paths by HTTP method (the first word) in a `defaultdict(list)` called `by_method`.',
                         ("dict(var('by_method', {})) == {'GET': ['/home', '/home', '/about', '/home'], 'POST': ['/login', '/login']}", 'method, path = line.split(); by_method[method].append(path)'),
                         ("calls('defaultdict')", 'Use collections.defaultdict(list).')),
                    step('Print the most common path with its count, then the sorted methods.',
                         ("lines[:2] == [\"('/home', 3)\", \"['GET', 'POST']\"]", 'print(paths.most_common(1)[0]) then print(sorted(by_method))')),
                ], '''
                from collections import Counter, defaultdict

                log = ["GET /home", "POST /login", "GET /home", "GET /about", "POST /login", "GET /home"]
                ''', '''
                from collections import Counter, defaultdict

                log = ["GET /home", "POST /login", "GET /home", "GET /about", "POST /login", "GET /home"]
                paths = Counter(line.split()[1] for line in log)
                by_method = defaultdict(list)
                for line in log:
                    method, path = line.split()
                    by_method[method].append(path)
                print(paths.most_common(1)[0])
                print(sorted(by_method))
                '''),
                predict('''
                from collections import Counter
                print(Counter("banana")["a"], Counter("banana").most_common(1))
                ''', "3 [('a', 3)]", ["3 [('b', 1)]", "2 [('a', 3)]", "3 ('a', 3)"], 'most_common returns a list of (item, count) pairs.'),
                choice('What does a defaultdict(int) return for a missing key?', '0', ['None', 'It raises KeyError', 'An empty string'], 'int() is called to create the default value, and int() is 0.'),
            ], minutes=10),
    ],
    [
        ('What does this code print?', '7.0', ['7', '49', '7.00'], 'math.sqrt always returns a float.', 'import math\nprint(math.sqrt(49))'),
        ('Which import lets you write sqrt(9) without a prefix?', 'from math import sqrt', ['import math', 'import sqrt', 'from sqrt import math'], 'from ... import brings the name in directly.'),
        ('What does this code print?', '2.5', ['3', '2', '2.0'], 'The middle two of 1, 2, 3, 4 are 2 and 3.', 'import statistics\nprint(statistics.median([4, 1, 3, 2]))'),
        ('What does random.seed(7) do?', 'Makes the following random results repeatable', ['Generates the number 7', 'Picks 7 random items', 'Stops random numbers'], 'Same seed, same sequence.'),
        ('What does this code print?', '9', ['10', '1', '9 days'], '.days is a plain integer.', 'from datetime import date\nprint((date(2026, 3, 10) - date(2026, 3, 1)).days)'),
        ('What does this code print?', '2027-01-01', ['2026-12-32', '2026-01-01', 'An error'], 'timedelta rolls over into the next year.', 'from datetime import date, timedelta\nprint(date(2026, 12, 31) + timedelta(days=1))'),
        ('What does this code print?', 'Counter({1: 2, 2: 1})', ['{1: 2, 2: 1}', '[2, 1]', 'Counter([1, 1, 2])'], 'A Counter maps each item to its count.', 'from collections import Counter\nprint(Counter([1, 1, 2]))'),
        ('What does this code print?', '2', ['1', '(1, 2)', 'y'], 'Fields can be read by name.', 'from collections import namedtuple\nP = namedtuple("P", "x y")\nprint(P(1, 2).y)'),
        ('What does this code print?', '[2, 3, 4]', ['[1, 2, 3, 4]', '[1, 2, 3]', '[4, 1, 2]'], 'With maxlen=3 the oldest item drops off.', 'from collections import deque\nd = deque([1, 2, 3], maxlen=3)\nd.append(4)\nprint(list(d))'),
        ('Where should import statements go?', 'At the top of the file', ['At the bottom of the file', 'Inside every function that uses them', 'Anywhere, as long as it is after the first use'], 'Readers see your dependencies at a glance.'),
    ],
    [
        ('Imports', 'import math\nfrom statistics import mean\nimport datetime as dt\nprint(math.pi > 3, mean([1, 2, 3]), dt.date(2026, 1, 1).year)', 'import module, from module import name, import module as alias.'),
        ('random', 'import random\nrandom.seed(1)\nprint(random.randint(1, 6) in range(1, 7), len(random.sample(range(10), 3)))', 'randint, choice, sample, shuffle; seed for repeatability.'),
        ('statistics', 'import statistics as s\nd = [2, 4, 4, 9]\nprint(s.mean(d), s.median(d), s.mode(d))', 'mean, median, mode, stdev.'),
        ('datetime', 'from datetime import date, timedelta\nd = date(2026, 3, 1)\nprint(d + timedelta(days=7), f"{d:%d %b %Y}")', 'Date maths with timedelta; strftime/strptime for text.'),
        ('collections', 'from collections import Counter, defaultdict\nprint(Counter("hello").most_common(1))\ng = defaultdict(list)\ng["a"].append(1)\nprint(dict(g))', 'Counter counts; defaultdict groups; namedtuple; deque.'),
    ],
)

CLASSES = chapter(
    'Classes and objects',
    'Model real things with your own classes: attributes, methods, special methods, and inheritance.',
    [
        lesson(
            'Classes and instances',
            ['Define a class with __init__', 'Create instances with their own data', 'Understand self'],
            [
                'A **class** is a blueprint; an **instance** (object) is one thing built from it. `class Dog:` defines the blueprint, `Dog("Rex", 3)` builds a dog.',
                '`__init__` runs when an instance is created. It stores data on the object as **attributes**: `self.name = name`.',
                '`self` is the instance itself. Python passes it automatically, so `Dog("Rex", 3)` calls `__init__(self, "Rex", 3)`.',
            ],
            '''
            class Dog:
                def __init__(self, name, age):
                    self.name = name
                    self.age = age

            rex = Dog("Rex", 3)
            fido = Dog("Fido", 5)
            print(rex.name, rex.age)
            print(fido.name, type(fido).__name__)
            ''',
            [
                code('Model a book', [
                    step('Define a class `Book` whose `__init__` takes `title`, `author`, and `pages` and stores them as attributes.',
                         ("uses('ClassDef') and defines('Book')", 'class Book: then def __init__(self, title, author, pages):'),
                         ("call('Book', 'Dune', 'Frank Herbert', 412).pages == 412", 'Store each value: self.pages = pages, and so on.')),
                    step('Create `b1 = Book("Dune", "Frank Herbert", 412)` and `b2 = Book("Emma", "Jane Austen", 474)`, then print each as `Dune by Frank Herbert, 412 pages`.',
                         ("lines[:2] == ['Dune by Frank Herbert, 412 pages', 'Emma by Jane Austen, 474 pages']", 'print(f"{b.title} by {b.author}, {b.pages} pages") for each book.')),
                ], '# Define the Book class\n', '''
                class Book:
                    def __init__(self, title, author, pages):
                        self.title = title
                        self.author = author
                        self.pages = pages

                b1 = Book("Dune", "Frank Herbert", 412)
                b2 = Book("Emma", "Jane Austen", 474)
                for b in (b1, b2):
                    print(f"{b.title} by {b.author}, {b.pages} pages")
                '''),
                fix('Fix the missing self', [
                    step('Make the program print `5`.',
                         ("lines == ['5']", '__init__ needs self as its first parameter, and the value must be stored on self.')),
                ], '''
                class Clicker:
                    def __init__(start):
                        count = start

                c = Clicker(5)
                print(c.count)
                ''', '''
                class Clicker:
                    def __init__(self, start):
                        self.count = start

                c = Clicker(5)
                print(c.count)
                ''', hint='def __init__(self, start): and then self.count = start.'),
                choice('What is self inside a method?', 'The instance the method was called on', ['The class itself', 'A global variable', 'A keyword that must be written as this'],
                       'b1.describe() passes b1 as self.'),
            ], minutes=9),
        lesson(
            'Methods and state',
            ['Write methods that read and change attributes', 'Keep an object’s data consistent', 'Use objects together'],
            [
                'A **method** is a function defined inside a class. It receives `self`, so it can read and update the object’s attributes.',
                'Methods are how an object protects its own data: a `withdraw` method can refuse to make a balance negative, which a stray assignment could not.',
                'Each instance has its own state. Changing one account’s balance does not affect another’s.',
            ],
            '''
            class Account:
                def __init__(self, owner, balance=0):
                    self.owner = owner
                    self.balance = balance

                def deposit(self, amount):
                    self.balance += amount

                def withdraw(self, amount):
                    if amount > self.balance:
                        return False
                    self.balance -= amount
                    return True

            acct = Account("Ada", 50)
            acct.deposit(25)
            print(acct.withdraw(100), acct.withdraw(30), acct.balance)
            ''',
            [
                code('Build a shopping cart', [
                    step('Define `Cart` with an `items` dictionary created in `__init__`, a method `add(name, price, qty=1)` that adds the quantity (or increases it if the item is already there), and `total()` that returns the sum of price × quantity.',
                         ("(lambda c: (c.add('tea', 3.5, 2), c.add('cake', 4), c.total())[-1])(call('Cart')) == 11.0", 'Store items[name] = [price, qty]; total() sums price * qty.'),
                         ("(lambda c: (c.add('tea', 3.5), c.add('tea', 3.5), c.total())[-1])(call('Cart')) == 7.0", 'Adding an item twice should increase its quantity.')),
                    step('Add a method `remove(name)` that deletes an item.',
                         ("(lambda c: (c.add('tea', 3.5), c.add('cake', 4), c.remove('tea'), c.total())[-1])(call('Cart')) == 4", 'del self.items[name]')),
                    step('Create a cart, add 2 tea at 3.50 and 1 cake at 4, then print `2 items, total 11.00`.',
                         ("'2 items, total 11.00' in lines", 'print(f"{len(cart.items)} items, total {cart.total():.2f}")')),
                ], '# Define the Cart class\n', '''
                class Cart:
                    def __init__(self):
                        self.items = {}

                    def add(self, name, price, qty=1):
                        if name in self.items:
                            self.items[name][1] += qty
                        else:
                            self.items[name] = [price, qty]

                    def remove(self, name):
                        del self.items[name]

                    def total(self):
                        return sum(price * qty for price, qty in self.items.values())

                cart = Cart()
                cart.add("tea", 3.5, 2)
                cart.add("cake", 4)
                print(f"{len(cart.items)} items, total {cart.total():.2f}")
                '''),
                predict('''
                class Clicker:
                    def __init__(self):
                        self.n = 0

                    def click(self):
                        self.n += 1
                        return self

                c = Clicker()
                c.click().click()
                print(c.n)
                ''', '2', ['1', '0', 'An error'], 'click returns the same object, so the second click is called on it too.'),
                choice('Where should per-object data, such as an account balance, be stored?', 'On self, set up in __init__', ['In a global variable', 'In a list shared by every object', 'In a local variable inside __init__'],
                       'Attributes on self belong to that one object.'),
            ], minutes=10),
        lesson(
            'Special methods',
            ['Control how objects print with __str__ and __repr__', 'Support ==, +, and len()', 'Make your classes feel built in'],
            [
                'Methods with double underscores ("dunder" methods) let your objects work with Python’s syntax. `__repr__` controls how an object looks in the console and in lists; `__str__` controls `print()` (it falls back to `__repr__`).',
                '`__eq__` defines `==`, `__add__` defines `+`, `__len__` defines `len()`, and `__abs__` defines `abs()`.',
                'A good `__repr__` looks like the code that would rebuild the object, such as `Vector(3, 4)`.',
            ],
            '''
            class Money:
                def __init__(self, amount):
                    self.amount = amount

                def __repr__(self):
                    return f"Money({self.amount})"

                def __str__(self):
                    return f"${self.amount:.2f}"

                def __add__(self, other):
                    return Money(self.amount + other.amount)

                def __eq__(self, other):
                    return self.amount == other.amount

            total = Money(5) + Money(2.5)
            print(total, repr(total), total == Money(7.5), [Money(1)])
            ''',
            [
                code('A Vector class', [
                    step('Define `Vector(x, y)` with a `__repr__` that returns `Vector(3, 4)` for `Vector(3, 4)`.',
                         ("repr(call('Vector', 3, 4)) == 'Vector(3, 4)'", 'return f"Vector({self.x}, {self.y})"')),
                    step('Add `__add__` (add the x and y parts) and `__eq__` (equal when both parts match).',
                         ("call('Vector', 1, 2) + call('Vector', 3, 4) == call('Vector', 4, 6)", '__add__ returns Vector(self.x + other.x, self.y + other.y); __eq__ compares both parts.'),
                         ("call('Vector', 1, 2) != call('Vector', 2, 1)", 'Vectors with different parts must not be equal.')),
                    step('Add `__abs__` returning the length, `math.hypot(x, y)`. Then print `Vector(1, 2) + Vector(3, 4)` and `abs(Vector(3, 4))`.',
                         ("abs(call('Vector', 3, 4)) == 5.0", 'import math, then return math.hypot(self.x, self.y)'),
                         ("'Vector(4, 6) 5.0' in lines", 'print(Vector(1, 2) + Vector(3, 4), abs(Vector(3, 4)))')),
                ], 'import math\n\n# Define the Vector class\n', '''
                import math

                class Vector:
                    def __init__(self, x, y):
                        self.x = x
                        self.y = y

                    def __repr__(self):
                        return f"Vector({self.x}, {self.y})"

                    def __add__(self, other):
                        return Vector(self.x + other.x, self.y + other.y)

                    def __eq__(self, other):
                        return (self.x, self.y) == (other.x, other.y)

                    def __abs__(self):
                        return math.hypot(self.x, self.y)

                print(Vector(1, 2) + Vector(3, 4), abs(Vector(3, 4)))
                '''),
                predict('''
                class Box:
                    def __init__(self, items):
                        self.items = items

                    def __len__(self):
                        return len(self.items)

                    def __str__(self):
                        return f"Box of {len(self)}"

                b = Box(["a", "b"])
                print(len(b), b)
                ''', '2 Box of 2', ['2 <__main__.Box object>', 'Box of 2 2', 'An error'], 'len() calls __len__, and print() calls __str__.'),
                choice('Which method controls what print(obj) shows?', '__str__', ['__init__', '__print__', '__len__'], 'print uses __str__, falling back to __repr__.'),
            ], minutes=10),
        lesson(
            'Inheritance and super()',
            ['Create a subclass that reuses a base class', 'Override a method', 'Call the parent with super()'],
            [
                '`class Manager(Employee):` makes Manager a **subclass**: it inherits every attribute and method of Employee.',
                'A subclass can **override** a method by defining one with the same name. Inside it, `super().method()` calls the parent’s version, so you extend behaviour instead of copying it.',
                'Use inheritance for "is a" relationships (a manager is an employee). For "has a" relationships (a car has an engine), store one object inside another instead.',
            ],
            '''
            class Animal:
                def __init__(self, name):
                    self.name = name

                def speak(self):
                    return f"{self.name} makes a sound"

            class Dog(Animal):
                def __init__(self, name, breed):
                    super().__init__(name)
                    self.breed = breed

                def speak(self):
                    return f"{self.name} the {self.breed} barks"

            for pet in [Animal("Generic"), Dog("Rex", "collie")]:
                print(pet.speak())
            print(isinstance(Dog("A", "pug"), Animal))
            ''',
            [
                code('Employees and managers', [
                    step('Define `Employee(name, salary)` with a method `pay()` that returns the monthly pay: salary / 12, rounded to 2 decimals.',
                         ("call('Employee', 'Ada', 60000).pay() == 5000.0", 'return round(self.salary / 12, 2)')),
                    step('Define `Manager(Employee)` that also takes a yearly `bonus`. Use `super().__init__` and override `pay()` to add bonus / 12, reusing the parent with `super().pay()`.',
                         ("call('Manager', 'Lin', 90000, 12000).pay() == 8500.0", 'return round(super().pay() + self.bonus / 12, 2)'),
                         ("issubclass(var('Manager'), var('Employee')) and count(r'super\\(\\)') >= 2", 'Inherit from Employee and use super() in both methods.')),
                    step('Loop over `[Employee("Ada", 60000), Manager("Lin", 90000, 12000)]` and print each as `Ada: 5000.00`.',
                         ("lines[:2] == ['Ada: 5000.00', 'Lin: 8500.00']", 'print(f"{person.name}: {person.pay():.2f}")')),
                ], '# Define Employee and Manager\n', '''
                class Employee:
                    def __init__(self, name, salary):
                        self.name = name
                        self.salary = salary

                    def pay(self):
                        return round(self.salary / 12, 2)

                class Manager(Employee):
                    def __init__(self, name, salary, bonus):
                        super().__init__(name, salary)
                        self.bonus = bonus

                    def pay(self):
                        return round(super().pay() + self.bonus / 12, 2)

                for person in [Employee("Ada", 60000), Manager("Lin", 90000, 12000)]:
                    print(f"{person.name}: {person.pay():.2f}")
                '''),
                predict('''
                class A:
                    def hello(self):
                        return "A"

                class B(A):
                    def hello(self):
                        return "B+" + super().hello()

                print(B().hello(), isinstance(B(), A))
                ''', 'B+A True', ['B True', 'A True', 'B+A False'], 'B overrides hello and calls the parent version; a B is also an A.'),
                choice('When is inheritance a good fit?', 'When the new class is a specialised kind of the base class', ['Whenever two classes share one attribute', 'When one object contains another', 'To make code run faster'],
                       'Use "is a" for inheritance and "has a" for composition.'),
            ], minutes=11),
    ],
    [
        ('What does __init__ do?', 'Sets up a new instance when it is created', ['Deletes an object', 'Prints an object', 'Imports a class'], 'It runs automatically on creation.'),
        ('What does this code print?', 'Rex', ['name', 'None', 'An error'], 'The attribute was stored on self.', 'class Dog:\n    def __init__(self, name):\n        self.name = name\nprint(Dog("Rex").name)'),
        ('What does this code print?', '2 1', ['2 2', '1 1', '1 2'], 'Each instance has its own count.', 'class C:\n    def __init__(self):\n        self.n = 0\n    def up(self):\n        self.n += 1\na, b = C(), C()\na.up(); a.up(); b.up()\nprint(a.n, b.n)'),
        ('Which method makes len(obj) work?', '__len__', ['__size__', 'len', '__count__'], 'len() calls obj.__len__().'),
        ('What does this code print?', 'P(1)', ['<P object>', '1', 'P'], '__repr__ controls how the object appears.', 'class P:\n    def __init__(self, v):\n        self.v = v\n    def __repr__(self):\n        return f"P({self.v})"\nprint(P(1))'),
        ('What does super().__init__(name) do in a subclass?', 'Runs the parent class’s __init__', ['Creates a second object', 'Deletes the parent', 'Calls the subclass again'], 'It reuses the parent’s setup.'),
        ('What does this code print?', 'woof', ['...', 'None', 'An error'], 'Dog overrides sound.', 'class Animal:\n    def sound(self):\n        return "..."\nclass Dog(Animal):\n    def sound(self):\n        return "woof"\nprint(Dog().sound())'),
        ('What does this code print?', 'True False', ['True True', 'False False', 'False True'], 'A Dog is an Animal, but an Animal is not a Dog.', 'class Animal: pass\nclass Dog(Animal): pass\nprint(isinstance(Dog(), Animal), isinstance(Animal(), Dog))'),
        ('Without __eq__, when are two objects equal with ==?', 'Only when they are the same object', ['When all attributes match', 'Always', 'Never'], 'The default compares identity.'),
        ('A car has an engine. Which design fits best?', 'Store an Engine object as an attribute of Car', ['Make Car inherit from Engine', 'Make Engine inherit from Car', 'Use one class for both'], '"Has a" means composition, not inheritance.'),
    ],
    [
        ('Class and instance', 'class Dog:\n    def __init__(self, name):\n        self.name = name\nrex = Dog("Rex")\nprint(rex.name)', '__init__ stores attributes on self.'),
        ('Methods', 'class Account:\n    def __init__(self):\n        self.balance = 0\n    def deposit(self, amount):\n        self.balance += amount\na = Account()\na.deposit(5)\nprint(a.balance)', 'Methods read and change self.'),
        ('Special methods', 'class V:\n    def __init__(self, x):\n        self.x = x\n    def __repr__(self):\n        return f"V({self.x})"\n    def __add__(self, o):\n        return V(self.x + o.x)\nprint(V(1) + V(2))', '__repr__, __str__, __eq__, __add__, __len__.'),
        ('Inheritance', 'class A:\n    def hi(self):\n        return "A"\nclass B(A):\n    def hi(self):\n        return "B" + super().hi()\nprint(B().hi())', 'Subclass, override, super().'),
        ('isinstance', 'print(isinstance(3, int), isinstance(True, int))', 'Checks an object’s type, including parent classes.'),
    ],
)

FUNCTIONS_DEEP = chapter(
    'Functions in depth',
    'Flexible arguments, functions as values, closures, and decorators — the tools behind most Python libraries.',
    [
        lesson(
            '*args and **kwargs',
            ['Accept any number of positional arguments', 'Accept any keyword arguments', 'Unpack lists and dictionaries into calls'],
            [
                '`def total(*numbers):` collects any number of positional arguments into a tuple called `numbers`.',
                '`def build(**options):` collects keyword arguments into a dictionary. The names `args` and `kwargs` are only a convention — the stars do the work.',
                'Stars also work in the other direction: `total(*values)` spreads a list into arguments, and `f(**settings)` spreads a dictionary into keyword arguments.',
            ],
            '''
            def total(*numbers):
                return sum(numbers)

            def describe(name, **details):
                parts = [f"{key}={value}" for key, value in details.items()]
                return f"{name}: " + ", ".join(parts)

            print(total(1, 2, 3), total())
            print(describe("Ada", role="admin", age=36))
            values = [4, 5]
            print(total(*values))
            options = {"sep": " | "}
            print("a", "b", **options)
            ''',
            [
                code('Flexible helpers', [
                    step('Define `average(*nums)` that returns the mean of any number of values rounded to 2 decimals, or `0` when called with none.',
                         ("call('average', 1, 2, 4) == 2.33 and call('average') == 0", 'if not nums: return 0, then return round(sum(nums) / len(nums), 2)'),
                         (r"has(r'\*nums')", 'Collect the values with *nums.')),
                    step('Define `tag(name, text, **attrs)` that returns an HTML string such as `<a href="/home">Home</a>`, with one ` key="value"` part per keyword argument.',
                         ("call('tag', 'a', 'Home', href='/home') == '<a href=\"/home\">Home</a>'", 'Join the attributes: "".join(f\' {k}="{v}"\' for k, v in attrs.items())'),
                         ("call('tag', 'p', 'Hi') == '<p>Hi</p>'", 'With no attributes there should be no extra space.')),
                    step('Call `average(*scores)` with `scores = [70, 85, 90]` and `tag("img", "", src="cat.png", alt="Cat")`, and print both results.',
                         ("lines[:2] == ['81.67', '<img src=\"cat.png\" alt=\"Cat\"></img>']", 'print(average(*scores)) and print(tag("img", "", src="cat.png", alt="Cat"))')),
                ], '# Write average and tag\n', '''
                def average(*nums):
                    if not nums:
                        return 0
                    return round(sum(nums) / len(nums), 2)

                def tag(name, text, **attrs):
                    extras = "".join(f' {key}="{value}"' for key, value in attrs.items())
                    return f"<{name}{extras}>{text}</{name}>"

                scores = [70, 85, 90]
                print(average(*scores))
                print(tag("img", "", src="cat.png", alt="Cat"))
                '''),
                predict('''
                def show(*args, **kwargs):
                    print(args, kwargs)

                show(1, 2, x=3)
                ''', "(1, 2) {'x': 3}", ["[1, 2] {'x': 3}", "(1, 2, 3) {}", "1 2 x=3"], '*args collects a tuple; **kwargs a dictionary.'),
                choice('What does f(*[1, 2, 3]) do?', 'Calls f(1, 2, 3)', ['Calls f with one list argument', 'Multiplies the list', 'Raises a SyntaxError'], 'A star in a call unpacks the sequence.'),
            ], minutes=10),
        lesson(
            'Functions as values',
            ['Store and pass functions like any other value', 'Use map() and filter()', 'Choose behaviour with a dictionary of functions'],
            [
                'In Python, functions are objects: you can store them in variables, put them in lists or dictionaries, and pass them to other functions. You already did this with `key=len`.',
                '`map(func, items)` applies a function to every item; `filter(func, items)` keeps the items where it returns true. Both are lazy — wrap them in `list()` to see the results. A comprehension is often clearer.',
                'A dictionary of functions replaces long if/elif chains: `operations[name](a, b)`.',
            ],
            '''
            def shout(text):
                return text.upper() + "!"

            speak = shout
            print(speak("hi"))
            print(list(map(len, ["a", "bb", "ccc"])))
            print(list(filter(str.isdigit, ["12", "ab", "7"])))
            operations = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b}
            print(operations["mul"](3, 4))
            ''',
            [
                code('A tiny calculator', [
                    step('Create a dictionary `ops` that maps `"+"`, `"-"`, `"*"`, and `"/"` to functions (lambdas are fine).',
                         ("var('ops')['*'](3, 4) == 12 and var('ops')['/'](8, 2) == 4 and var('ops')['-'](5, 7) == -2", 'ops = {"+": lambda a, b: a + b, ...}')),
                    step('Define `calculate(expression)` that splits a string like `"6 * 7"` into three parts and uses `ops` to compute the answer.',
                         ("call('calculate', '6 * 7') == 42 and call('calculate', '10 - 4') == 6", 'a, op, b = expression.split(); return ops[op](float(a), float(b))')),
                    step('Use `map()` to calculate every expression in `problems` and print the list of results.',
                         ("calls('map')", 'list(map(calculate, problems))'),
                         ("'[42.0, 6.0, 2.5]' in lines", 'print(list(map(calculate, problems)))')),
                ], 'problems = ["6 * 7", "10 - 4", "5 / 2"]\n', '''
                problems = ["6 * 7", "10 - 4", "5 / 2"]
                ops = {
                    "+": lambda a, b: a + b,
                    "-": lambda a, b: a - b,
                    "*": lambda a, b: a * b,
                    "/": lambda a, b: a / b,
                }

                def calculate(expression):
                    a, op, b = expression.split()
                    return ops[op](float(a), float(b))

                print(list(map(calculate, problems)))
                '''),
                predict('''
                def twice(func, value):
                    return func(func(value))

                print(twice(lambda n: n + 3, 1), twice(str.upper, "ok"))
                ''', '7 OK', ['4 OK', '7 ok', '6 OK'], 'twice applies the function two times: 1 + 3 + 3 = 7.'),
                choice('What does list(filter(None, [0, 1, "", "a"])) return?', "[1, 'a']", ["[0, '']", "[0, 1, '', 'a']", '[]'], 'With None as the function, filter keeps truthy items.'),
            ], minutes=9),
        lesson(
            'Closures',
            ['Define a function inside a function', 'Return a function that remembers values', 'Update outer variables with nonlocal'],
            [
                'A function defined inside another function can use the outer function’s variables. If the outer function returns it, the inner function **remembers** those values — this is a **closure**.',
                'Closures are function factories: `make_multiplier(3)` returns a function that multiplies by 3.',
                'To *change* an outer variable inside the inner function, declare it `nonlocal`.',
            ],
            '''
            def make_multiplier(factor):
                def multiply(n):
                    return n * factor
                return multiply

            triple = make_multiplier(3)
            print(triple(5), make_multiplier(10)(2))

            def make_counter():
                count = 0
                def counter():
                    nonlocal count
                    count += 1
                    return count
                return counter

            tick = make_counter()
            print(tick(), tick(), tick())
            ''',
            [
                code('Price formatters', [
                    step('Define `make_formatter(symbol)` that returns a function taking an amount and returning text like `€12.50` (2 decimals).',
                         ("call('make_formatter', '€')(12.5) == '€12.50'", 'def fmt(amount): return f"{symbol}{amount:.2f}" — then return fmt.'),
                         ("uses('FunctionDef') and count(r'\\bdef\\b') >= 2", 'Define the inner function inside make_formatter.')),
                    step('Define `make_running_total()` that returns a function: each call adds its argument to a total and returns the new total. Use `nonlocal`.',
                         ("(lambda add: (add(5), add(10))[-1])(call('make_running_total')) == 15", 'Keep total = 0 in the outer function; declare nonlocal total in the inner one.'),
                         ("uses('Nonlocal')", 'Use nonlocal to update the outer variable.')),
                    step('Create `euro = make_formatter("€")` and `add = make_running_total()`. Add 12.5 and then 7.25, and print the formatted final total: `€19.75`.',
                         ("lines[-1] == '€19.75'", 'add(12.5); print(euro(add(7.25)))')),
                ], '# Write make_formatter and make_running_total\n', '''
                def make_formatter(symbol):
                    def fmt(amount):
                        return f"{symbol}{amount:.2f}"
                    return fmt

                def make_running_total():
                    total = 0
                    def add(amount):
                        nonlocal total
                        total += amount
                        return total
                    return add

                euro = make_formatter("€")
                add = make_running_total()
                add(12.5)
                print(euro(add(7.25)))
                '''),
                predict('''
                def outer():
                    x = "outer"
                    def inner():
                        return x
                    x = "changed"
                    return inner

                print(outer()())
                ''', 'changed', ['outer', 'None', 'An error'], 'A closure looks up the variable when it runs, and by then x is "changed".'),
                choice('Why is nonlocal needed in a counter closure?', 'Without it, count += 1 would create a new local variable and fail', ['To make the counter global', 'To speed it up', 'It is never needed'],
                       'Assignment makes a name local unless declared nonlocal or global.'),
            ], minutes=10),
        lesson(
            'Decorators',
            ['Understand what @decorator does', 'Write a decorator that wraps a function', 'Keep the original name with functools.wraps'],
            [
                'A **decorator** is a function that takes a function and returns a new one, usually a wrapper that adds behaviour before or after the original.',
                '`@logged` above `def add(...)` is shorthand for `add = logged(add)`.',
                'Inside the wrapper, accept `*args, **kwargs` so any function can be wrapped, and decorate the wrapper with `@functools.wraps(func)` so it keeps the original name and docstring.',
            ],
            '''
            import functools

            def logged(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    result = func(*args, **kwargs)
                    print(f"{func.__name__}{args} -> {result}")
                    return result
                return wrapper

            @logged
            def add(a, b):
                return a + b

            add(2, 3)
            print(add.__name__)
            ''',
            [
                code('Count and validate calls', [
                    step('Write a decorator `count_calls` that stores how many times the decorated function ran in an attribute `wrapper.calls`.',
                         ("(lambda f: (f(), f(), f.calls)[-1])(var('count_calls')(lambda: None)) == 2", 'Set wrapper.calls = 0 before returning wrapper; add 1 inside wrapper.'),
                         ("calls('wraps')", 'Use functools.wraps(func) on the wrapper.')),
                    step('Write a decorator `positive` that raises `ValueError` if any positional argument is negative, and otherwise calls the function.',
                         ("var('positive')(lambda a, b: a + b)(2, 3) == 5", 'if any(arg < 0 for arg in args): raise ValueError(...)'),
                         (r"has(r'raise\s+ValueError')", 'Raise ValueError when an argument is negative.')),
                    step('Decorate `area(width, height)` with `@count_calls` on top and `@positive` below it. Call `area(3, 4)` and `area(5, 2)`, then try `area(-1, 2)` inside try/except. Print `12 10 calls: 3 rejected`.',
                         ("'12 10 calls: 3 rejected' in lines", 'The outer count_calls wrapper counts every attempt, including the rejected one.'),
                         ("var('area').__name__ == 'area'", 'Use functools.wraps so the decorated function keeps its name.')),
                ], 'import functools\n\n# Write count_calls and positive\n', '''
                import functools

                def count_calls(func):
                    @functools.wraps(func)
                    def wrapper(*args, **kwargs):
                        wrapper.calls += 1
                        return func(*args, **kwargs)
                    wrapper.calls = 0
                    return wrapper

                def positive(func):
                    @functools.wraps(func)
                    def wrapper(*args, **kwargs):
                        if any(arg < 0 for arg in args):
                            raise ValueError("arguments must not be negative")
                        return func(*args, **kwargs)
                    return wrapper

                @count_calls
                @positive
                def area(width, height):
                    return width * height

                first, second = area(3, 4), area(5, 2)
                try:
                    area(-1, 2)
                    status = "accepted"
                except ValueError:
                    status = "rejected"
                print(first, second, f"calls: {area.calls}", status)
                ''', hint='Decorators apply bottom-up: area = count_calls(positive(area)). Set wrapper.calls = 0 after defining wrapper, before returning it.'),
                predict('''
                def exclaim(func):
                    def wrapper():
                        return func() + "!"
                    return wrapper

                @exclaim
                @exclaim
                def hello():
                    return "hi"

                print(hello())
                ''', 'hi!!', ['hi!', 'hi', '!hi!'], 'Each decorator layer adds one "!".'),
                choice('What is @timer above def f() equivalent to?', 'f = timer(f)', ['timer = f(timer)', 'f = timer()', 'f(timer)'], 'The decorator receives the function and its result replaces it.'),
            ], minutes=12),
    ],
    [
        ('What does this code print?', '(1, 2, 3)', ['[1, 2, 3]', '1 2 3', '6'], '*args collects a tuple.', 'def f(*args):\n    return args\nprint(f(1, 2, 3))'),
        ('What does this code print?', "{'a': 1}", ["['a', 1]", 'a=1', '(a, 1)'], '**kwargs collects a dictionary.', 'def f(**kwargs):\n    return kwargs\nprint(f(a=1))'),
        ('What does this code print?', '6', ['[1, 2, 3]', '123', 'An error'], 'The list is unpacked into three arguments.', 'def add(a, b, c):\n    return a + b + c\nprint(add(*[1, 2, 3]))'),
        ('What does this code print?', '[2, 4]', ['[1, 2, 3, 4]', '[1, 3]', '[True, False]'], 'filter keeps items where the function returns true.', 'print(list(filter(lambda n: n % 2 == 0, [1, 2, 3, 4])))'),
        ('What does this code print?', "['A', 'B']", ["['a', 'b']", 'AB', "('A', 'B')"], 'map applies str.upper to each item.', 'print(list(map(str.upper, ["a", "b"])))'),
        ('What is a closure?', 'An inner function that remembers variables from the function that created it', ['A function that closes files', 'A function with no return', 'A class method'], 'The returned function keeps access to outer variables.'),
        ('What does this code print?', '15', ['5', '10', 'An error'], 'add_ten remembers n = 10.', 'def adder(n):\n    return lambda x: x + n\nadd_ten = adder(10)\nprint(add_ten(5))'),
        ('What does @functools.wraps(func) do?', 'Copies the original function’s name and docstring onto the wrapper', ['Makes the function faster', 'Calls the function twice', 'Prevents errors'], 'Without it, the decorated function would be called "wrapper".'),
        ('What does this code print?', 'before\nrun', ['run\nbefore', 'run', 'before'], 'The wrapper prints before calling the function.', 'def deco(f):\n    def w():\n        print("before")\n        f()\n    return w\n@deco\ndef g():\n    print("run")\ng()'),
        ('Which keyword lets an inner function change an outer function’s variable?', 'nonlocal', ['global', 'outer', 'static'], 'nonlocal refers to the nearest enclosing function scope.'),
    ],
    [
        ('*args and **kwargs', 'def f(*args, **kwargs):\n    return args, kwargs\nprint(f(1, 2, x=3))\nprint(f(*[4, 5], **{"y": 6}))', 'Collect in definitions; unpack in calls.'),
        ('Functions as values', 'ops = {"double": lambda n: n * 2}\nprint(ops["double"](4), list(map(abs, [-1, 2])), list(filter(None, [0, 3])))', 'Store, pass, and return functions.'),
        ('Closure', 'def make_adder(n):\n    def add(x):\n        return x + n\n    return add\nprint(make_adder(5)(1))', 'The inner function remembers n.'),
        ('nonlocal', 'def counter():\n    count = 0\n    def tick():\n        nonlocal count\n        count += 1\n        return count\n    return tick\nt = counter()\nprint(t(), t())', 'Change an enclosing variable.'),
        ('Decorator', 'import functools\ndef shout(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        return func(*args, **kwargs).upper()\n    return wrapper\n@shout\ndef hi(name):\n    return f"hi {name}"\nprint(hi("ada"), hi.__name__)', '@deco means f = deco(f). Always use wraps.'),
    ],
)

PROJECT = project(
    'Project: Library inventory manager',
    ['Design classes that work together', 'Use comprehensions, Counter, and key functions', 'Process a batch of requests and report'],
    [
        'A small library wants a program to track its books. You will design two classes — `Book` and `Library` — and use them to process a day of borrowing requests.',
        'This project uses everything from Intermediate Python so far: classes with special methods, dictionaries, comprehensions, sorting with keys, and Counter.',
        'Build it step by step. Each step is tested on its own, so you can check your design as you go.',
    ],
    '''
    class Book:
        def __init__(self, title, year):
            self.title = title
            self.year = year

        def __repr__(self):
            return f"Book({self.title!r}, {self.year})"

    print([Book("Dune", 1965), Book("Emma", 1815)])
    ''',
    [
        code('Build the library', [
            step('Define `Book(title, author, year, copies=1)` storing all four values, with a `__repr__` that returns `Book(\'Dune\', 1965)` for Dune.',
                 ("call('Book', 'Dune', 'Frank Herbert', 1965).copies == 1", 'copies defaults to 1.'),
                 ("repr(call('Book', 'Dune', 'Frank Herbert', 1965)) == \"Book('Dune', 1965)\"", 'Use {self.title!r} to get the quotes.')),
            step('Define `Library` with a `books` dictionary keyed by title, an `add(book)` method (if the title exists, add the copies to it), and `__len__` returning the total number of copies.',
                 ("(lambda lib: (lib.add(var('Book')('A', 'X', 1990)), lib.add(var('Book')('A', 'X', 1990, 2)), len(lib))[-1])(call('Library')) == 3", 'In add: if book.title in self.books, increase its copies; otherwise store it. __len__ sums the copies.')),
            step('Add `checkout(title)`: if the title exists with copies left, take one away and return `True`; otherwise return `False`.',
                 ("(lambda lib: (lib.add(var('Book')('A', 'X', 1990)), lib.checkout('A'), lib.checkout('A'), lib.checkout('Z'))[1:])(call('Library')) == (True, False, False)", 'Use self.books.get(title) and check its copies.')),
            step('Add `available()` returning the sorted titles that still have copies, and `by_decade()` returning a `Counter` of titles per decade (`year // 10 * 10`).',
                 ("(lambda lib: (lib.add(var('Book')('B', 'X', 1984)), lib.add(var('Book')('A', 'X', 1987)), lib.add(var('Book')('C', 'X', 1965, 0)), lib.available())[-1])(call('Library')) == ['A', 'B']", 'sorted(title for title, book in self.books.items() if book.copies > 0)'),
                 ("(lambda lib: (lib.add(var('Book')('B', 'X', 1984)), lib.add(var('Book')('A', 'X', 1987)), lib.add(var('Book')('C', 'X', 1965)), lib.by_decade())[-1])(call('Library')) == {1980: 2, 1960: 1}", 'Counter(book.year // 10 * 10 for book in self.books.values())')),
            step('Create `library`, add every entry in `CATALOG`, then process `REQUESTS` with `checkout`. Print the report exactly as shown in the starter comment.',
                 ("len(var('library')) == 6", 'After the requests, 6 copies should be left.'),
                 ("lines[-4:] == ['Served 3 of 5 requests', 'Unavailable: Emma, Hamlet', 'On the shelf: Beloved, Dune, Neuromancer', 'Decades: 1810s 1, 1960s 2, 1980s 2']", 'Collect the failed titles in a list; format the decades with sorted(library.by_decade().items()).')),
        ], '''
        from collections import Counter

        CATALOG = [
            ("Dune", "Frank Herbert", 1965, 2),
            ("Emma", "Jane Austen", 1815, 1),
            ("Neuromancer", "William Gibson", 1984, 1),
            ("Beloved", "Toni Morrison", 1987, 3),
            ("Dune", "Frank Herbert", 1965, 1),
            ("Ubik", "Philip K. Dick", 1969, 1),
        ]
        REQUESTS = ["Dune", "Emma", "Emma", "Hamlet", "Ubik"]

        # Expected report:
        # Served 3 of 5 requests
        # Unavailable: Emma, Hamlet
        # On the shelf: Beloved, Dune, Neuromancer
        # Decades: 1810s 1, 1960s 2, 1980s 2
        ''', '''
        from collections import Counter

        CATALOG = [
            ("Dune", "Frank Herbert", 1965, 2),
            ("Emma", "Jane Austen", 1815, 1),
            ("Neuromancer", "William Gibson", 1984, 1),
            ("Beloved", "Toni Morrison", 1987, 3),
            ("Dune", "Frank Herbert", 1965, 1),
            ("Ubik", "Philip K. Dick", 1969, 1),
        ]
        REQUESTS = ["Dune", "Emma", "Emma", "Hamlet", "Ubik"]

        class Book:
            def __init__(self, title, author, year, copies=1):
                self.title = title
                self.author = author
                self.year = year
                self.copies = copies

            def __repr__(self):
                return f"Book({self.title!r}, {self.year})"

        class Library:
            def __init__(self):
                self.books = {}

            def add(self, book):
                if book.title in self.books:
                    self.books[book.title].copies += book.copies
                else:
                    self.books[book.title] = book

            def __len__(self):
                return sum(book.copies for book in self.books.values())

            def checkout(self, title):
                book = self.books.get(title)
                if book is None or book.copies == 0:
                    return False
                book.copies -= 1
                return True

            def available(self):
                return sorted(title for title, book in self.books.items() if book.copies > 0)

            def by_decade(self):
                return Counter(book.year // 10 * 10 for book in self.books.values())

        library = Library()
        for entry in CATALOG:
            library.add(Book(*entry))

        failed = [title for title in REQUESTS if not library.checkout(title)]
        print(f"Served {len(REQUESTS) - len(failed)} of {len(REQUESTS)} requests")
        print("Unavailable: " + ", ".join(failed))
        print("On the shelf: " + ", ".join(library.available()))
        print("Decades: " + ", ".join(f"{decade}s {count}" for decade, count in sorted(library.by_decade().items())))
        ''', intro='The starter has the catalogue, the requests, and the report you should produce.',
            hint='Build Book first and test it with print(Book("Dune", "Frank Herbert", 1965)). Then grow Library one method at a time.'),
    ])

CHAPTERS = [ITERATION, STDLIB, CLASSES, FUNCTIONS_DEEP]
