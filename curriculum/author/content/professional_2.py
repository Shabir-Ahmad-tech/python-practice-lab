r"""Professional Python, second half: performance, async, design, and the capstone project."""

from dsl import blanks, chapter, choice, code, fix, lesson, order, predict, project, step

PERFORMANCE = chapter(
    'Performance',
    'Understand why code gets slow, pick the right data structure, and measure before you optimize.',
    [
        lesson(
            'Big-O: how code slows down',
            ['Describe growth with O(1), O(log n), O(n), and O(n²)', 'Spot hidden loops', 'Replace nested loops with a set or dictionary'],
            [
                '**Big-O** describes how the work grows as the input grows. Going through a list once is **O(n)**: twice the data, twice the work. A loop inside a loop is **O(n²)**: twice the data, *four* times the work.',
                'Looking something up in a dictionary or set is **O(1)** on average, however big it is. Binary search in sorted data is **O(log n)**: a million items need only about 20 steps.',
                'Watch for hidden loops. `x in some_list` goes through the list, so using it inside a loop makes O(n²). Turn the list into a set first.',
            ],
            '''
            def pairs_compared(n):
                steps = 0
                for i in range(n):
                    for j in range(i + 1, n):
                        steps += 1
                return steps

            def binary_steps(n):
                steps = 0
                while n > 0:
                    n //= 2
                    steps += 1
                return steps

            print("n      O(n)   O(n^2) pairs   O(log n)")
            for n in (10, 100, 1000):
                print(f"{n:<6} {n:<6} {pairs_compared(n):<14} {binary_steps(n)}")
            ''',
            [
                code('Find duplicates in one pass', [
                    step('Define `has_duplicates(items)` that returns `True` as soon as a value appears a second time. Remember the values in a set.',
                         ("call('has_duplicates', [1, 2, 1]) is True and call('has_duplicates', [1, 2, 3]) is False", 'seen = set(); for item in items: if item in seen: return True; seen.add(item)')),
                    step('It must look at each item only once and stop early.',
                         ("(lambda it: (call('has_duplicates', it), next(it))[1] == 9)(iter([1, 1, 9]))", 'Use a single for loop over items, and return inside it.')),
                    step('Define `first_repeat(items)` that returns the first value seen twice, or `None`.',
                         ("call('first_repeat', ['a', 'b', 'b', 'a']) == 'b' and call('first_repeat', ['a']) is None", 'The same loop, but return the item itself.')),
                    step('Print `first_repeat(ids)`.',
                         ("lines[-1] == '31'", 'print(first_repeat(ids))')),
                ], 'ids = [12, 31, 7, 31, 12]\n', '''
                ids = [12, 31, 7, 31, 12]

                def first_repeat(items):
                    seen = set()
                    for item in items:
                        if item in seen:
                            return item
                        seen.add(item)
                    return None

                def has_duplicates(items):
                    seen = set()
                    for item in items:
                        if item in seen:
                            return True
                        seen.add(item)
                    return False

                print(first_repeat(ids))
                '''),
                code('Two numbers that add up', [
                    step('Define `two_sum(numbers, target)` that returns the positions of two numbers that add up to `target`, as a tuple such as `(0, 2)`, or `None`.',
                         ("call('two_sum', [2, 7, 5], 7) == (0, 2) and call('two_sum', [1, 2], 10) is None", 'Keep a dictionary from each number to its position. For each number, look up target - number.'),
                         ("call('two_sum', [3, 3], 6) == (0, 1) and call('two_sum', [3, 1], 6) is None", 'Look up the partner before you store the current number.')),
                    step('Use only one loop.',
                         ("uses('For') and count(r'\\bfor\\b') == 1", 'A dictionary lookup replaces the inner loop.')),
                    step('Print the answer for `prices` and the target 100.',
                         ("lines[-1] == '(1, 3)'", 'print(two_sum(prices, 100))')),
                ], 'prices = [15, 40, 72, 60, 8]\n', '''
                prices = [15, 40, 72, 60, 8]

                def two_sum(numbers, target):
                    positions = {}
                    for index, number in enumerate(numbers):
                        partner = target - number
                        if partner in positions:
                            return positions[partner], index
                        positions[number] = index
                    return None

                print(two_sum(prices, 100))
                ''', hint='When you reach 60, ask: have I already seen 40? A dictionary answers that in one step.'),
                predict('''
                def work(n):
                    steps = 0
                    for a in range(n):
                        for b in range(n):
                            steps += 1
                    return steps

                print(work(20) // work(10))
                ''', '4', ['2', '10', '100'], 'O(n²): twice the input means four times the work.'),
                choice('names and banned are both long lists. What is slow about [n for n in names if n not in banned]?', 'Every "not in" goes through the banned list',
                       ['List comprehensions are always slow', 'names is copied every time', 'Nothing, it is O(n)'], 'Write banned = set(banned) first, and each check takes a single step.'),
            ], minutes=13),
        lesson(
            'Choosing data structures',
            ['Match list, dict, set, deque, and heap to a job', 'Use deque for queues', 'Get the top few items with heapq'],
            [
                'Most speed-ups come from choosing a better container, not from clever code. Ask which operation you do most: look up, add at the end, take from the front, or find the smallest.',
                'Taking from the front of a list (`pop(0)`) moves every other item along. `collections.deque` does it in one step with `popleft()`. With `maxlen=3` it keeps only the latest three items.',
                'A **heap** always knows its smallest item. `heapq.heappush` and `heapq.heappop` are O(log n), which is perfect for "most urgent first". `heapq.nlargest(3, items)` finds the top three without sorting everything.',
            ],
            '''
            import heapq
            from collections import deque

            queue = deque(["ada", "lin"])
            queue.append("sam")
            print(queue.popleft(), list(queue))

            latest = deque(maxlen=3)
            for reading in [5, 6, 7, 8]:
                latest.append(reading)
            print(list(latest))

            tasks = []
            heapq.heappush(tasks, (2, "write report"))
            heapq.heappush(tasks, (1, "fix outage"))
            heapq.heappush(tasks, (3, "water plants"))
            while tasks:
                print(heapq.heappop(tasks))
            print(heapq.nlargest(2, [4, 9, 1, 7]))
            ''',
            [
                blanks('A fair queue', [
                    step('Create the queue as a `deque`.',
                         ("calls('deque')", 'line = deque(["ada", "lin", "sam"])')),
                    step('Serve the person at the front and send them to the back, four times in total.',
                         ("lines == ['ada', 'lin', 'sam', 'ada', \"['lin', 'sam', 'ada']\"]", 'person = line.popleft(), then line.append(person)')),
                ], '''
                from collections import deque

                line = ____(["ada", "lin", "sam"])
                for _ in range(4):
                    person = line.____()
                    print(person)
                    line.____(person)
                print(list(line))
                ''', '''
                from collections import deque

                line = deque(["ada", "lin", "sam"])
                for _ in range(4):
                    person = line.popleft()
                    print(person)
                    line.append(person)
                print(list(line))
                '''),
                code('An emergency room', [
                    step('Define a class `Triage` with an empty list `heap`, and a method `arrive(name, urgency)` that pushes `(urgency, name)` with `heapq.heappush`.',
                         ("calls('heappush')", 'heapq.heappush(self.heap, (urgency, name))'),
                         ("(lambda t: (t.arrive('a', 5), t.arrive('b', 1), t.heap[0])[-1])(call('Triage')) == (1, 'b')", 'The smallest tuple, so the lowest number, is always at heap[0].')),
                    step('Add `next_patient()` that removes and returns the name of the most urgent patient (the lowest number), or `None` if nobody is waiting.',
                         ("(lambda t: (t.arrive('a', 5), t.arrive('b', 1), t.next_patient(), t.next_patient(), t.next_patient())[2:])(call('Triage')) == ('b', 'a', None)", 'if not self.heap: return None, then return heapq.heappop(self.heap)[1]')),
                    step('Add everyone in `arrivals`, then print the names in the order they are seen.',
                         ("lines[-3:] == ['Noor', 'Kai', 'Bo']", 'Call next_patient() once for each arrival and print the result.')),
                ], 'import heapq\n\narrivals = [("Bo", 4), ("Noor", 1), ("Kai", 2)]\n', '''
                import heapq

                arrivals = [("Bo", 4), ("Noor", 1), ("Kai", 2)]

                class Triage:
                    def __init__(self):
                        self.heap = []

                    def arrive(self, name, urgency):
                        heapq.heappush(self.heap, (urgency, name))

                    def next_patient(self):
                        if not self.heap:
                            return None
                        return heapq.heappop(self.heap)[1]

                room = Triage()
                for name, urgency in arrivals:
                    room.arrive(name, urgency)
                for _ in arrivals:
                    print(room.next_patient())
                '''),
                predict('''
                from collections import deque

                recent = deque([1, 2], maxlen=2)
                recent.append(3)
                recent.appendleft(0)
                print(list(recent))
                ''', '[0, 2]', ['[0, 1, 2, 3]', '[2, 3]', '[0, 3]'], 'Adding 3 pushes out 1. Adding 0 on the left pushes out 3.'),
                choice('You need to check thousands of times whether a word is in a fixed collection. Which type fits best?', 'set',
                       ['list', 'tuple', 'deque'], 'Looking something up in a set takes about the same time whatever its size.'),
            ], minutes=13),
        lesson(
            'Measuring and caching',
            ['Time code with perf_counter and timeit', 'Find the slow part before changing anything', 'Cache results with functools.cache'],
            [
                'Guesses about speed are often wrong, so **measure first**. `time.perf_counter()` before and after gives the seconds in between, and `timeit.timeit(func, number=1000)` runs a small piece many times.',
                'For a whole program, run `python -m cProfile -s cumtime app.py` on your computer. It lists where the time goes. Improve the biggest item and measure again.',
                'If a function is called again and again with the same arguments, **cache** it: `@functools.cache` remembers every answer. Use it only for functions whose result depends on nothing but their arguments. `lru_cache(maxsize=...)` limits the memory.',
            ],
            '''
            import functools
            import time

            calls = 0

            def fib(n):
                global calls
                calls += 1
                return n if n < 2 else fib(n - 1) + fib(n - 2)

            print(fib(18), "took", calls, "calls")

            @functools.cache
            def fast_fib(n):
                return n if n < 2 else fast_fib(n - 1) + fast_fib(n - 2)

            print(fast_fib(18), "took", fast_fib.cache_info().misses, "calls")

            start = time.perf_counter()
            fast_fib(200)
            print("under a second:", time.perf_counter() - start < 1)
            ''',
            [
                code('Count the ways up the stairs', [
                    step('You climb 1 or 2 steps at a time. Define `ways(n)` recursively: there is 1 way for `n` of 0 or 1, otherwise `ways(n - 1) + ways(n - 2)`.',
                         ("[call('ways', n) for n in range(6)] == [1, 1, 2, 3, 5, 8]", 'if n < 2: return 1, then return ways(n - 1) + ways(n - 2)')),
                    step('Add `@functools.cache`, so that large values are instant.',
                         ("hasattr(var('ways'), 'cache_info')", 'Put @functools.cache on the line above def ways(n):')),
                    step('Print `ways(60)`.',
                         ("'2504730781961' in lines", 'Add the cache first. Without it, ways(60) would take hours.')),
                ], '''
                import functools

                # Write ways(n), add the cache, and then print ways(60)
                ''', '''
                import functools

                @functools.cache
                def ways(n):
                    if n < 2:
                        return 1
                    return ways(n - 1) + ways(n - 2)

                print(ways(60))
                '''),
                code('A timing decorator', [
                    step('Define a decorator `timed` whose wrapper measures a call with `time.perf_counter()` and stores the seconds in `wrapper.seconds`.',
                         ("calls('perf_counter')", 'start = time.perf_counter(), call the function, then subtract.'),
                         ("(lambda f: (f(), f.seconds >= 0)[1])(var('timed')(lambda: 1))", 'Set wrapper.seconds after calling func.')),
                    step('The wrapper must pass on arguments and return the result.',
                         ("var('timed')(lambda a, b=1: a + b)(2, b=3) == 5", 'result = func(*args, **kwargs), and return result at the end.')),
                    step('Decorate `slow_sum(n)`, call it with 1000, and print the result and then whether `slow_sum.seconds < 5`.',
                         ("lines[-2:] == ['499500', 'True']", 'print(slow_sum(1000)) and print(slow_sum.seconds < 5)')),
                ], '''
                import functools
                import time

                # Write the timed decorator here


                def slow_sum(n):
                    total = 0
                    for i in range(n):
                        total += i
                    return total
                ''', '''
                import functools
                import time

                def timed(func):
                    @functools.wraps(func)
                    def wrapper(*args, **kwargs):
                        start = time.perf_counter()
                        result = func(*args, **kwargs)
                        wrapper.seconds = time.perf_counter() - start
                        return result
                    return wrapper

                @timed
                def slow_sum(n):
                    total = 0
                    for i in range(n):
                        total += i
                    return total

                print(slow_sum(1000))
                print(slow_sum.seconds < 5)
                '''),
                predict('''
                import functools

                @functools.cache
                def square(n):
                    print("working")
                    return n * n

                print(square(3) + square(3))
                ''', 'working\n18', ['working\nworking\n18', '18', 'working\n9'], 'The second call returns the stored answer without running the body.'),
                choice('Which function is safe to cache?', 'One that computes the distance between two points',
                       ['One that returns the current time', 'One that sends an email', 'One that reads a file that keeps changing'], 'Its result depends only on its arguments, and it has no side effects.'),
            ], minutes=12),
    ],
    [
        ('What does O(n) mean?', 'The work grows in step with the input', ['The work never changes', 'The work doubles with each item', 'The code takes n seconds'], 'Twice the data means about twice the work.'),
        ('What is the cost of looking up a key in a large dictionary?', 'O(1) on average', ['O(n)', 'O(n²)', 'O(log n)'], 'Hashing takes Python straight to the right place.'),
        ('What does this code print?', '25', ['10', '5', '20'], 'The inner loop runs 5 times for each of the 5 outer rounds.', 'steps = 0\nfor a in range(5):\n    for b in range(5):\n        steps += 1\nprint(steps)'),
        ('About how many steps does binary search need for a million sorted items?', '20', ['1,000', '500,000', '1,000,000'], 'Each step halves what is left, and 2 to the power of 20 is about a million.'),
        ('What does this code print?', 'a b', ['b a', 'c b', 'a c'], 'popleft takes items from the front, oldest first.', 'from collections import deque\nq = deque("abc")\nprint(q.popleft(), q.popleft())'),
        ('What does this code print?', '1', ['5', '3', '[1, 3, 5]'], 'heappop always returns the smallest item.', 'import heapq\nheap = []\nfor n in (5, 1, 3):\n    heapq.heappush(heap, n)\nprint(heapq.heappop(heap))'),
        ('Why avoid list.pop(0) on long lists?', 'All the other items have to move along by one', ['It removes the last item', 'It sorts the list', 'It raises an error'], 'A deque does the same job in one step.'),
        ('What does @functools.cache do?', 'Remembers the result for each set of arguments', ['Saves results to a file', 'Runs the function in the background', 'Limits how often you can call it'], 'Repeated calls return the stored answer.'),
        ('What does this code print?', '1', ['2', '3', '0'], 'Only the first call runs the body.', 'import functools\ncount = 0\n@functools.cache\ndef f(x):\n    global count\n    count += 1\n    return x\nf(1); f(1); f(1)\nprint(count)'),
        ('Your program is slow. What should you do first?', 'Measure where the time goes', ['Rewrite the longest function', 'Add a cache everywhere', 'Use shorter variable names'], 'A profiler often points to somewhere unexpected.'),
    ],
    [
        ('Fast lookups', 'banned = set(["x", "y"])\nprint([n for n in "axby" if n not in banned])', 'Turn a list into a set before checking "in" inside a loop.'),
        ('deque', 'from collections import deque\nq = deque([1, 2], maxlen=3)\nq.append(3)\nq.append(4)\nprint(q.popleft(), list(q))', 'Quick at both ends; maxlen keeps only the latest items.'),
        ('heapq', 'import heapq\nheap = [5, 1, 4]\nheapq.heapify(heap)\nprint(heapq.heappop(heap), heapq.nlargest(1, heap))', 'Smallest first. Store (priority, item) tuples.'),
        ('Cache', 'import functools\n@functools.cache\ndef cube(n):\n    return n ** 3\nprint(cube(3), cube(3), cube.cache_info().hits)', 'Only for functions without side effects.'),
        ('Measure', 'import timeit\nprint(timeit.timeit(lambda: sum(range(100)), number=10) >= 0)', 'For a whole program: python -m cProfile -s cumtime app.py'),
    ],
)

