r"""Computer Science & Backend Foundations, part 6: Linux, Git, and data formats.

There is no shell and no Git in the browser, so learners build small working versions of both.
The Git lesson uses the real object format: the hashes are the same as those of Git itself."""

from dsl import chapter, choice, code, extra, fix, lesson, page, predict, step
from extras_professional import video
from resources import docs, fcc, mosh, rp

LOG = '''
FILES = {
    "access.log": """10.0.0.1 GET /home 200
10.0.0.2 GET /shop 200
10.0.0.1 POST /login 401
10.0.0.3 GET /shop 500
10.0.0.1 POST /login 401
10.0.0.2 GET /shop 200
10.0.0.1 POST /login 200""",
    "names.txt": "lin\\nada\\nsam\\nada",
}
'''

GIT_START = '''
import hashlib

class Repository:
    """Commits are saved under their hash. A branch is just a name for one commit."""

    def __init__(self):
        self.commits = {}
        self.branches = {"main": None}
        self.current = "main"
'''

TOOLS = chapter(
    'Linux, Git, and data formats',
    'The daily tools of a backend developer, and what happens inside them.',
    [
        lesson(
            'The Linux command line',
            ['Use the commands you need on a server', 'Connect programs with pipes', 'Find answers in a log file'],
            [
                'Most servers run **Linux** and have no screen and no mouse. You connect with `ssh user@server` and type commands into a **shell**, usually Bash.',
                'Moving around: `pwd` (where am I?), `ls -la` (what is here?), `cd folder`. Files: `cat`, `less`, `cp`, `mv`, `rm`, `mkdir -p`. Help: `man ls` or `ls --help`. There is no recycle bin: `rm` is final.',
                'The great idea of Unix: many small programs that each do one thing well, joined with **pipes**. In `grep 500 access.log | wc -l`, the first finds the lines with 500, and the second counts them.',
                'Useful parts: `grep` (find lines), `sort`, `uniq -c` (count equal *neighbours*, so sort first), `head`, `tail -f` (watch a file grow), `cut` and `awk` (columns), `find`, and `xargs`.',
                '`>` writes the output into a file and **overwrites** it, `>>` adds to the end, and `2>` is for errors. `a && b` runs `b` only if `a` succeeded.',
                'The example shows what such a pipe does, step by step, in Python. On your own computer, you can practise in a Mac or Linux terminal, or with WSL on Windows.',
            ],
            LOG + '''
from itertools import groupby

# grep 401 access.log | cut -d' ' -f1 | sort | uniq -c
lines = FILES["access.log"].splitlines()
lines = [line for line in lines if "401" in line]                 # grep 401
print(lines)
lines = [line.split(" ")[0] for line in lines]                    # cut -d' ' -f1
lines = sorted(lines)                                             # sort
lines = [f"{len(list(group))} {key}" for key, group in groupby(lines)]    # uniq -c
print(lines)
''',
            [
                code('Build your own shell', [
                    step('Write `run(line)`, which splits a command line at `|` and runs the parts one after another. Each one receives the list of lines from the one before. Start with `cat FILE`, which reads from `FILES`, and `wc -l`, which returns the number of lines as text.',
                         ("call('run', 'cat names.txt') == ['lin', 'ada', 'sam', 'ada'] and call('run', 'cat names.txt | wc -l') == ['4']", 'for part in line.split("|"): name, *args = shlex.split(part), and then match name.')),
                    step('Add `grep TEXT`, and `grep -v TEXT`, which keeps the lines that do *not* contain the text. Text in quotes may contain spaces.',
                         ("call('run', 'cat names.txt | grep a') == ['ada', 'sam', 'ada'] and call('run', 'cat names.txt | grep -v a') == ['lin']", 'if args[0] == "-v": …'),
                         ("call('run', 'cat access.log | grep \"GET /shop\" | wc -l') == ['3']", 'shlex.split understands the quotes.')),
                    step('Add `sort`, `sort -r` (the other way round), `head -n N`, and `cut -d\' \' -fN`, which keeps column N (counted from 1).',
                         ("call('run', 'cat names.txt | sort -r | head -n 2') == ['sam', 'lin'] and call('run', \"cat access.log | head -n 1 | cut -d' ' -f3\") == ['/home']", 'After shlex.split, the arguments of cut are ["-d ", "-f3"].')),
                    step('Add `uniq`, which removes equal *neighbours*, and `uniq -c`, which puts their number in front, as in `2 ada`.',
                         ("call('run', 'cat names.txt | uniq') == ['lin', 'ada', 'sam', 'ada'] and call('run', 'cat names.txt | sort | uniq -c') == ['2 ada', '1 lin', '1 sam']", 'itertools.groupby(lines) also looks only at neighbours.')),
                    step('An unknown command raises `ValueError("NAME: command not found")`. Then run the starter.',
                         ("lines == ['3 10.0.0.1', 'fly: command not found']", 'The last case of match is case _.')),
                ], LOG + '''
import shlex
from itertools import groupby

# Write run(line) here


# Which address has sent the most POST requests?
print(*run("cat access.log | grep POST | cut -d' ' -f1 | sort | uniq -c | sort -r | head -n 1"))
try:
    run("cat names.txt | fly")
except ValueError as error:
    print(error)
''', LOG + '''
import shlex
from itertools import groupby

def run(line):
    lines = []
    for part in line.split("|"):
        name, *args = shlex.split(part)
        match name:
            case "cat":
                lines = FILES[args[0]].splitlines()
            case "wc":
                lines = [str(len(lines))]
            case "grep" if args[0] == "-v":
                lines = [line for line in lines if args[1] not in line]
            case "grep":
                lines = [line for line in lines if args[0] in line]
            case "sort":
                lines = sorted(lines, reverse="-r" in args)
            case "head":
                lines = lines[:int(args[1])]
            case "cut":
                lines = [line.split(args[0][2:])[int(args[1][2:]) - 1] for line in lines]
            case "uniq":
                groups = [(key, len(list(group))) for key, group in groupby(lines)]
                lines = [f"{count} {key}" if "-c" in args else key for key, count in groups]
            case _:
                raise ValueError(f"{name}: command not found")
    return lines


# Which address has sent the most POST requests?
print(*run("cat access.log | grep POST | cut -d' ' -f1 | sort | uniq -c | sort -r | head -n 1"))
try:
    run("cat names.txt | fly")
except ValueError as error:
    print(error)
''', hint='Use one match statement with a case for each command. Add one command at a time, and try it.'),
                choice('What does python app.py > log.txt do if log.txt already exists?', 'It replaces the content of log.txt',
                       ['It adds to the end of log.txt', 'It shows an error', 'It runs log.txt'], 'Use >> to add to the end.'),
                choice('Why does sort usually stand in front of uniq?', 'uniq compares only lines that are next to each other',
                       ['uniq works only with numbers', 'sort removes the empty lines', 'It is just a habit'], 'Sorting brings equal lines together.'),
                choice('A server has run out of disk space. Which command shows which folders are large?', 'du -sh *',
                       ['ps aux', 'cat *', 'chmod 777 *'], 'du means disk usage, and df -h shows how full each disk is.'),
            ], minutes=28),
        lesson(
            'How Git works',
            ['Understand commits, branches, and merging', 'Know what happens inside .git', 'Resolve a conflict calmly'],
            [
                '**Git** remembers every version of your project. A **commit** is a snapshot of all files, with a message, an author, and a link to its **parent**, the commit before it. So the history is a linked list.',
                'Git saves everything under its **hash**. The same content always has the same hash, so it is stored only once, and nothing can be changed without being noticed.',
                'A **branch** is just a movable name for one commit. Creating one costs nothing, so make one for every task. `HEAD` says where you are now.',
                'Everyday work: `git switch -c my-task`, change files, `git add -p` (choose what to include), `git commit -m "Explain why"`, `git push`, and then open a **pull request**, so that others can review it.',
                '**Merging** brings two branches together. Git looks for the last common commit (the **base**) and compares. If only one side changed a line, that change wins. If *both* changed the same line in different ways, there is a **conflict**, and you must decide.',
            ],
            '''
            import hashlib

            def git_hash(kind, data):
                """Exactly what Git does: a small header, and then the content."""
                return hashlib.sha1(f"{kind} {len(data)}".encode() + b"\\0" + data).hexdigest()

            print(git_hash("blob", b"hello\\n"))
            print("the same as: echo hello | git hash-object --stdin")

            commits, branches = {}, {"main": None}

            def commit(branch, message):
                parent = branches[branch]
                text = f"parent {parent}\\n\\n{message}"
                key = git_hash("commit", text.encode())[:7]
                commits[key] = (parent, message)
                branches[branch] = key

            commit("main", "Start the project")
            commit("main", "Add a login page")
            branches["fix"] = branches["main"]               # a new branch is only a new name
            commit("fix", "Correct a typing error")

            for name, key in branches.items():
                history = []
                while key:
                    parent, message = commits[key]
                    history.append(message)
                    key = parent
                print(f"{name}: {history}")
            ''',
            [
                code('A tiny Git', [
                    step('Write `commit(files, message)`. Save `{"parent": …, "message": …, "files": …}` with a **copy** of the files in `self.commits`, under its hash. Move the current branch to the new commit, and return the hash.',
                         ("(lambda r: (lambda a, b: r.commits[b]['parent'] == a and r.commits[a]['parent'] is None and r.branches['main'] == b)(r.commit({'a': '1'}, 'one'), r.commit({'a': '2'}, 'two')))(call('Repository'))", 'data = {"parent": self.branches[self.current], "message": message, "files": dict(files)}, and key = hashlib.sha1(repr(data).encode()).hexdigest()'),
                         ("(lambda r, f: (r.commit(f, 'm'), f.update(a='9'), r.commits[r.branches['main']]['files'])[2])(call('Repository'), {'a': '1'}) == {'a': '1'}", 'A commit must never change, so copy the files.')),
                    step('Write `switch(name, create=False)`, which changes the current branch. With `create=True`, the new branch starts at the current commit. An unknown name raises `ValueError`.',
                         ("(lambda r: (r.commit({}, 'one'), r.switch('x', create=True), r.branches['x'] == r.branches['main'], r.current)[2:])(call('Repository')) == (True, 'x')", 'if create: self.branches[name] = self.branches[self.current]'),
                         ("has(r'raise\\s+ValueError')", 'if name not in self.branches: raise ValueError(f"no branch {name}")')),
                    step('Write `log()`, which returns the messages of the current branch, newest first.',
                         ("lines[:2] == [\"fix: ['Fix typo', 'Add shop', 'Start']\", \"main: ['Add news', 'Add shop', 'Start']\"]", 'Follow the parents until there is none.')),
                    step('Write `base(a, b)`, which returns the message of the last commit that the branches `a` and `b` have in common, or `None`.',
                         ("lines[2] == 'base: Add shop'", 'Collect all the commits of a in a set. Then walk back from b until you find one of them.')),
                ], GIT_START + '''
    # Write commit, switch, log, and base here


repo = Repository()
repo.commit({"index.html": "Hi"}, "Start")
repo.commit({"index.html": "Hi", "shop.html": "Shpo"}, "Add shop")
repo.switch("fix", create=True)
repo.commit({"index.html": "Hi", "shop.html": "Shop"}, "Fix typo")
print("fix:", repo.log())
repo.switch("main")
repo.commit({"index.html": "Hi", "shop.html": "Shpo", "news.html": "New!"}, "Add news")
print("main:", repo.log())
print("base:", repo.base("main", "fix"))
''', GIT_START + '''
    def commit(self, files, message):
        data = {"parent": self.branches[self.current], "message": message, "files": dict(files)}
        key = hashlib.sha1(repr(data).encode()).hexdigest()
        self.commits[key] = data
        self.branches[self.current] = key
        return key

    def switch(self, name, create=False):
        if create:
            self.branches[name] = self.branches[self.current]
        if name not in self.branches:
            raise ValueError(f"no branch {name}")
        self.current = name

    def history(self, branch):
        key = self.branches[branch]
        while key:
            yield key
            key = self.commits[key]["parent"]

    def log(self):
        return [self.commits[key]["message"] for key in self.history(self.current)]

    def base(self, a, b):
        known = set(self.history(a))
        for key in self.history(b):
            if key in known:
                return self.commits[key]["message"]
        return None


repo = Repository()
repo.commit({"index.html": "Hi"}, "Start")
repo.commit({"index.html": "Hi", "shop.html": "Shpo"}, "Add shop")
repo.switch("fix", create=True)
repo.commit({"index.html": "Hi", "shop.html": "Shop"}, "Fix typo")
print("fix:", repo.log())
repo.switch("main")
repo.commit({"index.html": "Hi", "shop.html": "Shpo", "news.html": "New!"}, "Add news")
print("main:", repo.log())
print("base:", repo.base("main", "fix"))
''', hint='A helper history(branch) that yields one commit after the other makes both log and base very short.'),
                code('Merge like Git', [
                    step('Write `merge(base, ours, theirs)`. Each of the three is a dictionary from file names to contents. Return `(files, conflicts)`. If only one side has changed a file, take that version.',
                         ("call('merge', {'a': '1', 'b': '1'}, {'a': '2', 'b': '1'}, {'a': '1', 'b': '3'}) == ({'a': '2', 'b': '3'}, [])", 'For every name: b, o, t = base.get(name), ours.get(name), theirs.get(name). If o == b, take t. If t == b, take o.')),
                    step('New and deleted files must work too. A missing file is `None` with `get`, so the same rules apply.',
                         ("call('merge', {'a': '1'}, {'a': '1', 'n': 'new'}, {}) == ({'n': 'new'}, [])", 'Go through the names of all three dictionaries, and leave out files whose result is None.')),
                    step('If both sides made the *same* change, there is no conflict. If they made different ones, add the name to `conflicts`, in alphabetical order, and keep our version.',
                         ("call('merge', {'a': '1'}, {'a': '2'}, {'a': '2'}) == ({'a': '2'}, [])", 'Check o == t first.'),
                         ("lines == [\"{'app.py': 'v2', 'new.py': 'hello', 'readme': 'ours'}\", \"conflicts: ['readme']\"]", 'Go through the names in sorted order.')),
                ], '''
                # Write merge(base, ours, theirs) here


                base = {"app.py": "v1", "readme": "old", "unused.py": "x"}
                ours = {"app.py": "v2", "readme": "ours", "unused.py": "x"}
                theirs = {"app.py": "v1", "readme": "theirs", "new.py": "hello"}
                files, conflicts = merge(base, ours, theirs)
                print(files)
                print("conflicts:", conflicts)
                ''', '''
                def merge(base, ours, theirs):
                    files, conflicts = {}, []
                    for name in sorted({*base, *ours, *theirs}):
                        b, o, t = base.get(name), ours.get(name), theirs.get(name)
                        if o == t or t == b:
                            result = o
                        elif o == b:
                            result = t
                        else:
                            result = o
                            conflicts.append(name)
                        if result is not None:
                            files[name] = result
                    return files, conflicts


                base = {"app.py": "v1", "readme": "old", "unused.py": "x"}
                ours = {"app.py": "v2", "readme": "ours", "unused.py": "x"}
                theirs = {"app.py": "v1", "readme": "theirs", "new.py": "hello"}
                files, conflicts = merge(base, ours, theirs)
                print(files)
                print("conflicts:", conflicts)
                '''),
                choice('What is a branch in Git?', 'A name that points to a commit',
                       ['A copy of all files', 'A folder on the server', 'A second repository'], 'That is why creating a branch takes no time and no space.'),
                choice('You committed a password and pushed it. What must you do first?', 'Make the password invalid, and create a new one',
                       ['Delete the file in a new commit', 'Rename the branch', 'Nothing, if the repository is small'], 'The old commit still contains it, and others may already have a copy. Cleaning the history comes second.'),
            ], minutes=32),
        lesson(
            'Data formats and time',
            ['Know the traps of JSON', 'Understand compact binary formats', 'Store dates and times correctly'],
            [
                'Programs exchange data as **bytes**. Turning objects into bytes is called **serialization**, and both sides must agree on the format.',
                '**JSON** is readable and works everywhere. But it knows only text, numbers, `true`, `false`, `null`, lists, and objects. There are no dates, no bytes, and keys are always text. Large whole numbers (above 2⁵³) lose digits in JavaScript, so send long IDs as text.',
                '**Binary formats**, such as Protocol Buffers and MessagePack, are smaller and faster, but you cannot read them with your eyes. They often use **varints**: small numbers take one byte, and larger ones take more. Each byte carries 7 bits of the number, and the 8th bit says "there is more".',
                'Formats change. Old programs will receive new data, and new programs will read old data. So: **add** fields, give them default values, **ignore** fields you do not know, and never give an old name a new meaning.',
                'For **time**, one rule avoids most trouble: store and send moments in **UTC**, as `2026-05-01T12:00:00+00:00` or as seconds since 1970 (a **Unix timestamp**), and change them to local time only when you show them.',
            ],
            '''
            import json
            from datetime import datetime, timedelta, timezone

            data = {1: "one", "pair": (1, 2), "nothing": None}
            print(data, "->", json.loads(json.dumps(data)))

            number = 2 ** 53 + 1
            print(number, "in JavaScript becomes", int(float(number)))

            print("JSON:  ", len(json.dumps({"id": 300, "ok": True})), "bytes")
            print("binary:", len(bytes([0x08, 0xAC, 0x02, 0x10, 0x01])), "bytes")

            oslo, new_york = timezone(timedelta(hours=2)), timezone(timedelta(hours=-4))
            meeting = datetime(2026, 5, 1, 18, 0, tzinfo=oslo)
            print(meeting.astimezone(timezone.utc).isoformat())
            print(int(meeting.timestamp()))
            print("in New York:", meeting.astimezone(new_york).strftime("%H:%M"))
            ''',
            [
                code('Numbers in few bytes', [
                    step('Write `encode(number)` for a number of 0 or more. Take the lowest 7 bits (`number & 127`) as a byte, and continue with `number >> 7`. Every byte except the last one also gets the 8th bit (`| 128`).',
                         ("call('encode', 1) == b'\\x01' and call('encode', 127) == b'\\x7f' and call('encode', 0) == b'\\x00'", 'while number > 127: … and after the loop, append the rest.'),
                         ("call('encode', 300) == b'\\xac\\x02' and call('encode', 2 ** 21) == b'\\x80\\x80\\x80\\x01'", '300 is 2 * 128 + 44. The first byte is 44 | 128 = 172 (0xac), and the second is 2.')),
                    step('Write `decode(data)`, which returns the list of **all** numbers in `data`.',
                         ("call('decode', b'\\x01\\xac\\x02\\x00') == [1, 300, 0] and call('decode', b'') == []", 'number |= (byte & 127) << shift, and shift += 7. If byte < 128, the number is complete.'),
                         ("call('decode', b''.join(call('encode', n) for n in range(0, 100000, 777))) == list(range(0, 100000, 777))", 'Start again with number = shift = 0 after each complete number.')),
                    step('If the data stops in the middle of a number, raise `ValueError("data is cut off")`.',
                         ("lines == [\"b'\\\\x05\\\\xac\\\\x02' [5, 300]\", 'data is cut off']", 'At the end, shift must be 0.')),
                ], '''
                # Write encode(number) and decode(data) here


                data = encode(5) + encode(300)
                print(data, decode(data))
                try:
                    decode(data[:2])
                except ValueError as error:
                    print(error)
                ''', '''
                def encode(number):
                    data = bytearray()
                    while number > 127:
                        data.append(number & 127 | 128)
                        number >>= 7
                    data.append(number)
                    return bytes(data)

                def decode(data):
                    numbers, number, shift = [], 0, 0
                    for byte in data:
                        number |= (byte & 127) << shift
                        shift += 7
                        if byte < 128:
                            numbers.append(number)
                            number = shift = 0
                    if shift:
                        raise ValueError("data is cut off")
                    return numbers


                data = encode(5) + encode(300)
                print(data, decode(data))
                try:
                    decode(data[:2])
                except ValueError as error:
                    print(error)
                '''),
                code('Read old and new messages', [
                    step('A service receives events from programs of different ages. Write `read_event(raw)`, which turns JSON into a dictionary with exactly the keys `name`, `user_id` (text), and `time` (a Unix timestamp as an `int`). Start with version 2: `{"v": 2, "name": …, "user_id": "7", "time": "2026-05-01T12:00:00+00:00"}`.',
                         ("call('read_event', '{\"v\": 2, \"name\": \"login\", \"user_id\": \"7\", \"time\": \"1970-01-02T00:00:00+00:00\"}') == {'name': 'login', 'user_id': '7', 'time': 86400}", 'int(datetime.fromisoformat(data["time"]).timestamp())')),
                    step('Ignore any extra fields that a newer program may send.',
                         ("call('read_event', '{\"v\": 3, \"name\": \"a\", \"user_id\": \"1\", \"time\": \"1970-01-01T02:00:00+02:00\", \"color\": \"red\"}') == {'name': 'a', 'user_id': '1', 'time': 0}", 'Pick only the fields you know, and do not return the whole dictionary.')),
                    step('Version 1 has no `v`, uses a number called `user`, and already has a timestamp in `time`: `{"name": "login", "user": 7, "time": 86400}`.',
                         ("call('read_event', '{\"name\": \"login\", \"user\": 7, \"time\": 86400}') == {'name': 'login', 'user_id': '7', 'time': 86400}", 'if data.get("v", 1) == 1: …')),
                    step('A time without a time zone is not clear, so raise `ValueError("time zone is missing")`.',
                         ("lines[-1] == 'time zone is missing'", 'moment.tzinfo is None'),
                         ("lines[:-1] == [\"{'name': 'login', 'user_id': '7', 'time': 1777636800}\"] * 2", 'Both messages describe the same moment.')),
                ], '''
                import json
                from datetime import datetime

                # Write read_event(raw) here


                print(read_event('{"name": "login", "user": 7, "time": 1777636800}'))
                print(read_event('{"v": 2, "name": "login", "user_id": "7", "time": "2026-05-01T14:00:00+02:00"}'))
                try:
                    read_event('{"v": 2, "name": "login", "user_id": "7", "time": "2026-05-01T14:00:00"}')
                except ValueError as error:
                    print(error)
                ''', '''
                import json
                from datetime import datetime

                def read_event(raw):
                    data = json.loads(raw)
                    if data.get("v", 1) == 1:
                        return {"name": data["name"], "user_id": str(data["user"]), "time": data["time"]}
                    moment = datetime.fromisoformat(data["time"])
                    if moment.tzinfo is None:
                        raise ValueError("time zone is missing")
                    return {"name": data["name"], "user_id": data["user_id"], "time": int(moment.timestamp())}


                print(read_event('{"name": "login", "user": 7, "time": 1777636800}'))
                print(read_event('{"v": 2, "name": "login", "user_id": "7", "time": "2026-05-01T14:00:00+02:00"}'))
                try:
                    read_event('{"v": 2, "name": "login", "user_id": "7", "time": "2026-05-01T14:00:00"}')
                except ValueError as error:
                    print(error)
                '''),
                predict('''
                import json

                prices = {1: 5.0, 2: 8.0}
                copy = json.loads(json.dumps(prices))
                print(1 in copy, "1" in copy)
                ''', 'False True', ['True False', 'True True', 'False False'], 'JSON keys are always text, so 1 comes back as "1".'),
                choice('You add a field to messages that other programs already read. How do you do it safely?', 'Make it optional, and readers ignore what they do not know',
                       ['Rename an old field', 'Update all programs at exactly the same moment', 'Send every message twice'], 'In a large system, old and new versions always run side by side for a while.'),
            ], minutes=28),
    ],
    [
        ('What does the pipe in grep ERROR app.log | wc -l do?', 'It sends the output of grep to wc', ['It runs both commands at random', 'It saves the output in a file', 'It chooses the faster command'], 'So the number of lines with ERROR is counted.'),
        ('What is the difference between > and >>?', '> replaces the file, and >> adds to it', ['There is none', '> is for text, and >> is for numbers', '>> is faster'], 'A > by mistake can delete a whole log.'),
        ('What does this code print?', "['2 a', '1 b', '1 a']", ["['3 a', '1 b']", "['a', 'b']", "['2 a', '2 b']"], 'uniq -c and groupby count only neighbours.', 'from itertools import groupby\nprint([f"{len(list(g))} {k}" for k, g in groupby("aaba")])'),
        ('How do you work on a distant server?', 'With ssh', ['With ls', 'With grep', 'With a USB stick'], 'It opens an encrypted shell on the other computer.'),
        ('What does a Git commit contain?', 'A snapshot of the files, a message, and its parent', ['Only the changed letters', 'Only the message', 'The whole history of the internet'], 'The parents link the commits to a history.'),
        ('When does a merge conflict happen?', 'Both sides changed the same place in different ways', ['Two people use Git at the same time', 'A branch is older than a week', 'A file is too large'], 'Git cannot know which one you want.'),
        ('What does this code print?', 'True', ['False', 'None', 'An error'], 'The same content always has the same hash. This is how Git finds equal files.', 'import hashlib\nh = lambda text: hashlib.sha1(text.encode()).hexdigest()\nprint(h("hello") == h("hel" + "lo"))'),
        ('Which of these can JSON not store directly?', 'A date', ['Text', 'A list', 'null'], 'Send it as text in ISO format, or as a timestamp.'),
        ('How should you store the moment of a purchase?', 'In UTC', ['In the local time of the server', 'As text such as "yesterday"', 'Without a time zone'], 'Change it to local time only when you show it.'),
        ('What does this code print?', '128', ['1', '255', '7'], 'A varint byte has 7 bits for the number, so 128 is the first one that needs two bytes.', 'n = 0\nwhile n < 1 << 7:\n    n += 1\nprint(n)'),
    ],
    [
        ('Shell commands', 'COMMANDS = {"ls -la": "all files", "grep -r text .": "search in files", "tail -f app.log": "watch a log", "ps aux": "processes", "kill PID": "stop one", "df -h": "free space", "chmod 600 key": "only for me"}\nfor command, meaning in COMMANDS.items():\n    print(f"{command:<18}{meaning}")', 'man COMMAND shows the manual.'),
        ('Top 3 in a log', 'print("cut -d\' \' -f1 access.log | sort | uniq -c | sort -rn | head -n 3")', 'sort -n sorts by number.'),
        ('Git every day', 'STEPS = ["git switch -c my-task", "git add -p", "git commit -m \'Explain why\'", "git push -u origin my-task"]\nprint("\\n".join(STEPS))', 'One branch for each task, and small commits.'),
        ('Git rescue', 'HELP = {"git status": "where am I?", "git restore FILE": "throw away changes", "git revert HASH": "undo a commit with a new one", "git reflog": "find lost commits", "git stash": "put changes aside"}\nfor command, meaning in HELP.items():\n    print(f"{command:<18}{meaning}")', 'Commits are almost never really lost.'),
        ('Time in UTC', 'from datetime import datetime, timezone\nprint(datetime.fromtimestamp(0, timezone.utc).isoformat())', 'datetime.now(timezone.utc) is the current moment.'),
    ],
)

