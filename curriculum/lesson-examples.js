function example(title, text, code, output, variation, options = {}) {
  return { title, text, code, output, variation, ...options };
}

export const workedTopics = {
  1: [
    example('Turn a calculation into a script', [
      'A script runs from top to bottom. Assigning a name saves a value for a later line. The assignment itself does not print. In an interactive shell, a bare expression displays its value automatically, while a script needs an explicit call to print().',
      'A Python file ends in .py. To try this locally in an editor such as VS Code, save the example as study.py, open a terminal in that folder, and run python study.py. The Python extension can also run the open file with the selected interpreter. The browser workspace is ready to run the same code.',
      'Comments start with # outside a string. Use a comment to record why the calculation exists. Indentation groups statements inside blocks, so keep top-level statements aligned at the left edge.',
    ], '# Study plan: each session is 25 minutes.\nsessions = 3\nminutes = sessions * 25\nprint("Minutes:", minutes)', 'Minutes: 75',
    'Change the number of sessions to 4. Predict the result, run the script, and check which line produces the output.'),
  ],
  2: [
    example('Convert input before you calculate', [
      'A count from a form may arrive as text even when it looks numeric. Multiplying a string by an integer repeats the string. Convert the value with int() before using it as a whole number.',
      'Use descriptive names to keep units visible. The assignment on the second line unpacks two values into two names. The number of names must match the number of values. Comparing type names while learning can help explain unexpected results.',
      'Choose int() for whole-number text and float() for decimal text. int("3.5") raises ValueError because the text is not an integer literal. For money in a small example, storing cents as integers avoids rounding decimal prices prematurely.',
    ], 'raw_count = "3"\nprice_cents, delivery_cents = 275, 150\ncount = int(raw_count)\nprint(raw_count * 2)\nprint(count * price_cents + delivery_cents)', '33\n975',
    'Try the same example with "4". Then predict what happens with "three" and compare the error with your prediction.'),
  ],
  3: [
    example('Use division and comparisons for a packing decision', [
      'Floor division (//) tells you how many whole groups fit when both inputs are positive. The remainder (%) tells you what is left. The pair satisfies items == groups * box_size + leftover, which is a handy way to check your result.',
      'A comparison such as leftover > 0 produces a Boolean. With and, Python checks the second expression only when the first is true. Put the condition that protects a later calculation first when a divisor could be zero.',
      'Use parentheses to make the intention clear when mixing arithmetic and Boolean expressions. For negative numbers // rounds down, so -7 // 3 is -3.',
    ], 'items, box_size = 17, 5\ngroups = items // box_size\nleftover = items % box_size\nprint(groups, leftover)\nprint(box_size > 0 and leftover > 0)', '3 2\nTrue',
    'Change items to 15, then 2. Explain how each number changes the Boolean result.'),
  ],
  4: [
    example('Clean a label, slice it, and format the result', [
      'String methods return new strings. strip() removes leading and trailing whitespace. split("-") divides at hyphens, and unpacking names the pieces. The original input remains available if you need to display or log it.',
      'For a slice, the start position is included and the stop is excluded. Omitting the start or stop lets Python use the appropriate end of the string. A step of -1 reverses the sequence, while a step of 2 selects every second character.',
      'An f-string interpolates expressions in braces. A width such as :>6 pads the value to six characters on the left. Older code may use str.format() or % formatting for similar results.',
    ], 'raw = "  ROOM-031  "\nkind, number = raw.strip().split("-")\nprint(f"{kind.lower()} {number:>6}")\nprint(number[:2], number[::-1], number[::2])', 'room    031\n03 130 01',
    'Use the same program on "  HALL-159  ". Then change the slice so it gets the last two digits.'),
  ],
  5: [
    example('Edit a list without changing the original', [
      'Assignment such as revised = original makes both names point at the same list. To edit a separate top-level list, make a shallow copy with copy() or a full slice. Shared inner lists still need their own copies if you will edit them.',
      'insert() places an item before a position, pop() removes an item and returns it, and remove() removes the first matching value. del uses a position or a slice. clear() empties the same list object.',
      'sort() changes the list it is called on. sorted() builds a sorted list, which is useful when you want to keep the original order as well.',
    ], 'original = ["send", "pack", "label"]\nrevised = original.copy()\nrevised.insert(0, "check")\nremoved = revised.pop(1)\nprint(original)\nprint(revised, removed)\nprint(sorted(revised))', "['send', 'pack', 'label']\n['check', 'pack', 'label'] send\n['check', 'label', 'pack']",
    'Remove "label" by value and add "scan" at the end. Predict which list will show each change.'),
  ],
  6: [
    example('Replace an immutable record', [
      'A tuple keeps values in a fixed sequence. It supports indexing, slicing, membership, and unpacking, but assigning directly to a position raises TypeError. A one-item tuple needs a trailing comma.',
      'When several updates are easier to express as list operations, create a new list with list(), edit it, then build a new tuple with tuple(). For a single change, joining slices with + is another option.',
      'del can remove a name that refers to a tuple. It cannot remove a single item from the tuple itself. A tuple can still contain a mutable value, such as a list, so the immutability rule applies to the tuple’s item references.',
    ], 'position = ("A", 4, "window")\nrow, seat, kind = position\nmoved = position[:1] + (6,) + position[2:]\nprint(row, seat, kind)\nprint(position)\nprint(moved)', "A 4 window\n('A', 4, 'window')\n('A', 6, 'window')",
    'Create a new tuple in which the seat type is "aisle", then check that the original tuple still prints "window".'),
  ],
  7: [
    example('Compare two groups with set operations', [
      'Intersection finds shared members. Union finds everything in either group. A difference is directional. For A - B, keep the members of A that B does not contain. Symmetric difference keeps members that occur in exactly one group.',
      'A subset can include all of the members of a larger set without being equal to it. Disjoint sets share no members. Use these questions to describe relationships before choosing an operation.',
      'Set iteration has no guaranteed display order. Use sorted() when the output must be stable. Create an empty set with set(), since {} creates an empty dictionary.',
    ], 'morning = {"Bo", "Mina", "Jin"}\nevening = {"Mina", "Sora"}\nprint(sorted(morning & evening))\nprint(sorted(morning - evening))\nprint(sorted(morning ^ evening))\nprint({"Mina"} <= morning)', "['Mina']\n['Bo', 'Jin']\n['Bo', 'Jin', 'Sora']\nTrue",
    'Move Jin to the evening group as well. Predict the new intersection and symmetric difference.'),
  ],
  8: [
    example('Count repeated values with a dictionary', [
      'Each dictionary key is unique. To build a count, look up the old count, add one, and assign it back to the same key. get(key, 0) supplies a starting value when the key first appears.',
      'Square brackets are suitable when a key must be present. Missing keys raise KeyError. Membership, written key in counts, tests keys. Use counts.items() when you need both the key and its value.',
      'Dictionary views follow the dictionary as it changes. If a separate snapshot is needed, make a list from the view. To inspect counts alphabetically, pass the items view to sorted().',
    ], 'counts = {}\nfor room in ["A", "B", "A"]:\n    counts[room] = counts.get(room, 0) + 1\nprint(counts.get("C", 0))\nprint(sorted(counts.items()))', "0\n[('A', 2), ('B', 1)]",
    'Add another B and a C to the input. Predict the two lines before running the code.'),
  ],
  9: [
    example('Order conditions from narrowest to broadest', [
      'An if/elif/else chain selects the first true branch. When the rules overlap, put the more specific threshold first. Separate if statements can both run, which is useful for independent checks.',
      'The example handles negative scores first because they are invalid, then checks higher thresholds before lower ones. The last else catches the remaining valid range.',
      'Test a value immediately below a boundary, exactly at the boundary, and immediately above it. For a simple two-value choice, Python also supports value_if_true if condition else value_if_false.',
    ], 'for score in [-1, 59, 60, 89, 90]:\n    if score < 0 or score > 100:\n        result = "Invalid"\n    elif score >= 90:\n        result = "Distinction"\n    elif score >= 60:\n        result = "Pass"\n    else:\n        result = "Practice"\n    print(score, result)', '-1 Invalid\n59 Practice\n60 Pass\n89 Pass\n90 Distinction',
    'Add a "Merit" band for scores from 75 through 89. Test 74, 75, 89, and 90.'),
  ],
  10: [
    example('Control a while loop with break and continue', [
      'A while loop checks its condition before each pass. If the condition starts false, the body runs zero times. Identify the starting state, the condition, and the line that moves the state toward stopping.',
      'continue jumps back to the condition. In this program the count changes before any possible continue, so the skipped iteration still makes progress. break exits immediately and skips the loop’s else block.',
      'Move the update line below continue and the counter could get stuck on a skipped value. If a script appears stuck in the browser workspace, use Stop and recheck which lines update the condition.',
    ], 'count = 0\nwhile count < 6:\n    count += 1\n    if count == 2:\n        continue\n    if count == 5:\n        break\n    print(count)\nelse:\n    print("Finished normally")\nprint("After the loop")', '1\n3\n4\nAfter the loop',
    'Change the break condition to count == 7. Explain why the else block now runs, and which value is still skipped.'),
    example('Choose what a for loop receives', [
      'The name after for receives an item on each pass. Lists and tuples supply values in sequence, strings supply characters, dictionaries supply keys, and sets supply their unique members. Sets have no guaranteed display order.',
      'For dictionaries, use items() when you need both the key and the value. When you need positions as well as values, enumerate() supplies both. Looping directly over values usually saves unnecessary indexing.',
      'continue skips the rest of the current pass. break stops the entire loop. The order of checks and prints therefore affects whether the item that triggers a stop is printed.',
    ], 'for index, letter in enumerate("LAB"):\n    print(index, letter)\nrooms = {"A": 0, "B": 2, "C": 4}\nfor room, seats in rooms.items():\n    if seats == 0:\n        continue\n    print(room, seats)\n    break', '0 L\n1 A\n2 B\nB 2',
    'Set B’s seat count to zero. Predict which room is printed. Then remove break and try it with seats in both B and C.'),
    example('Use range to count forwards and backwards', [
      'range(stop) starts at zero. range(start, stop, step) starts at start and changes by step on each iteration, stopping before stop. The step must be nonzero. A positive step moves up and a negative step moves down.',
      'A range is an iterable that represents the values without building a list of them all. list(range(...)) is useful here for displaying short examples so you can see the difference between the arguments.',
    ], 'print(list(range(4)))\nprint(list(range(2, 9, 2)))\nprint(list(range(4, -1, -1)))\nprint(list(range(1, 4, -1)))', '[0, 1, 2, 3]\n[2, 4, 6, 8]\n[4, 3, 2, 1, 0]\n[]',
    'Write a range that produces 10, 7, 4, 1. Explain what stop value you chose and why 1 is included.'),
    example('Nest loops to build a grid', [
      'The inner loop runs for each item in the outer loop. Here the outer loop chooses a row, the inner loop makes its cells, and the print happens after the inner loop finishes.',
      'Reset the row accumulator inside the outer loop so each row starts empty. If you declare it above both loops, the previous row’s cells carry into the next row. A break in the inner loop exits only that inner loop.',
    ], 'for row in range(1, 3):\n    cells = []\n    for col in range(1, 4):\n        cells.append(str(row * col))\n    print(" ".join(cells))', '1 2 3\n2 4 6',
    'Add a third row and fourth column. Calculate the expected number of products and check that the last cell is 12.'),
    example('Use loop else to report an unsuccessful search', [
      'The else clause belongs to the loop and aligns with for or while. It runs when a for loop uses up its items, including an empty input. For while it runs when the condition becomes false. A break skips the else clause.',
      'pass is a no-op statement. It is useful when Python requires an indented body and you have not written it yet. Unlike continue, pass lets the next line in the same block run.',
    ], 'for target in ("blue", "green"):\n    for label in ("blue", "yellow"):\n        if label == target:\n            print("Found", target)\n            break\n        pass  # Placeholder for a later action.\n    else:\n        print("Missing", target)', 'Found blue\nMissing green',
    'Add "green" to the set of candidates in the inner loop. Predict the output for both searches.'),
  ],
  11: [
    example('Design a function that returns a reusable result', [
      'A parameter names an input in the function definition. An argument supplies its value in a call. Positional arguments are matched by order, while keyword arguments name their parameter. Defaults supply values for omitted arguments.',
      'Use return to hand a result back. A function that only prints has an implicit return value of None. Here the caller can print the returned price or use it in another calculation.',
      'A guard clause can return early for inputs you do not accept. Later, an exception can communicate failure more explicitly. This small example uses zero as a deliberate output for a quantity less than one.',
    ], 'def total_price(quantity, unit_price=4):\n    if quantity < 1:\n        return 0\n    return quantity * unit_price\n\nprint(total_price(3))\nprint(total_price(3, unit_price=6))\nprint(total_price(quantity=0))', '12\n18\n0',
    'Add a keyword argument for a delivery fee, then decide whether the guard should return zero or include the fee.'),
    example('Collect extra arguments and unpack a call', [
      '*args collects extra positional arguments into a tuple. **kwargs collects extra keyword arguments into a dictionary. The names args and kwargs are conventions. The single and double stars are what give them their behavior.',
      'At the call site, * opens an iterable into separate positional arguments, and ** opens a mapping into keyword arguments. If a key duplicates an argument already given for the same parameter, the call raises TypeError.',
    ], 'def report(name, *scores, **options):\n    prefix = options.get("prefix", "Score")\n    return f"{prefix} for {name}: {sum(scores)}"\n\nscores = [4, 6]\nconfig = {"prefix": "Total"}\nprint(report("Mina", *scores, **config))', 'Total for Mina: 10',
    'Call report with two positional scores and no options. Then pass a prefix keyword directly and compare the output.'),
  ],
  12: [
    example('Import functions with a clear source', [
      'import math binds the module name. Call math.ceil() so the reader can see where the function came from. A from import binds only the requested name, and as gives it an alias when useful.',
      'The standard library is available with Python. A project file such as conversion.py can also be imported as conversion, provided it can be found on Python’s import path. Avoid giving your files names such as math.py or random.py that might shadow a standard module.',
      'For small reproducible experiments, create a random.Random instance with a seed. A seed gives you a repeatable sequence and is useful for tests.',
    ], 'import math\nfrom statistics import mean as average\nfrom random import Random\n\nprint(math.ceil(7 / 3))\nprint(average([4, 6, 8]))\nprint(Random(12).random() == Random(12).random())', '3\n6\nTrue',
    'Change the second seed and predict whether the values will still match. Then import statistics as a module and adjust the call.'),
  ],
  13: [
    example('Translate between a loop and a comprehension', [
      'A comprehension describes a new list. Read the for clause to identify the input, the trailing if clause to see which values are kept, and the front expression to see what goes in the result.',
      'The loop and comprehension below perform the same operations. Keep the loop when you need to print diagnostics or maintain multiple pieces of state along the way.',
      'A short lambda can supply a one-expression function, for example a sorting key. When logic needs several steps or a name helps explain it, define a function with def.',
    ], 'values = [2, 5, 6, 9]\nloop = []\nfor value in values:\n    if value % 2 == 0:\n        loop.append(value ** 2)\ncompact = [value ** 2 for value in values if value % 2 == 0]\nprint(loop, compact)\nprint(sorted(["robot", "bee", "ant"], key=lambda word: (len(word), word)))', "[4, 36] [4, 36]\n['ant', 'bee', 'robot']",
    'Keep odd values and double them instead. Update both versions and check that their lists still agree.'),
  ],
  14: [
    example('Build a filter that remembers its threshold', [
      'A closure is a function that can still use values from the scope where it was created. Each call to above() creates a new predicate with its own threshold. A predicate is a function that returns a Boolean.',
      'filter() keeps items for which the predicate is truthy. map() transforms each item. They produce iterators, so list() collects their output for display. reduce() from functools combines items into a single value, optionally starting with an initial value.',
      'A decorator also takes a function and typically returns a replacement function. For reusable wrappers, functools.wraps() preserves metadata such as the original function name.',
    ], 'from functools import reduce\n\ndef above(limit):\n    def qualifies(value):\n        return value > limit\n    return qualifies\n\nchosen = list(filter(above(4), [2, 5, 6]))\ndoubled = list(map(lambda value: value * 2, chosen))\nprint(chosen, doubled)\nprint(reduce(lambda total, value: total + value, doubled, 0))', '[5, 6] [10, 12]\n22',
    'Try a threshold of 10. Explain why the final line can still produce a number from an empty list.'),
  ],
  15: [
    example('Read error types before deciding what to fix', [
      'Read the final traceback line for the exception type and message, then look at the closest line of your own code above it. Start by inspecting the actual values on that line instead of changing several things at once.',
      'TypeError often means the operation does not accept the given type. ValueError means the type is accepted, but the particular value is unsuitable. IndexError is an invalid sequence position, while KeyError is a missing mapping key.',
      'The example catches errors only so you can compare their names in one run. When debugging a real failure, read the original traceback as well. Run a small success case after you fix the inputs.',
    ], 'for operation in [lambda: int("eight"), lambda: "8" + 2, lambda: [8][1], lambda: {"room": 8}["seat"]]:\n    try:\n        print(operation())\n    except (ValueError, TypeError, IndexError, KeyError) as error:\n        print(type(error).__name__)', 'ValueError\nTypeError\nIndexError\nKeyError',
    'Correct each expression so it runs without an exception. Then write one example of a ZeroDivisionError and identify the failing operation.'),
  ],
  16: [
    example('Parse a date, move a deadline, and format it', [
      'Use strptime() to turn text in a known format into a datetime. The format string tells Python where to find each part. strftime() does the reverse. It formats a date or time as text for people or another system.',
      'Subtracting two dates gives a timedelta. Adding a timedelta moves a date by elapsed days even if it crosses a month boundary. For a calendar-only value, use date. When representing an actual event time, use a timezone-aware datetime so comparisons have a clear meaning.',
    ], 'from datetime import datetime, timedelta\n\nstart = datetime.strptime("2026-01-30", "%Y-%m-%d").date()\ndue = start + timedelta(days=4)\nprint(due.strftime("%d/%m/%Y"))\nprint((due - start).days)', '03/02/2026\n4',
    'Move the start to 2028-02-28 and add two days. Predict the due date before running.'),
  ],
  17: [
    example('Keep validation focused and report the row number', [
      'Put the smallest operation likely to fail inside try. Catch ValueError for text that cannot become a whole number. If you catch every exception, a programming mistake unrelated to the input can masquerade as a bad row.',
      'enumerate(values, start=1) produces each row number with its value. An else clause runs after try succeeds, so code inside else does not get caught by that except. finally is useful for cleanup that must happen on both paths.',
      'zip() pairs items from iterables in corresponding positions. It stops at the shortest iterable by default, so check lengths or use strict=True when unequal lengths indicate a mistake.',
    ], 'values = ["7", "unknown", "11"]\naccepted = []\nfor row, raw in enumerate(values, start=1):\n    try:\n        value = int(raw)\n    except ValueError:\n        print(f"Row {row} could not be read.")\n    else:\n        accepted.append(value)\nprint(list(zip(["A", "B"], accepted, strict=True)))', "Row 2 could not be read.\n[('A', 7), ('B', 11)]",
    'Add a third valid row. See how strict pairing exposes the mismatch, then add a matching label.'),
  ],
  18: [
    example('Validate a pattern and redact a field', [
      'A character class such as [A-Z] matches one letter in that range. A quantifier such as {2} repeats the immediately preceding part. The plus sign means one or more repetitions, * means zero or more, and ? makes a part optional.',
      'Use a raw string for patterns with backslashes. A dot matches almost any character, while an escaped dot matches the actual punctuation. fullmatch() checks the entire value, whereas search() locates a match within a larger value.',
      'Use sub() to replace matches and findall() to gather them. Choose only the characters you intend to select, especially when a space or other separator should delimit a field.',
    ], 'import re\n\nmessage = "room=C12 code=9842"\nprint(bool(re.fullmatch(r"[A-Z][0-9]{2}", "C12")))\nprint(re.findall(r"[A-Z][0-9]{2}", message))\nprint(re.sub(r"code=[0-9]+", "code=hidden", message))', "True\n['C12']\nroom=C12 code=hidden",
    'Adjust the room pattern so it accepts either two or three digits. Test C1, C12, and C120.'),
  ],
  19: [
    example('Write a JSON file and read it back', [
      'Use with open(...) so Python closes the file when the block ends, even if an exception occurs. Mode w replaces existing contents. Mode a adds to the end. Use a known filename in your own project, and use UTF-8 for predictable text encoding.',
      'json.dump() writes a Python value as JSON to an open file. json.load() reads JSON back and creates Python values. dumps() and loads() work with strings. A Python dictionary normally becomes a JSON object, and True becomes true.',
      'CSV stores rows and columns as text, Excel sheets store workbook data, and XML stores nested elements. Choose the corresponding parser. Changing a filename extension does not convert the actual file format.',
    ], 'import json\n\nreading = {"room": "A", "open": True}\nwith open("room.json", "w", encoding="utf-8") as handle:\n    json.dump(reading, handle)\nwith open("room.json", encoding="utf-8") as handle:\n    restored = json.load(handle)\nprint(restored["room"], restored["open"])', 'A True',
    'Add a list of seat numbers to the original reading. Print the first seat after loading the file back.'),
    example('Read CSV rows with a predictable schema', [
      'A CSV value can contain a separator if it is quoted, so splitting a line at every comma can break real data. csv.DictReader reads the first row as column names and yields a dictionary for each row.',
      'CSV fields arrive as strings. Convert fields at the boundary, and decide what to do when a field is empty or contains unexpected text. When opening a real CSV file for this module, pass newline="" so the CSV parser can handle line endings.',
    ], 'import csv\nfrom io import StringIO\n\nsample = \'name,seats\\n"STEM, A",8\\nArts,12\\n\'\nrows = list(csv.DictReader(StringIO(sample)))\nprint(rows[0]["name"])\nprint(sum(int(row["seats"]) for row in rows))', 'STEM, A\n20',
    'Add a row with a missing seat count. Add a rule that skips the empty value while keeping valid counts.'),
  ],
  20: [
    example('Install, inspect, and record a dependency', [
      'The command python -m pip runs pip through that Python interpreter. Check pip’s path first so you can tell which environment you are changing. An import name may differ from the distribution name used for installation.',
      'Use pip show to inspect one installed distribution and pip list to view the environment. pip freeze writes a record of installed versions. Run it in a project environment to avoid capturing unrelated packages.',
      'A requirements file lets a teammate recreate the dependencies. Install it with python -m pip install -r requirements.txt. If a package is unnecessary, remove it from the project’s dependency list and uninstall it from the project environment.',
    ], 'python -m pip --version\npython -m pip install requests\npython -m pip show requests\npython -m pip freeze > requirements.txt',
    undefined, 'Run these commands in a disposable project environment. Compare what pip show reports with the line in requirements.txt.', { language: 'shell' }),
  ],
  21: [
    example('Protect an object’s state with a method', [
      'A class defines behavior and a place to initialize each object. __init__ receives the new instance as self. Assign attributes on self to keep each instance’s state separate.',
      'A method can check a rule before it changes state. In this example, borrow() refuses the operation when the shelf is empty. Returning a Boolean lets the caller choose how to report the result.',
      'A subclass may override a method by defining the same name. Use super() to call the parent version when you want to extend existing behavior. A default parameter supplies a value at construction time, while an attribute written inside __init__ belongs to that object.',
    ], 'class Shelf:\n    def __init__(self, books=1):\n        self.books = books\n\n    def borrow(self):\n        if self.books == 0:\n            return False\n        self.books -= 1\n        return True\n\nsmall = Shelf()\nlarge = Shelf(5)\nprint(small.borrow(), small.borrow())\nprint(small.books, large.books)', 'True False\n0 5',
    'Add a return_book() method and test the sequence borrow, return, borrow. Verify the second shelf is unchanged.'),
  ],
  22: [
    example('Create records from a saved HTML fragment', [
      'Save a small representative fragment while learning a page’s structure. Parse that fixture before adding any network request. This makes it easier to tell whether an error comes from the parser or the request.',
      'Beautiful Soup can select elements with CSS selectors. Read plain text with get_text(strip=True), and attributes with get(). A missing optional element should not crash the whole extraction.',
      'When you move on to a site you can access for your project, separate the fetch from the parsing function. Check the response status and use a timeout. Prefer a documented API when the site offers one.',
    ], 'from bs4 import BeautifulSoup\n\nhtml = """<ul>\n<li class="room" data-id="A12">Study room</li>\n<li class="room">Meeting room</li>\n</ul>"""\nsoup = BeautifulSoup(html, "html.parser")\nfor item in soup.select("li.room"):\n    print(item.get("data-id", "unknown"), item.get_text(strip=True))', 'A12 Study room\nunknown Meeting room',
    'Add a list item with a different class. Predict whether it is included and explain which part of the selector controls that.',
    { local: true, language: 'Python · install beautifulsoup4 locally' }),
  ],
  23: [
    example('Verify that you are using the project’s interpreter', [
      'A virtual environment gives a project its own package installation directory. Create it from the Python version the project expects. Activation adjusts the shell’s PATH, and another terminal needs its own activation.',
      'You can invoke the environment interpreter directly even without activation. The Windows path is .venv\\Scripts\\python.exe, and the macOS or Linux path is .venv/bin/python. Print sys.executable to see what actually ran.',
      'Share a requirements file and recreate the environment on another machine. The .venv directory itself is generated for a particular interpreter and platform.',
    ], '# Windows PowerShell, from your project folder\npython -m venv .venv\n.\\.venv\\Scripts\\python.exe -c "import sys; print(sys.executable)"\n.\\.venv\\Scripts\\python.exe -m pip --version',
    undefined, 'Run the same sys.executable check with your ordinary python command and compare both paths.', { language: 'PowerShell' }),
  ],
  24: [
    example('Use array shape and axes to explain a calculation', [
      'A NumPy array stores items with a dtype. A 2-D array has an axis for rows and one for columns. The shape describes the number of positions along each axis, and size gives the total number of elements.',
      'An elementwise operation acts on each element. For reductions, axis=0 removes the row axis and therefore produces one result per column. axis=1 removes the column axis and produces one result per row.',
      'A Boolean mask selects the entries where a condition holds. An ordinary mean will propagate a NaN, while nanmean ignores missing entries represented by NaN. Be explicit about whether missing values should be skipped.',
    ], 'import numpy as np\n\ngrid = np.array([[1, 2, 3], [4, 5, 6]])\nprint(grid.shape, grid.size)\nprint(grid.sum(axis=0).tolist())\nprint(grid.sum(axis=1).tolist())\nprint(grid[grid > 3].tolist())\nprint(np.nanmean([2, np.nan, 6]))', '(2, 3) 6\n[5, 7, 9]\n[6, 15]\n[4, 5, 6]\n4.0',
    'Add a third row and predict how many results each axis will produce before checking the values.',
    { packages: ['numpy'] }),
    example('Distinguish elementwise products from matrix products', [
      'For two arrays of the same shape, * multiplies values at matching positions. The @ operator performs matrix multiplication. It combines the columns of the first matrix with the rows of the second, so the two inner dimensions must agree.',
      'When reshaping, the total number of elements must stay the same. Arrays can be generated without typing each element, for example arange(1, 5) creates the integers from one through four.',
    ], 'import numpy as np\n\na = np.arange(1, 5).reshape(2, 2)\nb = np.array([[2, 0], [0, 3]])\nprint((a * b).tolist())\nprint((a @ b).tolist())', '[[2, 0], [0, 12]]\n[[2, 6], [6, 12]]',
    'Replace b with the identity matrix and compare both results. Which operation returns a unchanged?',
    { packages: ['numpy'] }),
  ],
  25: [
    example('Clean, filter, and summarize a DataFrame', [
      'A DataFrame stores labelled rows and columns. Select one column and Pandas gives you a Series. Inspect the data before calculating. Text that looks like a number can otherwise produce errors or misleading sorts.',
      'to_numeric(..., errors="coerce") changes unusable values to missing values. The comparison used below excludes the missing entry. With loc, pass a row mask and explicitly list the columns you need.',
      'Grouping combines rows with a shared key, such as a room name. Sort the final results when the reporting order matters, and choose an aggregation that answers your question.',
    ], 'import pandas as pd\n\nrows = pd.DataFrame({"room": ["A", "B", "A", "B"], "seats": ["8", "bad", "10", "4"]})\nrows["seats"] = pd.to_numeric(rows["seats"], errors="coerce")\nselected = rows.loc[rows["seats"] >= 5, ["room", "seats"]]\nprint(selected.index.tolist())\nprint(selected.groupby("room")["seats"].sum().to_dict())', "[0, 2]\n{'A': 18.0}",
    'Change the threshold to 4 and predict which group will appear. Decide how you would report the number of invalid rows.',
    { packages: ['pandas'] }),
  ],
  26: [
    example('Connect a route, a template, and a local test', [
      'A route maps a URL path and method to a view function. A Flask view can pass a value into a Jinja template using render_template(). Create templates inside the templates folder and place CSS or images in static. url_for() can build their URLs.',
      'Template inheritance lets child pages share a layout. In a real project, put the site navigation in a base template and override just the main content block. The example uses an in-memory template so the route can be tested in one file.',
      'Flask’s test client simulates a request without starting a listening server. This is a quick way to confirm that a route exists and passes the expected value to the page. Record dependencies before deploying, and use the start command required by your host.',
    ], 'from flask import Flask, render_template_string\n\napp = Flask(__name__)\n\n@app.route("/reading/<int:value>")\ndef reading(value):\n    return render_template_string("<h1>Reading: {{ number }}</h1>", number=value)\n\nwith app.test_client() as client:\n    response = client.get("/reading/8")\n    print(response.status_code)\n    print(response.get_data(as_text=True))', '200\n<h1>Reading: 8</h1>',
    'Try /reading/abc with the client, then explain how the int route converter affects the response.',
    { local: true, language: 'Python · install Flask locally' }),
  ],
  27: [
    example('Filter, sort, and project MongoDB documents', [
      'MongoDB groups documents into collections. A filter identifies the documents you want, and a projection chooses which fields to return. Use sort before limit so the top results follow a meaningful order.',
      'A URI tells PyMongo where to connect. Use a local classroom database or a dedicated test database, and read a real connection string from the environment. In Flask, establish the client in the application and reuse it across requests.',
      'Use the narrowest filter for an update or delete and check the returned counts. A call with an empty filter can affect more documents than intended. This example only queries a disposable classroom collection.',
    ], 'from pymongo import MongoClient\n\nwith MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000) as client:\n    collection = client.practice_lab.readings\n    query = {"active": True}\n    fields = {"_id": 0, "sensor": 1, "value": 1}\n    for row in collection.find(query, fields).sort("value", -1).limit(2):\n        print(row)', undefined,
    'Seed your local practice collection with two active readings and one inactive reading. Verify that the inactive document is excluded and the highest value prints first.',
    { local: true, language: 'Python · PyMongo and a local MongoDB server' }),
  ],
  28: [
    example('Read a request and check its JSON response', [
      'An HTTP request names a method and a target. A response provides a status code, headers, and an optional body. Content-Type describes how to interpret the body, while the status tells you whether the request succeeded.',
      'For a resource, document expected fields, data types, and error responses as part of the API contract. A client can check that it received a successful status and JSON before using a field. A valid JSON error response still means the operation failed.',
      'Use GET to retrieve a representation, POST when sending data for server processing, PUT to replace the representation at a known target, and DELETE to request removal. This exercise inspects an offline fixture.',
    ], 'import json\n\nstatus = 200\ncontent_type = "application/json"\nbody = \'{"rows": 3}\'\nif 200 <= status < 300 and content_type == "application/json":\n    result = json.loads(body)\n    print(result["rows"])\nelse:\n    print("Could not read a successful JSON response.")', '3',
    'Set status to 404 and use a JSON error body. Explain why the client takes a different branch even though the body is still JSON.'),
  ],
  29: [
    example('Filter a FastAPI collection with a query parameter', [
      'A query parameter comes after the question mark in a URL. The URL /rooms?minimum=8 asks for the same collection with a filter. FastAPI treats a simple typed function parameter that is absent from the route path as a query parameter.',
      'A default lets clients omit the filter. Query(ge=0) sets a lower bound, and the int annotation requires a whole number. Invalid input receives 422. An empty list is a successful result when no records match.',
      'Install "fastapi[standard]" before running this example locally. Test the default, the boundary, and an invalid value.',
    ], 'from typing import Annotated\nfrom fastapi import FastAPI, Query\nfrom fastapi.testclient import TestClient\n\napp = FastAPI()\nrooms = [{"name": "Studio", "seats": 5}, {"name": "Lab", "seats": 8}]\n\n@app.get("/rooms")\ndef list_rooms(minimum: Annotated[int, Query(ge=0)] = 0):\n    return [room for room in rooms if room["seats"] >= minimum]\n\nwith TestClient(app) as client:\n    print(len(client.get("/rooms").json()))\n    print(client.get("/rooms?minimum=8").json()[0]["name"])\n    print(client.get("/rooms?minimum=-1").status_code)', '2\nLab\n422',
    'Check what the API returns for minimum=9. Add an optional upper limit for the number of results.',
    { local: true, language: 'Python · install fastapi[standard] locally' }),
  ],
  30: [
    example('Test a small capstone from input to result', [
      'Start with a problem you can check by hand. Define the input shape, what the result should include, and what should happen on empty or invalid input. Implement the calculation in a function, then keep parsing and display outside it.',
      'A fixture is a small, predictable set of inputs. Use it to test the normal case, an empty case, and an invalid case. An assertion compares behavior with an expectation. Avoid relying on assertions alone to validate production inputs, because Python can run with assertions disabled.',
      'When sharing the capstone, include a short description, one command to run it, and sample input and output. Ask a classmate to follow the instructions and note where they get stuck.',
    ], 'def total_seats(rows):\n    return sum(row["seats"] for row in rows if row["seats"] >= 0)\n\nfixture = [{"seats": 4}, {"seats": -1}, {"seats": 6}]\nassert total_seats(fixture) == 10\nassert total_seats([]) == 0\nassert total_seats([{"seats": -2}]) == 0\nprint("All three checks passed.")', 'All three checks passed.',
    'Add a test for a missing seats field. Decide whether your capstone should skip the record, report it, or stop with an error. Then make the test express your rule.'),
  ],
};
