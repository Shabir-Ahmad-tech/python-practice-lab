"""Original practice activities for days 16 through 30."""

from textwrap import dedent


def _python(task_id, title, prompt, starter, expected, hint, *, packages=None):
    task = {
        "id": task_id, "kind": "python", "title": title, "prompt": prompt,
        "starter": dedent(starter).strip(), "expected": expected, "hint": hint,
    }
    if packages:
        task["packages"] = packages
    return task


def _local(task_id, title, prompt, hint, verify):
    return {
        "id": task_id, "kind": "local", "title": title, "prompt": prompt,
        "hint": hint, "verify": verify,
    }


TASKS_2 = {
    16: [
        _python(
            "exercise-1", "Format a workshop start",
            "Parse the supplied timestamp as year-month-day and 24-hour time. Print it in day/month format followed by the 24-hour time. Keep the day and month zero-padded and omit the year.",
            '''
            from datetime import datetime

            raw_start = "2027-03-04 08:10"
            # Parse raw_start, then print the formatted value.
            ''',
            "04/03 08:10", "Parse with datetime.strptime(), then call strftime() on the result.",
        ),
        _python(
            "exercise-2", "Count days until a due date",
            "Use the two dates in the starter to calculate elapsed days from checked_on to due_on. Print a single line in the form 'Days remaining: N'. The calculation should use date arithmetic.",
            '''
            from datetime import date

            checked_on = date(2027, 4, 11)
            due_on = date(2027, 4, 15)
            # Subtract the dates and print the number of days.
            ''',
            "Days remaining: 4", "Subtract the earlier date from the later one and read the resulting timedelta's days attribute.",
        ),
        _python(
            "project", "Print a studio closing report",
            "Parse the studio's opening and closing times as complete datetimes on the supplied date. Add the cleaning duration to closing time to get the next bookable time. Print 'Studio opens: HH:MM', then 'Bookable again: HH:MM', then 'Minutes open: N'. Count only the hours before cleaning begins.",
            '''
            from datetime import datetime, timedelta

            opens_at = "2027-03-04 09:45"
            closes_at = "2027-03-04 11:15"
            cleaning_minutes = 25
            # Calculate the timetable and print all three lines in order.
            ''',
            "Studio opens: 09:45\nBookable again: 11:40\nMinutes open: 90",
            "Use timedelta(minutes=cleaning_minutes) for the cleanup. Divide the duration's total_seconds() by 60 for total minutes.",
        ),
    ],
    17: [
        _python(
            "exercise-1", "Recover from a failed number conversion",
            "Process the three strings in order. Convert each to an integer inside a try block. Print the number multiplied by two on success and print 'Skipped: TEXT' for the original text if int() raises ValueError. Continue after a skipped value.",
            '''
            values = ["8", "none", "13"]
            # Use one try/except statement per value inside your loop.
            ''',
            "16\nSkipped: none\n26", "Catch ValueError within the loop so a bad entry cannot stop the next conversion.",
        ),
        _python(
            "exercise-2", "Pass unpacked arguments to a function",
            "Call the provided label() function twice. Unpack the tuple into positional arguments for the first call and the dictionary into keyword arguments for the second call. Print each result on its own line in that order.",
            '''
            def label(room, slots):
                return f"{room}: {slots} slots"

            first = ("Loft", 8)
            second = {"room": "Hall", "slots": 12}
            # Call label() without indexing into first or second.
            ''',
            "Loft: 8 slots\nHall: 12 slots", "Use *first for positions and **second for keyword arguments.",
        ),
        _python(
            "project", "Pair shifts and flag missing counts",
            "Pair the shifts with their recorded counts using zip(), then number the pairs starting at one with enumerate(). Convert the recorded text with int() and handle ValueError per shift by showing 'unknown'. Print each line as 'N. SHIFT: COUNT' in input order. Use the original shift labels.",
            '''
            shifts = ["Morning", "Afternoon", "Evening"]
            entries = ["14", "closed", "7"]
            # Pair the values, number them, and format a line for each shift.
            ''',
            "1. Morning: 14\n2. Afternoon: unknown\n3. Evening: 7",
            "Each enumerate() item has a number plus the tuple created by zip(). Unpack both levels in the loop header.",
        ),
    ],
    18: [
        _python(
            "exercise-1", "Collect signed readings from text",
            "Use a regular expression to extract each signed or unsigned integer from the note. Convert the matches to integers, then print the list in its original order and the range from smallest to largest as 'Spread: N'.",
            '''
            import re

            note = "Temperatures: -7, 3, and -2 degrees"
            # Find the numbers, convert them, and print both lines.
            ''',
            "[-7, 3, -2]\nSpread: 10", "A pattern can allow zero or one minus sign followed by one or more digits.",
        ),
        _python(
            "exercise-2", "Check the complete shape of a shelf code",
            "A valid code is exactly two uppercase ASCII letters, a literal hyphen, and three digits from 0 to 9. Check each candidate against the whole pattern. Print only valid codes in their original order, one per line.",
            '''
            import re

            candidates = ["AB-042", "ab-924", "ZX-110", "extra ZX-999", "QR-12"]
            # Check every candidate against the complete pattern.
            ''',
            "AB-042\nZX-110", "Use [A-Z] and [0-9] with exact repetition counts. re.fullmatch() requires the pattern to cover the entire candidate.",
        ),
        _python(
            "project", "Tally tags in a field notebook",
            "Ignore the capitalization of the note. Extract words immediately following a # as tags, using only the letters a–z for the tag text, and count their occurrences. Print tags in alphabetical order, one per line as '#TAG: COUNT' with lowercase tag text. Ordinary words should have no effect.",
            '''
            import re
            from collections import Counter

            note = "Marked #Trail, #BIRDS and #trail before the #rain. #Birds again."
            # Extract, count, and print the tags.
            ''',
            "#birds: 2\n#rain: 1\n#trail: 2",
            "Lowercase the note and capture the letters after #. Counter counts the captured strings, and sorted() orders the tag keys.",
        ),
    ],
    19: [
        _python(
            "exercise-1", "Count nonempty lines and words",
            "Write the supplied note to route-notes.txt with UTF-8 encoding. Reopen it for reading and count its nonempty lines and whitespace-separated words. Ignore the blank line. Print 'Lines: N' and then 'Words: N'.",
            r'''
            note = "north gate\n\nwater stop ahead\n"
            # Write the text, then use a separate with block to read the file.
            ''',
            "Lines: 2\nWords: 5", "Iterate over the open file in the reading block. A line split on whitespace gives an empty list for blank lines.",
        ),
        _python(
            "exercise-2", "Read a quoted CSV field",
            "Read the in-memory CSV with csv.DictReader. Print each item's name and count in the form 'ITEM: COUNT', with one output line per record. Preserve the comma that is inside the quoted item name.",
            r'''
            import csv
            from io import StringIO

            source = StringIO('item,count\n"Canvas, small",6\nBrush,9\n')
            # Read each row by its named columns.
            ''',
            "Canvas, small: 6\nBrush: 9", "DictReader accepts a StringIO instance just as it accepts an open text file.",
        ),
        _python(
            "project", "Export a supply inventory as JSON",
            "Read the supplied CSV and turn each row into a dictionary with the item string and an integer count. Write the resulting list to inventory.json using UTF-8 and json.dump(). Reopen and load that file, then print 'Rows: N' and 'Total units: N' on separate lines, calculating both from the loaded data.",
            r'''
            import csv
            import json
            from io import StringIO

            source = StringIO('item,count\nPaper,11\nTape,4\nFolders,7\n')
            # Convert the rows, write the file, read it back, and report totals.
            ''',
            "Rows: 3\nTotal units: 22", "Build your list from DictReader rows and convert count with int() before dumping the JSON.",
        ),
    ],
    20: [
        _local(
            "exercise-1", "Find the difference between install and import names",
            "From a terminal, create a practice environment with python -m venv .venv. Activate it, then install beautifulsoup4 with python -m pip install beautifulsoup4. Use python -m pip show beautifulsoup4 to inspect the distribution and run python -c \"import bs4; print(bs4.__name__)\" to inspect the imported module name.",
            "The name accepted by pip describes the distribution. The import name describes the module in your program.",
            "Confirm the show output includes 'Name: beautifulsoup4' and the Python command prints 'bs4'.",
        ),
        _python(
            "exercise-2", "Interpret a saved response from a package-based client",
            "The fixture represents an HTTP response saved by a client library. Check that its status equals 200 before parsing the JSON body. On success, print the names of the books with available set to true, one per line in input order. On a different status, print 'Request failed'.",
            '''
            import json

            response = {
                "status": 200,
                "body": '[{"name": "Paper Boats", "available": true}, '
                        '{"name": "Old Maps", "available": false}, '
                        '{"name": "City Birds", "available": true}]',
            }
            # Check the status and parse the fixture without fetching a URL.
            ''',
            "Paper Boats\nCity Birds", "Call json.loads() on the body string after checking the status, then test each record's available field.",
        ),
        _python(
            "project", "Import a project helper for a packing list",
            "Create packing_tools.py by writing the supplied module string to a file. Import units_needed() from that new module. For each order, calculate the required units and print 'ITEM: N', preserving the given order. Finally print 'Total units: N' using the sum of those calculated quantities.",
            r'''
            from pathlib import Path

            module_text = "def units_needed(boxes, per_box):\n    return boxes * per_box\n"
            orders = [("Pens", 2, 5), ("Cards", 3, 4)]
            # Write the module before importing from it, then apply its helper.
            ''',
            "Pens: 10\nCards: 12\nTotal units: 22", "Use Path('packing_tools.py').write_text(module_text, encoding='utf-8'), then import the function by name.",
        ),
    ],
    21: [
        _python(
            "exercise-1", "Give each sketchbook its own pages",
            "Complete Sketchbook.__init__ so each object stores its supplied name and starts with its own empty list of pages. Complete add_page() to append one title. Keep the supplied calls and print the number of pages in each object on one line, separated by a space.",
            '''
            class Sketchbook:
                def __init__(self, name):
                    pass

                def add_page(self, title):
                    pass

            daily = Sketchbook("Daily")
            travel = Sketchbook("Travel")
            daily.add_page("Street corner")
            # Print the two page counts now.
            ''',
            "1 0", "Create self.pages inside __init__ so one sketchbook cannot share another's list.",
        ),
        _python(
            "exercise-2", "Extend a label through inheritance",
            "Define a subclass called DeskLabel that inherits Label's initializer. Override display() to use the parent's display value followed by ' desk'. Create a DeskLabel named 'Reference' and print its display text.",
            '''
            class Label:
                def __init__(self, name):
                    self.name = name

                def display(self):
                    return self.name

            # Define DeskLabel, then create and display the object.
            ''',
            "Reference desk", "Inside the overriding method, super().display() returns the parent's text for the same object.",
        ),
        _python(
            "project", "Track available seats for two workshops",
            "Implement Workshop with an instance name, remaining seats from the supplied capacity, and a reserve(amount) method. A positive amount up to the remaining capacity should subtract those seats and return True. Other requests leave the seats unchanged and return False. Try the supplied reservations in order, printing 'NAME: booked' or 'NAME: declined' for each. Finish by printing 'NAME seats left: N' for both workshops in creation order.",
            '''
            class Workshop:
                def __init__(self, name, capacity):
                    pass

                def reserve(self, amount):
                    pass

            drawing = Workshop("Drawing", 3)
            weaving = Workshop("Weaving", 4)
            reservations = [(drawing, 2), (drawing, 2), (weaving, 1)]
            # Apply the reservations and print the remaining capacities.
            ''',
            "Drawing: booked\nDrawing: declined\nWeaving: booked\nDrawing seats left: 1\nWeaving seats left: 3",
            "Put the capacity check before any subtraction, and read the name from the object returned by the loop.",
        ),
    ],
    22: [
        _python(
            "exercise-1", "Read session titles from local HTML",
            "Parse the supplied HTML with BeautifulSoup's html.parser. Select the list items inside the element with ID schedule. Print each selected item's visible text on its own line. Ignore the heading and the list outside the schedule.",
            '''
            from bs4 import BeautifulSoup

            html = '<h1>Open day</h1><ul id="schedule"><li> Letterpress </li><li>Drawing</li></ul><ul><li> Staff only </li></ul>'
            # Parse the page and select only the schedule items.
            ''',
            "Letterpress\nDrawing", "The CSS selector '#schedule li' limits the results to the target list. Use get_text(strip=True) to remove extra spaces.",
            packages=["beautifulsoup4"],
        ),
        _python(
            "exercise-2", "Pair a link label with its relative address",
            "Parse the supplied navigation and select only its links. For each one, print 'LABEL -> ADDRESS' in document order, taking the address from its href attribute. Keep each relative address as written and work only with the supplied HTML.",
            '''
            from bs4 import BeautifulSoup

            html = '<nav id="tools"><a href="/maps">Maps</a><a href="/hours">Hours</a></nav><a href="/notes">Notes</a>'
            # Find the anchors in the tools navigation.
            ''',
            "Maps -> /maps\nHours -> /hours", "Use an element's get('href') for the attribute and get_text(strip=True) for the label.",
            packages=["beautifulsoup4"],
        ),
        _python(
            "project", "Convert a local catalog table to JSON",
            "Select the table with id catalog from the HTML fixture. Skip rows with fewer than two data cells, including the header. Convert each complete row into a dictionary with a name string and a whole-number copies value. Print the list using json.dumps() with sort_keys=True, preserving row order.",
            '''
            import json
            from bs4 import BeautifulSoup

            html = """<table id="catalog">
              <tr><th>Name</th><th>Copies</th></tr>
              <tr><td>Maps</td><td>4</td></tr>
              <tr><td>Unavailable</td></tr>
              <tr><td>Prints</td><td>9</td></tr>
            </table>"""
            # Read complete rows into dictionaries and print the JSON list.
            ''',
            '[{"copies": 4, "name": "Maps"}, {"copies": 9, "name": "Prints"}]',
            "Have each selected row find its own td elements. Convert the second cell with int() before adding a dictionary.",
            packages=["beautifulsoup4"],
        ),
    ],
    23: [
        _local(
            "exercise-1", "Compare Python before and after activation",
            "Open a new terminal in a practice folder with a base Python installation. Run python -c \"print(__import__('sys').prefix != __import__('sys').base_prefix)\" before creating the environment. Run python -m venv .venv and activate it. On macOS or Linux use source .venv/bin/activate. In PowerShell use .\\.venv\\Scripts\\Activate.ps1. Run the Python command again in the activated shell.",
            "The two prefixes compare equal in the base interpreter. In a venv, prefix points to the environment and base_prefix points to the underlying installation.",
            "The first run prints False when using the base interpreter. The activated run prints True. If activation is unavailable, run .venv/bin/python or .\\.venv\\Scripts\\python.exe directly for the second check.",
        ),
        _local(
            "exercise-2", "Install a package into only one environment",
            "In a practice folder, create two environments with python -m venv lab-a and python -m venv lab-b. Use the Python interpreter inside lab-a to run -m pip install requests. Use the interpreters inside each environment separately to run -m pip list. On macOS or Linux the interpreter path is lab-a/bin/python or lab-b/bin/python. On Windows use lab-a\\Scripts\\python.exe or lab-b\\Scripts\\python.exe.",
            "Calling each environment's interpreter by path avoids relying on which environment is currently active.",
            "The lab-a package list includes requests. The lab-b list does not. The package version can vary by installation.",
        ),
        _local(
            "project", "Rebuild a small project in a fresh environment",
            "Create a project folder and a virtual environment named original-env. Run that environment's Python with -m pip install requests. Save its dependency snapshot with -m pip freeze redirected to requirements.txt. Create a file named inspect_project.py that imports requests and prints 'Requests loaded'. Create a second environment named rebuild-env, use its Python with -m pip install -r requirements.txt, and run inspect_project.py with that second interpreter.",
            "Use original-env/bin/python and rebuild-env/bin/python on macOS or Linux. In Windows PowerShell use .\\original-env\\Scripts\\python.exe and .\\rebuild-env\\Scripts\\python.exe. requirements.txt belongs beside inspect_project.py and outside both environments.",
            "The rebuilt environment runs inspect_project.py and prints exactly 'Requests loaded'. Compare the requests version reported by -m pip show requests in both environments to confirm it was reproduced.",
        ),
    ],
    24: [
        _python(
            "exercise-1", "Compare mean and median wait times",
            "Use the statistics module to compute the mean and median of the supplied wait times in minutes. Print the values with one decimal place in the form 'Mean: N.N' and 'Median: N.N'.",
            '''
            import statistics

            waits = [1, 3, 4, 7, 20]
            # Calculate and format both measures.
            ''',
            "Mean: 7.0\nMedian: 4.0", "Use statistics.mean() and statistics.median(). The :.1f format specifier keeps one decimal place.",
        ),
        _python(
            "exercise-2", "Reduce a matrix across each axis",
            "Build a NumPy array from the two rows in the starter. Print the sum for each row as a Python list after 'Row totals: '. Then print the maximum for each column as a Python list after 'Column maxima: '.",
            '''
            import numpy as np

            readings = np.array([[2, 5, 4], [1, 7, 8]])
            # Compute one result along each axis.
            ''',
            "Row totals: [11, 16]\nColumn maxima: [2, 7, 8]",
            "With axis=1, the operation combines columns within each row. With axis=0, it combines rows within each column. Use .tolist() to print a Python list.",
            packages=["numpy"],
        ),
        _python(
            "project", "Summarize readings from two rain gauges",
            "Treat each column as one gauge and each row as a day. Calculate each gauge's mean ignoring np.nan, and the number of recorded readings per gauge. For gauges A and B in that order, print 'GAUGE: mean N.N, samples M' using one decimal for the mean and an integer count. Keep a recorded zero in the calculation.",
            '''
            import numpy as np

            gauges = ["A", "B"]
            readings = np.array([[2.0, np.nan], [4.0, 0.0], [np.nan, 6.0], [9.0, 9.0]])
            # Compute column-wise means and counts of non-NaN cells.
            ''',
            "A: mean 5.0, samples 3\nB: mean 5.0, samples 3",
            "np.nanmean(readings, axis=0) ignores missing cells. Invert np.isnan(readings) and add the Boolean values along the same axis to count actual measurements.",
            packages=["numpy"],
        ),
    ],
    25: [
        _python(
            "exercise-1", "Select a Series value by label",
            "Build a pandas Series with the supplied section names as its index and the matching totals as values. Use label lookup to print 'Orbit: N'. Then print the sum of all three values as 'Total: N'.",
            '''
            import pandas as pd

            sections = ["Orbit", "Ocean", "Forest"]
            totals = [7, 2, 9]
            # Build the labeled Series and use it for both results.
            ''',
            "Orbit: 7\nTotal: 18", "Pass sections as the index argument and use .loc['Orbit'] for the named value.",
            packages=["pandas"],
        ),
        _python(
            "exercise-2", "Filter and order a DataFrame",
            "Turn the supplied records into a DataFrame. Keep rows where the seats value is at least 15 and the open value is True. Sort the remaining rows by seat count from biggest to smallest, then print the room names one per line.",
            '''
            import pandas as pd

            records = [
                {"room": "Loft", "seats": 18, "open": True},
                {"room": "Gallery", "seats": 30, "open": True},
                {"room": "Studio", "seats": 12, "open": True},
                {"room": "Hall", "seats": 44, "open": False},
            ]
            # Filter across both columns and sort the remaining records.
            ''',
            "Gallery\nLoft", "Use & between the two Boolean conditions, and pass ascending=False to sort_values().",
            packages=["pandas"],
        ),
        _python(
            "project", "Group completed orders into a revenue report",
            "Read the starter CSV into a DataFrame. Keep only rows with status paid. Add a revenue column equal to price multiplied by quantity. Group the revenues by stall, printing one line per stall in alphabetical order as 'STALL: N.NN'. Then print 'Total: N.NN' for the paid rows.",
            r'''
            from io import StringIO
            import pandas as pd

            source = StringIO('stall,price,quantity,status\nArt,2.50,4,paid\nTea,1.25,8,paid\nArt,4.50,2,paid\nTea,1.25,3,pending\n')
            # Read, filter, calculate, and group the data.
            ''',
            "Art: 19.00\nTea: 10.00\nTotal: 29.00",
            "After filtering with .loc, copy the filtered rows before creating the computed column. groupby('stall')['revenue'].sum() yields the stall totals.",
            packages=["pandas"],
        ),
    ],
    26: [
        _python(
            "exercise-1", "Return a status for a route parameter",
            "Complete room_page(), the function a web route would call with a room number. Return (200, NAME) for a known room and (404, 'Room not found') otherwise. For each provided number, unpack its returned tuple and print 'STATUS BODY'. This exercise calls the view directly without opening a server.",
            '''
            rooms = {1: "Lantern Room", 4: "Reading Room"}

            def room_page(room_number):
                pass

            for room_number in [4, 9]:
                # Call room_page() and print the two returned values.
                pass
            ''',
            "200 Reading Room\n404 Room not found", "Look up the number in rooms and keep status and body in a consistent tuple order.",
        ),
        _python(
            "exercise-2", "Escape titles inserted into a page",
            "Render a heading as one HTML string using the supplied title. Escape the title using the standard library so its ampersand and angle brackets appear as text. Print the heading with a real opening and closing h1 tag and the escaped title between them.",
            '''
            from html import escape

            title = "Ink & Paper <2027>"
            # Escape the value and insert it between the heading tags.
            ''',
            "<h1>Ink &amp; Paper &lt;2027&gt;</h1>", "Call escape() on the title before you format the heading. Flask's Jinja HTML templates perform the same kind of escaping for inserted values.",
        ),
        _local(
            "project", "Build a small Flask timetable site",
            "In a local virtual environment, install Flask. Create app.py with a Flask app, a GET route at /, and a GET route at /rooms/<int:room_id>. Let the home view render templates/index.html and pass a dictionary containing 1: 'Lantern Room'. Make the room view return the stored name or return 'Room not found' with status 404. Add templates/base.html with a navigation link to / and a named block, then make index.html extend it and link to room 1 with url_for(). Add static/site.css and link it from the base template using Flask's static endpoint.",
            "GET routes can use app.route(). Keep both HTML files under templates, and call url_for() with the name of the room view and its room_id parameter.",
            "Use app.test_client() in a local Python script. GET / should return 200 and contain both /rooms/1 and /static/site.css in its rendered HTML. GET /rooms/1 should return 200 and 'Lantern Room'. GET /rooms/99 should return 404 with 'Room not found'.",
        ),
    ],
    27: [
        _python(
            "exercise-1", "Find and project fields from mock room documents",
            "Treat the starter list as a temporary collection. Select room documents with at least 20 seats and print only their name, one per line in input order. Use a numeric comparison like MongoDB's $gte filter and leave all document dictionaries unchanged.",
            '''
            documents = [
                {"_id": "n1", "name": "North", "seats": 24},
                {"_id": "r1", "name": "River", "seats": 12},
                {"_id": "p1", "name": "Pine", "seats": 36},
            ]
            # Filter by seats and project the name from each matching document.
            ''',
            "North\nPine", "Compare each document's seats to 20 and read its name only when the comparison succeeds.",
        ),
        _python(
            "exercise-2", "Update one document and delete another by ID",
            "Use the starter dictionary as documents indexed by _id. Change only m1's checked_out value to True. Remove m2 using its ID. Finally, print each remaining document in sorted ID order as 'ID: NAME (checked out)' or 'ID: NAME (available)'.",
            '''
            documents = {
                "m1": {"name": "Tripod", "checked_out": False},
                "m2": {"name": "Stand", "checked_out": False},
                "m3": {"name": "Lamp", "checked_out": False},
            }
            # Update m1, delete m2, and print the rest by ID.
            ''',
            "m1: Tripod (checked out)\nm3: Lamp (available)", "Update the nested dictionary field directly. Use del or pop() on the outer dictionary to remove a document.",
        ),
        _python(
            "project", "Create a sorted equipment availability report",
            "Make an in-memory report like a MongoDB filter, sort, limit, and projection. Keep only active documents with quantity greater than zero. Sort by quantity from largest to smallest, breaking ties by ascending _id. Keep just the first two. Print one line per result in the form 'NAME: QUANTITY', exposing only those two fields.",
            '''
            inventory = [
                {"_id": "a2", "name": "Brushes", "quantity": 6, "active": True},
                {"_id": "a3", "name": "Tubes", "quantity": 9, "active": False},
                {"_id": "a5", "name": "Aprons", "quantity": 7, "active": True},
                {"_id": "a1", "name": "Rollers", "quantity": 7, "active": True},
                {"_id": "a4", "name": "Easels", "quantity": 0, "active": True},
            ]
            # Filter, sort, limit, and project the mock documents.
            ''',
            "Rollers: 7\nAprons: 7", "A sort key of (-quantity, document_id) implements both directions. Slice the sorted list before printing the projected fields.",
        ),
    ],
    28: [
        _python(
            "exercise-1", "Read the first line of a mock HTTP request",
            "Take the first line of the supplied HTTP/1.1 request. Split it into its method, request target, and version. Preserve the query string in the target. Print the values in order as 'Method: VALUE', 'Target: VALUE', and 'Version: VALUE'.",
            r'''
            raw = "GET /catalog?room=2 HTTP/1.1\r\nHost: example.invalid\r\nAccept: application/json\r\n\r\n"
            # Parse only the start line. There is no need to open a connection.
            ''',
            "Method: GET\nTarget: /catalog?room=2\nVersion: HTTP/1.1", "Split once at CRLF to take the first line, then split that line on whitespace.",
        ),
        _python(
            "exercise-2", "Read an HTTP response body and its content type",
            "Split the response fixture at the blank line into a header block and a body. Extract the numeric status code from the first line and the media type from the Content-Type header. Print 'Status: VALUE' and 'Type: VALUE', then parse the JSON body and print 'Label: VALUE' using its label field.",
            r'''
            import json

            raw = 'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nX-Source: fixture\r\n\r\n{"label":"South gallery"}'
            # Separate the status line and headers from the body, then decode the JSON.
            ''',
            "Status: 200\nType: application/json\nLabel: South gallery",
            "Use a single split on '\\r\\n\\r\\n'. In the header block, separate each field name from its value at the first colon.",
        ),
        _python(
            "project", "Handle three outcomes from a mock catalog API",
            "Complete describe_response() for the supplied response objects. For status 200, parse the JSON and return 'OK: NAME' from its name field. For status 204, return 'No content' without parsing. For other statuses, return 'HTTP error: STATUS' without parsing. Print one result per fixture in the given order.",
            '''
            import json

            responses = [
                {"status": 200, "body": '{"name":"North gallery"}'},
                {"status": 204, "body": ""},
                {"status": 404, "body": "Missing"},
            ]

            def describe_response(response):
                pass

            for response in responses:
                print(describe_response(response))
            ''',
            "OK: North gallery\nNo content\nHTTP error: 404",
            "Branch on status first. The 204 response has no body, and the error fixture's body is ordinary text.",
        ),
    ],
    29: [
        _python(
            "exercise-1", "Handle GET for a known and unknown bookmark",
            "Complete get_bookmark() to return (200, RECORD) if the ID is in bookmarks, or (404, {'error': 'Bookmark not found'}) otherwise. In the supplied loop, print 'STATUS MESSAGE' using the record's title or the error field as MESSAGE. Keep the function free of network requests.",
            '''
            bookmarks = {2: {"id": 2, "title": "Sketch ideas"}}

            def get_bookmark(bookmark_id):
                pass

            for bookmark_id in [2, 7]:
                # Print the status and the relevant field from the response body.
                pass
            ''',
            "200 Sketch ideas\n404 Bookmark not found",
            "Use dict.get() to find the record and return consistent tuples from both result branches.",
        ),
        _python(
            "exercise-2", "Validate a POST body before creating a record",
            "Complete create_bookmark(payload). If payload is missing a title, or the title is not a string or is blank after stripping, return (400, {'error': 'Title is required'}) without adding anything. Otherwise strip the title, build a record with id 1 and that title, append it to records, and return (201, RECORD). For both fixtures print 'STATUS MESSAGE', using title or error as the message. Finish with 'Stored: N'.",
            '''
            records = []
            payloads = [{"title": "  Maps  "}, {"title": " "}]

            def create_bookmark(payload):
                pass

            for payload in payloads:
                # Print the status and title or error from create_bookmark().
                pass
            # Print the size of records.
            ''',
            "201 Maps\n400 Title is required\nStored: 1",
            "Check the title's type before you call strip(). Append only after all checks pass.",
        ),
        _local(
            "project", "Implement and test a complete bookmark lifecycle",
            "Create app.py in a local virtual environment with Flask installed. Use an in-memory dictionary to store bookmarks with an integer id and a nonempty title. Add POST /api/bookmarks to validate and create a record with status 201 and a Location header, GET /api/bookmarks/<int:bookmark_id> to retrieve a record or return JSON with status 404, and PUT and DELETE on that same detail path to replace or remove it. PUT should return the updated record with status 200. A successful DELETE should return 204 with an empty body. In a separate local Python script, use app.test_client() to verify the lifecycle without starting a server.",
            "Store the record under its integer ID and use request.get_json() when reading POST and PUT data. The Location header from POST gives you the detail path for the other requests.",
            "Post {'title': 'Maps'} and expect 201 with /api/bookmarks/1 as the Location path. GET that path and expect 200 with title 'Maps'. PUT {'title': 'Trail maps'} and expect 200 with the new title. DELETE the path and expect 204 with an empty body. GET it again and expect 404.",
        ),
    ],
    30: [
        _python(
            "exercise-1", "Make a reusable counting function",
            "Complete activity_counts(rows). It should return a dictionary mapping each activity to its number of signups. The same function must return an empty dictionary for an empty list. Keep the assertions, then print each activity and its count in alphabetical order as 'ACTIVITY: N'.",
            '''
            def activity_counts(rows):
                pass

            signups = ["Prints", "Maps", "Prints"]
            assert activity_counts([]) == {}
            assert activity_counts(signups) == {"Prints": 2, "Maps": 1}
            # Print the computed counts in alphabetical order.
            ''',
            "Maps: 1\nPrints: 2", "Build the returned result inside the function so each call gets a fresh count. Use dict.get(activity, 0) before adding one.",
        ),
        _python(
            "exercise-2", "Diagnose a boundary case with named tests",
            "Complete seats_left() so it subtracts the booked count from capacity and never returns a negative number. Keep the four sample cases. For each, print 'LABEL: pass' if the computed result equals the expected value or 'LABEL: fail' otherwise. The labels and their order come from the starter.",
            '''
            def seats_left(capacity, booked):
                pass

            cases = [
                ("open", 5, 2, 3),
                ("full", 5, 5, 0),
                ("overbooked", 5, 8, 0),
                ("empty", 5, 0, 5),
            ]
            # Run the same function against each named case.
            ''',
            "open: pass\nfull: pass\noverbooked: pass\nempty: pass",
            "Use max(0, difference) to bound the result. Compare that value with each case's fourth entry.",
        ),
        _python(
            "project", "Build and explain a volunteer planner",
            "Read activity capacities from the provided JSON and volunteer signups from the CSV. Count only signups for activities defined in the capacity file, tallying the skipped rows separately. For each activity in alphabetical order, print 'ACTIVITY: N open' with a minimum of zero open places. Print 'Skipped rows: N' last and add a source comment explaining how you handled unrecognized activities.",
            r'''
            import csv
            import json
            from collections import Counter
            from io import StringIO

            capacity_json = '{"Prints": 2, "Maps": 3, "Drawing": 1}'
            signup_csv = StringIO('activity,volunteer\nPrints,Ada\nPrints,Noor\nMaps,Pilar\nSculpture,Jules\n')
            # Use a small input fixture to develop and explain the report.
            ''',
            "Drawing: 1 open\nMaps: 2 open\nPrints: 0 open\nSkipped rows: 1",
            "Use the parsed capacity mapping to distinguish recognized activities from skipped ones. A Counter gives zero for recognized activities without any signups.",
        ),
    ],
}
