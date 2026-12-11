"""Extra Learn pages (worked example + common mistakes) and free resources for Python Fundamentals."""

from dsl import extra, page
from resources import CS50_FULL, FCC_FULL, MOSH_HOUR, PY4E, corey, cs50, docs, rp, w3

EXTRAS = {
    'Your first program': extra([
        page('Worked example: a greeting card', [
            'Let’s read a small program line by line. Python runs your code from **top to bottom**, one line at a time.',
            'The first line is a **comment**: Python ignores everything after `#`, so comments are notes for humans. Every other line calls `print()`, which shows the value inside the parentheses and then moves to a new line.',
            '`print()` with nothing inside prints an empty line. `print("a", "b")` prints several values with a space between them, and you can mix text and numbers.',
        ], '''
        # A tiny greeting card
        print("Happy birthday, Ada!")
        print()
        print("From", "the", "Python", "Lab")
        print("Age next year:", 36 + 1)
        '''),
        page('Common mistakes', [
            'Everyone makes these at the start. The error messages look scary, but each one points to a small typo.',
            '**Missing quotes**: `print(Hello)` makes Python look for a variable called Hello, which gives a `NameError`. **A capital P**: `Print("hi")` is also a `NameError`, because Python is case-sensitive. **A missing bracket** gives a `SyntaxError`.',
            'The example tries each broken line safely and shows which error Python would report. (You will learn how `try` works in chapter 8.)',
        ], '''
        broken = ['print(Hello)', 'Print("hi")', 'print("hi"']
        for line in broken:
            try:
                exec(line)
            except Exception as error:
                print(f"{line:<14} -> {type(error).__name__}")
        print("The fixed version:")
        print("Hello")
        '''),
    ], [
        corey('YYXdXT2l-Gg', 'Install and setup for Mac and Windows'),
        MOSH_HOUR,
        docs('library/functions.html#print', 'the print() function'),
        rp('python-print', 'Your guide to the Python print() function'),
        w3('python_syntax', 'Python syntax'),
        cs50(0),
    ], search='python print function for beginners'),

    'Numbers and arithmetic': extra([
        page('Worked example: splitting a bill', [
            'Here is a realistic calculation: a restaurant bill with a 15% tip, shared by three people.',
            'Notice the order of operations. Python follows the usual maths rules: `**` first, then `*`, `/`, `//`, and `%`, then `+` and `-`. When in doubt, add parentheses: `(2 + 3) * 4`.',
            '`round(value, 2)` keeps two decimal places for display. `//` gives whole parts and `%` gives what is left over.',
        ], '''
        bill = 87.40
        people = 3
        tip = bill * 0.15
        total = bill + tip
        each = total / people
        print("Tip:", round(tip, 2))
        print("Total:", round(total, 2))
        print("Each pays:", round(each, 2))
        print("Whole pounds each:", total // people, "left over:", round(total % people, 2))
        print(2 + 3 * 4, (2 + 3) * 4)
        '''),
        page('Common mistakes', [
            '**Floats are approximate.** Computers store decimals in binary, so `0.1 + 0.2` is not exactly `0.3`. This is normal in every language — round the result when you display it.',
            '**`/` always gives a float**, even for `8 / 2`. Use `//` when you want a whole number.',
            '**Text is not a number.** `"5" + 3` fails with a `TypeError`. Convert first with `int("5")` or `float("5.5")`.',
        ], '''
        print(0.1 + 0.2)
        print(round(0.1 + 0.2, 2))
        print(8 / 2, 8 // 2, 7 // 2)
        try:
            print("5" + 3)
        except TypeError as error:
            print("TypeError:", error)
        print(int("5") + 3, float("2.5") * 2)
        '''),
    ], [
        corey('khKv-8q7YmY', 'Integers and floats, working with numeric data'),
        docs('tutorial/introduction.html#numbers', 'using Python as a calculator'),
        rp('python-numbers', 'Numbers in Python'),
        w3('python_operators', 'Python operators'),
        w3('python_numbers', 'Python numbers'),
        cs50(0),
    ], search='python arithmetic operators tutorial'),

    'Variables': extra([
        page('Worked example: keeping score', [
            'A variable is a **name that points to a value**. When you assign again, the name points to the new value; the old one is forgotten.',
            '`score = score + 10` looks odd in maths, but in Python it means: read the current score, add 10, and store the result back under the same name. `score += 5` is the shortcut.',
            'Good names make code readable: use lowercase words joined by underscores (`high_score`). Names cannot start with a digit or contain spaces.',
        ], '''
        score = 0
        print("start:", score)
        score = score + 10
        print("after a hit:", score)
        score += 5
        print("with bonus:", score)
        player = "Ada"
        level = 2
        print(player, "is on level", level, "with", score, "points")
        '''),
        page('Common mistakes', [
            '**Case matters**: `total` and `Total` are two different names. Using one you never assigned gives a `NameError`.',
            '**Use before assign**: a variable must be given a value before you read it.',
            '**Assignment copies the pointer, not a link between names.** After `y = x`, changing `x` to a new number does not change `y`.',
        ], '''
        total = 10
        print(total)
        try:
            print(Total)
        except NameError as error:
            print("NameError:", error)
        x = 5
        y = x
        x = 8
        print("x is", x, "and y is still", y)
        '''),
    ], [
        FCC_FULL,
        docs('tutorial/introduction.html#using-python-as-a-calculator', 'an informal introduction (variables and numbers)'),
        rp('python-variables', 'Variables in Python'),
        w3('python_variables', 'Python variables'),
        cs50(0),
    ], search='python variables explained for beginners'),

    'Text with values: f-strings': extra([
        page('Worked example: a receipt line', [
            'An f-string is a string with an `f` in front. Anything inside `{curly braces}` is evaluated as Python and placed into the text.',
            'You can put whole expressions inside the braces — maths, method calls, anything that produces a value.',
            'After a colon you can add a **format**: `{price:.2f}` shows two decimal places. You will learn more formats in lesson 8.',
        ], '''
        item = "Notebook"
        price = 3.5
        qty = 4
        print(f"{qty} x {item} at {price} each")
        print(f"Subtotal: {qty * price}")
        print(f"Subtotal: {qty * price:.2f}")
        print(f"{item.upper()} has {len(item)} letters")
        '''),
        page('Common mistakes', [
            '**Forgetting the `f`**: without it, the braces are printed literally.',
            '**Joining text and numbers with `+`** fails with a `TypeError`. Either convert with `str()` or — much easier — use an f-string.',
            '**Quotes inside quotes**: if the text contains double quotes, wrap the f-string in single quotes (or the other way round).',
        ], '''
        name = "Ada"
        age = 36
        print("Hello, {name}!")
        print(f"Hello, {name}!")
        try:
            print("Age: " + age)
        except TypeError as error:
            print("TypeError:", error)
        print("Age: " + str(age))
        print(f"Age: {age}")
        print(f'She said "hi" to {name}')
        '''),
    ], [
        corey('nghuHvKLhJA', 'F-strings and advanced string formatting'),
        docs('tutorial/inputoutput.html#formatted-string-literals', 'formatted string literals'),
        rp('python-f-strings', 'Python f-strings'),
        w3('python_strings_format', 'string formatting'),
        cs50(0),
    ], search='python f-strings tutorial'),

    'Indexing and slicing': extra([
        page('Worked example: slicing a word', [
            'Each character has a position. For `"Python"` they are `P=0 y=1 t=2 h=3 o=4 n=5`, and counting from the end, `n=-1 o=-2 … P=-6`.',
            'A slice `[start:stop]` takes characters from `start` up to — but **not including** — `stop`. Leave out start to begin at 0, or stop to go to the end.',
            'A third number is the step: `[::2]` takes every second character and `[::-1]` walks backwards, reversing the text.',
        ], '''
        word = "Python"
        print(word[0], word[1], word[-1])
        print(word[0:2], word[2:], word[:4])
        print(word[::2], word[::-1])
        print(len(word), word[len(word) - 1])
        '''),
        page('Common mistakes', [
            '**Off the end**: the last index is `len(text) - 1`, so `word[6]` on a 6-letter word is an `IndexError`. Slices are forgiving: `word[2:100]` just stops at the end.',
            '**Strings cannot be changed** (they are immutable). `word[0] = "J"` fails; build a new string instead.',
        ], '''
        word = "Python"
        try:
            print(word[6])
        except IndexError as error:
            print("IndexError:", error)
        print(word[2:100])
        try:
            word[0] = "J"
        except TypeError as error:
            print("TypeError:", error)
        print("J" + word[1:])
        '''),
    ], [
        corey('ajrtAuDg3yw', 'Slicing lists and strings'),
        docs('tutorial/introduction.html#text', 'text and string indexing'),
        rp('python-strings', 'Strings and character data in Python'),
        w3('python_strings_slicing', 'slicing strings'),
        cs50(0),
    ], search='python string slicing explained'),

    'String methods': extra([
        page('Worked example: cleaning a name', [
            'Real data is messy: extra spaces, random capital letters. String methods clean it up.',
            'Every string method **returns a new string** — the original is unchanged. That means you can chain methods: `raw.strip().title()`.',
            '`split()` breaks text into a list and `"-".join(list)` glues a list back into text.',
        ], '''
        raw = "   ada LOVELACE  "
        clean = raw.strip()
        print(repr(clean))
        print(clean.title())
        print(clean.lower().replace("ada", "augusta"))
        print("2026-03-01".split("-"))
        print("/".join(["01", "03", "2026"]))
        '''),
        page('Common mistakes', [
            '**Throwing the result away**: `name.strip()` on its own line does nothing useful, because strings never change in place. Assign the result: `name = name.strip()`.',
            '**Forgetting the parentheses**: `"Hello".upper` is the method itself, not its result. Call it with `()`.',
        ], '''
        name = "  ada  "
        name.strip()
        print(repr(name))
        name = name.strip()
        print(repr(name))
        print(callable("Hello".upper))
        print("Hello".upper())
        '''),
    ], [
        corey('k9TUPpGqYTo', 'Strings, working with textual data'),
        docs('library/stdtypes.html#string-methods', 'string methods'),
        rp('python-string-split-concatenate-join', 'Splitting, concatenating, and joining strings'),
        w3('python_strings_methods', 'string methods'),
        cs50(0),
    ], search='python string methods strip split join'),

    'Searching text': extra([
        page('Worked example: inspecting an email address', [
            '`in` answers yes/no questions: is this piece of text inside that one?',
            '`find()` tells you *where*: the position of the first match, or `-1` if there is none. Combine it with slicing to cut text into parts.',
            '`startswith`, `endswith`, and `count` cover most other checks.',
        ], '''
        email = "ada.lovelace@example.com"
        print("@" in email)
        at = email.find("@")
        print(at)
        print(email[:at], "|", email[at + 1:])
        print(email.endswith(".com"), email.startswith("ada"))
        print(email.count("a"), email.find("#"))
        '''),
        page('Common mistakes', [
            '**Case matters**: `"python" in "Python"` is False. Compare in one case with `.lower()`.',
            '**`index()` vs `find()`**: both return a position, but `index()` raises a `ValueError` when nothing is found while `find()` returns -1. Pick the one that fits.',
        ], '''
        text = "Python"
        print("python" in text)
        print("python" in text.lower())
        try:
            print(text.index("z"))
        except ValueError as error:
            print("ValueError:", error)
        print(text.find("z"))
        '''),
    ], [
        corey('k9TUPpGqYTo', 'Strings, working with textual data'),
        docs('library/stdtypes.html#common-sequence-operations', 'common sequence operations (in, count, index)'),
        rp('python-in-operator', 'Python’s “in” and “not in” operators'),
        w3('python_strings', 'Python strings'),
        cs50(0),
    ], search='python find substring in string'),

    'Formatting output': extra([
        page('Worked example: a price table', [
            'Format specs go after a colon inside the braces. `<` left-aligns, `>` right-aligns, and the number is the minimum width.',
            '`{price:>8.2f}` means: right-align in 8 characters, as a number with 2 decimals. Lining numbers up on the right makes columns easy to read.',
            'Other handy specs: `,` adds thousands separators, `%` shows a percentage, and `05d` pads with zeros.',
        ], '''
        print(f"{'Item':<10}{'Price':>8}")
        print("-" * 18)
        print(f"{'Tea':<10}{3.5:>8.2f}")
        print(f"{'Cake':<10}{12:>8.2f}")
        print(f"{'Biscuits':<10}{1.25:>8.2f}")
        print(f"{1234567.891:,.2f}  {0.256:.1%}  {42:05d}")
        '''),
        page('Common mistakes', [
            '**`.2` vs `.2f`**: `.2` alone means two *significant digits*, not two decimal places. Add the `f`.',
            '**Width is a minimum, not a limit**: long text pushes past it. Slice the text first if it must fit.',
            '**Number formats need numbers**: `{"abc":.2f}` raises a `ValueError`.',
        ], '''
        price = 3.5
        print(f"{price:.2}")
        print(f"{price:.2f}")
        print(f"{'long product name':<8}|")
        print(f"{'long product name'[:8]:<8}|")
        try:
            print(f"{'abc':.2f}")
        except ValueError as error:
            print("ValueError:", error)
        '''),
    ], [
        corey('nghuHvKLhJA', 'F-strings and advanced string formatting'),
        docs('library/string.html#format-specification-mini-language', 'the format specification mini-language'),
        rp('python-string-formatting', 'Python string formatting'),
        w3('python_strings_format', 'string formatting'),
        cs50(0),
    ], search='python format numbers decimal places alignment'),

    'Booleans and comparisons': extra([
        page('Worked example: checking ages and temperatures', [
            'A comparison asks a question and the answer is a **boolean**: `True` or `False`.',
            'Python lets you chain comparisons like in maths: `18 <= temperature <= 25` checks both limits at once.',
            'Strings compare alphabetically (by character code), which is why capital letters come before lowercase ones.',
        ], '''
        age = 17
        print(age >= 18)
        print(age == 17, age != 17)
        temperature = 22
        print(18 <= temperature <= 25)
        print("apple" < "banana", "Zebra" < "apple")
        is_member = True
        print(type(is_member).__name__, int(is_member))
        '''),
        page('Common mistakes', [
            '**`=` vs `==`**: one equals sign assigns, two compare.',
            '**Different types are never equal**: `"10" == 10` is False. Convert first.',
            '**Comparing floats exactly** can surprise you. Use `math.isclose()` for decimal results.',
        ], '''
        import math

        x = 5
        print(x == 5)
        print("10" == 10, int("10") == 10)
        print(0.1 + 0.2 == 0.3)
        print(math.isclose(0.1 + 0.2, 0.3))
        '''),
    ], [
        corey('DZwmZ8Usvnk', 'Conditionals and booleans: if, else, and elif'),
        docs('library/stdtypes.html#comparisons', 'comparisons'),
        rp('python-boolean', 'Python booleans'),
        w3('python_booleans', 'Python booleans'),
        cs50(1),
    ], search='python booleans and comparison operators'),

    'if, elif, and else': extra([
        page('Worked example: ticket prices', [
            'Python checks the conditions **from top to bottom** and runs only the **first** branch that is true. The rest are skipped.',
            '`else` catches everything that did not match. Every branch is an indented block — 4 spaces is the standard.',
            'Try changing `age` in the example to 8, 30, and 70 and predict the price before you run it.',
        ], '''
        age = 67
        if age < 12:
            price = 5
        elif age < 65:
            price = 12
        else:
            price = 7
        print(f"Ticket for age {age}: £{price}")
        '''),
        page('Common mistakes', [
            '**Wrong order**: because the first true branch wins, a broad condition placed first can hide the specific ones below it. Put the most specific condition first.',
            '**Missing colon or indentation** gives a `SyntaxError` or `IndentationError`. Every `if`, `elif`, and `else` line ends with `:`.',
        ], '''
        score = 95
        if score >= 50:
            grade = "C"
        elif score >= 90:
            grade = "A"
        else:
            grade = "F"
        print("wrong order:", grade)

        if score >= 90:
            grade = "A"
        elif score >= 50:
            grade = "C"
        else:
            grade = "F"
        print("right order:", grade)
        '''),
    ], [
        corey('DZwmZ8Usvnk', 'Conditionals and booleans: if, else, and elif'),
        docs('tutorial/controlflow.html#if-statements', 'if statements'),
        rp('python-conditional-statements', 'Conditional statements in Python'),
        w3('python_conditions', 'if … else'),
        cs50(1),
    ], search='python if elif else tutorial'),

    'Combining conditions': extra([
        page('Worked example: who can enter?', [
            '`and` is True only when **both** sides are True. `or` is True when **at least one** side is. `not` flips a boolean.',
            'Use parentheses to make your intention clear when you mix them: `(adult and has_ticket) or is_vip`.',
            'Python stops early ("short-circuits"): in `False and anything`, the right side is never evaluated.',
        ], '''
        age = 25
        has_ticket = True
        is_vip = False
        print(age >= 18 and has_ticket)
        print(is_vip or has_ticket)
        print(not is_vip)
        can_enter = (age >= 18 and has_ticket) or is_vip
        print("Can enter:", can_enter)
        '''),
        page('Common mistakes', [
            '**`x == "red" or "blue"`** reads well in English but means `(x == "red") or "blue"` — and the non-empty string "blue" counts as true. Repeat the comparison, or better, use `in`.',
            'For ranges, a chained comparison (`1 < x < 10`) is clearer than two comparisons joined with `and`.',
        ], '''
        colour = "green"
        print(colour == "red" or "blue")
        print(colour == "red" or colour == "blue")
        print(colour in ("red", "blue"))
        x = 7
        print(1 < x and x < 10, 1 < x < 10)
        '''),
    ], [
        corey('DZwmZ8Usvnk', 'Conditionals and booleans: if, else, and elif'),
        docs('library/stdtypes.html#boolean-operations-and-or-not', 'boolean operations: and, or, not'),
        rp('python-boolean', 'Python booleans'),
        w3('python_operators', 'logical operators'),
        cs50(1),
    ], search='python and or not operators'),

    'Truthiness and match': extra([
        page('Worked example: truthy values and commands', [
            'Any value can be used as a condition. **Empty** or **zero** values are falsy (`0`, `""`, `[]`, `{}`, `None`); almost everything else is truthy.',
            'That is why `if not name:` is the Pythonic way to check for an empty string.',
            '`match` compares one value against several patterns. `|` means "or", and `case _:` catches anything else.',
        ], '''
        print(bool(0), bool(42), bool(""), bool("hi"), bool([]), bool([0]), bool(None))
        name = ""
        if not name:
            print("Please enter a name")
        command = "stop"
        match command:
            case "go":
                print("Moving")
            case "stop" | "halt":
                print("Stopping")
            case _:
                print("Unknown command")
        '''),
        page('Common mistakes', [
            '**When 0 is a real value**, `if count:` treats it as "nothing". Compare explicitly (`if count is not None:`) when zero is valid.',
            '**Forgetting `case _`**: without a fallback, a value that matches no case silently does nothing.',
        ], '''
        count = 0
        if count:
            print("has items")
        else:
            print("0 is falsy, so this branch runs")
        if count is not None:
            print("count is set:", count)
        status = 404
        match status:
            case 200:
                print("OK")
            case _:
                print("Not OK:", status)
        '''),
    ], [
        corey('DZwmZ8Usvnk', 'Conditionals and booleans: if, else, and elif'),
        docs('library/stdtypes.html#truth-value-testing', 'truth value testing'),
        docs('tutorial/controlflow.html#match-statements', 'match statements'),
        rp('structural-pattern-matching', 'Structural pattern matching in Python'),
        w3('python_match', 'Python match'),
        cs50(1),
    ], search='python match case statement tutorial'),

    'Creating and reading lists': extra([
        page('Worked example: a fruit list', [
            'A list keeps items **in order** inside square brackets. It can hold any types, even a mix, and can be empty.',
            'Reading a list works just like reading a string: index with `[0]` or `[-1]`, slice with `[1:]`, and check membership with `in`.',
        ], '''
        fruits = ["apple", "banana", "cherry"]
        print(fruits)
        print(fruits[0], fruits[-1])
        print(len(fruits), "banana" in fruits)
        print(fruits[1:])
        mixed = ["Ada", 36, True, 1.75]
        print(mixed)
        empty = []
        print(len(empty), empty)
        '''),
        page('Common mistakes', [
            '**Index out of range**: a list of 3 items has indexes 0, 1, and 2. Use `[-1]` for the last item instead of counting.',
            '**Joining a list to text with `+`** fails; use an f-string or `str()`.',
        ], '''
        fruits = ["apple", "banana", "cherry"]
        try:
            print(fruits[3])
        except IndexError as error:
            print("IndexError:", error)
        print(fruits[len(fruits) - 1], fruits[-1])
        numbers = [1, 2, 3]
        print(f"Numbers: {numbers}")
        '''),
    ], [
        corey('W8KRzm-HUcc', 'Lists, tuples, and sets'),
        docs('tutorial/introduction.html#lists', 'lists'),
        rp('python-lists-tuples', 'Lists and tuples in Python'),
        w3('python_lists', 'Python lists'),
        cs50(2),
    ], search='python lists for beginners'),

    'Changing lists': extra([
        page('Worked example: a to-do list', [
            'Lists are **mutable**: you can change them after creating them. Follow the list through each line of the example.',
            '`append` adds to the end, `insert` adds at a position, assignment to an index replaces an item, `remove` deletes by value, `pop` removes and returns the last item, and `extend` adds many.',
        ], '''
        todo = ["email", "shop"]
        todo.append("gym")
        todo.insert(0, "coffee")
        print(todo)
        todo[2] = "groceries"
        todo.remove("email")
        done = todo.pop()
        print(todo, "| finished:", done)
        todo.extend(["read", "sleep"])
        print(todo, len(todo))
        '''),
        page('Common mistakes', [
            '**`b = a` does not copy a list** — both names point to the same list, so a change through one is visible through the other. Use `a.copy()` for a real copy.',
            '**List methods change the list and return `None`**, so `result = a.append(6)` stores None.',
            '**`remove` needs the value to exist**, otherwise it raises a `ValueError`.',
        ], '''
        a = [1, 2, 3]
        b = a
        b.append(4)
        print(a)
        c = a.copy()
        c.append(5)
        print(a, c)
        result = a.append(6)
        print(result, a)
        try:
            a.remove(99)
        except ValueError as error:
            print("ValueError:", error)
        '''),
    ], [
        corey('W8KRzm-HUcc', 'Lists, tuples, and sets'),
        docs('tutorial/datastructures.html#more-on-lists', 'more on lists'),
        rp('python-list', 'Python’s list data type'),
        rp('python-mutable-vs-immutable-types', 'Mutable vs immutable types'),
        w3('python_lists_change', 'change list items'),
        cs50(2),
    ], search='python list append insert remove pop'),

    'Sorting lists': extra([
        page('Worked example: sorted() vs .sort()', [
            '`sorted(items)` returns a **new** sorted list and leaves the original alone. `items.sort()` sorts the list **in place**.',
            '`reverse=True` sorts from largest to smallest. `key=str.lower` sorts text without caring about capital letters.',
        ], '''
        scores = [72, 95, 61, 88]
        print(sorted(scores))
        print(scores)
        scores.sort(reverse=True)
        print(scores)
        names = ["lin", "Ada", "sam"]
        print(sorted(names))
        print(sorted(names, key=str.lower))
        print(list(reversed([1, 2, 3])))
        '''),
        page('Common mistakes', [
            '**`scores = scores.sort()`** replaces your list with `None`, because `sort()` returns nothing. Call it on its own line.',
            '**Mixed types cannot be compared**: sorting numbers and strings together raises a `TypeError`.',
        ], '''
        scores = [3, 1, 2]
        scores = scores.sort()
        print(scores)
        scores = [3, 1, 2]
        scores.sort()
        print(scores)
        try:
            sorted([3, "two", 1])
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('D3JvDWO-BY4', 'Sorting lists, tuples, and objects'),
        docs('howto/sorting.html', 'sorting techniques'),
        rp('python-sort', 'How to use sorted() and .sort()'),
        w3('python_lists_sort', 'sort lists'),
        cs50(2),
    ], search='python sort vs sorted'),

    'List functions and tools': extra([
        page('Worked example: weather statistics', [
            'Built-in functions turn a list into answers in one step: `len`, `min`, `max`, and `sum`. The average is `sum / len`.',
            '`index` finds the position of a value and `count` counts how often it appears.',
            '`split()` turns a sentence into a list of words, and `", ".join(words)` goes the other way.',
        ], '''
        temps = [18.5, 21.0, 19.5, 24.0, 22.5]
        print(len(temps), min(temps), max(temps), sum(temps))
        print("average:", round(sum(temps) / len(temps), 1))
        print(temps.index(24.0), temps.count(21.0))
        words = "the quick brown fox".split()
        print(words, len(words))
        print(", ".join(words))
        '''),
        page('Common mistakes', [
            '**`sum` needs numbers**: a list of number *strings* must be converted first.',
            '**`join` needs strings**: convert numbers with `str()` first.',
            '**`max([])` fails** on an empty list — check the list is not empty first.',
        ], '''
        numbers = ["3", "1", "2"]
        try:
            print(sum(numbers))
        except TypeError as error:
            print("TypeError:", error)
        print(sum([int(numbers[0]), int(numbers[1]), int(numbers[2])]))
        try:
            print(", ".join([1, 2, 3]))
        except TypeError as error:
            print("TypeError:", error)
        print(", ".join(["1", "2", "3"]))
        try:
            print(max([]))
        except ValueError as error:
            print("ValueError:", error)
        '''),
    ], [
        corey('W8KRzm-HUcc', 'Lists, tuples, and sets'),
        docs('library/stdtypes.html#sequence-types-list-tuple-range', 'sequence types: list, tuple, range'),
        rp('python-list', 'Python’s list data type'),
        w3('python_lists_methods', 'list methods'),
        cs50(2),
    ], search='python list functions len sum min max'),

    'for loops': extra([
        page('Worked example: tracing a loop', [
            'Read a loop like this: "for each name in names, do the indented lines". On the first pass `name` is `"Ada"`, then `"Lin"`, then `"Sam"`.',
            'The second loop prints the running total after every addition, so you can watch the accumulator grow step by step.',
            'Anything after the loop that is **not indented** runs once, after the last pass.',
        ], '''
        names = ["Ada", "Lin", "Sam"]
        for name in names:
            greeting = f"Hello, {name}!"
            print(greeting)
        print("Greeted", len(names), "people")

        total = 0
        for n in [5, 10, 15]:
            total += n
            print(f"added {n:>2}, total is now {total}")
        '''),
        page('Common mistakes', [
            '**Indentation decides what repeats.** An indented print runs every pass; an unindented one runs once at the end.',
            '**Changing the loop variable does not change the list.** `price = price * 2` only changes the temporary name. Build a new list instead.',
        ], '''
        prices = [3, 4, 5]
        total = 0
        for price in prices:
            total += price
            print("Total so far:", total)
        print("Final:", total)
        for price in prices:
            price = price * 2
        print(prices)
        doubled = []
        for price in prices:
            doubled.append(price * 2)
        print(doubled)
        '''),
    ], [
        corey('6iF8Xb7Z3wQ', 'Loops and iterations: for and while loops'),
        docs('tutorial/controlflow.html#for-statements', 'for statements'),
        rp('python-for-loop', 'Python for loops'),
        w3('python_for_loops', 'Python for loops'),
        cs50(2),
    ], search='python for loop tutorial beginners'),

    'Counting with range()': extra([
        page('Worked example: laps and countdowns', [
            '`range(3)` gives three numbers, 0, 1, and 2 — handy for "do this 3 times". Add 1 when you want to show human counting from 1.',
            'A negative step counts down. `print(..., end=" ")` keeps output on one line.',
            '`sum(range(1, 101))` adds the numbers 1 to 100 without any loop of your own.',
        ], '''
        for i in range(3):
            print("Lap", i + 1)
        for n in range(10, 0, -3):
            print(n, end=" ")
        print()
        print(sum(range(1, 101)))
        '''),
        page('Common mistakes', [
            '**The stop value is excluded**: `range(1, 5)` stops at 4. Use `range(1, 6)` to include 5.',
            '**Counting down needs a negative step**: `range(5, 1)` is empty.',
            '**`range(len(items))` works, but is rarely needed**: loop over the items directly, or use `enumerate` (coming in Intermediate Python).',
        ], '''
        print(list(range(1, 5)))
        print(list(range(1, 6)))
        print(list(range(5, 1)))
        print(list(range(5, 1, -1)))
        names = ["Ada", "Lin"]
        for i in range(len(names)):
            print(i, names[i])
        '''),
    ], [
        corey('6iF8Xb7Z3wQ', 'Loops and iterations: for and while loops'),
        docs('tutorial/controlflow.html#the-range-function', 'the range() function'),
        rp('python-range', 'Python range(): represent numerical ranges'),
        w3('python_for_loops', 'for loops and range()'),
        cs50(2),
    ], search='python range function explained'),

    'while loops': extra([
        page('Worked example: a guessing game', [
            'This loop keeps going **while** the secret has not been found and there are guesses left. Each pass reads one guess.',
            'Notice the two things every while loop needs: a condition at the top and something inside that eventually makes it false (`attempts += 1`, `found = True`).',
        ], '''
        secret = 7
        guesses = [3, 9, 7, 5]
        attempts = 0
        found = False
        while not found and attempts < len(guesses):
            guess = guesses[attempts]
            attempts += 1
            if guess == secret:
                found = True
                print(f"Guess {guess}: correct after {attempts} tries")
            else:
                print(f"Guess {guess}: no")
        '''),
        page('Common mistakes', [
            '**Forgetting to update** the variable in the condition makes an endless loop. If your program hangs, that is the first thing to check.',
            '**Overshooting**: a loop that subtracts 3 each time can jump past 0. Make sure the condition handles that (`> 0` rather than `!= 0`).',
        ], '''
        n = 0
        while n < 3:
            print("n is", n)
            n += 1
        print("after the loop n is", n)
        count = 10
        while count > 0:
            count -= 3
        print("ended at", count)
        '''),
    ], [
        corey('6iF8Xb7Z3wQ', 'Loops and iterations: for and while loops'),
        docs('tutorial/introduction.html#first-steps-towards-programming', 'first steps towards programming (a while loop)'),
        rp('python-while-loop', 'Python while loops'),
        w3('python_while_loops', 'Python while loops'),
        cs50(2),
    ], search='python while loop tutorial'),

    'break, continue, and loop patterns': extra([
        page('Worked example: searching a shelf', [
            'The first loop prints each item it checks and stops as soon as it finds the wanted one. The `else` runs only if the loop finished without `break`.',
            'The second loop uses `continue` to skip multiples of 3 and print the rest.',
        ], '''
        inventory = ["apple", "bread", "milk", "eggs"]
        wanted = "milk"
        for item in inventory:
            print("checking", item)
            if item == wanted:
                print("found it!")
                break
        else:
            print(wanted, "is not here")

        for n in range(1, 8):
            if n % 3 == 0:
                continue
            print(n, end=" ")
        print()
        '''),
        page('Common mistakes', [
            '**Putting `else` on the `if` instead of the `for`**: then "not found" prints for every non-matching item. The loop’s `else` lines up with `for`.',
        ], '''
        items = ["a", "b", "c"]
        for item in items:
            if item == "x":
                print("found")
                break
            else:
                print("not found")
        print("---")
        for item in items:
            if item == "x":
                print("found")
                break
        else:
            print("not found")
        '''),
    ], [
        corey('6iF8Xb7Z3wQ', 'Loops and iterations: for and while loops'),
        docs('tutorial/controlflow.html#break-and-continue-statements', 'break and continue statements'),
        rp('python-while-loop', 'Python while loops (break and continue)'),
        w3('python_while_loops', 'break and continue'),
        cs50(2),
    ], search='python break continue loop else'),

    'Defining functions': extra([
        page('Worked example: a receipt header', [
            'The function body runs **every time** you call it, and only then. Here the header is printed twice from two calls.',
            'If you later want a different header, you change it in one place — that is the main reason functions exist.',
        ], '''
        def print_receipt_header():
            print("=" * 24)
            print("      PYTHON CAFE")
            print("=" * 24)

        print_receipt_header()
        print("Tea               3.50")
        print_receipt_header()
        '''),
        page('Common mistakes', [
            '**Calling before defining**: the `def` line must run before the call, or you get a `NameError`.',
            '**Forgetting the parentheses**: `say_hi` without `()` just refers to the function and does nothing. `say_hi()` runs it.',
        ], '''
        try:
            say_hi()
        except NameError as error:
            print("NameError:", error)

        def say_hi():
            print("Hi!")

        say_hi
        print(callable(say_hi))
        say_hi()
        '''),
    ], [
        corey('9Os0o3wzS_I', 'Functions'),
        docs('tutorial/controlflow.html#defining-functions', 'defining functions'),
        rp('defining-your-own-python-function', 'Defining your own Python function'),
        w3('python_functions', 'Python functions'),
        cs50(0),
    ], search='python functions def tutorial'),

    'Parameters and return values': extra([
        page('Worked example: body mass index', [
            '`bmi` takes two inputs and **returns** a number. `category` takes that number and returns a word. Small functions like these can be combined.',
            'A function can contain several `return` statements; the first one that runs ends the function.',
        ], '''
        def bmi(weight_kg, height_m):
            return weight_kg / height_m ** 2

        def category(value):
            if value < 18.5:
                return "under"
            if value < 25:
                return "healthy"
            return "over"

        result = bmi(70, 1.75)
        print(round(result, 1), category(result))
        print(category(bmi(95, 1.8)))
        '''),
        page('Common mistakes', [
            '**Printing instead of returning**: the caller gets `None` and cannot calculate with it.',
            '**Wrong number of arguments** gives a `TypeError` that names the missing parameter.',
        ], '''
        def add(a, b):
            print(a + b)

        total = add(2, 3)
        try:
            print(total * 2)
        except TypeError as error:
            print("TypeError:", error)

        def add(a, b):
            return a + b

        print(add(2, 3) * 2)
        try:
            add(1)
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('9Os0o3wzS_I', 'Functions'),
        docs('tutorial/controlflow.html#defining-functions', 'defining functions'),
        rp('python-return-statement', 'The Python return statement'),
        w3('python_functions', 'arguments and return values'),
        cs50(0),
    ], search='python function parameters return values'),

    'Default and keyword arguments': extra([
        page('Worked example: ordering coffee', [
            'With defaults, the simplest call needs no arguments at all, and callers only mention what they want to change.',
            'Keyword arguments (`sugar=2`) can skip over parameters and make the call self-explanatory.',
        ], '''
        def make_coffee(size="medium", milk=True, sugar=0):
            parts = [size]
            if milk:
                parts.append("with milk")
            if sugar:
                parts.append(f"and {sugar} sugar")
            return " ".join(parts)

        print(make_coffee())
        print(make_coffee("large", sugar=2))
        print(make_coffee(milk=False))
        '''),
        page('Common mistakes', [
            '**Positional after keyword** is not allowed: `greet(greeting="Hi", "Ada")` is a `SyntaxError`.',
            '**A misspelled keyword** raises a `TypeError` naming the unexpected argument — a helpful message!',
        ], '''
        def greet(name, greeting="Hello"):
            return f"{greeting}, {name}"

        print(greet("Ada", greeting="Hi"))
        try:
            eval('greet(greeting="Hi", "Ada")')
        except SyntaxError as error:
            print("SyntaxError:", error.msg)
        try:
            greet("Ada", greting="Hi")
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('_JGmemuINww', 'Clarifying the issues with mutable default arguments'),
        docs('tutorial/controlflow.html#default-argument-values', 'default argument values'),
        docs('tutorial/controlflow.html#keyword-arguments', 'keyword arguments'),
        rp('python-optional-arguments', 'Using optional arguments when defining functions'),
        cs50(0),
    ], search='python default and keyword arguments'),

    'Scope and docstrings': extra([
        page('Worked example: a documented function', [
            '`VAT` is a global constant that the function can read. `gross` is created inside the function, so it only exists while the function runs.',
            'The docstring explains *what* the function does in one sentence. Your editor shows it whenever you use the function.',
        ], '''
        VAT = 0.2

        def price_with_vat(net):
            """Return net plus VAT, rounded to 2 decimal places."""
            gross = net * (1 + VAT)
            return round(gross, 2)

        print(price_with_vat(10))
        print(price_with_vat.__doc__)
        try:
            print(gross)
        except NameError as error:
            print("NameError:", error)
        '''),
        page('Common mistakes', [
            '**Assigning to a global inside a function**: `counter += 1` makes `counter` local, and it has no value yet, so Python raises an `UnboundLocalError`.',
            'The clean fix is not `global` but passing the value in and returning the new one.',
        ], '''
        counter = 0

        def increment():
            try:
                counter += 1
            except UnboundLocalError as error:
                print("UnboundLocalError:", error)

        increment()

        def increment(value):
            return value + 1

        counter = increment(counter)
        print(counter)
        '''),
    ], [
        corey('QVdf0LgmICw', 'Variable scope: the LEGB rule, global and nonlocal'),
        docs('tutorial/controlflow.html#documentation-strings', 'documentation strings'),
        rp('python-scope-legb-rule', 'Python scope and the LEGB rule'),
        rp('documenting-python-code', 'Documenting Python code'),
        w3('python_scope', 'Python scope'),
    ], search='python variable scope local global'),

    'Tuples and unpacking': extra([
        page('Worked example: unpacking records', [
            'Unpacking gives each part of a tuple a name in one line, which makes code read like a sentence.',
            '`first, *rest = ...` puts the first item in `first` and everything else in a list. `_` is a conventional name for a value you do not need.',
        ], '''
        point = (3, 4)
        x, y = point
        print("x =", x, "y =", y)
        first, *rest = [1, 2, 3, 4]
        print(first, rest)
        record = ("Ada", 36, "London")
        name, _, city = record
        print(name, "lives in", city)
        '''),
        page('Common mistakes', [
            '**`(5)` is not a tuple** — it is just 5 in brackets. A one-item tuple needs a comma: `(5,)`.',
            '**Unpacking needs the same number of names as items**, otherwise you get a `ValueError`.',
            '**Tuples cannot change**: create a new tuple instead.',
        ], '''
        not_a_tuple = (5)
        a_tuple = (5,)
        print(type(not_a_tuple).__name__, type(a_tuple).__name__)
        try:
            a, b = (1, 2, 3)
        except ValueError as error:
            print("ValueError:", error)
        point = (3, 4)
        moved = (point[0] + 1, point[1])
        print(moved)
        '''),
    ], [
        corey('W8KRzm-HUcc', 'Lists, tuples, and sets'),
        docs('tutorial/datastructures.html#tuples-and-sequences', 'tuples and sequences'),
        rp('python-tuple', 'Python’s tuple data type'),
        w3('python_tuples_unpack', 'unpack tuples'),
        w3('python_tuples', 'Python tuples'),
    ], search='python tuples and unpacking'),

    'Dictionaries': extra([
        page('Worked example: a student record', [
            'Dictionary values can be anything — numbers, strings, even lists. Keys are usually strings.',
            'Update a value with `+=`, add a new key with assignment, and ask for an optional key with `get()` and a default.',
        ], '''
        student = {"name": "Ada", "age": 36, "courses": ["maths", "python"]}
        print(student["name"])
        student["age"] += 1
        student["email"] = "ada@example.com"
        print(student.get("phone", "no phone"))
        print(list(student.keys()))
        print(len(student), "email" in student)
        '''),
        page('Common mistakes', [
            '**Missing keys** raise a `KeyError` with square brackets — use `get()` when a key may be missing.',
            '**`in` checks keys, not values.** Use `value in d.values()` for values.',
            '**Keys must be unchangeable** (strings, numbers, tuples). A list as a key raises a `TypeError`.',
        ], '''
        prices = {"tea": 3.5}
        try:
            print(prices["coffee"])
        except KeyError as error:
            print("KeyError:", error)
        print(prices.get("coffee", 0))
        print("tea" in prices, 3.5 in prices, 3.5 in prices.values())
        try:
            {["a", "b"]: 1}
        except TypeError as error:
            print("TypeError:", error)
        '''),
    ], [
        corey('daefaLgNkw0', 'Dictionaries, working with key-value pairs'),
        docs('tutorial/datastructures.html#dictionaries', 'dictionaries'),
        rp('python-dicts', 'Dictionaries in Python'),
        w3('python_dictionaries', 'Python dictionaries'),
        cs50(2),
    ], search='python dictionaries tutorial'),

    'Looping over dictionaries': extra([
        page('Worked example: a stock report', [
            'Looping over a dictionary gives you its **keys**. Use `.items()` to get key and value together — the most common choice.',
            '`sum(d.values())` adds up all the values without a loop.',
        ], '''
        inventory = {"apples": 5, "pears": 0, "plums": 12}
        for fruit in inventory:
            print("key:", fruit)
        for fruit, count in inventory.items():
            if count > 0:
                status = "in stock"
            else:
                status = "sold out"
            print(f"{fruit:<7} {count:>3}  {status}")
        print("Total items:", sum(inventory.values()))
        '''),
        page('Common mistakes', [
            '**Deleting keys while looping** over the same dictionary raises a `RuntimeError`. Loop over a copy of the keys, `list(d)`, instead.',
        ], '''
        stock = {"apples": 5, "pears": 0, "plums": 12}
        try:
            for fruit in stock:
                if stock[fruit] == 0:
                    del stock[fruit]
        except RuntimeError as error:
            print("RuntimeError:", error)
        stock = {"apples": 5, "pears": 0, "plums": 12}
        for fruit in list(stock):
            if stock[fruit] == 0:
                del stock[fruit]
        print(stock)
        '''),
    ], [
        corey('daefaLgNkw0', 'Dictionaries, working with key-value pairs'),
        docs('tutorial/datastructures.html#looping-techniques', 'looping techniques'),
        rp('iterate-through-dictionary-python', 'How to iterate through a dictionary'),
        w3('python_dictionaries_loop', 'loop dictionaries'),
        cs50(2),
    ], search='python loop through dictionary items'),

    'Sets': extra([
        page('Worked example: finding duplicates', [
            'Turning a list into a set removes duplicates instantly, so comparing the two lengths tells you how many repeats there were.',
            'To find *which* items repeat, remember what you have already seen in a set and note anything that shows up again.',
        ], '''
        emails = ["a@x.com", "b@x.com", "a@x.com", "c@x.com", "b@x.com"]
        unique = set(emails)
        print(len(emails), "emails,", len(unique), "unique")
        seen = set()
        duplicates = set()
        for e in emails:
            if e in seen:
                duplicates.add(e)
            seen.add(e)
        print(sorted(duplicates))
        '''),
        page('Common mistakes', [
            '**`{}` is an empty dictionary**, not a set. Use `set()`.',
            '**Sets have no positions**, so `s[0]` is a `TypeError`. Sort into a list if you need order.',
            '**`set("hello")` splits a string into letters.** Use `{"hello"}` for a set containing the word.',
        ], '''
        print(type({}).__name__, type(set()).__name__)
        s = {3, 1, 2}
        try:
            print(s[0])
        except TypeError as error:
            print("TypeError:", error)
        print(sorted(s)[0])
        print(sorted(set("hello")), {"hello"})
        '''),
    ], [
        corey('r3R3h5ly_8g', 'Sets: set methods and operations'),
        docs('tutorial/datastructures.html#sets', 'sets'),
        rp('python-sets', 'Sets in Python'),
        w3('python_sets', 'Python sets'),
    ], search='python sets tutorial union intersection'),

    'Reading error messages': extra([
        page('Worked example: following the trail', [
            'When one function calls another, an error deep inside travels back up through every caller. The traceback lists that path.',
            'The example prints the path in the same order a traceback does: the line at the top that started it, down to `average`, where the division by zero actually happened. The **last** entry is where to look first.',
        ], '''
        def average(values):
            return sum(values) / len(values)

        def report(values):
            return f"Average: {average(values)}"

        try:
            print(report([]))
        except ZeroDivisionError as error:
            step = error.__traceback__
            while step:
                print("  in", step.tb_frame.f_code.co_name, "line", step.tb_lineno)
                step = step.tb_next
            print(type(error).__name__ + ":", error)
        '''),
        page('Debugging habits', [
            '**Print what you have**: `print(value, type(value))` shows whether that "number" is really a string.',
            '**Use `repr()`** to reveal hidden spaces and newline characters.',
            '**Change one thing at a time** and run again. Small steps make bugs easy to find.',
        ], '''
        prices = ["4.5", "6"]
        print(prices, type(prices[0]))
        total = float(prices[0]) + float(prices[1])
        print("total:", total)
        line = "Ada \\n"
        print(repr(line), repr(line.strip()))
        '''),
    ], [
        corey('NIWwJbo-9_8', 'Using try/except blocks for error handling'),
        docs('tutorial/errors.html', 'errors and exceptions'),
        docs('library/exceptions.html#concrete-exceptions', 'the built-in exception types'),
        rp('python-traceback', 'Understanding the Python traceback'),
        cs50(3),
    ], search='how to read python traceback errors'),

    'Handling errors with try and except': extra([
        page('Worked example: a safe divide', [
            'This function handles two different problems with two `except` blocks, returns the result from `else` when everything worked, and reports in `finally` every time.',
            'Watch the order of the printed lines: `finally` runs even though the function is returning.',
        ], '''
        def safe_divide(a, b):
            try:
                result = a / b
            except ZeroDivisionError:
                print(f"  cannot divide {a} by zero")
                return None
            except TypeError:
                print(f"  {a!r} and {b!r} must be numbers")
                return None
            else:
                return round(result, 2)
            finally:
                print(f"  tried {a!r} / {b!r}")

        print(safe_divide(10, 4))
        print(safe_divide(1, 0))
        print(safe_divide("9", 3))
        '''),
        page('Common mistakes', [
            '**A bare `except:`** catches everything, including your own typos, and hides them. Name the errors you expect.',
            '**A huge try block** makes it unclear which line failed. Keep only the risky line inside `try`.',
        ], '''
        def parse(text):
            try:
                return int(text)
            except:
                return 0

        def parse_better(text):
            try:
                return int(text)
            except ValueError:
                return 0

        print(parse("12"), parse("abc"))
        print(parse_better("12"), parse_better("abc"))
        '''),
    ], [
        corey('NIWwJbo-9_8', 'Using try/except blocks for error handling'),
        corey('x3v9zMX1s4s', 'Duck typing and asking forgiveness, not permission'),
        docs('tutorial/errors.html#handling-exceptions', 'handling exceptions'),
        rp('python-exceptions', 'Python exceptions: an introduction'),
        w3('python_try_except', 'try … except'),
        cs50(3),
    ], search='python try except tutorial'),

    'Reading and writing files': extra([
        page('Worked example: a journal file', [
            'Writing: open with `"w"`, write each line followed by `"\\n"`. The `with` block closes the file for you.',
            'Reading: `read()` returns all the text at once (shown with `repr` so you can see the newlines), while looping over the file gives one line at a time.',
        ], '''
        lines = ["first entry", "second entry", "third entry"]
        with open("journal.txt", "w", encoding="utf-8") as file:
            for line in lines:
                file.write(line + "\\n")
        with open("journal.txt", encoding="utf-8") as file:
            text = file.read()
        print(repr(text))
        with open("journal.txt", encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                print(number, line.rstrip())
        '''),
        page('Common mistakes', [
            '**Reading a file that does not exist** raises `FileNotFoundError`.',
            '**`write()` does not add newlines** — add `"\\n"` yourself.',
            '**`"w"` erases the file** before writing. Use `"a"` to add to the end.',
        ], '''
        try:
            open("missing.txt", encoding="utf-8")
        except FileNotFoundError as error:
            print("FileNotFoundError:", error)
        with open("log.txt", "w", encoding="utf-8") as f:
            f.write("one")
            f.write("two")
        with open("log.txt", encoding="utf-8") as f:
            print(f.read())
        with open("log.txt", "w", encoding="utf-8") as f:
            f.write("fresh")
        with open("log.txt", encoding="utf-8") as f:
            print(f.read())
        '''),
    ], [
        corey('Uh2ebFW8OYM', 'File objects, reading and writing to files'),
        docs('tutorial/inputoutput.html#reading-and-writing-files', 'reading and writing files'),
        rp('read-write-files-python', 'Reading and writing files in Python'),
        w3('python_file_handling', 'file handling'),
        cs50(6),
    ], search='python read and write text files'),

    'Working with CSV and JSON': extra([
        page('Worked example: exporting data', [
            '`csv.DictWriter` writes a list of dictionaries as a table: a header row, then one row per dictionary.',
            '`json.dumps(data, indent=2)` turns nested Python data into nicely indented JSON text — the format used by almost every web API.',
        ], '''
        import csv
        import json

        people = [{"name": "Ada", "city": "London"}, {"name": "Lin", "city": "Taipei"}]
        with open("people.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["name", "city"])
            writer.writeheader()
            writer.writerows(people)
        with open("people.csv", encoding="utf-8") as file:
            print(file.read())
        settings = {"theme": "dark", "font_size": 14, "plugins": ["git", "lint"]}
        print(json.dumps(settings, indent=2))
        '''),
        page('Common mistakes', [
            '**Not everything converts to JSON**: tuples become lists, and sets cannot be stored at all (convert to a list first).',
            '**JSON needs double quotes.** Text with single quotes is not valid JSON.',
        ], '''
        import json

        print(json.dumps({"tags": ("a", "b")}))
        try:
            json.dumps({"items": {1, 2}})
        except TypeError as error:
            print("TypeError:", error)
        print(json.dumps({"items": sorted({2, 1})}))
        try:
            json.loads("{'name': 'Ada'}")
        except json.JSONDecodeError as error:
            print("JSONDecodeError:", error.msg)
        '''),
    ], [
        corey('q5uM4VKywbA', 'CSV module, read, parse, and write CSV files'),
        corey('9N6a-VLBa2I', 'Working with JSON data using the json module'),
        docs('library/csv.html', 'the csv module'),
        docs('library/json.html', 'the json module'),
        rp('python-csv', 'Reading and writing CSV files'),
        rp('python-json', 'Working with JSON data in Python'),
        cs50(6),
    ], search='python csv and json tutorial'),

    'Project: Gradebook report': extra([
        page('Plan before you code', [
            'Professional programmers rarely write a whole program top to bottom. They split it into small functions, each with one job, and test each one as they go.',
            'Here is the plan for the gradebook: **clean** one row → **load** all valid rows → **average** per student → turn an average into a **letter** → **print** the report → **save** a JSON summary.',
            'The example shows the skeleton: each function exists but does nothing yet (`...` is a placeholder). Fill them in one at a time, running your code after each.',
        ], '''
        def clean_row(row):
            ...

        def load(text):
            ...

        def averages(rows):
            ...

        def letter(average):
            ...

        print("Plan: clean -> load -> average -> letter -> report -> save")
        print(clean_row({"name": " ada "}), "<- not written yet")
        '''),
    ], [
        PY4E,
        corey('q5uM4VKywbA', 'CSV module, read, parse, and write CSV files'),
        docs('library/csv.html', 'the csv module'),
        rp('python-csv', 'Reading and writing CSV files'),
        CS50_FULL,
    ], search='python beginner project csv report'),
}
