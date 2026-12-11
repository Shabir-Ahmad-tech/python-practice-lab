r"""Extra Learn pages and free resources for the second half of Intermediate Python."""

from dsl import extra, page
from resources import YOUTUBE, corey, cs50, docs, rp, w3

REGEX_HOUR = ('video', 'Patrick Loeber: Regular expressions in Python, full course (1 hour)', YOUTUBE + 'AEE9ecgLgdQ')
REGEX101 = ('article', 'regex101: test a pattern and see each part explained (choose the Python flavour)', 'https://regex101.com/')
REGEXONE = ('course', 'RegexOne: learn regular expressions with short interactive exercises', 'https://regexone.com/')

EXTRAS = {
    'Iterators and the iterator protocol': extra([
        page('Worked example: a for loop by hand', [
            'This `while` loop does exactly what a `for` loop does behind the scenes: get an iterator, call `next()` again and again, and stop at `StopIteration`.',
            'The `Shelf` class shows a handy shortcut. Its `__iter__` returns the iterator of a list it already has, so it needs no `__next__`, and every loop starts afresh.',
        ], '''
        snacks = ["apple", "nuts"]
        iterator = iter(snacks)
        while True:
            try:
                snack = next(iterator)
            except StopIteration:
                break
            print("eating", snack)

        class Shelf:
            def __init__(self, *books):
                self.books = list(books)

            def __iter__(self):
                return iter(self.books)

        shelf = Shelf("Dune", "Emma")
        print([book.upper() for book in shelf])
        print("Emma" in shelf, len(list(shelf)))
        '''),
        page('Common mistakes', [
            '**Calling `next()` on a list.** A list is iterable, but it is not an iterator. Call `iter()` on it first.',
            '**Using an iterator twice.** Once it is finished, it stays empty. Go back to the original list, or make a new iterator.',
        ], '''
        numbers = [1, 2, 3]
        try:
            next(numbers)
        except TypeError as error:
            print("TypeError:", error)

        iterator = iter(numbers)
        print(next(iterator))
        print(list(iterator))
        print(list(iterator))
        print(list(numbers))
        '''),
    ], [
        corey('jTYiNjvnHZY', 'Iterators and iterables, what they are and how they work'),
        docs('tutorial/classes.html#iterators', 'iterators'),
        docs('library/stdtypes.html#iterator-types', 'iterator types'),
        rp('python-iterators-iterables', 'Iterators and iterables in Python'),
        w3('python_iterators', 'Python iterators'),
    ], search='python iterator protocol iter next'),

    'Generators and yield': extra([
        page('Worked example: a savings plan', [
            '`savings` yields the balance at the end of each year. It never ends on its own: the caller decides when to stop.',
            'Follow the pauses. The loop asks for a value, `savings` runs until `yield`, and the loop checks the goal. When `break` runs, the generator is simply left paused and thrown away.',
            '`yield from` hands over every value of another iterable, which saves you an inner loop.',
        ], '''
        def savings(balance, yearly, rate):
            while True:
                balance = round((balance + yearly) * (1 + rate), 2)
                yield balance

        for year, balance in enumerate(savings(0, 1000, 0.05), start=1):
            print(f"year {year}: {balance:.2f}")
            if balance >= 4000:
                break

        def all_pages(chapters):
            for chapter in chapters:
                yield from chapter

        print(list(all_pages([[1, 2], [3], [4, 5]])))
        '''),
        page('Common mistakes', [
            '**Expecting the body to run when you call the function.** Nothing happens until you loop over the generator or call `next()`.',
            '**Using `return` instead of `yield`** inside the loop ends the function at the first value.',
            '**Turning an endless generator into a list** never finishes. Take a limited number of values instead.',
        ], '''
        def greet():
            print("hello")
            yield

        greet()
        print("the line above printed nothing")

        def first_only(items):
            for item in items:
                return item

        def every(items):
            for item in items:
                yield item

        print(first_only([1, 2, 3]), list(every([1, 2, 3])))
        '''),
    ], [
        corey('bD05uGo_sVI', 'Generators, how to use them and the benefits you receive'),
        docs('tutorial/classes.html#generators', 'generators'),
        docs('howto/functional.html#generators', 'functional programming guide: generators'),
        rp('introduction-to-python-generators', 'How to use generators and yield in Python'),
        w3('python_generators', 'Python generators'),
    ], search='python generators yield explained'),

    'Lazy pipelines and itertools': extra([
        page('Worked example: following one item through', [
            'Each step prints when it handles an item, so you can watch the order. Item 1 goes through `read` and `double` before item 2 is even read.',
            'Only two items are asked for, so the third is never read. With a huge file, that saves a lot of time and memory.',
        ], '''
        from itertools import islice

        def read(items):
            for item in items:
                print("read", item)
                yield item

        def double(items):
            for item in items:
                print("double", item)
                yield item * 2

        pipeline = double(read([1, 2, 3]))
        print(list(islice(pipeline, 2)))
        '''),
        page('Common mistakes', [
            '**Using `groupby` on unsorted data** gives the same group more than once. Sort by the same key first.',
            '**Checking a generator’s length or indexing it** fails. Count with `sum(1 for _ in items)`, or turn it into a list if it is small enough.',
        ], '''
        from itertools import groupby

        print([key for key, _ in groupby("aabba")])
        print([key for key, _ in groupby(sorted("aabba"))])

        evens = (n for n in range(10) if n % 2 == 0)
        try:
            len(evens)
        except TypeError as error:
            print("TypeError:", error)
        print(sum(1 for _ in evens))
        '''),
    ], [
        corey('Qu3dThVy6KQ', 'Itertools module, iterator functions for efficient looping'),
        docs('library/itertools.html', 'itertools'),
        docs('library/itertools.html#itertools-recipes', 'itertools recipes'),
        docs('tutorial/classes.html#generator-expressions', 'generator expressions'),
        rp('python-itertools', 'Python itertools by example'),
    ], search='python itertools generator pipeline tutorial'),

    'Context managers': extra([
        page('Worked example: the same tool written twice', [
            '`Recorder` collects messages and always adds a closing line, even after an error. First it is written as a class, then with `@contextmanager`.',
            'Match up the parts: `__enter__` is the code before `yield`, the value it returns is the value yielded, and `__exit__` is the `finally` block.',
        ], '''
        from contextlib import contextmanager

        class Recorder:
            def __enter__(self):
                self.messages = ["begin"]
                return self.messages

            def __exit__(self, exc_type, exc, tb):
                self.messages.append("failed" if exc_type else "end")

        @contextmanager
        def recorder():
            messages = ["begin"]
            try:
                yield messages
            finally:
                messages.append("end")

        with Recorder() as log:
            log.append("working")
        print(log)

        with recorder() as log:
            log.append("working")
        print(log)

        try:
            with Recorder() as log:
                raise ValueError("stop")
        except ValueError:
            print(log)
        '''),
        page('Common mistakes', [
            '**Leaving out `try`/`finally` around the `yield`.** If the block fails, the clean-up is skipped. The first example below never prints "cleaned up".',
            '**Hiding errors by accident.** To ignore one particular error on purpose, `contextlib.suppress` says so clearly.',
        ], '''
        from contextlib import contextmanager, suppress

        @contextmanager
        def careless():
            yield
            print("cleaned up (careless)")

        @contextmanager
        def careful():
            try:
                yield
            finally:
                print("cleaned up (careful)")

        for manager in (careless, careful):
            try:
                with manager():
                    raise ValueError
            except ValueError:
                print("error in", manager.__name__)

        with suppress(KeyError):
            {}["missing"]
        print("still running")
        '''),
    ], [
        corey('-aKFBoZpiqA', 'Context managers, efficiently managing resources'),
        docs('library/contextlib.html#contextlib.contextmanager', 'contextlib.contextmanager'),
        docs('reference/datamodel.html#context-managers', 'with statement context managers'),
        rp('python-with-statement', 'Context managers and Python’s with statement'),
        w3('ref_keyword_with', 'the with keyword'),
    ], search='python context managers with statement'),

    'Regular expressions': extra([
        page('Worked example: building a pattern step by step', [
            'Do not write a whole pattern at once. Start with something small that matches, look at the result, and add one piece at a time.',
            r'Here the goal is a phone number such as `555-0100`, sometimes with an area code. `\b` means "edge of a word": it stops the pattern from matching in the middle of a longer number.',
            '`(?:...)?` groups the area code so that `?` can make all of it optional. The `?:` keeps `findall` returning whole matches.',
        ], r'''
        import re

        text = "Call 555-0100 or 212-555-0199, not 99955-01000."
        attempts = [
            r"\d+",
            r"\d{3}-\d{4}",
            r"\b\d{3}-\d{4}\b",
            r"\b(?:\d{3}-)?\d{3}-\d{4}\b",
        ]
        for pattern in attempts:
            print(re.findall(pattern, text))
        '''),
        page('Common mistakes', [
            r'**Forgetting that `.` matches any character.** For a real dot, write `\.`.',
            '**Greedy matching.** `.*` takes as much as it can. Add `?` to take as little as possible.',
            '**Calling `.group()` without checking.** When nothing matches you have `None`, and that is an `AttributeError`.',
        ], r'''
        import re

        print(re.findall(r"3.5", "3.5 345"), re.findall(r"3\.5", "3.5 345"))

        html = "<b>one</b> <b>two</b>"
        print(re.findall(r"<b>.*</b>", html))
        print(re.findall(r"<b>.*?</b>", html))

        match = re.search(r"\d+", "no digits here")
        print(match.group() if match else "no match")
        '''),
    ], [
        corey('K8L6KVGG-7o', 're module, how to write and match regular expressions'),
        REGEX_HOUR,
        docs('howto/regex.html', 'regular expression guide'),
        docs('library/re.html#regular-expression-syntax', 'regular expression syntax'),
        rp('regex-python', 'Regular expressions: regexes in Python (part 1)'),
        REGEXONE,
        REGEX101,
        cs50(7),
    ], search='python regular expressions tutorial'),

    'Groups and substitution': extra([
        page('Worked example: cleaning a contact list', [
            '`re.finditer` gives one match object per match, so you can use the named groups of each.',
            'The replacement in `re.sub` is a function here. It receives each match and returns the new text, which lets you use any Python you like.',
            'With `re.VERBOSE`, spaces in the pattern are ignored and you can add comments. Long patterns become much easier to read.',
        ], r'''
        import re

        contacts = "ada lovelace <ada@example.com>; alan turing <alan@example.org>"
        person = re.compile(r"""
            (?P<first>\w+) \s (?P<last>\w+)     # two names
            \s <(?P<email>[^>]+)>               # everything between the < and >
        """, re.VERBOSE)

        for match in person.finditer(contacts):
            print(match["last"].title(), "|", match["email"])

        def initials(match):
            return f"{match['first'][0]}.{match['last'][0]}.".upper()

        print(person.sub(initials, contacts))
        '''),
        page('Common mistakes', [
            '**`findall` changes what it returns when the pattern has groups**: you get only the groups, not the whole match. Use `(?:...)` for brackets that should not capture.',
            r'**Forgetting the `r` in front of the replacement.** `"\1"` without it is a strange control character, not group 1.',
        ], r'''
        import re

        text = "cat-01 dog-22"
        print(re.findall(r"(cat|dog)-\d+", text))
        print(re.findall(r"(?:cat|dog)-\d+", text))

        print(repr(re.sub(r"(\w+)-(\d+)", "\1", "cat-01")))
        print(repr(re.sub(r"(\w+)-(\d+)", r"\1", "cat-01")))
        '''),
    ], [
        corey('K8L6KVGG-7o', 're module, how to write and match regular expressions'),
        docs('howto/regex.html#grouping', 'regular expression guide: grouping'),
        docs('library/re.html#re.sub', 're.sub'),
        rp('regex-python-part-2', 'Regular expressions: regexes in Python (part 2)'),
        rp('replace-string-python', 'How to replace a string in Python'),
        w3('python_regex', 'Python RegEx'),
        REGEX101,
    ], search='python regex groups re.sub tutorial'),

    'Parsing structured text': extra([
        page('Worked example: a recipe file', [
            'The file has sections in square brackets with `item: amount` lines below them. The program remembers the current section while it reads.',
            'Every line takes exactly one path: skip it, start a section, store an item, or report a problem. Listing those cases before you start coding makes parsers much easier to write.',
        ], '''
        RECIPE = """[dough]
        flour: 500 g
        water: 300 ml

        [topping]
        tomato: 2
        just some cheese"""

        sections, problems = {}, []
        current = None
        for number, line in enumerate(RECIPE.splitlines(), start=1):
            line = line.strip()
            if not line:
                continue
            if line.startswith("[") and line.endswith("]"):
                current = line[1:-1]
                sections[current] = {}
            elif ":" in line:
                item, _, amount = line.partition(":")
                sections[current][item] = amount.strip()
            else:
                problems.append(f"line {number}: {line!r}")

        print(sections)
        print(problems)
        '''),
        page('Common mistakes', [
            '**Forgetting that everything you read is text.** `"10" < "9"` is true, because text is compared character by character. Convert to `int` or `float` first.',
            '**`split(" ")` and `split()` are different.** Without an argument, any run of whitespace counts as one separator and there are no empty strings.',
            '**Limit the number of splits** when the last field may contain the separator.',
        ], '''
        print("10" < "9", int("10") < int("9"))
        print("a  b ".split(" "))
        print("a  b ".split())
        print("09:15 ERROR disk is full".split(" ", 2))
        '''),
    ], [
        corey('K8L6KVGG-7o', 're module, how to write and match regular expressions'),
        docs('library/stdtypes.html#str.partition', 'str.partition()'),
        docs('library/re.html#writing-a-tokenizer', 'writing a tokenizer with re'),
        rp('python-string-split-concatenate-join', 'Splitting, concatenating, and joining strings in Python'),
        w3('ref_string_partition', 'partition()'),
        cs50(7),
    ], search='python parse text file log into dictionary'),

    'Unicode and bytes': extra([
        page('Worked example: how many bytes does a character need?', [
            'UTF-8 uses one byte for plain English letters and up to four for emoji. That is why a limit in bytes and a limit in characters are different things.',
            '`unicodedata.name` tells you what a character is officially called, which helps when you meet a strange one in your data.',
        ], '''
        import unicodedata

        for ch in "Aé€👋":
            data = ch.encode("utf-8")
            print(ch, ord(ch), len(data), list(data), unicodedata.name(ch))

        header = bytes([80, 75, 3, 4])
        print(header, header.startswith(b"PK"))
        '''),
        page('Common mistakes', [
            '**Mixing `str` and `bytes`.** They never compare equal and cannot be joined. Decode first.',
            '**Assuming that text which looks the same is equal.** `é` can be one character, or an `e` followed by an accent. Normalize both before you compare.',
            '**Ignoring decoding errors.** `errors="replace"` avoids the crash but loses data. It is better to find out the real encoding.',
        ], r'''
        import unicodedata

        try:
            "id: " + b"42"
        except TypeError as error:
            print("TypeError:", error)
        print("id: " + b"42".decode("utf-8"))

        one, two = "é", "é"
        print(one, two, one == two, len(one), len(two))
        print(unicodedata.normalize("NFC", two) == one)

        data = "café".encode("latin-1")
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as error:
            print("UnicodeDecodeError at byte", error.start)
        print(data.decode("utf-8", errors="replace"), data.decode("latin-1"))
        '''),
    ], [
        ('video', 'Next Day Video: Pragmatic Unicode, or, How do I stop the pain? (conference talk)', YOUTUBE + 'sgHbC6udIqc'),
        docs('howto/unicode.html', 'Unicode guide'),
        docs('library/unicodedata.html', 'unicodedata'),
        rp('python-encodings-guide', 'Unicode and character encodings in Python: a painless guide'),
        w3('ref_string_encode', 'encode()'),
    ], search='python unicode utf-8 encode decode bytes'),
}
