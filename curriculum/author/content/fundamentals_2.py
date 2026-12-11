"""Python Fundamentals, chapters 5–8 and the path project: loops, functions,
tuples/dictionaries/sets, errors and files (tutorial sections 4, 5, 7, 8)."""

from dsl import blanks, chapter, choice, code, fix, lesson, order, predict, project, step

LOOPS = chapter(
    'Loops',
    'Repeat work with for and while, count with range(), and use the classic loop patterns.',
    [
        lesson(
            'for loops',
            ['Repeat code once for each item', 'Build a running total', 'Loop over the characters of a string'],
            [
                'A `for` loop runs its indented block once for every item in a sequence: `for city in cities:` sets `city` to each item in turn.',
                'A very common pattern is the **accumulator**: start a variable before the loop (`total = 0`) and update it inside (`total += price`). Print the result after the loop, without indentation.',
                'Strings are sequences too, so `for letter in "hello":` visits each character.',
            ],
            '''
            prices = [4, 10, 6]
            total = 0
            for price in prices:
                total += price
                print("added", price, "-> total", total)
            print("Final total:", total)
            ''',
            [
                code('Total a shopping basket', [
                    step('`basket = [2.5, 4.0, 1.25, 3.75]`. Use a `for` loop to add every price to a variable `total` that starts at 0.',
                         ("isclose(var('total', 0), 11.5)", 'Start with total = 0 before the loop, then total += price inside it.'),
                         ("uses('For')", 'Use a for loop rather than sum() here.')),
                    step('After the loop, print `Total: 11.50` with two decimal places.',
                         ("'Total: 11.50' in lines", 'print(f"Total: {total:.2f}") — and make sure it is not indented inside the loop.')),
                ], 'basket = [2.5, 4.0, 1.25, 3.75]\n', '''
                basket = [2.5, 4.0, 1.25, 3.75]
                total = 0
                for price in basket:
                    total += price
                print(f"Total: {total:.2f}")
                '''),
                code('Count the vowels', [
                    step('`text = "Programming in Python"`. Loop over `text.lower()` and count how many characters are vowels (`a`, `e`, `i`, `o`, `u`) in a variable `vowels`.',
                         ("var('vowels') == 5", 'Inside the loop: if letter in "aeiou": vowels += 1.')),
                    step('Print `5 vowels`.',
                         ("'5 vowels' in lines", 'print(f"{vowels} vowels")')),
                ], 'text = "Programming in Python"\n', '''
                text = "Programming in Python"
                vowels = 0
                for letter in text.lower():
                    if letter in "aeiou":
                        vowels += 1
                print(f"{vowels} vowels")
                '''),
                predict('''
                total = 0
                for n in [3, 5, 7]:
                    total += n
                    print(total)
                ''', '3\n8\n15', ['15', '3\n5\n7', '15\n15\n15'], 'The print is inside the loop, so it runs after each addition.'),
            ], minutes=10),
        lesson(
            'Counting with range()',
            ['Generate sequences of numbers with range()', 'Use start, stop, and step', 'Loop a set number of times'],
            [
                '`range(5)` produces 0, 1, 2, 3, 4 — five numbers, stopping **before** 5. `range(2, 6)` gives 2 to 5, and `range(0, 20, 5)` counts in steps of 5.',
                'Use `for i in range(n):` to repeat something n times. A negative step counts down: `range(10, 0, -1)`.',
                'Wrap it in `list()` to see the numbers: `list(range(3))` is `[0, 1, 2]`.',
            ],
            '''
            print(list(range(5)))
            print(list(range(2, 6)))
            print(list(range(0, 20, 5)))
            for i in range(3, 0, -1):
                print(i)
            print("Lift off!")
            ''',
            [
                code('Print a times table', [
                    step('Use `range(1, 6)` to print the 7 times table from 1 to 5, one line each, like `7 x 1 = 7`.',
                         ("lines[:5] == ['7 x 1 = 7', '7 x 2 = 14', '7 x 3 = 21', '7 x 4 = 28', '7 x 5 = 35']", 'Loop with for n in range(1, 6) and print(f"7 x {n} = {7 * n}").'),
                         ("calls('range')", 'Use range() to generate the numbers.')),
                    step('Then use a range with a step to print the even numbers from 2 to 10 on one line as a list: `[2, 4, 6, 8, 10]`.',
                         ("'[2, 4, 6, 8, 10]' in lines", 'list(range(2, 11, 2)) — the stop value 11 makes 10 included.')),
                ], '# Use range() twice\n', '''
                for n in range(1, 6):
                    print(f"7 x {n} = {7 * n}")
                print(list(range(2, 11, 2)))
                '''),
                choice('Which range produces 10, 8, 6, 4, 2?', 'range(10, 0, -2)', ['range(10, 2, -2)', 'range(2, 10, 2)', 'range(10, 1, 2)'],
                       'Start at 10, step -2, and stop before 0 so 2 is included.'),
                predict('print(len(range(3, 15, 4)), list(range(3, 15, 4)))', '3 [3, 7, 11]', ['4 [3, 7, 11, 15]', '3 [3, 7, 11, 15]', '4 [3, 7, 11]'],
                        'The numbers are 3, 7, and 11. The next one, 15, is not included because the range stops before 15.'),
            ], minutes=8),
        lesson(
            'while loops',
            ['Repeat while a condition stays true', 'Make sure the loop ends', 'Choose between for and while'],
            [
                'A `while` loop repeats as long as its condition is true. Something inside the loop must change, or it runs forever.',
                'Use `for` when you know what you are looping over. Use `while` when you repeat until something happens — a balance reaches a target, a guess is right, the data runs out.',
                'In this lab, a loop that never ends is stopped after a few seconds. In a terminal, press Ctrl+C.',
            ],
            '''
            savings = 100
            months = 0
            while savings < 150:
                savings *= 1.1
                months += 1
            print(months, "months:", round(savings, 2))
            ''',
            [
                code('Double your money', [
                    step('Start with `balance = 1000`. Each year the balance grows by 7% (`balance *= 1.07`). Use a `while` loop to count the number of `years` until the balance reaches at least 2000.',
                         ("var('years') == 11", 'Loop while balance < 2000, growing the balance and adding 1 to years each time.'),
                         ("uses('While')", 'Use a while loop — you do not know the number of years in advance.')),
                    step('Print `11 years, balance 2104.85`.',
                         ("'11 years, balance 2104.85' in lines", 'Round the balance to 2 decimals in an f-string: {balance:.2f}.')),
                ], 'balance = 1000\nyears = 0\n', '''
                balance = 1000
                years = 0
                while balance < 2000:
                    balance *= 1.07
                    years += 1
                print(f"{years} years, balance {balance:.2f}")
                '''),
                fix('Stop the endless countdown', [
                    step('This loop never ends. Make it print 5, 4, 3, 2, 1 and then `Done`.',
                         ("lines == ['5', '4', '3', '2', '1', 'Done']", 'The variable in the condition never changes. Decrease n inside the loop.')),
                ], '''
                n = 5
                while n > 0:
                    print(n)
                print("Done")
                ''', '''
                n = 5
                while n > 0:
                    print(n)
                    n -= 1
                print("Done")
                ''', hint='Add n -= 1 as the last line inside the loop body.'),
                choice('When is a while loop a better fit than a for loop?', 'When you repeat until a condition changes, not over a known collection', ['When you loop over a list', 'When you need range()', 'Never; for loops can do everything'],
                       'for walks through items; while repeats until something happens.'),
            ], minutes=9),
        lesson(
            'break, continue, and loop patterns',
            ['Leave a loop early with break', 'Skip an item with continue', 'Find, count, and filter items'],
            [
                '`break` ends the loop immediately — perfect for "find the first match". `continue` skips the rest of this pass and moves to the next item.',
                'A loop can have an `else` block that runs only when the loop finished **without** `break` — a tidy way to say "not found".',
                'Most loops follow a pattern: **accumulate** (total, count), **search** (find the first match), or **filter** (build a new list of the items you want).',
            ],
            '''
            readings = [12, -1, 15, 40, 9]
            valid = []
            for value in readings:
                if value < 0:
                    continue
                if value > 30:
                    print("Alarm at", value)
                    break
                valid.append(value)
            else:
                print("All readings checked")
            print(valid)
            ''',
            [
                code('Find the first late delivery', [
                    step('`minutes = [12, 25, 18, 47, 33, 52]`. Loop through the list and stop at the first value over 40, storing it in `first_late`. Use `break`.',
                         ("var('first_late') == 47", 'Inside the loop: if m > 40, set first_late = m and break.'),
                         ("uses('Break')", 'Use break to stop as soon as you find it.')),
                    step('Build a list `on_time` with every delivery of 30 minutes or less (loop over the whole list again; use `continue` to skip the others). Print `first_late` and `on_time`.',
                         ("var('on_time') == [12, 25, 18]", 'Skip values over 30 with continue, append the rest.'),
                         ("'47 [12, 25, 18]' in lines", 'print(first_late, on_time)')),
                ], 'minutes = [12, 25, 18, 47, 33, 52]\n', '''
                minutes = [12, 25, 18, 47, 33, 52]
                first_late = None
                for m in minutes:
                    if m > 40:
                        first_late = m
                        break
                on_time = []
                for m in minutes:
                    if m > 30:
                        continue
                    on_time.append(m)
                print(first_late, on_time)
                '''),
                order('Arrange the lines to print the first even number, 8.', '''
                for n in [3, 7, 8, 10]:
                    if n % 2 == 0:
                        print(n)
                        break
                ''', 'break must sit inside the if, after the print, so the loop stops at the first even number.'),
                predict('''
                for n in [1, 3, 5]:
                    if n == 4:
                        break
                else:
                    print("no 4")
                ''', 'no 4', ['nothing', '4', 'no 4\nno 4\nno 4'], 'The loop never hits break, so the else block runs once at the end.'),
            ], minutes=10),
    ],
    [
        ('How many times does this loop body run: for i in range(4)?', '4', ['3', '5', '0'], 'range(4) is 0, 1, 2, 3.'),
        ('What does this code print?', '[1, 3, 5]', ['[1, 3, 5, 7]', '[0, 2, 4, 6]', '[1, 2, 3, 4, 5, 6]'], 'Start 1, stop before 7, step 2.', 'print(list(range(1, 7, 2)))'),
        ('What does this code print?', '6', ['3', '0', '123'], 'The accumulator adds 1, 2, then 3.', 'total = 0\nfor n in [1, 2, 3]:\n    total += n\nprint(total)'),
        ('What does continue do?', 'Skips to the next loop iteration', ['Ends the loop', 'Restarts the program', 'Repeats the same item'], 'The rest of the body is skipped for this item.'),
        ('What does this code print?', '1\n2', ['1\n2\n3', '1', '3'], 'break stops the loop when n is 3, before printing it.', 'for n in [1, 2, 3, 4]:\n    if n == 3:\n        break\n    print(n)'),
        ('What does this code print?', '3', ['2', '4', 'An endless loop'], 'n doubles: 1, 2, 4, 8 — three doublings until n >= 8.', 'n = 1\nsteps = 0\nwhile n < 8:\n    n *= 2\n    steps += 1\nprint(steps)'),
        ('When does a loop’s else block run?', 'When the loop ends without break', ['Only when the list is empty', 'After every iteration', 'When an error happens'], 'It is a neat "not found" branch.'),
        ('What does this code print?', 'b\nd', ['a\nc', 'a\nb\nc\nd', 'b'], 'continue skips the odd positions.', 'for i, ch in enumerate("abcd"):\n    if i % 2 == 0:\n        continue\n    print(ch)'),
        ('Which loop counts down from 3 to 1?', 'for i in range(3, 0, -1):', ['for i in range(3, 1):', 'for i in range(1, 3, -1):', 'for i in range(-3):'], 'A negative step counts down; stop before 0.'),
        ('Why might a while loop never end?', 'Nothing in the body changes the condition', ['while loops always end after 100 passes', 'The condition is checked only once', 'break is required in every while loop'], 'Update a variable used in the condition.'),
    ],
    [
        ('for loop', 'for item in ["a", "b"]:\n    print(item)', 'Runs the block once per item.'),
        ('range', 'print(list(range(3)), list(range(2, 8, 2)), list(range(3, 0, -1)))', 'range(stop), range(start, stop), range(start, stop, step). Stop is excluded.'),
        ('Accumulator', 'total = 0\nfor n in [4, 5, 6]:\n    total += n\nprint(total)', 'Start before the loop, update inside, use after.'),
        ('while', 'n = 3\nwhile n > 0:\n    n -= 1\nprint(n)', 'Repeat until the condition becomes false; change something each pass.'),
        ('break / continue / else', 'for n in [1, 2, 3]:\n    if n == 2:\n        continue\n    print(n)\nelse:\n    print("finished without break")', 'break exits; continue skips; else runs when no break happened.'),
    ],
)

