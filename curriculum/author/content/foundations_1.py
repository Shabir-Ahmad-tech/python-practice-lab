r"""Computer Science & Backend Foundations, part 1: operating systems and networking.

The browser has no real processes, threads, or sockets, so these lessons build small working models
of them. Where it matters, the text says what to run on a real computer."""

from dsl import chapter, choice, code, extra, fix, lesson, order, page, predict, step
from extras_professional import video
from resources import corey, docs, fcc, rp

OSTEP = ('course', 'Operating Systems: Three Easy Pieces (free online book)', 'https://pages.cs.wisc.edu/~remzi/OSTEP/')
BEEJ = ('article', 'Beej’s Guide to Network Programming (free online book)', 'https://beej.us/guide/bgnet/')
HPBN = ('article', 'High Performance Browser Networking (free online book)', 'https://hpbn.co/')

OPERATING = chapter(
    'Operating systems',
    'What happens below your code: processes, threads, memory, files, permissions, and the environment.',
    [
        lesson(
            'Processes and scheduling',
            ['Say what a process is and what it owns', 'Model how the system shares a processor', 'Compare scheduling strategies'],
            [
                'A **program** is a file on disk. A **process** is a program that is running. The operating system gives each process its own memory, its own open files, and a number, the **PID**. One process cannot read the memory of another, so a crash in one does not break the rest.',
                'A processor core runs one thing at a time, but there are hundreds of processes. The **scheduler** lets each run for a few milliseconds and then switches to the next. This is so fast that everything seems to run at once.',
                'A process is **running**, **ready** (waiting for its turn), or **blocked** (waiting for a disk, the network, or a key press). Blocked processes use no processor time. That is why a web server can wait for thousands of slow clients.',
                'Switching costs a little time too, because the system has to save and restore the state of each process. This is called a **context switch**.',
                'The model below uses generators as processes: `yield` is the moment when the scheduler takes over. The strategy, taking turns, is called **round robin**.',
            ],
            '''
            from collections import deque

            def process(name, steps):
                for step in range(1, steps + 1):
                    print(f"{name} runs step {step} of {steps}")
                    yield                       # the time slice is over

            ready = deque([process("editor", 2), process("music", 3), process("backup", 1)])
            switches = 0
            while ready:
                current = ready.popleft()
                try:
                    next(current)
                    ready.append(current)       # not finished: back to the end of the queue
                except StopIteration:
                    pass                        # finished: do not put it back
                switches += 1
            print("the scheduler was called", switches, "times")
            ''',
            [
                code('Round robin with a time slice', [
                    step('Write `round_robin(jobs, slice)`. `jobs` maps names to the milliseconds each needs. Let the first job run for at most `slice` ms. If it is not finished, put it at the back of a `deque`.',
                         ("calls('popleft') and calls('append')", 'queue = deque(jobs.items()), then name, left = queue.popleft()')),
                    step('Return a dictionary from each name to the time at which that job finished.',
                         ("call('round_robin', {'a': 30, 'b': 10}, 10) == {'b': 20, 'a': 40}", 'Keep a clock. Add min(left, slice) to it at every turn, and store the clock when left reaches 0.'),
                         ("call('round_robin', {'a': 5}, 10) == {'a': 5}", 'A job that needs less than a slice ends early: run = min(left, slice)')),
                    step('Print the result for `jobs`, first with a slice of 20 and then with a slice of 100.',
                         ("lines == [\"{'mail': 30, 'sync': 120, 'video': 150}\", \"{'video': 90, 'mail': 100, 'sync': 150}\"]", 'print(round_robin(jobs, 20)) and print(round_robin(jobs, 100))')),
                ], 'from collections import deque\n\njobs = {"video": 90, "mail": 10, "sync": 50}\n', '''
                from collections import deque

                jobs = {"video": 90, "mail": 10, "sync": 50}

                def round_robin(jobs, slice):
                    queue = deque(jobs.items())
                    clock, finished = 0, {}
                    while queue:
                        name, left = queue.popleft()
                        run = min(left, slice)
                        clock += run
                        if left > run:
                            queue.append((name, left - run))
                        else:
                            finished[name] = clock
                    return finished

                print(round_robin(jobs, 20))
                print(round_robin(jobs, 100))
                ''', hint='Compare the two results: with short slices, the tiny mail job does not have to wait for the whole video.'),
                code('Exit codes', [
                    step('Every process ends with a number: 0 means success, anything else means failure. Write `run_all(commands)`, which calls each function in the dictionary in order and collects `(name, code)` pairs. The code is the function’s return value, and `None` counts as 0.',
                         ("call('run_all', {'x': lambda: None, 'y': lambda: 0}) == [('x', 0), ('y', 0)]", 'code = func() or 0')),
                    step('If a function raises an exception, its code is 1.',
                         ("call('run_all', {'x': lambda: 1 / 0})[0] == ('x', 1)", 'Put the call in try/except Exception.')),
                    step('Stop after the first failure, as a shell does with `build && test && deploy`.',
                         ("call('run_all', {'x': lambda: 2, 'y': lambda: 0}) == [('x', 2)]", 'if code != 0: break'),
                         ("lines == [\"[('build', 0), ('test', 1)]\"]", 'Keep the last line of the starter.')),
                ], '''
                def build():
                    return 0

                def test():
                    raise AssertionError("2 tests failed")

                def deploy():
                    print("deploying!")

                # Write run_all here


                print(run_all({"build": build, "test": test, "deploy": deploy}))
                ''', '''
                def build():
                    return 0

                def test():
                    raise AssertionError("2 tests failed")

                def deploy():
                    print("deploying!")

                def run_all(commands):
                    results = []
                    for name, func in commands.items():
                        try:
                            code = func() or 0
                        except Exception:
                            code = 1
                        results.append((name, code))
                        if code != 0:
                            break
                    return results


                print(run_all({"build": build, "test": test, "deploy": deploy}))
                '''),
                choice('A process is waiting for an answer from the network. How much processor time does it use?', 'Almost none, because it is blocked until the answer arrives',
                       ['A full core', 'Half of its time slice', 'It depends on the size of the answer'], 'The scheduler skips blocked processes and wakes them when their data is there.'),
            ], minutes=20),
        lesson(
            'Threads, races, and locks',
            ['Tell threads from processes', 'See how a race condition loses data', 'Use locks and avoid deadlocks'],
            [
                'A process can contain several **threads**. They run independently, but **share the same memory**. That makes it easy to exchange data, and easy to damage it.',
                '`count += 1` looks like one step, but it is three: read, add, write. If another thread runs between the read and the write, one of the updates is lost. This is a **race condition**. It depends on timing, so it may show up only once in a million runs.',
                'A **lock** (or mutex) lets one thread at a time into a critical section. In Python: `with lock:`. Keep that section short, because everybody else has to wait.',
                'In standard Python, the **GIL** lets only one thread run Python code at a time. Threads still help when they mostly *wait* for files or the network. For heavy calculations, use several processes, for example with `concurrent.futures.ProcessPoolExecutor`.',
                'This lab cannot start real threads, so each "thread" is a generator, and `yield` marks a point where the scheduler may switch. The advantage is that the bug happens every time.',
            ],
            '''
            balance = 100

            def withdraw(name, amount):
                global balance
                seen = balance                   # read
                yield                            # the scheduler switches here!
                if seen >= amount:
                    balance = seen - amount      # write, based on an old value
                    print(f"{name} got {amount}, balance is {balance}")

            def run_interleaved(*threads):
                threads = list(threads)
                while threads:
                    for thread in threads[:]:
                        try:
                            next(thread)
                        except StopIteration:
                            threads.remove(thread)

            run_interleaved(withdraw("Ada", 80), withdraw("Lin", 80))
            print("160 paid out from an account that held 100")
            ''',
            [
                code('Build a lock', [
                    step('Write a class `Lock` with `owner = None`. `acquire(name)` returns `True` and stores the owner if the lock is free. Otherwise, it returns `False`.',
                         ("(lambda k: (k.acquire('a'), k.acquire('b'), k.owner))(call('Lock')) == (True, False, 'a')", 'if self.owner is not None: return False')),
                    step('`release(name)` frees the lock. If somebody else owns it, raise `RuntimeError`.',
                         ("(lambda k: (k.acquire('a'), k.release('a'), k.acquire('b')))(call('Lock')) == (True, None, True)", 'self.owner = None'),
                         ("has(r'raise\\s+RuntimeError')", 'if self.owner != name: raise RuntimeError("not your lock")')),
                    step('In `add_one`, wait for the lock before reading (`while not lock.acquire(name): yield`), and release it after writing. The final count must be 3.',
                         ("lines[-1] == 'count is 3'", 'Acquire before seen = count, and release after count = seen + 1.')),
                ], '''
                count = 0

                # Write the class Lock here


                def add_one(name, lock):
                    global count
                    seen = count
                    yield                  # another thread may run here
                    count = seen + 1

                def run_interleaved(threads):
                    while threads:
                        for thread in threads[:]:
                            try:
                                next(thread)
                            except StopIteration:
                                threads.remove(thread)

                lock = Lock()
                run_interleaved([add_one(name, lock) for name in ("a", "b", "c")])
                print("count is", count)
                ''', '''
                count = 0

                class Lock:
                    def __init__(self):
                        self.owner = None

                    def acquire(self, name):
                        if self.owner is not None:
                            return False
                        self.owner = name
                        return True

                    def release(self, name):
                        if self.owner != name:
                            raise RuntimeError("not your lock")
                        self.owner = None


                def add_one(name, lock):
                    global count
                    while not lock.acquire(name):
                        yield              # somebody else has the lock: wait
                    seen = count
                    yield                  # another thread may run here
                    count = seen + 1
                    lock.release(name)

                def run_interleaved(threads):
                    while threads:
                        for thread in threads[:]:
                            try:
                                next(thread)
                            except StopIteration:
                                threads.remove(thread)

                lock = Lock()
                run_interleaved([add_one(name, lock) for name in ("a", "b", "c")])
                print("count is", count)
                '''),
                code('Find a deadlock', [
                    step('`waiting` says who waits for whom. Write `find_deadlock(waiting)`. Start at each name and follow the chain until you reach somebody who waits for nobody, or a name you have already seen.',
                         ("call('find_deadlock', {'a': 'b', 'b': 'c'}) is None", 'Return None if no chain leads back to a name on its own path.')),
                    step('If you meet a name again, there is a circle. Return the sorted names in that circle, without anybody who is merely waiting for it.',
                         ("call('find_deadlock', {'a': 'b', 'b': 'a'}) == ['a', 'b']", 'Keep the path as a list. When the next name is already in it, the circle is path[path.index(name):].'),
                         ("call('find_deadlock', {'x': 'a', 'a': 'b', 'b': 'a'}) == ['a', 'b']", 'x waits for the circle but is not part of it.')),
                    step('Print the result for `waiting`.',
                         ("lines[-1] == \"['backup', 'cleanup', 'report']\"", 'print(find_deadlock(waiting))')),
                ], 'waiting = {"mail": "report", "report": "backup", "backup": "cleanup", "cleanup": "report"}\n', '''
                waiting = {"mail": "report", "report": "backup", "backup": "cleanup", "cleanup": "report"}

                def find_deadlock(waiting):
                    for start in waiting:
                        path, name = [], start
                        while name is not None:
                            if name in path:
                                return sorted(path[path.index(name):])
                            path.append(name)
                            name = waiting.get(name)
                    return None

                print(find_deadlock(waiting))
                '''),
                choice('Two threads both need locks A and B. Which habit prevents a deadlock?', 'Every thread takes A first and then B',
                       ['Each thread starts with a different lock', 'Holding both locks for as long as possible', 'Using three locks instead of two'], 'If everybody takes the locks in the same order, no circle of waiting can form.'),
                choice('You need to resize 10,000 photos, which is pure calculation. What is fastest in standard Python?', 'Several processes, one for each core',
                       ['Many threads', 'asyncio', 'One thread with a lock'], 'Processes do not share the GIL, so they can really calculate at the same time.'),
            ], minutes=22),
        lesson(
            'Memory, files, and the environment',
            ['Understand virtual memory and caches', 'Read Unix file permissions', 'Configure programs with environment variables'],
            [
                'Every process sees its own neat block of **virtual memory**. The system maps it, in **pages** of usually 4 KB, to real memory. Pages that have not been used for a while can be moved to disk. Needing one of them again causes a **page fault**, which is thousands of times slower.',
                'That is why **caches** are everywhere: processor, disk, browser, database. They all rely on the same observation: what was used recently will probably be used again. When a cache is full, **LRU** throws out the entry that was *least recently used*.',
                'On Linux and macOS, every file has an owner, a group, and nine **permission** bits: read, write, and execute for the owner, the group, and everybody else. `rwxr-x---` means that the owner may do everything, the group may read and execute, and others nothing. As numbers, r=4, w=2, and x=1, so this is **750**.',
                '**Environment variables** are text values that a process inherits from whoever started it. Servers get their settings this way, above all passwords and keys, so that those never end up in the code. Read them with `os.environ`.',
            ],
            '''
            import os
            import stat

            for mode in (0o644, 0o750, 0o600):
                text = stat.filemode(stat.S_IFREG | mode)
                print(oct(mode)[2:], text, "| others can read:", bool(mode & stat.S_IROTH))

            os.environ["SHOP_PORT"] = "8080"
            port = int(os.environ.get("SHOP_PORT", "5000"))
            debug = os.environ.get("SHOP_DEBUG", "0") == "1"
            print(port, debug, type(os.environ["SHOP_PORT"]).__name__)
            ''',
            [
                code('Translate permissions', [
                    step('Write `to_number(text)`, which turns text such as `rwxr-x---` into `"750"`.',
                         ("call('to_number', 'rwxr-x---') == '750' and call('to_number', 'rw-r--r--') == '644'", 'Take three characters at a time, and add up {"r": 4, "w": 2, "x": 1, "-": 0}.')),
                    step('Write `allowed(text, who, action)`, where `who` is `"owner"`, `"group"`, or `"others"`, and `action` is `"r"`, `"w"`, or `"x"`.',
                         ("call('allowed', 'rwxr-x---', 'group', 'x') is True and call('allowed', 'rwxr-x---', 'others', 'r') is False and call('allowed', 'rwxr-x---', 'group', 'w') is False", 'start = {"owner": 0, "group": 3, "others": 6}[who], then look in text[start:start + 3]')),
                    step('Print the names of the `files` that others can write to. Those are a security risk.',
                         ("lines[-1] == \"['upload.sh']\"", 'print([name for name, text in files.items() if allowed(text, "others", "w")])')),
                ], 'files = {"notes.txt": "rw-r--r--", "upload.sh": "rwxrwxrwx", "id_rsa": "rw-------"}\n', '''
                files = {"notes.txt": "rw-r--r--", "upload.sh": "rwxrwxrwx", "id_rsa": "rw-------"}

                def to_number(text):
                    values = {"r": 4, "w": 2, "x": 1, "-": 0}
                    return "".join(str(sum(values[ch] for ch in text[i:i + 3])) for i in (0, 3, 6))

                def allowed(text, who, action):
                    start = {"owner": 0, "group": 3, "others": 6}[who]
                    return action in text[start:start + 3]

                print([name for name, text in files.items() if allowed(text, "others", "w")])
                '''),
                code('Safe configuration', [
                    step('Write `load_config(env)`, which returns a dictionary with `port` as an `int` (5000 if missing), `debug` as a `bool`, which is `True` only for `"1"` or `"true"` in any case, and `database` from `DATABASE_URL`.',
                         ("call('load_config', {'DATABASE_URL': 'db'}) == {'port': 5000, 'debug': False, 'database': 'db'}", 'int(env.get("PORT", "5000"))'),
                         ("call('load_config', {'DATABASE_URL': 'db', 'DEBUG': 'TRUE', 'PORT': '80'}) == {'port': 80, 'debug': True, 'database': 'db'}", 'env.get("DEBUG", "").lower() in ("1", "true")')),
                    step('If `DATABASE_URL` is missing, raise `RuntimeError("DATABASE_URL is not set")`, so that the server stops at once with a clear message.',
                         ("lines[-1] == 'DATABASE_URL is not set'", 'Check this before you build the dictionary.')),
                ], '''
                # Write load_config(env) here


                print(load_config({"PORT": "8080", "DEBUG": "0", "DATABASE_URL": "postgres://db/shop"}))
                try:
                    load_config({"PORT": "8080"})
                except RuntimeError as error:
                    print(error)
                ''', '''
                def load_config(env):
                    if "DATABASE_URL" not in env:
                        raise RuntimeError("DATABASE_URL is not set")
                    return {
                        "port": int(env.get("PORT", "5000")),
                        "debug": env.get("DEBUG", "").lower() in ("1", "true"),
                        "database": env["DATABASE_URL"],
                    }


                print(load_config({"PORT": "8080", "DEBUG": "0", "DATABASE_URL": "postgres://db/shop"}))
                try:
                    load_config({"PORT": "8080"})
                except RuntimeError as error:
                    print(error)
                '''),
                predict('''
                recent = []
                for page in [1, 2, 3, 1, 4]:      # room for 3 pages, LRU
                    if page in recent:
                        recent.remove(page)
                    elif len(recent) == 3:
                        recent.pop(0)
                    recent.append(page)
                print(recent)
                ''', '[3, 1, 4]', ['[2, 3, 4]', '[1, 2, 3]', '[1, 3, 4]'], 'Using page 1 again made it recent. When 4 arrives, page 2 is the one used longest ago.'),
                choice('A private key has the permissions rw-r--r--. What is the problem?', 'Every user on the machine can read it',
                       ['The owner cannot change it', 'It cannot be executed', 'There is no problem'], 'Private keys should be 600. SSH refuses to use keys that others can read.'),
            ], minutes=22),
    ],
    [
        ('What is a process?', 'A program that is running, with its own memory', ['A file that contains code', 'A part of the processor', 'A function call'], 'The same program can run as many processes.'),
        ('What does the scheduler do?', 'Decides which process runs next', ['Starts the computer', 'Deletes old files', 'Finds bugs in programs'], 'It switches many times a second.'),
        ('What do the threads of one process share?', 'Memory', ['Nothing', 'Only the PID', 'Only the network'], 'That makes them quick to work together, and risky.'),
        ('What is a race condition?', 'A bug in which the result depends on timing', ['A program that runs too fast', 'A competition between two servers', 'A loop without an end'], 'Two threads change the same data without a lock.'),
        ('What does this code print?', '1', ['2', '0', 'An error'], 'Both read 0 before either of them wrote, so one update is lost.', 'count = 0\na = count\nb = count\ncount = a + 1\ncount = b + 1\nprint(count)'),
        ('What is a deadlock?', 'Threads that wait for each other for ever', ['A lock that cannot be opened twice', 'A crashed process', 'A full disk'], 'Always take several locks in the same order.'),
        ('What does the permission 640 mean?', 'The owner reads and writes, the group reads, others nothing', ['Everybody reads and writes', 'The owner executes, others read', 'The file is 640 bytes long'], '6 = 4 + 2, 4 = read, 0 = nothing.'),
        ('What does this code print?', '755', ['777', '493', 'rwx'], 'r=4, w=2, and x=1 for each group of three.', 'v = {"r": 4, "w": 2, "x": 1, "-": 0}\nt = "rwxr-xr-x"\nprint("".join(str(sum(v[c] for c in t[i:i+3])) for i in (0, 3, 6)))'),
        ('Which entry does an LRU cache remove when it is full?', 'The one that has not been used for the longest time', ['The newest one', 'The largest one', 'A random one'], 'LRU means least recently used.'),
        ('Why keep passwords in environment variables?', 'So that they are not stored in the code or in Git', ['They are encrypted there', 'They load faster', 'Python requires it'], 'Every environment, such as test and live, gets its own values.'),
    ],
    [
        ('Round robin', 'from collections import deque\nq = deque([("a", 2), ("b", 1)])\nwhile q:\n    name, left = q.popleft()\n    print(name, end=" ")\n    if left > 1:\n        q.append((name, left - 1))', 'Everybody gets a short turn.'),
        ('Race condition', 'count = 0\nseen_a, seen_b = count, count\ncount = seen_a + 1\ncount = seen_b + 1\nprint(count, "instead of 2")', 'Protect read-change-write with a lock.'),
        ('Permissions', 'import stat\nprint(stat.filemode(stat.S_IFREG | 0o750))', 'r=4, w=2, x=1, for owner, group, and others.'),
        ('Environment', 'import os\nprint(os.environ.get("NOT_SET", "default"))', 'The values are always text.'),
        ('LRU cache', 'from collections import OrderedDict\ncache = OrderedDict(a=1, b=2)\ncache.move_to_end("a")\nprint(cache.popitem(last=False))', 'The oldest entry goes first.'),
    ],
)

