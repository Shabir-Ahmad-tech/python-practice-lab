"""Python Fundamentals, chapters 1–4: first programs, strings, decisions, lists.
Order follows the official tutorial (docs.python.org/3/tutorial, sections 3–4)."""

from dsl import C, blanks, chapter, choice, code, fix, lesson, order, predict, step

FIRST_STEPS = chapter(
    'Hello, Python',
    'Write and run your first programs: printing, arithmetic, variables, and formatted text.',
    [
        lesson(
            'Your first program',
            ['Run Python code and read its output', 'Print text and numbers with print()', 'Explain comments to yourself and others'],
            [
                'A Python program is a list of instructions that run from top to bottom. `print()` shows a value in the output panel.',
                'Text goes inside quotation marks and is called a **string**: `"Hello"`. Numbers are written without quotes: `42`. With quotes, `"42"` is text that only looks like a number.',
                'A line that starts with `#` is a **comment**. Python skips it, so you can leave notes for people who read your code.',
            ],
            '''
            # This line is a comment. Python ignores it.
            print("Hello, Python!")
            print(7)
            print("7 + 3 =", 7 + 3)
            ''',
            [
                code('Say hello to the world', [
                    step('Print the text `Hello, world!` exactly, with the comma and the exclamation mark.',
                         ("'Hello, world!' in lines", 'Print exactly Hello, world! — a capital H, a comma, and an exclamation mark, inside quotes.')),
                    step('On the next line, print the number `2026` without quotation marks.',
                         ("'2026' in lines", 'Add a second print() that shows 2026.'),
                         (r"has(r'print\(\s*2026\s*\)')", 'Write the number without quotes: print(2026).')),
                ], '# Write your first lines of code below\n', '''
                print("Hello, world!")
                print(2026)
                ''', hint='Each print() call shows one line. Text needs quotes; numbers do not.'),
                predict('''
                print("3 + 4")
                print(3 + 4)
                ''', '3 + 4\n7', ['7\n7', '3 + 4\n3 + 4', '7\n3 + 4'],
                    'Inside quotes, 3 + 4 is just text. Without quotes, Python calculates it first and prints 7.'),
                fix('Fix the launch countdown', [
                    step('Make the program print `Ready`, `Set`, and `Go!` on three lines.',
                         ("lines == ['Ready', 'Set', 'Go!']", 'Look for a capital letter in a function name and for a missing closing quote.')),
                ], '''
                Print("Ready")
                print("Set)
                print("Go!")
                ''', '''
                print("Ready")
                print("Set")
                print("Go!")
                ''', intro='This program has two mistakes. Python stops at the first one, so fix them one at a time.',
                    hint='Python is case-sensitive: print works, Print does not. Every string needs a quote at both ends.'),
            ], minutes=8),
        lesson(
            'Numbers and arithmetic',
            ['Use + - * / and **', 'Choose between / and //', 'Use % to find a remainder'],
            [
                'Python is a calculator: `+`, `-`, `*` multiply and `**` raises to a power. Use parentheses to control the order: `(2 + 3) * 4` is 20, while `2 + 3 * 4` is 14.',
                '`/` always gives a **float** (a number with a decimal point): `7 / 2` is `3.5`. `//` divides and drops the remainder: `7 // 2` is `3`. `%` gives just the remainder: `7 % 2` is `1`.',
                'Whole numbers are **int** values. `round(3.14159, 2)` rounds to two decimal places.',
            ],
            '''
            print(2 + 3 * 4)
            print((2 + 3) * 4)
            print(7 / 2, 7 // 2, 7 % 2)
            print(2 ** 10)
            print(round(3.14159, 2))
            ''',
            [
                code('Split the pizza bill', [
                    step('A pizza costs 18 and 4 friends share it. Print the cost per person using `/`.',
                         ("'4.5' in lines", 'Divide 18 by 4 with / and print the result.')),
                    step('There are 30 slices of pizza for 4 people. Print how many whole slices each person gets using `//`.',
                         ("'7' in lines", 'Use 30 // 4 for whole slices.')),
                    step('Print how many slices are left over using `%`.',
                         ("'2' in lines", 'The remainder of 30 divided by 4 comes from 30 % 4.'),
                         (r"has(r'%')", 'Use the % operator for the leftover slices.')),
                ], '# Use print() with /, //, and %\n', '''
                print(18 / 4)
                print(30 // 4)
                print(30 % 4)
                '''),
                predict('print(10 - 2 * 3, (10 - 2) * 3)', '4 24', ['24 24', '4 4', '24 4'],
                        'Multiplication happens before subtraction unless parentheses group the subtraction first.'),
                choice('Which expression gives 1, the remainder of 10 divided by 3?', '10 % 3', ['10 / 3', '10 // 3', '10 ** 3'],
                       '% returns what is left after dividing: 10 = 3 * 3 + 1.'),
            ], minutes=8),
        lesson(
            'Variables',
            ['Store values in variables', 'Update a variable with += and -=', 'Pick clear variable names'],
            [
                'A **variable** is a name that refers to a value: `price = 12`. Afterwards you can use `price` anywhere you would write 12.',
                'You can reassign a variable at any time. `score = score + 5` reads the old value, adds 5, and stores the new value. The shortcut is `score += 5`.',
                'Names use letters, digits, and underscores, and cannot start with a digit. Prefer descriptive names in lowercase with underscores, such as `total_price`.',
            ],
            '''
            price = 12
            quantity = 3
            total_price = price * quantity
            print(total_price)

            total_price -= 6
            print(total_price)
            ''',
            [
                code('Track a game score', [
                    step('Create a variable `score` with the value `0`.',
                         ("'score' in ns", 'Create a variable named score.')),
                    step('Add 10 to `score` with `+=`, then add 25 more.',
                         ("var('score') == 35", 'After both additions, score should be 35.'),
                         (r"count(r'score\s*\+=') >= 2", 'Use score += ... for each addition.')),
                    step('Print `score`.',
                         ("'35' in lines", 'Print the variable, without quotes: print(score).')),
                ], '# Keep score in a variable\n', '''
                score = 0
                score += 10
                score += 25
                print(score)
                '''),
                predict('''
                count = 4
                count = count * 2
                count -= 3
                print(count)
                ''', '5', ['4', '8', '-3'], 'count becomes 8, then 8 - 3 is 5.'),
                choice('Which variable name is valid in Python?', 'total_2', ['2total', 'total-2', 'total 2'],
                       'Names may contain letters, digits, and underscores, but cannot start with a digit or contain - or spaces.'),
            ], minutes=8),
        lesson(
            'Text with values: f-strings',
            ['Join strings with +', 'Convert numbers with str() and int()', 'Build messages with f-strings'],
            [
                '`+` joins two strings: `"snow" + "ball"` is `"snowball"`. You cannot add a string and a number directly; convert first with `str(42)`. `int("42")` and `float("4.5")` convert text into numbers.',
                'An **f-string** is easier: put `f` before the quotes and write values inside braces. `f"Total: {total}"` puts the value of `total` into the text.',
                'You can write any expression in the braces: `f"{price * 2}"`.',
            ],
            '''
            name = "Ada"
            age = 36
            print("Hello, " + name)
            print("Age: " + str(age))
            print(f"{name} is {age} years old.")
            print(f"Next year {name} will be {age + 1}.")
            ''',
            [
                code('Write a product label', [
                    step('Create `product = "Desk lamp"` and `price = 24`.',
                         ("var('product') == 'Desk lamp' and var('price') == 24", 'Create both variables with these exact values.')),
                    step('Print `Desk lamp costs 24 dollars.` using an f-string with both variables.',
                         ("'Desk lamp costs 24 dollars.' in lines", 'Check the wording, spaces, and full stop.'),
                         (r"has(r'f[\"\']')", 'Use an f-string: f"... {product} ..."')),
                    step('Print the price of two lamps the same way: `Two cost 48 dollars.`',
                         ("'Two cost 48 dollars.' in lines", 'Inside the braces you can calculate: {price * 2}.')),
                ], '# Make the label with f-strings\n', '''
                product = "Desk lamp"
                price = 24
                print(f"{product} costs {price} dollars.")
                print(f"Two cost {price * 2} dollars.")
                '''),
                fix('Fix the age message', [
                    step('Make the program print `In 5 years you will be 35.`',
                         ("'In 5 years you will be 35.' in lines", 'Text and numbers cannot be added with +. Convert age, or use an f-string.')),
                ], '''
                age = "30"
                print("In 5 years you will be " + age + 5 + ".")
                ''', '''
                age = "30"
                print(f"In 5 years you will be {int(age) + 5}.")
                ''', intro='age was read as text, so the program crashes with a TypeError.',
                    hint='int(age) turns "30" into the number 30. Then an f-string can show int(age) + 5.'),
                predict('''
                item = "tea"
                cups = 3
                print(f"{cups} cups of {item}" + "!")
                ''', '3 cups of tea!', ['{cups} cups of {item}!', 'cups cups of item!', '3 cups of tea'],
                    'The f prefix fills in each brace, then + adds the exclamation mark.'),
            ], minutes=10),
    ],
    [
        ('Which line prints the text Hi?', 'print("Hi")', ['print(Hi)', 'Print("Hi")', 'print "Hi"'], 'Text needs quotes, and print is lower case with parentheses.'),
        ('What does a line starting with # do?', 'Nothing; it is a comment for readers', ['Prints a heading', 'Stops the program', 'Creates a variable'], 'Python ignores comments.'),
        ('What is the value of 7 // 2?', '3', ['3.5', '1', '4'], '// divides and drops the remainder.'),
        ('What does this code print?', '7.5', ['7', '8', '7.0'], '/ always produces a float.', 'print(15 / 2)'),
        ('What does this code print?', '11', ['5', '12', '10'], 'x is 5, then 5 + 6 is 11.', 'x = 5\nx += 6\nprint(x)'),
        ('Which expression is 9?', '3 ** 2', ['3 * 2', '3 ^ 2', '3 // 2'], '** raises to a power.'),
        ('What does this code print?', 'Total: 12', ['Total: {total}', 'Total: total', 'f"Total: 12"'], 'An f-string fills each brace with its value.', 'total = 12\nprint(f"Total: {total}")'),
        ('Why does "Age: " + 30 fail?', 'A string and an int cannot be joined with +', ['Ages must be floats', 'The colon is not allowed', 'print is missing'], 'Convert with str(30) or use an f-string.'),
        ('What does this code print?', '2', ['0', '6', '1'], '20 % 6 is the remainder of 20 divided by 6: 20 = 3 * 6 + 2.', 'print(20 % 6)'),
        ('What does this code print?', '15', ['510', '5 10', 'TypeError'], 'int() converts the text to a number before adding.', 'print(int("5") + 10)'),
    ],
    [
        ('Print', 'print("Hello")\nprint(3, "apples")', 'print() shows values; several values are separated by spaces.'),
        ('Arithmetic', 'print(7 / 2, 7 // 2, 7 % 2, 2 ** 3)', '/ float division, // whole division, % remainder, ** power.'),
        ('Variables', 'score = 10\nscore += 5\nprint(score)', 'Assign with =; update with += -= *= /=.'),
        ('Conversions', 'print(int("4") + 1, str(4) + "!", float("2.5"))', 'int(), float(), and str() convert between types.'),
        ('f-strings', 'name = "Ada"\nprint(f"Hi {name}, 2 + 2 = {2 + 2}")', 'Put f before the quotes and values in braces.'),
    ],
)