ASYNC = chapter(
    'Asynchronous Python',
    'Do many slow things at once, such as network requests, with async, await, and asyncio.',
    [
        lesson(
            'Coroutines and await',
            ['Write and await a coroutine', 'Run several at once with gather', 'Know which programs benefit from async'],
            [
                'A program that fetches 100 web pages mostly **waits**. With `asyncio`, it can start the next request while the others are still on their way.',
                '`async def` creates a **coroutine function**. Calling it only creates a coroutine; `await` runs it and gives you the result. While one coroutine waits, others can run.',
                '`await asyncio.gather(a(), b())` runs several at once and returns their results **in the order you passed them**, whichever finishes first.',
                'In this lab you can write `await` at the top level. In a file on your computer, put the code in `async def main():` and start it with `asyncio.run(main())`.',
            ],
            '''
            import asyncio
            import time

            async def fetch(name, seconds):
                print("start", name)
                await asyncio.sleep(seconds)   # stands in for a slow request
                print("done", name)
                return name.upper()

            began = time.perf_counter()
            results = await asyncio.gather(fetch("news", 0.2), fetch("mail", 0.1))
            print(results)
            print("faster than one by one:", time.perf_counter() - began < 0.3)
            ''',
            [
                blanks('Your first coroutine', [
                    step('Make `get_price` a coroutine that waits for the pretend request.',
                         ("uses('AsyncFunctionDef') and uses('Await')", 'Write async def, and await asyncio.sleep(0.01).')),
                    step('Await `get_price("tea")` and print the result.',
                         ("lines == ['tea costs 3']", 'price = await get_price("tea")')),
                ], '''
                import asyncio

                ____ def get_price(name):
                    ____ asyncio.sleep(0.01)
                    return len(name)

                price = ____ get_price("tea")
                print("tea costs", price)
                ''', '''
                import asyncio

                async def get_price(name):
                    await asyncio.sleep(0.01)
                    return len(name)

                price = await get_price("tea")
                print("tea costs", price)
                '''),
                code('Ask every shop at once', [
                    step('Write a coroutine `ask(shop)` that awaits `asyncio.sleep(DELAYS[shop])`, adds the shop to the list `finished`, and returns `PRICES[shop]`.',
                         ("__import__('inspect').iscoroutinefunction(var('ask'))", 'async def ask(shop):')),
                    step('Run `ask` for all the shops in `PRICES` at the same time with `asyncio.gather`, and store the results in `prices`.',
                         ("calls('gather') and list(var('prices')) == [12, 9, 11]", 'prices = await asyncio.gather(*(ask(shop) for shop in PRICES))'),
                         ("var('finished') == ['B', 'C', 'A']", 'If the order is A, B, C, the shops were asked one after the other.')),
                    step('Print the cheapest price.',
                         ("lines[-1] == '9'", 'print(min(prices))')),
                ], '''
                import asyncio

                DELAYS = {"A": 0.15, "B": 0.01, "C": 0.08}
                PRICES = {"A": 12, "B": 9, "C": 11}
                finished = []
                ''', '''
                import asyncio

                DELAYS = {"A": 0.15, "B": 0.01, "C": 0.08}
                PRICES = {"A": 12, "B": 9, "C": 11}
                finished = []

                async def ask(shop):
                    await asyncio.sleep(DELAYS[shop])
                    finished.append(shop)
                    return PRICES[shop]

                prices = await asyncio.gather(*(ask(shop) for shop in PRICES))
                print(min(prices))
                '''),
                predict('''
                import asyncio

                async def job(name, wait):
                    await asyncio.sleep(wait)
                    print(name)
                    return name

                print(await asyncio.gather(job("slow", 0.1), job("quick", 0.01)))
                ''', "quick\nslow\n['slow', 'quick']", ["slow\nquick\n['slow', 'quick']", "quick\nslow\n['quick', 'slow']", "['slow', 'quick']"], 'They finish in their own order, but gather returns results in the order you passed them.'),
                choice('Which program gains the most from asyncio?', 'One that calls 200 web services',
                       ['One that multiplies large matrices', 'One that sorts a list', 'One that prints a short report'], 'Async helps while a program is waiting, not while it is calculating.'),
            ], minutes=13),
        lesson(
            'Tasks, timeouts, and errors',
            ['Start work in the background with create_task', 'Give up after a time limit', 'Handle errors from several tasks'],
            [
                '`asyncio.create_task(work())` starts a coroutine straight away in the background. You carry on with something else and `await` the task when you need its result.',
                'Never wait forever. `async with asyncio.timeout(2):` raises `TimeoutError` if the block takes longer than 2 seconds. `asyncio.wait_for(work(), 2)` does the same for one coroutine.',
                'By default, the first error in `gather` is raised and you lose the other results. With `return_exceptions=True`, errors come back in the list next to the results, so that you can deal with each one.',
            ],
            '''
            import asyncio

            async def load(name, seconds):
                await asyncio.sleep(seconds)
                if name == "ads":
                    raise ConnectionError("ads are down")
                return f"{name} ready"

            task = asyncio.create_task(load("menu", 0.05))
            print("doing other work")
            print(await task)

            try:
                async with asyncio.timeout(0.05):
                    await load("video", 5)
            except TimeoutError:
                print("video took too long")

            results = await asyncio.gather(load("news", 0.01), load("ads", 0.01), return_exceptions=True)
            for result in results:
                print("problem:" if isinstance(result, Exception) else "ok:", result)
            ''',
            [
                code('Fall back when it is slow', [
                    step('Write a coroutine `with_fallback(work, seconds, fallback)` that awaits `work`, but returns `fallback` if it takes longer than `seconds`.',
                         ("calls('timeout') or calls('wait_for')", 'async with asyncio.timeout(seconds): return await work'),
                         (r"has(r'except\s+(asyncio\.)?TimeoutError')", 'Catch TimeoutError and return the fallback.')),
                    step('Print the result for `weather(0.01)` and then for `weather(5)`, each with a limit of 0.1 seconds and the fallback `"unknown"`.',
                         ("lines == ['sunny', 'unknown']", 'print(await with_fallback(weather(0.01), 0.1, "unknown"))')),
                ], '''
                import asyncio

                async def weather(delay):
                    await asyncio.sleep(delay)
                    return "sunny"
                ''', '''
                import asyncio

                async def weather(delay):
                    await asyncio.sleep(delay)
                    return "sunny"

                async def with_fallback(work, seconds, fallback):
                    try:
                        async with asyncio.timeout(seconds):
                            return await work
                    except TimeoutError:
                        return fallback

                print(await with_fallback(weather(0.01), 0.1, "unknown"))
                print(await with_fallback(weather(5), 0.1, "unknown"))
                '''),
                fix('One failure loses everything', [
                    step('One bad page makes the whole program fail. Change the `gather` call so that errors are returned together with the results.',
                         ("len(var('results', [])) == 3", 'Add return_exceptions=True to asyncio.gather.')),
                    step('Print the two good results and then `1 failed`.',
                         ("lines == ['home', 'about', '1 failed']", 'The loop in the starter already handles exceptions in the list.')),
                ], '''
                import asyncio

                async def fetch(page):
                    await asyncio.sleep(0.01)
                    if page == "broken":
                        raise ConnectionError(page)
                    return page

                results = await asyncio.gather(fetch("home"), fetch("broken"), fetch("about"))
                failed = 0
                for result in results:
                    if isinstance(result, Exception):
                        failed += 1
                    else:
                        print(result)
                print(failed, "failed")
                ''', '''
                import asyncio

                async def fetch(page):
                    await asyncio.sleep(0.01)
                    if page == "broken":
                        raise ConnectionError(page)
                    return page

                results = await asyncio.gather(fetch("home"), fetch("broken"), fetch("about"), return_exceptions=True)
                failed = 0
                for result in results:
                    if isinstance(result, Exception):
                        failed += 1
                    else:
                        print(result)
                print(failed, "failed")
                '''),
                predict('''
                import asyncio

                async def work():
                    print("working")

                task = asyncio.create_task(work())
                print("created")
                await task
                print("finished")
                ''', 'created\nworking\nfinished', ['working\ncreated\nfinished', 'created\nfinished\nworking', 'created\nfinished'], 'The task gets its first chance to run when the main code awaits something.'),
                choice('What happens if you call a coroutine function without await or create_task?', 'Its body never runs',
                       ['It runs in the background', 'It runs immediately', 'It raises a SyntaxError'], 'You only get a coroutine object. Python warns that it "was never awaited".'),
            ], minutes=13),
        lesson(
            'Limits and queues',
            ['Limit how many tasks run at once with a semaphore', 'Share work between workers with a queue', 'Avoid blocking the event loop'],
            [
                'Sending 1,000 requests at once can overload a server, and get you blocked. An `asyncio.Semaphore(5)` lets only five tasks into an `async with` block at a time.',
                'With an `asyncio.Queue`, **producers** put work in and **workers** take it out. `await queue.join()` waits until every item has been marked with `queue.task_done()`.',
                'All coroutines share one thread. If one calls `time.sleep(5)` or runs a long calculation, **everything** stops. Use `await asyncio.sleep(...)`, or on your computer `await asyncio.to_thread(slow_function)`.',
            ],
            '''
            import asyncio

            async def worker(name, queue, results):
                while True:
                    url = await queue.get()
                    await asyncio.sleep(0.01)
                    results.append(f"{name} fetched {url}")
                    queue.task_done()

            queue = asyncio.Queue()
            for page in ["home", "news", "about", "jobs"]:
                queue.put_nowait(page)

            results = []
            workers = [asyncio.create_task(worker(f"w{n}", queue, results)) for n in (1, 2)]
            await queue.join()
            for task in workers:
                task.cancel()
            print(*results, sep="\\n")
            ''',
            [
                code('Two at a time', [
                    step('Create a semaphore `limit` that lets two tasks in at once.',
                         ("type(var('limit')).__name__ == 'Semaphore'", 'limit = asyncio.Semaphore(2)')),
                    step('Write a coroutine `download(name)` that wraps its work in `async with limit:`. Inside, call `enter()`, await `asyncio.sleep(0.01)`, call `leave()`, and return the name.',
                         ("uses('AsyncWith')", 'async with limit: and then the four steps inside it.')),
                    step('Download all the `files` with `gather` and print `busiest`, the largest number that ran at the same time.',
                         ("calls('gather') and lines[-1] == '2'", 'await asyncio.gather(*(download(f) for f in files)), then print(busiest)')),
                ], '''
                import asyncio

                files = ["a", "b", "c", "d", "e"]
                running = busiest = 0

                def enter():
                    global running, busiest
                    running += 1
                    busiest = max(busiest, running)

                def leave():
                    global running
                    running -= 1
                ''', '''
                import asyncio

                files = ["a", "b", "c", "d", "e"]
                running = busiest = 0

                def enter():
                    global running, busiest
                    running += 1
                    busiest = max(busiest, running)

                def leave():
                    global running
                    running -= 1

                limit = asyncio.Semaphore(2)

                async def download(name):
                    async with limit:
                        enter()
                        await asyncio.sleep(0.01)
                        leave()
                        return name

                await asyncio.gather(*(download(name) for name in files))
                print(busiest)
                ''', hint='Without the semaphore, all five downloads would run at the same time and busiest would be 5.'),
                order('Arrange the program so that the worker handles both items before it is cancelled.', '''
                import asyncio
                async def worker(queue):
                    while True:
                        print("got", await queue.get())
                        queue.task_done()
                queue = asyncio.Queue()
                queue.put_nowait("a"); queue.put_nowait("b")
                task = asyncio.create_task(worker(queue))
                await queue.join()
                task.cancel()
                ''', 'Create the queue and fill it, start the worker, wait for the queue to be finished, and then stop the worker.'),
                choice('Inside a coroutine, what is wrong with time.sleep(5)?', 'It blocks every other coroutine for 5 seconds',
                       ['It is not allowed in async code', 'It sleeps for 5 milliseconds', 'It cancels the other tasks'], 'Use await asyncio.sleep(5), which lets the others run.'),
            ], minutes=13),
    ],
    [
        ('What does calling a coroutine function return?', 'A coroutine object that has not run yet', ['Its result', 'A thread', 'None'], 'Await it, or turn it into a task, to run it.'),
        ('Where can you use await in a normal Python file?', 'Inside an async def function', ['Anywhere', 'Only inside classes', 'Only at the top of the file'], 'Start the program with asyncio.run(main()).'),
        ('What does this code print?', '[1, 2]', ['[2, 1]', '(1, 2)', '3'], 'gather keeps the order in which you passed the coroutines.', 'import asyncio\nasync def give(x, wait):\n    await asyncio.sleep(wait)\n    return x\nprint(await asyncio.gather(give(1, 0.03), give(2, 0.001)))'),
        ('Three requests take 1 second each. About how long do they take with gather?', '1 second', ['3 seconds', '0 seconds', '9 seconds'], 'They all wait at the same time.'),
        ('What kind of work does asyncio speed up?', 'Waiting for networks, files, and databases', ['Heavy calculations', 'Sorting', 'Importing modules'], 'Calculations keep the single thread busy.'),
        ('What does this code print?', 'too slow', ['done', 'None', 'An error'], 'The time limit is shorter than the sleep.', 'import asyncio\ntry:\n    async with asyncio.timeout(0.01):\n        await asyncio.sleep(1)\n        print("done")\nexcept TimeoutError:\n    print("too slow")'),
        ('What does gather(..., return_exceptions=True) do?', 'Puts errors in the result list instead of raising them', ['Ignores failed tasks completely', 'Retries failed tasks', 'Raises all the errors at the end'], 'Check each result with isinstance(result, Exception).'),
        ('What is an asyncio.Semaphore(3) for?', 'Letting at most 3 tasks into a block at once', ['Running a task 3 times', 'Waiting 3 seconds', 'Creating 3 threads'], 'It protects a server from too many requests at once.'),
        ('What does this code print?', 'ValueError', ['ok', 'None', 'error'], 'The error is returned as a value in the list.', 'import asyncio\nasync def bad():\n    raise ValueError("x")\nresults = await asyncio.gather(bad(), return_exceptions=True)\nprint(type(results[0]).__name__)'),
        ('What does "await queue.join()" wait for?', 'Every item to be marked with task_done()', ['The queue to be created', 'A new item to arrive', 'All workers to be cancelled'], 'After that it is safe to stop the workers.'),
    ],
    [
        ('Coroutine', 'import asyncio\nasync def hello():\n    await asyncio.sleep(0)\n    return "hi"\nprint(await hello())', 'In a file: asyncio.run(main())'),
        ('gather', 'import asyncio\nasync def double(n):\n    await asyncio.sleep(0)\n    return n * 2\nprint(await asyncio.gather(double(1), double(2)))', 'Runs them together; results keep their order.'),
        ('Timeout', 'import asyncio\ntry:\n    await asyncio.wait_for(asyncio.sleep(1), 0.01)\nexcept TimeoutError:\n    print("gave up")', 'Or use: async with asyncio.timeout(seconds)'),
        ('Semaphore', 'import asyncio\nlimit = asyncio.Semaphore(2)\nasync def job(n):\n    async with limit:\n        await asyncio.sleep(0)\n        return n\nprint(await asyncio.gather(job(1), job(2), job(3)))', 'At most two at a time.'),
    ],
)

