export const lessons2 = {
  16: [
    {
      title: 'Read a date and time',
      text: [
        'The datetime module provides several types for different jobs. A datetime describes a calendar date and a time of day together. Use datetime.now() to read the current clock, then take its year, month, day, hour, minute, or second when you need individual fields.',
        'An aware datetime has a time zone. For a value that will travel between computers, use datetime.now(timezone.utc). Its timestamp() method returns seconds since the Unix epoch. Python interprets a timestamp from a naive datetime using the machine’s local time zone.',
      ],
      code: `from datetime import datetime, timezone

opening = datetime(2026, 4, 16, 9, 30, tzinfo=timezone.utc)
print(opening.year, opening.month, opening.day)
print(opening.hour, opening.minute, opening.second)
print(int(datetime(1970, 1, 1, tzinfo=timezone.utc).timestamp()))`,
      output: '2026 4 16\n9 30 0\n0',
    },
    {
      title: 'Format and parse dates',
      text: [
        'Use strftime() on a date or datetime to produce a display string. Choose the order explicitly. The directives %Y, %m, and %d give a four-digit year, month, and day. %H, %M, and %S give hours, minutes, and seconds.',
        'Use datetime.strptime(text, format) to read a known text format in the other direction. The format describes what the input contains. An invalid date or a mismatch raises ValueError. For international data, an unambiguous year-month-day format makes dates easier to exchange.',
      ],
      code: `from datetime import datetime

arrival = datetime.strptime('16/04/2026 09:30', '%d/%m/%Y %H:%M')
print(arrival.strftime('%Y-%m-%d'))
print(arrival.strftime('%H:%M:%S'))`,
      output: '2026-04-16\n09:30:00',
      check: ['Which method reads a string according to a format?', ['strftime()', 'strptime()', 'timestamp()'], 1, 'strptime() parses a string. strftime() formats a date or time for display.'],
    },
    {
      title: 'Choose date or time for a single purpose',
      text: [
        'A date works for a due date or birthday, where a time of day would add no information. date.today() reads the local calendar date. A time works for a recurring clock reading like a shop’s usual opening time. A time can include microseconds.',
        'Use datetime.combine(a_date, a_time) when a schedule supplies both pieces. Use datetime.date() or datetime.time() to extract the parts from an existing datetime instance.',
      ],
      code: `from datetime import date, datetime, time

delivery_day = date(2026, 4, 17)
opening_time = time(8, 15)
print(datetime.combine(delivery_day, opening_time).isoformat())`,
      output: '2026-04-17T08:15:00',
    },
    {
      title: 'Measure elapsed time and move a deadline',
      text: [
        'Subtract compatible date or datetime objects to obtain a timedelta, a duration. The days and seconds attributes are normalized pieces of that duration. Call total_seconds() for the whole duration expressed in seconds.',
        'Build a timedelta to move a deadline forward or backward. Its constructor takes units such as days, hours, and minutes. If a timestamp crosses a time-zone change and you need elapsed time, compare instants converted to UTC.',
      ],
      code: `from datetime import datetime, timedelta

start = datetime(2026, 4, 16, 10)
deadline = start + timedelta(days=1, hours=2)
elapsed = deadline - start
print(deadline.isoformat())
print(elapsed.days, elapsed.seconds)
print(int(elapsed.total_seconds()))`,
      output: '2026-04-17T12:00:00\n1 7200\n93600',
    },
  ],
  17: [
    {
      title: 'Handle exceptions at the operation that can fail',
      text: [
        'Put the operation that may fail inside try. An except clause names the failure it can handle. Python skips the remaining work in the try block when that failure occurs. Use a narrow try block and specific exception types so a programming mistake can still surface.',
        'An else block runs after a successful try. A finally block runs as control leaves the statement, including after an exception. Use finally for cleanup. A with block often handles cleanup for files and other resources automatically.',
      ],
      code: `def parse_seats(text):
    try:
        seats = int(text)
    except ValueError:
        print('Enter a whole number.')
    else:
        print(f'Seats: {seats}')
    finally:
        print('Finished reading.')

parse_seats('8')
parse_seats('eight')`,
      output: 'Seats: 8\nFinished reading.\nEnter a whole number.\nFinished reading.',
      check: ['Where does this example put work that should run only after a successful conversion?', ['except', 'finally', 'else'], 2, 'The else block runs when the try block completes without raising an exception.'],
    },
    {
      title: 'Unpack lists, tuples, and dictionaries',
      text: [
        'Assignment can unpack a sequence into individual names. Match the number of values to the number of names, or add one starred target to collect the remaining values as a list.',
        'In a function call, *sequence supplies positional arguments, while **mapping supplies keyword arguments. The mapping keys must be strings. For explicitly named parameters, they must match those names. A parameter supplied more than once causes an error.',
      ],
      code: `def book(room, seats):
    return f'{room}: {seats} seats'

print(book(*('Studio', 12)))
print(book(**{'room': 'Library', 'seats': 8}))
first, *middle, last = ['Mon', 'Tue', 'Wed', 'Thu']
print(first, middle, last)`,
      output: "Studio: 12 seats\nLibrary: 8 seats\nMon ['Tue', 'Wed'] Thu",
    },
    {
      title: 'Pack optional arguments and combine collections',
      text: [
        'In a function definition, *args collects extra positional arguments as a tuple. **kwargs collects extra keyword arguments as a dictionary. Descriptive names, such as *scores and **settings, help explain what a function expects.',
        'You can also spread values into a new collection. In [*first, *second], elements from both iterables become list items. In {**defaults, **overrides}, later dictionary entries replace earlier entries with the same key.',
      ],
      code: `def report(*scores, **labels):
    print(labels['name'], sum(scores))

defaults = {'name': 'Round one'}
overrides = {'name': 'Final'}
scores = [*[4, 7], *[6]]
report(*scores, **{**defaults, **overrides})`,
      output: 'Final 17',
    },
    {
      title: 'Number items and pair related iterables',
      text: [
        'Use enumerate(items, start=1) to get each item with a running number. This is handy for line numbers, ranks, and menus. Choose the starting number to match how you present the sequence.',
        'Use zip() to take one value from each input at a time. Ordinary zip stops at the shortest input. Use zip(..., strict=True) in Python 3.10 and later to flag accidentally mismatched lengths. Both enumerate and zip produce iterators that are consumed as you loop.',
      ],
      code: `names = ['Jules', 'Nia']
shifts = ['morning', 'evening']

for number, (name, shift) in enumerate(zip(names, shifts), start=1):
    print(f'{number}. {name}: {shift}')`,
      output: '1. Jules: morning\n2. Nia: evening',
    },
  ],
  18: [
    {
      title: 'Choose the right search in re',
      text: [
        'A regular expression is a pattern for finding text. Import the re module and put an r before a pattern string so backslashes reach the pattern parser as intended.',
        're.match() begins at the start of the string. re.search() scans for the first match anywhere. Use re.fullmatch() when the entire input must satisfy the pattern. The successful result has group() for the matched text and span() for its start and exclusive end. When no match exists, the result is None.',
      ],
      code: String.raw`import re

entry = 'room B24 is open'
code = r'[A-Z]\d{2}'
print(re.match(code, entry))
found = re.search(code, entry)
print(found.group(), found.span())
print(bool(re.fullmatch(code, 'C11')))`,
      output: 'None\nB24 (5, 8)\nTrue',
      check: ['Which function checks that a room code fills the whole input?', ['re.fullmatch()', 're.search()', 're.findall()'], 0, 'fullmatch() requires the match to span the whole string.'],
    },
    {
      title: 'Find every match, substitute text, and split text',
      text: [
        're.findall() collects non-overlapping matches. With a capturing group, the results contain the captured text. Multiple groups yield tuples. Use re.finditer() to keep the match objects, including their spans.',
        're.sub() replaces each match and returns a new string. re.split() cuts a string at matches to a delimiter pattern. Use a non-capturing group such as (?:...) when the delimiter should stay out of the resulting list. Pass re.IGNORECASE where the pattern should match either case.',
      ],
      code: String.raw`import re

row = 'Paper: 6 | ink: 12; clips: 40'
print(re.findall(r'\d+', row))
print(re.sub(r'ink', 'toner', row, flags=re.IGNORECASE))
print(re.split(r'\s*(?:\||;)\s*', row))`,
      output: "['6', '12', '40']\nPaper: 6 | toner: 12; clips: 40\n['Paper: 6', 'ink: 12', 'clips: 40']",
    },
    {
      title: 'Characters, classes, and escapes',
      text: [
        'Square brackets match a single character from the set, such as [A-F0-9]. A caret immediately after the opening square bracket negates the set. Use predefined classes such as digit (backslash-d), word character (backslash-w), and whitespace (backslash-s).',
        'A dot usually matches one character other than a newline. Escape a dot when you need a literal period. Ordinary parentheses capture a group. A vertical bar provides alternatives, and grouping lets you apply an alternative to only part of a pattern.',
      ],
      code: String.raw`import re

names = ['draft.txt', 'design.csv', 'draftxtxt', 'draft.py']
pattern = r'[a-z]+\.(txt|csv)'
for name in names:
    match = re.fullmatch(pattern, name)
    if match:
        print(name, match.group(1))`,
      output: 'draft.txt txt\ndesign.csv csv',
    },
    {
      title: 'Repeat patterns and anchor them',
      text: [
        'The quantifiers +, *, and ? mean one or more, zero or more, and zero or one repetition of the preceding item. Use {n} for exactly n repetitions, {n,} for at least n, and {m,n} for an inclusive range. Quantifiers usually match as many characters as they can while still allowing the pattern to succeed.',
        'Outside brackets, ^ anchors the start and $ anchors the end. With re.MULTILINE, they can also mark line boundaries. For whole-input validation, fullmatch() keeps the intent clear. An ASCII identifier pattern can check shape, but str.isidentifier() and keyword.iskeyword() also account for Python’s Unicode identifiers and reserved words.',
      ],
      code: String.raw`import keyword
import re

numbers = [int(value) for value in re.findall(r'-?\d+', 'stations: -12, 4, 9')]
print(max(numbers) - min(numbers))
for name in ['item_3', '3item', 'class']:
    print(name, name.isidentifier() and not keyword.iskeyword(name))`,
      output: '21\nitem_3 True\n3item False\nclass False',
    },
    {
      title: 'Clean text before counting',
      text: [
        'Decide what counts as a word before tallying matches. Normalizing case lets counters combine words written with different capitalization. For the simple ASCII example, extract letter runs with a character range. Python’s Counter keeps track of each word and can report the most frequent ones.',
      ],
      code: `import re
from collections import Counter

message = 'Tea, tea! Cocoa and tea. Cocoa.'
words = re.findall(r'[a-z]+', message.lower())
print(Counter(words).most_common(2))`,
      output: "[('tea', 3), ('cocoa', 2)]",
    },
  ],
  19: [
    {
      title: 'Open and read text files',
      text: [
        'open(path, "r", encoding="utf-8") creates a text file object for reading. Use with to close it on exit. Opening in binary mode, such as "rb", produces bytes instead of decoded strings.',
        'read() returns the remaining text, and read(size) limits how much you read at once. readline() reads one line. readlines() collects all remaining lines. Iterate directly over the file to process a large input without keeping every line in memory. These operations share one cursor, so each read moves the starting point for the next one.',
      ],
      code: String.raw`from io import StringIO

with StringIO('North hall\nEast hall\n') as file:
    print(file.readline().strip())
    print(file.readlines())`,
      output: "North hall\n['East hall\\n']",
      check: ['Which strategy keeps memory use low for a large text file?', ['Use readlines() to load it first', 'Iterate over the file one line at a time', 'Use read() without a size'], 1, 'File iteration streams lines, while the other options load the remaining file into memory.'],
    },
    {
      title: 'Write, append, and remove deliberately',
      text: [
        'Mode "w" replaces existing contents. Mode "a" creates the file if needed and writes at its end. Mode "x" exclusively creates a file and raises FileExistsError if it already exists. Use modes such as "r+" for deliberate reading and updating, with attention to the cursor.',
        'Write plain text with write(). It does not add a newline automatically. Use Path.unlink() to remove a file. The example creates its own temporary file so you can experiment without affecting another project.',
      ],
      code: String.raw`from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    path = Path(folder) / 'tasks.txt'
    path.write_text('pack notebooks\n', encoding='utf-8')
    with path.open('a', encoding='utf-8') as file:
        file.write('label boxes\n')
    print(len(path.read_text(encoding='utf-8').splitlines()))
    path.unlink()
    print(path.exists())`,
      output: '2\nFalse',
    },
    {
      title: 'Convert between JSON and Python values',
      text: [
        'JSON stores structured values as text. Objects become dictionaries, arrays become lists, and null becomes None. json.loads() and json.dumps() work with strings. json.load() and json.dump() work with open file objects.',
        'Use indent to make a saved file easier to inspect. Keep encoding explicit for text files and validate imported records before your program assumes required keys or value types are present.',
      ],
      code: `import json
from io import StringIO

data = json.loads('{"stations": ["North", "West"], "active": true}')
file = StringIO()
json.dump(data, file)
file.seek(0)
print(json.load(file)['stations'][1])
print(json.dumps({'active': data['active']}))`,
      output: 'West\n{"active": true}',
    },
    {
      title: 'Read tabular CSV and Excel files',
      text: [
        'Use csv.reader for row lists or csv.DictReader for rows keyed by a header. The CSV module handles quoted commas and embedded newlines. When opening a real CSV file, pass newline="" and an explicit encoding. CSV fields arrive as strings, so convert counts and prices before calculating.',
        'An .xlsx workbook can contain multiple named sheets, formulas, and formatting. Use openpyxl when you need workbook or sheet operations and pandas.read_excel() when you want an analysis table. Select the intended sheet and verify inferred column types.',
      ],
      code: String.raw`import csv
from io import StringIO

data = StringIO('label,count\n"Pens, blue",5\nNotebooks,3\n')
rows = list(csv.DictReader(data))
print(rows[0]['label'])
print(sum(int(row['count']) for row in rows))`,
      output: 'Pens, blue\n8',
    },
    {
      title: 'Read structured XML',
      text: [
        'XML represents a tree of elements, with nested tags, attributes, and text values. For a trusted document, ElementTree.parse() reads a file and fromstring() parses existing text. Describe the branch you need using paths such as .//item, then read its text or get an attribute by name.',
        'An input format shapes the analysis. Once the data is in Python, try tallying labels with Counter, finding a word count from line iteration, or comparing the overlap between two sets of normalized words. Verify how your definition of a word affects the result.',
      ],
      code: `from xml.etree.ElementTree import fromstring

catalogue = fromstring('<catalog><item kind="tool">Brush</item><item kind="paper">Card</item></catalog>')
for item in catalogue.findall('item'):
    print(item.get('kind'), item.text)`,
      output: 'tool Brush\npaper Card',
    },
  ],
  20: [
    {
      title: 'Install packages for the intended interpreter',
      text: [
        'pip is a tool for installing Python distributions and their dependencies, commonly from the Python Package Index. With python -m pip, the same interpreter that will run the program also selects the package directory. On Windows, you can use py -m pip if the Python launcher is how you choose an interpreter.',
        'Python installations often include pip. Check with python -m pip --version. If your installation supports ensurepip, python -m ensurepip --upgrade can bootstrap it. The name used with pip can differ from the name used in import, as with beautifulsoup4 and bs4.',
      ],
      code: `python -m pip --version
python -m pip install requests`,
      local: true,
      language: 'shell',
      check: ['Why use python -m pip instead of a standalone pip command?', ['It pairs pip with the selected Python interpreter.', 'It makes every package part of the standard library.', 'It installs from the current directory only.'], 0, 'The selected interpreter runs the pip module and determines the environment to install into.'],
    },
    {
      title: 'Inspect, record, and remove packages',
      text: [
        'pip list shows installed distributions and versions. pip show gives details for a distribution, including where it is installed and what it requires. pip freeze emits requirement lines that can be saved in a file and later installed with -r.',
        'Freeze records the packages installed in that environment, including transitive dependencies. Run it in a clean project environment to avoid capturing unrelated packages. Use pip uninstall for a package you intend to remove.',
      ],
      code: `python -m pip list
python -m pip show requests
python -m pip freeze > requirements.txt
python -m pip install -r requirements.txt
python -m pip uninstall requests`,
      local: true,
      language: 'shell',
    },
    {
      title: 'Read a URL response and work with its data',
      text: [
        'With Requests, get() returns a response object. Set a timeout for network calls, then use raise_for_status() to surface HTTP errors. Inspect status_code and headers, read text for a text response, or call json() if the body is JSON. JSON parsing can fail even when the status is successful.',
        'Practice with a response fixture so the result remains stable. Treat parsed records as input data. Before analyzing them, decide how to handle missing fields, unexpected types, and ties in your results.',
      ],
      code: `import json
from collections import Counter

response_body = '[{"format": "paper"}, {"format": "digital"}, {"format": "paper"}]'
records = json.loads(response_body)
counts = Counter(record['format'] for record in records)
print(counts.most_common(1)[0])`,
      output: "('paper', 2)",
    },
    {
      title: 'Organize related modules into a package',
      text: [
        'A module is commonly one Python file. A regular package is a directory with an __init__.py file, often empty, and related modules inside it. If a project has fieldnotes/__init__.py and fieldnotes/report.py, another module can import a function with from fieldnotes.report import summarize once the project is on the import path.',
        'Build packages around a coherent responsibility. Test an import from the project root before worrying about distribution. To make a project installable or publishable later, specify build configuration, project metadata, and dependencies in pyproject.toml.',
      ],
    },
    {
      title: 'Choose a dependency for the job',
      text: [
        'Compare a package’s documentation, maintenance, supported Python versions, and licensing before you add it. NumPy provides arrays and numerical computations. Requests handles HTTP, Flask and Django support web applications, and SQLAlchemy works with relational databases.',
        'Check whether the standard library already covers the task. csv and json can load small structured files, and collections.Counter can tally categories without a third-party dependency.',
      ],
    },
  ],
  21: [
    {
      title: 'Define a class and create objects',
      text: [
        'A class describes a kind of object and the behavior it supports. Calling the class makes a new instance. __init__ initializes that instance from arguments, and self refers to the particular instance being initialized or used.',
        'Store instance data as attributes such as self.capacity. Two objects created from the same class can carry different values. The example uses a default constructor argument so callers specify a capacity only when they need something other than the usual value.',
      ],
      code: `class Shelf:
    def __init__(self, label, capacity=5):
        self.label = label
        self.capacity = capacity

cupboard = Shelf('Cupboard')
cart = Shelf('Cart', 2)
print(cupboard.label, cupboard.capacity)
print(cart.label, cart.capacity)`,
      output: 'Cupboard 5\nCart 2',
    },
    {
      title: 'Use methods to read and change state',
      text: [
        'A method can compute a value from an object’s fields or update the fields themselves. Let the method enforce rules about valid state, such as keeping a count at zero or above. When you call a method on an instance, Python supplies self automatically.',
        'Give each instance its own mutable list or dictionary by creating it in __init__. A mutable class attribute is shared between instances, so it works only when you intend changes to be shared. Constructor default arguments are evaluated when the function is defined, so create a fresh list in the initializer.',
      ],
      code: `class Cart:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def count(self):
        return len(self.items)

first, second = Cart(), Cart()
first.add('notebook')
print(first.count(), second.count())`,
      output: '1 0',
      check: ['Where should a cart create its own empty list?', ['As a mutable class attribute', 'In __init__ using self.items = []', 'As a shared argument named items=[]'], 1, 'Assigning a fresh list inside __init__ gives each cart independent state.'],
    },
    {
      title: 'Extend an existing class with inheritance',
      text: [
        'In class Child(Parent), instances of Child can use Parent’s methods. Override a method when the child needs different behavior under the same name. Use super() to reach the inherited implementation when you want to extend what it does.',
        'If the child defines __init__, call super().__init__(...) when the parent needs to establish attributes. Keep the meaning of inherited methods consistent so code can work with either class.',
      ],
      code: `class Notice:
    def __init__(self, title):
        self.title = title

    def display(self):
        return self.title

class TimedNotice(Notice):
    def __init__(self, title, hour):
        super().__init__(title)
        self.hour = hour

    def display(self):
        return f'{super().display()} at {self.hour}:00'

print(TimedNotice('Sketch club', 15).display())`,
      output: 'Sketch club at 15:00',
    },
    {
      title: 'Practice classes with small models',
      text: [
        'Try a summary class that stores a sequence and computes count, total, and mean from the same data. Decide what happens when the list is empty. Then try a ledger with separate deposits and expenses, a method that adds each entry, and a balance computed from the totals.',
        'Run the same operations on two separate objects. If changing one object changes the other, check where their mutable attributes were created.',
      ],
    },
  ],
  22: [
    {
      title: 'Turn a web page into records',
      text: [
        'Web scraping extracts structured information from HTML. A common workflow is to obtain the HTML, parse it, select the elements that represent records, then clean and save the values. For practice, parse a small local fixture with the same structure as the data you want.',
        'For a permitted page, fetch with an HTTP client such as Requests, include a timeout, check the response status, and confirm the type of content before parsing. A web API is often a more stable source when a site supplies one. Some pages render data after initial HTML arrives, so parsing that response may yield no rows.',
      ],
      check: ['A scraper gives no rows after a page redesign. What should you inspect first?', ['The display width of the terminal', 'The filename extension of the scraper', 'The response and the HTML structure used by your selectors'], 2, 'Selectors depend on real markup. Missing content or changed tags can leave a valid selector with no matches.'],
    },
    {
      title: 'Parse tags, attributes, and text with Beautiful Soup',
      text: [
        'Install beautifulsoup4 locally and import BeautifulSoup from bs4. Choose an HTML parser when creating the soup object. find() gives the first matching element, and find_all() gives all matches. CSS selectors such as #schedule tr and .session can target elements by ID, tag, or class.',
        'Read an element’s attribute with get() and its text with get_text(strip=True). If a field is optional, check that the element exists before reading it. Limit selectors to the part of the page that contains your records.',
      ],
      packages: ['beautifulsoup4'],
      code: `from bs4 import BeautifulSoup

html = '<ul id="board"><li data-slot="A1">Printmaking</li><li data-slot="B2">Bookbinding</li></ul>'
soup = BeautifulSoup(html, 'html.parser')
for item in soup.select('#board li'):
    print(item.get('data-slot'), item.get_text(strip=True))`,
      output: 'A1 Printmaking\nB2 Bookbinding',
    },
    {
      title: 'Extract table cells and export JSON',
      text: [
        'Identify the table by an ID, caption, or nearby heading. Treat header cells as field names, then iterate through data rows. A row with missing cells, merged columns, or spacing may require separate handling. Avoid selecting a table by its position when you have a name or attribute that explains its role.',
        'Assemble a list of dictionaries and convert numeric fields before you write JSON. Check a few records by hand to make sure the text and column names correspond. This example uses a local table and performs no HTTP request.',
      ],
      packages: ['beautifulsoup4'],
      code: `import json
from bs4 import BeautifulSoup

html = '<table id="seats"><tr><th>Room</th><th>Seats</th></tr><tr><td>Loft</td><td>18</td></tr></table>'
soup = BeautifulSoup(html, 'html.parser')
records = []
for row in soup.select('#seats tr'):
    cells = row.find_all('td')
    if len(cells) == 2:
        room, seats = [cell.get_text(strip=True) for cell in cells]
        records.append({'room': room, 'seats': int(seats)})
print(json.dumps(records))`,
      output: '[{"room": "Loft", "seats": 18}]',
    },
  ],
  23: [
    {
      title: 'Isolate a project’s installed packages',
      text: [
        'A virtual environment gives a project its own package directory and interpreter entry points. Keeping dependencies separate lets one project use a different package version from another without either reinstall changing the other project.',
        'From a project directory, use Python’s standard venv module to create a .venv subdirectory. The separate virtualenv tool can create one too. Keep the environment directory out of source control and rebuild it from the project’s documented dependencies.',
      ],
      code: `python -m venv .venv`,
      local: true,
      language: 'shell',
      check: ['What should you commit so another learner can rebuild this environment?', ['The entire .venv directory', 'A list of the project dependencies', 'Only the activation script'], 1, 'Dependencies can be installed into a fresh environment on each machine.'],
    },
    {
      title: 'Activate or call the environment interpreter directly',
      text: [
        'Activation puts the environment’s executable directory at the front of the current shell’s search path. Use source .venv/bin/activate in a POSIX shell, .venv\\Scripts\\Activate.ps1 in Windows PowerShell, or .venv\\Scripts\\activate.bat in Command Prompt. In Git Bash on Windows, use source .venv/Scripts/activate.',
        'If you prefer to leave the shell unchanged, run the environment’s interpreter by its path, such as .venv/bin/python on macOS or Linux and .venv\\Scripts\\python.exe on Windows. Run deactivate to leave an activated environment.',
      ],
      code: String.raw`# PowerShell
.\.venv\Scripts\Activate.ps1
python -m pip --version
deactivate`,
      local: true,
      language: 'shell',
    },
    {
      title: 'Install and record project dependencies',
      text: [
        'After activation, python -m pip install adds packages to the chosen environment. Save a requirements file for a small project, or use its existing project metadata and dependency workflow. A second checkout can create a fresh environment and install from the same file.',
        'You can diagnose environment mix-ups from Python. sys.executable names the interpreter that is running, and comparing sys.prefix with sys.base_prefix tells you whether that interpreter is using a venv. The example prints only a portable attribute name so the output works across systems.',
      ],
      code: `import sys

print('Inspect this interpreter with sys.executable')
print('This interpreter has a package prefix:', bool(sys.prefix))`,
      output: 'Inspect this interpreter with sys.executable\nThis interpreter has a package prefix: True',
    },
  ],
  24: [
    {
      title: 'Summarize data with statistics',
      text: [
        'Start with a question and identify what each observation measures. Numerical data can be discrete, such as counts, or continuous, such as times. Categorical data records labels or groups. The kind of data helps determine which summaries make sense.',
        'Python’s statistics module includes mean, median, mode, and measures of spread. The mean uses every value, so a large outlier can pull it away from most observations. The median uses the center of the sorted data. Use pstdev() for a whole population or stdev() for a sample estimate.',
      ],
      code: `from statistics import mean, median, mode

waits = [2, 3, 3, 4, 13]
print(mean(waits), median(waits), mode(waits))`,
      output: '5 3 3',
      check: ['Which summary changes least when one unusually long wait gets even longer?', ['The mean', 'The median', 'The maximal wait'], 1, 'As long as that outlier stays above the middle, changing it does not change the median.'],
    },
    {
      title: 'Build NumPy arrays and inspect their structure',
      text: [
        'Import numpy as np. np.array() turns a list or tuple into an array. Nested equal-length sequences form a multidimensional array. Use dtype to select int, float, or bool at construction, and astype() to produce a converted array. All elements in an ordinary numerical array share a dtype.',
        'Inspect ndim for the number of axes, shape for their lengths, and size for the total number of elements. tolist() converts to nested Python lists when you need plain Python data. NumPy arrays support vectorized operations across elements.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

weights = np.array(((2, 4, 6), (1, 3, 5)), dtype=float)
print(weights.ndim, weights.shape, weights.size)
print(weights.dtype.kind)
print(weights.astype(int).tolist())`,
      output: '2 (2, 3) 6\nf\n[[2, 4, 6], [1, 3, 5]]',
    },
    {
      title: 'Calculate element by element',
      text: [
        'Use +, -, *, /, %, //, and ** to add, subtract, multiply, divide, take remainders, floor-divide, or raise array values to a power element by element. Broadcasting lets a scalar or appropriately shaped smaller array work across a larger one.',
        'Check the resulting dtype when an operation changes how values are represented. For example, true division returns floating-point results from integer input. An explicit conversion may truncate fractions, so choose it deliberately.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

seats = np.array([5, 8, 11])
print((seats + 2).tolist(), (seats - 2).tolist())
print((seats * 2).tolist(), (seats / 2).tolist())
print((seats % 2).tolist(), (seats // 2).tolist())
print((seats ** 2).tolist())`,
      output: '[7, 10, 13] [3, 6, 9]\n[10, 16, 22] [2.5, 4.0, 5.5]\n[1, 0, 1] [2, 4, 5]\n[25, 64, 121]',
    },
    {
      title: 'Index, slice, reshape, and mark missing data',
      text: [
        'An index such as values[1, 0] selects a row and column. Slices select ranges along either axis. A step of -1 reverses an axis, while transpose swaps rows and columns. A simple slice can share memory with the original array, so copy it if you need independent edits.',
        'reshape() changes the dimensions while keeping the element count. flatten() makes a one-dimensional copy. np.zeros() creates a numeric array filled with meaningful zeroes. To mark unknown values in a floating-point array, use np.nan and choose a NaN-aware function such as np.nanmean() for summaries that should ignore missing entries.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

grid = np.arange(1, 7).reshape(2, 3)
print(grid[1, 0])
print(grid[::-1, ::-1].tolist())
print(grid.T.flatten().tolist())
print(np.nanmean([2.0, np.nan, 8.0]))`,
      output: '4\n[[6, 5, 4], [3, 2, 1]]\n[1, 4, 2, 5, 3, 6]\n5.0',
    },
    {
      title: 'Generate sequences, repeats, and random samples',
      text: [
        'np.arange(start, stop, step) creates a half-open sequence with a fixed step. np.linspace() creates a fixed number of evenly spaced samples, including the endpoint by default. np.logspace() samples evenly spaced exponents, which produces values spaced by a constant ratio.',
        'Use np.tile() to repeat a whole pattern and np.repeat() to repeat its individual elements. In current NumPy, np.random.default_rng(seed) returns a generator with random() for values in [0, 1) and integers() for integers in a half-open interval. A fixed seed makes an exercise repeatable. Older exercises often use RandomState(seed).randint(), as shown here.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

print(np.linspace(0, 8, 3).tolist())
print(np.logspace(0, 2, 3).tolist())
print(np.tile([3, 5], 2).tolist(), np.repeat([3, 5], 2).tolist())
sample = np.random.RandomState(7).randint(0, 5, size=(2, 3))
print(sample.shape, bool((sample < 5).all()))`,
      output: '[0.0, 4.0, 8.0]\n[1.0, 10.0, 100.0]\n[3, 5, 3, 5] [3, 3, 5, 5]\n(2, 3) True',
    },
    {
      title: 'Summarize a matrix along an axis',
      text: [
        'NumPy includes min, max, mean, median, variance, percentile, and standard deviation. With no axis, a reduction summarizes all values. For a two-dimensional table, axis=0 summarizes down the rows and produces one result per column. axis=1 summarizes across the columns and produces one result per row.',
        'np.var() and np.std() default to dividing by the full element count. Specify ddof=1 when the calculation calls for the sample estimate based on one fewer degree of freedom. A Boolean mask selects only the values meeting a condition.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

readings = np.array([[2, 4], [6, 8]])
print(readings.min(), readings.max(), np.median(readings))
print(readings.mean(axis=0).tolist())
print(readings.mean(axis=1).tolist())
print(readings[readings >= 6].tolist())`,
      output: '2 8 5.0\n[4.0, 6.0]\n[3.0, 7.0]\n[6, 8]',
    },
    {
      title: 'Compute dot products, matrix products, and determinants',
      text: [
        'The dot product of two equal-length vectors sums the products of corresponding elements. Matrix multiplication with @ or np.matmul() combines each row of the first matrix with each column of the second. The inner dimensions must agree. The * operator multiplies corresponding elements, subject to broadcasting.',
        'Use np.linalg.det() to compute a square matrix’s determinant. For a two-by-two array with first row [a, b] and second row [c, d], its determinant is a*d - b*c. A zero determinant indicates that the matrix has no inverse. Numerical work may require a tolerance when checking for near zero.',
      ],
      packages: ['numpy'],
      code: `import numpy as np

print(np.dot([2, 3], [4, 5]))
transform = np.array([[2, 1], [0, 3]])
print((transform @ np.array([[4], [2]])).tolist())
print(round(float(np.linalg.det(transform))))`,
      output: '23\n[[10], [6]]\n6',
    },
  ],
  25: [
    {
      title: 'Build a Series with labels',
      text: [
        'Install pandas in your project environment and import it as pd. A Series is a one-dimensional collection with a labeled index. pandas supplies integer labels by default. You can pass index explicitly, create a Series from the keys and values of a dictionary, or repeat a scalar across a chosen index.',
        'Use a NumPy sequence such as linspace when you need evenly spaced numerical values. When two Series are combined, pandas aligns entries by label. Different labels can yield missing results, even when the two Series have the same number of values.',
      ],
      packages: ['pandas', 'numpy'],
      code: `import numpy as np
import pandas as pd

print(pd.Series([7, 4]).index.tolist())
print(pd.Series({'east': 7, 'west': 4}).loc['west'])
print(pd.Series(2, index=['east', 'west']).tolist())
print(pd.Series(np.linspace(0, 4, 3)).tolist())`,
      output: '[0, 1]\n4\n[2, 2]\n[0.0, 2.0, 4.0]',
    },
    {
      title: 'Build a DataFrame from rows or columns',
      text: [
        'A DataFrame is a two-dimensional table with row and column labels. Build it from lists of rows with explicit columns, from a dictionary of equally sized columns, or from a list of dictionaries where each mapping represents a row.',
        'Select one column with table["column"] to get a Series. Use a list of names to keep the result a DataFrame, even if it contains only one column. Row dictionaries can omit keys, in which case the corresponding cells are missing.',
      ],
      packages: ['pandas'],
      code: `import pandas as pd

from_rows = pd.DataFrame([['Loft', 18], ['Hall', 40]], columns=['room', 'seats'])
from_columns = pd.DataFrame({'room': ['Loft', 'Hall'], 'seats': [18, 40]})
from_records = pd.DataFrame([{'room': 'Loft', 'seats': 18}, {'room': 'Hall', 'seats': 40}])
print(from_rows.equals(from_columns), from_columns.equals(from_records))
print(from_rows['room'].tolist())`,
      output: "True True\n['Loft', 'Hall']",
    },
    {
      title: 'Read CSV and explore the table before analyzing',
      text: [
        'Use pd.read_csv() with a filename or a readable file-like object. Inspect head(), tail(), shape, and columns to confirm the file produced the table you expect. dtypes and info() help spot numeric columns that were read as text. describe() summarizes numerical columns and is a starting point for spotting unusual values.',
        'Check for missing values before aggregation. Count them with isna().sum(), and choose whether to preserve, remove, or fill them based on what they mean. A missing sales count and a recorded zero can describe different situations.',
      ],
      packages: ['pandas'],
      code: String.raw`from io import StringIO
import pandas as pd

source = StringIO('room,seats\nLoft,18\nHall,40\nStudio,\n')
table = pd.read_csv(source)
print(table.shape, table.columns.tolist())
print(table.head(1)['room'].tolist(), table.tail(1)['room'].tolist())
print(table['seats'].isna().sum())`,
      output: "(3, 2) ['room', 'seats']\n['Loft'] ['Studio']\n1",
      check: ['You need to know how many seat counts are missing. Which expression answers that?', ['table["seats"].isna().sum()', 'table["seats"].sum()', 'table.head()'], 0, 'isna() marks missing values with True, and sum() counts those marks.'],
    },
    {
      title: 'Calculate, convert, and format columns',
      text: [
        'Assign a new column with a vectorized expression such as table["total"] = table["price"] * table["quantity"]. Use map() for a one-value transformation when no appropriate column operation exists. Update a filtered set of cells in one .loc[row_mask, column] assignment.',
        'Inspect dtypes and use astype() for known conversions. pd.to_numeric() can turn unexpected strings into missing values with errors="coerce". Keep a numeric column for calculations and produce a separate formatted display if you need currency labels or fixed decimal places.',
      ],
      packages: ['pandas'],
      code: `import pandas as pd

stock = pd.DataFrame({'item': ['paper', 'ink'], 'price': ['2.50', '4.00'], 'quantity': [4, 3]})
stock['price'] = pd.to_numeric(stock['price'])
stock['total'] = stock['price'] * stock['quantity']
stock.loc[stock['item'] == 'ink', 'quantity'] = 2
stock['total'] = stock['price'] * stock['quantity']
print(stock['total'].map('{:.2f}'.format).tolist())`,
      output: "['10.00', '8.00']",
    },
    {
      title: 'Filter, sort, and aggregate rows',
      text: [
        'A Boolean mask has one True or False value for each row. Use it with .loc to select matching rows. Combine masks with & for both conditions, | for either, and ~ for negation. Parenthesize each comparison. For a text search, str.contains() supports ignored case and explicit missing-value handling.',
        'Use sort_values() to order the filtered result and groupby() to summarize observations by a category. Keep enough context to explain how filtering, missing records, and sorting decisions affected your result.',
      ],
      packages: ['pandas'],
      code: `import pandas as pd

events = pd.DataFrame({'title': ['Python picnic', 'Sewing circle', 'Python lab'], 'room': ['Park', 'Hall', 'Park'], 'seats': [18, 15, 8]})
mask = events['title'].str.contains('python', case=False, na=False) & (events['seats'] >= 10)
print(events.loc[mask, 'title'].tolist())
print(events.sort_values('seats')['title'].tolist())
print(events.groupby('room')['seats'].sum().to_dict())`,
      output: "['Python picnic']\n['Python lab', 'Sewing circle', 'Python picnic']\n{'Hall': 15, 'Park': 26}",
    },
  ],
  26: [
    {
      title: 'Set up a Flask project',
      text: [
        'Flask connects an incoming HTTP request to a Python function that builds a response. Start in a project folder with a virtual environment, an application module such as app.py, a templates folder for HTML, and a static folder for CSS, JavaScript, and images.',
        'Install Flask in that environment. Once app.py creates the Flask application, flask --app app run starts a development server. Use the development server and debugger only on your own machine while learning. You can exercise the same application without starting a listener by using Flask’s test client.',
      ],
      code: `python -m pip install Flask
python -m flask --app app run`,
      local: true,
      language: 'shell',
    },
    {
      title: 'Connect routes to functions',
      text: [
        'Decorate a view function with @app.route() to bind a URL to it. You can set methods=["GET"] for a route that reads information, or use @app.get() in recent Flask versions. A dynamic segment like <int:day> matches integers and passes the converted value to the view.',
        'Return a string for a simple HTML response, or include a status code when the outcome requires one. A valid application route can still return a 404 when the requested resource does not exist. Testing both success and missing-resource paths checks both the routing and the view.',
      ],
      local: true,
      code: `from flask import Flask

app = Flask(__name__)
sessions = {1: 'Drawing'}

@app.route('/sessions/<int:day>', methods=['GET'])
def session(day):
    name = sessions.get(day)
    if name is None:
        return 'Session not found', 404
    return f'Day {day}: {name}'

with app.test_client() as client:
    print(client.get('/sessions/1').get_data(as_text=True))
    print(client.get('/sessions/9').status_code)`,
      output: 'Day 1: Drawing\n404',
      check: ['What type reaches the view after a path matches <int:day>?', ['A list of digits', 'An integer', 'A dictionary'], 1, 'The int route converter checks the segment and supplies the converted value.'],
    },
    {
      title: 'Render templates with Python data',
      text: [
        'Place HTML templates in the templates folder and call render_template("page.html", title=title, rows=rows) from the Python view. Jinja inserts values with double braces and uses control blocks for loops and conditions. Keep calculations and data gathering in Python, then pass the result to the template for display.',
        'Flask enables escaping for standard HTML templates, so text such as an ampersand is represented safely in markup. Avoid disabling escaping on visitor-submitted text. For a practice text analyzer, compute word and character counts in Python and let the template render those counts.',
      ],
      local: true,
      code: `from flask import Flask, render_template_string

app = Flask(__name__)
with app.app_context():
    html = render_template_string('<h1>{{ title }}</h1>', title='Arts & Crafts')
    print(html)`,
      output: '<h1>Arts &amp; Crafts</h1>',
    },
    {
      title: 'Share navigation, layout, and static assets',
      text: [
        'Put the common page shell and navigation in a base template. Give its main content a named block. Individual pages extend the layout and fill that block while keeping their shared header and footer consistent.',
        'Use url_for() with the view’s endpoint name to generate navigation links. For CSS and other static files, use url_for("static", filename="site.css"). This keeps templates independent of route URL changes and keeps assets in the application’s public static directory.',
      ],
    },
    {
      title: 'Prepare the app to run on a hosting platform',
      text: [
        'For deployment, record dependencies in requirements.txt and choose a production server for Flask’s WSGI application. A hosting platform may read a start command from its settings or from a Procfile, such as web: gunicorn app:app when app.py exposes app and Gunicorn is installed in the hosting environment.',
        'A typical repository-based deployment connects a hosting account to the project, supplies environment variables through the host, builds from the tracked source, and runs the configured start command. The original lesson uses Heroku for this workflow. Review the platform’s current deployment instructions before trying those steps. Test your routes and static assets at the deployed address.',
      ],
    },
  ],
  27: [
    {
      title: 'Understand MongoDB documents and collections',
      text: [
        'MongoDB stores BSON documents in collections within a database. A document can contain named fields, arrays, and nested documents. Its _id identifies it in its collection. Records can have different fields, although keeping a consistent shape makes validation and queries easier.',
        'Relational SQL databases commonly organize rows in tables and model relationships with keys. A document database often groups information that is read together in one document. Consider access patterns, relationships, validation, and transaction needs when choosing where to store data.',
      ],
      check: ['What identifies a document in a collection?', ['The name of its first field', 'Its _id value', 'Its position in a sorted query'], 1, 'A sort can change the order. _id is the document identity.'],
    },
    {
      title: 'Connect PyMongo to an application',
      text: [
        'Install pymongo locally and pass a MongoDB connection URI to MongoClient. Use the URI from your authorized deployment and keep it in an environment variable such as MONGODB_URI. Use a database account with the permissions needed for the application.',
        'A Flask application can create a client for reuse by its views. Select a database and collection with client["workshop"]["rooms"]. The database and collection can be created explicitly or appear on the first successful write. Close the client when the application shuts down. Use a local practice database or a fixture for exercises.',
      ],
      code: 'python -m pip install pymongo',
      local: true,
      language: 'shell',
    },
    {
      title: 'Create one or many documents',
      text: [
        'Pass one dictionary to insert_one() or a list of dictionaries to insert_many(). PyMongo returns the inserted ID or IDs. If you leave out _id, the driver can assign an ObjectId. Validate fields you depend on, such as a room name and a positive capacity, before inserting.',
        'This local fixture uses explicit identifiers so the examples can focus on query behavior without a database service. In a real collection, a duplicate _id fails the uniqueness check.',
      ],
      code: `rooms = [
    {'_id': 'r1', 'name': 'Loft', 'seats': 18},
    {'_id': 'r2', 'name': 'Gallery', 'seats': 30},
]
rooms.append({'_id': 'r3', 'name': 'Studio', 'seats': 12})
print([room['_id'] for room in rooms])`,
      output: "['r1', 'r2', 'r3']",
    },
    {
      title: 'Find records by ID, filter, and projection',
      text: [
        'find_one(filter) returns the first match or None. Use find(filter) for a cursor you can iterate. A filter such as {"seats": {"$gte": 18}} compares values numerically. Other query operators include $lt for less than and $in for membership. Query by _id for a unique record and convert a URL string to ObjectId if that is the type stored.',
        'Projection controls the fields returned. For example, {"name": 1, "_id": 0} includes name and excludes _id. For a public-facing service, construct query filters from validated input fields and explicitly choose fields that the response may expose.',
      ],
      code: `rooms = [{'name': 'Loft', 'seats': 18}, {'name': 'Gallery', 'seats': 30}, {'name': 'Studio', 'seats': 12}]
matching = [{'name': room['name']} for room in rooms if room['seats'] >= 18]
print(matching)`,
      output: "[{'name': 'Loft'}, {'name': 'Gallery'}]",
    },
    {
      title: 'Sort and limit cursor results',
      text: [
        'Call sort() and limit() on the cursor before iterating it. For example, collection.find({}).sort([("seats", -1), ("_id", 1)]).limit(5) returns up to five records by descending capacity, then ascending ID to break ties. Indexes support query and ordering patterns as the collection grows.',
        'Choose a stable ordering whenever users expect consistent pages. When a filter matches fewer records than the limit, a cursor gives you just the matching records.',
      ],
    },
    {
      title: 'Update, delete, and manage a collection',
      text: [
        'Use update_one(filter, {"$set": changes}) to change selected fields in one document. Use update_many() to apply the same update to every match. Check matched_count and modified_count separately, since an existing record can already contain the intended value.',
        'delete_one() removes one matching document, while delete_many() removes all matches. Check deleted_count and use a specific filter for individual records. drop() removes the collection and its indexes. Practice those operations on a collection created for your exercise.',
      ],
    },
  ],
  28: [
    {
      title: 'Describe the API contract',
      text: [
        'An application programming interface lets one program ask another program to do work. For a web API, a contract describes the paths and methods customers can use, what data they send, and what outcomes they can expect. A client can be another Python program, a phone app, or a website.',
        'When building an API, name the resources and fields, settle the operations each resource supports, and document successful and failed requests. Practice with an example data set so you can reason about the contract before adding storage or deployment.',
      ],
    },
    {
      title: 'Read HTTP request and response lines',
      text: [
        'HTTP describes requests and responses exchanged between clients and servers. In the HTTP/1.1 text representation, a request starts with a method, a request target such as /rooms?floor=2, and a version. A response begins with its HTTP version and status code, with an optional reason phrase.',
        'Headers follow the start line. A blank line separates them from an optional message body. HTTP versions that use binary framing keep the same ideas even when they encode the message differently.',
      ],
      code: String.raw`message = 'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{"room":"Loft"}'
head, body = message.split('\r\n\r\n', 1)
status_line, *headers = head.split('\r\n')
print(status_line.split()[1])
print(headers[0])
print(body)`,
      output: '200\nContent-Type: application/json\n{"room":"Loft"}',
    },
    {
      title: 'Interpret headers, JSON, and status codes',
      text: [
        'Headers describe the message and how to handle it. Content-Type identifies the actual body format. Accept tells a server which formats a client can receive. Parse the body according to its format, then validate the data before relying on fields.',
        'A 2xx code reports success, including 200 OK, 201 Created, and 204 No Content. A 4xx code generally reports a problem completing the request, such as unknown resource 404 or invalid request 400. A 5xx code means the server failed. A successful status does not guarantee the body contains the fields your application expects.',
      ],
      code: `import json

response = {'status': 200, 'body': '{"room": "Loft", "available": true}'}
if response['status'] == 200:
    data = json.loads(response['body'])
    print(data['room'], data['available'])`,
      output: 'Loft True',
      check: ['Which header tells a client the format of a body it received?', ['Accept', 'Content-Type', 'Host'], 1, 'Content-Type describes the body’s media type. Accept lists formats the requesting client can handle.'],
    },
    {
      title: 'Choose methods that express the operation',
      text: [
        'GET retrieves a representation and should avoid changing the resource. HEAD returns metadata without the body. POST submits an operation and commonly creates a resource within a collection. PUT replaces the representation at a known resource address, PATCH makes a partial change, and DELETE removes a resource.',
        'GET, HEAD, PUT, and DELETE are idempotent by their defined semantics. Repeating the same request has the same intended effect on server state as sending it once. Status codes can still differ between attempts. For operations such as a POST that creates a new record, design retries with care.',
      ],
    },
  ],
  29: [
    {
      title: 'Start a FastAPI app and open its interactive docs',
      text: [
        'A FastAPI app pairs a URL path and an HTTP method with a Python function. @app.get("/health") tells FastAPI to run the function on a GET request to /health. Returning a Python dictionary sends a JSON response.',
        'Use Python 3.10 or newer for this local lab. In a virtual environment, run python -m pip install "fastapi[standard]". Save the example as app.py and run fastapi dev app.py --port 8001. Visit http://127.0.0.1:8001/docs to try the route.',
        'FastAPI builds an OpenAPI description of the routes and data shapes. The interactive page at /docs uses that description. The raw description lives at /openapi.json.',
      ],
      local: true,
      code: `from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"ready": True}`,
      output: '{"ready":true}',
      variation: 'Add a GET /welcome route that returns a short message, then try both routes from /docs.',
    },
    {
      title: 'Retrieve a collection or a record with GET',
      text: [
        'A collection URL such as /api/bookmarks returns a list, which may be empty. An item URL such as /api/bookmarks/2 returns one entry. In FastAPI, declare {bookmark_id} in the URL and bookmark_id: int in the function. FastAPI reads and validates the ID before calling your code.',
        'Raise HTTPException(404, detail="Bookmark not found") when a valid ID is missing. A segment such as abc cannot become an integer and gets a validation response. Run this example with python app.py after installing "fastapi[standard]". TestClient makes requests without a running web server.',
      ],
      local: true,
      code: `from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
bookmarks = {1: {'id': 1, 'name': 'Sketch ideas'}}

@app.get('/api/bookmarks')
def list_bookmarks():
    return list(bookmarks.values())

@app.get('/api/bookmarks/{bookmark_id}')
def get_bookmark(bookmark_id: int):
    record = bookmarks.get(bookmark_id)
    if record is None:
        raise HTTPException(status_code=404, detail='Bookmark not found')
    return record

if __name__ == '__main__':
    with TestClient(app) as client:
        print(len(client.get('/api/bookmarks').json()))
        print(client.get('/api/bookmarks/1').json()['name'])
        print(client.get('/api/bookmarks/5').status_code)
        print(client.get('/api/bookmarks/abc').status_code)`,
      output: '1\nSketch ideas\n404\n422',
      variation: 'Add bookmark 5 and rerun the tests. Explain why the last response stays 422.',
    },
    {
      title: 'Create a resource with POST',
      text: [
        'A Pydantic BaseModel lists the fields a JSON request body should contain. When a route receives a model parameter, FastAPI checks the body and gives the function a Python object. An invalid or missing field normally produces a 422 response before the route changes anything.',
        'Declare 201 for a successful creation. Set a Location header to the URL where the client can retrieve the new record. The server assigns the ID and adds it to the response.',
        'The schema below strips outside whitespace and then checks that the name has at least one character. An empty name and an all-space name both fail. The example assigns IDs in memory, so its records are lost when the program restarts.',
      ],
      local: true,
      code: `from typing import Annotated
from fastapi import FastAPI, Response
from fastapi.testclient import TestClient
from pydantic import BaseModel, StringConstraints

app = FastAPI()
bookmarks = []

class BookmarkInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

@app.post('/api/bookmarks', status_code=201)
def create_bookmark(item: BookmarkInput, response: Response):
    record = {'id': len(bookmarks) + 1, 'name': item.name}
    bookmarks.append(record)
    response.headers['Location'] = f"/api/bookmarks/{record['id']}"
    return record

with TestClient(app) as client:
    created = client.post('/api/bookmarks', json={'name': '  Study plan '})
    invalid = client.post('/api/bookmarks', json={'name': ' '})
    print(created.status_code, created.json()['name'])
    print(created.headers['Location'])
    print(invalid.status_code, len(bookmarks))`,
      output: '201 Study plan\n/api/bookmarks/1\n422 1',
      check: ['What should a successful creation return?', ['404 with the collection path', '201 with the created record and its location', '204 with an error message'], 1, '201 reports creation and a Location header tells the client where to retrieve the new record.'],
    },
    {
      title: 'Replace or remove a record',
      text: [
        'For a PUT replacement, validate the whole new representation, check whether the target exists under your contract, and save the replacement under that ID. A PATCH route is available when you need to change selected fields. In either case, preserve server-controlled fields such as the record’s ID.',
        'In FastAPI, use @app.put() and @app.delete() to register the operations. A DELETE route can return Response(status_code=204) with an empty body. Raise HTTPException when the requested ID is missing. In a database version, use replace_one() and delete_one() and check the result to see whether the record existed.',
      ],
      variation: 'Write down the expected status and body for a valid PUT, a valid DELETE, and a DELETE for an unknown ID. Use those expectations as test cases on the next page.',
    },
    {
      title: 'Test the create, replace, and delete sequence',
      text: [
        'TestClient sends HTTP-style requests to a FastAPI app in the same Python process. Test an entire sequence. Create a bookmark, read the Location header, replace its name, and remove it. A GET after deletion checks that the record really went away.',
        'The counter assigns a new ID even after you delete an old record. The dictionary keeps data until the application restarts. For a persistent version, store records in a database and validate IDs before querying.',
      ],
      local: true,
      code: `from itertools import count
from typing import Annotated
from fastapi import FastAPI, HTTPException, Response
from fastapi.testclient import TestClient
from pydantic import BaseModel, StringConstraints

app = FastAPI()
bookmarks = {}
ids = count(1)

class BookmarkInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

@app.get('/api/bookmarks')
def list_bookmarks():
    return list(bookmarks.values())

@app.get('/api/bookmarks/{bookmark_id}')
def read_bookmark(bookmark_id: int):
    if bookmark_id not in bookmarks:
        raise HTTPException(status_code=404, detail='Bookmark not found')
    return bookmarks[bookmark_id]

@app.post('/api/bookmarks', status_code=201)
def create_bookmark(item: BookmarkInput, response: Response):
    bookmark_id = next(ids)
    record = {'id': bookmark_id, 'name': item.name}
    bookmarks[bookmark_id] = record
    response.headers['Location'] = f'/api/bookmarks/{bookmark_id}'
    return record

@app.put('/api/bookmarks/{bookmark_id}')
def replace_bookmark(bookmark_id: int, item: BookmarkInput):
    read_bookmark(bookmark_id)
    bookmarks[bookmark_id] = {'id': bookmark_id, 'name': item.name}
    return bookmarks[bookmark_id]

@app.delete('/api/bookmarks/{bookmark_id}', status_code=204)
def delete_bookmark(bookmark_id: int):
    if bookmarks.pop(bookmark_id, None) is None:
        raise HTTPException(status_code=404, detail='Bookmark not found')
    return Response(status_code=204)

if __name__ == '__main__':
    with TestClient(app) as client:
        created = client.post('/api/bookmarks', json={'name': 'Music'})
        location = created.headers['Location']
        print(created.status_code, location)
        updated = client.put(location, json={'name': 'Study music'})
        print(updated.status_code, updated.json()['name'])
        print(client.delete(location).status_code)
        print(client.get(location).status_code)`,
      output: '201 /api/bookmarks/1\n200 Study music\n204\n404',
      variation: 'Add a test that posts a blank name and checks that the list size stays the same. Then try replacing an unknown ID and expect 404.',
    },
  ],
  30: [
    {
      title: 'Review what you can build now',
      text: [
        'Think back to a program that once needed several attempts. Explain what its variables represent, how data moves through it, and which tests tell you it does the intended work. Revisit the lessons you still consult often. Those are good candidates for a small independent exercise.',
        'A useful capstone takes a small data set, checks or normalizes its records, and returns a result someone can act on. A volunteer planner could read a CSV, group sign-ups by activity, and report how many places remain. Its first version can run from the terminal. A web interface can reuse the same underlying functions.',
      ],
    },
    {
      title: 'Test a capstone calculation with a small fixture',
      text: [
        'Start with a handful of rows where you can calculate the result by hand. Once the normal case works, try an empty file, a duplicated name, an unknown activity, and capacity at its limit. A test tells you which assumption failed when an improvement changes the result.',
      ],
      code: String.raw`import csv
from collections import Counter
from io import StringIO

source = StringIO('activity,name\nDrawing,Mina\nMusic,Jules\nDrawing,Kay\n')
totals = Counter(row['activity'] for row in csv.DictReader(source))
for activity, capacity in sorted({'Music': 3, 'Drawing': 2}.items()):
    available = capacity - totals[activity]
    print(f'{activity}: {available} open')`,
      output: 'Drawing: 0 open\nMusic: 2 open',
      check: ['Which test most directly checks how this calculation treats a full activity?', ['An activity with no bookings', 'An activity whose booking count equals capacity', 'A second activity with a different name'], 1, 'Matching capacity should produce exactly zero places open.'],
    },
    {
      title: 'Reflect and share specific feedback',
      text: [
        'Write down one concept you can explain without looking it up, one mistake you learned to diagnose, and one question you still have. Point to an example that changed your understanding. A short note with concrete details is useful feedback for a teacher, study group, or future self.',
        'When sharing your project, include what it does, how to run it, a small example input and output, and a limitation you know about. Choose a next feature that gives you a chance to practice the concept you want to improve.',
      ],
    },
  ],
};