STRINGS = chapter(
    'Strings',
    'Read, slice, search, clean, and format text — the data you will handle most often.',
    [
        lesson(
            'Indexing and slicing',
            ['Read one character with an index', 'Count from the end with negative indexes', 'Cut out part of a string with a slice'],
            [
                'Each character in a string has a position called an **index**, starting at 0. In `word = "python"`, `word[0]` is `"p"` and `word[5]` is `"n"`. `len(word)` is 6.',
                'Negative indexes count from the end: `word[-1]` is the last character.',
                'A **slice** `word[start:stop]` takes characters from `start` up to, but not including, `stop`. Leave out a side to go to the edge: `word[:2]` is `"py"`, `word[2:]` is `"thon"`. `word[::-1]` reverses the string.',
            ],
            '''
            word = "python"
            print(word[0], word[-1], len(word))
            print(word[0:2], word[2:], word[:-1])
            print(word[::-1])
            ''',
            [
                code('Decode a product code', [
                    step('`code = "UK-2026-0042"`. Store the first two characters in `country` with a slice.',
                         ("var('country') == 'UK'", 'country should be "UK": use code[:2].')),
                    step('Store the four-digit year in `year` with a slice (characters 3 to 6).',
                         ("var('year') == '2026'", 'The year starts at index 3 and stops before index 7: code[3:7].')),
                    step('Store the last four characters in `number` using a negative index, then print all three on one line.',
                         ("var('number') == '0042'", 'code[-4:] takes the last four characters.'),
                         ("'UK 2026 0042' in lines", 'Print them with print(country, year, number).')),
                ], 'code = "UK-2026-0042"\n', '''
                code = "UK-2026-0042"
                country = code[:2]
                year = code[3:7]
                number = code[-4:]
                print(country, year, number)
                '''),
                predict('''
                text = "Hello, world"
                print(text[7:], text[-5:-2])
                ''', 'world wor', ['world worl', ' world wor', 'world orl'], 'Index 7 is w. The slice -5:-2 stops before the third-last character.'),
                choice('What is "banana"[1:4]?', '"ana"', ['"ban"', '"anan"', '"nan"'], 'Indexes 1, 2, and 3 are a, n, a. The stop index 4 is not included.'),
            ], minutes=9),
        lesson(
            'String methods',
            ['Change case and remove spaces', 'Replace text', 'Split text into a list and join it back'],
            [
                'A **method** is a function that belongs to a value; call it with a dot: `name.upper()`. Strings never change in place — methods return a new string.',
                'Common methods: `.lower()`, `.upper()`, `.title()`, `.strip()` (remove spaces at both ends), and `.replace(old, new)`.',
                '`.split()` breaks text into a list of words; `.split(",")` splits at commas. `", ".join(words)` glues a list of strings back together with a separator.',
            ],
            '''
            raw = "   ada LOVELACE  "
            clean = raw.strip().title()
            print(clean)
            print(clean.replace("Ada", "Augusta Ada"))
            words = "red,green,blue".split(",")
            print(words)
            print(" / ".join(words))
            ''',
            [
                code('Clean up a sign-up form', [
                    step('`email = "  Ada.Lovelace@Example.COM "`. Store a cleaned version in `clean_email`: no surrounding spaces, all lower case.',
                         ("var('clean_email') == 'ada.lovelace@example.com'", 'Chain the methods: email.strip().lower().')),
                    step('Split `clean_email` at `"@"` and store the part before it in `user`.',
                         ("var('user') == 'ada.lovelace'", 'clean_email.split("@") gives a list of two parts; take item [0].')),
                    step('Print `user` with the dot replaced by a space, in title case: `Ada Lovelace`.',
                         ("'Ada Lovelace' in lines", 'Use user.replace(".", " ").title().')),
                ], 'email = "  Ada.Lovelace@Example.COM "\n', '''
                email = "  Ada.Lovelace@Example.COM "
                clean_email = email.strip().lower()
                user = clean_email.split("@")[0]
                print(user.replace(".", " ").title())
                '''),
                blanks('Build a hashtag', [
                    step('Fill in the blanks so the program prints `#learn-python-today`.',
                         ("'#learn-python-today' in lines", 'Split the phrase into words, then join them with "-".')),
                ], '''
                phrase = "Learn Python Today"
                words = phrase.lower().____()
                print("#" + "-".____(words))
                ''', '''
                phrase = "Learn Python Today"
                words = phrase.lower().split()
                print("#" + "-".join(words))
                ''', hint='The first blank breaks text into words. The second blank glues a list back together.'),
                predict('''
                s = "Data"
                s.upper()
                print(s)
                ''', 'Data', ['DATA', 'data', 'None'], 'upper() returns a new string; s still refers to the original. Write s = s.upper() to keep it.'),
            ], minutes=10),
        lesson(
            'Searching text',
            ['Test for a substring with in', 'Find positions and count matches', 'Check how text starts and ends'],
            [
                '`"cat" in "concatenate"` is `True`. Membership tests with `in` work on strings, lists, and more.',
                '`.find(text)` returns the index of the first match, or `-1` if it is missing. `.count(text)` counts non-overlapping matches.',
                '`.startswith()` and `.endswith()` check the edges, which is handy for file names and URLs. Methods such as `.isdigit()` test what kind of characters a string contains.',
            ],
            '''
            filename = "report_2026.csv"
            print("2026" in filename)
            print(filename.find("_"), filename.find("xlsx"))
            print(filename.endswith(".csv"), filename.startswith("rep"))
            print("mississippi".count("ss"))
            print("2026".isdigit(), "20a6".isdigit())
            ''',
            [
                code('Inspect a URL', [
                    step('`url = "https://docs.python.org/3/tutorial/"`. Store whether it starts with `"https://"` in `secure`.',
                         ("var('secure') is True", 'Use url.startswith("https://").')),
                    step('Store how many `/` characters the URL contains in `slashes`.',
                         ("var('slashes') == 5", 'url.count("/") counts every slash.')),
                    step('Print `secure`, `slashes`, and whether `"python"` is in the URL, on one line.',
                         ("'True 5 True' in lines", 'print(secure, slashes, "python" in url)')),
                ], 'url = "https://docs.python.org/3/tutorial/"\n', '''
                url = "https://docs.python.org/3/tutorial/"
                secure = url.startswith("https://")
                slashes = url.count("/")
                print(secure, slashes, "python" in url)
                '''),
                predict('print("hello".find("l"), "hello".find("z"))', '2 -1', ['3 -1', '2 0', '2 None'],
                        'find returns the first index of l, which is 2, and -1 when the text is missing.'),
                choice('Which expression checks that a file name is a PNG image?', 'name.endswith(".png")', ['name.find(".png")', 'name == "png"', 'name.startswith(".png")'],
                       'endswith returns True or False. find returns a number, and 0 would wrongly look false.'),
            ], minutes=8),
        lesson(
            'Formatting output',
            ['Round numbers inside f-strings', 'Align text in columns', 'Add thousands separators and percentages'],
            [
                'After a value in an f-string, a colon starts a **format spec**. `f"{3.14159:.2f}"` shows `3.14` — two digits after the decimal point.',
                '`:,` adds thousands separators (`1,250,000`), and `:.1%` shows a fraction as a percentage (`0.256` → `25.6%`).',
                'Widths align output in columns: `:<10` left-aligns in 10 characters, `:>8` right-aligns in 8, and `:^7` centres.',
            ],
            '''
            price = 1249.5
            print(f"{price:.2f}")
            print(f"{1250000:,}")
            print(f"{0.256:.1%}")
            print(f"[{'tea':<8}][{'tea':>8}][{'tea':^7}]")
            ''',
            [
                code('Print a receipt', [
                    step('`item = "Notebook"` and `cost = 4.5`. Print the item left-aligned in 10 characters followed by the cost right-aligned in 8 characters with 2 decimals: `Notebook      4.50`.',
                         ("'Notebook      4.50' in lines", 'Use f"{item:<10}{cost:>8.2f}".')),
                    step('`total = 1234.5`. Print `Total: 1,234.50` with a thousands separator and 2 decimals.',
                         ("'Total: 1,234.50' in lines", 'The spec :,.2f combines a separator with two decimals.')),
                    step('`tax_rate = 0.075`. Print `Tax: 7.5%`.',
                         ("'Tax: 7.5%' in lines", 'Use :.1% to show a fraction as a percentage.')),
                ], 'item = "Notebook"\ncost = 4.5\ntotal = 1234.5\ntax_rate = 0.075\n', '''
                item = "Notebook"
                cost = 4.5
                total = 1234.5
                tax_rate = 0.075
                print(f"{item:<10}{cost:>8.2f}")
                print(f"Total: {total:,.2f}")
                print(f"Tax: {tax_rate:.1%}")
                '''),
                predict('print(f"{2/3:.3f}|{7:>3}|")', '0.667|  7|', ['0.666|7  |', '0.667|7|', '.667|  7|'],
                        '.3f rounds to three decimals; >3 right-aligns 7 in a width of 3.'),
                order('Arrange the lines to print a two-row price table.', '''
                rows = [("Tea", 3.5), ("Cake", 12)]
                for name, price in rows:
                    print(f"{name:<6}{price:>6.2f}")
                print("-" * 12)
                ''', 'The list must exist before the loop, and the loop body is indented under the for line.'),
            ], minutes=9),
    ],
    [
        ('What is "python"[0]?', '"p"', ['"y"', '"python"', 'An error'], 'Indexing starts at 0.'),
        ('What is "python"[-1]?', '"n"', ['"p"', '"o"', 'An error'], 'Negative indexes count from the end.'),
        ('What does this code print?', 'Ada', ['ada', 'ADA', ' ada '], 'strip removes spaces; title capitalizes the first letter of each word.', 'print("  ada ".strip().title())'),
        ('What does this code print?', "['a', 'b', 'c']", ['abc', "['a,b,c']", 'a b c'], 'split(",") returns a list of the pieces.', 'print("a,b,c".split(","))'),
        ('What does this code print?', 'a-b-c', ['abc', "['a', 'b', 'c']", '-a-b-c'], 'join puts the separator between items.', 'print("-".join(["a", "b", "c"]))'),
        ('What does "abc".find("z") return?', '-1', ['0', 'None', 'An error'], 'find returns -1 when the text is missing.'),
        ('What does this code print?', '3', ['2', '4', '1'], 'count finds three non-overlapping "a" characters.', 'print("banana".count("a"))'),
        ('Strings are immutable. What does that mean?', 'Methods return new strings instead of changing the original', ['Strings cannot be printed', 'Strings cannot be sliced', 'Strings cannot contain numbers'], 'Assign the result to keep it.'),
        ('What does this code print?', '45.7%', ['0.457', '45.70%', '46%'], ':.1% multiplies by 100 and keeps one decimal.', 'print(f"{0.4567:.1%}")'),
        ('What does this code print?', 'olleh', ['hello', 'ohell', 'h'], 'A step of -1 walks the string backwards.', 'print("hello"[::-1])'),
    ],
    [
        ('Index and slice', 'w = "python"\nprint(w[0], w[-1], w[1:4], w[::-1])', 'Indexes start at 0; slices stop before the end index.'),
        ('Clean text', 'print("  Ada  ".strip().lower().replace("a", "4"))', 'strip, lower, upper, title, replace return new strings.'),
        ('Split and join', 'parts = "a b c".split()\nprint(parts, "-".join(parts))', 'split makes a list; join glues a list into one string.'),
        ('Search', 'print("py" in "python", "hello".find("l"), "aaa".count("a"))', 'in, find, count, startswith, endswith.'),
        ('Format', 'print(f"{3.14159:.2f} {1234567:,} {0.25:.0%} [{"x":>4}]")', ':.2f decimals, :, separators, :% percent, :>4 alignment.'),
    ],
)