FUNCTIONS = chapter(
    'Functions',
    'Package code into reusable functions with parameters, return values, defaults, and documentation.',
    [
        lesson(
            'Defining functions',
            ['Define a function with def', 'Call it as many times as you need', 'Keep code DRY: don’t repeat yourself'],
            [
                'A **function** is a named block of code. Define it with `def name():` and an indented body; nothing happens until you **call** it with `name()`.',
                'Functions let you write a piece of logic once and reuse it, which makes programs shorter and easier to fix: change the function and every call benefits.',
                'Define a function before the line that calls it. Name functions with verbs: `print_report`, `calculate_tax`.',
            ],
            '''
            def greet():
                print("Hello!")
                print("Welcome to the lab.")

            greet()
            greet()
            ''',
            [
                code('Write a banner function', [
                    step('Define a function `banner()` that prints a line of 20 `=` characters, then `Python Practice Lab`, then another line of 20 `=`.',
                         ("defines('banner')", 'Start with def banner(): and indent the three prints.'),
                         ("printed('banner') == '=' * 20 + '\\nPython Practice Lab\\n' + '=' * 20", 'Use print("=" * 20) for the lines.')),
                    step('Call `banner()` twice.',
                         ("len([line for line in lines if line == 'Python Practice Lab']) == 2", 'Write banner() on two separate lines, not indented.')),
                ], '# Define banner() and call it twice\n', '''
                def banner():
                    print("=" * 20)
                    print("Python Practice Lab")
                    print("=" * 20)

                banner()
                banner()
                '''),
                fix('Fix the function', [
                    step('Make the program print `Tea is ready` once.',
                         ("lines == ['Tea is ready']", 'A function definition needs a colon and an indented body, and you must call it with parentheses.')),
                ], '''
                def make_tea()
                print("Tea is ready")

                make_tea
                ''', '''
                def make_tea():
                    print("Tea is ready")

                make_tea()
                ''', hint='Three fixes: a colon after def make_tea(), indent the print, and call make_tea() with parentheses.'),
                choice('What happens when Python reaches a def block?', 'It stores the function; the body runs only when called', ['It runs the body immediately', 'It runs the body twice', 'It prints the function name'],
                       'Defining and calling are separate steps.'),
            ], minutes=8),
        lesson(
            'Parameters and return values',
            ['Pass information in with parameters', 'Send a result back with return', 'Tell print and return apart'],
            [
                'Parameters are the inputs a function expects: `def area(width, height):`. When you call `area(3, 4)`, the **arguments** 3 and 4 are assigned to those names.',
                '`return` sends a value back to the caller, so you can store or reuse it: `size = area(3, 4)`. `return` also ends the function immediately.',
                '**print shows, return gives back.** A function that only prints returns `None`, so you cannot calculate with its result.',
            ],
            '''
            def area(width, height):
                return width * height

            def describe(width, height):
                size = area(width, height)
                return f"{width} x {height} = {size}"

            print(area(3, 4) + area(2, 2))
            print(describe(5, 6))
            ''',
            [
                code('Convert temperatures', [
                    step('Define `to_fahrenheit(celsius)` that **returns** `celsius * 9 / 5 + 32`.',
                         ("defines('to_fahrenheit')", 'Write def to_fahrenheit(celsius):'),
                         ("call('to_fahrenheit', 100) == 212 and call('to_fahrenheit', 0) == 32", 'Return the value with return, do not print it.')),
                    step('Define `is_hot(celsius)` that returns `True` when the Fahrenheit value is above 86, using `to_fahrenheit` inside it.',
                         ("call('is_hot', 31) is True and call('is_hot', 30) is False", 'return to_fahrenheit(celsius) > 86')),
                    step('Print the result of `to_fahrenheit(25)` and `is_hot(25)` on one line.',
                         ("'77.0 False' in lines", 'print(to_fahrenheit(25), is_hot(25))')),
                ], '# Define to_fahrenheit and is_hot\n', '''
                def to_fahrenheit(celsius):
                    return celsius * 9 / 5 + 32

                def is_hot(celsius):
                    return to_fahrenheit(celsius) > 86

                print(to_fahrenheit(25), is_hot(25))
                '''),
                predict('''
                def double(n):
                    print(n * 2)

                result = double(4)
                print(result)
                ''', '8\nNone', ['8\n8', '8', 'None\n8'], 'double prints 8 but returns nothing, so result is None.'),
                blanks('Return early', [
                    step('Complete `grade(score)` so it returns "pass" for scores of 50 or more and "fail" otherwise. The program should print `pass fail`.',
                         ("'pass fail' in lines", 'Use return in both places.'),
                         ("call('grade', 50) == 'pass' and call('grade', 49) == 'fail'", 'Check the boundary: 50 should pass.')),
                ], '''
                def grade(score):
                    if score >= 50:
                        ____ "pass"
                    ____ "fail"

                print(grade(72), grade(31))
                ''', '''
                def grade(score):
                    if score >= 50:
                        return "pass"
                    return "fail"

                print(grade(72), grade(31))
                ''', hint='Both blanks are the same keyword. After the first return runs, the function stops.'),
            ], minutes=10),
        lesson(
            'Default and keyword arguments',
            ['Give parameters default values', 'Call functions with keyword arguments', 'Avoid the mutable default trap'],
            [
                'A parameter can have a **default**: `def greet(name, greeting="Hello"):`. Callers may leave it out.',
                'Arguments can be passed by name: `greet(greeting="Hi", name="Ada")`. Keyword arguments make calls self-explanatory, especially for options such as `round(x, ndigits=2)` or `print(..., sep="-")`.',
                'Never use a list or dictionary as a default value: it is created once and shared between calls. Use `None` and create a new list inside the function.',
            ],
            '''
            def greet(name, greeting="Hello", punctuation="!"):
                return f"{greeting}, {name}{punctuation}"

            print(greet("Ada"))
            print(greet("Lin", "Welcome"))
            print(greet(name="Sam", punctuation="."))
            print("a", "b", "c", sep="-")
            ''',
            [
                code('Price with optional discount', [
                    step('Define `final_price(price, discount=0, tax=0.2)` that returns the price after taking off the discount fraction and then adding tax, rounded to 2 decimals.',
                         ("call('final_price', 100) == 120.0", 'With no discount: 100 * (1 - 0) * (1 + 0.2) = 120.0'),
                         ("call('final_price', 100, 0.25) == 90.0", 'Discount first: 100 * 0.75 = 75, then tax: 75 * 1.2 = 90.0')),
                    step('Print `final_price(80)` and `final_price(80, tax=0)` using a keyword argument for tax.',
                         ("lines[-1] in ('96.0 80', '96.0 80.0')", 'print(final_price(80), final_price(80, tax=0))'),
                         (r"has(r'tax\s*=\s*0\b')", 'Pass tax=0 by name.')),
                ], '# Define final_price with defaults\n', '''
                def final_price(price, discount=0, tax=0.2):
                    return round(price * (1 - discount) * (1 + tax), 2)

                print(final_price(80), final_price(80, tax=0))
                '''),
                fix('Fix the shared list', [
                    step("Each call should start with a fresh list. Make the program print `['a']` and then `['b']`.",
                         ("lines == [\"['a']\", \"['b']\"]", 'Use items=None as the default and create the list inside the function.')),
                ], '''
                def add_item(item, items=[]):
                    items.append(item)
                    return items

                print(add_item("a"))
                print(add_item("b"))
                ''', '''
                def add_item(item, items=None):
                    if items is None:
                        items = []
                    items.append(item)
                    return items

                print(add_item("a"))
                print(add_item("b"))
                ''', hint='Default values are created once, when def runs. Replace items=[] with items=None, then: if items is None: items = []'),
                predict('''
                def power(base, exponent=2):
                    return base ** exponent

                print(power(3), power(2, 5), power(exponent=3, base=2))
                ''', '9 32 8', ['9 10 8', '6 32 6', '9 32 9'], '3 ** 2 is 9; 2 ** 5 is 32; keyword arguments can come in any order: 2 ** 3 is 8.'),
            ], minutes=10),
        lesson(
            'Scope and docstrings',
            ['Understand local and global variables', 'Document a function with a docstring', 'Design small, focused functions'],
            [
                'Variables created inside a function are **local**: they exist only while the function runs. A function can read a global variable, but assigning to that name inside creates a new local one.',
                'Instead of changing globals, pass values in as parameters and return results. That keeps functions predictable and easy to test.',
                'A **docstring** is a string on the first line of the body that explains what the function does. `help(function)` shows it, and editors display it as you type.',
            ],
            '''
            RATE = 0.2   # a global constant

            def tax(amount):
                """Return the tax due on amount at the standard rate."""
                result = amount * RATE   # result is local
                return result

            print(tax(50))
            print(tax.__doc__)
            ''',
            [
                code('Document and fix the scope', [
                    step('Define `count_words(text)` with a docstring and make it return the number of words in `text` (use `split()`).',
                         ("call('count_words', 'a b  c') == 3", 'return len(text.split())'),
                         ("var('count_words') is not None and bool(var('count_words').__doc__)", 'Add a docstring in triple quotes as the first line of the body.')),
                    step('Call it on `"Readability counts in Python"` and print the result, then print the docstring with `count_words.__doc__`.',
                         ("lines[0] == '4' and len(lines) >= 2", 'print(count_words("Readability counts in Python")) then print(count_words.__doc__)')),
                ], '# Write count_words with a docstring\n', '''
                def count_words(text):
                    """Return how many whitespace-separated words text contains."""
                    return len(text.split())

                print(count_words("Readability counts in Python"))
                print(count_words.__doc__)
                '''),
                predict('''
                x = 10

                def change():
                    x = 99
                    return x

                print(change(), x)
                ''', '99 10', ['99 99', '10 10', '10 99'], 'Assigning x inside the function creates a local x; the global x stays 10.'),
                choice('Which design is easiest to test?', 'A function that takes inputs as parameters and returns a result', ['A function that reads and changes global variables', 'A function that only prints', 'One long function that does everything'],
                       'Inputs in, result out: you can call it with any values and check the answer.'),
            ], minutes=9),
    ],
    [
        ('Which keyword defines a function?', 'def', ['function', 'fn', 'define'], 'def name(parameters):'),
        ('What does a function return if it has no return statement?', 'None', ['0', 'An empty string', 'The last printed value'], 'Python returns None by default.'),
        ('What does this code print?', '7', ['34', 'None', '3 4'], 'add returns 3 + 4.', 'def add(a, b):\n    return a + b\nprint(add(3, 4))'),
        ('What does this code print?', 'Hi, Ada', ['Hello, Ada', 'Hi, name', 'An error'], 'The argument replaces the default.', 'def greet(name, word="Hello"):\n    return f"{word}, {name}"\nprint(greet("Ada", "Hi"))'),
        ('What does return do besides giving back a value?', 'Ends the function immediately', ['Prints the value', 'Restarts the function', 'Deletes local variables only'], 'Code after a return that runs is skipped.'),
        ('What does this code print?', '5', ['10', 'None', 'An error'], 'The local x inside f does not change the global.', 'x = 5\ndef f():\n    x = 10\nf()\nprint(x)'),
        ('Why is def f(items=[]) risky?', 'The same list is shared by every call', ['Lists cannot be parameters', 'It is a syntax error', 'The list is deleted after each call'], 'Use None and create a new list inside.'),
        ('What does this code print?', '1-2-3', ['1 2 3', '123', '1-2-3-'], 'sep replaces the space between values.', 'print(1, 2, 3, sep="-")'),
        ('What is a docstring?', 'A string at the start of a function body that documents it', ['A comment starting with #', 'The function name', 'A string that is returned'], 'help() and editors show it.'),
        ('What does this code print?', '12', ['7', '34', 'None'], 'calc returns 3 * 4, using keyword arguments.', 'def calc(a, b):\n    return a * b\nprint(calc(b=4, a=3))'),
    ],
    [
        ('Define and call', 'def greet(name):\n    return f"Hi {name}"\nprint(greet("Ada"))', 'def, parameters, return, then call with ().'),
        ('Defaults and keywords', 'def area(w, h=1):\n    return w * h\nprint(area(3), area(3, h=4))', 'Defaults make arguments optional; keywords name them.'),
        ('print vs return', 'def show(x):\n    print(x)\nresult = show(2)\nprint(result)', 'A function that only prints returns None.'),
        ('Safe defaults', 'def add(item, items=None):\n    items = [] if items is None else items\n    items.append(item)\n    return items\nprint(add(1), add(2))', 'Never use [] or {} as a default value.'),
        ('Docstring', 'def f():\n    """Explain what f does."""\nprint(f.__doc__)', 'First string in the body documents the function.'),
    ],
)

