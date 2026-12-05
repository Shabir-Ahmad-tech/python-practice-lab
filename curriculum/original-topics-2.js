export const originalTopics2 = {
  16: [{
    title: 'Read the clock and count down to New Year',
    text: [
      'A date has a year, month, and day. A time has a clock reading. A datetime holds both. Read the actual UTC clock with datetime.now(timezone.utc). Use a fixed datetime in a practice example so everyone can check the same result.',
      'strftime() formats a datetime for display. %m is the month, %M is the minute, %H is a 24-hour value, and %S includes seconds. timestamp() returns the number of seconds since 1 January 1970 at 00:00 UTC.',
      'Build the first instant of the next year, then subtract the current time from it. Use total_seconds() for the entire gap. The seconds field alone is just the part left over after full days.',
    ],
    code: 'from datetime import datetime, timezone\n\nnow = datetime(2026, 12, 31, 23, 58, tzinfo=timezone.utc)\nnext_year = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)\nepoch = datetime(1970, 1, 1, tzinfo=timezone.utc)\nprint(now.strftime("%m/%d/%Y, %H:%M:%S"))\nprint(int((next_year - now).total_seconds()))\nprint(now.timestamp() == (now - epoch).total_seconds())',
    output: '12/31/2026, 23:58:00\n120\nTrue',
    variation: 'Switch to the actual UTC clock. Display only the date and the remaining whole hours until New Year. Then parse a written date such as 16 April 2026 using %d %B %Y.',
  }],
  17: [{
    title: 'Split a list where the ending has a fixed shape',
    text: [
      'If the last two items always have special roles, give them names on the left of the assignment. Put a star on the name that should collect everything else. The starred name gets a list, even if the input was a tuple.',
      'A starred target may collect zero values. Python raises ValueError if there are fewer input items than required targets. One starred target per assignment tells Python exactly where any extra items should go.',
      'On the other side, a star spreads items into a new list or a call. Two stars spread keys and values from a mapping. Put default settings first and overrides later in a dictionary literal so the later values win.',
    ],
    code: 'cities = ("Oslo", "Bergen", "Helsinki", "Tallinn", "Riga")\n*north, first_stop, final_stop = cities\nprint(north)\nprint(first_stop, final_stop)\nprint([*north, "Stockholm"])\nprint({**{"limit": 3}, **{"limit": 5}})',
    output: "['Oslo', 'Bergen', 'Helsinki']\nTallinn Riga\n['Oslo', 'Bergen', 'Helsinki', 'Stockholm']\n{'limit': 5}",
    variation: 'Assign the first two cities to separate names and collect the rest. Try again with exactly two cities and then with one city.',
  }],
  18: [{
    title: 'Use anchors, alternatives, and groups',
    text: [
      'Use | to accept alternatives. Parentheses group parts of a pattern. A capturing group makes the matched text available to Python. A group starting with ?: combines alternatives without adding a captured result to findall().',
      'Outside a class, ^ marks the start and $ marks the end or the position before a final newline. Use fullmatch() when every character must match. At the start of a bracket class, ^ reverses the class. For example, [^,]+ selects a run of characters that are not commas.',
      'A? permits one optional A. A{1,3} accepts one to three copies, and A{2,} requires at least two. An unescaped dot usually matches any character except a newline. Write an escaped dot for a literal period.',
    ],
    code: 'import re\n\ntext = "room=A17, hall=B108, desk=Q2"\nprint(re.findall(r"(?:room|hall)=([A-Z][0-9]{2,3})", text))\nprint(bool(re.fullmatch(r"A[0-9]{2,3}", "A17\\n")))\nprint(re.findall(r"[^,]+", "north,east,,west"))',
    output: "['A17', 'B108']\nFalse\n['north', 'east', 'west']",
    variation: 'Match the desk too and allow room numbers with one to three digits. Write a separate pattern for ASCII Python names, then use keyword.iskeyword() to reject names such as for.',
  }],
  19: [{
    title: 'Summarize words and compare two documents',
    text: [
      'Count lines separately from words. A line break marks a new line. A word-counting rule might treat punctuation as a separator and match words without caring about case.',
      'A Counter stores a frequency for each word. Use most_common(n) to get the n most frequent words. For real file exercises, read text using UTF-8 and pass it into the counting function. Convert JSON records to dictionaries before sorting by fields such as population.',
      'To compare two texts, remove frequent words that carry little meaning for your task. One simple score is shared vocabulary divided by total distinct vocabulary. A score of 1 means both texts use the same distinct words after cleaning. This score ignores word order and how often a word occurs.',
    ],
    code: 'import re\nfrom collections import Counter\n\nSTOP_WORDS = {"and", "the"}\n\ndef words(text):\n    return [word for word in re.findall(r"[a-z]+", text.lower()) if word not in STOP_WORDS]\n\nfirst = "Tea, cocoa and tea.\\nThe kettle."\nsecond = "Tea and cocoa."\nprint(len(first.splitlines()), len(words(first)))\nprint(Counter(words(first)).most_common(2))\na, b = set(words(first)), set(words(second))\nprint(round(len(a & b) / len(a | b), 2) if a or b else 0)',
    output: "2 4\n[('tea', 2), ('cocoa', 1)]\n0.67",
    variation: 'Remove kettle from the first text and predict the new score. Then read two small local text files and add a fallback for a missing file.',
  }, {
    title: 'Find records and rank groups from JSON or CSV',
    text: [
      'A JSON array can hold records with a name, population, and list of languages. Sort the records by population with a key function. To rank languages, count how many records list each language. Residence counts and speaker counts answer different questions.',
      'For CSV, use DictReader to get named fields, and convert numeric text before sorting. Analyze text columns by checking a plain string or a regex. For a message log, match email addresses on sender lines so an address mentioned in the body does not enter the result.',
      'An Excel workbook stores multiple sheets and cell types. Pandas read_excel() reads a named sheet. Install openpyxl in your project environment for .xlsx when needed, and use the filename of your own fixture.',
    ],
    code: 'import json\nfrom collections import Counter\n\nrecords = json.loads(\'[{"name":"Alder","population":8,"languages":["X","Y"]},{"name":"Birch","population":20,"languages":["X"]}]\')\nranked = sorted(records, key=lambda item: item["population"], reverse=True)\nlanguages = Counter(language for item in records for language in set(item["languages"]))\nprint(ranked[0]["name"])\nprint(languages.most_common(1))',
    output: "Birch\n[('X', 2)]",
    variation: 'Add a third record with the same language listed twice. Check that it counts that language once for the record, then show the two largest populations.',
  }, {
    title: 'Read numeric cells from a named Excel sheet',
    text: [
      'An Excel workbook can hold many sheets. Pick a sheet by name so your program keeps using the right data if the workbook order changes. Numbers in Excel can arrive as Python numbers. Empty cells typically arrive as None.',
      'Install openpyxl in your local environment to read .xlsx files. To make the example repeatable, it creates a tiny workbook in memory and opens it again. For a real file, pass its path to load_workbook() instead of the memory buffer.',
      'iter_rows() yields one row of cell objects at a time. Read each cell’s value and keep the header separate from the data so you can confirm the expected columns before calculating.',
    ],
    code: 'from io import BytesIO\nfrom openpyxl import Workbook, load_workbook\n\nfixture = Workbook()\nseats = fixture.active\nseats.title = "Seat counts"\nseats.append(["room", "seats"])\nseats.append(["Loft", 18])\nseats.append(["Hall", 40])\nbuffer = BytesIO()\nfixture.save(buffer)\nbuffer.seek(0)\n\nworkbook = load_workbook(buffer, read_only=True)\nsheet = workbook["Seat counts"]\nrows = (tuple(cell.value for cell in row) for row in sheet.iter_rows())\nprint(next(rows))\nprint(sum(seats for _, seats in rows))\nworkbook.close()',
    output: "('room', 'seats')\n58",
    local: true,
    language: 'Python with openpyxl',
    variation: 'Add a third room with a blank seat count. Choose how to handle missing values, then print the number of complete rows.',
  }],
  20: [{
    title: 'Turn a successful web response into a summary',
    text: [
      'pip installs Python distributions. Try python -m pip --version to see which interpreter owns the installation. If an interpreter includes ensurepip but cannot find pip, python -m ensurepip --upgrade can bootstrap it.',
      'A request has three separate steps. Obtain the response with a timeout, check its status, then parse the body. With Requests, raise_for_status() checks error statuses and json() parses a JSON body. Use text for a text response such as a public book.',
      'Read from a tiny fixture while testing your analysis, so it does not depend on a live service. For real data, a body-height range such as 8 - 10 needs a decision first. You can store both endpoints, then calculate a midpoint or analyze the limits. Document which value is used.',
    ],
    code: 'import json\nfrom statistics import mean\n\nbody = \'[{"origin":"North","weight":"4 - 6"},{"origin":"South","weight":"5 - 9"},{"origin":"North","weight":"6 - 8"}]\'\nrecords = json.loads(body)\n\ndef midpoint(interval):\n    low, high = map(float, interval.split(" - "))\n    return (low + high) / 2\n\nprint(round(mean(midpoint(row["weight"]) for row in records), 2))\nprint(sorted({row["origin"] for row in records}))',
    output: "6.33\n['North', 'South']",
    variation: 'Calculate one average for each origin. Make a second report with minimum, maximum, median, and standard deviation when at least two values are available.',
  }, {
    title: 'Put related features inside an importable package',
    text: [
      'Give reusable code a package directory. Inside it, put separate modules for separate jobs. An __init__.py file marks an ordinary Python package and can stay empty when you are starting out.',
      'In your project folder, make the package folder named reading_lab with an empty __init__.py and the stats.py file in the example. Save main.py next to that folder. Import by combining the package and module names with a dot.',
      'Keep installable project information such as a package name and dependencies in pyproject.toml when you need to distribute your own work. In a learning project, start with a local package and a requirements file for third-party libraries you use.',
    ],
    code: '# reading_lab/stats.py\ndef average(values):\n    return sum(values) / len(values)\n\n# main.py\nfrom reading_lab.stats import average\nprint(average([2, 4, 6]))',
    output: '4.0',
    variation: 'Add reading_lab/text.py with a word-counting function and import both modules from main.py.',
    language: 'Python project files',
    local: true,
  }],
  21: [{
    title: 'Give each account its own balance',
    text: [
      'A class describes what its objects store and can do. The constructor supplies starting values for a new object. A default argument makes an input optional. Create mutable values such as an incomes list inside __init__, so each account gets a separate list.',
      'Methods read or modify an object through self. A report method can add up transactions without changing stored state. Adding income or expense is a separate operation.',
      'A similar class can report mean, median, range, and frequency for a set of readings. Consider returning values so another part of the program can reuse them. A subclass can override a method when it needs to vary the behavior.',
    ],
    code: 'class Account:\n    def __init__(self, name):\n        self.name = name\n        self.incomes = []\n        self.expenses = []\n\n    def add_income(self, amount, label):\n        self.incomes.append((amount, label))\n\n    def add_expense(self, amount, label):\n        self.expenses.append((amount, label))\n\n    def balance(self):\n        return sum(amount for amount, _ in self.incomes) - sum(amount for amount, _ in self.expenses)\n\nmina = Account("Mina")\nmina.add_income(12, "club dues")\nmina.add_expense(5, "paper")\nprint(mina.balance(), Account("Kay").balance())',
    output: '7 0',
    variation: 'Add total_income(), total_expense(), and account_info() methods. Check that spending in one account leaves another account unchanged.',
  }, {
    title: 'Build a statistics class around one set of readings',
    text: [
      'A statistics object can keep the readings and offer a method for each calculation. Work from a copy of the input so an unrelated edit to the caller’s list will not change an existing report.',
      'Count, minimum, maximum, and range describe the size and limits of the data. Mean, median, and mode describe different kinds of center. The 50th percentile is the median. Use a frequency table to see how often each value appears.',
      'Sample variance measures squared distance from the mean with a sample correction. Sample standard deviation is its square root, expressed in the same units as the data. It requires at least two values, so decide how your program reports smaller inputs.',
    ],
    code: 'from collections import Counter\nfrom statistics import mean, median, mode, stdev, variance\n\nclass ReadingStats:\n    def __init__(self, values):\n        self.values = list(values)\n\n    def center(self):\n        return mean(self.values), median(self.values), mode(self.values)\n\n    def frequency(self):\n        return sorted(Counter(self.values).items())\n\n    def spread(self):\n        low, high = min(self.values), max(self.values)\n        return low, high, high - low, round(variance(self.values), 2), round(stdev(self.values), 2)\n\nreadings = ReadingStats([2, 4, 4, 6])\nprint(len(readings.values), readings.center())\nprint(readings.frequency())\nprint(readings.spread())',
    output: '4 (4, 4.0, 4)\n[(2, 1), (4, 2), (6, 1)]\n(2, 6, 4, 2.67, 1.63)',
    variation: 'Add a method for the 25th, 50th, and 75th percentiles using statistics.quantiles(values, n=4, method="inclusive"). Then handle an input containing just one reading.',
  }],
  22: [{
    title: 'Extract a messy table and save clean JSON',
    text: [
      'An HTML page is a tree of tags. A table can have header cells, rows with an unexpected number of cells, and notes or links inside a cell. Select the table by a reliable id or other specific attribute. Check each row before assigning fields.',
      'Clean both the key and the value. get_text(" ", strip=True) joins text separated by nested tags. Convert counts to numbers while you still know which row they came from. For real tables with colspan or rowspan, inspect how values carry across rows before converting them to records.',
      'Start with a saved HTML file. Once the parsing passes, use a request you have permission to make, set a short timeout, and check the response status before handing its text to the parser.',
    ],
    code: 'import json\nfrom bs4 import BeautifulSoup\n\nhtml = \'<table id="clubs"><tr><th>Club</th><th>Seats</th></tr><tr><td><a>Art</a> club</td><td>12</td></tr><tr><td colspan="2">Updated soon</td></tr></table>\'\nsoup = BeautifulSoup(html, "html.parser")\nclubs = []\nfor row in soup.select("#clubs tr"):\n    cells = row.find_all("td", recursive=False)\n    if len(cells) == 2:\n        name, seats = [cell.get_text(" ", strip=True) for cell in cells]\n        clubs.append({"club": name, "seats": int(seats)})\nprint(json.dumps(clubs))',
    output: '[{"club": "Art club", "seats": 12}]',
    local: true,
    language: 'Python · install beautifulsoup4 locally',
    variation: 'Add a second valid row and a row with an unknown seat count. Decide whether to skip the count or record it as null in the JSON.',
  }],
  23: [{
    title: 'Rebuild a project environment from a dependency file',
    text: [
      'Create one folder for the project and run python -m venv .venv from that folder. On macOS or Linux, source .venv/bin/activate selects its interpreter in a POSIX shell. In Windows PowerShell use .\\.venv\\Scripts\\Activate.ps1, or call .\\.venv\\Scripts\\python.exe directly.',
      'Install a package into that environment, check that its import works, and write the project’s dependency versions to requirements.txt. On another computer, create a fresh environment and install from that file. The .venv folder itself can contain paths specific to your computer.',
      'Run sys.executable to check which interpreter your terminal or editor selected. A different sys.prefix and sys.base_prefix indicates a standard venv. The deactivate command returns an activated shell to its earlier settings.',
    ],
    code: 'import sys\n\nprint("Interpreter:", sys.executable)\nprint("Inside a virtual environment:", sys.prefix != sys.base_prefix)\nprint("Python:", sys.version_info.major, sys.version_info.minor)',
    variation: 'Run the script once in the normal terminal, then again in your project environment. Compare the paths and try installing with python -m pip install -r requirements.txt.',
  }],
  24: [{
    title: 'Compare spread and build repeatable samples',
    text: [
      'Descriptive statistics summarize the data you collected. Inference uses a sample to reason about a wider population. Data can be categories such as colors, counts such as the number of orders, or measured values such as temperature.',
      'Mean, median, and mode describe a typical value. Range and standard deviation describe spread. In NumPy, std() divides the variance by the full count by default. Use ddof=1 to divide by count minus one when computing sample standard deviation.',
      'A random generator can return uniform values between zero and one, integers in a range, or normal values around a center. The shape controls the number of items. A fixed seed makes new test runs reproduce the same sample.',
    ],
    code: 'import numpy as np\n\nvalues = np.array([2, 4, 4, 6])\nprint(values.astype(bool).tolist())\nprint(values.min(), values.max(), np.median(values))\nprint(round(float(values.std()), 2), round(float(values.std(ddof=1)), 2))\nrng = np.random.default_rng(7)\nprint(rng.random((2, 2)).shape)\nprint(rng.normal(0, 1, size=3).shape)',
    output: '[True, True, True, True]\n2 6 4.0\n1.41 1.63\n(2, 2)\n(3,)',
    packages: ['numpy'],
    variation: 'Replace 2 with 0 and predict what changes in the Boolean array. Generate a 3 × 2 sample of integers from 0 to 9 and verify its shape and bounds.',
  }],
  25: [{
    title: 'Inspect a CSV the way an analyst would',
    text: [
      'Start by checking the number of rows and columns with shape. Use head() and tail() to look for unexpected values near each end. Use columns and dtypes to check names and inferred storage types before relying on a calculation.',
      'A single selected column is a Series. Use .str.contains() to select titles matching a word, and set na=False so a blank title produces False. Combine row masks with & for both conditions and | for either condition. Put each condition in parentheses.',
      'info() reports non-missing counts and storage types. describe() gives summary statistics for numeric columns by default. Convert text to a number and decide how to handle missing values before reporting a total or an average.',
    ],
    code: 'from io import StringIO\nimport pandas as pd\n\nsample = StringIO("title,points\\nPython workshop,24\\nArt show,14\\n,7\\nPython journal,6\\n")\nframe = pd.read_csv(sample)\nprint(frame.shape)\nprint(frame.head(1)["title"].tolist(), frame.tail(1)["title"].tolist())\nmask = frame["title"].str.contains("python", case=False, na=False)\nprint(frame.loc[mask & (frame["points"] >= 10), "title"].tolist())\nprint(int(frame["points"].describe()["count"]))',
    output: "(4, 2)\n['Python workshop'] ['Python journal']\n['Python workshop']\n4",
    packages: ['pandas'],
    variation: 'Use a 6-point threshold, then count matching titles and find their average score. Try a blank score to see which rows describe() counts.',
  },
    {
      "title": "Clean missing, invalid, and duplicate records",
      "text": [
        "A blank value may mean a sensor failed to report. Replacing it with zero would claim the sensor reported zero, which changes the meaning. First convert numeric-looking text into numbers. With errors=\"coerce\", invalid strings become missing so that you can apply an explicit rule.",
        "One rule is to drop rows missing a required reading. For real machine learning, you might instead learn a replacement value from the training data. Duplicate rows can be removed when they represent the same event, but repeated measurements from distinct events can be legitimate. Use an event identifier to make the rule explicit."
      ],
      "code": "import pandas as pd\n\nlogs = pd.DataFrame({\"event\": [1, 2, 2, 3], \"duration\": [\"12\", \"18\", \"18\", \"unknown\"]})\nlogs[\"duration\"] = pd.to_numeric(logs[\"duration\"], errors=\"coerce\")\nclean = logs.dropna(subset=[\"duration\"]).drop_duplicates(subset=[\"event\"])\nprint(clean[\"event\"].tolist())\nprint(clean[\"duration\"].sum())",
      "output": "[1, 2]\n30.0",
      "variation": "Change \"unknown\" to \"10\" and explain both output changes.",
      "packages": [
        "pandas"
      ],
      "check": [
        "What does errors=\"coerce\" do to a nonnumeric string?",
        [
          "Turns it into zero",
          "Marks it missing",
          "Removes the entire table"
        ],
        1,
        "Invalid values become missing; you decide later how to handle their rows."
      ],
      "practice": {
        "prompt": "Convert \"4\", \"bad\", and \"8\" to numbers where possible. Print how many converted values are missing.",
        "starter": "import pandas as pd\n\nraw = pd.Series([\"4\", \"bad\", \"8\"])\n# Convert values and count the missing entries.",
        "expected": "1",
        "hint": "Use pd.to_numeric(raw, errors=\"coerce\").isna().sum().",
        "packages": [
          "pandas"
        ]
      }
    },
    {
      "title": "Join two tables by a key",
      "text": [
        "A join connects rows that share a key. An events table might store a device identifier while a lookup table maps that identifier to a zone. A left join keeps all events; if a key is missing in the lookup table, its new columns contain missing values.",
        "A join can unexpectedly duplicate rows when the lookup contains multiple entries for the same key. If you expect one lookup row to match many event rows, use validate=\"many_to_one\" to catch duplicate lookup keys."
      ],
      "code": "import pandas as pd\n\nlogs = pd.DataFrame({\"device\": [\"A\", \"C\"], \"reading\": [8, 11]})\nlookup = pd.DataFrame({\"device\": [\"A\", \"B\"], \"zone\": [\"North\", \"South\"]})\njoined = logs.merge(lookup, on=\"device\", how=\"left\", validate=\"many_to_one\")\nprint(joined[\"zone\"].fillna(\"Unknown\").tolist())\nprint(len(joined))",
      "output": "['North', 'Unknown']\n2",
      "variation": "Add a lookup row for C. Verify that the result still has two rows.",
      "packages": [
        "pandas"
      ],
      "check": [
        "What happens to an unmatched event in a left join?",
        [
          "It disappears",
          "It stays, with missing lookup fields",
          "It duplicates"
        ],
        1,
        "A left join preserves every row from the left table."
      ],
      "practice": {
        "prompt": "Join each item to its label using the id column. Keep all items and replace missing labels with \"Unknown\". Print the labels.",
        "starter": "import pandas as pd\n\nitems = pd.DataFrame({\"id\": [2, 4]})\nlookup = pd.DataFrame({\"id\": [2, 3], \"label\": [\"Bolt\", \"Nut\"]})\n# Merge and print labels.",
        "expected": "['Bolt', 'Unknown']",
        "hint": "Use a left merge and fillna on the label column.",
        "packages": [
          "pandas"
        ]
      }
    }
  ],
  26: [{
    title: 'Build the same navigation into every Flask page',
    text: [
      'Put the shared HTML, navigation, and stylesheet reference in a base template. Each page extends the base and fills a content block. A real Flask project usually stores these templates in templates/ and its stylesheet in static/.',
      'Use url_for() with the view function name to generate a link, rather than duplicating the URL string in every file. For assets, call url_for("static", filename="site.css"). Pass user text as a variable so the template can escape it.',
      'This small example uses a DictLoader to keep the two template files in one script. Save it as app.py in a local environment with Flask installed. The test client checks the rendered page without starting a server.',
    ],
    code: 'from flask import Flask, render_template\nfrom jinja2 import DictLoader\n\napp = Flask(__name__)\napp.jinja_loader = DictLoader({\n    "base.html": \'<nav><a href="{{ url_for("home") }}">Home</a></nav>{% block content %}{% endblock %}\',\n    "home.html": \'{% extends "base.html" %}{% block content %}<h1>{{ title }}</h1>{% endblock %}\',\n})\n\n@app.route("/")\ndef home():\n    return render_template("home.html", title="Text lab")\n\nwith app.test_client() as client:\n    print(client.get("/").get_data(as_text=True))',
    output: '<nav><a href="/">Home</a></nav><h1>Text lab</h1>',
    local: true,
    language: 'Flask and Jinja',
    variation: 'Make a second child template for a text analyzer. Pass in a word count and render it in the shared layout.',
  }, {
    title: 'Analyze text submitted through a Flask form',
    text: [
      'Give the input a name so Flask can read it from request.form. A browser sends the form body when a learner clicks Analyze. The first page view uses GET, and the submitted form uses POST.',
      'Separate the text processing from the route. The worked example uses split() to count groups separated by whitespace. If you want to count words differently, change the calculation in one place and keep the view and form the same.',
      'Keep the template as fixed text and pass the submitted content as a value. Jinja can escape HTML characters in a value before showing it on the page. Use a test client to send a small form submission and check the returned count.',
    ],
    code: 'from flask import Flask, render_template_string, request\n\napp = Flask(__name__)\nPAGE = \'<form method="post"><label>Text <textarea name="text">{{ text }}</textarea></label><button>Analyze</button></form><p>Words: {{ count }}</p>\'\n\n@app.route("/", methods=["GET", "POST"])\ndef analyzer():\n    text = request.form.get("text", "")\n    return render_template_string(PAGE, text=text, count=len(text.split()))\n\nwith app.test_client() as client:\n    response = client.post("/", data={"text": "Python makes patterns visible."})\n    print(response.status_code)\n    print("Words: 4" in response.get_data(as_text=True))',
    output: '200\nTrue',
    local: true,
    language: 'Flask form and template',
    variation: 'Show both the word count and the character count. Add a second client test for a form that submits only spaces.',
  }, {
    title: 'Read a Flask deployment configuration',
    text: [
      'The original chapter shows Heroku deployment. The key pieces are a Python application that works locally, a requirements.txt that lists its dependencies, and a Procfile that declares the process run by the host.',
      'In this example, app:app points to the variable named app in app.py. Flask’s local development command is useful for learning. A host can run a production WSGI server such as Gunicorn using the web process declaration.',
      'In a Heroku project, the CLI signs in with heroku login, and a Git deployment pushes to the configured Heroku remote. Follow the official Python instructions at devcenter.heroku.com/articles/getting-started-with-python to identify the correct app and remote. You can complete the lesson with the configuration files and a local route test.',
    ],
    code: '# Procfile\nweb: gunicorn app:app\n\n# requirements.txt\nFlask\ngunicorn\n\n# Commands from the official Heroku workflow\nheroku login\ngit remote -v\ngit push heroku main',
    local: true,
    language: 'Deployment configuration',
    variation: 'Trace how the Procfile entry finds the Flask application. If you rename app.py to site_app.py, identify which part of the command changes.',
  }],
  27: [{
    title: 'Try a full document lifecycle in a local database',
    text: [
      'A SQL table uses rows and columns. MongoDB groups documents into collections. A document has named fields, and a field can hold a nested object or array. An _id identifies a document in its collection.',
      'Start a local MongoDB service and install pymongo in your own project environment. A cloud URI may start with mongodb+srv and include credentials. Load a real connection string from your environment rather than writing it into a script or committing it.',
      'The example makes a one-use collection and inserts a batch of documents. find() combines a filter with a projection. sort() sets the order before limit() keeps the first few. update_one() and delete_one() use the exact saved id. drop() removes the whole collection, so the example uses it only for the temporary collection it creates.',
    ],
    code: 'from uuid import uuid4\nfrom pymongo import MongoClient\n\nwith MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000) as client:\n    rooms = client.practice_lab["sample_" + uuid4().hex]\n    try:\n        ids = rooms.insert_many([{"name": "A", "seats": 8}, {"name": "B", "seats": 12}]).inserted_ids\n        rooms.update_one({"_id": ids[0]}, {"$set": {"seats": 20}})\n        selected = rooms.find({"seats": {"$gte": 10}}, {"_id": 0, "name": 1})\n        print(list(selected.sort("seats", -1).limit(1)))\n        print(rooms.delete_one({"_id": ids[1]}).deleted_count)\n    finally:\n        rooms.drop()',
    output: "[{'name': 'A'}]\n1",
    local: true,
    language: 'PyMongo and local MongoDB',
    variation: 'Use find_one() to verify the updated seats. Then look up the deleted id and check the returned value.',
  }],
  28: [{
    title: 'Read a complete HTTP exchange',
    text: [
      'HTTP is a set of rules for sending a request and receiving a response. In a text HTTP/1.1 request, the first line has a method, path, and version. The first response line reports the version, status code, and a short reason phrase.',
      'Headers describe the message. For example, Host identifies the server name and Content-Type tells a reader how to interpret a body. A blank line separates the headers from that body, which can be JSON, HTML, or another format.',
      'A REST-style API often uses collection paths for lists and item paths for a specific record. GET reads data. POST can create an item. PUT replaces a known item, and DELETE requests removal. Start a client by checking the status before assuming the body contains the requested record.',
    ],
    code: 'import json\n\nrequest = (\n    "POST /api/rooms HTTP/1.1\\r\\n"\n    "Host: lab.example\\r\\n"\n    "Content-Type: application/json\\r\\n"\n    "Content-Length: 15\\r\\n\\r\\n"\n    \'{"name":"Loft"}\'\n)\nresponse = "HTTP/1.1 201 Created\\r\\nLocation: /api/rooms/7\\r\\nContent-Length: 0\\r\\n\\r\\n"\nhead, body = request.split("\\r\\n\\r\\n", 1)\nmethod, target, version = head.split("\\r\\n")[0].split()\nprint(method, target, json.loads(body)["name"])\nlines = response.split("\\r\\n")\nprint(lines[0].split()[1], lines[1].split(": ", 1)[1])',
    output: 'POST /api/rooms Loft\n201 /api/rooms/7',
    variation: 'Write a fixture for GET /api/rooms/7 and a 404 response with a JSON error message. Trace the method, status, and body.',
  }],
  29: [{
    title: 'Connect FastAPI routes to persistent records',
    text: [
      'The route should read the request, validate it, call the database, and build the response. A collection route typically lists or creates rooms. An item route handles one id. MongoDB may store that id as an ObjectId, while a URL carries its text form.',
      'Use the parsed id to look up, update, or delete a specific document. A malformed id can return 400. A valid id that matches no row can return 404. Before writing a response, convert the ObjectId to a string and include only fields listed in the API contract.',
      'The sample is a FastAPI GET route that reads from a local MongoDB collection. It raises HTTPException for a bad id or missing room. For the other operations, use insert_one for POST, replace_one for PUT, and delete_one for DELETE, then use the result to choose the response status.',
      'Install fastapi, httpx, and pymongo in your local environment for this example. The test client sends the malformed-id request without starting a web server. The route returns 400 before it needs a database connection; to try a real lookup, run MongoDB locally.',
    ],
    code: 'from bson import ObjectId\nfrom fastapi import FastAPI, HTTPException\nfrom fastapi.testclient import TestClient\nfrom pymongo import MongoClient\n\napp = FastAPI()\nclient = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)\nrooms = client.practice_lab.rooms\n\n@app.get("/api/rooms/{room_id}")\ndef read_room(room_id: str):\n    if not ObjectId.is_valid(room_id):\n        raise HTTPException(status_code=400, detail="Invalid room id")\n    document = rooms.find_one({"_id": ObjectId(room_id)})\n    if document is None:\n        raise HTTPException(status_code=404, detail="Room not found")\n    return {"id": str(document["_id"]), "name": document["name"]}\n\nwith TestClient(app) as browser:\n    print(browser.get("/api/rooms/oops").status_code)\nclient.close()',
    output: '400',
    local: true,
    language: 'FastAPI, PyMongo, and local MongoDB',
    variation: 'Seed one room with a name in your local database. Test a valid lookup, then design a POST response that returns a new id with status 201.',
  }],
  30: [{
    title: 'Explain what your finished program can do',
    text: [
      'Pick one small project and show a complete run. Identify the input, the job the program performs, and the expected result. Include a sample in your project instructions so a classmate can try it.',
      'A useful progress reflection names an earlier obstacle, one skill you can now demonstrate, and what you still need to practice. A specific example gives a reader more information than saying a course was easy or difficult.',
      'Use your sample to report a concrete limitation. For example, this function counts any non-empty row. It does not merge identical names. When a program will be used by others, describe those edge cases and test them.',
    ],
    code: 'def count_signed_up(names):\n    return sum(bool(name.strip()) for name in names)\n\nsample = ["Mina", "  ", "Jules"]\nassert count_signed_up(sample) == 2\nassert count_signed_up([]) == 0\nprint(f"Registration report: {count_signed_up(sample)} valid sign-ups")',
    output: 'Registration report: 2 valid sign-ups',
    variation: 'Choose a project of your own. Add one test for an empty input and one test for an input that revealed a bug. Write a two-sentence reflection about what these tests showed.',
  }],
};