NETWORK = chapter(
    'Networking',
    'Follow your data from one computer to another: addresses, DNS, TCP and UDP, and sockets.',
    [
        lesson(
            'IP addresses, ports, and DNS',
            ['Read IP addresses and networks', 'Know what a port is for', 'Follow a DNS lookup step by step'],
            [
                'Every device on a network has an **IP address**. IPv4 addresses, such as `192.168.1.20`, are four numbers from 0 to 255. There are too few of them for the whole world, so IPv6, such as `2001:db8::1`, is much longer.',
                'A network is written as `192.168.1.0/24`. The `/24` means that the first 24 bits are the same for every device, which leaves 8 bits, or 256 addresses. Networks such as `10.0.0.0/8` and `192.168.0.0/16` are **private**: they are used inside homes and companies, never on the internet.',
                'An address finds the computer, and a **port** finds the program on it. HTTP uses port 80, HTTPS 443, SSH 22, and PostgreSQL 5432. `127.0.0.1`, or `localhost`, always means "this computer".',
                '**DNS** turns names into addresses. Your computer asks a resolver, which asks the root servers, then the servers for `.com`, and finally those of the domain. An **A** record holds an address, and a **CNAME** points to another name. Answers are cached for as long as their **TTL** (time to live) allows.',
            ],
            '''
            import ipaddress

            home = ipaddress.ip_network("192.168.1.0/24")
            print(home.num_addresses, "addresses, from", home[0], "to", home[-1])
            for text in ("192.168.1.20", "192.168.2.20", "8.8.8.8", "127.0.0.1"):
                address = ipaddress.ip_address(text)
                print(text, "| at home:", address in home, "| private:", address.is_private)

            RECORDS = {
                "www.shop.example": ("CNAME", "shop.example"),
                "shop.example": ("A", "203.0.113.7"),
            }

            def resolve(name):
                kind, value = RECORDS[name]
                print("  ", name, kind, value)
                return value if kind == "A" else resolve(value)

            print("www.shop.example is at", resolve("www.shop.example"))
            ''',
            [
                code('A resolver with a cache', [
                    step('Write a class `Resolver(records)`. `lookup(name, now)` follows CNAME records until it finds an A record, and returns the address. Records look like `("A", "203.0.113.7", 60)`, where the last value is the TTL in seconds.',
                         ("call('Resolver', {'a': ('CNAME', 'b', 5), 'b': ('A', '1.1.1.1', 5)}).lookup('a', 0) == '1.1.1.1'", 'while kind == "CNAME": look up the next name.')),
                    step('Count every question to the DNS server in `self.queries`. Following one CNAME takes two questions.',
                         ("(lambda r: (r.lookup('a', 0), r.queries)[1])(call('Resolver', {'a': ('CNAME', 'b', 5), 'b': ('A', '1.1.1.1', 5)})) == 2", 'Add 1 every time you read self.records.')),
                    step('Cache each record until `now + ttl`. A second lookup before that time must not ask again. At or after that time, it must.',
                         ("(lambda r: (r.lookup('b', 0), r.lookup('b', 4), r.queries)[2])(call('Resolver', {'b': ('A', '1.1.1.1', 5)})) == 1", 'self.cache[name] = (record, now + ttl), and use it while now is smaller than the stored time.'),
                         ("(lambda r: (r.lookup('b', 0), r.lookup('b', 5), r.queries)[2])(call('Resolver', {'b': ('A', '1.1.1.1', 5)})) == 2", 'A record with TTL 5 that was read at 0 is no longer valid at 5.')),
                    step('An unknown name raises `LookupError`. Then run the starter.',
                         ("lines == ['203.0.113.7 2', '203.0.113.7 2', '203.0.113.7 3', 'no such name: nope.example']", 'if name not in self.records: raise LookupError(f"no such name: {name}")')),
                ], '''
                RECORDS = {
                    "www.shop.example": ("CNAME", "shop.example", 3600),
                    "shop.example": ("A", "203.0.113.7", 60),
                }

                # Write the class Resolver here


                resolver = Resolver(RECORDS)
                for now in (0, 30, 100):
                    print(resolver.lookup("www.shop.example", now), resolver.queries)
                try:
                    resolver.lookup("nope.example", 100)
                except LookupError as error:
                    print(error)
                ''', '''
                RECORDS = {
                    "www.shop.example": ("CNAME", "shop.example", 3600),
                    "shop.example": ("A", "203.0.113.7", 60),
                }

                class Resolver:
                    def __init__(self, records):
                        self.records = records
                        self.cache = {}
                        self.queries = 0

                    def record(self, name, now):
                        if name in self.cache:
                            record, valid_until = self.cache[name]
                            if now < valid_until:
                                return record
                        if name not in self.records:
                            raise LookupError(f"no such name: {name}")
                        self.queries += 1
                        record = self.records[name]
                        self.cache[name] = (record, now + record[2])
                        return record

                    def lookup(self, name, now):
                        kind, value, _ = self.record(name, now)
                        while kind == "CNAME":
                            kind, value, _ = self.record(value, now)
                        return value


                resolver = Resolver(RECORDS)
                for now in (0, 30, 100):
                    print(resolver.lookup("www.shop.example", now), resolver.queries)
                try:
                    resolver.lookup("nope.example", 100)
                except LookupError as error:
                    print(error)
                ''', hint='A helper method record(name, now) that handles the cache for a single record keeps lookup very short.'),
                code('A simple firewall', [
                    step('Write `is_allowed(address, port, rules)`. Each rule is `(network, port, decision)`. Go through them in order: the first rule whose network contains the address and whose port matches decides. The port `"*"` matches every port.',
                         ("call('is_allowed', '10.1.2.3', 22, [('10.0.0.0/8', 22, 'allow')]) is True", 'ipaddress.ip_address(address) in ipaddress.ip_network(network)'),
                         ("call('is_allowed', '10.1.2.3', 9, [('10.0.0.0/8', '*', 'deny'), ('0.0.0.0/0', '*', 'allow')]) is False", 'Return at the first match: return decision == "allow"')),
                    step('If no rule matches, the answer is `False`. This is called "default deny".',
                         ("call('is_allowed', '8.8.8.8', 80, []) is False", 'return False after the loop')),
                    step('Run the starter.',
                         ("lines == ['203.0.113.9 443 True', '203.0.113.9 22 False', '10.0.0.5 22 True', '10.0.0.66 22 False']", 'Keep the rules as they are. Their order matters.')),
                ], '''
                import ipaddress

                RULES = [
                    ("10.0.0.66/32", "*", "deny"),        # one infected computer
                    ("10.0.0.0/8", 22, "allow"),          # SSH only from inside
                    ("0.0.0.0/0", 443, "allow"),          # HTTPS for everybody
                ]

                # Write is_allowed here


                for address, port in [("203.0.113.9", 443), ("203.0.113.9", 22), ("10.0.0.5", 22), ("10.0.0.66", 22)]:
                    print(address, port, is_allowed(address, port, RULES))
                ''', '''
                import ipaddress

                RULES = [
                    ("10.0.0.66/32", "*", "deny"),        # one infected computer
                    ("10.0.0.0/8", 22, "allow"),          # SSH only from inside
                    ("0.0.0.0/0", 443, "allow"),          # HTTPS for everybody
                ]

                def is_allowed(address, port, rules):
                    address = ipaddress.ip_address(address)
                    for network, rule_port, decision in rules:
                        if address in ipaddress.ip_network(network) and rule_port in ("*", port):
                            return decision == "allow"
                    return False


                for address, port in [("203.0.113.9", 443), ("203.0.113.9", 22), ("10.0.0.5", 22), ("10.0.0.66", 22)]:
                    print(address, port, is_allowed(address, port, RULES))
                '''),
                choice('How many addresses are in a /30 network?', '4', ['30', '2', '256'], '32 - 30 = 2 bits are left, and 2 to the power of 2 is 4.'),
                choice('You changed the address of your website, but some visitors still reach the old server. Why?', 'Their DNS answer is cached until its TTL runs out',
                       ['Their browser is too old', 'IP addresses cannot be changed', 'Port 443 is blocked'], 'Lower the TTL a day before you move a site.'),
            ], minutes=24),
        lesson(
            'Packets, TCP, and UDP',
            ['Explain why data travels in packets', 'Rebuild a message from packets out of order', 'Choose between TCP and UDP'],
            [
                'Networks do not send whole files. They cut data into **packets** of about 1,500 bytes. Every packet travels alone, so packets can get lost, arrive twice, or overtake each other.',
                'Protocols are stacked in **layers**, and each one wraps the data of the layer above: HTTP inside **TCP**, inside **IP**, inside Wi-Fi or Ethernet. Each layer cares only about its own job.',
                '**TCP** turns this unreliable network into a reliable stream. It starts with a **three-way handshake** (SYN, SYN-ACK, ACK), numbers all the bytes, confirms what has arrived (**ACK**), and sends lost parts again. It also slows down when the network is full.',
                '**UDP** just sends packets, with no connection, no order, and no guarantee. That is faster, and it suits video calls, games, and DNS, where an old packet is worthless anyway. HTTP/3 builds its own reliable streams on top of UDP, with a protocol called QUIC.',
            ],
            '''
            import random

            def to_packets(data, size):
                return [(start, data[start:start + size]) for start in range(0, len(data), size)]

            def receive(packets):
                parts = {}
                for sequence, part in packets:
                    parts[sequence] = part            # a duplicate just replaces itself
                return "".join(parts[key] for key in sorted(parts))

            packets = to_packets("The quick brown fox", 5)
            print(packets)

            network = packets + [packets[1]]          # one packet arrives twice
            random.Random(3).shuffle(network)         # and the order is lost
            print([sequence for sequence, _ in network])
            print(receive(network))
            ''',
            [
                code('What must be sent again?', [
                    step('A receiver confirms with one number: "I have everything before byte N". Write `next_expected(packets)`, where packets are `(sequence, text)` pairs in any order. Return the position of the first missing byte.',
                         ("call('next_expected', [(0, 'abc'), (3, 'de')]) == 5", 'expected = 0, then go through sorted(packets). If sequence == expected, add len(text).'),
                         ("call('next_expected', [(3, 'de'), (0, 'abc'), (8, 'x')]) == 5", 'Stop counting at the first gap.'),
                         ("call('next_expected', []) == 0 and call('next_expected', [(0, 'ab'), (0, 'ab'), (2, 'c')]) == 3", 'Ignore duplicates: they have a sequence below expected.')),
                    step('Write `transfer(data, size, lost)`. Send all packets in order, but packets whose number is in the set `lost` vanish once. After each round, the sender repeats everything from `next_expected` on. Return the received text and the number of packets sent.',
                         ("call('transfer', 'abcdef', 2, set()) == ('abcdef', 3)", 'Without losses, one round is enough.'),
                         ("call('transfer', 'abcdef', 2, {2}) == ('abcdef', 5)", 'Round 1 sends 3 packets and loses number 2. Round 2 sends the packets from 2 on: two more.')),
                    step('Print `transfer("hello network", 4, {4, 12})`.',
                         ("lines == [\"('hello network', 7)\"]", 'Round 1 sends 4 packets and loses two of them. Round 2 sends everything from 4 on again, which is 3 packets.')),
                ], '''
                def to_packets(data, size):
                    return [(start, data[start:start + size]) for start in range(0, len(data), size)]

                # Write next_expected and transfer here
                ''', '''
                def to_packets(data, size):
                    return [(start, data[start:start + size]) for start in range(0, len(data), size)]

                def next_expected(packets):
                    expected = 0
                    for sequence, text in sorted(packets):
                        if sequence == expected:
                            expected += len(text)
                        elif sequence > expected:
                            break
                    return expected

                def transfer(data, size, lost):
                    lost, received, sent = set(lost), [], 0
                    while next_expected(received) < len(data):
                        start = next_expected(received)
                        for sequence, text in to_packets(data, size):
                            if sequence < start:
                                continue
                            sent += 1
                            if sequence in lost:
                                lost.remove(sequence)
                            else:
                                received.append((sequence, text))
                    parts = dict(received)
                    return "".join(parts[key] for key in sorted(parts)), sent

                print(transfer("hello network", 4, {4, 12}))
                ''', hint='Remove a number from lost when its packet vanishes, so that the second attempt arrives.'),
                order('Arrange the steps of a TCP connection.', '''
                print("client: SYN, may I connect?")
                print("server: SYN-ACK, yes, can you hear me?")
                print("client: ACK, I can")
                print("client: here is my request")
                print("server: here is the answer")
                print("client: FIN, I am done")
                ''', 'The handshake takes one full trip there and back before any data flows.'),
                choice('Which application should use UDP?', 'A live video call', ['A file download', 'An online payment', 'A database connection'], 'A late piece of sound is useless, so it is better to skip it than to wait for it.'),
                choice('A server is 100 ms away, there and back. How long does it take before the first byte of a reply arrives on a new TCP connection?', 'About 200 ms',
                       ['About 50 ms', 'About 100 ms', '0 ms'], 'One round trip for the handshake and one for the request. That is why programs keep connections open and reuse them.'),
            ], minutes=24),
        lesson(
            'Sockets and protocols',
            ['Know the steps of a client and a server', 'Cut a byte stream into messages', 'Design a small protocol'],
            [
                'A **socket** is one end of a connection, and programs use it much like a file: send bytes, receive bytes. A server does `bind` (choose a port), `listen`, and `accept` for each client. A client does `connect`. Then both use `sendall` and `recv`.',
                'TCP delivers a **stream of bytes, not messages**. If you send `"hello"` and then `"world"`, the other side may receive `"hel"` and then `"loworld"`. `recv(1024)` means "up to 1024 bytes, whatever is there".',
                'So a protocol has to say where a message ends. Two common ways are a **delimiter**, such as a new line, and a **length prefix**, which first sends the size and then that many bytes. HTTP uses both.',
                'An empty result from `recv` means that the other side has closed the connection.',
                'The browser cannot open sockets, so we use a pretend one that delivers data in awkward pieces, just like a real network. The "Going deeper" page has a real server for your own computer.',
            ],
            '''
            class FakeSocket:
                """Delivers the given chunks one by one, like recv() on a busy network."""
                def __init__(self, *chunks):
                    self.chunks = list(chunks)

                def recv(self, size):
                    return self.chunks.pop(0) if self.chunks else b""

            def read_lines(connection):
                buffer = b""
                while chunk := connection.recv(1024):
                    buffer += chunk
                    print("  received", chunk)
                    while b"\\n" in buffer:
                        line, _, buffer = buffer.partition(b"\\n")
                        yield line.decode("utf-8")
                if buffer:
                    print("  connection closed in the middle of", buffer)

            for message in read_lines(FakeSocket(b"HEL", b"LO ada\\nBY", b"E\\nunfin")):
                print("message:", message)
            ''',
            [
                code('Messages with a length prefix', [
                    step('Write `encode(text)`. It returns the length of the UTF-8 bytes as 4 bytes, followed by the bytes themselves. Use `struct.pack(">I", length)`.',
                         ("call('encode', 'hi') == b'\\x00\\x00\\x00\\x02hi' and call('encode', 'é')[:4] == b'\\x00\\x00\\x00\\x02'", 'data = text.encode("utf-8"), then return struct.pack(">I", len(data)) + data. Count the bytes, not the characters.')),
                    step('Write `read_exactly(connection, size)`. It calls `recv` until it has exactly `size` bytes. If the connection closes early, raise `ConnectionError`.',
                         ("(lambda S: call('read_exactly', S(b'a', b'bc', b'd'), 4) == b'abcd')(var('FakeSocket'))", 'while len(data) < size: chunk = connection.recv(size - len(data))'),
                         ("has(r'raise\\s+ConnectionError')", 'if not chunk: raise ConnectionError("connection closed")')),
                    step('Write `read_message(connection)`, which reads 4 bytes for the length and then that many bytes, and returns the text.',
                         ("(lambda S: (lambda s: (call('read_message', s), call('read_message', s)))(S(call('encode', 'one') + call('encode', 'café'))))(var('FakeSocket')) == ('one', 'café')", 'size, = struct.unpack(">I", read_exactly(connection, 4))')),
                    step('Run the starter.',
                         ("lines == ['hello', 'wörld', 'connection closed']", 'Keep the code at the end of the starter.')),
                ], '''
                import struct

                class FakeSocket:
                    """recv(size) returns at most `size` bytes, and often fewer."""
                    def __init__(self, *chunks):
                        self.chunks = list(chunks)

                    def recv(self, size):
                        if not self.chunks:
                            return b""
                        chunk = self.chunks.pop(0)
                        if len(chunk) > size:
                            self.chunks.insert(0, chunk[size:])
                        return chunk[:size]

                # Write encode, read_exactly, and read_message here


                stream = encode("hello") + encode("wörld")
                connection = FakeSocket(stream[:2], stream[2:11], stream[11:])
                print(read_message(connection))
                print(read_message(connection))
                try:
                    read_message(connection)
                except ConnectionError as error:
                    print(error)
                ''', '''
                import struct

                class FakeSocket:
                    """recv(size) returns at most `size` bytes, and often fewer."""
                    def __init__(self, *chunks):
                        self.chunks = list(chunks)

                    def recv(self, size):
                        if not self.chunks:
                            return b""
                        chunk = self.chunks.pop(0)
                        if len(chunk) > size:
                            self.chunks.insert(0, chunk[size:])
                        return chunk[:size]

                def encode(text):
                    data = text.encode("utf-8")
                    return struct.pack(">I", len(data)) + data

                def read_exactly(connection, size):
                    data = b""
                    while len(data) < size:
                        chunk = connection.recv(size - len(data))
                        if not chunk:
                            raise ConnectionError("connection closed")
                        data += chunk
                    return data

                def read_message(connection):
                    size, = struct.unpack(">I", read_exactly(connection, 4))
                    return read_exactly(connection, size).decode("utf-8")


                stream = encode("hello") + encode("wörld")
                connection = FakeSocket(stream[:2], stream[2:11], stream[11:])
                print(read_message(connection))
                print(read_message(connection))
                try:
                    read_message(connection)
                except ConnectionError as error:
                    print(error)
                '''),
                fix('A character cut in half', [
                    step('This program decodes every chunk by itself. An `é` takes two bytes, and here they arrive in different chunks. Collect all the bytes first, and decode once at the end.',
                         ("call('read_all', [b'caf\\xc3', b'\\xa9!']) == 'café!'", 'data = b"".join(chunks), then data.decode("utf-8")')),
                    step('Text without special characters must still work.',
                         ("call('read_all', [b'te', b'a']) == 'tea' and call('read_all', []) == ''", 'The same code works for every case.')),
                ], '''
                def read_all(chunks):
                    text = ""
                    for chunk in chunks:
                        text += chunk.decode("utf-8")
                    return text

                print(read_all([b"caf\\xc3", b"\\xa9!"]))
                ''', '''
                def read_all(chunks):
                    return b"".join(chunks).decode("utf-8")

                print(read_all([b"caf\\xc3", b"\\xa9!"]))
                '''),
                choice('You send two messages with two sendall() calls. What can one recv() on the other side return?', 'Part of the first, all of it, or parts of both',
                       ['Always exactly the first message', 'Always both messages', 'One byte'], 'TCP keeps the order of the bytes, but not the borders between your messages.'),
                choice('What does it mean when recv() returns b""?', 'The other side has closed the connection',
                       ['There is no data yet', 'An empty message was sent', 'The network is slow'], 'When there is simply no data yet, recv waits.'),
            ], minutes=24),
    ],
    [
        ('What does a port number identify?', 'A program on a computer', ['A computer', 'A cable', 'A country'], 'The IP address finds the computer, and the port finds the program.'),
        ('Which address always means "this computer"?', '127.0.0.1', ['192.168.1.1', '0.0.0.1', '8.8.8.8'], 'It is also called localhost.'),
        ('What does this code print?', '256', ['24', '255', '8'], '32 - 24 leaves 8 bits, and 2 to the power of 8 is 256.', 'import ipaddress\nprint(ipaddress.ip_network("10.0.0.0/24").num_addresses)'),
        ('What does DNS do?', 'Turns names into IP addresses', ['Encrypts web pages', 'Blocks viruses', 'Sends emails'], 'For example, example.com becomes 93.184.…'),
        ('What does this code print?', 'True False', ['True True', 'False False', 'False True'], '10.x.x.x is a private network, and 8.8.8.8 is public.', 'import ipaddress\nprint(ipaddress.ip_address("10.0.0.5").is_private, ipaddress.ip_address("8.8.8.8").is_private)'),
        ('What does TCP add to plain packets?', 'Order, confirmation, and sending lost data again', ['Encryption', 'More speed', 'Names for computers'], 'It turns an unreliable network into a reliable stream.'),
        ('What are the three steps of a TCP handshake?', 'SYN, SYN-ACK, ACK', ['GET, POST, OK', 'HELLO, KEY, DONE', 'OPEN, SEND, CLOSE'], 'This costs one round trip before any data is sent.'),
        ('Why do DNS and video calls use UDP?', 'Speed matters more than a guarantee for every packet', ['UDP encrypts the data', 'TCP cannot carry video', 'UDP packets are never lost'], 'An old packet would be useless anyway.'),
        ('What does this code print?', "[b'a', b'b']", ["[b'a', b'b', b'c']", "[b'a\\nb\\nc']", "[b'abc']"], 'c has no new line yet, so it is not a complete message.', 'buffer = b"a\\nb\\nc"\n*messages, rest = buffer.split(b"\\n")\nprint(messages)'),
        ('Why does a protocol need a length prefix or a delimiter?', 'TCP is a stream of bytes without message borders', ['To make messages smaller', 'To encrypt the length', 'Because sockets accept only numbers'], 'The receiver has to know where each message ends.'),
    ],
    [
        ('Addresses', 'import ipaddress\nnet = ipaddress.ip_network("192.168.1.0/28")\nprint(net.num_addresses, ipaddress.ip_address("192.168.1.9") in net)', '2 ** (32 - prefix) addresses.'),
        ('Ports to know', 'PORTS = {22: "SSH", 53: "DNS", 80: "HTTP", 443: "HTTPS", 5432: "PostgreSQL", 6379: "Redis"}\nprint(PORTS[443])', 'Ports below 1024 usually need administrator rights.'),
        ('Put packets in order', 'packets = [(3, "lo"), (0, "hel")]\nprint("".join(text for _, text in sorted(packets)))', 'TCP does this for you.'),
        ('Length prefix', 'import struct\ndata = "hi".encode()\nprint(struct.pack(">I", len(data)) + data)', '">I" is a 4-byte number in network byte order.'),
    ],
)