COLLECTIONS = chapter(
    'Tuples, dictionaries, and sets',
    'Group fixed records in tuples, look values up by key in dictionaries, and keep unique items in sets.',
    [
        lesson(
            'Tuples and unpacking',
            ['Create tuples for fixed records', 'Unpack values into names', 'Return several values from a function'],
            [
                'A **tuple** is like a list that cannot change: `point = (3, 4)`. Use tuples for small fixed records such as coordinates or (name, score) pairs.',
                '**Unpacking** assigns each item to a name: `x, y = point`. It also swaps values in one line: `a, b = b, a`.',
                'A function can return several values as a tuple: `return low, high`, and the caller unpacks them.',
            ],
            '''
            point = (3, 4)
            x, y = point
            print(x, y)

            def min_max(values):
                return min(values), max(values)

            low, high = min_max([7, 2, 9])
            print(low, high)
            a, b = 1, 2
            a, b = b, a
            print(a, b)
            ''',
            [
                code('Report a route', [
                    step('`trip = ("Paris", "Rome", 1420)`. Unpack it into `start`, `end`, and `km` in one line.',
                         ("var('start') == 'Paris' and var('end') == 'Rome' and var('km') == 1420", 'start, end, km = trip')),
                    step('Define `split_time(minutes)` that returns two values: whole hours and remaining minutes.',
                         ("call('split_time', 135) == (2, 15)", 'return minutes // 60, minutes % 60')),
                    step('Unpack `split_time(135)` into `hours, mins` and print `Paris to Rome: 1420 km, 2h 15m`.',
                         ("'Paris to Rome: 1420 km, 2h 15m' in lines", 'hours, mins = split_time(135), then an f-string.')),
                ], 'trip = ("Paris", "Rome", 1420)\n', '''
                trip = ("Paris", "Rome", 1420)
                start, end, km = trip

                def split_time(minutes):
                    return minutes // 60, minutes % 60

                hours, mins = split_time(135)
                print(f"{start} to {end}: {km} km, {hours}h {mins}m")
                '''),
                predict('''
                pair = (1, 2)
                try:
                    pair[0] = 5
                except TypeError:
                    print("tuples cannot change")
                ''', 'tuples cannot change', ['(5, 2)', '(1, 2)', '5'], 'Tuples are immutable; assigning to an item raises TypeError.'),
                choice('How do you write a tuple with one item?', '(5,)', ['(5)', '[5]', 'tuple 5'], 'The trailing comma makes it a tuple; (5) is just the number 5.'),
            ], minutes=9),
        lesson(
            'Dictionaries',
            ['Store key–value pairs', 'Read safely with get()', 'Add, change, and remove entries'],
            [
                'A **dictionary** maps keys to values: `ages = {"Ada": 36, "Lin": 29}`. Look a value up with its key: `ages["Ada"]`.',
                'A missing key raises `KeyError`. `ages.get("Sam")` returns `None` instead, and `ages.get("Sam", 0)` returns a default.',
                'Assigning to a key adds or replaces: `ages["Sam"] = 41`. `del ages["Lin"]` removes an entry, and `"Ada" in ages` checks for a key.',
            ],
            '''
            stock = {"apples": 12, "pears": 0}
            print(stock["apples"])
            print(stock.get("plums"), stock.get("plums", 0))
            stock["plums"] = 7
            stock["apples"] -= 2
            del stock["pears"]
            print(stock, "pears" in stock)
            ''',
            [
                code('Manage a phone book', [
                    step('Create `phones = {"Ada": "555-0101", "Lin": "555-0199"}`. Add `"Sam": "555-0123"` and change Lin’s number to `"555-0200"`.',
                         ("var('phones') == {'Ada': '555-0101', 'Lin': '555-0200', 'Sam': '555-0123'}", 'Use phones["Sam"] = ... and phones["Lin"] = ...')),
                    step('Store Max’s number in `max_number` with `get()`, using `"unknown"` when Max is missing.',
                         ("var('max_number') == 'unknown'", 'phones.get("Max", "unknown")'),
                         ("calls('get')", 'Use get() so a missing name does not crash.')),
                    step('Print the number of entries and `max_number`.',
                         ("'3 unknown' in lines", 'print(len(phones), max_number)')),
                ], '# Create the phones dictionary\n', '''
                phones = {"Ada": "555-0101", "Lin": "555-0199"}
                phones["Sam"] = "555-0123"
                phones["Lin"] = "555-0200"
                max_number = phones.get("Max", "unknown")
                print(len(phones), max_number)
                '''),
                predict('''
                d = {"a": 1}
                d["b"] = 2
                d["a"] = 3
                print(d)
                ''', "{'a': 3, 'b': 2}", ["{'a': 1, 'b': 2}", "{'b': 2, 'a': 3}", "{'a': 1, 'a': 3, 'b': 2}"],
                    'Keys are unique: assigning "a" again replaces its value. Dictionaries keep insertion order.'),
                choice('What happens with prices["tea"] when "tea" is not a key?', 'KeyError', ['It returns None', 'It returns 0', 'It adds "tea"'],
                       'Square brackets require the key to exist. Use get() when it may be missing.'),
            ], minutes=10),
        lesson(
            'Looping over dictionaries',
            ['Loop over keys, values, and items()', 'Count things with a dictionary', 'Group values under keys'],
            [
                '`for key in d:` loops over keys. `d.values()` gives values, and `d.items()` gives (key, value) pairs that you can unpack: `for name, score in scores.items():`.',
                'The **counting pattern**: `counts[word] = counts.get(word, 0) + 1` adds one to the count, starting from 0 for new words.',
                'The **grouping pattern** builds lists under keys: `groups.setdefault(key, []).append(item)`.',
            ],
            '''
            scores = {"Ada": 91, "Lin": 78, "Sam": 85}
            for name, score in scores.items():
                print(f"{name}: {score}")
            print(sum(scores.values()) / len(scores))

            counts = {}
            for word in "the cat and the hat".split():
                counts[word] = counts.get(word, 0) + 1
            print(counts)
            ''',
            [
                code('Count votes', [
                    step('`votes = ["tea", "coffee", "tea", "juice", "tea", "coffee"]`. Count each drink into a dictionary `tally` with the counting pattern.',
                         ("var('tally') == {'tea': 3, 'coffee': 2, 'juice': 1}", 'tally[drink] = tally.get(drink, 0) + 1 inside a for loop.')),
                    step('Loop over `tally.items()` and print each line as `tea: 3`.',
                         ("lines[:3] == ['tea: 3', 'coffee: 2', 'juice: 1']", 'for drink, count in tally.items(): print(f"{drink}: {count}")')),
                    step('Store the most popular drink in `winner` using `max(tally, key=tally.get)` and print `Winner: tea`.',
                         ("var('winner') == 'tea' and 'Winner: tea' in lines", 'max with key=tally.get compares the counts.')),
                ], 'votes = ["tea", "coffee", "tea", "juice", "tea", "coffee"]\n', '''
                votes = ["tea", "coffee", "tea", "juice", "tea", "coffee"]
                tally = {}
                for drink in votes:
                    tally[drink] = tally.get(drink, 0) + 1
                for drink, count in tally.items():
                    print(f"{drink}: {count}")
                winner = max(tally, key=tally.get)
                print(f"Winner: {winner}")
                '''),
                code('Group students by class', [
                    step('`students = [("Ada", "A"), ("Lin", "B"), ("Sam", "A"), ("Kai", "B"), ("Mo", "A")]`. Build `by_class` mapping each class to a list of names, in order.',
                         ("var('by_class') == {'A': ['Ada', 'Sam', 'Mo'], 'B': ['Lin', 'Kai']}", 'by_class.setdefault(group, []).append(name)')),
                    step('Print `by_class`.',
                         ("\"{'A': ['Ada', 'Sam', 'Mo'], 'B': ['Lin', 'Kai']}\" in lines", 'print(by_class)')),
                ], 'students = [("Ada", "A"), ("Lin", "B"), ("Sam", "A"), ("Kai", "B"), ("Mo", "A")]\n', '''
                students = [("Ada", "A"), ("Lin", "B"), ("Sam", "A"), ("Kai", "B"), ("Mo", "A")]
                by_class = {}
                for name, group in students:
                    by_class.setdefault(group, []).append(name)
                print(by_class)
                '''),
                predict('''
                d = {"x": 1, "y": 2}
                for k, v in d.items():
                    print(k * v)
                ''', 'x\nyy', ['1\n2', 'x1\ny2', "('x', 1)\n('y', 2)"], 'A string times a number repeats it: "x" * 1 and "y" * 2.'),
            ], minutes=11),
        lesson(
            'Sets',
            ['Keep only unique values', 'Test membership quickly', 'Combine sets with | & and -'],
            [
                'A **set** holds unique values with no order: `{"red", "green"}`. `set(items)` removes duplicates from a list. Create an empty set with `set()` — `{}` is an empty dictionary.',
                'Membership tests (`x in s`) are very fast in sets, even with millions of items.',
                'Set algebra: `a | b` (union, in either), `a & b` (intersection, in both), `a - b` (in a but not b). Sets have no order, so use `sorted()` when you print them.',
            ],
            '''
            tags = ["python", "web", "python", "data", "web"]
            unique = set(tags)
            print(sorted(unique), len(unique))
            mine = {"python", "sql"}
            yours = {"python", "rust"}
            print(sorted(mine | yours), sorted(mine & yours), sorted(mine - yours))
            ''',
            [
                code('Compare course enrolments', [
                    step('`monday = ["ada", "lin", "sam", "ada"]` and `tuesday = ["sam", "kai", "lin"]`. Make sets `mon` and `tue` from them.',
                         ("var('mon') == {'ada', 'lin', 'sam'} and var('tue') == {'sam', 'kai', 'lin'}", 'mon = set(monday)')),
                    step('Print the sorted names that came on both days, then the sorted names that came only on Monday.',
                         ("lines[:2] == [\"['lin', 'sam']\", \"['ada']\"]", 'print(sorted(mon & tue)) then print(sorted(mon - tue))')),
                    step('Print how many different people came in total.',
                         ("'4' in lines", 'len(mon | tue)')),
                ], 'monday = ["ada", "lin", "sam", "ada"]\ntuesday = ["sam", "kai", "lin"]\n', '''
                monday = ["ada", "lin", "sam", "ada"]
                tuesday = ["sam", "kai", "lin"]
                mon = set(monday)
                tue = set(tuesday)
                print(sorted(mon & tue))
                print(sorted(mon - tue))
                print(len(mon | tue))
                '''),
                choice('What does {} create?', 'An empty dictionary', ['An empty set', 'An empty list', 'A syntax error'], 'Use set() for an empty set.'),
                predict('print(len({3, 1, 3, 2, 1}), sorted({"b", "a"}))', "3 ['a', 'b']", ["5 ['a', 'b']", "3 ['b', 'a']", "3 {'a', 'b'}"], 'Duplicates disappear; sorted returns a list.'),
            ], minutes=9),
    ],
    [
        ('Which collection cannot be changed after creation?', 'tuple', ['list', 'dict', 'set'], 'Tuples are immutable.'),
        ('What does this code print?', '2 1', ['1 2', '(1, 2)', 'An error'], 'Tuple unpacking swaps the values.', 'a, b = 1, 2\na, b = b, a\nprint(a, b)'),
        ('What does d.get("x", 0) return when "x" is missing?', '0', ['None', 'KeyError', '"x"'], 'get returns the default you give it.'),
        ('What does this code print?', "{'a': 2}", ["{'a': 1}", "{'a': 1, 'a': 2}", 'An error'], 'Assigning to an existing key replaces its value.', 'd = {"a": 1}\nd["a"] = 2\nprint(d)'),
        ('What does this code print?', 'a 1\nb 2', ['a\nb', '1\n2', "('a', 1)\n('b', 2)"], 'items() gives pairs, unpacked into k and v.', 'for k, v in {"a": 1, "b": 2}.items():\n    print(k, v)'),
        ('What does this code print?', "{'a': 2, 'b': 1}", ["{'a': 1, 'b': 1}", "{'a': 2}", "['a', 'b', 'a']"], 'The counting pattern adds 1 per occurrence.', 'counts = {}\nfor ch in "aba":\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts)'),
        ('What does this code print?', '3', ['5', '2', '1'], 'A set keeps unique values: 1, 2, 3.', 'print(len(set([1, 2, 2, 3, 3])))'),
        ('What does this code print?', '[2]', ['[1, 2, 3]', '[1, 3]', '[]'], '& keeps values in both sets.', 'print(sorted({1, 2} & {2, 3}))'),
        ('Why are sets good for membership tests?', 'Checking x in a set is fast regardless of size', ['Sets keep items sorted', 'Sets allow duplicates', 'Sets are always smaller than lists'], 'Sets use hashing, like dictionary keys.'),
        ('What does max(d, key=d.get) return?', 'The key with the largest value', ['The largest value', 'The last key', 'The largest key alphabetically'], 'key=d.get compares keys by their values.'),
    ],
    [
        ('Tuple and unpacking', 'point = (3, 4)\nx, y = point\nprint(x, y)', 'Fixed records; unpack into names; swap with a, b = b, a.'),
        ('Dictionary', 'd = {"a": 1}\nd["b"] = 2\nprint(d["a"], d.get("z", 0), "b" in d)', 'Look up by key; get() for optional keys.'),
        ('Loop over a dictionary', 'd = {"a": 1, "b": 2}\nfor key, value in d.items():\n    print(key, value)', 'keys(), values(), items().'),
        ('Count and group', 'counts = {}\nfor w in "a b a".split():\n    counts[w] = counts.get(w, 0) + 1\ngroups = {}\ngroups.setdefault("x", []).append(1)\nprint(counts, groups)', 'get(key, 0) + 1 counts; setdefault(key, []) groups.'),
        ('Set', 'a, b = {1, 2}, {2, 3}\nprint(sorted(a | b), sorted(a & b), sorted(a - b))', 'Unique values; | union, & both, - difference.'),
    ],
)

