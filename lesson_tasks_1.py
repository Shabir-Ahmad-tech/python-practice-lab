"""Original browser activities for Python Practice Lab, days 1 through 15."""

TASKS_1 = {
    1: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Repair a notice script",
            "prompt": "Add the missing punctuation after the condition, then indent the line that prints the copying notice. Keep the closing line outside the block. The script should print the notice and then the closing line.",
            "starter": (
                "copies = 3\n"
                "if copies > 0\n"
                "print('Copies ready')\n"
                "print('Desk closed')"
            ),
            "expected": (
                "Copies ready\n"
                "Desk closed"
            ),
            "hint": "An if header ends with a colon. Use four spaces for the line it controls.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Inspect three literal values",
            "prompt": "Use type(value).__name__ to print the type of each starter value. Print one type name per line in this order: room, seat, open_now. Keep the values exactly as given.",
            "starter": (
                "room = '304'\n"
                "seat = 8\n"
                "open_now = False\n"
                "# Print the three type names."
            ),
            "expected": (
                "str\n"
                "int\n"
                "bool"
            ),
            "hint": "The quotes around room make it text even though it contains digits.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Print a gallery station card",
            "prompt": "Make a three-line card for a gallery. Print the word 'Station' followed by the station name and print 'Slots' followed by the total capacity, calculated from shelves times slots_per_shelf. Then print 'Open' followed by the Boolean value from open_now. Use a single space between each label and value.",
            "starter": (
                "station = 'Workshop'\n"
                "shelves = 4\n"
                "slots_per_shelf = 6\n"
                "open_now = True\n"
                "# Calculate the total and print three lines."
            ),
            "expected": (
                "Station Workshop\n"
                "Slots 24\n"
                "Open True"
            ),
            "hint": "A print call can take a label and a value as separate arguments. Python inserts a space between them.",
        },
    ],
    2: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Convert a travel time to a float",
            "prompt": "Convert the text '18.5' to a float, add the 2.5-minute transfer, and print the total. On a second line print the type name of the total.",
            "starter": (
                "ride_text = '18.5'\n"
                "transfer_minutes = 2.5\n"
                "# Convert, add, and print."
            ),
            "expected": (
                "21.0\n"
                "float"
            ),
            "hint": "float() can parse a string containing a decimal number.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Unpack a carton tally",
            "prompt": "Unpack the four counts into variables named red, blue, green, and yellow. Print the blue and yellow counts on the first line, separated by a space. Use built-ins to print the smallest and largest counts on the second line, also separated by a space.",
            "starter": (
                "counts = (9, 5, 7, 2)\n"
                "# Unpack the counts and inspect the extremes."
            ),
            "expected": (
                "5 2\n"
                "2 9"
            ),
            "hint": "Write the four target names on one side of an assignment. Then use min(counts) and max(counts).",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Summarize a fundraiser ledger",
            "prompt": "A fundraiser records donations as whole-dollar strings. Keep the three entries in the starter. Convert all three to integers and collect them in a list. Print three lines: 'Donations' and the number of entries, 'Total' and the sum, then 'Largest' and the maximum. Separate each label and number with one space.",
            "starter": (
                "first, second, third = '12', '3', '15'\n"
                "# Convert the three values and summarize them."
            ),
            "expected": (
                "Donations 3\n"
                "Total 30\n"
                "Largest 15"
            ),
            "hint": "Build a list by calling int() on each string. len(), sum(), and max() give the three figures.",
        },
    ],
    3: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Pack complete trays and leftovers",
            "prompt": "Calculate how many full trays can be packed from 53 tiles at 12 tiles per tray. Print the number of full trays on the first line and the number of leftover tiles on the second line. Use whole-number division and remainder.",
            "starter": (
                "tiles = 53\n"
                "per_tray = 12\n"
                "# Print the full trays and leftover tiles."
            ),
            "expected": (
                "4\n"
                "5"
            ),
            "hint": "Use // for the whole quotient and % for the remainder.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Check two temperature bounds",
            "prompt": "Print whether the reading of 19 is between 18 and 22 inclusive. On the next line, print whether the reading is strictly outside that inclusive range. Use a chained comparison for the first check and or for the second.",
            "starter": (
                "reading = 19\n"
                "minimum = 18\n"
                "maximum = 22\n"
                "# Print the two Boolean results."
            ),
            "expected": (
                "True\n"
                "False"
            ),
            "hint": "The only ways to be outside an inclusive range are to be below its minimum or above its maximum.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Check a crate loading plan",
            "prompt": "A courier has three crates, each weighing 7 kg, plus 2 kg of packing material. Calculate and print the loaded weight as 'Weight' followed by a space and the number. Then print 'Fits' followed by a space and a Boolean that is true only when the load is no heavier than the limit and the truck is reserved. Finally print 'Room left' followed by a space and the unused weight capacity.",
            "starter": (
                "crates = 3\n"
                "kg_per_crate = 7\n"
                "padding_kg = 2\n"
                "limit_kg = 25\n"
                "reserved = True\n"
                "# Calculate the weight, test the plan, and report capacity."
            ),
            "expected": (
                "Weight 23\n"
                "Fits True\n"
                "Room left 2"
            ),
            "hint": "Use multiplication before adding the padding. Combine the weight comparison and reserved with and.",
        },
    ],
    4: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Build a lowercase exhibit slug",
            "prompt": "Convert the heading to lowercase, split it into its words, and join the words with hyphens. Print just the slug. Treat the leading spaces, repeated spaces, and tab as whitespace.",
            "starter": (
                "heading = '  River   TRAIL\\tGuide '\n"
                "# Normalize the heading and print the slug."
            ),
            "expected": "river-trail-guide",
            "hint": "split() without an argument groups consecutive whitespace. Call join() on '-'.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Locate a repeated marker",
            "prompt": "Use string search methods to find the first and last starting indexes of 'go' in the starter text. Print them separated by a space. Then use a slice based on those positions to print the text between the two markers, including its hyphens.",
            "starter": (
                "route = 'go-east-go-north'\n"
                "marker = 'go'\n"
                "# Locate both occurrences and slice between them."
            ),
            "expected": (
                "0 8\n"
                "-east-"
            ),
            "hint": "Call find() and rfind(). Start the slice after the first marker by adding len(marker) to its starting index.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Format a pop-up shop price card",
            "prompt": "Split the starter line into three pipe-separated fields in this order: name, size, and price. Strip space around every field and title-case the name. In the price text, replace the decimal comma with a period and convert it to a float. Use an f-string to print the product name, size in parentheses, a space, dash, space, and a dollar price with two decimal places.",
            "starter": (
                "record = '  cedar tray | small | 7,5 '\n"
                "# Clean the three fields and print a single price card."
            ),
            "expected": "Cedar Tray (small) - $7.50",
            "hint": "Assign name, size, and price from record.split('|'). Use strip(), title(), replace(), and the :.2f format specifier.",
        },
    ],
    5: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Copy and adjust a queue slice",
            "prompt": "Make a list containing the first three positions of the starter queue using a slice. In the new list only, replace the second entry with 'quartz'. Print the new list and then the original list. Leave the original queue unchanged.",
            "starter": (
                "queue = ['amber', 'jade', 'opal', 'pearl']\n"
                "# Slice the queue and revise the second entry in the new list."
            ),
            "expected": (
                "['amber', 'quartz', 'opal']\n"
                "['amber', 'jade', 'opal', 'pearl']"
            ),
            "hint": "A list slice makes a new list. Its second entry has index 1.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Apply a batch of crate edits",
            "prompt": "Add 'fuse' to the end of the list. Insert 'tape' before 'clip'. Remove the first occurrence of 'nut' by value, then pop the last element. Print the removed last element on one line and the remaining list on the next.",
            "starter": (
                "crate = ['nut', 'clip', 'nut']\n"
                "# Apply the edits in the stated order."
            ),
            "expected": (
                "fuse\n"
                "['tape', 'clip', 'nut']"
            ),
            "hint": "append() adds one element. Calling insert(1, value) makes room at the original second position. remove() finds the first match.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Prepare a shipment pick list",
            "prompt": "Keep the original pick list intact. Copy it, remove one 'sleeve', extend the copy with the two follow-up items, then sort the copy alphabetically. Print 'Sleeves' and the number of remaining sleeves on one line. Print the final list, then the original list, on their own lines.",
            "starter": (
                "picks = ['sleeve', 'box', 'sleeve', 'insert']\n"
                "follow_up = ['label', 'bag']\n"
                "# Build the revised list and print the three results."
            ),
            "expected": (
                "Sleeves 1\n"
                "['bag', 'box', 'insert', 'label', 'sleeve']\n"
                "['sleeve', 'box', 'sleeve', 'insert']"
            ),
            "hint": "Start with picks.copy(), then call remove(), extend(), and sort() on the copy. Call count() on that same list.",
        },
    ],
    6: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Attach one tuple field",
            "prompt": "Create a one-item tuple containing the value from suffix and concatenate it onto the existing record tuple. Print the combined tuple and then print its length on a separate line.",
            "starter": (
                "record = ('D4', 'ready')\n"
                "suffix = 'north'\n"
                "# Add suffix as a tuple field and print the result."
            ),
            "expected": (
                "('D4', 'ready', 'north')\n"
                "3"
            ),
            "hint": "Use a trailing comma inside the parentheses around suffix.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Unpack a tuple and test an entrant",
            "prompt": "Unpack the tuple into the first racer, a list of middle racers, and the last racer. Print the first and last racers separated by one space. Print the middle racers as a list on the second line. On the third line print whether 'Nico' is among the middle racers.",
            "starter": (
                "racers = ('Luz', 'Nico', 'Zara', 'Ike')\n"
                "# Unpack the finishing order and check the middle positions."
            ),
            "expected": (
                "Luz Ike\n"
                "['Nico', 'Zara']\n"
                "True"
            ),
            "hint": "Put a starred target between the first and last variable names. Use in to check its contents.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Revise a transit handout",
            "prompt": "Prepare a new tuple for a transit notice. Convert the original route tuple to a list so you can change its second stop to 'Museum'. Convert that list back to a tuple and concatenate a one-item tuple for the new final stop, 'Depot'. Print the revised tuple, its middle stops as a tuple slice excluding the first and last, and then the original tuple. Print one tuple per line.",
            "starter": (
                "route = ('Pier', 'Market', 'Garden')\n"
                "# Make a new route and keep the published route intact."
            ),
            "expected": (
                "('Pier', 'Museum', 'Garden', 'Depot')\n"
                "('Museum', 'Garden')\n"
                "('Pier', 'Market', 'Garden')"
            ),
            "hint": "Use list(route) while editing and tuple(editable) when finished. A slice ending at -1 excludes the last item.",
        },
    ],
    7: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Remove duplicates from a badge list",
            "prompt": "Convert the badge list to a set. Add 'Mira' and discard 'Inez' even though she was absent. Print the updated number of unique badges, then print the badges as a list sorted alphabetically.",
            "starter": (
                "badges = ['Kai', 'Bo', 'Kai', 'Uma']\n"
                "# Deduplicate the badges and apply the two updates."
            ),
            "expected": (
                "4\n"
                "['Bo', 'Kai', 'Mira', 'Uma']"
            ),
            "hint": "Use set() to deduplicate, add() for the new badge, and discard() for the missing one.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Identify unavailable tool types",
            "prompt": "Print whether the available set contains every required tool. Then print the required tools that are missing, as an alphabetically sorted list. On a third line, print whether the sets have no members in common.",
            "starter": (
                "required = {'wrench', 'ruler', 'tape'}\n"
                "available = {'tape', 'ruler', 'brush'}\n"
                "# Compare the two sets."
            ),
            "expected": (
                "False\n"
                "['wrench']\n"
                "False"
            ),
            "hint": "Check required.issubset(available). The order of operands matters when subtracting sets.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Compare two makerspace sessions",
            "prompt": "Each list contains check-in records, including repeats. Convert each session's records into a set. Print 'Unique guests' and the total attending one or both sessions. Then print 'Both' followed by the names attending both sessions, and 'One only' followed by the names attending exactly one. On each names line join the alphabetically sorted names with a single space and separate the label from the names with one space.",
            "starter": (
                "morning = ['Eli', 'Jo', 'Eli', 'Min']\n"
                "afternoon = ['Jo', 'Rae', 'Min', 'Rae']\n"
                "# Report shared and exclusive attendance."
            ),
            "expected": (
                "Unique guests 4\n"
                "Both Jo Min\n"
                "One only Eli Rae"
            ),
            "hint": "Use union for everyone, intersection for both sessions, and symmetric difference for exactly one.",
        },
    ],
    8: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Update the supply counts",
            "prompt": "Raise the folder count by the number delivered. Record 'clips' with the provided count. Print how many different items are stored, then print the folder and clip counts separated by a space. Finally print the tape count using a fallback of 0 without adding a 'tape' key.",
            "starter": (
                "stock = {'folders': 5, 'labels': 2}\n"
                "folders_delivered = 4\n"
                "clips_delivered = 6\n"
                "# Update stock and print the three lines."
            ),
            "expected": (
                "3\n"
                "9 6\n"
                "0"
            ),
            "hint": "Use bracket assignment for updates, len() for the number of keys, and get() for the tape lookup.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Archive a completed pickup",
            "prompt": "Make a copy of the pickups dictionary. Remove 'A2' from the copy and print its stored count. Then print the remaining key-value pairs of the copy as a list and the keys of the original as a list. Keep both lists in the dictionary's insertion order.",
            "starter": (
                "pickups = {'A1': 3, 'A2': 5, 'B1': 2}\n"
                "# Remove the completed pickup only from the copy."
            ),
            "expected": (
                "5\n"
                "[('A1', 3), ('B1', 2)]\n"
                "['A1', 'A2', 'B1']"
            ),
            "hint": "pop(key) returns the deleted value. Wrap items() and keys() in list() to see their entries.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Combine a museum shop tally",
            "prompt": "Start with a copy of the morning dictionary. Add the afternoon postcard count to the existing postcard count, then add the new pin count using a default of 0 for a previously missing item. Print 'Items' followed by the number of distinct products and 'Total units' followed by the sum of all counts. Print the product names in insertion order on the final line, separated by commas and single spaces.",
            "starter": (
                "morning = {'postcard': 5, 'sticker': 4}\n"
                "afternoon = {'postcard': 3, 'pin': 2}\n"
                "# Merge the tallies without treating a repeated item as a replacement."
            ),
            "expected": (
                "Items 3\n"
                "Total units 14\n"
                "postcard, sticker, pin"
            ),
            "hint": "Use get(key, 0) when adding a count. sum() can add a dictionary's values view.",
        },
    ],
    9: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Classify a beam length",
            "prompt": "Use if, elif, and else to print one word for the supplied length. Use 'short' below 40 cm, 'standard' from 40 to 60 cm inclusive, and 'long' above 60 cm. The supplied length is 60 cm.",
            "starter": (
                "length_cm = 60\n"
                "# Print the beam category."
            ),
            "expected": "standard",
            "hint": "After the below-40 check, the next comparison only needs to check the upper limit.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Approve a study-room reservation",
            "prompt": "Print 'confirmed' only if there is at least one seat left and the visitor is either a student or a staff member. Otherwise print 'waitlist'. Use a compound condition with parentheses around the visitor-role checks.",
            "starter": (
                "role = 'staff'\n"
                "seats_left = 1\n"
                "# Decide which message to print."
            ),
            "expected": "confirmed",
            "hint": "Join the two allowed roles with or, then connect that whole group to the seat check with and.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Quote a courier delivery",
            "prompt": "Calculate a delivery fee in whole dollars. Local deliveries have a base fee of 4 if the package is at most 2 kg and 7 otherwise. Regional deliveries always have a base fee of 9. Add 3 for express service. Print the destination type on the first line as 'Zone' followed by a space and the zone, then print the fee as 'Fee $' followed immediately by the amount.",
            "starter": (
                "zone = 'local'\n"
                "weight_kg = 2\n"
                "express = True\n"
                "# Choose the base fee, apply express pricing, and print the quote."
            ),
            "expected": (
                "Zone local\n"
                "Fee $7"
            ),
            "hint": "Use one conditional for the zone and a nested one for the local weight rule. Handle the express surcharge after choosing the base fee.",
        },
    ],
    10: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Count steps with a while loop",
            "prompt": "Use a while loop to build an increasing list of numbers from 3 through 9, stepping by 2 each time. Start from the given value and include the limit. Print the completed list, then print its sum on the second line.",
            "starter": (
                "step = 3\n"
                "limit = 9\n"
                "visited = []\n"
                "# Collect each value through the limit."
            ),
            "expected": (
                "[3, 5, 7, 9]\n"
                "24"
            ),
            "hint": "Append the current value before increasing it. Use <= so the loop includes the upper boundary.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Print seat codes with nested loops",
            "prompt": "For each row in the starter list, use an inner loop over seats 1 through 3. Skip seat 2 in every row. Print each remaining code with the row letter immediately followed by its seat number, keeping the given row order. Print one code per line.",
            "starter": (
                "rows = ['M', 'N']\n"
                "# Combine a row loop and a seat loop."
            ),
            "expected": (
                "M1\n"
                "M3\n"
                "N1\n"
                "N3"
            ),
            "hint": "range(1, 4) includes seat 3. In the inner loop, use continue when seat is 2.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Read a greenhouse sensor batch",
            "prompt": "Process the starter readings in order. Stop immediately at 'STOP' and ignore later readings. Skip zero readings without changing the count or total. Count and add every other reading before 'STOP'. Print 'Readings' followed by the count and 'Total' followed by the sum, with one space after each label.",
            "starter": (
                "readings = [6, 0, 4, 'STOP', 9]\n"
                "count = 0\n"
                "total = 0\n"
                "# Process the batch and print the two totals."
            ),
            "expected": (
                "Readings 2\n"
                "Total 10"
            ),
            "hint": "Test for 'STOP' with break before adding numbers, then use continue to skip zeros.",
        },
    ],
    11: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Return a quote with a default fee",
            "prompt": "Implement quote(price, quantity=1, delivery=2) so it returns price times quantity plus delivery. Keep the two print calls, which exercise a default quantity and delivery first and then pass keyword arguments. The function should return a number for each call.",
            "starter": (
                "def quote(price, quantity=1, delivery=2):\n"
                "    pass\n"
                "\n"
                "print(quote(6))\n"
                "print(quote(6, delivery=5, quantity=3))"
            ),
            "expected": (
                "8\n"
                "23"
            ),
            "hint": "Use return in the function. The two print calls are already handled by the caller.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Collect counts through flexible arguments",
            "prompt": "Implement report(*counts, **details). Return text containing details['label'], one space, and the sum of all the positional counts. If label is absent, use 'Total'. Leave the calls in place so the first uses a dictionary of keyword arguments and the second has no named arguments.",
            "starter": (
                "def report(*counts, **details):\n"
                "    pass\n"
                "\n"
                "options = {'label': 'Chairs'}\n"
                "print(report(2, 4, 3, **options))\n"
                "print(report(8, 1))"
            ),
            "expected": (
                "Chairs 9\n"
                "Total 9"
            ),
            "hint": "counts is a tuple, so sum(counts) adds its numbers. Get the optional label with details.get('label', 'Total').",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Calculate two print-shop invoices",
            "prompt": "Implement subtotal(items) to return the total of quantity times unit price for each pair. Implement invoice(items, discount=0) to call subtotal, subtract the fixed discount, and return a string in the form '$' followed by the amount with two decimal places. Keep the supplied calls to check both a full invoice and one with a named discount.",
            "starter": (
                "def subtotal(items):\n"
                "    pass\n"
                "\n"
                "def invoice(items, discount=0):\n"
                "    pass\n"
                "\n"
                "order = [(2, 3.50), (3, 1.25)]\n"
                "print(invoice(order))\n"
                "print(invoice(order, discount=2))"
            ),
            "expected": (
                "$10.75\n"
                "$8.75"
            ),
            "hint": "Unpack quantity and price during a loop over items. Format the amount using :.2f after applying the discount.",
        },
    ],
    12: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Import a conversion helper from a file",
            "prompt": "The runner supplies lab_distance.py with a function named meters(km) that converts kilometers to meters. From that module, import meters under the alias to_meters. Call the alias with 1.25 and print the returned value. Write only the calling script in the editor.",
            "starter": (
                "# lab_distance.py is supplied by the activity.\n"
                "kilometers = 1.25\n"
                "# Import the function with an alias and print the conversion."
            ),
            "expected": "1250.0",
            "hint": "Use from lab_distance import meters as to_meters. The import leaves out the .py suffix.",
            "files": {
                "lab_distance.py": "def meters(km):\n    return km * 1000\n",
            },
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Summarize readings with statistics",
            "prompt": "Import mean and median from the statistics module. Calculate both for the given list. Print the mean on the first line and the median on the second line, each with exactly one digit after the decimal point.",
            "starter": (
                "readings = [1, 2, 2, 11]\n"
                "# Import two functions and print their formatted results."
            ),
            "expected": (
                "4.0\n"
                "2.0"
            ),
            "hint": "Use from statistics import mean, median. An f-string with :.1f gives the same display for an int or a float.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Sample exhibit labels for quality checks",
            "prompt": "Import ascii_uppercase from string and Random from random. Use Random(12).sample() to choose the given number of distinct letters from ascii_uppercase without replacement. Print 'Sample size' followed by the number drawn, 'Unique' followed by the number of distinct letters in the sample, and 'Uppercase' followed by the Boolean result of checking whether all the sampled letters are uppercase. Put each label and value on a separate line, separated by one space.",
            "starter": (
                "sample_size = 5\n"
                "seed = 12\n"
                "# Sample labels and print three checks."
            ),
            "expected": (
                "Sample size 5\n"
                "Unique 5\n"
                "Uppercase True"
            ),
            "hint": "The sample comes back as a list. Compare len(sample) with len(set(sample)), and use ''.join(sample).isupper() to check case.",
        },
    ],
    13: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Flatten positive crate readings",
            "prompt": "Use one list comprehension to flatten the nested rows and keep only positive readings. Preserve the given row order and the order within each row. Print the resulting list.",
            "starter": (
                "rows = [[4, -1], [], [0, 7, 5], [-2, 3]]\n"
                "# Build and print a flat list of positive readings."
            ),
            "expected": "[4, 7, 5, 3]",
            "hint": "Write for row in rows before for value in row. Put if value > 0 after the two for clauses.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Rank repair jobs with a lambda",
            "prompt": "Each tuple gives a job label and its wait time in minutes. Use sorted() and a lambda key so the new list is ordered by wait time from shortest to longest. Print the sorted list and then the unchanged original list, one list per line.",
            "starter": (
                "jobs = [('wheel', 30), ('lamp', 12), ('lock', 20)]\n"
                "# Sort a separate list by each job's second field."
            ),
            "expected": (
                "[('lamp', 12), ('lock', 20), ('wheel', 30)]\n"
                "[('wheel', 30), ('lamp', 12), ('lock', 20)]"
            ),
            "hint": "The wait time is at index 1 of each tuple. Pass a lambda that returns that index's value.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Build a tea-stand promotion menu",
            "prompt": "Each row has a drink name, its original price in cents, and an in-stock flag. Use a list comprehension to keep only in-stock drinks and build a tuple containing the name and discounted price for each. Subtract discount_cents from each eligible price. Use sorted() with a lambda to order the new tuples by discounted price. Print the ordered list on one line.",
            "starter": (
                "menu = [('mint', 300, True), ('berry', 450, False), ('ginger', 250, True)]\n"
                "discount_cents = 50\n"
                "# Filter, transform, and sort the promotion menu."
            ),
            "expected": "[('ginger', 200), ('mint', 250)]",
            "hint": "Unpack name, price, and in_stock in the comprehension. Build a two-part tuple in the expression before the for clause.",
        },
    ],
    14: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Build reusable prefix functions",
            "prompt": "Implement make_labeler(prefix) to return a function that accepts one name and returns prefix followed immediately by that name. The returned function should capture its own prefix. Keep the two supplied calls so both prefixes are exercised.",
            "starter": (
                "def make_labeler(prefix):\n"
                "    pass\n"
                "\n"
                "staff = make_labeler('Staff-')\n"
                "guest = make_labeler('Guest-')\n"
                "print(staff('Ren'))\n"
                "print(guest('Ren'))"
            ),
            "expected": (
                "Staff-Ren\n"
                "Guest-Ren"
            ),
            "hint": "Define an inner function that uses both prefix and its name parameter. Return the inner function itself.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Write a configurable label decorator",
            "prompt": "Finish decorate_with(prefix) so applying it with @decorate_with('OPEN ') returns a callable that forwards all arguments to the original function and prepends the supplied prefix to that function's returned text. Use functools.wraps so the wrapper preserves the original function name. The starter calls it with a keyword argument and prints the function name as a second check.",
            "starter": (
                "from functools import wraps\n"
                "\n"
                "def decorate_with(prefix):\n"
                "    def decorate(function):\n"
                "        # Replace the pass with a wrapper, then return that wrapper.\n"
                "        pass\n"
                "    return decorate\n"
                "\n"
                "@decorate_with('OPEN ')\n"
                "def room(number):\n"
                "    return f'room {number}'\n"
                "\n"
                "print(room(number=4))\n"
                "print(room.__name__)"
            ),
            "expected": (
                "OPEN room 4\n"
                "room"
            ),
            "hint": "Place @wraps(function) above the inner wrapper. Give the wrapper *args and **kwargs, then pass both through to function().",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Audit accepted produce weights",
            "prompt": "Build a pipeline for a produce stand. Use filter() to keep gross weights above 4 kg. Use map() to subtract the 1 kg crate weight from each retained weight. Materialize the resulting iterator as a list and print that list. Then use functools.reduce() with an initial value of 0 to add the net weights and print 'Net kg' followed by one space and the total.",
            "starter": (
                "from functools import reduce\n"
                "\n"
                "gross_kg = [9, 3, 7, 4, 6]\n"
                "crate_kg = 1\n"
                "# Filter accepted loads, adjust each weight, and calculate the total."
            ),
            "expected": (
                "[8, 6, 5]\n"
                "Net kg 19"
            ),
            "hint": "After collecting the map() result into a list, use the list for both prints. The reducing function receives a total and the next weight.",
        },
    ],
    15: [
        {
            "id": "exercise-1",
            "kind": "python",
            "title": "Repair a sign script from parse to output",
            "prompt": "The starter has a SyntaxError, a misspelled variable name, and an invalid string index. Fix all three problems. The if statement must still check the length of the existing sign text, and the print call should use the last character of that same string. Leave the original sign text unchanged.",
            "starter": (
                "sign = 'DOCK'\n"
                "if len(sign) > 0\n"
                "    print(sing[4])"
            ),
            "expected": "K",
            "hint": "An if header ends with a colon. Fix the spelling and use a negative index to read the last character.",
        },
        {
            "id": "exercise-2",
            "kind": "python",
            "title": "Repair a math import and attribute access",
            "prompt": "A stock calculation needs math.sqrt(64). Fix the module name and the function attribute in the printed expression so the program prints the square root using the standard library. Keep the math module bound as math; the starter currently names a missing module and a nonexistent attribute.",
            "starter": (
                "import maths as math\n"
                "\n"
                "parcel_area = 64\n"
                "print(math.square_root(parcel_area))"
            ),
            "expected": "8.0",
            "hint": "Fix the import first. The attribute provided by the math module is sqrt.",
        },
        {
            "id": "project",
            "kind": "python",
            "title": "Review damaged meter readings",
            "prompt": "Use the supplied list of (label, value, count) records. For each record, try converting value to an int and dividing by count. On success print the label followed by the quotient with one digit after the decimal point. On failure print the label followed by the exact exception class name. Handle ValueError, TypeError, and ZeroDivisionError with one except clause. Continue processing after a bad reading, and use a single space between the label and result.",
            "starter": (
                "readings = [('A', '12', 3), ('B', 'offline', 3), ('C', None, 2), ('D', '6', 0), ('E', '8', 2)]\n"
                "# Process every record and diagnose the invalid ones."
            ),
            "expected": (
                "A 4.0\n"
                "B ValueError\n"
                "C TypeError\n"
                "D ZeroDivisionError\n"
                "E 4.0"
            ),
            "hint": "Put conversion and division inside the same try block. Catch a tuple of exception classes and read the caught object's type name.",
        },
    ],
}