DESIGN = chapter(
    'Design and packaging',
    'Structure programs that are easy to change, and turn your code into an installable project.',
    [
        lesson(
            'Dependency injection and protocols',
            ['Pass in what a class needs', 'Describe what you need with a Protocol', 'Choose between Protocol and abstract base class'],
            [
                'A class that creates its own database or email client is tied to it for ever. Pass these **dependencies** in through `__init__`, and you can swap them without touching the class. This is **dependency injection**.',
                'A `typing.Protocol` describes the methods you need, without saying who provides them. Any class with matching methods fits. It does not have to inherit from anything. This is duck typing with type hints.',
                'An **abstract base class** (`ABC`) is stricter: subclasses must inherit from it, and Python refuses to create an object until every `@abstractmethod` has been written.',
            ],
            '''
            from abc import ABC, abstractmethod
            from typing import Protocol

            class Storage(Protocol):
                def save(self, key: str, value: str) -> None: ...
                def load(self, key: str) -> str | None: ...

            class MemoryStorage:
                def __init__(self):
                    self.data = {}

                def save(self, key, value):
                    self.data[key] = value

                def load(self, key):
                    return self.data.get(key)

            class Notebook:
                def __init__(self, storage: Storage):
                    self.storage = storage

                def write(self, title, text):
                    self.storage.save(title.lower(), text)

                def read(self, title):
                    return self.storage.load(title.lower()) or "(empty)"

            notes = Notebook(MemoryStorage())
            notes.write("Ideas", "learn asyncio")
            print(notes.read("IDEAS"), notes.read("todo"))

            class Exporter(ABC):
                @abstractmethod
                def export(self, data): ...

            try:
                Exporter()
            except TypeError:
                print("Exporter is abstract")
            ''',
            [
                fix('Free the report from its sender', [
                    step('`Report` creates its own `EmailSender`, so it cannot be used without email. Make it receive a `sender` in `__init__`.',
                         ("(lambda box: (call('Report', type('S', (), {'send': lambda self, text: box.append(text)})()).publish(3), len(box))[1])([]) == 1", 'def __init__(self, sender): self.sender = sender')),
                    step('Write a class `ConsoleSender` whose `send(text)` prints `console: TEXT`.',
                         ("hasattr(var('ConsoleSender'), 'send') and lines[-1:] == ['console: 3 new users']", 'class ConsoleSender: def send(self, text): print("console:", text)')),
                    step('Publish a report for 3 users with a `ConsoleSender`.',
                         ("lines == ['console: 3 new users']", 'Report(ConsoleSender()).publish(3)')),
                ], '''
                class EmailSender:
                    def send(self, text):
                        raise ConnectionError("no mail server here")

                class Report:
                    def __init__(self):
                        self.sender = EmailSender()

                    def publish(self, users):
                        self.sender.send(f"{users} new users")

                Report().publish(3)
                ''', '''
                class ConsoleSender:
                    def send(self, text):
                        print("console:", text)

                class Report:
                    def __init__(self, sender):
                        self.sender = sender

                    def publish(self, users):
                        self.sender.send(f"{users} new users")

                Report(ConsoleSender()).publish(3)
                '''),
                code('A shape contract', [
                    step('Define an abstract base class `Shape` with an abstract method `area()`.',
                         ("'area' in getattr(var('Shape'), '__abstractmethods__', ())", 'class Shape(ABC): with @abstractmethod above def area(self): ...')),
                    step('Add a normal method `describe()` to `Shape` that returns text such as `Square: 9`, made from the class name and the area.',
                         ("calls('type') or has(r'__class__')", 'return f"{type(self).__name__}: {self.area()}"')),
                    step('Write `Square(side)` and `Rectangle(width, height)`, which inherit from `Shape`.',
                         ("call('Square', 3).describe() == 'Square: 9' and call('Rectangle', 2, 5).describe() == 'Rectangle: 10'", 'Each subclass needs only __init__ and area(). It gets describe() from Shape.')),
                    step('Print the description of a `Square(3)` and a `Rectangle(2, 5)`.',
                         ("lines[-2:] == ['Square: 9', 'Rectangle: 10']", 'for shape in [Square(3), Rectangle(2, 5)]: print(shape.describe())')),
                ], 'from abc import ABC, abstractmethod\n\n# Write Shape, Square, and Rectangle\n', '''
                from abc import ABC, abstractmethod

                class Shape(ABC):
                    @abstractmethod
                    def area(self): ...

                    def describe(self):
                        return f"{type(self).__name__}: {self.area()}"

                class Square(Shape):
                    def __init__(self, side):
                        self.side = side

                    def area(self):
                        return self.side ** 2

                class Rectangle(Shape):
                    def __init__(self, width, height):
                        self.width, self.height = width, height

                    def area(self):
                        return self.width * self.height

                for shape in [Square(3), Rectangle(2, 5)]:
                    print(shape.describe())
                '''),
                choice('What must a class do to satisfy a Protocol?', 'Have the methods that the protocol describes',
                       ['Inherit from the protocol', 'Register itself with Python', 'Use @abstractmethod'], 'Protocols are about what an object can do, not about what it inherits from.'),
            ], minutes=13),
        lesson(
            'Strategies, registries, and events',
            ['Replace long if/elif chains with a dictionary of strategies', 'Register plug-ins with a decorator', 'Let parts of a program talk through events'],
            [
                'When behaviour depends on a kind (`"standard"`, `"express"`, …), a long `if`/`elif` chain grows with every new kind. Put each behaviour in its own function and choose from a dictionary. This is the **strategy** pattern.',
                'A decorator can fill in that dictionary for you: `@register("express")` above a function adds it to the **registry**. A new feature becomes one new function, and existing code stays as it is.',
                'With **events**, one part announces "order placed" and others react, such as an email or the stock count. The part that announces does not know who is listening, so you can add and remove listeners freely.',
            ],
            '''
            SHIPPING = {}

            def register(name):
                def decorator(func):
                    SHIPPING[name] = func
                    return func
                return decorator

            @register("standard")
            def standard(weight):
                return 5

            @register("express")
            def express(weight):
                return 10 + 2 * weight

            for name, cost in SHIPPING.items():
                print(name, cost(3))

            class Events:
                def __init__(self):
                    self.listeners = {}

                def on(self, event, listener):
                    self.listeners.setdefault(event, []).append(listener)

                def emit(self, event, **data):
                    for listener in self.listeners.get(event, []):
                        listener(**data)

            events = Events()
            events.on("order", lambda item: print("email about", item))
            events.on("order", lambda item: print("reserve one", item))
            events.emit("order", item="mug")
            ''',
            [
                code('Discounts without if/elif', [
                    step('Define `register(name)`, a decorator that stores a function in `DISCOUNTS` under that name and returns the function.',
                         ("(lambda f: (var('register')('tmp')(f) is f, var('DISCOUNTS').pop('tmp', None) is f))(lambda p: p) == (True, True)", 'It has the same shape as register in the example.')),
                    step('Register `"student"` (20% off) and `"member"` (5 off, but never below 0).',
                         ("var('DISCOUNTS')['student'](50) == 40 and var('DISCOUNTS')['member'](50) == 45 and var('DISCOUNTS')['member'](3) == 0", 'student: price * 0.8, member: max(price - 5, 0)')),
                    step('Define `price_for(kind, price)` that applies the matching discount. An unknown kind pays the full price.',
                         ("call('price_for', 'student', 10) == 8 and call('price_for', 'alien', 10) == 10", 'DISCOUNTS.get(kind, lambda price: price)(price)'),
                         ("not has(r'\\bif\\b')", 'Use a dictionary lookup instead of if.')),
                    step('Print the price of a 50 ticket for every kind in `visitors`.',
                         ("lines[-3:] == ['student 40.0', 'member 45', 'guest 50']", 'for kind in visitors: print(kind, price_for(kind, 50))')),
                ], 'DISCOUNTS = {}\nvisitors = ["student", "member", "guest"]\n', '''
                DISCOUNTS = {}
                visitors = ["student", "member", "guest"]

                def register(name):
                    def decorator(func):
                        DISCOUNTS[name] = func
                        return func
                    return decorator

                @register("student")
                def student(price):
                    return price * 0.8

                @register("member")
                def member(price):
                    return max(price - 5, 0)

                def price_for(kind, price):
                    return DISCOUNTS.get(kind, lambda price: price)(price)

                for kind in visitors:
                    print(kind, price_for(kind, 50))
                '''),
                code('React to new orders', [
                    step('Define a class `Events` with `on(event, listener)` and `emit(event, **data)`, where `emit` calls every listener for that event in order.',
                         ("(lambda e, box: (e.on('x', lambda n: box.append(n)), e.on('x', lambda n: box.append(n * 2)), e.emit('x', n=3), box)[-1])(call('Events'), []) == [3, 6]", 'Keep a dictionary from each event name to a list of functions.')),
                    step('Emitting an event that nobody listens to must do nothing.',
                         ("call('Events').emit('nothing', a=1) is None", 'self.listeners.get(event, []) avoids a KeyError.')),
                    step('Add two listeners for `"sold"`: one takes the quantity away from `stock`, the other adds the total to `revenue`. Then emit the two sales in `sales`.',
                         ("var('stock') == {'mug': 7, 'pen': 4} and var('revenue') == [16, 2]", 'for item, quantity, total in sales: events.emit("sold", item=item, quantity=quantity, total=total)')),
                    step('Print `stock` and then the sum of `revenue`.',
                         ("lines[-2:] == [\"{'mug': 7, 'pen': 4}\", '18']", 'print(stock) and print(sum(revenue))')),
                ], '''
                stock = {"mug": 9, "pen": 5}
                revenue = []
                sales = [("mug", 2, 16), ("pen", 1, 2)]
                ''', '''
                stock = {"mug": 9, "pen": 5}
                revenue = []
                sales = [("mug", 2, 16), ("pen", 1, 2)]

                class Events:
                    def __init__(self):
                        self.listeners = {}

                    def on(self, event, listener):
                        self.listeners.setdefault(event, []).append(listener)

                    def emit(self, event, **data):
                        for listener in self.listeners.get(event, []):
                            listener(**data)

                def reduce_stock(item, quantity, total):
                    stock[item] -= quantity

                def add_revenue(item, quantity, total):
                    revenue.append(total)

                events = Events()
                events.on("sold", reduce_stock)
                events.on("sold", add_revenue)
                for item, quantity, total in sales:
                    events.emit("sold", item=item, quantity=quantity, total=total)
                print(stock)
                print(sum(revenue))
                '''),
                choice('You need to add a new export format to a program that uses a registry. What do you change?', 'Add one new registered function',
                       ['Every place that exports something', 'The registry decorator', 'The main if/elif chain'], 'Existing code finds the new function by its name.'),
            ], minutes=14),
        lesson(
            'Projects, environments, and packaging',
            ['Lay out a project with modules and packages', 'Keep dependencies apart with a virtual environment', 'Describe your project in pyproject.toml'],
            [
                'As programs grow, split them up. A **module** is one `.py` file, and a **package** is a folder of modules. Code under `if __name__ == "__main__":` runs only when the file is started directly, not when it is imported.',
                'Give each project its own **virtual environment**, so that their libraries cannot clash: `python -m venv .venv`, activate it, and then `pip install ...`.',
                'The file `pyproject.toml` holds your project’s name, version, and dependencies. With it, `pip install -e .` installs your own project while you keep working on it.',
                'The example reads such a file with `tomllib`. A typical layout is `src/shoplist/`, `tests/`, `README.md`, and `pyproject.toml`.',
            ],
            '''
            import tomllib

            PYPROJECT = """
            [project]
            name = "shoplist"
            version = "0.2.0"
            requires-python = ">=3.11"
            dependencies = ["rich>=13", "httpx"]

            [project.scripts]
            shoplist = "shoplist.cli:main"
            """

            project = tomllib.loads(PYPROJECT)["project"]
            print(project["name"], project["version"])
            print("needs", ", ".join(project["dependencies"]))
            for command, target in project["scripts"].items():
                module, _, function = target.partition(":")
                print(f"typing {command!r} runs {function}() in {module}")

            def main():
                print("started directly")

            if __name__ == "__main__":
                main()
            ''',
            [
                code('Check a project file', [
                    step('Define `check(text)` that reads TOML text with `tomllib.loads` and returns a list of the names in `REQUIRED` that are missing from its `[project]` table.',
                         ("call('check', '[project]\\nname = \"x\"') == ['version', 'description']", 'project = tomllib.loads(text).get("project", {}), then [key for key in REQUIRED if key not in project]'),
                         ("call('check', '') == ['name', 'version', 'description']", 'Use .get("project", {}) so that a missing table does not crash.')),
                    step('Define `bump(version)` that raises the last number: `"1.4.9"` becomes `"1.4.10"`.',
                         ("call('bump', '1.4.9') == '1.4.10' and call('bump', '0.2.0') == '0.2.1'", 'major, minor, patch = version.split("."), then int(patch) + 1')),
                    step('Print what is missing from `TEXT`, and then the bumped version.',
                         ("lines[-2:] == [\"['description']\", '0.2.1']", 'print(check(TEXT)) and print(bump(tomllib.loads(TEXT)["project"]["version"]))')),
                ], '''
                import tomllib

                REQUIRED = ["name", "version", "description"]
                TEXT = '[project]\\nname = "shoplist"\\nversion = "0.2.0"'
                ''', '''
                import tomllib

                REQUIRED = ["name", "version", "description"]
                TEXT = '[project]\\nname = "shoplist"\\nversion = "0.2.0"'

                def check(text):
                    project = tomllib.loads(text).get("project", {})
                    return [key for key in REQUIRED if key not in project]

                def bump(version):
                    major, minor, patch = version.split(".")
                    return f"{major}.{minor}.{int(patch) + 1}"

                print(check(TEXT))
                print(bump(tomllib.loads(TEXT)["project"]["version"]))
                '''),
                code('Write and import your own module', [
                    step('Write a file `greetings.py` that contains the code in `SOURCE`.',
                         ("__import__('os').path.exists('greetings.py')", 'Path("greetings.py").write_text(SOURCE)')),
                    step('Import `greet` from your new module and print `greet("Ada")`.',
                         ("uses('ImportFrom') and 'Hello, Ada!' in lines", 'from greetings import greet')),
                    step('Check that the line `running as a script` is not printed when you import the module.',
                         ("'Hello, Ada!' in lines and 'running as a script' not in lines", 'The code under if __name__ == "__main__" is skipped on import.')),
                ], """
import importlib
import sys
from pathlib import Path

sys.path.insert(0, ".")      # look for modules in this folder
sys.modules.pop("greetings", None)
importlib.invalidate_caches()  # forget earlier runs
SOURCE = '''
def greet(name):
    return f"Hello, {name}!"

if __name__ == "__main__":
    print("running as a script")
'''
""", """
import importlib
import sys
from pathlib import Path

sys.path.insert(0, ".")      # look for modules in this folder
sys.modules.pop("greetings", None)
importlib.invalidate_caches()  # forget earlier runs
SOURCE = '''
def greet(name):
    return f"Hello, {name}!"

if __name__ == "__main__":
    print("running as a script")
'''
Path("greetings.py").write_text(SOURCE)

from greetings import greet

print(greet("Ada"))
"""),
                choice('Why does each project get its own virtual environment?', 'So that projects can use different versions of the same library',
                       ['To make Python faster', 'To hide the source code', 'Because pip only works once per computer'], 'One project can stay on version 1 of a library while another uses version 2.'),
            ], minutes=13),
    ],
    [
        ('What is dependency injection?', 'Passing an object the things it needs instead of letting it create them', ['Installing packages with pip', 'Importing modules inside functions', 'Inheriting from several classes'], 'It makes parts easy to swap and to test.'),
        ('How does a class satisfy a typing.Protocol?', 'By having the methods it describes', ['By inheriting from it', 'By calling super()', 'By being registered'], 'This is called structural typing.'),
        ('What does this code print?', 'TypeError', ['ok', 'None', 'A'], 'You cannot create an object while an abstract method is missing.', 'from abc import ABC, abstractmethod\nclass A(ABC):\n    @abstractmethod\n    def run(self): ...\ntry:\n    A()\n    print("ok")\nexcept TypeError:\n    print("TypeError")'),
        ('What does this code print?', '12', ['7', '34', 'mul'], 'The dictionary maps a name to the function to run.', 'ops = {"add": lambda a, b: a + b, "mul": lambda a, b: a * b}\nprint(ops["mul"](3, 4))'),
        ('What is the main benefit of a registry?', 'New features can be added without changing existing code', ['The code runs faster', 'Functions need no names', 'It replaces tests'], 'Each new feature registers itself.'),
        ('In an event system, what does the code that emits an event know about its listeners?', 'Nothing', ['Their names', 'How many there are', 'What they return'], 'That is why listeners can come and go freely.'),
        ('What does this code print?', "['a1', 'b1']", ["['a1']", "['b1', 'a1']", '[]'], 'Both listeners are called, in the order they were added.', 'log = []\nlisteners = [lambda n: log.append(f"a{n}"), lambda n: log.append(f"b{n}")]\nfor listener in listeners:\n    listener(1)\nprint(log)'),
        ('When does code under if __name__ == "__main__": run?', 'When the file is started directly', ['Every time the file is imported', 'Only during tests', 'When the program ends'], 'On import, __name__ is the module’s name instead.'),
        ('Which command creates a virtual environment?', 'python -m venv .venv', ['pip install venv', 'python .venv', 'venv --new'], 'Then activate it and install what you need.'),
        ('Where do a modern project’s name, version, and dependencies go?', 'pyproject.toml', ['README.md', '__init__.py', 'main.py'], 'Tools such as pip read this file.'),
    ],
    [
        ('Inject dependencies', 'class Report:\n    def __init__(self, send):\n        self.send = send\n    def run(self):\n        self.send("done")\nReport(print).run()', 'Pass in print, a real sender, or a fake.'),
        ('Protocol', 'from typing import Protocol\nclass Sender(Protocol):\n    def send(self, text: str) -> None: ...\nprint(Sender.__name__)', 'Any class with a matching send() fits.'),
        ('Abstract base class', 'from abc import ABC, abstractmethod\nclass Plugin(ABC):\n    @abstractmethod\n    def run(self): ...\nclass Hello(Plugin):\n    def run(self):\n        return "hi"\nprint(Hello().run())', 'Subclasses must write every abstract method.'),
        ('Registry', 'COMMANDS = {}\ndef command(func):\n    COMMANDS[func.__name__] = func\n    return func\n@command\ndef hello():\n    return "hi"\nprint(COMMANDS["hello"]())', 'A decorator that collects functions.'),
        ('pyproject.toml', 'import tomllib\nprint(tomllib.loads(\'[project]\\nname = "demo"\\nversion = "1.0.0"\')["project"])', 'python -m venv .venv, activate it, then pip install -e .'),
    ],
)

