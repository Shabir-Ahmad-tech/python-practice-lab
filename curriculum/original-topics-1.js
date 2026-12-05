function page(title, text, code, output, variation, options = {}) {
  return { title, text, code, output, variation, ...options };
}

export const originalTopics1 = {
  1: [
    page('Set up a folder and run a Python file', [
      'Create a folder for your practice. In Visual Studio Code, open that folder, create hello.py, and type the example from the workspace. The .py ending tells the editor this is a Python file. Save the file before you try to run it.',
      'If you install the Python extension in the editor, use Python: Select Interpreter to choose your Python 3 installation. Use Run Python File or open the terminal in that folder and run python hello.py. On Windows, you can try py hello.py. On macOS or Linux, you might use python3 hello.py.',
      'The shell prompt looks like >>>. Type one expression there and you can see its value right away. A .py file is a whole program. Leave prompt characters out of it and use print() to see the result.',
    ], 'print("Hello, Python!")\nprint(3 + 4, 4 - 3, 3 * 4)\nprint(4 / 3, 4 // 3, 4 % 3, 4 ** 3)', 'Hello, Python!\n7 1 12\n1.3333333333333333 1 1 64',
    'Run the file, then try 4 // 3 and 4 % 3 at the Python shell. Explain which result counts full groups and which counts leftovers.'),
    page('Recognize types and measure a simple distance', [
      'Use type(value).__name__ to see a short name for a value’s type. Python has three common number types here. int stores whole numbers, float stores decimal approximations, and complex stores real and imaginary parts. A quoted number is text. True and False are Boolean values.',
      'For two points, subtract to find how far apart they are horizontally and vertically. Square those two differences, add them, and take the square root. This gives the straight-line distance. Two points three units apart across and four units apart up are five units apart in a straight line.',
    ], 'values = (8, 2.5, 1 + 2j, "8", True, [8], (8,), {8}, {"room": 8})\nfor value in values:\n    print(type(value).__name__)\nstart, end = (2, 3), (5, 7)\nacross = end[0] - start[0]\nup = end[1] - start[1]\nprint((across ** 2 + up ** 2) ** 0.5)', 'int\nfloat\ncomplex\nstr\nbool\nlist\ntuple\nset\ndict\n5.0',
    'Try two points with the same y-coordinate. Predict the distance, then check it in Python.'),
  ],
  2: [
    page('Explore built-ins with a short profile', [
      'A built-in is ready to use without an import. len() counts items, sorted() returns them in order, min() and max() pick the smallest and largest, and sum() adds numbers. int(), float(), str(), list(), and dict() can make values of those types from suitable input.',
      'dir() lists the names available on an object. help() is handy in a local Python shell if you want to read what a feature does. For example, try help(sorted). Python’s keyword module lists reserved words such as if and return. Save names such as sum for the built-in itself so that it stays easy to use.',
      'For text coming from input(), choose the type you need before calculating. A variable such as rooms_booked can describe what the number means. Multiple assignment works well when a few related values make up one line.',
    ], 'import keyword\n\nfirst_name, last_name = "Mina", "Rivera"\ncounts = [4, 7, 5]\nprint(first_name + " " + last_name)\nprint(len(first_name), len(last_name))\nprint(min(counts), max(counts), sum(counts), sorted(counts))\nprint(keyword.iskeyword("class"), "split" in dir(first_name))', 'Mina Rivera\n4 6\n4 7 16 [4, 5, 7]\nTrue True',
    'Add an age stored as text, convert it to an integer, and print next year’s age. Check whether that name is a reserved word.'),
    page('Read a radius and calculate two measurements', [
      'The result of input() is a string. If a radius can have a fractional part, convert the text with float() and keep the numeric value for calculations. The workspace supplies the sample input first so you can try the whole program.',
      'The circle’s area is pi times the radius squared. Its circumference is two times pi times the radius. Use different variable names because one value measures surface and the other measures distance around the edge.',
    ], 'import math\n\nradius = float(input())\narea = math.pi * radius ** 2\ncircumference = 2 * math.pi * radius\nprint(round(area, 2))\nprint(round(circumference, 2))', '28.27\n18.85',
    'Use radius * 2 as the new radius. Predict how the area and circumference will change before running it.', { input: '3' }),
  ],
  3: [
    page('Translate shapes and a line into arithmetic', [
      'Start with names for the values and put the formula on a separate line. A triangle’s area is half its base times its height. Its perimeter is the sum of its three sides. A rectangle’s area is length times width, and its perimeter is twice their sum.',
      'For two points on a line, slope is the change in y divided by the change in x. If the x-values match, the line is vertical and the calculation would divide by zero. In y = m * x + b, m is the slope and b is the y-intercept. Putting y at zero lets you solve for the x-intercept when m is nonzero.',
      'Python uses ** for powers. Put formulas like x ** 2 + 6 * x + 9 in an expression and try several x-values. Parentheses make the grouping clear when you put a numerator or a denominator in a division.',
    ], 'base, height = 6, 4\nprint(0.5 * base * height)\nx1, y1 = 1, 0\nx2, y2 = 5, 8\nslope = (y2 - y1) / (x2 - x1)\nb = y1 - slope * x1\nprint(slope, b, -b / slope)\nx = -3\nprint(x ** 2 + 6 * x + 9)', '12.0\n2.0 -2.0 1.0\n0',
    'Change the two points to (2, 2) and (4, 6). Check the slope and two intercepts with pencil and paper first.'),
    page('Turn small calculations into yes-or-no checks', [
      'A remainder of zero means the number divides evenly. Use number % 2 == 0 to test whether a whole number is even. Use // to find the floor quotient and int() to drop the fractional part of a float. For negative numbers those choices can give different answers.',
      'Compare strings by value with ==. Use in to find a piece of text. For example, "on" in first and "on" in second asks two clear questions. Use parentheses when combining them with other tests so that a reader can see the intended grouping.',
      'Some calculations use several units. To estimate an hourly payment, multiply hours by the rate. To convert years to seconds in a simple estimate, choose a number of days per year first and state that assumption.',
    ], 'money, rate = 18, 5\nprint(money // rate, money % rate)\nprint(18 % 2 == 0, 19 % 2 == 0)\nprint(-7 // 3, int(-7 / 3))\nfirst, second = "Python", "dragon"\nprint(len(first) == len(second), "on" in first and "on" in second)\nprint(2 * 365 * 24 * 60 * 60)', '3 3\nTrue False\n-3 -2\nTrue True\n63072000',
    'Choose three other words and print whether two selected words share a suffix. Also write a rule that tests divisibility by both 2 and 3.'),
  ],
  4: [
    page('Make initials and display a small table', [
      'Split a phrase with split() to turn its words into a list. Select the first character of each word, combine those characters with join(), and make them uppercase to form an abbreviation.',
      'A separator such as a space or comma remains outside the pieces returned by split(). A tab escape inserts a tab in the resulting text. For columns that need to line up reliably, give fields a width such as :<12 for left-aligned text and :>5 for a right-aligned number.',
      'You may see three formatting styles in real Python files. An f-string places the value beside the format, str.format() supplies values after the template, and % formatting uses placeholders such as %d for an integer. Each can be used to display the same number.',
    ], 'name = "Campus Coding Club"\nletters = [word[0] for word in name.split()]\nprint("".join(letters).upper())\nprint(f"{\'Room\':<8}{\'Seats\':>5}")\nprint("{:<8}{:>5}".format("Lab", 24))\nprint("%-8s%5d" % ("Hall", 6))', 'CCC\nRoom    Seats\nLab        24\nHall        6',
    'Create initials from a phrase with more than one space between words. Add a third room to the table and line up its count with the other counts.'),
  ],
  5: [
    page('Find the middle and the spread of a list', [
      'Sort a copy when you need to rank a list and still remember the input order. For an odd-sized list the middle index is len(values) // 2. For an even-sized list, find the two middle values and average them to get the median.',
      'The arithmetic mean is sum(values) divided by len(values). The range of the values is max(values) minus min(values). These numbers answer different questions about the same list. Check for an empty list before using any of these calculations.',
      'Use the first and last positions of the sorted list to see its extremes. Use slices such as ordered[:3] and ordered[-3:] to inspect a small group at each end.',
    ], 'ages = [24, 18, 20, 22, 18, 26]\nordered = sorted(ages)\nmid = len(ordered) // 2\nmedian = (ordered[mid - 1] + ordered[mid]) / 2\nprint(ordered)\nprint(median, round(sum(ages) / len(ages), 2), max(ages) - min(ages))\nprint(ages)', '[18, 18, 20, 22, 24, 26]\n21.0 21.33 8\n[24, 18, 20, 22, 18, 26]',
    'Add one age. Write an if statement that chooses the single middle item when the size is odd.'),
    page('Work with nested records and labels', [
      'A list can contain other lists. Use one index to choose a row and a second index to choose a value in that row. Keep the same row layout when the rows all describe the same kind of object.',
      'Join strings with a visible separator for display. join() expects strings, so convert numbers first. Gather a separate list of labels if you want to sort or display names without changing your other data.',
    ], 'rooms = [["Lab", "A"], ["Hall", "B"], ["Studio", "C"]]\nprint(rooms[0][1])\nrooms[1][0] = "Classroom"\nprint(" | ".join(rooms[1]))\nprint(", ".join([row[0] for row in rooms]))', 'A\nClassroom | B\nLab, Classroom, Studio',
    'Add another room and print the first two names and the last two names as separate lists.'),
  ],
  6: [
    page('Group and unpack fixed records', [
      'Use + to combine tuples of the same kind, such as produce groups. The result is a new tuple. To unpack a record with a few named values and a variable number of entries, use a starred name. The starred name receives a list.',
      'Select one position with an index or a few positions with a slice. Negative indexes count back from the end. The stop position of a slice stays out of the result.',
      'If you want to change positions, turn the tuple into a list, edit the list, and convert it back when you need a fixed record. The original tuple is still available under its original name.',
    ], 'fruit, vegetables, proteins = ("pear", "plum"), ("pea",), ("tofu", "egg")\nmenu = fruit + vegetables + proteins\nfirst, *middle, last = menu\nprint(first, middle, last)\nprint(menu[:2], menu[-2:])\neditable = list(menu)\neditable[1] = "apple"\nprint(tuple(editable))\nprint("plum" in menu)', "pear ['plum', 'pea', 'tofu'] egg\n('pear', 'plum') ('tofu', 'egg')\n('pear', 'apple', 'pea', 'tofu', 'egg')\nTrue",
    'Add one vegetable before combining the tuples. Check whether the middle group changes and whether the first and last entries stay the same.'),
  ],
  7: [
    page('Count unique words after normalizing a sentence', [
      'A string stores characters, a list can hold repeated items in order, and a tuple stores a fixed sequence of items. A set stores only distinct members and has no guaranteed display order. Pick a set when the question is how many different values appeared.',
      'Decide what counts as the same word before collecting unique words. Turning text to lowercase treats "Lab" and "lab" alike. Strip simple punctuation from the ends of words in this example. For fully general text, decide how to handle hyphens, apostrophes, and any separators.',
      'len(words) counts all the words, while len(set(words)) counts different words. Sort the set if you want an easy-to-check display.',
    ], 'sentence = "Lab seats, lab desks, and seats."\nwords = [part.lower().strip(",.") for part in sentence.split()]\nunique = set(words)\nprint(len(words), len(unique))\nprint(sorted(unique))\nprint({"lab", "desk"}.issubset(unique))', "6 4\n['and', 'desks', 'lab', 'seats']\nFalse",
    'Try adding "Lab!" and check if it creates a new distinct value. Update the cleaning rule to give the result you want.'),
  ],
  8: [
    page('Read and update a student record', [
      'Give a record short keys so each value is easy to find. For example, a student can have a name, an age, and a list of skills. The dictionary holds the list, so adding to that list updates the record.',
      'Use list(record.keys()) to see field names, list(record.values()) to view values, and list(record.items()) when you want pairs. Each pair is a tuple. These lists record a snapshot of the view when you make them.',
      'When you remove a named field, pop() can give you its old value. del record[field] removes the field directly and raises KeyError if it is absent. Use clear() to empty the same dictionary or del record to remove the variable name.',
    ], 'student = {"name": "June", "age": 19, "skills": ["Python"]}\nstudent["skills"].append("HTML")\nprint(len(student), type(student["skills"]).__name__)\nprint(list(student.keys()))\nprint(list(student.values()))\nprint(list(student.items()))\nprint(student.pop("age"), "age" in student)', "3 list\n['name', 'age', 'skills']\n['June', 19, ['Python', 'HTML']]\n[('name', 'June'), ('age', 19), ('skills', ['Python', 'HTML'])]\n19 False",
    'Add a city and change the age after taking a snapshot of the keys. Explain how the snapshot differs from a fresh list of keys.'),
  ],
  9: [
    page('Make decisions from typed answers and collections', [
      'A typed answer arrives as text. For a month, removing surrounding spaces and making the text lowercase can let the same rule accept "June" and " june ". For an age comparison, convert the answer with int() so Python compares numbers.',
      'Group equivalent choices with membership. For example, month in ("jun", "jul", "aug") asks whether a single value is in that group. For this Northern Hemisphere example, the program gives a clear fallback for a spelling it does not recognize.',
      'A condition can also inspect data in a list or a dictionary. A key may be absent, so use get() with a default when that is expected. If a record meets an outer condition and only then you need a second decision, use a nested if so the second check is in the right place.',
    ], 'month = input().strip().lower()\nif month in ("jun", "jul", "aug"):\n    print("Summer")\nelif month in ("sep", "oct", "nov"):\n    print("Autumn")\nelif month in ("dec", "jan", "feb"):\n    print("Winter")\nelif month in ("mar", "apr", "may"):\n    print("Spring")\nelse:\n    print("Unknown month")\n\nbasket = ["pear", "plum"]\nfruit = "lime"\nif fruit not in basket:\n    basket.append(fruit)\nprint(basket)', "Summer\n['pear', 'plum', 'lime']",
    'Make a fresh version that takes a full month name. Add a test for an unknown month and another test for a fruit already in the basket.', { input: ' JUL ' }),
  ],
  10: [
    page('Count up and down, then keep a running total', [
      'Use for when you know the sequence of items. Use while when repeating depends on a changing condition. Both can count from zero through an end value. For range, set an exclusive stop one above the final value for an ascending count, or one below for a descending count.',
      'An accumulator holds a result so far. Here one accumulator receives even numbers and another receives odd numbers. Test the remainder after division by two to choose which sum to update.',
      'For a row pattern, the loop changes the row size and repeats a short string. For a square grid, one loop chooses each row and another chooses each column.',
    ], 'print(list(range(0, 5)))\ncountdown = []\nnumber = 4\nwhile number >= 0:\n    countdown.append(number)\n    number -= 1\nprint(countdown)\neven_total = 0\nodd_total = 0\nfor number in range(11):\n    if number % 2 == 0:\n        even_total += number\n    else:\n        odd_total += number\nprint(even_total, odd_total)\nfor width in range(1, 4):\n    print("#" * width)', '[0, 1, 2, 3, 4]\n[4, 3, 2, 1, 0]\n30 25\n#\n##\n###',
    'Expand the totals to the numbers 0 through 100. Verify that the even and odd totals add up to the sum of all the numbers.'),
    page('Loop through country records and rank results', [
      'Real data often arrives as a list of dictionaries. Work through one record at a time. Check a country’s name with in, use a nested loop to count each language, and give a missing count a default of zero.',
      'When you want the most common values, sort the language-count pairs by count. For equal counts, choose a second sorting key such as the name so the display has a stable order. When ranking countries by population, sort the whole record using its population as the key.',
      'This example uses a small fictional data set so you can predict the exact output. The same logic works for a longer list with the same fields.',
    ], 'countries = [\n    {"name": "Northland", "languages": ["English", "French"], "population": 30},\n    {"name": "Sun Coast", "languages": ["English", "Arabic"], "population": 75},\n    {"name": "Riverland", "languages": ["English"], "population": 20},\n]\ncounts = {}\nfor country in countries:\n    if "land" in country["name"].lower():\n        print(country["name"])\n    for language in country["languages"]:\n        counts[language] = counts.get(language, 0) + 1\nranking = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))\nprint(len(counts), ranking[:2])\nby_population = sorted(countries, key=lambda country: country["population"], reverse=True)\nprint(by_population[0]["name"])', "Northland\nRiverland\n3 [('English', 3), ('Arabic', 1)]\nSun Coast",
    'Add a country with two existing languages and a higher population. Predict how the top language counts and population ranking will change.'),
  ],
  11: [
    page('Move a formula into a reusable function', [
      'Give a function a name that says what it returns. Use parameters for quantities that change. Keep printing in the caller when you expect another part of the program to use the result.',
      'A Celsius-to-Fahrenheit conversion multiplies by 9/5 and adds 32. Slope uses two points. Before calculating slope, decide how the function should respond to a vertical line. A guard can return None to signal that no finite slope exists.',
      'Call the function on a known result and an edge case. Test with named arguments when several numbers of the same type could easily be swapped.',
    ], 'def to_fahrenheit(celsius):\n    return celsius * 9 / 5 + 32\n\n\ndef slope(x1, y1, x2, y2):\n    if x1 == x2:\n        return None\n    return (y2 - y1) / (x2 - x1)\n\n\nprint(to_fahrenheit(0), to_fahrenheit(100))\nprint(slope(x1=1, y1=2, x2=4, y2=8))\nprint(slope(1, 2, 1, 8))', '32.0 212.0\n2.0\nNone',
    'Write another function that returns the area of a circle for a given radius. Test radius zero and a positive radius.'),
    page('Create reusable helpers for lists and numeric results', [
      'A function can return a new list so that callers keep their input. Reverse a list with a slice, use a new list for cleaned item names, or combine a list with a one-item list to append without changing the caller’s value.',
      'When multiple numbers describe a result, return a tuple and unpack it. This example returns two counts. We give zero a place in the even group because it has remainder zero when divided by two.',
      'A quadratic equation has the form a * x ** 2 + b * x + c = 0. Its discriminant is b ** 2 - 4 * a * c. For this example, decide whether real roots exist before taking the square root. The quadratic formula requires a nonzero a.',
    ], 'def parity_counts(values):\n    even = sum(value % 2 == 0 for value in values)\n    return even, len(values) - even\n\n\ndef real_roots(a, b, c):\n    if a == 0:\n        return ()\n    discriminant = b ** 2 - 4 * a * c\n    if discriminant < 0:\n        return ()\n    if discriminant == 0:\n        return (-b / (2 * a),)\n    root = discriminant ** 0.5\n    return ((-b - root) / (2 * a), (-b + root) / (2 * a))\n\n\ndata = ["lab", "hall"]\nprint(data[::-1], [value.capitalize() for value in data], data)\nprint(parity_counts([0, 1, 2, 3, 4]))\nprint(real_roots(1, -5, 6), real_roots(1, 0, 1))', "['hall', 'lab'] ['Lab', 'Hall'] ['lab', 'hall']\n(3, 2)\n(2.0, 3.0) ()",
    'Test a quadratic with a repeated root. Then write a function that sums only the odd numbers in a given range.'),
  ],
  12: [
    page('Import your own module with a real second file', [
      'A module is a Python file that groups related code. A file called measures.py can export a function for any script that imports it. The workspace includes this second file under Starter files.',
      'With import measures, refer to each function as measures.name. With from measures import minutes_to_seconds, use the function name directly. You can also say as seconds if the shorter name is clear in the current file.',
      'Python runs a module’s top-level code during its first import. Put a small test under if __name__ == "__main__" when it should only run if you launch the module as a script.',
    ], 'import measures\nfrom measures import minutes_to_seconds as seconds\n\nprint(measures.minutes_to_seconds(3))\nprint(seconds(5))', '180\n300',
    'Add a second call using an input of 1. To edit both files locally, copy measures.py from Starter files and save the workspace code as main.py.',
    { files: { 'measures.py': 'def minutes_to_seconds(minutes):\n    return minutes * 60\n\n\nif __name__ == "__main__":\n    print("Self-test:", minutes_to_seconds(1))\n' } }),
    page('Make sample labels, colors, and unique draws', [
      'The random module supports picking one item, shuffling a list, and sampling without replacement. A seeded Random object helps you replay an experiment. For a classroom example, choosing from letters and digits can create a short sample label.',
      'An RGB color has three whole-number channels, usually from 0 to 255. Use f-string formatting with :02x to express each channel as two lowercase hexadecimal digits. For example, 15 becomes 0f.',
      'Shuffle changes a list you pass to it. Copy the original before shuffling when you need both orders. sample(range(10), 7) gives seven distinct numbers because each value in the source range is already distinct.',
    ], 'import random\nimport string\n\nrng = random.Random(8)\nalphabet = string.ascii_lowercase + string.digits\nlabel = "".join(rng.choice(alphabet) for _ in range(6))\nprint(len(label), label.isalnum())\nred, green, blue = (20, 125, 255)\nprint(f"#{red:02x}{green:02x}{blue:02x}")\nnumbers = rng.sample(range(10), 7)\nprint(len(numbers), len(set(numbers)))', '6 True\n#147dff\n7 7',
    'Generate three random color channels and print both their numeric values and their hexadecimal form. Check that the formatted string has six digits after #.'),
  ],
  13: [
    page('Transform nested data into useful records', [
      'Choose the shape of your output first. A list of lists may become a flat list, a list of strings, or a list of dictionaries. A comprehension creates one output for each item it visits, and a trailing condition can skip unwanted items.',
      'Read multiple for clauses from left to right. In the flattening example, visit a group, then a row inside it, then a value inside that row. Add only one level at a time if that is easier to follow.',
      'When each input is a pair, unpack it directly in the for clause. In the first line below, city and country are the two pieces of each pair.',
    ], 'places = [("Accra", "Ghana"), ("Busan", "South Korea")]\nrecords = [{"city": city, "country": country} for city, country in places]\nlabels = [f"{city}, {country}" for city, country in places]\ncube = [[[1, 2], [3]], [[4, 5]]]\nprint(records)\nprint(labels)\nprint([value for group in cube for row in group for value in row])', "[{'city': 'Accra', 'country': 'Ghana'}, {'city': 'Busan', 'country': 'South Korea'}]\n['Accra, Ghana', 'Busan, South Korea']\n[1, 2, 3, 4, 5]",
    'Given a list of temperature readings, make dictionaries with the reading and a flag for values below zero. Make a second list containing only those below zero.'),
  ],
  14: [
    page('Combine map, filter, and reduce with named functions', [
      'map() gives a transformed value for each input, filter() keeps the original values that pass a check, and reduce() combines the values into one result. Putting the three ideas together can describe a whole data-processing step.',
      'Name the helper functions to make each step clear. The helpers in this example remove surrounding spaces and normalize case first. The next step keeps values that contain a chosen text fragment.',
      'A reduce function takes the accumulator and the next value. Set its starting value so empty input has a clear outcome. Here an empty tuple starts the accumulation. In regular code, list(selected) is enough when the only requirement is to gather the iterator.',
    ], 'from functools import reduce\n\n\ndef tidy(name):\n    return name.strip().title()\n\n\ndef has_land(name):\n    return "land" in name.lower()\n\n\ndef collect(names, name):\n    return names + (name,)\n\n\ncountries = ["  finland", "Brazil", "THAILAND", "Chile"]\nresult = reduce(collect, filter(has_land, map(tidy, countries)), ())\nprint(result)', "('Finland', 'Thailand')",
    'Change the filter to keep names starting with a letter you choose. Test the case where no record matches your rule.'),
    page('Read a stacked decorator from the inside out', [
      'A decorator wraps a callable and returns a callable to use in its place. The first decorator to receive the original function is the one just above def. Each decorator above that receives the already wrapped function.',
      'A decorator factory adds another step. Calling a function such as tagged("OK") produces a decorator that remembers the tag. The wrapper uses that remembered value whenever the decorated function runs.',
      'Pass *args and **kwargs to forward the arguments, and use wraps to preserve details such as the function’s name. The final print shows the result of the wrappers and the original name together.',
    ], 'from functools import wraps\n\n\ndef upper(function):\n    @wraps(function)\n    def wrapper(*args, **kwargs):\n        return function(*args, **kwargs).upper()\n    return wrapper\n\n\ndef tagged(tag):\n    def decorate(function):\n        @wraps(function)\n        def wrapper(*args, **kwargs):\n            return f"{tag}: {function(*args, **kwargs)}"\n        return wrapper\n    return decorate\n\n\n@tagged("status")\n@upper\ndef greet(name):\n    return f"hello, {name}"\n\n\nprint(greet(name="June"))\nprint(greet.__name__)', 'status: HELLO, JUNE\ngreet',
    'Swap the decorators and predict whether the tag will be uppercase. Explain which wrapper processes the tag after the swap.'),
  ],
  15: [
    page('Follow a traceback from the call to the broken value', [
      'A traceback often shows more than one frame. Start at the bottom to identify the exception and its message. Then find the nearest line from your own code. In this example, the caller passes a bad string into read_count() and int() raises ValueError.',
      'If a name is undefined, look for the spelling, scope, and order of statements. If the problem is an index or key, inspect the size of the collection or the keys it actually contains. If a method is missing, check the object’s type.',
      'A missing module and a missing name inside an existing module need different fixes. Check the interpreter and import path for ModuleNotFoundError. For a failed from import, check the name the module actually exports.',
      'The workspace first catches and labels the error so its output is short. Remove the try/except around the call to see the full stack. Change only one thing at a time and rerun the smallest test that demonstrates the error.',
    ], 'def read_count(raw):\n    return int(raw)\n\n\ndef count_with_spare(raw):\n    return read_count(raw) + 1\n\n\ntry:\n    print(count_with_spare("ten"))\nexcept ValueError as error:\n    print(type(error).__name__)\nprint(count_with_spare("10"))', 'ValueError\n11',
    'Remove the handler and run again. Find the read_count call in the traceback, then fix the input and verify that the expected calculation runs.'),
  ],
};