EXTRAS = {
    'Processes and scheduling': extra([
        page('Worked example: who waits how long?', [
            'Three jobs arrive at the same moment. The processor time is the same whatever the order, but the average *waiting* time is not.',
            '**First come, first served** is fair but slow on average. **Shortest job first** has the lowest average, but a long job may never get its turn if short ones keep coming. That is called **starvation**.',
        ], '''
        def waiting_times(jobs):
            clock, waits = 0, {}
            for name, length in jobs:
                waits[name] = clock
                clock += length
            return waits

        jobs = [("video", 90), ("mail", 10), ("sync", 50)]
        for label, ordered in [("first come", jobs), ("shortest first", sorted(jobs, key=lambda job: job[1]))]:
            waits = waiting_times(ordered)
            print(f"{label:<15}", waits, "average", round(sum(waits.values()) / len(waits), 1))
        '''),
        page('Going deeper: processes on your own computer', [
            'On Linux and macOS, `ps aux` or `top` lists the processes, and `kill PID` asks one to stop. On Windows, use the Task Manager or `tasklist`. Every process has a **parent** that started it. In a terminal, that is the shell.',
            'Processes talk through **pipes**. In `cat log.txt | grep ERROR | wc -l`, the output of one is the input of the next, and all three run at the same time. The generators below work in the same way: no step has to wait for the whole file.',
            'From Python, you start programs with `subprocess.run(["git", "status"], capture_output=True, text=True)`. Pass a list, and never a string built from user input: that would let others run their own commands.',
        ], '''
        LOG = "INFO start\\nERROR disk\\nINFO retry\\nERROR net\\n"

        def cat(text):
            for line in text.splitlines():
                print("  cat passes on", line)
                yield line

        def grep(word, lines):
            return (line for line in lines if word in line)

        def wc(lines):
            return sum(1 for _ in lines)

        print("errors:", wc(grep("ERROR", cat(LOG))))

        import shlex
        name = "cat.png; rm -rf /"
        print("unsafe:", f"convert {name}")
        print("safe:  ", shlex.join(["convert", name]))
        '''),
        page('Common mistakes', [
            '**Thinking that more processes are always faster.** Once every core is busy, extra processes only add switching costs.',
            '**Ignoring exit codes.** A script that carries on after a failed step may deploy something broken.',
            '**Checking again and again in a tight loop** whether something is ready. This is called busy waiting, and it burns a whole core. Wait properly instead: sleep, or use an event or a blocking call.',
        ], '''
        def time_needed(work, processes, cores, switch_cost=2):
            parallel = min(processes, cores)
            extra = max(0, processes - cores) * switch_cost
            return work / parallel + extra

        for processes in (1, 2, 4, 8, 32):
            print(f"{processes:>2} processes on 4 cores: {time_needed(100, processes, cores=4):.0f} ms")
        '''),
    ], [
        video('CrashCourse', '26QPDBe-NB8', 'Operating systems'),
        fcc('yK1uBHPdp30', 'Operating systems course for beginners'),
        docs('library/subprocess.html', 'subprocess'),
        docs('library/os.html', 'os'),
        corey('tJxcKyFMTGo', 'OS module, use underlying operating system functionality'),
        OSTEP,
    ], search='operating system process scheduling explained'),

    'Threads, races, and locks': extra([
        page('Worked example: producer and consumer', [
            'The safest way to share data between threads is not to share it. One thread puts work into a **queue**, and another takes it out. `queue.Queue` has its own lock inside, so you need none.',
            'Here the queue has room for two items. When it is full, the producer has to wait. This is called **backpressure**, and it stops a fast producer from filling up the memory.',
        ], '''
        from collections import deque

        queue, LIMIT = deque(), 2

        def producer(items):
            for item in items:
                while len(queue) >= LIMIT:
                    print("producer waits, the queue is full")
                    yield
                queue.append(item)
                print("produced", item)
                yield
            queue.append(None)                    # a signal: there is no more work

        def consumer():
            while True:
                while not queue:
                    yield
                item = queue.popleft()
                if item is None:
                    return
                print("    consumed", item)
                for _ in range(3):                # the consumer is slower
                    yield

        threads = [producer("ABCD"), consumer()]
        while threads:
            for thread in threads[:]:
                try:
                    next(thread)
                except StopIteration:
                    threads.remove(thread)
        '''),
        page('Going deeper: real threads for your own computer', [
            'This page prints a complete program. Copy it into a file on your computer and run it there. It loads three "pages" in about one second instead of three, because the threads spend their time waiting.',
            '`ThreadPoolExecutor` starts the threads, shares out the work, and collects the results. Change it to `ProcessPoolExecutor` for heavy calculations.',
            'Other tools you will meet: a **semaphore** lets a limited number in, an **event** wakes up all who wait, and an **atomic** operation cannot be interrupted at all.',
        ], """
        PROGRAM = '''
        import time
        from concurrent.futures import ThreadPoolExecutor
        from threading import Lock

        lock, finished = Lock(), []

        def load(page):
            time.sleep(1)                  # waiting for the network
            with lock:                     # one thread at a time
                finished.append(page)
            return page.upper()

        if __name__ == "__main__":
            start = time.perf_counter()
            with ThreadPoolExecutor(max_workers=3) as pool:
                print(list(pool.map(load, ["home", "news", "shop"])))
            print(f"{time.perf_counter() - start:.1f} seconds")
        '''
        print(PROGRAM)
        compile(PROGRAM, "threads.py", "exec")
        print("(the program is valid: copy it to your computer)")
        """),
        page('Common mistakes', [
            '**"It worked when I tested it."** Races depend on timing. Look for shared data that is changed, not for failures.',
            '**Check, then act, without a lock.** "If the seat is free, book it" has a gap between the check and the booking. Two people can slip through.',
            '**Forgetting to release a lock after an error.** Always use `with lock:`, which releases it for you.',
        ], '''
        seats = {"A1": None}

        def book(name):
            free = seats["A1"] is None       # check
            yield
            if free:
                seats["A1"] = name           # act, too late
                print(name, "has booked A1")

        def book_safely(name):
            # setdefault and similar single steps, or a lock, leave no gap
            if taken.setdefault("A1", name) == name:
                print(name, "has booked A1")
            else:
                print(name, "was too late")
            yield

        for booking, people in [(book, ("Ada", "Lin")), (book_safely, ("Ada", "Lin"))]:
            print(booking.__name__)
            taken = {}
            threads = [booking(name) for name in people]
            for _ in range(2):
                for thread in threads:
                    next(thread, None)
        '''),
    ], [
        corey('IEEhzQoKtQU', 'Threading, run code concurrently using the threading module'),
        corey('fKl2JW_qrso', 'Multiprocessing, run code in parallel'),
        docs('library/threading.html', 'threading'),
        docs('library/concurrent.futures.html', 'concurrent.futures'),
        docs('library/queue.html', 'queue'),
        rp('python-gil', 'What is the Python global interpreter lock (GIL)?'),
        rp('python-thread-lock', 'Python thread safety: using a lock and other techniques'),
        OSTEP,
    ], search='python threading race condition lock deadlock'),

    'Memory, files, and the environment': extra([
        page('Worked example: an LRU cache', [
            'An `OrderedDict` remembers the order of its entries. Moving an entry to the end when it is used keeps the oldest at the front, ready to be thrown out.',
            'We replay the same requests with different sizes. A little more memory can avoid a lot of slow disk reads, but only until the pages in regular use fit. They are called the **working set**.',
        ], '''
        from collections import OrderedDict

        class PageCache:
            def __init__(self, size):
                self.size, self.pages, self.faults = size, OrderedDict(), 0

            def read(self, page):
                if page in self.pages:
                    self.pages.move_to_end(page)
                    return
                self.faults += 1                        # load it from the slow disk
                if len(self.pages) == self.size:
                    self.pages.popitem(last=False)      # throw out the oldest
                self.pages[page] = True

        requests = [1, 2, 3, 1, 2, 4, 1, 2, 5, 1, 2, 3, 1, 2, 4] * 10
        for size in (1, 2, 3, 4, 5):
            cache = PageCache(size)
            for page in requests:
                cache.read(page)
            print(size, "pages of memory:", cache.faults, "slow reads of", len(requests))
        '''),
        page('Going deeper: what happens when you write a file', [
            '`file.write` usually does not reach the disk at once. Python collects data in a buffer, and the system keeps it in memory too. `flush()` empties the first, and `os.fsync()` forces the second. Databases do this for every transaction.',
            'What if the power fails halfway through? The safe way is to write to a **temporary file**, and then rename it. Renaming is atomic: others see either the old file or the new one, never half of it.',
            'Linux treats almost everything as a file: disks, devices, even information about processes in `/proc`. Each process has a limit on open files, so always close them, best with `with`.',
        ], '''
        import os
        from pathlib import Path

        def save_safely(path, text):
            temporary = Path(str(path) + ".tmp")
            with open(temporary, "w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, path)        # atomic: all or nothing

        save_safely("settings.txt", "theme=light")
        save_safely("settings.txt", "theme=dark")
        print(Path("settings.txt").read_text(encoding="utf-8"))
        print([path.name for path in Path(".").glob("settings*")])

        file = open("log.txt", "w", encoding="utf-8")
        file.write("hello")
        print("on disk before flush:", Path("log.txt").stat().st_size, "bytes")
        file.flush()
        print("on disk after flush: ", Path("log.txt").stat().st_size, "bytes")
        file.close()
        '''),
        page('Common mistakes', [
            '**`chmod 777` to make an error go away.** Now everybody can change the file. Find out which user needs which right.',
            '**Forgetting that environment variables are text.** `"0"` and `"False"` both count as true in an `if`.',
            '**Joining paths from user input.** `../../etc/passwd` climbs out of your folder. Check the final path.',
        ], '''
        from pathlib import PurePosixPath
        import posixpath

        debug = "False"
        print("debug is on" if debug else "debug is off", "<- wrong")
        print("debug is on" if debug.lower() in ("1", "true") else "debug is off")

        def safe_path(folder, name):
            path = posixpath.normpath(posixpath.join(folder, name))
            if not PurePosixPath(path).is_relative_to(folder):
                raise PermissionError(f"{name} leaves {folder}")
            return path

        print(safe_path("/srv/files", "cats/tom.jpg"))
        try:
            safe_path("/srv/files", "../../etc/passwd")
        except PermissionError as error:
            print("blocked:", error)
        '''),
    ], [
        video('Akamai Developers', 'ngJG6Ix5FR4', 'How to use chmod, manage file permissions in Linux'),
        corey('IolxqkL7cD8', 'Hiding passwords and secret keys in environment variables'),
        corey('yxa-DJuuTBI', 'Pathlib, the modern way to handle file paths'),
        docs('library/os.html#os.environ', 'os.environ'),
        docs('library/stat.html', 'stat'),
        rp('python-memory-management', 'Memory management in Python'),
        ('article', 'The Twelve-Factor App: store config in the environment', 'https://12factor.net/config'),
        OSTEP,
    ], search='virtual memory and linux file permissions explained'),

    'IP addresses, ports, and DNS': extra([
        page('Worked example: what is behind a URL?', [
            'Every part of a URL answers one question: which protocol, which computer, which program, which resource, and which details. If there is no port, the protocol decides.',
            'The part after `#` never reaches the server. Only the browser uses it.',
        ], '''
        from urllib.parse import parse_qs, urlsplit

        DEFAULT_PORTS = {"http": 80, "https": 443}

        def explain(url):
            parts = urlsplit(url)
            print(url)
            print("  protocol ", parts.scheme)
            print("  host     ", parts.hostname)
            print("  port     ", parts.port or DEFAULT_PORTS[parts.scheme])
            print("  path     ", parts.path or "/")
            print("  query    ", parse_qs(parts.query))
            print("  fragment ", parts.fragment or "(none)", "- stays in the browser")

        explain("https://shop.example/search?q=tea&page=2#results")
        explain("http://localhost:8000")
        '''),
        page('Going deeper: subnets, NAT, and routing', [
            'Is an address in the same network? The computer compares the first bits, using a **mask**. If they match, it sends the packet directly. If not, the packet goes to the **gateway**, usually your router.',
            'Your router has a single public address for the whole home. **NAT** writes that address on every outgoing packet, and remembers which device each answer belongs to. That is also why nobody can reach your laptop from outside without extra set-up.',
            'On the way, each router looks for the **most specific** network that contains the destination, and passes the packet on. Try `traceroute example.com` (`tracert` on Windows) to see every stop.',
        ], '''
        import ipaddress

        def bits(address):
            return f"{int(ipaddress.ip_address(address)):032b}"

        mask = ipaddress.ip_network("192.168.1.0/26").netmask
        print("mask   ", mask, bits(str(mask)))
        for address in ("192.168.1.20", "192.168.1.100"):
            network = int(ipaddress.ip_address(address)) & int(mask)
            print(address, "is in network", ipaddress.ip_address(network))

        ROUTES = {"0.0.0.0/0": "internet", "10.0.0.0/8": "office", "10.9.0.0/16": "data center"}

        def route(address):
            address = ipaddress.ip_address(address)
            matches = [ipaddress.ip_network(n) for n in ROUTES if address in ipaddress.ip_network(n)]
            return ROUTES[str(max(matches, key=lambda network: network.prefixlen))]

        print([route(address) for address in ("10.9.1.1", "10.1.1.1", "1.1.1.1")])
        '''),
        page('Common mistakes', [
            '**Listening on `127.0.0.1` inside a container or on a server**, and wondering why nobody can connect. Use `0.0.0.0` to accept connections from other computers.',
            '**Sorting or comparing addresses as text.** Convert them with `ipaddress` first.',
            '**Blaming the server when DNS is the problem.** Check with `nslookup example.com`. If the name cannot be resolved, the server was never asked.',
        ], '''
        import ipaddress

        addresses = ["10.0.0.9", "10.0.0.10", "9.0.0.1"]
        print(sorted(addresses), "<- as text")
        print(sorted(addresses, key=ipaddress.ip_address))

        for text in ("192.168.1.300", "2001:db8::1"):
            try:
                print(text, "is IPv" + str(ipaddress.ip_address(text).version))
            except ValueError:
                print(text, "is not a valid address")
        '''),
    ], [
        video('PowerCert Animated Videos', 'mpQZVYPuDGU', 'How a DNS server works'),
        video('PowerCert Animated Videos', 's_Ntt6eTn94', 'Subnet mask explained'),
        video('CrashCourse', '3QhU9jd03a0', 'Computer networks'),
        docs('library/ipaddress.html', 'ipaddress'),
        docs('library/urllib.parse.html', 'urllib.parse'),
        rp('python-ipaddress-module', 'Learn IP address concepts with Python’s ipaddress module'),
        fcc('qiQR5rTSshw', 'Computer networking course'),
    ], search='ip address subnet dns explained'),

    'Packets, TCP, and UDP': extra([
        page('Worked example: one request, layer by layer', [
            'Each layer adds its own header and knows nothing about the others. On the other side, each layer removes its header again and passes the rest upwards.',
            'For a tiny message, the headers are larger than the data. That is why it pays to send a few large messages instead of many small ones.',
        ], '''
        message = "GET / HTTP/1.1"

        layers = [
            ("TCP", {"from port": 51000, "to port": 443, "sequence": 0}, 20),
            ("IP", {"from": "192.168.1.20", "to": "203.0.113.7"}, 20),
            ("Ethernet", {"to": "the router"}, 18),
        ]
        size = len(message)
        print(f"HTTP      {size} bytes of data: {message}")
        for name, header, length in layers:
            size += length
            print(f"{name:<9} adds {length} bytes {header}")
        print("on the wire:", size, "bytes")
        '''),
        page('Going deeper: the window and congestion control', [
            'If TCP waited for a confirmation after every packet, a server 100 ms away could send only 10 packets a second. So it sends a whole **window** of packets before it has to wait.',
            'How large should the window be? TCP finds out by trying. It starts small and doubles (**slow start**), and when a packet is lost, it cuts the window in half. This is how millions of connections share the internet fairly.',
            'The practical lesson: a new connection starts slowly. Keeping connections open (`keep-alive`) and using servers near your users makes a big difference.',
        ], '''
        def simulate(packets, capacity, round_trip=100):
            window, sent, rounds = 1, 0, 0
            history = []
            threshold = float("inf")
            while sent < packets:
                rounds += 1
                history.append(window)
                if window > capacity:                # too much: packets are lost
                    sent += capacity
                    threshold = window // 2
                    window = threshold
                else:
                    sent += window
                    window = window * 2 if window < threshold else window + 1
            return history, rounds * round_trip

        history, milliseconds = simulate(packets=100, capacity=20)
        print("window per round:", history)
        print("with a growing window:", milliseconds, "ms")
        print("one packet at a time: ", 100 * 100, "ms")
        '''),
        page('Common mistakes', [
            '**Believing that TCP guarantees delivery.** If the network is down, you get an error or a long wait. Always set a **timeout**.',
            '**Sending a request again without thinking.** After a timeout, you do not know whether the server has handled it. A payment sent twice is a real problem. Give each request a unique ID, so that the server can recognise a repeat.',
            '**Mixing up speed and delay.** **Bandwidth** is how much fits through per second, and **latency** is how long one trip takes. A faster line does not make the server closer.',
        ], '''
        def load_time(files, size_mb, latency_ms, bandwidth_mbps):
            waiting = files * latency_ms / 1000
            sending = files * size_mb * 8 / bandwidth_mbps
            return f"{waiting + sending:.1f} s (waiting {waiting:.1f}, sending {sending:.1f})"

        print("100 small files, normal line: ", load_time(100, 0.01, 100, 50))
        print("100 small files, 10x the line:", load_time(100, 0.01, 100, 500))
        print("1 large file, normal line:    ", load_time(1, 1, 100, 50))

        processed = {}

        def pay(request_id, amount):
            if request_id not in processed:
                processed[request_id] = f"paid {amount}"
            return processed[request_id]

        print(pay("r1", 20), "|", pay("r1", 20), "| payments made:", len(processed))
        '''),
    ], [
        video('PowerCert Animated Videos', 'uwoD5YsGACg', 'TCP vs UDP comparison'),
        video('CodeAI', 'AYdF7b3nMto', 'The internet: packets, routing, and reliability'),
        video('Kunal Kushwaha', 'IPvYjXCsTg8', 'Computer networking full course, OSI model deep dive'),
        docs('library/socket.html', 'socket'),
        HPBN,
        BEEJ,
    ], search='tcp vs udp three way handshake explained'),

    'Sockets and protocols': extra([
        page('Worked example: a tiny key-value server', [
            'This is the heart of a server such as Redis: read a line, carry out the command, and answer. The protocol is plain text, with one command per line.',
            'The function `handle` takes text and returns text. It knows nothing about sockets, so it is easy to test. Only the outer loop deals with the network.',
        ], '''
        store = {}

        def handle(line):
            command, *rest = line.split(" ", 2)
            match command.upper(), rest:
                case "SET", [key, value]:
                    store[key] = value
                    return "+OK"
                case "GET", [key]:
                    return "$" + store[key] if key in store else "-NOT FOUND"
                case "DEL", [key]:
                    return "+OK" if store.pop(key, None) is not None else "-NOT FOUND"
                case _:
                    return f"-ERROR unknown command {command}"

        incoming = b"SET city Oslo in Norway\\nGET city\\nDEL city\\nGET city\\nFLY away\\n"
        for line in incoming.decode("utf-8").splitlines():
            print(f"{line:<26}-> {handle(line)}")
        '''),
        page('Going deeper: a real server for your own computer', [
            'This page prints a complete chat-style server and client. Save them as two files on your computer. Start the server in one terminal, and the client in another.',
            '`with socket.create_server(...)` does `bind` and `listen` for you. `accept` waits for a client and returns a new socket just for that client.',
            'This server handles one client at a time. Real servers use a thread or an `asyncio` task for each client, or wait for many sockets at once with the system call `epoll`, which is what `asyncio` does inside.',
        ], """
        SERVER = '''
        import socket

        with socket.create_server(("127.0.0.1", 9000)) as server:
            print("waiting on port 9000")
            while True:
                connection, address = server.accept()
                with connection, connection.makefile("rw", encoding="utf-8") as stream:
                    for line in stream:                  # makefile splits the stream into lines
                        stream.write("echo: " + line)
                        stream.flush()
        '''
        CLIENT = '''
        import socket

        with socket.create_connection(("127.0.0.1", 9000), timeout=5) as connection:
            connection.sendall("hello\\\\n".encode("utf-8"))
            print(connection.recv(1024).decode("utf-8"))
        '''
        for name, source in (("server.py", SERVER), ("client.py", CLIENT)):
            print("#", name, source)
            compile(source, name, "exec")
        """),
        page('Common mistakes', [
            '**Assuming one `recv` is one message.** It often works on your own computer, and fails on a real network.',
            '**Trusting the length that a client sends.** Somebody could claim 4 GB, and fill up your memory. Set a limit.',
            '**No timeout.** A client that connects and then says nothing blocks a simple server for ever. Use `connection.settimeout(10)`.',
        ], '''
        import struct

        LIMIT = 1_000_000

        def read_size(header):
            size, = struct.unpack(">I", header)
            if size > LIMIT:
                raise ValueError(f"message of {size:,} bytes is too large")
            return size

        print(read_size(struct.pack(">I", 500)))
        try:
            read_size(b"\\xff\\xff\\xff\\xff")
        except ValueError as error:
            print(error)

        # The byte order matters: both sides must agree.
        print(struct.pack(">I", 1), struct.pack("<I", 1), struct.unpack(">I", struct.pack("<I", 1))[0])
        '''),
    ], [
        video('CrashCourse', '3QhU9jd03a0', 'Computer networks'),
        docs('howto/sockets.html', 'socket programming guide'),
        docs('library/socket.html', 'socket'),
        docs('library/struct.html', 'struct'),
        rp('python-sockets', 'Socket programming in Python (guide)'),
        BEEJ,
    ], search='python socket programming tutorial'),
}

CHAPTERS = [OPERATING, NETWORK]