TICKETS = '''
import io
import unittest
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
'''

PROJECT = project(
    'Capstone: Event ticketing engine',
    ['Design a small system from the data up', 'Enforce business rules with clear errors', 'Prove that it works with your own tests'],
    [
        'This capstone puts the whole Professional path to work. You will build the core of a ticket shop: it sells seats, enforces a limit per buyer, keeps a waiting list, handles refunds, and announces what happens.',
        'The parts follow the chapters: an Enum and dataclasses for the data, your own exceptions for the rules, a service class that receives its `publish` function (dependency injection), a `deque` for the waiting list, and unit tests.',
        'Follow one golden rule: **check everything first, then change something**. A rejected request must leave the system exactly as it was.',
    ],
    '''
    class BookingError(Exception):
        pass

    class SoldOut(BookingError):
        pass

    def check_purchase(remaining, seats):
        if seats < 1:
            raise BookingError("buy at least one seat")
        if seats > remaining:
            raise SoldOut(f"only {remaining} seats left")

    for remaining, seats in [(10, 2), (1, 2), (5, 0)]:
        try:
            check_purchase(remaining, seats)
            print(seats, "seats: ok")
        except BookingError as error:
            print(seats, "seats:", type(error).__name__, "-", error)
    ''',
    [
        code('Build the ticketing engine', [
            step('**Data.** Define the Enum `Status` with `ACTIVE` and `REFUNDED`, and a dataclass `Ticket(id, buyer, seats, status)` whose status starts as `Status.ACTIVE`.',
                 ("call('Ticket', 1, 'ada', 2).status is var('Status').ACTIVE and hasattr(var('Status'), 'REFUNDED')", 'status: Status = Status.ACTIVE as the last field.')),
            step('Define a dataclass `Event(name, capacity, tickets)`, where `tickets` starts as an empty list. Add a property `remaining`, the capacity minus the seats of all **active** tickets, and a method `owned(buyer)`, the active seats of one buyer.',
                 ("(lambda e, T: (e.tickets.append(T(1, 'ada', 3)), e.tickets.append(T(2, 'lin', 1)), e.tickets.append(T(3, 'ada', 1, var('Status').REFUNDED)), e.remaining, e.owned('ada'))[-2:])(call('Event', 'x', 10), var('Ticket')) == (6, 3)", 'Filter with ticket.status is Status.ACTIVE, then sum the seats.')),
            step('**Errors.** Define `BookingError(Exception)` and its subclasses `SoldOut`, `LimitExceeded`, and `NotOwner`.',
                 ("all(issubclass(var(n), var('BookingError')) for n in ['SoldOut', 'LimitExceeded', 'NotOwner'])", 'class SoldOut(BookingError): pass')),
            step('**Service.** Define `BoxOffice(event, publish)` with an empty `waitlist` (a `deque`). `buy(buyer, seats)` adds a ticket with the next id (1, 2, 3, …), calls `publish("sold", buyer=buyer, seats=seats)`, and returns the ticket.',
                 ("(lambda log: (lambda o: (o.buy('ada', 2).id, o.buy('lin', 1).id, o.event.remaining, log))(call('BoxOffice', call('Event', 'x', 5), lambda name, **data: log.append((name, data)))))([]) == (1, 2, 2, [('sold', {'buyer': 'ada', 'seats': 2}), ('sold', {'buyer': 'lin', 'seats': 1})])", 'The id is len(self.event.tickets) + 1. Append the ticket, then publish.')),
            step('Add the rules to `buy`, in this order: fewer than 1 seat raises `BookingError`; more than 4 seats per buyer in total raises `LimitExceeded`; more seats than remain puts the buyer on the waitlist, publishes `"waitlisted"` with `buyer=`, and raises `SoldOut`.',
                 ("has(r'raise\\s+LimitExceeded') and has(r'raise\\s+SoldOut')", 'if self.event.owned(buyer) + seats > 4: raise LimitExceeded(...)'),
                 ("'rejected LimitExceeded' in lines and 'rejected SoldOut' in lines", 'Run the scenario below. Ada’s second purchase is over the limit, and Kai’s is sold out.')),
            step('Add `refund(ticket_id, requester)`. No active ticket with that id raises `BookingError`; someone else’s ticket raises `NotOwner`. Otherwise mark it `REFUNDED`, publish `"refunded"` with `ticket=`, and if anyone is waiting, take the first person off the waitlist and publish `"offer"` with `buyer=`.',
                 ("'rejected NotOwner' in lines", 'Compare ticket.buyer with requester before changing anything.'),
                 ("lines[:8] == ['sold buyer=ada seats=3', 'rejected LimitExceeded', 'sold buyer=lin seats=2', 'waitlisted buyer=kai', 'rejected SoldOut', 'rejected NotOwner', 'refunded ticket=1', 'offer buyer=kai']", 'Compare your output with the expected output line by line.')),
            step('**Tests.** In `BoxOfficeTests`, write at least 4 tests: a normal purchase, the limit per buyer, a sold-out event with its waitlist, and a refund by the wrong person. All of them must pass.',
                 ("len([n for n in dir(var('BoxOfficeTests')) if n.startswith('test')]) >= 4", 'Use setUp to create a fresh BoxOffice with 5 seats for every test.'),
                 ("count(r'assertRaises') >= 3", 'Use assertRaises for LimitExceeded, SoldOut, and NotOwner.'),
                 ("(lambda m: m is not None and m.group(1) == m.group(2) and int(m.group(2)) >= 4)(__import__('re').fullmatch(r'(\\d+) of (\\d+) tests passed', lines[-1]))", 'Read the FAILED lines, if there are any, and fix those first.'),
                 ("(lambda B: (lambda real: (setattr(B, 'refund', lambda self, ticket_id, requester: None), __import__('unittest').defaultTestLoader.loadTestsFromTestCase(var('BoxOfficeTests')).run(r := __import__('unittest').TestResult()), setattr(B, 'refund', real), not r.wasSuccessful())[-1])(B.refund))(var('BoxOffice'))", 'Your tests should notice if refund stops checking who owns the ticket.')),
        ], TICKETS + '''
# 1. Data: Status, Ticket, Event

# 2. Errors: BookingError, SoldOut, LimitExceeded, NotOwner

# 3. Service: BoxOffice with buy() and refund()


class BoxOfficeTests(unittest.TestCase):
    pass  # 4. write your tests here


# ----- The scenario and the test report. Leave this part as it is. -----
def show(name, **data):
    print(name, *(f"{key}={value}" for key, value in data.items()))

office = BoxOffice(Event("Jazz night", 5), show)
for action in [
    lambda: office.buy("ada", 3),
    lambda: office.buy("ada", 2),
    lambda: office.buy("lin", 2),
    lambda: office.buy("kai", 1),
    lambda: office.refund(1, "lin"),
    lambda: office.refund(1, "ada"),
]:
    try:
        action()
    except BookingError as error:
        print("rejected", type(error).__name__)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(BoxOfficeTests)
report = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
problems = report.failures + report.errors
for test, details in problems:
    print("FAILED", test.id().split(".")[-1])
print(report.testsRun - len(problems), "of", report.testsRun, "tests passed")
''', TICKETS + '''
class Status(Enum):
    ACTIVE = "active"
    REFUNDED = "refunded"

@dataclass
class Ticket:
    id: int
    buyer: str
    seats: int
    status: Status = Status.ACTIVE

@dataclass
class Event:
    name: str
    capacity: int
    tickets: list[Ticket] = field(default_factory=list)

    def active(self) -> list[Ticket]:
        return [ticket for ticket in self.tickets if ticket.status is Status.ACTIVE]

    @property
    def remaining(self) -> int:
        return self.capacity - sum(ticket.seats for ticket in self.active())

    def owned(self, buyer: str) -> int:
        return sum(ticket.seats for ticket in self.active() if ticket.buyer == buyer)


class BookingError(Exception):
    pass

class SoldOut(BookingError):
    pass

class LimitExceeded(BookingError):
    pass

class NotOwner(BookingError):
    pass


class BoxOffice:
    LIMIT = 4

    def __init__(self, event, publish):
        self.event = event
        self.publish = publish
        self.waitlist = deque()

    def buy(self, buyer, seats):
        if seats < 1:
            raise BookingError("buy at least one seat")
        if self.event.owned(buyer) + seats > self.LIMIT:
            raise LimitExceeded(f"the limit is {self.LIMIT} seats per buyer")
        if seats > self.event.remaining:
            self.waitlist.append(buyer)
            self.publish("waitlisted", buyer=buyer)
            raise SoldOut(f"only {self.event.remaining} seats left")
        ticket = Ticket(len(self.event.tickets) + 1, buyer, seats)
        self.event.tickets.append(ticket)
        self.publish("sold", buyer=buyer, seats=seats)
        return ticket

    def refund(self, ticket_id, requester):
        ticket = next((t for t in self.event.active() if t.id == ticket_id), None)
        if ticket is None:
            raise BookingError(f"there is no active ticket {ticket_id}")
        if ticket.buyer != requester:
            raise NotOwner("only the buyer can return a ticket")
        ticket.status = Status.REFUNDED
        self.publish("refunded", ticket=ticket_id)
        if self.waitlist:
            self.publish("offer", buyer=self.waitlist.popleft())


class BoxOfficeTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.office = BoxOffice(Event("Test", 5), lambda name, **data: self.events.append(name))

    def test_purchase_takes_seats(self):
        self.office.buy("ada", 2)
        self.assertEqual(self.office.event.remaining, 3)
        self.assertEqual(self.events, ["sold"])

    def test_limit_per_buyer(self):
        self.office.buy("ada", 3)
        with self.assertRaises(LimitExceeded):
            self.office.buy("ada", 2)
        self.assertEqual(self.office.event.remaining, 2)

    def test_sold_out_joins_the_waitlist(self):
        self.office.buy("ada", 4)
        with self.assertRaises(SoldOut):
            self.office.buy("lin", 2)
        self.assertEqual(list(self.office.waitlist), ["lin"])

    def test_only_the_owner_can_refund(self):
        ticket = self.office.buy("ada", 1)
        with self.assertRaises(NotOwner):
            self.office.refund(ticket.id, "lin")
        self.office.refund(ticket.id, "ada")
        self.assertEqual(self.office.event.remaining, 5)


# ----- The scenario and the test report. Leave this part as it is. -----
def show(name, **data):
    print(name, *(f"{key}={value}" for key, value in data.items()))

office = BoxOffice(Event("Jazz night", 5), show)
for action in [
    lambda: office.buy("ada", 3),
    lambda: office.buy("ada", 2),
    lambda: office.buy("lin", 2),
    lambda: office.buy("kai", 1),
    lambda: office.refund(1, "lin"),
    lambda: office.refund(1, "ada"),
]:
    try:
        action()
    except BookingError as error:
        print("rejected", type(error).__name__)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(BoxOfficeTests)
report = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
problems = report.failures + report.errors
for test, details in problems:
    print("FAILED", test.id().split(".")[-1])
print(report.testsRun - len(problems), "of", report.testsRun, "tests passed")
''', intro='Work from top to bottom. The scenario at the end needs `Event`, `BookingError`, and `BoxOffice`, so your code stops with a `NameError` until all three exist. Write short versions of them first, then press Check after each step.',
            hint='Build the data classes first. In buy(), write all the checks at the top and change the tickets only after the last check.'),
    ], minutes=90)

CHAPTERS = [PERFORMANCE, ASYNC, DESIGN]
