"""Build the public lesson catalog from original activities and source references."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from curriculum.source.lesson_guidance import DAYS, KEY_IDEAS, SOURCE_GOALS
from curriculum.source.lesson_tasks_1 import TASKS_1
from curriculum.source.lesson_tasks_2 import TASKS_2

BOOK_TASKS = {**TASKS_1, **TASKS_2}

UPSTREAM = ROOT.parent / '30-Days-Of-Python'
BASE = 'https://github.com/Asabeneh/30-Days-Of-Python/blob/50c11a80a6e3924a7be58c89f409697e12cb4d70/'

# Title | short explanation | task | starter code | expected output | hint
LESSONS = r'''Introduction|Python evaluates expressions and prints values with print(). Predict the result before running the code.|Print the result of multiplying 7 by 6.|# Write one print call.|42|Put the multiplication inside print(...).
Variables and built-ins|A variable names a value. Built-ins such as len() and type() let you inspect the values you have.|Assign Python to a variable named language and print how many characters it has.|language = ''\n# Print its length.|6|len(language) returns the character count.
Operators|Use // for whole groups and % for a remainder. They are useful for batching items.|Make groups of 5 from 23 items. Print the number of full groups, then the leftover count.|items = 23\nsize = 5|4\n3|Use // and % in two separate print calls.
Strings|Strings are immutable. Slicing uses start-inclusive and stop-exclusive indexes.|Print the characters from indexes 2 through 5 of telemetry.|word = 'telemetry'|leme|Use word[2:6].
Lists|Lists retain order and can grow. append() modifies the list in place.|Append 8 to the readings and print the last two readings as a list.|readings = [3, 5, 7]|[7, 8]|Append first, then slice using a negative start index.
Tuples|A tuple is an ordered collection that you cannot change in place. Unpacking gives names to its elements.|Unpack the tuple into x and y. Print x plus y.|position = (4, 9)|13|Write x, y = position before the print call.
Sets|A set keeps unique values. Intersection finds members shared by both sets.|Print the number of tags shared by the two sets.|first = {'python', 'api', 'git'}\nsecond = {'git', 'python', 'sql'}|2|The & operator intersects sets.
Dictionaries|Dictionaries map unique keys to values. get() can provide a default for missing keys.|Use a dictionary to count the readings by sensor. Print the count for front.|sensors = ['front', 'rear', 'front', 'side']\ncounts = {}|2|Inside a loop, update counts using counts.get(sensor, 0) + 1.
Conditionals|An if branch runs only when its condition is true. elif checks another condition after an earlier branch fails.|Print ready if battery is at least 50. Otherwise print charge.|battery = 73|ready|Check battery >= 50 and put the print call inside the branch.
Loops|A for loop visits each item. An accumulator keeps a running value across iterations.|Use a loop to add the three readings and print the total.|readings = [2, 4, 6]\ntotal = 0|12|Add the current reading to total inside the loop, then print after the loop.
Functions|A function separates inputs from behavior. return supplies a result to the caller.|Implement double so calling it with 9 prints 18.|def double(value):\n    pass\n\nprint(double(9))|18|Return the product of value and 2.
Modules|An import lets a program reuse functions and constants defined elsewhere.|Import math and print the whole-number square root of 81.|# Import math here.|9|Use math.isqrt(81).
List comprehensions|A comprehension builds a list by transforming and optionally filtering values.|Use a comprehension to print the squares of the even numbers from the list.|values = [1, 2, 3, 4, 5]|[4, 16]|Place a filter after the for clause.
Higher-order functions|Functions can be passed to other functions. A key function tells sorted() what to compare.|Sort the names by length and print the resulting list.|names = ['Mina', 'Bo', 'Sorae']|['Bo', 'Mina', 'Sorae']|Pass len as the key to sorted().
Python errors|An exception name narrows down what failed. Read the failing line and inspect the values on that line.|Fix the TypeError so the code prints the sum of the two numbers.|print('7' + 3)|10|Convert the numeric string to an integer before adding.
Date and time|Date objects support arithmetic with timedeltas, including across month boundaries.|Add three days to the given date and print the resulting date.|from datetime import date, timedelta\nstart = date(2026, 11, 29)|2026-12-02|Add timedelta(days=3) to start.
Exception handling|Catch the exception you can recover from. Keep the normal path visible.|Catch the error from int('offline') and print invalid inside the handler.|value = 'offline'\n# Add try and except.|invalid|int raises ValueError for this string.
Regular expressions|Regular expressions match text patterns. findall() returns all non-overlapping matches.|Use re.findall to print the digit sequences in this line.|import re
import sys\nline = 'port 8000, retry 3'|['8000', '3']|One or more digits is represented by r'\d+'.
File handling|A with block closes a file when you leave the block. Encoding determines how text is decoded.|Read readings.txt and print the number of lines it contains. The file is preloaded.|# Open readings.txt in text mode.|3|Use a with block and count the lines returned by the file.
Package management|pip installs packages for the selected Python interpreter. A requirements file records the dependencies a project needs.|Print the package name and pinned version on separate lines.|requirement = 'requests==2.32.5'|requests\n2.32.5|Split the string at == and unpack the two parts.
Classes and objects|A class describes behavior and instance data. self refers to the particular object receiving a method call.|Complete Counter.add() and print the count after calling it twice.|class Counter:\n    def __init__(self):\n        self.count = 0\n\n    def add(self):\n        pass\n\ncounter = Counter()\ncounter.add()\ncounter.add()\nprint(counter.count)|2|Increment self.count rather than a temporary local variable.
Web scraping|Parse the structure of HTML before extracting data. A saved page gives you a repeatable fixture.|Use the supplied HTML string and print the page title without its tags.|html = '<title>Telemetry Lab</title><p>Readings</p>'|Telemetry Lab|For this fixed fixture, split once at the opening tag and again at the closing tag.
Virtual environments|A virtual environment separates a project's interpreter and installed packages from other projects.|Print True if the interpreter's prefix differs from its base prefix. The browser run can print False.|import sys\n# Print one comparison.|False|Compare sys.prefix and sys.base_prefix with !=.
Statistics|A median is the middle value after sorting. It is less sensitive to a single large outlier than the mean.|Calculate and print the median of these response times.|from statistics import median\nlatencies = [9, 10, 11, 12, 700]|11|Call the imported median function on latencies.
Pandas|A DataFrame stores named data columns. A boolean mask selects rows that meet a condition.|Create a DataFrame from the readings and print how many rows have a value greater than 4.|import pandas as pd\nframe = pd.DataFrame({'value': [1, 4, 6, 8]})|2|Filter frame using frame['value'] > 4, then count the rows.
Python on the web|A route associates a method and a URL path with a handler. The handler produces a response.|Create a response dictionary with status set to ok. Serialize it to JSON and print it.|import json\nresponse = {}|{"status": "ok"}|Pass the response dictionary into json.dumps().
Python with MongoDB|MongoDB stores documents with fields. A filter specifies which documents should be returned.|Simulate a filter by printing the names whose active field is True.|devices = [{'name': 'rover', 'active': True}, {'name': 'arm', 'active': False}]|['rover']|Use a comprehension with a condition on each device's active field.
APIs|An HTTP request includes a method and URL. Parse a JSON response before reading its fields.|Parse this sample API response and print its temperature value.|import json\nbody = '{"station":"lab","temperature":21}'|21|Use json.loads(body), then access the temperature key.
Build an API with FastAPI|Create typed routes and validate JSON before adding or updating records.|Print accepted only when sensor is a nonempty string. Otherwise print invalid.|payload = {'sensor': ''}|invalid|Use payload.get('sensor') before checking its type and content.
Course review|Combining functions, lists, and error handling turns small exercises into programs you can explain and maintain.|Write a function that ignores values that cannot be converted to an integer and prints the sum of the valid values.|readings = ['2', 'offline', '5']\n# Write and call a function.|7|Try int(value) for each reading and handle ValueError inside the loop.'''

# Task, setup, verification, and evidence are presented together in the lab.
LABS = {
    20: ('Install and list a dependency', 'Create a folder and run python -m venv .venv. Activate it, then run python -m pip install requests and python -m pip freeze > requirements.txt.', 'Run python -m pip show requests. The output includes Name: requests. Open requirements.txt and locate a pinned requests version.'),
    22: ('Extract page data', 'Create a virtual environment and install requests and beautifulsoup4. Fetch https://example.com and extract its title with BeautifulSoup. Set a request timeout.', 'Run python scrape.py. It prints the title Example Domain. Save the HTML as a test fixture and confirm the parser works offline.'),
    23: ('Check interpreter isolation', 'Run python -m venv .venv. Activate with .venv\\Scripts\\Activate.ps1 on PowerShell or source .venv/bin/activate on macOS/Linux.', 'Run python -c "import sys; print(sys.prefix != sys.base_prefix)" inside the environment and after deactivate. Compare True and False.'),
    25: ('Analyze a CSV with pandas', 'In a virtual environment install pandas. Create readings.csv with a value column and one reading per row. Load it with pandas.read_csv and select the values above 4.', 'Run python analyze.py using 1, 4, 6, and 8 as the rows. It prints 2. Change one input and check that the count updates.'),
    26: ('Run a Flask site', 'In a virtual environment install Flask. Create app.py with a Flask application and a GET route at / that returns Practice Lab. Run python -m flask --app app run.', 'From a second terminal, run curl.exe -i http://127.0.0.1:5000/ (curl on macOS/Linux). Expect HTTP 200 and Practice Lab in the response body.'),
    27: ('Query documents with PyMongo', 'Start a local MongoDB Community instance or use a classroom-provided test database. Install pymongo. Create a practice collection and insert two device documents, one active and one inactive.', 'Run python mongo_lab.py using a filter for active: true. Confirm only the active document is printed. Use test data and keep connection credentials out of submissions.'),
    28: ('Read a JSON API', 'Install requests in a virtual environment. Fetch https://jsonplaceholder.typicode.com/todos/1 with a timeout and parse the JSON after checking the response status.', 'Run python fetch_todo.py. Expect an integer id of 1. Test the failure path in a separate run by asking for a missing resource.'),
    29: ('Build a FastAPI telemetry API', 'In a virtual environment, run python -m pip install "fastapi[standard]". Add GET /readings and POST /readings in app.py, using an in-memory list. Use a Pydantic model with a required sensor name.', 'Run fastapi dev app.py --port 8001 and open http://127.0.0.1:8001/docs. GET /readings should return an empty list. POST {"sensor":"front"} should return 201, and POST {} should return 422. GET again and verify that only the valid record was saved.'),
}

TRACES = {
    5: ('Append a reading', [['readings = [3, 5, 7]', '[3, 5, 7]'], ['readings.append(8)', '[3, 5, 7, 8]'], ['readings[-2:]', '[7, 8]']]),
    10: ('Follow the running total', [['total = 0', 'total = 0'], ['reading = 2', 'total = 2'], ['reading = 4', 'total = 6'], ['reading = 6', 'total = 12'], ['print(total)', '12']]),
    11: ('Trace a function call', [['double(9)', 'value = 9'], ['return value * 2', 'result = 18'], ['print(result)', '18']]),
}

BONUS = {
    8: ('Sensor histogram', 'Which sensor reported most often? Print the sensor name using counts and max().'),
    11: ('Normalize telemetry', 'Write normalize(value, maximum) and check that normalize(30, 60) returns 0.5.'),
    29: ('Validate robot readings', 'Extend your POST route to reject a reading without a numeric value, then verify both the accepted and rejected responses.'),
}

EXAMPLES = r'''print(3 + 5) → 8
tool = 'pip'\nprint(len(tool)) → 3
print(17 // 4, 17 % 4) → 4 1
print('python'[0:3]) → pyt
temperatures = [18, 21]\ntemperatures.append(24)\nprint(temperatures) → [18, 21, 24]
name, score = ('Min', 8)\nprint(score) → 8
print({1, 2, 3} & {2, 4}) → {2}
counts = {'rear': 2}\nprint(counts.get('front', 0)) → 0
speed = 0\nif speed == 0:\n    print('stopped') → stopped
count = 0\nfor label in ['left', 'right']:\n    count += 1\nprint(count) → 2
def add_tax(price):\n    return price + 2\n\nprint(add_tax(8)) → 10
import math\nprint(math.ceil(5.2)) → 6
print([n + 1 for n in [2, 4]]) → [3, 5]
print(sorted(['zebra', 'cat'], key=len)) → ['cat', 'zebra']
print(int('4') + 6) → 10
from datetime import date\nprint(date(2026, 1, 5).month) → 1
try:\n    print(int('n/a'))\nexcept ValueError:\n    print('skip') → skip
import re
import sys\nprint(re.findall(r'[A-Z]+', 'CAM-1 axis')) → ['CAM']
with open('notes.txt', 'w', encoding='utf-8') as file:\n    file.write('ready')\n# notes.txt now contains ready.
python -m pip show requests\n# Inspect the Name and Version fields.
class Light:\n    def __init__(self):\n        self.on = False\n\nprint(Light().on) → False
from html.parser import HTMLParser\n# Subclass HTMLParser to handle tags and text separately.
python -m venv .venv\n# This creates an isolated environment in the .venv folder.
from statistics import mean\nprint(mean([2, 4, 6])) → 4
import pandas as pd\nrows = pd.DataFrame({'port': [80, 443]})\nprint(len(rows)) → 2
from flask import Flask\napp = Flask(__name__)\n\n@app.get('/')\ndef home():\n    return '<h1>Practice Lab</h1>'
query = {'kind': 'motor'}\n# A PyMongo find(query) selects documents whose kind is motor.
import json\nprint(json.loads('{"alive": true}')['alive']) → True
from fastapi import FastAPI\napp = FastAPI()\n\n@app.get('/health')\ndef health():\n    return {'ready': True}
def safe_total(values):\n    return sum(value for value in values if isinstance(value, int))\n\nprint(safe_total([7, None, 2])) → 9'''.splitlines()


def source_tasks(path, day):
    goals = SOURCE_GOALS.get(day, '').split('|') if day in SOURCE_GOALS else []
    started = False
    level = ''
    fence = False
    number = 0
    parent = ''
    for line_no, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if line.lstrip().startswith(('```', '~~~')):
            fence = not fence
            continue
        if fence:
            continue
        if re.match(r'^##\s.*\bExercises?\b', line, re.I):
            started = True
            continue
        if not started:
            continue
        heading = re.search(r'^#{2,4}.*\bLevel\s+(\d+)', line, re.I)
        if heading:
            level = f'Level {heading[1]} · '
        item = re.match(r'^( *)(\d+)[.)]\s+\S', line)
        if not item:
            continue
        indent, ordinal = item.groups()
        if len(indent) < 4:
            parent = ordinal
        label = f'{parent}.{ordinal}' if len(indent) >= 4 and parent else ordinal
        number += 1
        yield {
            'id': f'source-{number}', 'kind': 'source', 'title': f'{level}Exercise {label}',
            'focus': goals[number - 1],
            'prompt': ('Build the original API exercise using FastAPI. Use the original exercise to identify the fields and behavior, then follow the FastAPI worked examples for setup, routing, and tests.' if day == 29
                       else 'Open the original exercise for its inputs and requirements. Use the editor for short scripts or your local project for tasks involving files, packages, or a running service.'),
            'source': f'{BASE}{path.relative_to(UPSTREAM).as_posix()}#L{line_no}',
        }
    if number != len(goals):
        raise ValueError(f'Day {day} has {number} source exercises and {len(goals)} descriptions.')


def build_course():
    days = []
    for day, line in enumerate(LESSONS.splitlines(), 1):
        title, summary, prompt, starter, expected, hint = line.split('|')
        path = UPSTREAM / 'readme.md' if day == 1 else next(next(UPSTREAM.glob(f'{day:02d}_Day*')).glob('*.md'))
        source = f'{BASE}{path.relative_to(UPSTREAM).as_posix()}'
        practice = {'id': 'practice', 'kind': 'python', 'title': 'Practice', 'prompt': prompt,
                    'starter': starter.replace(r'\n', '\n'), 'expected': expected.replace(r'\n', '\n'), 'hint': hint}
        if day == 19:
            practice['files'] = {'readings.txt': '12\n19\n21\n'}
        if day == 25:
            practice['packages'] = ['pandas']
        tasks = [practice, *BOOK_TASKS[day]]
        if day in LABS:
            name, setup, verify = LABS[day]
            tasks.append({'id': 'lab', 'kind': 'local', 'title': name, 'prompt': setup, 'verify': verify})
        tasks.extend(source_tasks(path, day))
        if day in BONUS:
            name, description = BONUS[day]
            tasks.append({'id': 'bonus', 'kind': 'source', 'title': name, 'prompt': description, 'optional': True})
        example_lines = EXAMPLES[day - 1].replace(r'\n', '\n')
        example_code, _, example_result = example_lines.partition(' → ')
        concept, build, check = DAYS[day - 1].split('|')
        lesson = {'day': day, 'title': title, 'summary': summary, 'source': source,
                  'guide': {'concept': concept, 'build': build, 'check': check,
                            'ideas': KEY_IDEAS[day - 1].split('|')},
                  'example': {'code': example_code, 'result': example_result}, 'tasks': tasks}
        if day in TRACES:
            lesson['traceTitle'], lesson['trace'] = TRACES[day]
        if day == 29:
            lesson['documentation'] = 'https://fastapi.tiangolo.com/tutorial/'
        days.append(lesson)
    return days


if __name__ == '__main__':
    output = ROOT / 'curriculum' / 'course.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(build_course(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