ERRORS_FILES = chapter(
    'Errors and files',
    'Read error messages, handle failures with try/except, and read and write text, CSV, and JSON files.',
    [
        lesson(
            'Reading error messages',
            ['Read a traceback from the bottom up', 'Recognise the most common errors', 'Fix one error at a time'],
            [
                'When Python hits a problem it prints a **traceback**. Read it from the **bottom**: the last line names the error type and message, and the lines above show where it happened.',
                'Common errors: `SyntaxError` (code Python cannot read), `NameError` (unknown name — often a typo), `TypeError` (wrong type, like `"3" + 3`), `ValueError` (right type, bad value, like `int("abc")`), `IndexError` and `KeyError` (missing position or key), `ZeroDivisionError`.',
                'Errors are clues, not failures. Fix the first problem, run again, repeat.',
            ],
            '''
            for snippet in ['int("abc")', '[1, 2][5]', '{"a": 1}["b"]', '"3" + 3', 'undefined_name', '1 / 0']:
                try:
                    eval(snippet)
                except Exception as error:
                    print(f"{snippet:<16} -> {type(error).__name__}: {error}")
            ''',
            [
                fix('Debug a receipt', [
                    step('Fix the three errors so the program prints `Total for 3 items: 13.5`.',
                         ("'Total for 3 items: 13.5' in lines", 'Fix the errors from the top: a misspelled name, a missing conversion, and a wrong index.')),
                ], '''
                prices = ["4.5", "6.0", "3.0"]
                total = 0
                for price in prices:
                    totl += price
                print(f"Total for {len(prices)} items: {total}")
                print(prices[3])
                ''', '''
                prices = ["4.5", "6.0", "3.0"]
                total = 0
                for price in prices:
                    total += float(price)
                print(f"Total for {len(prices)} items: {total}")
                print(prices[2])
                ''', intro='Run it, read the last line of each error, fix that one problem, and run again.',
                    hint='NameError: totl is a typo. TypeError: convert the text with float(price). IndexError: the last index of a 3-item list is 2.'),
                choice('Which error does int("12a") raise?', 'ValueError', ['TypeError', 'SyntaxError', 'NameError'], 'The type (a string) is allowed, but this value cannot be converted.'),
                choice('Where should you start reading a traceback?', 'The last line, which names the error', ['The first line', 'The middle', 'Only the line numbers'], 'The bottom line says what went wrong; the lines above say where.'),
            ], minutes=9),
        lesson(
            'Handling errors with try and except',
            ['Catch an expected error with try/except', 'Catch specific error types', 'Use else and finally'],
            [
                'Put code that might fail inside `try:`, and the recovery inside `except SomeError:`. If the error happens, Python jumps to the matching except block instead of crashing.',
                'Catch the **specific** errors you expect (`ValueError`, `KeyError`) — a bare `except:` also hides real bugs. `except ValueError as error:` gives you the error object.',
                '`else` runs when no error happened; `finally` always runs, which suits clean-up work.',
            ],
            '''
            for text in ["42", "forty-two", "7"]:
                try:
                    number = int(text)
                except ValueError:
                    print(f"{text!r} is not a number")
                else:
                    print(f"{text!r} doubled is {number * 2}")
            ''',
            [
                code('Parse ages safely', [
                    step('`raw = ["34", "abc", "-5", "27", ""]`. Loop through the list and convert each value with `int()` inside `try`; skip values that raise `ValueError`.',
                         ("uses('Try') and has(r'except\\s+ValueError')", 'Use try: ... except ValueError: ...')),
                    step('Also skip negative numbers, and collect the valid ages in a list `ages`.',
                         ("var('ages') == [34, 27]", 'After converting, only append when age >= 0.')),
                    step('Print `ages` and how many values were rejected: `[34, 27] rejected: 3`.',
                         ("'[34, 27] rejected: 3' in lines", 'Count the rejections, or use len(raw) - len(ages).')),
                ], 'raw = ["34", "abc", "-5", "27", ""]\n', '''
                raw = ["34", "abc", "-5", "27", ""]
                ages = []
                for value in raw:
                    try:
                        age = int(value)
                    except ValueError:
                        continue
                    if age >= 0:
                        ages.append(age)
                print(ages, "rejected:", len(raw) - len(ages))
                '''),
                predict('''
                try:
                    print("start")
                    x = 1 / 0
                    print("after")
                except ZeroDivisionError:
                    print("caught")
                finally:
                    print("done")
                ''', 'start\ncaught\ndone', ['start\nafter\ndone', 'caught\ndone', 'start\ncaught'],
                    'The division fails, so "after" never prints. finally always runs.'),
                choice('Why avoid a bare except: clause?', 'It also hides unexpected bugs such as typos', ['It is slower', 'It cannot catch ValueError', 'It is a syntax error'],
                       'Catch the errors you expect and let real bugs surface.'),
            ], minutes=10),
        lesson(
            'Reading and writing files',
            ['Write and read text files', 'Use with so files close automatically', 'Process a file line by line'],
            [
                '`open(path, "w")` opens a file for writing (replacing it), `"a"` appends, and `"r"` (the default) reads. Always pass `encoding="utf-8"` for text.',
                'Use a `with` block: the file closes automatically when the block ends, even if an error occurs.',
                '`file.read()` returns the whole text; looping `for line in file:` reads one line at a time. Each line ends with `"\\n"`, so call `.strip()`.',
            ],
            '''
            with open("notes.txt", "w", encoding="utf-8") as file:
                file.write("first line\\n")
                file.write("second line\\n")

            with open("notes.txt", encoding="utf-8") as file:
                for number, line in enumerate(file, start=1):
                    print(number, line.strip())
            ''',
            [
                code('Keep a to-do file', [
                    step('Write the three tasks in `tasks` to `todo.txt`, one per line, using `with open(..., "w")`.',
                         ("uses('With') and calls('open')", 'with open("todo.txt", "w", encoding="utf-8") as file:'),
                         ("open('todo.txt', encoding='utf-8').read().splitlines()[:3] == ['buy milk', 'call Ada', 'write report']", 'Write each task followed by "\\n".')),
                    step('Append one more task, `"water plants"`, using mode `"a"`.',
                         ("open('todo.txt', encoding='utf-8').read().splitlines()[-1] == 'water plants'", 'Open the file again with "a" and write "water plants\\n".')),
                    step('Read the file back and print each task numbered, like `1. buy milk`.',
                         ("lines == ['1. buy milk', '2. call Ada', '3. write report', '4. water plants']", 'Loop with enumerate(file, start=1) and strip each line.')),
                ], 'tasks = ["buy milk", "call Ada", "write report"]\n', '''
                tasks = ["buy milk", "call Ada", "write report"]
                with open("todo.txt", "w", encoding="utf-8") as file:
                    for task in tasks:
                        file.write(task + "\\n")
                with open("todo.txt", "a", encoding="utf-8") as file:
                    file.write("water plants\\n")
                with open("todo.txt", encoding="utf-8") as file:
                    for number, line in enumerate(file, start=1):
                        print(f"{number}. {line.strip()}")
                '''),
                choice('Which mode adds to the end of an existing file?', '"a"', ['"w"', '"r"', '"x"'], '"w" replaces the file; "a" appends.'),
                order('Arrange the lines to count the lines in a file.', '''
                with open("data.txt", "w", encoding="utf-8") as f:
                    f.write("a\\nb\\nc\\n")
                with open("data.txt", encoding="utf-8") as f:
                    count = len(f.readlines())
                print(count)
                ''', 'Write the file first, then read it, then print the result after the with block.'),
            ], minutes=10),
        lesson(
            'Working with CSV and JSON',
            ['Read and write CSV rows with the csv module', 'Save and load data with JSON', 'Choose the right format'],
            [
                '**CSV** stores tables as text. `csv.DictReader` turns each row into a dictionary keyed by the header; `csv.writer` writes rows. Open CSV files with `newline=""`.',
                'Every CSV value is text — convert numbers with `int()` or `float()`.',
                '**JSON** stores nested data (dictionaries, lists, strings, numbers, booleans). `json.dumps(data)` converts to a JSON string and `json.loads(text)` back; `json.dump` and `json.load` work with files.',
            ],
            '''
            import csv
            import json

            with open("scores.csv", "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["name", "score"])
                writer.writerows([["Ada", 91], ["Lin", 78]])

            with open("scores.csv", newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            print(rows)

            text = json.dumps({"rows": len(rows), "names": [row["name"] for row in rows]})
            print(text)
            print(json.loads(text)["names"])
            ''',
            [
                code('Summarise a sales file', [
                    step('The starter writes `sales.csv`. Read it with `csv.DictReader` and add up the `amount` column (as floats) into `total`.',
                         ("isclose(var('total', 0), 371.5)", 'Convert each amount with float(row["amount"]).'),
                         ("calls('DictReader')", 'Use csv.DictReader so each row is a dictionary.')),
                    step('Build `by_region`, a dictionary of the total per region.',
                         ("var('by_region') == {'north': 220.5, 'south': 151.0}", 'Use by_region[region] = by_region.get(region, 0) + amount.')),
                    step('Save `{"total": total, "by_region": by_region}` to `summary.json` with `json.dump`, then load it back and print it.',
                         ("__import__('json').load(open('summary.json')) == {'total': 371.5, 'by_region': {'north': 220.5, 'south': 151.0}}", 'with open("summary.json", "w") as f: json.dump(summary, f)'),
                         ("\"{'total': 371.5, 'by_region': {'north': 220.5, 'south': 151.0}}\" in lines", 'Load it with json.load and print the result.')),
                ], '''
                import csv
                import json

                with open("sales.csv", "w", newline="", encoding="utf-8") as file:
                    file.write("region,amount\\nnorth,120.5\\nsouth,99\\nnorth,100\\nsouth,52\\n")
                ''', '''
                import csv
                import json

                with open("sales.csv", "w", newline="", encoding="utf-8") as file:
                    file.write("region,amount\\nnorth,120.5\\nsouth,99\\nnorth,100\\nsouth,52\\n")

                total = 0
                by_region = {}
                with open("sales.csv", newline="", encoding="utf-8") as file:
                    for row in csv.DictReader(file):
                        amount = float(row["amount"])
                        total += amount
                        by_region[row["region"]] = by_region.get(row["region"], 0) + amount

                with open("summary.json", "w", encoding="utf-8") as file:
                    json.dump({"total": total, "by_region": by_region}, file)
                with open("summary.json", encoding="utf-8") as file:
                    print(json.load(file))
                '''),
                predict('''
                import json
                data = json.loads('{"ok": true, "items": [1, 2], "note": null}')
                print(data["ok"], data["items"], data["note"])
                ''', 'True [1, 2] None', ['true [1, 2] null', "True ['1', '2'] None", 'ok items note'],
                    'JSON true and null become Python True and None.'),
                choice('What type is every value read by csv.DictReader?', 'str', ['int', 'Whatever the data looks like', 'float'], 'CSV is text; convert numbers yourself.'),
            ], minutes=12),
    ],
    [
        ('Which error does [1, 2][2] raise?', 'IndexError', ['KeyError', 'ValueError', 'TypeError'], 'Index 2 is past the end of a two-item list.'),
        ('Which error does "a" + 1 raise?', 'TypeError', ['ValueError', 'NameError', 'SyntaxError'], 'A string and an int cannot be added.'),
        ('What does this code print?', 'bad', ['0', 'ValueError', 'bad\n0'], 'int("x") raises ValueError, caught by except.', 'try:\n    print(int("x"))\nexcept ValueError:\n    print("bad")'),
        ('When does the else block of a try statement run?', 'When the try block raised no exception', ['Always', 'Only after an exception', 'Never'], 'Put success-only code there.'),
        ('What does this code print?', 'a\nc', ['a\nb\nc', 'a', 'c'], 'The error skips "b"; finally always runs.', 'try:\n    print("a")\n    1 / 0\n    print("b")\nexcept ZeroDivisionError:\n    pass\nfinally:\n    print("c")'),
        ('Why use with open(...) as f?', 'The file closes automatically, even after an error', ['It reads faster', 'It creates a backup', 'It is required for reading'], 'The with block handles clean-up.'),
        ('Which mode replaces a file’s contents?', '"w"', ['"a"', '"r"', '"+"'], 'w creates or truncates the file.'),
        ('What does this code print?', "['x', 'y']", ['x\ny', "['x\\n', 'y\\n']", 'xy'], 'splitlines removes the newline characters.', 'with open("t.txt", "w") as f:\n    f.write("x\\ny\\n")\nwith open("t.txt") as f:\n    print(f.read().splitlines())'),
        ('What does json.loads("[1, true]") return?', '[1, True]', ['"[1, true]"', '[1, "true"]', '(1, True)'], 'JSON arrays become lists; true becomes True.'),
        ('Why pass newline="" when opening a CSV file?', 'So the csv module controls line endings correctly', ['To remove blank values', 'To read faster', 'It is required for JSON'], 'Otherwise extra blank rows can appear on some systems.'),
    ],
    [
        ('Read a traceback', 'try:\n    int("abc")\nexcept ValueError as error:\n    print(type(error).__name__, error)', 'The last line names the error type and message.'),
        ('try / except / else / finally', 'try:\n    n = int("5")\nexcept ValueError:\n    print("bad")\nelse:\n    print(n)\nfinally:\n    print("done")', 'Catch specific errors; else on success; finally always.'),
        ('Text files', 'with open("f.txt", "w", encoding="utf-8") as f:\n    f.write("hi\\n")\nwith open("f.txt", encoding="utf-8") as f:\n    print([line.strip() for line in f])', 'w write, a append, r read; use with.'),
        ('CSV', 'import csv, io\nfor row in csv.DictReader(io.StringIO("a,b\\n1,2\\n")):\n    print(row)', 'DictReader rows are dictionaries of strings.'),
        ('JSON', 'import json\ntext = json.dumps({"x": [1, 2]})\nprint(text, json.loads(text)["x"])', 'dumps/loads for strings; dump/load for files.'),
    ],
)

