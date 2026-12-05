export const lessons1 = {
  "1": [
    {
      "title": "Why Python and where to run it",
      "text": [
        "Python is a general-purpose language used for tasks such as organizing files, analyzing data, and building web services. A short program can automate the same calculation you would otherwise repeat by hand. In this course you will progress from running one expression to writing complete programs.",
        "The practice runner can evaluate the browser examples without a local installation. For a local workspace, install Python 3 from python.org and verify the interpreter in a terminal. On Windows, try `py --version` if `python --version` does not find Python. On macOS or Linux, the command is commonly `python3 --version`. A version check should report Python 3."
      ],
      "code": "python --version",
      "language": "shell",
      "local": true
    },
    {
      "title": "The interactive shell and script files",
      "text": [
        "Start the interactive shell by entering `python`, `py`, or `python3` in your terminal. The `>>>` prompt is supplied by the shell. Try typing `7 * 6` at that prompt to see its value immediately. `exit()` ends the session.",
        "A script is a text file ending in `.py`. Create `greeting.py` in an editor such as Visual Studio Code, save your changes, then run `python greeting.py` from that folder. The Python extension for VS Code offers interpreter selection and a run button. In a script, a bare calculation does not display its result. Use `print()` to make the result visible."
      ],
      "code": "greeting = 'Welcome to the lab!'\nscore = 7 * 6\nprint(greeting)\nprint(score)",
      "output": "Welcome to the lab!\n42",
      "check": [
        "Why use print() for the score in a script?",
        [
          "It converts every number to an integer.",
          "It sends the value to the output so you can see it.",
          "It saves the score to a file."
        ],
        1,
        "The shell echoes results from bare expressions. A script generally displays only what you explicitly send to its output."
      ]
    },
    {
      "title": "Syntax, indentation, and comments",
      "text": [
        "Python syntax specifies how to write a valid instruction. An `if` statement has a condition followed by a colon. Indent the statements in its block by the same amount, usually four spaces. A line that returns to the previous indentation level ends the block.",
        "The `#` symbol starts a comment outside a quoted string. Python ignores the text after it on that line. Use comments to capture an assumption or a reason, such as how a limit was chosen."
      ],
      "code": "seats_left = 2\n# A reservation takes one seat.\nif seats_left > 0:\n    print('Room available')\nprint('Reservation desk')",
      "output": "Room available\nReservation desk"
    },
    {
      "title": "Common data types",
      "text": [
        "Python stores whole numbers in `int`, decimal approximations in `float`, and numbers with an imaginary component in `complex` using `j`, as in `2 + 3j`. A `str` contains text. A `bool` is `True` or `False`. Strings can contain digit characters while remaining text.",
        "Lists use square brackets and hold values in order. Tuples group values in order with a fixed set of positions. Dictionaries use key-value pairs such as `{'room': 204}`. Sets hold unique values, such as `{'east', 'west'}`. An empty set is `set()`, while `{}` creates an empty dictionary.",
        "Use `type()` to inspect a value as you learn. A short exercise is to create a room sign using a room number, a list of equipment, and a Boolean for availability, then print the type of each value."
      ],
      "code": "print(type(204).__name__)\nprint(type('204').__name__)\nprint(type(['projector', 'screen']).__name__)\nprint(type({'room': 204}).__name__)",
      "output": "int\nstr\nlist\ndict"
    }
  ],
  "2": [
    {
      "title": "Built-in functions",
      "text": [
        "Python makes built-in functions available as soon as it starts. `print()` writes values to output, `len()` counts elements, and `type()` tells you which type a value has. `min()` and `max()` find an extreme, `sum()` adds a collection of numbers, `abs()` finds an absolute value, and `round()` rounds to a selected number of decimal places.",
        "Use `help(len)` in the interactive shell for help on one function and `dir(__builtins__)` to explore available built-ins. `input()` reads a line and returns text. A program that needs a number can convert that text after reading it."
      ],
      "code": "measurements = [3, 8, 5]\nprint(len(measurements), min(measurements), max(measurements))\nprint(sum(measurements), abs(-7), round(2.718, 2))",
      "output": "3 3 8\n16 7 2.72"
    },
    {
      "title": "Naming, assigning, and unpacking variables",
      "text": [
        "Assignment with `=` binds a name to a value. Begin an identifier with a letter or underscore, then use letters, underscores, or digits. Names are case-sensitive, and reserved words such as `class` cannot be variable names. Descriptive names like `ticket_price` help readers track meaning. Choose names that leave built-ins such as `list` and `sum` accessible.",
        "Use `width, height = 8, 3` to unpack two values into two names. The value count must match the target count. In `a = b = 0` both names refer to the same value. When the shared value is a mutable list, changes through one name are visible through the other."
      ],
      "code": "width, height = 8, 3\narea = width * height\nwidth, height = height, width\nprint(area)\nprint(width, height)",
      "output": "24\n3 8",
      "check": [
        "Which assignment unpacks two prices into separate variables?",
        [
          "first_price, next_price = 8, 12",
          "first_price = 8, 12",
          "8, 12 = first_price, next_price"
        ],
        0,
        "Comma-separated targets on the left receive matching values from the right."
      ]
    },
    {
      "title": "Checking data types and converting values",
      "text": [
        "Use `type()` to inspect numbers, strings, Booleans, and collections. The constructors `int()`, `float()`, and `str()` convert compatible values. `int(4.9)` truncates toward zero, while `float('4.9')` accepts decimal text. `int('4.9')` raises `ValueError` because the string does not have integer syntax. `str(12)` makes text, and `list('lab')` creates a list of individual characters.",
        "`bool()` gives `False` for empty values such as `''` and numeric zero. Any nonempty string, including `'False'`, becomes `True`. Compare against the exact text you expect if you are interpreting a typed answer."
      ],
      "code": "receipt = '42'\nprint(type(receipt).__name__, type(int(receipt)).__name__)\nprint(int(-4.9), float(receipt), str(42) + '!')\nprint(list('lab'))\nprint(bool('False'))",
      "output": "str int\n-4 42.0 42!\n['l', 'a', 'b']\nTrue"
    },
    {
      "title": "Integers, floats, and complex values",
      "text": [
        "Python integers grow as needed up to available memory. Floats represent many fractions approximately, so `0.1 + 0.2` and `0.3` can compare unequal. Treat a rounded display and a stored floating-point number as separate things. Complex numbers support arithmetic with a real and imaginary part, accessible as `.real` and `.imag`.",
        "Try giving `count`, `cost`, and `description` different types, then print the type after converting each one. Watch what happens when adding two digit strings and when adding the integers those strings represent."
      ],
      "code": "print(7 + 5)\nprint('7' + '5')\nsignal = 2 + 3j\nprint(signal.real, signal.imag)\nprint(round(0.1 + 0.2, 2))",
      "output": "12\n75\n2.0 3.0\n0.3"
    }
  ],
  "3": [
    {
      "title": "Booleans and assignment operators",
      "text": [
        "Boolean expressions evaluate to `True` or `False`. Comparisons often provide the condition for a decision. `=` assigns a value, while `==` compares two values. Use the single-equals form when saving a result and the double-equals form when asking a question about equality.",
        "Augmented assignment updates a stored value using an operator. Examples include `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, and `**=`. With simple numbers, `total += 3` produces the same value as `total = total + 3`. Keep in mind that `/=` can turn an integer value into a float. Bitwise operators also have assignment forms such as `&=` and `|=`."
      ],
      "code": "stock = 5\nstock += 3\nstock -= 2\nprint(stock)\nprint(stock == 6)",
      "output": "6\nTrue"
    },
    {
      "title": "Arithmetic and order of operations",
      "text": [
        "Use `+`, `-`, and `*` for addition, subtraction, and multiplication. `/` performs true division. `//` gives the floor of a real quotient, so `-7 // 3` is `-3`. `%` gives the remainder consistent with floor division. `**` raises a number to a power. Complex values support the basic operations including true division and exponentiation, but do not support floor division, remainders, or ordering.",
        "Powers bind before multiplication and division, which bind before addition and subtraction. Parentheses make grouping explicit. Applying `**` before the leading minus means that `-3 ** 2` is `-9`; `(-3) ** 2` is `9`. Keep units consistent when writing arithmetic for areas, density, or weight."
      ],
      "code": "total_seconds = 125\nprint(total_seconds // 60, total_seconds % 60)\nprint(7 / 2, -7 // 3)\nprint(-3 ** 2, (-3) ** 2)\nprint((2 + 1j) * 2)",
      "output": "2 5\n3.5 -3\n-9 9\n(4+2j)",
      "check": [
        "Which expression gives the leftover seconds after splitting 125 seconds into full minutes?",
        [
          "125 / 60",
          "125 // 60",
          "125 % 60"
        ],
        2,
        "`%` gives the remainder, so after two full minutes there are five seconds left."
      ]
    },
    {
      "title": "Equality, ordering, identity, and membership",
      "text": [
        "Comparison operators `==`, `!=`, `<`, `<=`, `>`, and `>=` return Booleans. Python can chain inequalities, so `0 <= points <= 100` checks both boundaries using one value. Comparisons between incompatible types can raise `TypeError`, as with ordering an integer against a string.",
        "`is` tests whether two names refer to the same object. `==` compares their values. Use `is None` to check for the special `None` object. Use `in` and `not in` for membership in a collection or for finding a substring in text."
      ],
      "code": "entry = ['pen']\ncopy = ['pen']\nprint(entry == copy, entry is copy)\nprint('pen' in entry, 'bag' not in entry)\nprint(0 <= 72 <= 100)",
      "output": "True False\nTrue True\nTrue"
    },
    {
      "title": "Combining conditions",
      "text": [
        "`and` proceeds to its right side only if the left side is truthy. `or` proceeds to its right side only if the left side is falsy. `not` reverses a truth test. These rules let you guard checks such as dividing by a count only when the count is nonzero.",
        "With Boolean operands, `and` and `or` give Boolean results. In general, they return one of the original operands. For example, `'' or 'Untitled'` gives the second string. Use parentheses where they help explain which conditions belong together."
      ],
      "code": "count = 0\nprint(count != 0 and 75 / count > 2)\nprint('' or 'Untitled')\nprint(not (5 < 3 or 6 < 4))",
      "output": "False\nUntitled\nTrue"
    }
  ],
  "4": [
    {
      "title": "Creating, combining, and measuring strings",
      "text": [
        "A string is an immutable sequence of Unicode characters. Enclose text in single quotes or double quotes, or use triple quotes for a literal that spans multiple lines. `+` joins strings and places nothing between them automatically. `len()` counts code points, so a space counts and a visible symbol made of several code points can count more than once.",
        "Escape sequences start with a backslash. `\\n` begins a new line, `\\t` inserts a tab, `\\\\` represents a literal backslash, and a backslash before a matching quote includes the quote inside the string."
      ],
      "code": "label = 'North' + ' ' + 'Gate'\nprint(label, len(label))\nprint('Open now\\nCloses at 5')\nprint(\"Visitor's pass\")",
      "output": "North Gate 10\nOpen now\nCloses at 5\nVisitor's pass"
    },
    {
      "title": "Text formatting",
      "text": [
        "Use an f-string to insert expressions inside `{}`. Formatting syntax such as `:.2f` displays a floating-point value to two decimal places. Literal braces in f-strings and `str.format()` templates are doubled, as in `{{` and `}}`.",
        "You may encounter `'{0} costs {1:.2f}'.format(item, price)` in existing code. The numbers select arguments by position. Older code may use percent formatting such as `'%s costs %.2f' % (item, price)`. Each form returns a new string. Formatting a number for display leaves the original number unchanged."
      ],
      "code": "item = 'notebook'\nprice = 3.5\nprint('%s costs %.2f' % (item, price))\nprint('{0} costs {1:.2f}'.format(item, price))\nprint(f'{item} costs {price:.2f}')",
      "output": "notebook costs 3.50\nnotebook costs 3.50\nnotebook costs 3.50"
    },
    {
      "title": "Characters, indexes, unpacking, and slices",
      "text": [
        "Indexes start at zero. Use `text[-1]` for the last character. An out-of-range single index raises `IndexError`. A slice `[start:stop:step]` uses an exclusive stop boundary and tolerates boundaries outside the string. Omitted bounds follow the direction of the step. `[::-1]` produces a reversed string, and `[::2]` selects every other character.",
        "Assignment such as `left, middle, right = 'ABC'` unpacks exactly three characters. You can build a revised string from slices and replacement text. An assignment like `word[0] = 'B'` fails because strings are immutable."
      ],
      "code": "word = 'ribbon'\nfirst, second, third = word[:3]\nprint(first, second, third)\nprint(word[-1], word[1:4], word[::2], word[::-1])",
      "output": "r i b\nn ibb rbo nobbir",
      "check": [
        "What is the result of 'ribbon'[1:4]?",
        [
          "'ibbo'",
          "'ibb'",
          "'rib'"
        ],
        1,
        "The slice starts at index 1 and stops just before index 4."
      ]
    },
    {
      "title": "Finding, counting, and testing text",
      "text": [
        "Use `in` for a Boolean substring test. `find()` and `rfind()` return the first or last matching index, or `-1` when absent. `index()` and `rindex()` search in the same directions but raise `ValueError` if no match exists. Optional start and stop positions limit a search using slice boundaries. `count()` counts non-overlapping occurrences and can also use a start and stop.",
        "Use `startswith()` and `endswith()` to check boundaries. These tests are case-sensitive. Avoid using `if text.find(part)` for presence: index 0 is falsy, while the missing result `-1` is truthy."
      ],
      "code": "route = 'red-blue-red'\nprint(route.find('red'), route.rfind('red'), route.find('green'))\nprint(route.index('blue'), route.rindex('red'), route.count('red'))\nprint(route.startswith('red'), route.endswith('RED'))",
      "output": "0 9 -1\n4 9 2\nTrue False"
    },
    {
      "title": "Cleaning, transforming, splitting, and joining",
      "text": [
        "`upper()` and `lower()` convert letter case. `capitalize()` changes the first character and lowercases the rest. `title()` title-cases groups of letters, while `swapcase()` flips upper and lower case. Each method returns a new string.",
        "`strip()` removes whitespace at the edges by default. Supplying a string to `strip()` removes characters from that set, regardless of order. `expandtabs()` replaces tabs with spaces to reach the next tab stop. `replace(old, new, count)` changes occurrences up to an optional limit. `split()` without an argument treats runs of whitespace as separators, while `split(',')` uses a literal comma. To rebuild text, call the separator’s `join()` on an iterable of strings."
      ],
      "code": "raw = '  iris, sage, thyme  '\nparts = raw.strip().split(', ')\nprint(' / '.join(parts).upper())\nprint(raw.strip().replace('sage', 'mint', 1))\nprint('a\\tb'.expandtabs(4))",
      "output": "IRIS / SAGE / THYME\niris, mint, thyme\na   b"
    },
    {
      "title": "Character and identifier tests",
      "text": [
        "Methods such as `isalpha()` and `isalnum()` use Unicode categories. They return `False` for empty strings. `isdecimal()` accepts decimal digit characters, `isdigit()` also accepts digit forms such as superscripts, and `isnumeric()` also accepts numeric symbols such as fractions. A `True` result from `isdigit()` or `isnumeric()` does not guarantee that `int()` can parse the string.",
        "`islower()` and `isupper()` require at least one cased character and check all such characters. `isidentifier()` checks the shape of a possible name. It can return `True` for a reserved word, so use `keyword.iskeyword()` when you also need to rule out language keywords."
      ],
      "code": "print('Café'.isalpha(), 'Gate7'.isalnum())\nprint('²'.isdecimal(), '²'.isdigit(), '½'.isnumeric())\nprint('row_3'.isidentifier(), '3_rows'.isidentifier())\nprint('day 4'.islower(), 'ROW 3'.isupper())",
      "output": "True True\nFalse True True\nTrue False\nTrue True"
    }
  ],
  "5": [
    {
      "title": "Creating lists and checking membership",
      "text": [
        "Lists are ordered, mutable collections. Examples include `[3, 6, 10]`, mixed values such as `['dock', 8, True]`, and nested lists. Use `[]` or `list()` to make an empty list. Pass an iterable to `list()` to collect its elements.",
        "`len()` counts entries, including duplicates. `value in items` checks whether an entry equals the given value. For nested lists, this test looks at the top-level entries."
      ],
      "code": "tasks = ['label', 'weigh', 'label']\nprint(len(tasks), 'weigh' in tasks)\nprint(list('box'))",
      "output": "3 True\n['b', 'o', 'x']"
    },
    {
      "title": "Indexing, unpacking, slicing, and editing",
      "text": [
        "Use indexes from zero or negative indexes from the end. A slice gives a new, shallow list. `items[1:4]` selects indexes 1, 2, and 3, and `items[::2]` selects alternating items. Assign directly to an index to replace one entry. Slice assignment can replace several entries or change the list’s length.",
        "Use `first, second = items` only when exactly two elements are expected. With a starred target such as `first, *middle, last`, any remaining values go into a new list. A bad index raises `IndexError`, while mismatched unpacking raises `ValueError`."
      ],
      "code": "lanes = ['A', 'B', 'C', 'D']\nfirst, *middle, last = lanes\nlanes[1] = 'B2'\nprint(first, middle, last)\nprint(lanes[-1], lanes[:2])",
      "output": "A ['B', 'C'] D\nD ['A', 'B2']"
    },
    {
      "title": "Adding and combining entries",
      "text": [
        "`append(value)` adds one entry to the end. `insert(index, value)` adds an entry before a position. `extend(iterable)` appends every item from the iterable. These methods edit the existing list in place and return `None`. Use `left + right` for a new combined list.",
        "Pay attention to whether you want one object or its elements. Calling `items.append(['A', 'B'])` adds a nested list. Calling `items.extend(['A', 'B'])` adds two strings."
      ],
      "code": "stops = ['Pier']\nstops.append('Park')\nstops.insert(1, 'Library')\nstops.extend(['Market', 'Depot'])\nprint(stops)\nprint(stops + ['Garage'])",
      "output": "['Pier', 'Library', 'Park', 'Market', 'Depot']\n['Pier', 'Library', 'Park', 'Market', 'Depot', 'Garage']"
    },
    {
      "title": "Removing entries and copying lists",
      "text": [
        "`remove(value)` deletes the first match and raises `ValueError` when absent. `pop(index)` removes and returns an entry. An omitted index selects the last entry. `del items[index]` or `del items[start:stop]` deletes specific positions, while `del items` unbinds the name. `clear()` empties the original list so aliases also see the change.",
        "`copy()`, `list(original)`, and `original[:]` make shallow copies. Reusing the list name with `alias = original` refers to the same object. A shallow copy has separate top-level positions but shares any nested mutable objects."
      ],
      "code": "queue = ['mug', 'pen', 'mug', 'bag']\nbackup = queue.copy()\nqueue.remove('mug')\nprint(queue.pop())\ndel queue[:1]\nprint(queue, backup)\nqueue.clear()\nprint(queue)",
      "output": "bag\n['mug'] ['mug', 'pen', 'mug', 'bag']\n[]",
      "check": [
        "What does queue.pop() do when no index is supplied?",
        [
          "Deletes all matching values",
          "Removes and returns the last entry",
          "Returns the last entry while leaving the list unchanged"
        ],
        1,
        "`pop()` defaults to the last index and returns what it removed."
      ]
    },
    {
      "title": "Counting, finding, reversing, and sorting",
      "text": [
        "`count(value)` counts matching entries and `index(value)` gives the index of the first match or raises `ValueError`. `reverse()` changes the current order in place. `sort()` reorders the list in place. `sorted(iterable)` returns a new sorted list.",
        "Pass `reverse=True` for descending order or `key=` to sort by a derived value such as `len`. Values compared during sorting need compatible ordering. As a practice task, count repeated grades, sort a copy, and compare the original order with the result."
      ],
      "code": "marks = [7, 3, 7, 5]\nprint(marks.count(7), marks.index(7))\nprint(sorted(marks, reverse=True))\nmarks.reverse()\nprint(marks)\nmarks.sort()\nprint(marks)",
      "output": "2 0\n[7, 7, 5, 3]\n[5, 7, 3, 7]\n[3, 5, 7, 7]"
    }
  ],
  "6": [
    {
      "title": "Building tuples and recognizing a one-item tuple",
      "text": [
        "A tuple is an ordered collection whose positions cannot be assigned to after creation. Use it to group pieces of a record, such as a location with row and column. Create a tuple with commas or by calling `tuple(iterable)`. Write `()` or `tuple()` for the empty tuple. In a one-item tuple, the trailing comma matters. `('quiet',)` is a tuple and `('quiet')` is a string.",
        "Use `len()` to count entries. A tuple can contain a mutable object such as a list. The tuple keeps the reference in that position, and the referenced list can still change."
      ],
      "code": "coordinate = (4, 9)\nprint(len(coordinate))\nprint(type(('quiet',)).__name__, type(('quiet')).__name__)",
      "output": "2\ntuple str",
      "check": [
        "Which expression creates a tuple with one number?",
        [
          "(8)",
          "[8]",
          "(8,)"
        ],
        2,
        "The comma marks a one-element tuple. Parentheses alone can group a number."
      ]
    },
    {
      "title": "Indexing, slicing, and checking membership",
      "text": [
        "A tuple supports zero-based indexes, negative indexes from the end, and slices with exclusive stop boundaries. Indexing extracts one element, while slicing creates a tuple containing the selected entries. Tuple unpacking lets you name fields such as `row, column = position`.",
        "Use `in` to check whether a value equals one of the entries. Choose a list when you expect to insert, move, or replace individual elements repeatedly."
      ],
      "code": "stops = ('market', 'park', 'river', 'station')\nprint(stops[0], stops[-1])\nprint(stops[1:3], 'park' in stops)\nprint(stops[::-1])",
      "output": "market station\n('park', 'river') True\n('station', 'river', 'park', 'market')"
    },
    {
      "title": "Converting, joining, and deleting",
      "text": [
        "Convert a tuple to a list with `list()` to edit its entries, then use `tuple()` to freeze the resulting sequence of positions. Concatenate two tuples with `+` to create a new tuple. If you need to add a single item this way, use the one-item tuple syntax.",
        "`del data` removes the binding named `data`. It does not remove individual tuple entries or destroy the object if another name refers to it. Try making a roster tuple, appending a member through a list, and checking whether the original roster changed."
      ],
      "code": "roster = ('Kai', 'June')\neditable = list(roster)\neditable[0] = 'Mina'\nupdated = tuple(editable) + ('Amir',)\ndel editable\nprint(roster)\nprint(updated)",
      "output": "('Kai', 'June')\n('Mina', 'June', 'Amir')"
    }
  ],
  "7": [
    {
      "title": "Representing unique values",
      "text": [
        "Sets store distinct hashable values. Use braces with items, such as `{'north', 'south'}`, or call `set()` for an empty set. Strings and integers can be set members. A tuple can be a member if all its entries are hashable, while lists and ordinary sets cannot be members.",
        "`len()` counts unique entries. Use `in` to check membership and `for` to access members one at a time. Sets have no positional indexing or guaranteed iteration order. Sort the members if you need predictable displayed output. `set(iterable)` drops duplicate entries and does not preserve the source order."
      ],
      "code": "scans = ['north', 'south', 'north', 'west']\nzones = set(scans)\nprint(len(scans), len(zones))\nprint('south' in zones, sorted(zones))",
      "output": "4 3\nTrue ['north', 'south', 'west']"
    },
    {
      "title": "Adding, removing, and clearing members",
      "text": [
        "Use `add()` for one value and `update()` for the values from one or more iterables. Adding an existing value changes nothing. `remove()` raises `KeyError` on a missing item. `discard()` leaves the set as it was when an item is absent. `pop()` removes and returns an arbitrary member and raises `KeyError` if the set is empty.",
        "Use `clear()` to empty a set and `del name` to remove a binding. Make sure you use a one-element list if you want `update()` to treat one string as a whole member. Passing a string directly to `update()` adds its characters separately."
      ],
      "code": "tags = {'desk'}\ntags.add('lamp')\ntags.update(['chair', 'desk'])\ntags.discard('rug')\ntags.remove('lamp')\nprint(sorted(tags))\ntags.clear()\nprint(len(tags))",
      "output": "['chair', 'desk']\n0",
      "check": [
        "Which operation removes a label if present and succeeds when it is missing?",
        [
          "tags.pop(label)",
          "tags.remove(label)",
          "tags.discard(label)"
        ],
        2,
        "`discard()` treats absence as a normal outcome."
      ]
    },
    {
      "title": "Union, intersection, and differences",
      "text": [
        "Use `a | b` or `a.union(b)` for all members in either set. Use `a & b` or `a.intersection(b)` for members shared by both. Use `a - b` or `a.difference(b)` for members in `a` that are absent from `b`, so direction matters. Use `a ^ b` or `a.symmetric_difference(b)` for members appearing in exactly one set.",
        "These operators produce new sets. Methods such as `update()` and `difference_update()` modify the existing set. Trying both `a - b` and `b - a` is a simple way to see the two different outcomes."
      ],
      "code": "early = {'agenda', 'notes', 'map'}\nlate = {'notes', 'map', 'slides'}\nprint(sorted(early | late))\nprint(sorted(early & late))\nprint(sorted(early - late), sorted(late - early))\nprint(sorted(early ^ late))",
      "output": "['agenda', 'map', 'notes', 'slides']\n['map', 'notes']\n['agenda'] ['slides']\n['agenda', 'slides']"
    },
    {
      "title": "Subsets, supersets, and disjoint sets",
      "text": [
        "`a.issubset(b)` or `a <= b` asks whether every member of `a` is in `b`. Equal sets qualify. Use `a < b` for a proper subset. `a.issuperset(b)` and `a >= b` make the opposite comparison. `a.isdisjoint(b)` is true when the sets have no shared members.",
        "Try using `set()` on the words in a short sentence. Decide whether you want `Gate` and `gate` to count as the same word, and normalize text before converting the list to a set if so."
      ],
      "code": "required = {'map', 'badge'}\npacked = {'map', 'badge', 'pen'}\nprint(required.issubset(packed), packed.issuperset(required))\nprint(required.isdisjoint({'pen', 'note'}))",
      "output": "True True\nTrue"
    }
  ],
  "8": [
    {
      "title": "Matching keys to values",
      "text": [
        "A dictionary maps unique, hashable keys to values. Use a literal like `{'gate': 3, 'open': True}` or call `dict()`. Curly braces with no entries form an empty dictionary. Values can repeat and can be lists, dictionaries, numbers, or any other objects. Each key can have one current value; assigning the same key again replaces that value.",
        "`len()` counts keys. Use `key in data` to check for a key. The built-in dictionary preserves insertion order, so iterating the keys yields them in their insertion order."
      ],
      "code": "desk = {'room': 12, 'open': True, 'supplies': ['paper']}\nprint(len(desk), 'room' in desk, 12 in desk)\nprint(desk['supplies'])",
      "output": "3 True False\n['paper']"
    },
    {
      "title": "Reading, adding, and changing values",
      "text": [
        "`data[key]` retrieves a known key and raises `KeyError` on absence. `data.get(key, default)` retrieves a value or returns a fallback without inserting the key. Without an explicit default the fallback is `None`, which may also be a stored value. Test membership if you need to distinguish those cases.",
        "Assignment at `data[key]` inserts a new key or changes its current value. If the existing value is a list, it can also be edited in place. A key can identify structured data such as a full inventory record."
      ],
      "code": "stock = {'pencils': 4}\nstock['erasers'] = 2\nstock['pencils'] += 3\nprint(stock['pencils'])\nprint(stock.get('notebooks', 0), 'notebooks' in stock)",
      "output": "7\n0 False",
      "check": [
        "After `count = stock.get('notebooks', 0)` on a dictionary without that key, what does stock contain?",
        [
          "The same keys as before",
          "A new 'notebooks' key storing 0",
          "A new 0 key storing 'notebooks'"
        ],
        0,
        "`get()` supplies a fallback without inserting anything."
      ]
    },
    {
      "title": "Removing and copying records",
      "text": [
        "`pop(key)` removes a pair and returns its value. Supply a default as the second argument to avoid an error when the key is absent. `popitem()` removes and returns the most recently inserted remaining pair as a tuple and raises `KeyError` on an empty dictionary. `del data[key]` removes one pair; `del data` removes the name.",
        "`clear()` removes all pairs in place. `copy()` makes a shallow copy, so nested mutable values remain shared. Assigning the whole dictionary to a new name without copying creates an alias."
      ],
      "code": "stock = {'mugs': 5, 'cups': 3, 'bowls': 2}\nbackup = stock.copy()\nprint(stock.pop('cups'), stock.popitem())\nprint(stock, backup)\nstock.clear()\nprint(stock)",
      "output": "3 ('bowls', 2)\n{'mugs': 5} {'mugs': 5, 'cups': 3, 'bowls': 2}\n{}"
    },
    {
      "title": "Getting keys, values, and pairs",
      "text": [
        "`keys()`, `values()`, and `items()` return views over a dictionary. The items view yields `(key, value)` pairs that you can unpack in a `for` loop. Wrap any view in `list()` to capture a snapshot of its elements. A live view reflects later changes.",
        "Avoid adding or removing keys while iterating the live dictionary. Iterate over `list(data.items())` when your work needs to change dictionary size. Try building a small inventory and printing one line per product using the items view."
      ],
      "code": "stock = {'mugs': 5}\nkeys_before = list(stock.keys())\nstock['bowls'] = 2\nprint(keys_before, list(stock.keys()))\nprint(list(stock.values()))\nprint(list(stock.items()))",
      "output": "['mugs'] ['mugs', 'bowls']\n[5, 2]\n[('mugs', 5), ('bowls', 2)]"
    }
  ],
  "9": [
    {
      "title": "Running code only when a condition holds",
      "text": [
        "Write `if condition:` and indent the statements that belong to the branch. Python evaluates the condition as truthy or falsy each time it reaches that `if`. A number such as zero or an empty string counts as falsy. A comparison like `balance >= cost` makes the intended rule clear.",
        "A statement that returns to the original indentation runs after the conditional. Several standalone `if` statements are independent, so more than one can run."
      ],
      "code": "balance = 8\ncost = 6\nif balance >= cost:\n    print('Purchase allowed')\nprint('Check finished')",
      "output": "Purchase allowed\nCheck finished"
    },
    {
      "title": "Choosing between branches",
      "text": [
        "Use `else:` for the action when an `if` condition is falsy. `elif` adds alternative conditions. Python tests an `if`–`elif`–`else` chain in order and executes only the first matching branch, or the `else` branch if all conditions are false.",
        "For ranges, arrange checks so broad conditions do not hide narrower ones. A threshold of `score >= 80` before `score >= 95` would capture every score above 95 before the second branch could run. Include examples at each boundary when practicing."
      ],
      "code": "score = 92\nif score >= 95:\n    print('Distinction')\nelif score >= 80:\n    print('Complete')\nelse:\n    print('Try again')",
      "output": "Complete",
      "check": [
        "What happens if two conditions in one if–elif chain are both true?",
        [
          "The first matching branch runs",
          "Both branches run",
          "The last matching branch runs"
        ],
        0,
        "The chain stops testing after the first matching branch."
      ]
    },
    {
      "title": "Conditional expressions and nested decisions",
      "text": [
        "Use `value_if_true if condition else value_if_false` to choose one value inside an expression. Both outcomes must be present. Keep this syntax for simple choices such as a label or a default, and use a block for multiple steps.",
        "A nested `if` runs its inner check only when its outer branch runs. Match indentation to the decision you intend each `else` to belong to. A nested check fits cases where one condition must be true before you can test another."
      ],
      "code": "ticket = 'student'\nverified = True\nfee = 3 if ticket == 'student' else 6\nif ticket == 'student':\n    if verified:\n        print('Reduced fee', fee)\n    else:\n        print('Show student ID')",
      "output": "Reduced fee 3"
    },
    {
      "title": "Combining conditions with and, or, and not",
      "text": [
        "`and` requires both sides to be truthy. `or` accepts either side. `not` reverses truthiness. Python short-circuits, so the right side runs only when needed. For example, `count != 0 and total / count > 10` checks the divisor before dividing.",
        "Precedence is `not`, followed by `and`, then `or`. Use parentheses when grouping alternatives. Write `role == 'staff' or role == 'guide'`, or use membership in `('staff', 'guide')`. A bare nonempty string in an `or` expression will count as truthy."
      ],
      "code": "role = 'guide'\non_duty = True\nif (role == 'staff' or role == 'guide') and on_duty:\n    print('Enter the work area')\nif not on_duty:\n    print('Wait here')",
      "output": "Enter the work area"
    }
  ],
  "10": [
    {
      "title": "Repeating while a condition remains true",
      "text": [
        "A `while` loop rechecks its condition before each pass and stops when the condition becomes falsy. If the condition starts falsy, the body executes zero times. Every pass must make progress toward a stopping rule unless the loop is designed to stop with `break`.",
        "`break` exits the nearest loop immediately. `continue` skips the rest of that pass and checks the condition again. If a counter update appears after `continue`, the loop may get stuck on the same value. Move the update before the skip when every pass needs it."
      ],
      "code": "counter = 0\nwhile counter < 5:\n    counter += 1\n    if counter == 2:\n        continue\n    if counter == 5:\n        break\n    print(counter)",
      "output": "1\n3\n4"
    },
    {
      "title": "Using for with common collections",
      "text": [
        "A `for` loop asks an iterable for the next item on each pass. It works with lists, tuples, strings, sets, dictionaries, and ranges. Strings yield their characters, sets yield members in an unspecified order, and dictionaries yield keys by default. Use `.items()` to get both a key and its value.",
        "`continue` skips one item’s remaining work and `break` stops consumption of the iterable. Avoid changing the length of a collection while looping over it. For a dictionary whose size will change, iterate a copy of its keys or pairs."
      ],
      "code": "stock = {'pens': 4, 'clips': 0, 'folders': 2}\nfor name, count in stock.items():\n    if count == 0:\n        continue\n    print(name, count)",
      "output": "pens 4\nfolders 2"
    },
    {
      "title": "Controlling repetition with range",
      "text": [
        "`range(stop)` counts from zero up to the exclusive stop. `range(start, stop)` changes the starting point, and `range(start, stop, step)` sets the spacing. Use a negative step to count downward and keep the stop below the start. A zero step raises `ValueError`.",
        "A range calculates its values when needed. Convert it to a list if you want to see the entire sequence at once. Use `sum(range(...))` to check a total you first calculated with a loop."
      ],
      "code": "print(list(range(3)))\nprint(list(range(2, 9, 3)))\nprint(list(range(5, 1, -1)))",
      "output": "[0, 1, 2]\n[2, 5, 8]\n[5, 4, 3, 2]",
      "check": [
        "Which range yields 5, 4, 3, and 2?",
        [
          "range(5, 2, -1)",
          "range(5, 1, -1)",
          "range(1, 5, -1)"
        ],
        1,
        "A descending range with step −1 excludes its stop value of 1."
      ]
    },
    {
      "title": "Nested loops, loop else, and pass",
      "text": [
        "An inner loop runs for each iteration of the outer loop. A `break` in the inner body exits only the inner loop. Common uses include printing coordinates or working through items inside groups.",
        "A loop’s `else` block runs if the loop finishes normally, including when the iterable starts empty. A `break` skips the loop’s `else`. Place the `else` at the same indentation as its loop. `pass` is a placeholder statement that performs no action and lets you leave a block for future implementation."
      ],
      "code": "for row in ['A', 'B']:\n    for seat in [1, 2]:\n        print(f'{row}{seat}')\nfor seat in ['A1', 'B2']:\n    if seat == 'C3':\n        break\nelse:\n    print('Seat missing')",
      "output": "A1\nA2\nB1\nB2\nSeat missing"
    }
  ],
  "11": [
    {
      "title": "Defining and calling a function",
      "text": [
        "A function groups statements under a name. Declare it with `def name(parameters):`, then indent its body. The definition creates a function object. The body executes when you call the function with parentheses. Use empty parentheses for a function with no parameters.",
        "A parameter is a name in the definition, and an argument is the value a caller supplies. Give the function one clear task and use a name that describes the action. Names assigned inside the function are local by default."
      ],
      "code": "def open_notice():\n    print('Study room is open')\n\nopen_notice()\nopen_notice()",
      "output": "Study room is open\nStudy room is open"
    },
    {
      "title": "Arguments, return values, and early exits",
      "text": [
        "Use `return value` to give a result to the caller. Execution exits the function at that point. A bare `return` or reaching the end produces `None`. Use `print()` for display and `return` for values another function or calculation will use. `return a, b` returns a tuple that the caller can unpack.",
        "Pass positional arguments in parameter order or use keyword arguments to make the mapping explicit. You can mix both forms by writing positional arguments first. Each parameter must receive at most one value."
      ],
      "code": "def receipt(unit_price, count):\n    return count, unit_price * count\n\nitems, total = receipt(3, count=4)\nprint(items, total)\nprint(receipt(count=2, unit_price=5))",
      "output": "4 12\n(2, 10)",
      "check": [
        "Which statement sends a calculation back to the caller for reuse?",
        [
          "return price * count",
          "print(price * count)",
          "price * count"
        ],
        0,
        "`return` passes the computed value to the caller."
      ]
    },
    {
      "title": "Defaults and flexible positional arguments",
      "text": [
        "A default lets a caller omit an argument. Python evaluates default expressions when defining the function, so avoid using a mutable list or dictionary as a default. Use `None` and create a new collection inside the function when needed.",
        "A starred parameter such as `*items` gathers extra positional arguments into a tuple. Your function can provide default parameters as well. Parameters after `*items` must be supplied by keyword. In a call, `*some_list` expands elements into separate positional arguments."
      ],
      "code": "def format_tags(*words, separator=' / '):\n    return separator.join(words)\n\nprint(format_tags('small', 'blue'))\nprint(format_tags(*['wood', 'glass'], separator=' + '))",
      "output": "small / blue\nwood + glass"
    },
    {
      "title": "Named arguments and dictionary unpacking",
      "text": [
        "A parameter written as `**extra` gathers extra keyword arguments into a dictionary. In a call, `**record` expands string keys into keyword arguments with those names and their associated values. Matching keys can fill explicitly named parameters. Python raises `TypeError` if an argument is supplied twice or an unexpected key is passed and the function has no place to collect it.",
        "Dictionary unpacking also works inside a dictionary literal. `{**old, 'room': 9}` makes a shallow mapping from `old` and sets the key `room` to 9, taking the later value if the key was already present."
      ],
      "code": "def booking(room, **details):\n    return f'{room}: {details.get(\"hour\", \"any time\")}'\n\nrecord = {'room': 'Oak', 'hour': '10:00'}\nprint(booking(**record))\nprint(booking('Pine'))",
      "output": "Oak: 10:00\nPine: any time"
    },
    {
      "title": "Passing a function to another function",
      "text": [
        "A function is a value you can assign, pass, and return. To pass it, write its name without parentheses. The receiving function can choose when and with which arguments to call it. When you write `handler()` as the argument, Python calls the handler immediately and passes its result.",
        "Try creating two functions that format a code in different ways, then pass each one into the same function that prints a ticket."
      ],
      "code": "def stamp(value):\n    return f'Ticket #{value}'\n\ndef issue(formatter, number):\n    print(formatter(number))\n\nissue(stamp, 12)",
      "output": "Ticket #12"
    }
  ],
  "12": [
    {
      "title": "Creating and importing your own modules",
      "text": [
        "A module is a file containing Python definitions and statements that another script can reuse. Save the helper code as `conversion.py` and the calling code as `main.py` in the same directory. Import the module by its name without the `.py` suffix. `import conversion` lets you call `conversion.minutes_to_seconds(3)`.",
        "`from conversion import minutes_to_seconds` imports one name directly. Use `from conversion import minutes_to_seconds as to_seconds` for a local alias. A wildcard import can overwrite names in the caller, so choosing names explicitly keeps the call site clear. Statements at the module’s top level run on its first import in a process. Use `if __name__ == '__main__':` when some statements should run only when launching that file directly."
      ],
      "code": "# conversion.py\ndef minutes_to_seconds(minutes):\n    return minutes * 60\n\n# main.py\nfrom conversion import minutes_to_seconds as to_seconds\nprint(to_seconds(3))",
      "output": "180",
      "check": [
        "What does `import conversion` make available?",
        [
          "The module name conversion, with members accessed through it",
          "Every member as a separate name in the caller",
          "Only functions whose names match the file name"
        ],
        0,
        "The imported module is bound to `conversion` in the caller."
      ],
      "language": "text",
      "local": true
    },
    {
      "title": "Operating system access and interpreter information",
      "text": [
        "`os.getcwd()` reports the current working directory. `os.chdir(path)` changes it for the process. `os.mkdir(path)` creates one directory, while `os.rmdir(path)` removes an empty directory. A relative path is interpreted from the working directory, which can differ from the folder containing the script. Try file operations with a temporary directory rather than an existing work folder.",
        "`sys.argv` holds command-line arguments as strings. When launching a script, index 0 holds its name or path and the remaining elements are the supplied arguments. Check the length before indexing. `sys.path` lists import search locations, `sys.version` describes the running interpreter, and `sys.maxsize` reflects a platform-sized value such as the maximum supported size of many containers. Python integers can be larger. `sys.exit()` raises `SystemExit` and normally ends the program."
      ],
      "code": "import os\nimport sys\n\nprint(isinstance(os.getcwd(), str))\nprint(sys.version_info.major)\nprint(isinstance(sys.path, list))",
      "output": "True\n3\nTrue"
    },
    {
      "title": "Standard-library math and statistics",
      "text": [
        "The standard library ships with Python. `math` supplies constants and functions such as `pi`, `sqrt()`, `pow()`, `floor()`, `ceil()`, and `log10()`. `floor()` rounds toward negative infinity and `ceil()` toward positive infinity. `math.pow()` returns a float and `**` can preserve integer results when both inputs are suitable integers.",
        "Use `statistics.mean()` for an average, `median()` for the middle of sorted data, and `mode()` for a most frequent value. `statistics.stdev()` measures sample standard deviation and needs at least two data points. Choose summary measures that fit the question you are asking."
      ],
      "code": "import math\nfrom statistics import mean, median, mode, stdev\n\nprint(math.sqrt(81), math.floor(-2.4), math.ceil(-2.4))\nprint(math.pow(2, 4), math.log10(1000), round(math.pi, 2))\nvalues = [2, 4, 4, 6]\nprint(mean(values), median(values), mode(values), round(stdev(values), 2))",
      "output": "9.0 -3 -2\n16.0 3.0 3.14\n4 4.0 4 1.63"
    },
    {
      "title": "String constants and random sampling",
      "text": [
        "The `string` module provides groups of characters such as `ascii_letters`, `digits`, and `punctuation`. Combine these to choose an alphabet for a simulation. `random.random()` returns a float from 0 inclusive to 1 exclusive, `randint(a, b)` includes both endpoints, and `choice()` selects one element from a nonempty sequence.",
        "`random.shuffle()` changes a list in place, and `random.sample(sequence, k)` selects distinct positions without replacement. Repeated input values can still yield duplicates in the sample. Use a seeded `random.Random` in demonstrations where repeating the sequence helps. Use `secrets` for security-sensitive values. For practice, sample unique numbers from `range(10)` and generate three channel values between 0 and 255 for a color."
      ],
      "code": "import random\nimport string\n\nrng = random.Random(4)\nselection = rng.sample(range(10), 3)\nprint(len(selection), len(set(selection)))\nprint('9' in string.digits, '!' in string.punctuation)\nprint(0 <= rng.random() < 1, 0 <= rng.randint(0, 255) <= 255)",
      "output": "3 3\nTrue True\nTrue True"
    }
  ],
  "13": [
    {
      "title": "Building lists from an iterable",
      "text": [
        "A list comprehension has the form `[expression for item in iterable]`. The expression runs for every item and adds one result to a new list. It gives the same list as starting with an empty list and appending one value on each pass.",
        "The expression can perform arithmetic, call a function, or build a tuple. Wrap a tuple result in parentheses as in `[(number, number ** 2) for number in range(4)]`. A comprehension works best when the transformation can be read in one pass."
      ],
      "code": "amounts = [3, 5, 7]\nscaled = [amount * 2 for amount in amounts]\ntable = [(n, n ** 2) for n in range(4)]\nprint(scaled)\nprint(table)",
      "output": "[6, 10, 14]\n[(0, 0), (1, 1), (2, 4), (3, 9)]"
    },
    {
      "title": "Filtering values and flattening nested lists",
      "text": [
        "A trailing condition in `[expression for item in iterable if condition]` filters out entries before the expression runs. For example, `number % 2 == 0` selects even integers. A conditional expression before the `for` can instead choose which value to emit for each input while preserving the output length.",
        "Use two `for` clauses to flatten one level of nesting. Read `[value for row in rows for value in row]` in the same order as two nested loops. Each row is bound before its items are read. Keep ordinary loops for workflows where the comprehension would bury several decisions at once."
      ],
      "code": "values = [-4, -1, 2, 3, 6]\nprint([n for n in values if n > 0 and n % 2 == 0])\nprint([n for n in values if n % 2 != 0])\nrows = [[10, 20], [30], []]\nprint([value for row in rows for value in row])",
      "output": "[2, 6]\n[-1, 3]\n[10, 20, 30]",
      "check": [
        "Which clause goes first when flattening rows into values?",
        [
          "for value in row",
          "for row in rows",
          "if value in rows"
        ],
        1,
        "The outer clause must bind `row` before the inner clause can read from it."
      ]
    },
    {
      "title": "Short callable expressions with lambda",
      "text": [
        "A `lambda` creates a function with an expression body. It can take zero, one, or several parameters. Evaluating the body returns its value without a `return` statement. Functions that need multiple statements or an explanation of their own belong in a `def` block.",
        "A lambda is useful as a short `key=` argument to `sorted()`. You can call a lambda immediately with `(lambda x: x + 1)(4)`. Calling a lambda works like calling any function."
      ],
      "code": "pairs = [('green', 7), ('blue', 3)]\nprint(sorted(pairs, key=lambda item: item[1]))\nprint((lambda low, high: high - low)(3, 11))",
      "output": "[('blue', 3), ('green', 7)]\n8"
    },
    {
      "title": "Using a lambda inside another function",
      "text": [
        "You can return a lambda from a `def`. The returned function can reference values in the enclosing function. A factory function can therefore create different callables from the same formula.",
        "A captured name is read when the inner function runs. When building several callables from a loop, use care if they all capture the same changing loop variable. Defining a small factory and calling it once per value gives each callable its own enclosing value."
      ],
      "code": "def offset_by(delta):\n    return lambda reading: reading + delta\n\nadd_two = offset_by(2)\nsubtract_one = offset_by(-1)\nprint(add_two(10), subtract_one(10))",
      "output": "12 9"
    }
  ],
  "14": [
    {
      "title": "Functions that receive or return functions",
      "text": [
        "A higher-order function receives a callable, returns a callable, or does both. For example, a report formatter can accept a function that decides how each row appears. Pass the function’s name to let the receiving function call it later.",
        "A function factory can return a new callable configured by the arguments of the factory. This lets callers choose a behavior once and then reuse it."
      ],
      "code": "def apply_twice(action, value):\n    return action(action(value))\n\ndef shift_by(amount):\n    def shift(value):\n        return value + amount\n    return shift\n\nprint(apply_twice(shift_by(3), 4))",
      "output": "10"
    },
    {
      "title": "Closures and captured variables",
      "text": [
        "A closure is a function together with references it uses from an enclosing function. After the enclosing function has returned, the inner function can still read those variables. Separate calls to the enclosing function can make independent closures.",
        "Use `nonlocal` to rebind a name defined in the nearest enclosing function. Without it, assignment creates a new local name. When closures share the same captured name, they can see its latest value."
      ],
      "code": "def make_counter(start):\n    count = start\n    def next_count():\n        nonlocal count\n        count += 1\n        return count\n    return next_count\n\nfirst = make_counter(10)\nsecond = make_counter(20)\nprint(first(), first(), second())",
      "output": "11 12 21"
    },
    {
      "title": "Decorators, parameters, and order",
      "text": [
        "A decorator receives a function and returns a replacement callable. Writing `@wrap` above `def greet(...)` applies `wrap` to the new function before binding the result to `greet`. A wrapper can run code before or after the original function, or change the result it returns.",
        "Use `*args` and `**kwargs` in the wrapper to forward the original call. `functools.wraps` preserves useful attributes such as the original function’s name. A decorator factory accepts configuration and returns a decorator. When decorators are stacked, the one closest to the `def` wraps the original function first."
      ],
      "code": "from functools import wraps\n\ndef surround(left, right):\n    def decorate(function):\n        @wraps(function)\n        def wrapper(*args, **kwargs):\n            return left + function(*args, **kwargs) + right\n        return wrapper\n    return decorate\n\n@surround('[', ']')\n@surround('<', '>')\ndef badge(name):\n    return name\n\nprint(badge(name='LAB'))\nprint(badge.__name__)",
      "output": "[<LAB>]\nbadge",
      "check": [
        "With @outer above @inner on a function, how are the decorators applied?",
        [
          "inner(outer(function))",
          "outer(inner(function))",
          "Both receive the same original function independently"
        ],
        1,
        "The decorator closest to the `def` receives the original function. Its result goes to the outer decorator."
      ]
    },
    {
      "title": "Transforming and keeping items with map and filter",
      "text": [
        "`map(function, iterable)` applies the function to each item and returns a lazy iterator. With several iterables, the usual `map()` call stops when the shortest one ends. `filter(predicate, iterable)` yields original items whose predicate returns a truthy value. You can pass a named function or a short lambda.",
        "Since both results are iterators, they calculate results as you consume them. Use `list()` to inspect the values, and remember an exhausted iterator does not restart when used again. A comprehension is another way to express simple transformations and filters."
      ],
      "code": "readings = [2, 7, 1, 9]\nselected = filter(lambda value: value > 5, readings)\nformatted = map(lambda value: f'{value} cm', selected)\nprint(list(formatted))\nprint(list(formatted))",
      "output": "['7 cm', '9 cm']\n[]"
    },
    {
      "title": "Reducing a sequence to one value",
      "text": [
        "`functools.reduce(combine, values, initial)` combines an accumulator with one item at a time and returns the final accumulator. The initial value is useful for empty inputs and for making the accumulator type explicit. Without it, `reduce()` starts from the first item and raises `TypeError` on an empty iterable.",
        "For simple tasks, built-ins like `sum()` or `str.join()` usually say more about the operation. For practice, filter a list of readings, multiply one unit conversion into each retained reading with `map()`, then reduce those readings to a total and check the same total with `sum()`."
      ],
      "code": "from functools import reduce\n\nnumbers = [2, 3, 4]\nprint(reduce(lambda total, n: total * n, numbers, 1))\nprint(reduce(lambda total, n: total * n, [], 1))",
      "output": "24\n1"
    }
  ],
  "15": [
    {
      "title": "Reading a traceback and fixing syntax errors",
      "text": [
        "A traceback shows where execution went wrong. Start with the exception class and message at the bottom, then inspect the last relevant line from your program and trace the values leading to it. Fix one cause at a time and rerun the smallest example that demonstrates it.",
        "`SyntaxError` means Python could not parse the source, such as a line with a missing colon or unmatched delimiter. Inspect the marked location and the line just above it. An `IndentationError` is a kind of `SyntaxError`. Code containing a parse error cannot be run as a normal example, so this demonstration uses `compile()` to show the error class."
      ],
      "code": "try:\n    compile('if True\\n    print(1)', '<example>', 'exec')\nexcept SyntaxError as error:\n    print(type(error).__name__)",
      "output": "SyntaxError"
    },
    {
      "title": "Names, positions, keys, and attributes",
      "text": [
        "`NameError` means Python cannot resolve a name. Check spelling and whether the assignment ran before the name was used. `IndexError` signals an out-of-range sequence index, while `KeyError` signals a missing mapping key. Check a sequence’s boundaries with `len()` and a dictionary’s keys with membership. Use `.get()` when absence is expected.",
        "`AttributeError` means an object lacks the requested attribute or method. Inspect its type and spelling. Calling `.append()` on a tuple, for example, asks for a list operation on an immutable sequence. A temporary `type()` check can establish what object reached that line."
      ],
      "code": "def missing_name():\n    return absent_label\n\ndef missing_index():\n    return ['dock'][4]\n\ndef missing_key():\n    return {'open': True}['closed']\n\ndef missing_attribute():\n    return ('dock',).append('bay')\n\nfor action in (missing_name, missing_index, missing_key, missing_attribute):\n    try:\n        action()\n    except (NameError, IndexError, KeyError, AttributeError) as error:\n        print(type(error).__name__)",
      "output": "NameError\nIndexError\nKeyError\nAttributeError",
      "check": [
        "What error occurs when `{'blue': 3}['red']` looks up a missing entry?",
        [
          "IndexError",
          "KeyError",
          "AttributeError"
        ],
        1,
        "Dictionary bracket lookup uses keys. A missing key raises `KeyError`."
      ]
    },
    {
      "title": "ModuleNotFoundError and ImportError",
      "text": [
        "`ModuleNotFoundError` is a kind of `ImportError`. It commonly means Python could not find the requested module in its search path. Verify the module name, the file location, and the interpreter or virtual environment you are using. Check the actual missing module named in the message because an imported module can depend on another missing module.",
        "`ImportError` can also occur when a module exists but does not supply the requested name. `from math import square_root` fails because the exported name is `sqrt`. In packages, circular imports can trigger a similar failure by requesting a name before initialization has finished."
      ],
      "code": "try:\n    from math import square_root\nexcept ImportError as error:\n    print(type(error).__name__)\n\ntry:\n    import practice_lab_missing_module_123\nexcept ModuleNotFoundError as error:\n    print(type(error).__name__)",
      "output": "ImportError\nModuleNotFoundError"
    },
    {
      "title": "Wrong types, invalid values, and zero division",
      "text": [
        "`TypeError` means an operation does not accept the object’s type or the call’s argument shape. Text and numbers cannot be concatenated directly with `+`. `ValueError` means the type is acceptable but the specific value is unsuitable, as when `int('three')` receives text without integer syntax.",
        "`ZeroDivisionError` occurs when using zero as the divisor for `/`, `//`, or `%`. Validate the divisor or handle that failure explicitly. Catch specific exceptions around the operation that can fail. An exception handler that hides unrelated failures makes the program harder to debug.",
        "Try changing each operation below so it produces a useful value. Predict the new result and compare your prediction with the actual output."
      ],
      "code": "def bad_type():\n    return 'room ' + 3\n\ndef bad_value():\n    return int('three')\n\ndef bad_divisor():\n    return 10 / 0\n\nfor action in (bad_type, bad_value, bad_divisor):\n    try:\n        action()\n    except (TypeError, ValueError, ZeroDivisionError) as error:\n        print(type(error).__name__)",
      "output": "TypeError\nValueError\nZeroDivisionError"
    }
  ]
}
