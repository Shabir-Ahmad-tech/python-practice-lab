// Entries use the same section order as lesson-content-1.js and lesson-content-2.js.
function exercise(prompt, hint, expected, starter) {
  return starter ? { prompt, hint, expected, starter } : { prompt, hint, expected };
}

export const topicDrills = {
  1: [
    exercise(
      'Make this browser interpreter report its major version as a single number.',
      'Change tuple slicing to index 0. The version numbers are stored from largest component to smallest.',
      '3',
      `import sys

print(sys.version_info[:2])`
    ),
    exercise(
      'Change the multiplier from 6 to 8, then run the script and check both output lines.',
      'Leave the greeting alone. Edit the expression assigned to score.',
      'Welcome to the lab!\n56'
    ),
    exercise(
      'Set seats_left to zero. Check which message still prints when the room is full.',
      'The reservation desk message sits outside the indented if block.',
      'Reservation desk'
    ),
    exercise(
      'Replace the first value with the decimal 204.5 and check the reported type.',
      'A decimal point creates a float literal. Keep the other three values as they are.',
      'float\nstr\nlist\ndict'
    ),
  ],
  2: [
    exercise(
      'Add 10 to the measurement list. Check what changes in the length, maximum, and sum.',
      'Edit the square-bracketed list before the built-in functions run.',
      '4 3 10\n26 7 2.72'
    ),
    exercise(
      'Set width to 5 in the first assignment. Check the area and the order of the swapped values.',
      'The swap runs after area is calculated. Keep height equal to 3.',
      '15\n3 5'
    ),
    exercise(
      'Change receipt to the text \'18\' and check where Python uses that new value.',
      'Keep the quotation marks around the receipt value so int and float each convert text.',
      'str int\n-4 18.0 42!\n[\'l\', \'a\', \'b\']\nTrue'
    ),
    exercise(
      'Change the imaginary part of signal to 5 and check the real and imaginary output.',
      'The number immediately before j is the imaginary coefficient.',
      '12\n75\n2.0 5.0\n0.3'
    ),
  ],
  3: [
    exercise(
      'Make the stock increase by 4 instead of 3. See whether the final equality check still passes.',
      'Change the value on the right side of +=. Keep the subtraction unchanged.',
      '7\nFalse'
    ),
    exercise(
      'Convert 184 seconds using the existing quotient and remainder calculations.',
      'Set total_seconds to 184. The remainder is what is left after whole minutes.',
      '3 4\n3.5 -3\n-9 9\n(4+2j)'
    ),
    exercise(
      'Make copy refer to the same list as entry and see how the identity comparison changes.',
      'Assign the existing name entry to copy without creating another list literal.',
      'True True\nTrue True\nTrue'
    ),
    exercise(
      'Change count to 25 and see how the first condition evaluates when the division runs.',
      'The first comparison controls whether Python evaluates the expression after and.',
      'True\nUntitled\nTrue'
    ),
  ],
  4: [
    exercise(
      'Build the label \'South Gate\' by changing its first component. Check the printed length.',
      'Only edit the string before the first plus sign.',
      'South Gate 10\nOpen now\nCloses at 5\nVisitor\'s pass'
    ),
    exercise(
      'Set the price to 4.2 and keep the two-decimal display in all three lines.',
      'Update the number assigned to price. Its display precision is specified separately.',
      'notebook costs 4.20\nnotebook costs 4.20\nnotebook costs 4.20'
    ),
    exercise(
      'Change word to \'planet\'. Predict the three unpacked characters, then run the existing slices.',
      'The slices already use word. Only edit its initial string.',
      'p l a\nt lan pae tenalp'
    ),
    exercise(
      'Make the final endswith check match the lowercase end of route.',
      'endswith is case-sensitive. Look at the last three characters of route.',
      '0 9 -1\n4 9 2\nTrue True'
    ),
    exercise(
      'Join the cleaned names with \' + \' between them. Keep the uppercase output.',
      'Change the string immediately before .join(parts) and retain spaces around the symbol.',
      'IRIS + SAGE + THYME\niris, mint, thyme\na   b'
    ),
    exercise(
      'Replace \'3_rows\' with the valid identifier \'row_4\'. Check the two results on its line.',
      'An identifier can contain digits after its first character.',
      'True True\nFalse True True\nTrue True\nTrue True'
    ),
  ],
  5: [
    exercise(
      'Add the task \'pack\' to the end of tasks and check its length and membership test.',
      'Put a comma after the existing last entry and add the new string within the brackets.',
      '4 True\n[\'b\', \'o\', \'x\']'
    ),
    exercise(
      'Edit the second lane value to \'B3\' and see which of the two printed lines reflects the change.',
      'The starred unpacking happens before the assignment to lanes[1].',
      'A [\'B\', \'C\'] D\nD [\'A\', \'B3\']'
    ),
    exercise(
      'Insert \'Library\' at the beginning of stops instead of between the two existing stops.',
      'The first argument to insert is the zero-based position.',
      '[\'Library\', \'Pier\', \'Park\', \'Market\', \'Depot\']\n[\'Library\', \'Pier\', \'Park\', \'Market\', \'Depot\', \'Garage\']'
    ),
    exercise(
      'Remove \'bag\' before calling pop and compare the working list with its backup.',
      'Change the argument to remove. Then pop returns the newest remaining item instead of \'bag\'.',
      'mug\n[\'pen\'] [\'mug\', \'pen\', \'mug\', \'bag\']\n[]'
    ),
    exercise(
      'Make the sorted copy appear in ascending order. Keep the later reverse and in-place sort.',
      'Set reverse to False in the first sorted call or omit that named argument.',
      '2 0\n[3, 5, 7, 7]\n[5, 7, 3, 7]\n[3, 5, 7, 7]'
    ),
  ],
  6: [
    exercise(
      'Turn coordinate into a one-item tuple containing 4. Verify that its length becomes one.',
      'Keep a comma after the single item inside the parentheses.',
      '1\ntuple str'
    ),
    exercise(
      'Use one slice to show the first two stops. Keep the membership check and reverse slice.',
      'Use an omitted start and stop value 2. The stop position is excluded.',
      'market station\n(\'market\', \'park\') True\n(\'station\', \'river\', \'park\', \'market\')'
    ),
    exercise(
      'Add \'Rae\' in place of \'Amir\' and keep the original roster unchanged.',
      'The appended value is a one-item tuple, so keep its trailing comma.',
      '(\'Kai\', \'June\')\n(\'Mina\', \'June\', \'Rae\')'
    ),
  ],
  7: [
    exercise(
      'Replace the repeated \'north\' scan with \'east\'. Compare the total and unique counts.',
      'Edit the third entry in scans. The set and its sorted view update from that list.',
      '4 4\nTrue [\'east\', \'north\', \'south\', \'west\']'
    ),
    exercise(
      'Discard \'desk\' from the set before printing it, then observe that clear still empties the set.',
      'Change the argument to discard. No exception is raised for a missing member either.',
      '[\'chair\']\n0'
    ),
    exercise(
      'Add \'agenda\' to the late set and compare the resulting intersection and differences.',
      'Add the same string to the set literal assigned to late.',
      '[\'agenda\', \'map\', \'notes\', \'slides\']\n[\'agenda\', \'map\', \'notes\']\n[] [\'slides\']\n[\'slides\']'
    ),
    exercise(
      'Remove \'badge\' from packed and check the subset and superset tests again.',
      'Keep \'badge\' in required. Only change the set that represents what was packed.',
      'False False\nTrue'
    ),
  ],
  8: [
    exercise(
      'Test membership of the actual key \'open\' in place of the integer 12. Keep the room value 12.',
      'The in operator checks dictionary keys. Edit the last membership test on the first print line.',
      '3 True True\n[\'paper\']'
    ),
    exercise(
      'Have get return 5 for the missing notebooks key. Confirm that this does not insert the key.',
      'Change only the second argument to get, which supplies the fallback.',
      '7\n5 False'
    ),
    exercise(
      'Pop \'mugs\' instead of \'cups\' and compare stock with the backup.',
      'Change the key passed to pop. The separate popitem call still removes the newest entry.',
      '5 (\'bowls\', 2)\n{\'cups\': 3} {\'mugs\': 5, \'cups\': 3, \'bowls\': 2}\n{}'
    ),
    exercise(
      'Add \'cups\' with quantity 2 in place of \'bowls\' and compare the key snapshot with the current dictionary.',
      'Change the key in the assignment after keys_before is created.',
      '[\'mugs\'] [\'mugs\', \'cups\']\n[5, 2]\n[(\'mugs\', 5), (\'cups\', 2)]'
    ),
  ],
  9: [
    exercise(
      'Set the cost to 10. Check which message still prints when the purchase is over budget.',
      'The allowed message is indented under the balance check.',
      'Check finished'
    ),
    exercise(
      'Test the exact distinction boundary by setting the score to 95.',
      'The first branch uses >=, so equality enters that branch.',
      'Distinction'
    ),
    exercise(
      'Make the student ticket unverified so the program asks to see identification.',
      'Change the Boolean assigned to verified to False.',
      'Show student ID'
    ),
    exercise(
      'Set the guide off duty so the second condition prints its message.',
      'Change on_duty to False. The second if checks not on_duty.',
      'Wait here'
    ),
  ],
  10: [
    exercise(
      'Make the loop skip 3 rather than 2. Keep the break when the counter reaches 5.',
      'Edit the equality comparison directly above continue.',
      '1\n2\n4'
    ),
    exercise(
      'Add one clip to stock and see that the loop now prints all three items.',
      'Change the value stored under \'clips\'. The continue condition only skips zero.',
      'pens 4\nclips 1\nfolders 2'
    ),
    exercise(
      'Change the middle range to advance by 2 rather than 3. Keep the same start and stop.',
      'The third argument to range controls its step.',
      '[0, 1, 2]\n[2, 4, 6, 8]\n[5, 4, 3, 2]'
    ),
    exercise(
      'Search for the existing seat \'B2\'. Check what the loop\'s else block does when a match is found.',
      'Only change the comparison in the second loop. break skips that loop’s else block.',
      'A1\nA2\nB1\nB2'
    ),
  ],
  11: [
    exercise(
      'Change the function body so both calls print \'Study room is closed\'.',
      'Edit the single string inside the function’s indented body.',
      'Study room is closed\nStudy room is closed'
    ),
    exercise(
      'Order five items in the first call. Keep the unit price of 3 and the second call unchanged.',
      'Change only the first count keyword argument.',
      '5 15\n(2, 10)'
    ),
    exercise(
      'Change the default separator to \' | \' and see why the second call keeps its plus sign.',
      'Edit the separator default on the function definition. Keep the explicit second-call separator.',
      'small | blue\nwood + glass'
    ),
    exercise(
      'Give the Pine booking an hour of \'14:00\' while keeping the Oak booking as it is.',
      'Pass hour as a keyword in the call that currently supplies only \'Pine\'.',
      'Oak: 10:00\nPine: 14:00'
    ),
    exercise(
      'Issue ticket 35 instead of 12 using the same formatter.',
      'Change the number passed to issue. The formatter stays as the first argument.',
      'Ticket #35'
    ),
  ],
  12: [
    exercise(
      'Use the function imported from the temporary conversion module to convert 4 minutes to seconds.',
      'Change the argument in the final call. The module defines how one minute converts.',
      '240',
      `from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    path = Path(folder) / 'conversion.py'
    path.write_text('def minutes_to_seconds(minutes):\\n    return minutes * 60\\n', encoding='utf-8')
    spec = spec_from_file_location('conversion', path)
    conversion = module_from_spec(spec)
    spec.loader.exec_module(conversion)
    to_seconds = conversion.minutes_to_seconds

print(to_seconds(3))`
    ),
    exercise(
      'Check the type of the function os.getcwd itself by removing the call parentheses. Compare the first result with the other checks.',
      'isinstance receives either the function or its returned string, depending on the parentheses.',
      'False\n3\nTrue'
    ),
    exercise(
      'Add 9 to the data in values and compare the statistics with their first run.',
      'Edit the list only. Keep both copies of 4 so the mode stays unambiguous.',
      '9.0 -3 -2\n16.0 3.0 3.14\n5 4 4 2.65'
    ),
    exercise(
      'Draw five unique items and check that the two printed sample lengths agree.',
      'The second argument to sample is the number of items to draw.',
      '5 5\nTrue True\nTrue True'
    ),
  ],
  13: [
    exercise(
      'Triple the amounts in scaled while leaving the square table unchanged.',
      'Edit the expression before for in the first list comprehension.',
      '[9, 15, 21]\n[(0, 0), (1, 1), (2, 4), (3, 9)]'
    ),
    exercise(
      'Keep only even values strictly greater than 2 in the first list comprehension.',
      'Change the cutoff in the first filter. Leave the parity test in place.',
      '[6]\n[-1, 3]\n[10, 20, 30]'
    ),
    exercise(
      'Sort the pairs by their names in alphabetical order while keeping the subtraction example.',
      'The name is the first element of each pair, and the numeric score is the second.',
      '[(\'blue\', 5), (\'green\', 2)]\n8',
      `pairs = [('green', 2), ('blue', 5)]
print(sorted(pairs, key=lambda item: item[1]))
print((lambda low, high: high - low)(3, 11))`
    ),
    exercise(
      'Set the first closure to add 5. Check that the second closure still subtracts one.',
      'Change the argument to offset_by for the first closure. Each call remembers its own number.',
      '15 9'
    ),
  ],
  14: [
    exercise(
      'Apply a shift of 5 twice to the starting value 4.',
      'The number passed to shift_by is the amount used on each application.',
      '14'
    ),
    exercise(
      'Start the second counter at 40. Observe that the calls to the first counter keep their own sequence.',
      'Only change the argument used to create second.',
      '11 12 41'
    ),
    exercise(
      'Swap the two decorator lines so the result has angle brackets on the outside.',
      'The decorator closest to the function wraps its return value first.',
      '<[LAB]>\nbadge'
    ),
    exercise(
      'Keep only readings greater than 8. Check what the second print yields after the iterator is consumed.',
      'The filter’s lambda returns True for values that belong in the output.',
      '[\'9 cm\']\n[]'
    ),
    exercise(
      'Change the first number to 5 and recalculate the product. The empty-input case should still use its starting value.',
      'Edit the first item in numbers, leaving the two initial values of 1 unchanged.',
      '60\n1'
    ),
  ],
  15: [
    exercise(
      'Correct the syntax inside the example string so the program reports \'Syntax fixed\'.',
      'Add the punctuation that starts an indented block after if True.',
      'Syntax fixed',
      `try:
    compile('if True\\n    print(1)', '<example>', 'exec')
except SyntaxError as error:
    print(type(error).__name__)
else:
    print('Syntax fixed')`
    ),
    exercise(
      'Repair only missing_index so the output lists the three remaining error types.',
      'The list inside missing_index contains exactly one element, at position 0.',
      'NameError\nKeyError\nAttributeError'
    ),
    exercise(
      'Replace the invalid imported name with math’s square-root function. The missing-module example should still report an error.',
      'The math function is exported as sqrt.',
      'ModuleNotFoundError'
    ),
    exercise(
      'Correct the arithmetic in bad_divisor by dividing by 2. The first two demonstrations should still report their errors.',
      'Replace the denominator in the return statement of bad_divisor.',
      'TypeError\nValueError'
    ),
  ],
  16: [
    exercise(
      'Change the opening minute from 30 to 45 and check the hour, minute, and second line.',
      'The fifth argument to datetime is the minute. Keep the date and time zone.',
      '2026 4 16\n9 45 0\n0'
    ),
    exercise(
      'Reformat the first printed date as \'2026/04/16\'. Keep the parsing and time format unchanged.',
      'Change the separators inside the first strftime format string, without changing the directives.',
      '2026/04/16\n09:30:00'
    ),
    exercise(
      'Set the opening time to 9:05 and combine it with the same delivery day.',
      'The time constructor takes hour first, then minute.',
      '2026-04-17T09:05:00'
    ),
    exercise(
      'Move the deadline to only two hours after the start. Compare the elapsed days and total seconds.',
      'Set the timedelta days argument to zero and leave its hours argument at two.',
      '2026-04-16T12:00:00\n0 7200\n7200'
    ),
  ],
  17: [
    exercise(
      'Replace the second input with \'12\'. Check that the success and cleanup lines both run.',
      'Keep the second argument a string. int converts it inside parse_seats.',
      'Seats: 8\nFinished reading.\nSeats: 12\nFinished reading.'
    ),
    exercise(
      'Set the Library booking to 10 seats. Keep the dictionary unpacking and other bookings unchanged.',
      'Change the value under the seats key in the dictionary preceded by **.',
      'Studio: 12 seats\nLibrary: 10 seats\nMon [\'Tue\', \'Wed\'] Thu'
    ),
    exercise(
      'Reverse the dictionary unpacking order so the default name wins while the score stays the same.',
      'When dictionaries contain the same key, the last unpacked value replaces the first.',
      'Round one 17'
    ),
    exercise(
      'Start the shift numbers at 10. Keep the name-to-shift pairs the same.',
      'The start keyword on enumerate controls the displayed sequence number.',
      '10. Jules: morning\n11. Nia: evening'
    ),
  ],
  18: [
    exercise(
      'Change the final test to check whether \'C1\' is a full room code.',
      'The pattern requires one capital letter followed by exactly two digits.',
      'None\nB24 (5, 8)\nFalse'
    ),
    exercise(
      'Replace \'ink\' with \'cartridge\' in the substitution line. Compare the copy printed by the split line.',
      'Change the replacement argument to re.sub. This call returns a new string.',
      '[\'6\', \'12\', \'40\']\nPaper: 6 | cartridge: 12; clips: 40\n[\'Paper: 6\', \'ink: 12\', \'clips: 40\']'
    ),
    exercise(
      'Allow \'.py\' files as well as \'.txt\' and \'.csv\' files.',
      'Add py as a third alternative inside the extension group. Keep the literal period.',
      'draft.txt txt\ndesign.csv csv\ndraft.py py'
    ),
    exercise(
      'Match digit sequences while leaving the minus sign out of each match. Observe the new difference between maximum and minimum.',
      'The optional minus in the pattern is the -? prefix. Keep the digit and repetition tokens.',
      '8\nitem_3 True\n3item False\nclass False'
    ),
    exercise(
      'Count the three most common words instead of two. Keep the text-cleaning steps.',
      'The argument to most_common controls how many results it returns.',
      '[(\'tea\', 3), (\'cocoa\', 2), (\'and\', 1)]'
    ),
  ],
  19: [
    exercise(
      'Add a third line, \'South hall\', to the in-memory file. Check which call reads it.',
      'Append South hall followed by \\n inside StringIO. readline already consumes the first line.',
      'North hall\n[\'East hall\\n\', \'South hall\\n\']'
    ),
    exercise(
      'Write the second line in overwrite mode and compare the line count.',
      'Change the file mode in path.open from append to write. The file lives in a temporary directory.',
      '1\nFalse'
    ),
    exercise(
      'Change the JSON value of active to false. Verify it round-trips back to JSON.',
      'Edit the raw JSON literal. JSON spells its Boolean values true and false in lowercase.',
      'West\n{"active": false}'
    ),
    exercise(
      'Change the count for Notebooks from 3 to 7 and recalculate the total. Keep the quoted label.',
      'Edit that numeric field inside the in-memory CSV string.',
      'Pens, blue\n12'
    ),
    exercise(
      'Make \'Card\' a supply item instead of a paper item. Check that get reads the new attribute value.',
      'Change the kind attribute on the XML item containing Card.',
      'tool Brush\nsupply Card'
    ),
  ],
  20: [
    null, // Install packages for the intended interpreter
    null, // Inspect, record, and remove packages
    exercise(
      'Add two digital records to the response fixture so digital becomes the most common format.',
      'Extend the JSON list with two objects that each have a format of digital. Keep the fixture local.',
      '(\'digital\', 3)'
    ),
    exercise(
      'Select the reports module path from the example package. Keep the package name labtools.',
      'Change the filename assigned to module. A module’s filename stem is what you use after the package name.',
      'from labtools import reports',
      `from pathlib import PurePosixPath

package = PurePosixPath('labtools')
module = package / 'tables.py'
print(f'from {package.name} import {module.stem}')`
    ),
    null, // Choose a dependency for the job
  ],
  21: [
    exercise(
      'Change the default shelf capacity to 7. Check that the cart still uses its explicit capacity.',
      'Edit the default number in Shelf.__init__. Leave the object creation calls unchanged.',
      'Cupboard 7\nCart 2'
    ),
    exercise(
      'Add the notebook to the second cart instead of the first. Check that only the second count increases.',
      'Change the object name before .add. Each instance has a separate items list.',
      '0 1'
    ),
    exercise(
      'Create the notice at 18:00 instead of 15:00. Let the subclass keep the inherited title.',
      'Change only the second argument to the TimedNotice constructor call.',
      'Sketch club at 18:00'
    ),
    exercise(
      'Give the second rectangle a height of 5. Compare the areas to see how each instance holds separate dimensions.',
      'The second constructor call supplies width first and height second.',
      '12 30',
      `class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

first = Rectangle(3, 4)
second = Rectangle(6, 2)
print(first.area(), second.area())`
    ),
  ],
  22: [
    exercise(
      'Make the sample HTML parser extract the text from both paragraphs. The page is already stored in a string.',
      'Set the content variable to include a second paragraph after the first one. The parser looks for p tags.',
      '[\'Morning session\', \'Evening session\']',
      `from xml.etree.ElementTree import fromstring

content = '<main><p>Morning session</p></main>'
page = fromstring(content)
print([paragraph.text for paragraph in page.findall('p')])`
    ),
    exercise(
      'Restrict the CSS selection to the item whose data-slot is \'B2\'.',
      'Append an attribute selector such as [data-slot="B2"] to the existing li selector.',
      'B2 Bookbinding'
    ),
    exercise(
      'Add a table row for Gallery with 26 seats and export both records.',
      'Add <tr><td>Gallery</td><td>26</td></tr> before the table’s closing tag.',
      '[{"room": "Loft", "seats": 18}, {"room": "Gallery", "seats": 26}]'
    ),
  ],
  23: [
    null, // Isolate a project’s installed packages
    null, // Activate or call the environment interpreter directly
    exercise(
      'Correct the second check so it confirms that the package prefix is a string.',
      'sys.prefix is a path stored as text. Change the type given to isinstance.',
      'Interpreter version: 3\nPackage prefix is a string: True',
      `import sys

print('Interpreter version:', sys.version_info.major)
print('Package prefix is a string:', isinstance(sys.prefix, bytes))`
    ),
  ],
  24: [
    exercise(
      'Replace the long wait of 13 with 8, then compare the mean, median, and mode.',
      'Edit the last element of waits. Keep the repeated 3 values.',
      '4 3 3'
    ),
    exercise(
      'Create the array with integer data instead of float data, then check its dtype kind.',
      'Change the dtype argument. Shape and size depend on the nested rows, not the dtype.',
      '2 (2, 3) 6\ni\n[[2, 4, 6], [1, 3, 5]]'
    ),
    exercise(
      'Cube each seat count instead of squaring it and keep the other element-wise outputs.',
      'Change the exponent in the last print call.',
      '[7, 10, 13] [3, 6, 9]\n[10, 16, 22] [2.5, 4.0, 5.5]\n[1, 0, 1] [2, 4, 5]\n[125, 512, 1331]'
    ),
    exercise(
      'Reshape the six values to three rows and two columns. Run the existing indexing and flattening operations.',
      'Edit the two arguments to reshape. Their product still needs to be six.',
      '3\n[[6, 5], [4, 3], [2, 1]]\n[1, 3, 5, 2, 4, 6]\n5.0'
    ),
    exercise(
      'Generate five evenly spaced points between 0 and 8 in the first line.',
      'The third argument to linspace counts the endpoints as part of the requested number.',
      '[0.0, 2.0, 4.0, 6.0, 8.0]\n[1.0, 10.0, 100.0]\n[3, 5, 3, 5] [3, 3, 5, 5]\n(2, 3) True'
    ),
    exercise(
      'Include all readings at or above 4 in the final output. Keep the matrix summaries unchanged.',
      'Edit the cutoff within the square brackets that select values by a Boolean mask.',
      '2 8 5.0\n[4.0, 6.0]\n[3.0, 7.0]\n[4, 6, 8]'
    ),
    exercise(
      'Change the input column vector from [4, 2] to [5, 2] and check the new transformed coordinates.',
      'Change the first element in the right-hand array of the @ expression.',
      '23\n[[12], [6]]\n6'
    ),
  ],
  25: [
    exercise(
      'Look up the value with label \'east\' rather than \'west\'. Keep the same Series.',
      'Edit the string inside the .loc brackets, which select by label.',
      '[0, 1]\n7\n[2, 2]\n[0.0, 2.0, 4.0]'
    ),
    exercise(
      'Print the list of seat counts from the DataFrame instead of the list of room names.',
      'Change the column label in the last line. The equality checks can stay as they are.',
      'True True\n[18, 40]'
    ),
    exercise(
      'Print the first two room names instead of only the first. Keep the last-row and missing-value checks.',
      'The argument to head controls how many initial rows it returns.',
      '(3, 2) [\'room\', \'seats\']\n[\'Loft\', \'Hall\'] [\'Studio\']\n1'
    ),
    exercise(
      'Set the ink quantity to 5 in the labeled assignment, then check the recalculated total.',
      'Edit the value after the .loc assignment. A second calculation refreshes the total.',
      '[\'10.00\', \'20.00\']'
    ),
    exercise(
      'Lower the minimum seats to 8 so both Python events match the filter.',
      'Change only the numeric condition combined with the title mask.',
      '[\'Python picnic\', \'Python lab\']\n[\'Python lab\', \'Sewing circle\', \'Python picnic\']\n{\'Hall\': 15, \'Park\': 26}'
    ),
  ],
  26: [
    null, // Set up a Flask project
    exercise(
      'Add \'Sculpture\' for day 9 so the second call succeeds. This models the Flask route’s decision without opening a server.',
      'Add a second key-value pair to sessions. The function returns 404 only when the key is absent.',
      'Day 1: Drawing\n200',
      `sessions = {1: 'Drawing'}

def session(day):
    name = sessions.get(day)
    if name is None:
        return 'Session not found', 404
    return f'Day {day}: {name}', 200

print(session(1)[0])
print(session(9)[1])`
    ),
    exercise(
      'Change the heading to \'Clay & Paper\'. Observe how an escaped heading renders the ampersand.',
      'Update the data value, not the h1 tags. escape converts the special character to HTML text.',
      '<h1>Clay &amp; Paper</h1>',
      `from html import escape

title = 'Arts & Crafts'
print(f'<h1>{escape(title)}</h1>')`
    ),
    exercise(
      'Change the link path to \'/sessions\' and verify that the shared navigation points there.',
      'Edit the path variable. The same navigation function can be called by more than one page.',
      '<nav><a href="/sessions">Festival</a></nav>',
      `from html import escape

path = '/about'

def navigation(href):
    return f'<nav><a href="{escape(href)}">Festival</a></nav>'

print(navigation(path))`
    ),
    exercise(
      'Use the hosting environment’s PORT value when present, and keep 8000 as the fallback.',
      'Read settings with get(\'PORT\', 8000). This exercise uses a local configuration fixture.',
      'Configured port: 8080',
      `settings = {'PORT': '8080'}
port = 8000
print('Configured port:', int(port))`
    ),
  ],
  27: [
    exercise(
      'Change the Loft document’s seat count to 22 while preserving its identifier.',
      'Update seats inside the dictionary. The printed values imitate a small MongoDB document.',
      'r1 22',
      `room = {'_id': 'r1', 'name': 'Loft', 'seats': 18}
print(room['_id'], room['seats'])`
    ),
    exercise(
      'Change the example connection setting to name the festival database. The program inspects the URI and never opens a connection.',
      'The database name is the segment after the slash. Leave the hostname and port alone.',
      'localhost 27017\nfestival',
      `from urllib.parse import urlsplit

uri = 'mongodb://localhost:27017/workshops'
connection = urlsplit(uri)
print(connection.hostname, connection.port)
print(connection.path.lstrip('/'))`
    ),
    exercise(
      'Insert another document with the unique identifier \'r4\' after Studio.',
      'Add one append call with its own _id, name, and seat count before the IDs are printed.',
      '[\'r1\', \'r2\', \'r3\', \'r4\']'
    ),
    exercise(
      'Keep only rooms with 20 or more seats while retaining the current name-only projection.',
      'Change the numeric test after if in the list comprehension.',
      '[{\'name\': \'Gallery\'}]'
    ),
    exercise(
      'Return the two largest rooms from the local data. This uses the same order-then-limit idea as a database cursor.',
      'The slice runs after sorting. Its stop value controls how many records remain.',
      '[\'Hall\', \'Loft\']',
      `rooms = [{'name': 'Loft', 'seats': 18}, {'name': 'Hall', 'seats': 40}, {'name': 'Studio', 'seats': 12}]
ranked = sorted(rooms, key=lambda room: room['seats'], reverse=True)
print([room['name'] for room in ranked[:1]])`
    ),
    exercise(
      'Use the record ID \'r2\' as the update filter. Confirm that the other record is unchanged.',
      'Edit the match_id string. The conditional imitates a database update filter.',
      '[(\'Loft\', 18), (\'Studio\', 24)]',
      `rooms = [{'_id': 'r1', 'name': 'Loft', 'seats': 18}, {'_id': 'r2', 'name': 'Studio', 'seats': 12}]
match_id = 'r1'
for room in rooms:
    if room['_id'] == match_id:
        room['seats'] = 24
print([(room['name'], room['seats']) for room in rooms])`
    ),
  ],
  28: [
    exercise(
      'Request the single-room endpoint. Check what the contract declares for that path.',
      'Choose the key \'/rooms/1\' from the contract dictionary.',
      '200 Single room or 404',
      `contract = {'/rooms': '200 List of rooms', '/rooms/1': '200 Single room or 404'}
path = '/rooms'
print(contract[path])`
    ),
    exercise(
      'Change the fixture status line to report \'201 Created\'. Keep its header and body unchanged.',
      'Edit the first section of message. The code prints the second part of the status line.',
      '201\nContent-Type: application/json\n{"room":"Loft"}'
    ),
    exercise(
      'Set the room\'s available value to false. Keep the successful HTTP status so the JSON body is still processed.',
      'Use lowercase false in the JSON string. Python prints its decoded Boolean with a capital letter.',
      'Loft False'
    ),
    exercise(
      'Choose the method that creates a resource and verify the described operation.',
      'POST is the method in the mapping that creates a resource.',
      'Create',
      `operations = {'GET': 'Read', 'POST': 'Create', 'PUT': 'Replace', 'DELETE': 'Remove'}
method = 'GET'
print(operations[method])`
    ),
  ],
  29: [
    exercise(
      'Select the route that creates a bookmark on the collection path.',
      'Change the HTTP method in request_key. The dictionary pairs methods with paths.',
      'create_bookmark',
      `routes = {('GET', '/api/bookmarks'): 'list_bookmarks', ('POST', '/api/bookmarks'): 'create_bookmark'}
request_key = ('GET', '/api/bookmarks')
print(routes[request_key])`
    ),
    exercise(
      'Add bookmark 5 named \'Workshop schedule\'. Check that the collection grows and that requesting record 5 succeeds.',
      'The top-level keys in bookmarks are the resource IDs. Mirror the fields of bookmark 1.',
      '2\nSketch ideas\n200',
      `bookmarks = {1: {'id': 1, 'name': 'Sketch ideas'}}

def get_bookmark(bookmark_id):
    record = bookmarks.get(bookmark_id)
    if record is None:
        return 'Bookmark not found', 404
    return record['name'], 200

print(len(bookmarks))
print(get_bookmark(1)[0])
print(get_bookmark(5)[1])`
    ),
    exercise(
      'Give the request the name \'Plant list\' so record 1 is created rather than rejected.',
      'Change the name field in the fixture dictionary. A nonempty name takes the 201 path.',
      '201 Plant list',
      `bookmarks = {}
body = {'name': ''}
name = body.get('name', '').strip()
if name:
    bookmarks[1] = {'name': name}
    print('201', bookmarks[1]['name'])
else:
    print('422 Name is required')`
    ),
    exercise(
      'Set the target ID to 1 so deletion succeeds. Check the status and number of remaining records.',
      'The target ID must match a key present in bookmarks before pop runs.',
      '204\n0',
      `bookmarks = {1: 'Trail map'}
target = 5
removed = bookmarks.pop(target, None)
print(204 if removed is not None else 404)
print(len(bookmarks))`
    ),
    exercise(
      'Change the replacement name in this local CRUD sequence to \'Workshop notes\'. Keep the create and delete statuses.',
      'Edit the replacement name between the create print and the update print.',
      '201 /api/bookmarks/1\n200 Workshop notes\n204\n404',
      `bookmarks = {1: {'name': 'Music'}}
print('201 /api/bookmarks/1')
bookmarks[1] = {'name': 'Study music'}
print(200, bookmarks[1]['name'])
for attempt in range(2):
    print(204 if bookmarks.pop(1, None) is not None else 404)`
    ),
  ],
  30: [
    exercise(
      'Fix the assertion for a booking capacity of 8 with 3 seats filled. Keep the function and verify that the corrected check passes.',
      'The expected value is capacity minus booked. Edit the right-hand side of the assertion.',
      'Capacity check passed',
      `def available(capacity, booked):
    return max(0, capacity - booked)

assert available(8, 3) == 4
print('Capacity check passed')`
    ),
    exercise(
      'Increase Drawing capacity to 3 and check the two remaining-seat totals.',
      'Change the capacity in the dictionary used by the loop. Leave the registration CSV unchanged.',
      'Drawing: 1 open\nMusic: 2 open'
    ),
    null, // Reflect and share specific feedback
  ],
};