PROJECT = project(
    'Project: Gradebook report',
    ['Combine loops, functions, dictionaries, and files', 'Validate messy input', 'Produce a clean, formatted report'],
    [
        'Time to use everything from Python Fundamentals. A teacher exported grades as CSV text, but the data is messy: extra spaces, inconsistent capital letters, and some invalid scores.',
        'You will build the report in small, tested functions — the way professional programs are written — and finish with a formatted table and a JSON summary.',
        'Work through the steps in order. Each step is checked separately, so you always know what is working.',
    ],
    '''
    import csv
    import io

    data = """name,subject,score
    ada , Math, 91
    Lin,math,78
    """
    for row in csv.DictReader(io.StringIO(data)):
        print({key: value.strip() for key, value in row.items()})
    ''',
    [
        code('Build the gradebook', [
            step('Define `clean_row(row)` that takes a CSV row dictionary and returns a tuple `(name, subject, score)`: name stripped and title-cased, subject stripped and lower-case, score converted to `int`.',
                 ("call('clean_row', {'name': ' ada ', 'subject': ' Math', 'score': ' 91'}) == ('Ada', 'math', 91)", 'Strip every value; title() the name, lower() the subject, int() the score.')),
            step('Define `load(text)` that reads the CSV text with `csv.DictReader(io.StringIO(text))`, cleans each row, and skips rows whose score is not a number or not between 0 and 100. Return the list of clean tuples.',
                 ("len(call('load', var('DATA'))) == 5", 'Wrap clean_row in try/except ValueError and check 0 <= score <= 100.'),
                 ("call('load', var('DATA'))[0] == ('Ada', 'math', 91)", 'The first valid row is Ada’s math score.')),
            step('Define `averages(rows)` returning a dictionary of each student’s average score, rounded to 1 decimal.',
                 ("call('averages', call('load', var('DATA'))) == {'Ada': 88.0, 'Lin': 75.5, 'Sam': 64.0}", 'Group scores per name, then divide each sum by its count.')),
            step('Define `letter(average)` returning `"A"` for 85+, `"B"` for 70+, `"C"` for 60+, else `"F"`.',
                 ("[call('letter', n) for n in (85, 84.9, 70, 60, 59.9)] == ['A', 'B', 'B', 'C', 'F']", 'Use if / elif / else from the highest threshold down.')),
            step('Print a report: one line per student in alphabetical order, formatted like `Ada        88.0  A` (name left-aligned in 10, average right-aligned in 6 with 1 decimal, two spaces, letter).',
                 ("lines[:3] == ['Ada         88.0  A', 'Lin         75.5  B', 'Sam         64.0  C']", 'f"{name:<10}{avg:>6.1f}  {letter(avg)}" inside a loop over sorted(names).')),
            step('Finally save `{"students": len(avgs), "class_average": ...}` to `report.json`, where the class average is the mean of the student averages rounded to 1 decimal, and print `Saved report for 3 students`.',
                 ("__import__('json').load(open('report.json')) == {'students': 3, 'class_average': 75.8}", 'class_average = round(sum(avgs.values()) / len(avgs), 1), then json.dump.'),
                 ("lines[-1] == 'Saved report for 3 students'", 'Print the confirmation last.')),
        ], '''
        import csv
        import io
        import json

        DATA = """name,subject,score
        ada , Math, 91
        Lin,math,78
        sam,MATH,abc
        Sam,science,64
        ada,science,85
        lin, Science ,73
        kai,math,105
        sam,art,
        """

        # 1. clean_row(row)
        # 2. load(text)
        # 3. averages(rows)
        # 4. letter(average)
        # 5. print the report
        # 6. save report.json
        ''', '''
        import csv
        import io
        import json

        DATA = """name,subject,score
        ada , Math, 91
        Lin,math,78
        sam,MATH,abc
        Sam,science,64
        ada,science,85
        lin, Science ,73
        kai,math,105
        sam,art,
        """

        def clean_row(row):
            return row["name"].strip().title(), row["subject"].strip().lower(), int(row["score"].strip())

        def load(text):
            rows = []
            for row in csv.DictReader(io.StringIO(text)):
                try:
                    name, subject, score = clean_row(row)
                except (ValueError, AttributeError):
                    continue
                if 0 <= score <= 100:
                    rows.append((name, subject, score))
            return rows

        def averages(rows):
            scores = {}
            for name, _, score in rows:
                scores.setdefault(name, []).append(score)
            return {name: round(sum(values) / len(values), 1) for name, values in scores.items()}

        def letter(average):
            if average >= 85:
                return "A"
            elif average >= 70:
                return "B"
            elif average >= 60:
                return "C"
            return "F"

        avgs = averages(load(DATA))
        for name in sorted(avgs):
            print(f"{name:<10}{avgs[name]:>6.1f}  {letter(avgs[name])}")

        with open("report.json", "w", encoding="utf-8") as file:
            json.dump({"students": len(avgs), "class_average": round(sum(avgs.values()) / len(avgs), 1)}, file)
        print(f"Saved report for {len(avgs)} students")
        ''', intro='The starter gives you the raw data. Write each function, run your code often, and check when a step is ready.',
            hint='Build and test one function at a time. print(load(DATA)) is a quick way to see what you have so far.'),
    ])

CHAPTERS = [LOOPS, FUNCTIONS, COLLECTIONS, ERRORS_FILES]