DECISIONS = chapter(
    'Making decisions',
    'Compare values and let your program choose what to do with if, elif, else, and match.',
    [
        lesson(
            'Booleans and comparisons',
            ['Compare values with == != < > <= >=', 'Store results as True or False', 'Avoid confusing = with =='],
            [
                'A **boolean** is either `True` or `False`. Comparisons produce booleans: `5 > 3` is `True`.',
                '`==` asks "are these equal?" while a single `=` assigns a value. `!=` means "not equal".',
                'Strings compare too: `"apple" == "Apple"` is `False` because case matters. You can chain comparisons: `0 <= score <= 100`.',
            ],
            '''
            temperature = 23
            print(temperature > 30)
            print(temperature == 23, temperature != 23)
            print(18 <= temperature <= 25)
            print("apple" == "Apple")
            ''',
            [
                code('Check a password policy', [
                    step('`password = "sunflower42"`. Store whether it is at least 10 characters long in `long_enough`.',
                         ("var('long_enough') is True", 'Compare len(password) >= 10.')),
                    step('Store whether the password is NOT equal to `"password123"` in `not_common`.',
                         ("var('not_common') is True", 'Use the != operator.')),
                    step('Print both values on one line.',
                         ("'True True' in lines", 'print(long_enough, not_common)')),
                ], 'password = "sunflower42"\n', '''
                password = "sunflower42"
                long_enough = len(password) >= 10
                not_common = password != "password123"
                print(long_enough, not_common)
                '''),
                predict('''
                x = 7
                print(x > 5, x == 5, 3 < x < 6)
                ''', 'True False False', ['True False True', 'True True False', 'False False False'],
                    '7 > 5 is True; 7 == 5 is False; 3 < 7 < 6 fails because 7 is not below 6.'),
                choice('Which line checks whether answer equals 42?', 'answer == 42', ['answer = 42', 'answer === 42', 'answer is equal 42'],
                       'One = assigns; two == compare.'),
            ], minutes=8),
        lesson(
            'if, elif, and else',
            ['Run code only when a condition holds', 'Choose one branch among several with elif', 'Indent blocks correctly'],
            [
                'An `if` statement runs its indented block only when the condition is true. The line ends with a colon, and the block is indented by four spaces.',
                '`elif` (else if) checks another condition when the earlier ones were false. `else` catches everything left. Python runs **only the first** matching branch.',
                'Order matters: check the most specific or highest threshold first.',
            ],
            '''
            score = 82
            if score >= 90:
                grade = "A"
            elif score >= 80:
                grade = "B"
            elif score >= 70:
                grade = "C"
            else:
                grade = "Needs practice"
            print(grade)
            ''',
            [
                code('Choose a shipping rate', [
                    step('`weight = 3.2` (kg). Set `rate` to 5 if the weight is up to 1 kg, 9 if it is up to 5 kg, and 15 otherwise. Use if, elif, and else.',
                         ("var('rate') == 9", 'For 3.2 kg the rate should be 9.'),
                         ("uses('If') and has(r'\\belif\\b') and has(r'\\belse\\b')", 'Use one if, one elif, and one else.')),
                    step("Print `Shipping: 9`.",
                         ("'Shipping: 9' in lines", 'print(f"Shipping: {rate}")')),
                ], 'weight = 3.2\n', '''
                weight = 3.2
                if weight <= 1:
                    rate = 5
                elif weight <= 5:
                    rate = 9
                else:
                    rate = 15
                print(f"Shipping: {rate}")
                '''),
                fix('Fix the ticket prices', [
                    step('Children under 12 pay 5, people 65 and over pay 7, everyone else pays 12. Fix the program so that `age = 70` prints `7`.',
                         ("'7' in lines and '12' not in lines", 'The 65+ check never runs. Look at the order of the conditions.')),
                ], '''
                age = 70
                if age >= 12:
                    print(12)
                elif age >= 65:
                    print(7)
                else:
                    print(5)
                ''', '''
                age = 70
                if age >= 65:
                    print(7)
                elif age >= 12:
                    print(12)
                else:
                    print(5)
                ''', hint='Python stops at the first true condition. 70 >= 12 is true, so the 65+ branch is never reached. Check 65 first.'),
                order('Arrange the program so it prints "cold" for 4 degrees.', '''
                temperature = 4
                if temperature < 10:
                    print("cold")
                else:
                    print("mild")
                ''', 'The condition comes first, each branch is indented, and else pairs with the if above it.'),
            ], minutes=10),
        lesson(
            'Combining conditions',
            ['Join conditions with and and or', 'Reverse a condition with not', 'Write readable compound checks'],
            [
                '`and` is true only when both sides are true. `or` is true when at least one side is true. `not` flips a boolean.',
                'Python evaluates `not` first, then `and`, then `or`. Add parentheses whenever a mix of them might confuse a reader.',
                'Python stops evaluating as soon as the answer is known (**short-circuiting**): in `x != 0 and 10 / x > 2`, the division never runs when x is 0.',
            ],
            '''
            age = 25
            has_ticket = True
            print(age >= 18 and has_ticket)
            print(age < 12 or age >= 65)
            print(not has_ticket)
            x = 0
            print(x != 0 and 10 / x > 2)
            ''',
            [
                code('Decide if a trip can go ahead', [
                    step('`temperature = 21`, `raining = False`, `wind = 35`. Set `good_weather` to True when the temperature is between 15 and 28 (inclusive) and it is not raining.',
                         ("var('good_weather') is True", 'Combine 15 <= temperature <= 28 with not raining using and.')),
                    step('Set `go` to True when the weather is good and the wind is below 40, or when it is exactly 22 degrees. Print `go`.',
                         ("var('go') is True and 'True' in lines", '(good_weather and wind < 40) or temperature == 22')),
                ], 'temperature = 21\nraining = False\nwind = 35\n', '''
                temperature = 21
                raining = False
                wind = 35
                good_weather = 15 <= temperature <= 28 and not raining
                go = (good_weather and wind < 40) or temperature == 22
                print(go)
                '''),
                predict('print(True or False and False, not (3 > 2))', 'True False', ['False False', 'True True', 'False True'],
                        'and binds before or, so True or (False and False) is True. not (3 > 2) is False.'),
                choice('Which condition is true only for numbers from 1 to 10 inclusive?', '1 <= n <= 10', ['n >= 1 or n <= 10', 'n > 1 and n < 10', 'not n > 10'],
                       'A chained comparison is the same as n >= 1 and n <= 10. The or version is true for every number.'),
            ], minutes=9),
        lesson(
            'Truthiness and match',
            ['Use the truth value of empty and non-empty values', 'Write one-line conditional expressions', 'Pick a branch by value with match'],
            [
                'Every value has a truth value. `0`, `0.0`, `""`, `[]`, `{}`, and `None` are **falsy**; almost everything else is **truthy**. So `if name:` means "if name is not empty".',
                'A **conditional expression** picks one of two values in one line: `label = "even" if n % 2 == 0 else "odd"`.',
                '`match` compares one value against several patterns, which reads well when there are many exact cases. `case _:` matches anything else.',
            ],
            '''
            name = ""
            print("Hello, " + name if name else "Hello, stranger")
            n = 7
            print("even" if n % 2 == 0 else "odd")

            command = "stop"
            match command:
                case "go":
                    print("Moving")
                case "stop" | "halt":
                    print("Stopping")
                case _:
                    print("Unknown command")
            ''',
            [
                code('Respond to a traffic light', [
                    step('`light = "amber"`. Use `match` to set `action`: `"go"` for green, `"slow down"` for amber, `"stop"` for red, and `"check the light"` for anything else.',
                         ("var('action') == 'slow down'", 'For amber the action should be "slow down".'),
                         ("uses('Match')", 'Use a match statement with case lines.')),
                    step('`cars_waiting = 0`. Print `action`, then print `"clear"` if no cars are waiting, else `"queue"`, using a one-line conditional expression.',
                         ("lines == ['slow down', 'clear']", 'print("queue" if cars_waiting else "clear") — 0 is falsy.'),
                         ("uses('IfExp')", 'Write the second print as a conditional expression: A if condition else B.')),
                ], 'light = "amber"\ncars_waiting = 0\n', '''
                light = "amber"
                cars_waiting = 0
                match light:
                    case "green":
                        action = "go"
                    case "amber":
                        action = "slow down"
                    case "red":
                        action = "stop"
                    case _:
                        action = "check the light"
                print(action)
                print("queue" if cars_waiting else "clear")
                '''),
                predict('''
                for value in [0, "0", [], " "]:
                    print(bool(value))
                ''', 'False\nTrue\nFalse\nTrue', ['False\nFalse\nFalse\nFalse', 'False\nTrue\nFalse\nFalse', 'True\nTrue\nFalse\nTrue'],
                    'The number 0 and an empty list are falsy. The strings "0" and " " are not empty, so they are truthy.'),
                choice('What does `case _:` do in a match statement?', 'Matches any value not matched earlier', ['Matches only underscores', 'Ends the program', 'Matches nothing'],
                       'The underscore is a wildcard, like else.'),
            ], minutes=10),
    ],
    [
        ('What does 5 == 5.0 evaluate to?', 'True', ['False', 'An error', '5'], 'Equal numbers compare equal even when one is a float.'),
        ('Which operator means "not equal"?', '!=', ['<>', '=!', '=/='], 'Python uses !=.'),
        ('What does this code print?', 'B', ['A', 'C', 'A\nB'], 'Only the first true branch runs: 85 >= 80.', 'score = 85\nif score >= 90:\n    print("A")\nelif score >= 80:\n    print("B")\nelse:\n    print("C")'),
        ('What does this code print?', 'False', ['True', 'None', 'An error'], 'and needs both sides to be true.', 'print(3 > 2 and 2 > 3)'),
        ('Which value is falsy?', '""', ['" "', '"False"', '[0]'], 'Only the empty string is falsy; the others contain something.'),
        ('What does this code print?', 'odd', ['even', 'True', '7'], 'A conditional expression picks the value after else when the condition is false.', 'n = 7\nprint("even" if n % 2 == 0 else "odd")'),
        ('Why must else-if branches be ordered carefully?', 'Python runs only the first true branch', ['Python runs every true branch', 'elif cannot use >=', 'else must come first'], 'Put the most specific or highest threshold first.'),
        ('What does this code print?', 'safe', ['ZeroDivisionError', 'unsafe', 'False'], 'and short-circuits, so 10 / 0 never runs.', 'x = 0\nprint("unsafe" if x != 0 and 10 / x > 1 else "safe")'),
        ('What does this code print?', 'weekend', ['weekday', 'unknown', 'sat'], 'The | pattern matches either value.', 'day = "sat"\nmatch day:\n    case "sat" | "sun":\n        print("weekend")\n    case _:\n        print("weekday")'),
        ('What does not (True and False) evaluate to?', 'True', ['False', 'None', 'An error'], 'True and False is False; not flips it.'),
    ],
    [
        ('Compare', 'x = 7\nprint(x == 7, x != 3, 1 <= x <= 10)', 'Comparisons give True or False; chains are allowed.'),
        ('if / elif / else', 'n = 0\nif n > 0:\n    print("positive")\nelif n == 0:\n    print("zero")\nelse:\n    print("negative")', 'Only the first true branch runs.'),
        ('and, or, not', 'print(True and False, True or False, not True)', 'not first, then and, then or.'),
        ('Conditional expression', 'n = 4\nprint("even" if n % 2 == 0 else "odd")', 'value_if_true if condition else value_if_false'),
        ('match', 'cmd = "go"\nmatch cmd:\n    case "go":\n        print("moving")\n    case _:\n        print("other")', 'case _ is the wildcard.'),
    ],
)

