"""Placement test: two questions for each chapter of Python Fundamentals and Intermediate Python.

Each entry is (chapter title, question, correct, [wrong, wrong, wrong], explanation[, code]).
When code is given, build.py runs it and its output must equal the correct answer. A chapter is
skipped only when both of its questions, and those of every earlier chapter, are right.
"""

from textwrap import dedent

OUTPUT = 'What does this print?'


def prints(chapter, code, correct, wrong, explanation):
    return (chapter, OUTPUT, correct, wrong, explanation, dedent(code).strip('\n'))


PLACEMENT = [
    # ---------- Python Fundamentals ----------
    prints('Hello, Python', '''
        boxes = 17
        print(boxes // 5, boxes % 5)
    ''', '3 2', ['3.4 2', '3 5', '2 3'],
           '`//` is whole-number division and `%` is the remainder: 17 is three groups of 5 with 2 left over.'),
    prints('Hello, Python', '''
        price = 4
        total = price * 3
        price = 10
        print(f"Total: {total}")
    ''', 'Total: 12', ['Total: 30', 'Total: {total}', 'Total: price * 3'],
           '`total` got its value when the line ran. Changing `price` later does not change it.'),

    prints('Strings', '''
        word = "planet"
        print(word[1:4], word[-1])
    ''', 'lan t', ['pla t', 'lane t', 'plan e'],
           'Counting starts at 0 and the end of a slice is left out. `-1` is the last character.'),
    prints('Strings', '''
        name = "  Ada  "
        name.strip()
        print(len(name), "a" in name.lower())
    ''', '7 True', ['3 True', '7 False', '3 False'],
           'Strings never change. `strip()` returns a new string, and here nobody stored it.'),

    prints('Making decisions', '''
        score = 75
        if score >= 50:
            print("pass")
        elif score >= 70:
            print("merit")
        else:
            print("fail")
    ''', 'pass', ['merit', 'pass merit', 'fail'],
           'Only the first true branch runs, and 75 is already at least 50.'),
    prints('Making decisions', '''
        name = ""
        tickets = 0
        print(name or "guest", tickets > 0 and not name)
    ''', 'guest False', ['guest True', 'True False', 'guest 0'],
           'An empty string counts as false, so `or` gives `"guest"`. `tickets > 0` is `False`, so the `and` is `False`.'),

    prints('Lists', '''
        first = [3, 1, 2]
        second = first
        second.append(9)
        print(len(first), first[0])
    ''', '4 3', ['3 3', '4 1', '3 9'],
           '`second = first` does not copy the list. Both names refer to the same list.'),
    prints('Lists', '''
        numbers = [3, 1, 2]
        result = numbers.sort()
        print(result, numbers)
    ''', 'None [1, 2, 3]', ['[1, 2, 3] [3, 1, 2]', '[1, 2, 3] [1, 2, 3]', 'None [3, 1, 2]'],
           '`sort()` changes the list itself and returns `None`. `sorted()` returns a new list.'),

    prints('Loops', '''
        total = 0
        for number in range(2, 10, 3):
            total += number
        print(total)
    ''', '15', ['26', '7', '10'],
           '`range(2, 10, 3)` gives 2, 5, and 8. The stop value is never included.'),
    prints('Loops', '''
        for number in [4, 7, 10, 13]:
            if number % 2:
                continue
            if number > 8:
                break
            print(number, end=" ")
        print("end")
    ''', '4 end', ['4 10 end', '7 end', '4 7 end'],
           '`continue` skips the odd numbers and `break` leaves the loop at 10, before it is printed.'),

    prints('Functions', '''
        def double(number):
            number * 2

        result = double(4)
        print(result)
    ''', 'None', ['8', '4', 'double(4)'],
           'The function calculates a value but never returns it. A function without `return` gives `None`.'),
    prints('Functions', '''
        count = 1

        def add(step=2):
            count = 10
            return count + step

        print(add(), count)
    ''', '12 1', ['12 10', '3 1', '12 12'],
           'Assigning `count` inside the function creates a separate local variable. The outer one stays 1.'),

    prints('Tuples, dictionaries, and sets', '''
        stock = {"tea": 3}
        stock["milk"] = stock.get("milk", 0) + 1
        stock["tea"] += 1
        print(stock)
    ''', "{'tea': 4, 'milk': 1}", ["{'tea': 3, 'milk': 1}", "{'tea': 4, 'milk': 0}", "{'milk': 1, 'tea': 4}"],
           '`get` returns the default 0 for a missing key. New keys go at the end.'),
    prints('Tuples, dictionaries, and sets', '''
        first, *rest = (5, 6, 6, 7)
        print(first, len(set(rest)))
    ''', '5 2', ['5 3', '5 4', '(5,) 2'],
           '`*rest` collects the remaining values, `[6, 6, 7]`, and a set keeps each value once.'),

    prints('Errors and files', '''
        try:
            number = int("12a")
            print("A", end=" ")
        except ValueError:
            print("B", end=" ")
        else:
            print("C", end=" ")
        finally:
            print("D")
    ''', 'B D', ['A B D', 'B C D', 'B'],
           '`int("12a")` raises `ValueError`, so the rest of `try` is skipped. `else` runs only without an error; `finally` always runs.'),
    ('Errors and files', 'A file already holds important notes. Which call adds a line without deleting them?',
     'open("notes.txt", "a")', ['open("notes.txt", "w")', 'open("notes.txt", "r")', 'open("notes.txt", "x")'],
     'Mode `"a"` appends at the end. Mode `"w"` empties the file first, `"r"` cannot write, and `"x"` fails when the file exists.'),

    # ---------- Intermediate Python ----------
    prints('Pythonic iteration', '''
        names = ["Kim", "Alexander", "Jo"]
        print([len(name) for name in names if len(name) > 2])
    ''', '[3, 9]', ['[3, 9, 2]', "['Kim', 'Alexander']", '[9]'],
           'The condition keeps names longer than 2 letters, and the first part says what to collect: their lengths.'),
    prints('Pythonic iteration', '''
        words = ["pear", "fig", "apple"]
        print(sorted(words, key=len)[0], any(len(word) > 5 for word in words))
    ''', 'fig False', ['apple False', 'fig True', 'apple True'],
           '`key=len` sorts by length, so the shortest comes first. No word has more than 5 letters.'),

    prints('Modules and the standard library', '''
        from collections import Counter

        votes = Counter(["red", "blue", "red"])
        print(votes["red"], votes["green"])
    ''', '2 0', ['2 None', '2 1', '1 0'],
           'A `Counter` counts each value, and a value it has not seen counts as 0 instead of raising an error.'),
    prints('Modules and the standard library', '''
        from datetime import date, timedelta

        due = date(2026, 2, 27) + timedelta(days=3)
        print(due.isoformat())
    ''', '2026-03-02', ['2026-02-30', '2026-03-03', '2026-03-01'],
           '2026 is not a leap year, so February has 28 days. Three days after the 27th is 2 March.'),

    prints('Classes and objects', '''
        class Basket:
            items = []

            def add(self, item):
                self.items.append(item)

        first = Basket()
        second = Basket()
        first.add("tea")
        print(len(second.items))
    ''', '1', ['0', '2', 'None'],
           '`items` belongs to the class, so every basket shares one list. Create it in `__init__` to give each basket its own.'),
    prints('Classes and objects', '''
        class Animal:
            def speak(self):
                return "..."

        class Dog(Animal):
            def speak(self):
                return super().speak() + "Woof"

        print(Dog().speak())
    ''', '...Woof', ['Woof', '...', 'Woof...'],
           '`super().speak()` calls the version from `Animal`, and `Dog` adds its own text after it.'),

    prints('Functions in depth', '''
        def report(*args, **kwargs):
            return len(args), sorted(kwargs)

        print(report(1, 2, unit="kg", code=7))
    ''', "(2, ['code', 'unit'])", ["(4, [])", "(2, ['kg', 7])", "(3, ['code'])"],
           '`*args` collects the positional values and `**kwargs` the named ones. Looping over a dictionary gives its keys.'),
    prints('Functions in depth', '''
        def twice(function):
            def wrapper(number):
                return function(function(number))
            return wrapper

        @twice
        def add_three(number):
            return number + 3

        print(add_three(1))
    ''', '7', ['4', '8', '10'],
           '`@twice` replaces `add_three` with `wrapper`, which calls the original function two times: 1 + 3 + 3.'),

    prints('Iterators, generators, and context managers', '''
        def numbers():
            yield 1
            yield 2
            yield 3

        values = numbers()
        next(values)
        print(sum(values), sum(values))
    ''', '5 0', ['6 6', '5 5', '6 0'],
           '`next` uses up the 1, the first `sum` uses up the rest, and an exhausted generator has nothing left.'),
    prints('Iterators, generators, and context managers', '''
        from contextlib import contextmanager

        @contextmanager
        def room():
            print("open", end=" ")
            yield
            print("close")

        with room():
            print("work", end=" ")
    ''', 'open work close', ['open close work', 'work open close', 'open work'],
           'Code before `yield` runs on entry, then the `with` block, and then the code after `yield`.'),

    prints('Working with text', r'''
        import re

        text = "A12, B7, C305"
        print(re.findall(r"[A-Z]\d{2,}", text))
    ''', "['A12', 'C305']", ["['A12', 'B7', 'C305']", "['A12', 'C30']", "['12', '305']"],
           r'`\d{2,}` needs at least two digits, so `B7` does not match, and it takes as many digits as it can.'),
    prints('Working with text', '''
        word = "café"
        print(len(word), len(word.encode("utf-8")))
    ''', '4 5', ['4 4', '5 5', '5 4'],
           'The word has 4 characters, but UTF-8 stores `é` in two bytes.'),
]