EXTRAS = {
    'The Linux command line': extra([
        page('Worked example: what went wrong last night?', [
            'The website was slow between 2 and 3 o’clock. You connect to the server and ask the log some questions, one after another. Each comment shows the shell command, and the Python below does the same.',
            'This way of working is typical: first count, then group, and then look at single lines.',
        ], '''
        from collections import Counter

        log = """01:58 /home 120
        02:05 /search 4100
        02:07 /search 3900
        02:11 /home 130
        02:30 /search 5200
        02:41 /login 150
        03:10 /search 200""".split("\\n")
        rows = [line.split() for line in log]

        # grep '^02:' app.log | wc -l
        night = [row for row in rows if row[0].startswith("02:")]
        print("requests:", len(night))

        # grep '^02:' app.log | awk '{print $2}' | sort | uniq -c | sort -rn
        print("pages:", Counter(row[1] for row in night).most_common())

        # grep '^02:' app.log | awk '$3 > 1000' | sort -k3 -n | tail -n 1
        slow = sorted((row for row in night if int(row[2]) > 1000), key=lambda row: int(row[2]))
        print("slowest:", " ".join(slow[-1]))
        print("Answer: /search was slow, and the other pages were fine.")
        '''),
        page('Going deeper: keys, services, and scripts', [
            '**SSH keys** replace passwords. `ssh-keygen -t ed25519` makes a pair. The public key goes onto the server, into `~/.ssh/authorized_keys`, and the private key stays with you, with the permission 600.',
            'A program on a server should start by itself and come back after a crash. On most systems, **systemd** takes care of this: `systemctl status shop` shows the state, and `journalctl -u shop -f` follows the log.',
            'Several commands in a file make a **shell script**. Start it with `set -euo pipefail`, so that it stops at the first error. As soon as you need lists, dictionaries, or tests, write it in Python.',
        ], '''
        UNIT = """[Unit]
        Description=Shop website

        [Service]
        ExecStart=/srv/shop/.venv/bin/python -m shop
        EnvironmentFile=/etc/shop.env
        Restart=on-failure
        User=shop

        [Install]
        WantedBy=multi-user.target
        """
        import configparser

        settings = configparser.ConfigParser()
        settings.optionxform = str
        settings.read_string("\\n".join(line.strip() for line in UNIT.splitlines()))
        print("starts:", settings["Service"]["ExecStart"])
        print("after a crash:", settings["Service"]["Restart"])
        print("runs as:", settings["Service"]["User"], "(and not as root)")

        def supervise(program, limit=3):
            for attempt in range(1, limit + 1):
                code = program(attempt)
                print(f"attempt {attempt} ended with code {code}")
                if code == 0:
                    return
            print("gave up")

        supervise(lambda attempt: 0 if attempt == 2 else 1)
        '''),
        page('Common mistakes', [
            '**`rm -rf` with an empty variable.** `rm -rf "$FOLDER/"` deletes everything if `FOLDER` is empty. `set -u` stops such scripts.',
            '**Names with spaces, without quotes.** `rm $file` sees `my notes.txt` as two files. Write `rm "$file"`.',
            '**Using `sudo` for everything.** It removes all protection. Ask first *why* a command is not allowed.',
            '**Sorting numbers as text.** Use `sort -n`.',
        ], '''
        import shlex

        name = "my notes.txt"
        print("without quotes:", shlex.split(f"rm {name}"))
        print("with quotes:   ", shlex.split(f"rm {shlex.quote(name)}"))

        folder = ""
        print("dangerous:", f"rm -rf {folder}/")

        counts = ["9 ada", "10 lin", "2 sam"]
        print("sort:   ", sorted(counts))
        print("sort -n:", sorted(counts, key=lambda line: int(line.split()[0])))
        '''),
    ], [
        fcc('ZtqBQ68cfJc', 'The 50 most popular Linux and terminal commands'),
        fcc('ROjZy1WbCIA', 'Linux operating system, crash course for beginners'),
        video('Joe Collins (EzeeLinux)', 'oxuRxtrO2Ag', 'Beginner’s guide to the Bash terminal'),
        docs('library/shlex.html', 'shlex'),
        ('course', 'MIT: The Missing Semester of Your CS Education', 'https://missing.csail.mit.edu/'),
        ('practice', 'OverTheWire Bandit: learn the command line as a game', 'https://overthewire.org/wargames/bandit/'),
        ('article', 'explainshell: see what each part of a command does', 'https://explainshell.com/'),
    ], search='linux command line for beginners grep pipes'),

    'How Git works': extra([
        page('Worked example: solving a conflict', [
            'Git marks the place in the file. Between `<<<<<<<` and `=======` is your version, and between `=======` and `>>>>>>>` is the other one.',
            'Do not just delete one side. Ask what each side *wanted*. Here, one changed the price and the other the name, so the right result contains both. Then remove the markers, run the tests, and commit.',
        ], '''
        FILE = """def label():
        <<<<<<< HEAD
            return "Mug: 9 euros"
        =======
            return "Coffee mug: 8 euros"
        >>>>>>> rename-products
        """

        def conflicts(text):
            ours, theirs, side = [], [], None
            for line in text.splitlines():
                if line.startswith("<<<<<<<"):
                    side = ours
                elif line.startswith("======="):
                    side = theirs
                elif line.startswith(">>>>>>>"):
                    side = None
                elif side is not None:
                    side.append(line.strip())
            return ours, theirs

        ours, theirs = conflicts(FILE)
        print("ours:  ", ours)
        print("theirs:", theirs)

        solved = FILE.split("<<<<<<<")[0] + '    return "Coffee mug: 9 euros"'
        assert not any(mark in solved for mark in ("<<<<<<<", "=======", ">>>>>>>"))
        print(solved)
        '''),
        page('Going deeper: merge, rebase, and undo', [
            '`git merge` creates a commit with **two parents**. The history shows exactly what happened. `git rebase main` instead takes your commits and writes them again on top of `main`. The history is a straight line, but the commits are *new* and have new hashes.',
            'So the golden rule is: **never rebase commits that others already have**.',
            'How do you undo something? `git restore file` throws away changes that are not committed. `git revert` adds a new commit that undoes an old one, which is safe for shared branches. `git reset --hard` moves the branch back and throws work away. If it was a mistake, `git reflog` shows the old hashes, and you can go back.',
            'The example writes real Git objects. A commit points to a **tree** (a folder), and the tree points to **blobs** (file contents). If you change one letter, the hash of the file changes, and with it the tree and the commit.',
        ], '''
        import hashlib

        def store(kind, data):
            return hashlib.sha1(f"{kind} {len(data)}".encode() + b"\\0" + data).hexdigest()

        def snapshot(files, parent=None, message="m"):
            entries = b"".join(b"100644 " + name.encode() + b"\\0" + bytes.fromhex(store("blob", text.encode()))
                               for name, text in sorted(files.items()))
            tree = store("tree", entries)
            lines = [f"tree {tree}"] + ([f"parent {parent}"] if parent else [])
            lines += ["author Ada <ada@example.com> 0 +0000", "committer Ada <ada@example.com> 0 +0000", "", message, ""]
            return tree[:7], store("commit", "\\n".join(lines).encode())[:7]

        print("tree, commit:", snapshot({"a.txt": "hello\\n"}))
        print("same files:  ", snapshot({"a.txt": "hello\\n"}))
        print("one letter:  ", snapshot({"a.txt": "hallo\\n"}))
        tree, commit = snapshot({"a.txt": "hello\\n"}, parent="1" * 40)
        print("after rebase:", (tree, commit), "<- same files, new commit")
        '''),
        page('Common mistakes', [
            '**Huge commits called "changes".** Nobody can review or undo them. Make one commit for each idea, and explain the *why*.',
            '**Committing secrets or junk.** Put `.env`, `__pycache__/`, and `.venv/` into `.gitignore` on the first day.',
            '**`git push --force` on a shared branch.** You delete the work of others. If you must, use `--force-with-lease`, which checks first.',
        ], '''
        from fnmatch import fnmatch

        IGNORE = ["*.pyc", ".env", "__pycache__/*", ".venv/*"]
        files = ["app.py", ".env", "__pycache__/app.pyc", "tests/test_app.py", ".venv/bin/python"]
        print("to commit:", [f for f in files if not any(fnmatch(f, pattern) for pattern in IGNORE)])

        for message in ("changes", "Fix login", "Reject expired sessions, because users stayed signed in for ever"):
            good = len(message) > 15 and message[0].isupper()
            print("good" if good else "poor", "|", message)
        '''),
    ], [
        mosh('8JJ101D3knE', 'Git tutorial for beginners: learn Git in 1 hour'),
        fcc('RGOj5yH7evk', 'Git and GitHub for beginners, crash course'),
        video('David Mahler', 'uR6G2v_WsRA', 'Introduction to Git, core concepts'),
        docs('library/hashlib.html', 'hashlib'),
        ('practice', 'Learn Git Branching: an interactive game', 'https://learngitbranching.js.org/'),
        ('course', 'Pro Git (free online book)', 'https://git-scm.com/book/en/v2'),
        ('article', 'Pro Git: Git objects from the inside', 'https://git-scm.com/book/en/v2/Git-Internals-Git-Objects'),
        rp('python-git-github-intro', 'Introduction to Git and GitHub for Python developers'),
    ], search='git tutorial branches merge rebase explained'),

    'Data formats and time': extra([
        page('Worked example: JSON with your own types', [
            '`json.dumps` calls the function `default` for everything it does not know. There you decide how dates, sets, or bytes are written. Reading back is your job too, because JSON no longer knows what the text once was.',
            '**Base64** turns any bytes into plain letters, so that they fit into JSON or a URL. The result is a third larger, and it is *not* encrypted.',
        ], '''
        import base64
        import json
        from datetime import date

        def default(value):
            if isinstance(value, date):
                return value.isoformat()
            if isinstance(value, set):
                return sorted(value)
            if isinstance(value, bytes):
                return base64.b64encode(value).decode("ascii")
            raise TypeError(f"cannot write {type(value).__name__}")

        order = {"day": date(2026, 5, 1), "tags": {"new", "gift"}, "icon": b"\\x89PNG\\x00"}
        text = json.dumps(order, default=default)
        print(text)

        raw = json.loads(text)
        back = {"day": date.fromisoformat(raw["day"]), "tags": set(raw["tags"]), "icon": base64.b64decode(raw["icon"])}
        print(back == order)
        print("base64: 300 bytes become", len(base64.b64encode(bytes(300))))
        '''),
        page('Going deeper: Protocol Buffers, compression, and Parquet', [
            'In **Protocol Buffers**, a field has a number instead of a name. The message `{id: 300}` is three bytes: `08 ac 02`. The first byte holds the field number and the type, and the others are a varint. An old reader can skip an unknown field, because the type says how long it is.',
            'JSON repeats each name in each row. **Compression** such as gzip removes much of this. Web servers do it for you, with the header `Content-Encoding: gzip`.',
            'For the analysis of large tables, **column formats** such as Parquet are best. They store all the prices together, then all the cities, and so on. Equal values next to each other compress well, and you read only the columns you need.',
        ], '''
        import json
        import zlib

        def varint(n):
            out = bytearray()
            while n > 127:
                out.append(n & 127 | 128)
                n >>= 7
            return bytes(out + bytes([n]))

        def message(fields):
            """Field number -> whole number or text, in the real Protocol Buffers format."""
            data = b""
            for number, value in fields.items():
                if isinstance(value, int):
                    data += varint(number << 3 | 0) + varint(value)
                else:
                    raw = value.encode()
                    data += varint(number << 3 | 2) + varint(len(raw)) + raw
            return data

        print(message({1: 300}).hex(" "))
        print(message({1: 300, 2: "Oslo"}).hex(" "))

        rows = [{"id": n, "city": "Oslo" if n % 2 else "Rome", "active": True} for n in range(500)]
        as_json = json.dumps(rows).encode()
        as_binary = b"".join(message({1: r["id"], 2: r["city"], 3: 1}) for r in rows)
        print("JSON:", len(as_json), "| binary:", len(as_binary))
        print("compression makes JSON at least 5 times smaller:", len(zlib.compress(as_json)) * 5 < len(as_json))
        '''),
        page('Common mistakes', [
            '**Loading `pickle` data from others.** Unpickling can run any code. Use JSON for data from outside.',
            '**Mixing times with and without a time zone.** Python refuses to compare them, and it is right to do so.',
            '**Adding "24 hours" for "tomorrow at the same time".** When the clocks change, a day has 23 or 25 hours. For appointments in the future, store the local time *and* the name of the time zone, such as `Europe/Oslo`.',
            '**Trusting the clock to measure.** It can be set back. For durations, use `time.monotonic()` or `time.perf_counter()`.',
        ], '''
        from datetime import datetime, timedelta, timezone

        naive = datetime(2026, 5, 1, 12, 0)
        aware = datetime(2026, 5, 1, 12, 0, tzinfo=timezone.utc)
        try:
            print(naive < aware)
        except TypeError as error:
            print("TypeError:", error)

        # In Oslo, the clocks went forward on 29 March 2026: from +01:00 to +02:00.
        winter, summer = timezone(timedelta(hours=1)), timezone(timedelta(hours=2))
        saturday = datetime(2026, 3, 28, 12, 0, tzinfo=winter)
        sunday = datetime(2026, 3, 29, 12, 0, tzinfo=summer)
        print("from noon to noon:", sunday - saturday)
        print("24 hours later:   ", (saturday + timedelta(hours=24)).astimezone(summer).strftime("%H:%M"))
        '''),
    ], [
        video('Socratica', 'pTT7HMqDnJw', 'JSON in Python'),
        video('Computerphile', 'MijmeoH9LT4', 'Characters, symbols and the Unicode miracle'),
        docs('library/json.html', 'json'),
        docs('library/datetime.html', 'datetime'),
        docs('library/base64.html', 'base64'),
        rp('python-json', 'Working with JSON data in Python'),
        ('article', 'Protocol Buffers: how messages are encoded', 'https://protobuf.dev/programming-guides/encoding/'),
        ('article', 'Joel Spolsky: what every developer must know about Unicode', 'https://www.joelonsoftware.com/2003/10/08/the-absolute-minimum-every-software-developer-absolutely-positively-must-know-about-unicode-and-character-sets-no-excuses/'),
    ], search='json protobuf serialization explained'),
}

CHAPTERS = [TOOLS]