LISTS = chapter(
    'Lists',
    'Store many values in order, then read, change, slice, and sort them.',
    [
        lesson(
            'Creating and reading lists',
            ['Create a list with square brackets', 'Read items by index and slice', 'Check membership and length'],
            [
                'A **list** holds values in order: `colors = ["red", "green", "blue"]`. Lists can mix types, but usually hold one kind of thing.',
                'Lists use the same indexes and slices as strings: `colors[0]` is `"red"`, `colors[-1]` is `"blue"`, and `colors[:2]` is the first two items.',
                '`len(colors)` counts the items and `"red" in colors` tests membership. A list inside a list is read with two indexes: `grid[1][0]`.',
            ],
            '''
            colors = ["red", "green", "blue"]
            print(colors[0], colors[-1])
            print(colors[:2], len(colors))
            print("green" in colors)
            grid = [[1, 2], [3, 4]]
            print(grid[1][0])
            ''',
            [
                code('Read a weekly plan', [
                    step('Create a list `days` with `"Mon"`, `"Tue"`, `"Wed"`, `"Thu"`, `"Fri"` in that order.',
                         ("var('days') == ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']", 'Write the five strings inside square brackets, separated by commas.')),
                    step('Print the first and last day on one line using indexes.',
                         ("'Mon Fri' in lines", 'Use days[0] and days[-1].')),
                    step('Store the middle three days in `midweek` with a slice and print it.',
                         ("var('midweek') == ['Tue', 'Wed', 'Thu']", 'days[1:4] takes indexes 1, 2, and 3.')),
                ], '# Create the list of days\n', '''
                days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
                print(days[0], days[-1])
                midweek = days[1:4]
                print(midweek)
                '''),
                predict('''
                scores = [70, 85, 92]
                print(len(scores), scores[1], 92 in scores)
                ''', '3 85 True', ['3 70 True', '2 85 True', '3 85 False'], 'There are three items; index 1 is the second item.'),
                choice('What is [10, 20, 30][3]?', 'An IndexError', ['30', '0', 'None'],
                       'The valid indexes are 0, 1, and 2. Index 3 is past the end.'),
            ], minutes=8),
        lesson(
            'Changing lists',
            ['Add items with append, insert, and extend', 'Remove items with remove and pop', 'Replace items by index'],
            [
                'Unlike strings, lists can change in place. `items.append(x)` adds to the end, `items.insert(0, x)` adds at a position, and `items.extend(other)` adds every item of another list.',
                '`items.remove(x)` deletes the first matching value. `items.pop()` removes and returns the last item; `items.pop(0)` removes the first.',
                'Assigning to an index replaces that item: `items[1] = "new"`.',
            ],
            '''
            queue = ["Ana", "Ben"]
            queue.append("Cy")
            queue.insert(0, "Dee")
            print(queue)
            served = queue.pop(0)
            queue.remove("Ben")
            queue[0] = "Ana B."
            print(served, queue)
            ''',
            [
                code('Manage a shopping list', [
                    step('Start with `shopping = ["milk", "eggs"]`. Append `"bread"` and insert `"coffee"` at the front.',
                         ("var('shopping', [])[:1] == ['coffee'] and 'bread' in var('shopping', [])", 'Use shopping.append("bread") and shopping.insert(0, "coffee").')),
                    step('You bought eggs: remove `"eggs"`. Then replace `"milk"` with `"oat milk"` by index.',
                         ("var('shopping') == ['coffee', 'oat milk', 'bread']", 'After removing eggs, milk is at index 1.')),
                    step('Print the list and its length on one line.',
                         ("\"['coffee', 'oat milk', 'bread'] 3\" in lines", 'print(shopping, len(shopping))')),
                ], 'shopping = ["milk", "eggs"]\n', '''
                shopping = ["milk", "eggs"]
                shopping.append("bread")
                shopping.insert(0, "coffee")
                shopping.remove("eggs")
                shopping[1] = "oat milk"
                print(shopping, len(shopping))
                '''),
                predict('''
                a = [1, 2, 3]
                b = a
                b.append(4)
                print(a)
                ''', '[1, 2, 3, 4]', ['[1, 2, 3]', '[4]', '[1, 2, 3, [4]]'],
                    'b = a does not copy the list; both names refer to the same list. Use a.copy() for an independent copy.'),
                choice('What does items.pop() return?', 'The last item, which it also removes', ['None', 'The first item', 'The whole list'],
                       'pop removes the item and gives it back so you can use it.'),
            ], minutes=9),
        lesson(
            'Sorting lists',
            ['Sort in place with sort()', 'Get a sorted copy with sorted()', 'Reverse the order'],
            [
                '`numbers.sort()` sorts the list itself and returns `None`. `sorted(numbers)` returns a new sorted list and leaves the original alone.',
                'Both accept `reverse=True` for descending order. `numbers.reverse()` flips the current order without sorting.',
                'Strings sort alphabetically, with capital letters before lower-case ones.',
            ],
            '''
            numbers = [42, 7, 19, 3]
            print(sorted(numbers))
            print(numbers)
            numbers.sort(reverse=True)
            print(numbers)
            print(sorted(["pear", "Apple", "banana"]))
            ''',
            [
                code('Rank the race times', [
                    step('`times = [12.4, 11.9, 13.1, 12.0]`. Store a sorted copy in `ranking` without changing `times`.',
                         ("var('ranking') == [11.9, 12.0, 12.4, 13.1] and var('times') == [12.4, 11.9, 13.1, 12.0]", 'sorted(times) returns a new list; times.sort() would change times.')),
                    step('Print the fastest time and the slowest time from `ranking`.',
                         ("'11.9 13.1' in lines", 'The fastest is ranking[0] and the slowest ranking[-1].')),
                    step('Print the top three times in descending order (slowest of the three first).',
                         ("'[12.4, 12.0, 11.9]' in lines", 'Take ranking[:3], then sort it with reverse=True.')),
                ], 'times = [12.4, 11.9, 13.1, 12.0]\n', '''
                times = [12.4, 11.9, 13.1, 12.0]
                ranking = sorted(times)
                print(ranking[0], ranking[-1])
                print(sorted(ranking[:3], reverse=True))
                '''),
                fix('Fix the leaderboard', [
                    step('The program should print `[95, 88, 72]`, but it prints `None`. Fix it.',
                         ("'[95, 88, 72]' in lines", 'sort() changes the list and returns None.')),
                ], '''
                points = [72, 95, 88]
                leaders = points.sort(reverse=True)
                print(leaders)
                ''', '''
                points = [72, 95, 88]
                leaders = sorted(points, reverse=True)
                print(leaders)
                ''', hint='Use sorted(points, reverse=True), or call points.sort(reverse=True) on its own line and print points.'),
                predict('print(sorted(["b", "C", "a"]))', "['C', 'a', 'b']", ["['a', 'b', 'C']", "['a', 'C', 'b']", "['C', 'b', 'a']"],
                        'Capital letters come before lower-case letters in Python’s default string order.'),
            ], minutes=9),
        lesson(
            'List functions and tools',
            ['Summarise with len, sum, min, and max', 'Find positions with index and count', 'Copy and combine lists safely'],
            [
                '`sum()`, `min()`, and `max()` work on any list of numbers, and `len()` gives the count — so the average is `sum(values) / len(values)`.',
                '`items.index(x)` returns the position of the first match (an error if missing) and `items.count(x)` counts matches.',
                '`a + b` builds a new combined list, `[0] * 3` repeats, and `items.copy()` (or `items[:]`) makes an independent copy.',
            ],
            '''
            temps = [18, 21, 25, 21, 19]
            print(min(temps), max(temps), sum(temps) / len(temps))
            print(temps.index(21), temps.count(21))
            week = temps + [23, 24]
            backup = week.copy()
            week.clear()
            print(backup, week)
            ''',
            [
                code('Summarise test scores', [
                    step('`scores = [78, 92, 65, 92, 88]`. Store the average in `average`.',
                         ("isclose(var('average', 0), 83.0)", 'Average = sum(scores) / len(scores).')),
                    step('Store the gap between the highest and lowest score in `spread`.',
                         ("var('spread') == 27", 'spread = max(scores) - min(scores).')),
                    step("Print `Average 83.0, spread 27, top score twice: True`.",
                         ("'Average 83.0, spread 27, top score twice: True' in lines", 'Use scores.count(max(scores)) == 2 for the last value.')),
                ], 'scores = [78, 92, 65, 92, 88]\n', '''
                scores = [78, 92, 65, 92, 88]
                average = sum(scores) / len(scores)
                spread = max(scores) - min(scores)
                print(f"Average {average}, spread {spread}, top score twice: {scores.count(max(scores)) == 2}")
                '''),
                predict('print([1, 2] * 2 + [3])', '[1, 2, 1, 2, 3]', ['[2, 4, 3]', '[1, 2, 3, 1, 2, 3]', '[[1, 2], [1, 2], 3]'],
                        '* repeats the list, then + joins the two lists.'),
                choice('How do you make an independent copy of a list called items?', 'items.copy()', ['copy = items', 'items.clone()', 'list = items'],
                       'Plain assignment shares the same list. copy() (or items[:]) creates a new one.'),
            ], minutes=9),
    ],
    [
        ('What is ["a", "b", "c"][1]?', '"b"', ['"a"', '"c"', 'An error'], 'Index 1 is the second item.'),
        ('Which method adds an item to the end of a list?', 'append', ['add', 'push', 'insert'], 'append adds to the end.'),
        ('What does this code print?', '[3, 1, 2]', ['[1, 2, 3]', '[2, 1, 3]', 'None'], 'sorted returns a new list; nums is unchanged.', 'nums = [3, 1, 2]\nnew = sorted(nums)\nprint(nums)'),
        ('What does this code print?', 'None', ['[1, 2, 3]', '[3, 2, 1]', 'An error'], 'sort() changes the list in place and returns None.', 'print([3, 1, 2].sort())'),
        ('What does this code print?', '[1, 2, 3, 99]', ['[1, 2, 3]', '[99]', 'An error'], 'Both names refer to the same list.', 'a = [1, 2, 3]\nb = a\nb.append(99)\nprint(a)'),
        ('What does items.pop(0) do?', 'Removes and returns the first item', ['Removes the last item', 'Returns the first item without removing it', 'Empties the list'], 'pop takes an optional index.'),
        ('What does this code print?', '2', ['1', '3', '0'], 'count finds two 5s.', 'print([5, 1, 5].count(5))'),
        ('Which expression is the average of the list values?', 'sum(values) / len(values)', ['avg(values)', 'values.mean()', 'max(values) / 2'], 'Python has no built-in avg for lists.'),
        ('What does this code print?', '[20, 30]', ['[10, 20]', '[20, 30, 40]', '[30, 40]'], 'The slice stops before index 3.', 'print([10, 20, 30, 40][1:3])'),
        ('What does this code print?', '4', ['2', '3', '6'], 'grid[1] is [3, 4], and its item 1 is 4.', 'grid = [[1, 2], [3, 4]]\nprint(grid[1][1])'),
    ],
    [
        ('Create and read', 'items = ["a", "b", "c"]\nprint(items[0], items[-1], items[1:], len(items))', 'Same indexes and slices as strings.'),
        ('Add and remove', 'items = ["a"]\nitems.append("b")\nitems.insert(0, "z")\nitems.remove("a")\nprint(items.pop(), items)', 'append, insert, extend, remove, pop.'),
        ('Sort', 'n = [3, 1, 2]\nprint(sorted(n), sorted(n, reverse=True))\nn.sort()\nprint(n)', 'sorted() copies; .sort() changes the list and returns None.'),
        ('Summarise', 'v = [4, 8, 6]\nprint(sum(v), min(v), max(v), sum(v) / len(v))', 'sum, min, max, len.'),
        ('Copy', 'a = [1, 2]\nb = a.copy()\nb.append(3)\nprint(a, b)', 'Assignment shares a list; copy() makes a new one.'),
    ],
)

CHAPTERS = [FIRST_STEPS, STRINGS, DECISIONS, LISTS]
