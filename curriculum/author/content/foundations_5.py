r"""Computer Science & Backend Foundations, part 5: coding tests.

Classic problem patterns, each with several problems, a worked example, and common traps.
Checks that measure time use wide limits, so that slow computers pass with the right idea."""

from dsl import chapter, choice, code, extra, fix, lesson, page, predict, step
from extras_professional import video
from resources import docs, fcc, rp

NEETCODE = ('practice', 'NeetCode roadmap: problems sorted by pattern', 'https://neetcode.io/roadmap')
EXERCISM = ('practice', 'Exercism: the Python track, with free feedback', 'https://exercism.org/tracks/python')
HANDBOOK = ('article', 'Tech Interview Handbook (free)', 'https://www.techinterviewhandbook.org/')


def fast(call_text, seconds=0.5):
    """A check that the call finishes quickly. The wrong approach needs many times longer."""
    return (f"(lambda times: times[2] - times[0] < {seconds})"
            f"((lambda clock: (clock(), {call_text}, clock()))(__import__('time').perf_counter))")


TREE = '''
from collections import deque

class Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

#        8
#      /   \\\\
#     3     10
#    / \\\\      \\\\
#   1   6      14
tree = Node(8, Node(3, Node(1), Node(6)), Node(10, None, Node(14)))
'''.replace('\\\\', '\\')

CODING_1 = chapter(
    'Coding tests: arrays and strings',
    'A method for solving problems under pressure, and the patterns behind most questions about lists and text.',
    [
        lesson(
            'Solving problems with hash maps',
            ['Use a fixed method for every problem', 'Replace a slow search with a dictionary', 'Explain the cost of your solution'],
            [
                'Many employers use **coding tests**: you get a small problem and about 30 minutes. They want to see *how you think*, not whether you have learned an answer by heart. There are only about a dozen patterns, and you can learn them.',
                'Use the same method every time. **1. Understand**: repeat the problem in your own words, and ask about special cases. **2. Examples**: work out two or three by hand. **3. A simple solution first**: say it, with its Big-O. **4. Improve** it: what work is repeated? **5. Write** the code. **6. Test** it with normal, empty, and extreme input.',
                'The first pattern is the **hash map**, a `dict` or `set` in Python. Looking something up takes O(1) on average. Whenever you search through a list again and again, ask: *what would I like to look up directly?*',
                'Two Sum is the classic. Which two numbers add up to the target? The simple way tries all pairs, which is O(n²). The better way remembers the numbers seen so far, and asks for each new one: have I already seen `target - number`? That is O(n).',
            ],
            '''
            def two_sum_slow(numbers, target):
                for i in range(len(numbers)):
                    for j in range(i + 1, len(numbers)):
                        if numbers[i] + numbers[j] == target:
                            return i, j

            def two_sum(numbers, target):
                seen = {}                              # number -> position
                for i, number in enumerate(numbers):
                    if target - number in seen:
                        return seen[target - number], i
                    seen[number] = i

            print(two_sum_slow([2, 7, 11, 15], 18), two_sum([2, 7, 11, 15], 18))
            print(two_sum([3, 3], 6), two_sum([1, 2], 10))
            n = 10_000
            print(f"for {n:,} numbers: up to {n * (n - 1) // 2:,} pairs, or {n:,} look-ups")
            ''',
            [
                code('Group the anagrams', [
                    step('Anagrams have the same letters in a different order, such as `tea` and `eat`. Write `group_anagrams(words)`, which returns a list of groups. Keep the order in which the groups and words first appear.',
                         ("call('group_anagrams', ['eat', 'tan', 'tea', 'ate', 'nat', 'bat']) == [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]", 'Anagrams become the same text when you sort their letters. Use that as the key of a dictionary.')),
                    step('An empty list gives an empty list, and repeated words stay in their group.',
                         ("call('group_anagrams', []) == [] and call('group_anagrams', ['a', 'a', '']) == [['a', 'a'], ['']]", 'groups.setdefault(key, []).append(word), and at the end list(groups.values())')),
                    step('Go through the words only once.',
                         (fast("call('group_anagrams', [str(n) for n in range(20000)])", 2), 'Do not compare each word with each group. Look the key up directly.'),
                         ("lines[-1] == \"[['listen', 'silent'], ['stone', 'notes'], ['cat']]\"", 'Keep the last line of the starter.')),
                ], '''
                # Write group_anagrams(words) here


                print(group_anagrams(["listen", "stone", "silent", "cat", "notes"]))
                ''', '''
                def group_anagrams(words):
                    groups = {}
                    for word in words:
                        groups.setdefault("".join(sorted(word)), []).append(word)
                    return list(groups.values())


                print(group_anagrams(["listen", "stone", "silent", "cat", "notes"]))
                '''),
                code('The longest streak', [
                    step('Write `longest_streak(days)`. The numbers are the days on which somebody practised, in any order. Return the length of the longest run of days in a row. For `[100, 4, 200, 1, 3, 2]` that is 4 (the days 1 to 4).',
                         ("call('longest_streak', [100, 4, 200, 1, 3, 2]) == 4", 'Put the days into a set. Then a run starts at each day for which day - 1 is not in the set.')),
                    step('Handle an empty list, and days that appear twice.',
                         ("call('longest_streak', []) == 0 and call('longest_streak', [5, 5, 6]) == 2", 'A set removes duplicates. Start with best = 0.')),
                    step('It must be fast for one long run too. Count only from the *start* of each run.',
                         (fast("call('longest_streak', list(range(6000)))"), 'if day - 1 in days: continue. Without this line, you count the same run again and again.'),
                         ("lines[-1] == '4'", 'Keep the last line of the starter.')),
                ], '''
                # Write longest_streak(days) here


                print(longest_streak([100, 4, 200, 1, 3, 2]))
                ''', '''
                def longest_streak(days):
                    days, best = set(days), 0
                    for day in days:
                        if day - 1 in days:
                            continue               # not the start of a run
                        end = day
                        while end + 1 in days:
                            end += 1
                        best = max(best, end - day + 1)
                    return best


                print(longest_streak([100, 4, 200, 1, 3, 2]))
                ''', hint='Only the first day of a run does any counting, so every day is looked at about twice: O(n).'),
                choice('You read the problem in an interview. What do you do first?', 'Ask about special cases, and go through an example',
                       ['Write code at once, to save time', 'Say nothing until the solution is ready', 'Name the fastest algorithm you know'], 'Many people solve the wrong problem. Two minutes of questions prevent that.'),
                choice('What does the fast version of Two Sum cost in exchange for its speed?', 'O(n) memory for the dictionary',
                       ['Nothing at all', 'A wrong answer now and then', 'It works only with sorted lists'], 'More memory for less time is a very common trade. Mention it in the interview.'),
            ], minutes=26),
        lesson(
            'Two pointers and sliding windows',
            ['Walk through a list from both ends', 'Keep a window instead of starting again', 'Recognise which pattern fits'],
            [
                '**Two pointers** are two positions in the same list. In a *sorted* list, put one at each end. If the sum is too small, move the left one, and if it is too large, move the right one. Each step rules out one number, so it takes O(n) instead of O(n²), and no extra memory.',
                'The same idea also helps to check a palindrome, to merge two sorted lists, and to remove items in place.',
                'A **sliding window** is for questions about a *connected* part of a list or text: "the best 7 days in a row", "the longest part without repeats". Move the right edge forward one step at a time, and pull the left edge along when a rule is broken.',
                'The trick is to **update** the window rather than calculate it again. When it moves by one, only one item comes in and one goes out.',
                'Signals: "sorted" and "pair" suggest two pointers. "Connected", "substring", "in a row", with "longest", "shortest", or "maximum", suggest a window.',
            ],
            '''
            def pair_sum(numbers, target):
                """The numbers must be sorted."""
                left, right = 0, len(numbers) - 1
                while left < right:
                    total = numbers[left] + numbers[right]
                    print(f"  {numbers[left]} + {numbers[right]} = {total}")
                    if total == target:
                        return numbers[left], numbers[right]
                    if total < target:
                        left += 1
                    else:
                        right -= 1

            print(pair_sum([1, 3, 4, 8, 11, 15], 12))

            def best_days(sales, size):
                window = best = sum(sales[:size])
                for day in range(size, len(sales)):
                    window += sales[day] - sales[day - size]      # one in, one out
                    best = max(best, window)
                return best

            print(best_days([2, 1, 5, 1, 3, 2], 3))
            ''',
            [
                code('The longest part without repeats', [
                    step('Write `longest_unique(text)`, the length of the longest connected part in which no character appears twice. For `"abcabcbb"`, that is 3 (`abc`).',
                         ("[call('longest_unique', t) for t in ('abcabcbb', 'bbbb', 'pwwkew')] == [3, 1, 3]", 'Keep a set of the characters in the window. While the new character is in it, remove text[left] and move left.')),
                    step('Handle empty text, and text without any repeats.',
                         ("[call('longest_unique', t) for t in ('', 'a', 'abcd', 'abba')] == [0, 1, 4, 2]", 'With abba, the left edge must never move backwards.')),
                    step('It must also be fast for long text.',
                         (fast("call('longest_unique', ''.join(chr(200 + n) for n in range(3000)) * 2)"), 'Each character enters the window once and leaves it once, which makes O(n).'),
                         ("lines[-1] == '3'", 'Keep the last line of the starter.')),
                ], '''
                # Write longest_unique(text) here


                print(longest_unique("abcabcbb"))
                ''', '''
                def longest_unique(text):
                    window, left, best = set(), 0, 0
                    for right, character in enumerate(text):
                        while character in window:
                            window.remove(text[left])
                            left += 1
                        window.add(character)
                        best = max(best, right - left + 1)
                    return best


                print(longest_unique("abcabcbb"))
                '''),
                code('Squares in order', [
                    step('`numbers` is sorted and may contain negative numbers. Write `sorted_squares(numbers)`, which returns the squares in sorted order **without** using `sort` or `sorted`.',
                         ("call('sorted_squares', [-4, -1, 0, 3, 10]) == [0, 1, 9, 16, 100]", 'The largest square is always at one of the two ends. Fill the result from the back.'),
                         ("not has(r'\\bsorted\\(|\\.sort\\(')", 'Use two pointers instead of sorting.')),
                    step('Handle an empty list, only negative numbers, and equal ones.',
                         ("[call('sorted_squares', n) for n in ([], [-3, -2], [-2, 2], [5])] == [[], [4, 9], [4, 4], [25]]", 'Loop while left <= right, so that the last number is not forgotten.')),
                    step('Run the starter.',
                         ("lines[-1] == '[0, 1, 9, 16, 100]'", 'Keep the last line of the starter.')),
                ], '''
                # Write sorted_squares(numbers) here


                print(sorted_squares([-4, -1, 0, 3, 10]))
                ''', '''
                def sorted_squares(numbers):
                    result = [0] * len(numbers)
                    left, right = 0, len(numbers) - 1
                    for place in range(len(numbers) - 1, -1, -1):
                        if abs(numbers[left]) > abs(numbers[right]):
                            result[place] = numbers[left] ** 2
                            left += 1
                        else:
                            result[place] = numbers[right] ** 2
                            right -= 1
                    return result


                print(sorted_squares([-4, -1, 0, 3, 10]))
                '''),
                choice('"Find the shortest connected part of a list of positive numbers with a sum of at least 100." Which pattern fits?', 'A sliding window',
                       ['Two pointers, one at each end', 'A hash map of all pairs', 'Sorting first'], '"Shortest connected part" is the signal. Sorting would destroy the order.'),
                choice('Why does the two-pointer search for a pair need a sorted list?', 'Only then do you know which pointer to move',
                       ['Sorted lists need less memory', 'Pointers cannot skip duplicates', 'It also works without sorting'], 'If the sum is too small, only a larger number can help, and in a sorted list that is to the right.'),
            ], minutes=26),
        lesson(
            'Stacks, queues, and linked lists',
            ['Spot problems that need a stack', 'Use a monotonic stack', 'Change links without losing the list'],
            [
                'A **stack** works like a pile of plates: last in, first out. A Python list with `append` and `pop` is enough. Use one when the *most recent open thing* must be finished first: brackets, undo, or nested data.',
                'A **queue** is first in, first out. Use `collections.deque` with `append` and `popleft`, because `list.pop(0)` has to move all the other items.',
                'A **monotonic stack** keeps its items in sorted order. Before a new item goes on, all smaller ones come off. This answers "what is the *next larger* value?" for a whole list in O(n).',
                'In a **linked list**, every node knows only the next one. Adding at a known place takes O(1), but reaching the nth node takes O(n). In Python you rarely need one, but interviewers like them, because you have to handle references carefully.',
                'Two tricks for linked lists: draw the arrows on paper before you change them, and always save `node.next` before you overwrite it.',
            ],
            '''
            def brackets_match(text):
                pairs, stack = {")": "(", "]": "[", "}": "{"}, []
                for character in text:
                    if character in "([{":
                        stack.append(character)
                    elif character in pairs:
                        if not stack or stack.pop() != pairs[character]:
                            return False
                return not stack                       # anything left open?

            for text in ("a(b[c]{d})", "(]", "((", ")"):
                print(f"{text:<11}", brackets_match(text))

            class Node:
                def __init__(self, value, next=None):
                    self.value, self.next = value, next

            node = head = Node(1, Node(2, Node(3)))
            while node:
                print(node.value, end=" -> " if node.next else "\\n")
                node = node.next
            ''',
            [
                code('Days until it gets warmer', [
                    step('Write `days_until_warmer(temperatures)`. For each day, return how many days you have to wait for a higher temperature, or 0 if there is none. First make it correct.',
                         ("call('days_until_warmer', [20, 21, 25, 19, 18, 22, 26, 23]) == [1, 1, 4, 2, 1, 1, 0, 0]", 'Keep a stack of the days that are still waiting. When a warmer day comes, take all the colder days off the stack.')),
                    step('Equal temperatures do not count as warmer, and an empty list gives an empty list.',
                         ("[call('days_until_warmer', t) for t in ([5, 5, 6], [9, 8, 7], [])] == [[2, 1, 0], [0, 0, 0], []]", 'while stack and temperatures[stack[-1]] < temperature')),
                    step('It must be fast for a long list that gets colder every day. A loop in a loop is too slow.',
                         (fast("call('days_until_warmer', list(range(6000, 0, -1)))"), 'Every day goes onto the stack once and comes off at most once: O(n).'),
                         ("lines[-1] == '[1, 1, 4, 2, 1, 1, 0, 0]'", 'Keep the last line of the starter.')),
                ], '''
                # Write days_until_warmer(temperatures) here


                print(days_until_warmer([20, 21, 25, 19, 18, 22, 26, 23]))
                ''', '''
                def days_until_warmer(temperatures):
                    result, waiting = [0] * len(temperatures), []
                    for day, temperature in enumerate(temperatures):
                        while waiting and temperatures[waiting[-1]] < temperature:
                            earlier = waiting.pop()
                            result[earlier] = day - earlier
                        waiting.append(day)
                    return result


                print(days_until_warmer([20, 21, 25, 19, 18, 22, 26, 23]))
                ''', hint='Put the positions of the days onto the stack, not the temperatures. Then you can calculate the distance.'),
                code('Turn a linked list around', [
                    step('Write `reverse(head)`, which turns all the arrows around and returns the new first node. Do not create new nodes.',
                         ("call('to_list', call('reverse', call('build', [1, 2, 3]))) == [3, 2, 1]", 'Keep three names: before, node, and after. Save after = node.next first, and only then change node.next.'),
                         ("(lambda h: call('reverse', h).next.next is h)(call('build', [1, 2, 3]))", 'Change the links of the existing nodes.')),
                    step('It must also work for an empty list and for a single node.',
                         ("call('reverse', None) is None and call('to_list', call('reverse', call('build', [7]))) == [7]", 'With before = None and while node:, both work without extra code.')),
                    step('Write `middle(head)`, which returns the middle node with a single walk through the list. With an even number of nodes, return the second of the two middle ones.',
                         ("[call('middle', call('build', v)).value for v in ([1, 2, 3], [1, 2, 3, 4], [1])] == [2, 3, 1]", 'Use a slow pointer (one step) and a fast one (two steps): while fast and fast.next.'),
                         ("lines == ['[4, 3, 2, 1]', '3']", 'Keep the code at the end as it is.')),
                ], '''
                class Node:
                    def __init__(self, value, next=None):
                        self.value, self.next = value, next

                def build(values):
                    head = None
                    for value in reversed(values):
                        head = Node(value, head)
                    return head

                def to_list(node):
                    values = []
                    while node:
                        values.append(node.value)
                        node = node.next
                    return values

                # Write reverse(head) and middle(head) here


                print(to_list(reverse(build([1, 2, 3, 4]))))
                print(middle(build([1, 2, 3, 4])).value)
                ''', '''
                class Node:
                    def __init__(self, value, next=None):
                        self.value, self.next = value, next

                def build(values):
                    head = None
                    for value in reversed(values):
                        head = Node(value, head)
                    return head

                def to_list(node):
                    values = []
                    while node:
                        values.append(node.value)
                        node = node.next
                    return values

                def reverse(head):
                    before, node = None, head
                    while node:
                        after = node.next
                        node.next = before
                        before, node = node, after
                    return before

                def middle(head):
                    slow = fast = head
                    while fast and fast.next:
                        slow, fast = slow.next, fast.next.next
                    return slow


                print(to_list(reverse(build([1, 2, 3, 4]))))
                print(middle(build([1, 2, 3, 4])).value)
                '''),
                predict('''
                stack = []
                for token in "3 4 + 2 *".split():
                    if token.isdigit():
                        stack.append(int(token))
                    else:
                        b, a = stack.pop(), stack.pop()
                        stack.append(a + b if token == "+" else a * b)
                print(stack)
                ''', '[14]', ['[11]', '[3, 4, 2]', '14'], '3 + 4 is 7, and 7 * 2 is 14. Many calculators and virtual machines work with a stack like this.'),
                choice('Which structure fits an undo function?', 'A stack', ['A queue', 'A set', 'A sorted list'], 'The last action is the first one to be undone.'),
            ], minutes=28),
    ],
    [
        ('What comes first when you get a coding problem?', 'Understanding it: questions and examples', ['Writing code', 'Choosing variable names', 'Measuring the time'], 'Only then do you know what to solve.'),
        ('What does this code print?', '(0, 2)', ['(1, 2)', '(3, 6)', 'None'], '3 is at position 0, and 9 - 6 = 3 was seen before.', 'def f(numbers, target):\n    seen = {}\n    for i, n in enumerate(numbers):\n        if target - n in seen:\n            return seen[target - n], i\n        seen[n] = i\nprint(f([3, 5, 6], 9))'),
        ('How fast is a look-up in a dictionary, on average?', 'O(1)', ['O(n)', 'O(log n)', 'O(n²)'], 'That is why hash maps solve so many problems.'),
        ('When can you use two pointers to find a pair with a given sum?', 'When the list is sorted', ['Always', 'When the list is short', 'When all numbers are different'], 'Otherwise, you do not know which pointer to move.'),
        ('What is the idea of a sliding window?', 'Update the result when the window moves, and do not calculate it again', ['Sort the list first', 'Try all possible windows from the start', 'Split the list into halves'], 'One item comes in, and one goes out.'),
        ('What does this code print?', '9', ['8', '12', '15'], 'The windows of size 2 have the sums 3, 7, 9, and 6.', 'data, size = [1, 2, 5, 4, 2], 2\nw = best = sum(data[:size])\nfor i in range(size, len(data)):\n    w += data[i] - data[i - size]\n    best = max(best, w)\nprint(best)'),
        ('Which structure checks whether brackets match?', 'A stack', ['A queue', 'A set', 'A counter'], 'The bracket that was opened last must be closed first.'),
        ('Why is deque better than list for a queue?', 'popleft is O(1), and list.pop(0) is O(n)', ['It uses less memory', 'It sorts its items', 'Lists cannot hold text'], 'pop(0) moves all the other items.'),
        ('What does this code print?', '3 2 1', ['1 2 3', '1', '3'], 'The last item in comes out first.', 'stack = [1, 2, 3]\nout = []\nwhile stack:\n    out.append(str(stack.pop()))\nprint(" ".join(out))'),
        ('What is the danger when you reverse a linked list?', 'Losing the rest of the list when you overwrite next', ['Running out of memory', 'Sorting it by accident', 'None'], 'Save node.next before you change it.'),
    ],
    [
        ('Two Sum', 'def two_sum(numbers, target):\n    seen = {}\n    for i, n in enumerate(numbers):\n        if target - n in seen:\n            return seen[target - n], i\n        seen[n] = i\nprint(two_sum([2, 7, 11], 18))', 'Ask: what would I like to look up?'),
        ('Two pointers', 'numbers, target = [1, 3, 4, 8], 11\nleft, right = 0, len(numbers) - 1\nwhile (total := numbers[left] + numbers[right]) != target:\n    if total < target:\n        left += 1\n    else:\n        right -= 1\nprint(numbers[left], numbers[right])', 'For sorted lists.'),
        ('Sliding window', 'text, window, left, best = "abcab", set(), 0, 0\nfor right, c in enumerate(text):\n    while c in window:\n        window.remove(text[left]); left += 1\n    window.add(c)\n    best = max(best, right - left + 1)\nprint(best)', 'The longest or shortest connected part.'),
        ('Monotonic stack', 'data, stack, result = [2, 1, 3], [], {}\nfor n in data:\n    while stack and stack[-1] < n:\n        result[stack.pop()] = n\n    stack.append(n)\nprint(result)', 'The next larger value for each item.'),
    ],
)

CODING_2 = chapter(
    'Coding tests: trees, graphs, and dynamic programming',
    'The patterns behind the harder questions: walk through trees and graphs, and solve big problems from small ones.',
    [
        lesson(
            'Binary trees',
            ['Solve tree problems with recursion', 'Visit a tree level by level', 'Use the rule of a binary search tree'],
            [
                'In a **binary tree**, each node has up to two children, `left` and `right`. The top is the **root**, and a node without children is a **leaf**. Files, HTML pages, and database indexes are all trees.',
                'Most tree problems have a short recursive solution. Ask only: *if I already knew the answer for the left and right parts, how would I get the answer for this node?* The base case is an empty tree, `None`.',
                'There are two ways through a tree. **Depth-first** (DFS) goes all the way down before it turns back, with recursion or a stack. **Breadth-first** (BFS) goes level by level, with a queue.',
                'In a **binary search tree** (BST), everything on the left is smaller than the node, and everything on the right is larger. Searching then throws away a whole part at each step. An **in-order** walk (left, node, right) gives the values in sorted order.',
                'If a BST is *balanced*, searching takes O(log n). If you insert sorted values into a simple one, it becomes a long chain with O(n). That is why real libraries use trees that balance themselves.',
            ],
            TREE + '''
def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node.left), depth(node.right))

def in_order(node):
    return in_order(node.left) + [node.value] + in_order(node.right) if node else []

def levels(root):
    queue, result = deque([root]), []
    while queue:
        result.append([node.value for node in queue])
        for _ in range(len(queue)):
            node = queue.popleft()
            queue.extend(child for child in (node.left, node.right) if child)
    return result

print("depth:   ", depth(tree))
print("in order:", in_order(tree))
print("levels:  ", levels(tree))
''',
            [
                code('Three questions about a tree', [
                    step('Write `count_leaves(node)`, the number of nodes without children. An empty tree has none.',
                         ("call('count_leaves', var('tree')) == 3 and call('count_leaves', None) == 0 and call('count_leaves', call('Node', 1)) == 1", 'If there are no children, return 1. Otherwise, add the results of both sides.')),
                    step('Write `mirror(node)`, which returns a **new** tree with left and right swapped everywhere. The original must not change.',
                         ("(lambda show: show(call('mirror', var('tree'))) == (8, (10, (14, None, None), None), (3, (6, None, None), (1, None, None))) and show(var('tree'))[1][0] == 3)((lambda f: lambda n: f(f, n))(lambda f, n: n and (n.value, f(f, n.left), f(f, n.right))))", 'return Node(node.value, mirror(node.right), mirror(node.left))')),
                    step('Write `has_path_sum(node, target)`. Is there a path from the root down to a **leaf** whose values add up to `target`?',
                         ("[call('has_path_sum', var('tree'), n) for n in (12, 17, 32, 11, 18)] == [True, True, True, False, False]", '8 + 3 = 11 does not count, because 3 is not a leaf. For a leaf, compare node.value with target. Otherwise, ask the children for target - node.value.'),
                         ("call('has_path_sum', None, 0) is False", 'An empty tree has no path at all.')),
                    step('Run the starter.',
                         ("lines == ['3', '10 3', 'True']", 'Keep the code at the end as it is.')),
                ], TREE + '''
# Write count_leaves, mirror, and has_path_sum here


print(count_leaves(tree))
flipped = mirror(tree)
print(flipped.left.value, flipped.right.value)
print(has_path_sum(tree, 17))
''', TREE + '''
def count_leaves(node):
    if node is None:
        return 0
    if node.left is None and node.right is None:
        return 1
    return count_leaves(node.left) + count_leaves(node.right)

def mirror(node):
    if node is None:
        return None
    return Node(node.value, mirror(node.right), mirror(node.left))

def has_path_sum(node, target):
    if node is None:
        return False
    if node.left is None and node.right is None:
        return node.value == target
    rest = target - node.value
    return has_path_sum(node.left, rest) or has_path_sum(node.right, rest)


print(count_leaves(tree))
flipped = mirror(tree)
print(flipped.left.value, flipped.right.value)
print(has_path_sum(tree, 17))
'''),
                fix('Is it really a search tree?', [
                    step('This function compares each node only with its children, so it accepts `tricky`: the 9 stands to the left of 8. Correct it. Tip: pass the allowed limits `low` and `high` down the tree.',
                         ("call('is_search_tree', var('tricky')) is False", 'is_search_tree(node.left, low, node.value) and is_search_tree(node.right, node.value, high)')),
                    step('Correct trees must still be accepted, and an empty one too.',
                         ("call('is_search_tree', var('tree')) is True and call('is_search_tree', None) is True", 'An empty tree is a correct search tree.')),
                    step('Equal values are not allowed.',
                         ("(lambda N: call('is_search_tree', N(5, N(5))) is False and call('is_search_tree', N(5, None, N(5))) is False)(var('Node'))", 'low < node.value < high')),
                ], TREE + '''
tricky = Node(8, Node(3, Node(1), Node(9)), Node(10))

def is_search_tree(node):
    if node is None:
        return True
    if node.left and node.left.value >= node.value:
        return False
    if node.right and node.right.value <= node.value:
        return False
    return is_search_tree(node.left) and is_search_tree(node.right)

print(is_search_tree(tree), is_search_tree(tricky))
''', TREE + '''
tricky = Node(8, Node(3, Node(1), Node(9)), Node(10))

def is_search_tree(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    if not low < node.value < high:
        return False
    return is_search_tree(node.left, low, node.value) and is_search_tree(node.right, node.value, high)

print(is_search_tree(tree), is_search_tree(tricky))
'''),
                choice('You want the values of a tree level by level. What do you need?', 'A queue (BFS)',
                       ['A stack (DFS)', 'A sorted list', 'Recursion only'], 'A queue visits nodes in the order in which they were found.'),
                choice('What does an in-order walk through a binary search tree give you?', 'The values in sorted order',
                       ['The values level by level', 'Only the leaves', 'The values in the order in which they were inserted'], 'Left is smaller, and right is larger, at every node.'),
            ], minutes=28),
        lesson(
            'Graphs: BFS and DFS',
            ['Store a graph as a dictionary', 'Find the shortest path with BFS', 'Put tasks with dependencies in order'],
            [
                'A **graph** is a set of **nodes** joined by **edges**: cities and roads, people and friendships, web pages and links. A tree is a graph without circles.',
                'In Python, use a dictionary from each node to its neighbours: `{"A": ["B", "C"]}`. A **grid** is a graph too: each cell is a node, and its neighbours are the cells above, below, left, and right.',
                'Graphs may contain circles, so always keep a set of nodes that you have already **seen**. Forgetting it is the most common mistake.',
                '**BFS** uses a queue and spreads like a wave. It reaches each node by a path with the *fewest steps*, so use it for shortest paths. **DFS** uses recursion or a stack, and is good for "can I get there?" and "how many separate parts are there?".',
                'If tasks depend on each other, a **topological sort** gives a possible order: again and again, take a task that has nothing left to wait for. If none is left but some tasks remain, they form a circle.',
            ],
            '''
            from collections import deque

            FRIENDS = {
                "ada": ["lin", "sam"], "lin": ["ada", "kai"], "sam": ["ada", "kai"],
                "kai": ["lin", "sam", "zoe"], "zoe": ["kai"], "max": [],
            }

            def shortest_path(graph, start, goal):
                queue, came_from = deque([start]), {start: None}       # also the set of seen nodes
                while queue:
                    node = queue.popleft()
                    if node == goal:
                        path = []
                        while node is not None:
                            path.append(node)
                            node = came_from[node]
                        return path[::-1]
                    for neighbour in graph[node]:
                        if neighbour not in came_from:
                            came_from[neighbour] = node
                            queue.append(neighbour)
                return None

            print(shortest_path(FRIENDS, "ada", "zoe"))
            print(shortest_path(FRIENDS, "ada", "max"))
            ''',
            [
                code('Count the islands', [
                    step('In `MAP`, `#` is land and `.` is water. Write `count_islands(rows)`. Land cells that touch above, below, left, or right belong to the same island, but diagonal ones do not.',
                         ("call('count_islands', ['##.', '...', '.##']) == 2 and call('count_islands', ['#.', '.#']) == 2", 'Go through all the cells. If you find land that you have not seen yet, count it, and then visit the whole island from there.')),
                    step('Handle an empty map, only water, and an island with a bend.',
                         ("[call('count_islands', m) for m in ([], ['...'], ['###', '..#', '###'])] == [0, 0, 1]", 'Check the limits: 0 <= row < len(rows) and 0 <= column < len(rows[0]).')),
                    step('It must work for one very large island. Recursion would be too deep, so use a stack or a queue.',
                         ("call('count_islands', ['#' * 60] * 60) == 1", 'stack = [(row, column)], and while stack: …'),
                         ("lines[-1] == '3'", 'Keep the last line of the starter.')),
                ], '''
                MAP = [
                    "##...#",
                    "##..##",
                    "......",
                    "..#...",
                ]

                # Write count_islands(rows) here


                print(count_islands(MAP))
                ''', '''
                MAP = [
                    "##...#",
                    "##..##",
                    "......",
                    "..#...",
                ]

                def count_islands(rows):
                    land = {(r, c) for r, row in enumerate(rows) for c, cell in enumerate(row) if cell == "#"}
                    islands = 0
                    while land:
                        islands += 1
                        stack = [land.pop()]
                        while stack:
                            r, c = stack.pop()
                            for neighbour in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                                if neighbour in land:
                                    land.remove(neighbour)
                                    stack.append(neighbour)
                    return islands


                print(count_islands(MAP))
                ''', hint='You can also start with a set of all land cells, and remove each cell when you visit it.'),
                code('In which order?', [
                    step('`needs` maps each course to the courses that you must take before it. Write `order(needs)`, which returns all courses in a possible order. If several are possible next, take them in alphabetical order.',
                         ("call('order', {'b': ['a'], 'a': [], 'c': ['a', 'b']}) == ['a', 'b', 'c']", 'In each round, collect the courses whose needs are all done.')),
                    step('A course may appear only in the needs of another one, and not as a key.',
                         ("call('order', {'web': ['python']}) == ['python', 'web']", 'Add the missing ones first, with an empty list.')),
                    step('If the courses form a circle, raise `ValueError` with the message `circle: a, b`, listing the courses that could not be taken in alphabetical order.',
                         ("lines[-1] == 'circle: a, b'", 'If a round finds no course but some remain, raise the error.'),
                         ("lines[0] == 'python, sql, web, deploy'", 'In the first round, python and sql are possible, in this order.')),
                    step('Do not change the dictionary that you receive.',
                         ("(lambda d: (call('order', d), d)[1])({'web': ['python']}) == {'web': ['python']}", 'Work on a copy of your own, for example {course: set(before) for …}.')),
                ], '''
                # Write order(needs) here


                print(", ".join(order({"deploy": ["web"], "web": ["python", "sql"], "sql": [], "python": []})))
                try:
                    order({"a": ["b"], "b": ["a"], "c": []})
                except ValueError as error:
                    print(error)
                ''', '''
                def order(needs):
                    waiting = {course: set(before) for course, before in needs.items()}
                    for before in needs.values():
                        for course in before:
                            waiting.setdefault(course, set())
                    result = []
                    while waiting:
                        ready = sorted(course for course, before in waiting.items() if not before)
                        if not ready:
                            raise ValueError("circle: " + ", ".join(sorted(waiting)))
                        result += ready
                        for course in ready:
                            del waiting[course]
                        for before in waiting.values():
                            before.difference_update(ready)
                    return result


                print(", ".join(order({"deploy": ["web"], "web": ["python", "sql"], "sql": [], "python": []})))
                try:
                    order({"a": ["b"], "b": ["a"], "c": []})
                except ValueError as error:
                    print(error)
                '''),
                choice('What is the fewest number of moves for a knight from one square to another?', 'BFS, where each square is a node',
                       ['DFS, and take the first path', 'Sort the squares', 'Two pointers'], '"Fewest steps" is the signal for BFS. DFS may find a long detour first.'),
                choice('What happens if you forget the set of seen nodes, and the graph has a circle?', 'The program runs for ever',
                       ['It finds the path faster', 'It visits only the first node', 'Nothing: circles are skipped'], 'It goes round and round.'),
            ], minutes=30),
        lesson(
            'Dynamic programming and backtracking',
            ['Recognise problems that repeat themselves', 'Build an answer from smaller answers', 'Try all possibilities in an orderly way'],
            [
                '**Dynamic programming** (DP) sounds harder than it is: solve small versions of the problem, *remember* the answers, and build the large answer from them.',
                'In how many ways can you climb 5 stairs, taking 1 or 2 at a time? Your last step came from stair 4 or from stair 3, so `ways(5) = ways(4) + ways(3)`. Simple recursion calculates `ways(3)` again and again. If you remember it, the work shrinks from O(2ⁿ) to O(n).',
                'Three questions lead to a solution. What does a **state** mean, for example "the fewest coins for the amount a"? How do I get it from **smaller** states? What are the **base cases**?',
                'You can work from the top, with recursion and `@functools.cache`, or from the bottom, with a loop that fills a list. The second way has no limit on depth.',
                '**Backtracking** is for "find *all* combinations". Choose something, go on, and then undo the choice and try the next one. This takes a long time by nature, so stop early when a path cannot lead to an answer.',
            ],
            '''
            from functools import cache

            calls = 0
            def slow(n):
                global calls
                calls += 1
                return 1 if n <= 1 else slow(n - 1) + slow(n - 2)

            print("ways for 20 stairs:", slow(20), "with", calls, "calls")

            @cache
            def ways(n):
                return 1 if n <= 1 else ways(n - 1) + ways(n - 2)

            print("ways for 80 stairs:", ways(80), "with", ways.cache_info().misses, "calculations")

            def subsets(items):
                result, chosen = [], []
                def choose(start):
                    result.append(chosen[:])
                    for i in range(start, len(items)):
                        chosen.append(items[i])        # choose
                        choose(i + 1)                  # go on
                        chosen.pop()                   # undo
                choose(0)
                return result

            print(subsets("abc"))
            ''',
            [
                code('The fewest coins', [
                    step('Write `fewest_coins(coins, amount)`, the smallest number of coins that make up the amount. Each coin can be used as often as you like.',
                         ("call('fewest_coins', [1, 2, 5], 11) == 3", 'best[a] is the fewest coins for the amount a. best[0] = 0, and best[a] = 1 + the smallest best[a - coin].')),
                    step('Always taking the largest coin first is not good enough: with the coins 1, 3, and 4, the amount 6 needs only 2 coins.',
                         ("call('fewest_coins', [1, 3, 4], 6) == 2 and call('fewest_coins', [5, 1, 25, 10, 20], 40) == 2", 'Try every coin for every amount.')),
                    step('Return `None` if it is impossible, and 0 for the amount 0.',
                         ("call('fewest_coins', [2], 3) is None and call('fewest_coins', [2], 0) == 0 and call('fewest_coins', [], 5) is None", 'Start with float("inf") for all amounts that you have not reached yet.')),
                    step('Large amounts must work as well.',
                         ("call('fewest_coins', [1, 2, 5], 5003) == 1002", 'Use a loop. Recursion would be too deep here.'),
                         ("lines[-1] == '3 2 None'", 'Keep the last line of the starter.')),
                ], '''
                # Write fewest_coins(coins, amount) here


                print(fewest_coins([1, 2, 5], 11), fewest_coins([1, 3, 4], 6), fewest_coins([2], 3))
                ''', '''
                def fewest_coins(coins, amount):
                    best = [0] + [float("inf")] * amount
                    for a in range(1, amount + 1):
                        for coin in coins:
                            if coin <= a:
                                best[a] = min(best[a], best[a - coin] + 1)
                    return best[amount] if best[amount] != float("inf") else None


                print(fewest_coins([1, 2, 5], 11), fewest_coins([1, 3, 4], 6), fewest_coins([2], 3))
                '''),
                code('Find every combination', [
                    step('Write `combinations_for(prices, budget)`, which returns all lists of prices that add up to **exactly** the budget. Each price may be used once. The prices are all different, positive, and sorted. Find them in the order of the example, which comes by itself with backtracking.',
                         ("call('combinations_for', [1, 2, 3, 4, 5], 6) == [[1, 2, 3], [1, 5], [2, 4]]", 'choose(start, rest): if rest == 0, save a copy of chosen. Otherwise, try each price from start on.')),
                    step('Return an empty list if there is no solution.',
                         ("call('combinations_for', [5, 7], 6) == []", 'This should work without extra code.')),
                    step('Save a **copy** of the chosen list. Otherwise, all the results change later.',
                         ("len({id(x) for x in call('combinations_for', [1, 2, 3], 3)}) == 2", 'result.append(chosen[:])')),
                    step('Stop early: if a price is larger than the rest, all the following ones are as well.',
                         ("call('combinations_for', list(range(1, 60)), 12) == sorted(call('combinations_for', list(range(1, 60)), 12)) and len(call('combinations_for', list(range(1, 60)), 12)) == 15", 'if price > rest: break. Without it, the search takes far too long for 59 prices.'),
                         ("lines[-1] == '[[2, 3, 5], [3, 7]]'", 'Keep the last line of the starter.')),
                ], '''
                # Write combinations_for(prices, budget) here


                print(combinations_for([2, 3, 5, 7], 10))
                ''', '''
                def combinations_for(prices, budget):
                    result, chosen = [], []

                    def choose(start, rest):
                        if rest == 0:
                            result.append(chosen[:])
                            return
                        for i in range(start, len(prices)):
                            if prices[i] > rest:
                                break
                            chosen.append(prices[i])
                            choose(i + 1, rest - prices[i])
                            chosen.pop()

                    choose(0, budget)
                    return result


                print(combinations_for([2, 3, 5, 7], 10))
                '''),
                choice('When does dynamic programming help?', 'When the same smaller problems come up again and again',
                       ['When the data is sorted', 'When every solution must be listed', 'When there is no recursion'], 'If the small problems are all different, there is nothing to remember.'),
                choice('Which step of backtracking is forgotten most often?', 'Undoing the choice',
                       ['Making a choice', 'Printing the result', 'Sorting the items'], 'Without pop(), the old choices stay in the list.'),
            ], minutes=30),
    ],
    [
        ('What is the base case of most tree problems?', 'An empty tree (None)', ['The root', 'The largest value', 'The last level'], 'Then you need no extra code for missing children.'),
        ('What does this code print?', '2', ['1', '3', '0'], 'The left part has the depth 1, the right part 0, plus 1 for the root.', 'def depth(t):\n    return 0 if t is None else 1 + max(depth(t[1]), depth(t[2]))\nprint(depth(("a", ("b", None, None), None)))'),
        ('What is special about a binary search tree?', 'Smaller values are on the left, and larger ones on the right', ['It has only two nodes', 'All leaves have the same value', 'It is always balanced'], 'This holds for the whole part below a node, not only for its children.'),
        ('Which search finds the path with the fewest steps?', 'BFS', ['DFS', 'Binary search', 'Backtracking'], 'It looks at all nodes 1 step away, then 2 steps away, and so on.'),
        ('What do you need when a graph may have circles?', 'A set of nodes already seen', ['A sorted graph', 'Two queues', 'A larger stack'], 'Otherwise the search never ends.'),
        ('What does this code print?', "['a', 'b', 'c', 'd']", ["['a', 'b', 'd', 'c']", "['d', 'c', 'b', 'a']", "['a', 'd']"], 'The queue gives first both neighbours of a, and then d.', 'from collections import deque\ng = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}\nq, seen = deque(["a"]), ["a"]\nwhile q:\n    for n in g[q.popleft()]:\n        if n not in seen:\n            seen.append(n)\n            q.append(n)\nprint(seen)'),
        ('What does a topological sort give you?', 'An order in which all dependencies come first', ['The shortest path', 'The nodes in alphabetical order', 'The largest node'], 'For example, for packages to install or courses to take.'),
        ('What is the main idea of dynamic programming?', 'Solve small problems once, and remember the answers', ['Change the program while it runs', 'Always take the best next step', 'Use more processors'], 'Each state is calculated only once.'),
        ('What does this code print?', '8', ['5', '10', '13'], 'The values are 1, 1, 2, 3, 5, 8.', 'w = [1, 1]\nfor n in range(2, 6):\n    w.append(w[-1] + w[-2])\nprint(w[5])'),
        ('What are the three steps of backtracking?', 'Choose, go on, undo', ['Sort, search, stop', 'Read, add, write', 'Split, solve, merge'], 'They let you try all possibilities with a single list.'),
    ],
    [
        ('Tree recursion', 'def total(t):\n    return 0 if t is None else t[0] + total(t[1]) + total(t[2])\nprint(total((1, (2, None, None), (3, None, None))))', 'What would I do if I knew both sides?'),
        ('BFS', 'from collections import deque\ng = {"a": ["b", "c"], "b": ["d"], "c": [], "d": []}\nqueue, steps = deque(["a"]), {"a": 0}\nwhile queue:\n    node = queue.popleft()\n    for n in g[node]:\n        if n not in steps:\n            steps[n] = steps[node] + 1\n            queue.append(n)\nprint(steps)', 'A queue. Finds the fewest steps.'),
        ('DFS', 'g = {"a": ["b", "c"], "b": ["d"], "c": [], "d": []}\ndef visit(node, seen):\n    if node not in seen:\n        seen.append(node)\n        for n in g[node]:\n            visit(n, seen)\n    return seen\nprint(visit("a", []))', 'Recursion or a stack.'),
        ('Dynamic programming', 'coins, amount = [1, 3, 4], 6\nbest = [0] + [amount + 1] * amount\nfor a in range(1, amount + 1):\n    best[a] = min(best[a - c] + 1 for c in coins if c <= a)\nprint(best[amount])', 'State, smaller states, base case.'),
        ('Backtracking', 'def orders(left, chosen=()):\n    if not left:\n        yield "".join(chosen)\n    for c in sorted(left):\n        yield from orders(left - {c}, chosen + (c,))\nprint(list(orders({"a", "b", "c"})))', 'Choose, go on, undo.'),
    ],
)

EXTRAS = {
    'Solving problems with hash maps': extra([
        page('Worked example: the whole method, out loud', [
            '**Problem:** find the first character of a text that appears only once.',
            '**Understand:** do capital letters count as different? Let us say yes. What if there is none? Return `None`. **Examples:** `"swiss"` gives `w`, and `"aabb"` gives `None`.',
            '**Simple solution:** for each character, count it in the whole text: O(n²). **Improve:** the counting is repeated, so count everything once with a dictionary. Then walk through the text again. Two walks make O(n).',
        ], '''
        from collections import Counter

        def first_unique(text):
            counts = Counter(text)                  # walk 1: count
            for character in text:                  # walk 2: the first with count 1
                if counts[character] == 1:
                    return character
            return None

        tests = [("swiss", "w"), ("aabb", None), ("", None), ("x", "x"), ("Aa", "A")]
        for text, expected in tests:
            result = first_unique(text)
            print("ok  " if result == expected else "FAIL", repr(text), "->", result)
        '''),
        page('Going deeper: prefix sums', [
            'How many connected parts of a list add up to `k`? A hash map can look up *sums* as well. Keep a running total. If the total is now 12 and it was 7 at some earlier point, then the part in between adds up to 5.',
            'So for each position, ask: how often have I already seen `total - k`? This solves in O(n) what looks like O(n²).',
            'How does a hash map work inside? It calculates a number from the key, its **hash**, and uses that as the place in a list. Two keys can land in the same place (a **collision**), so the map also compares the keys. That is why keys must not change: a changed key would be looked for in the wrong place.',
        ], '''
        def parts_with_sum(numbers, k):
            seen, total, found = {0: 1}, 0, 0
            for number in numbers:
                total += number
                found += seen.get(total - k, 0)
                seen[total] = seen.get(total, 0) + 1
            return found

        print(parts_with_sum([1, 2, 3, -3, 3], 3))

        class TinyMap:
            def __init__(self, size=4):
                self.buckets = [[] for _ in range(size)]
            def set(self, key, value):
                bucket = self.buckets[sum(map(ord, key)) % len(self.buckets)]
                bucket[:] = [pair for pair in bucket if pair[0] != key] + [(key, value)]
            def get(self, key):
                for saved, value in self.buckets[sum(map(ord, key)) % len(self.buckets)]:
                    if saved == key:
                        return value

        m = TinyMap()
        for key in ("ab", "ba", "d"):
            m.set(key, key.upper())
        print(m.buckets, "<- ab and ba collide")
        print(m.get("ba"), m.get("x"))
        '''),
        page('Common mistakes', [
            '**Using `in` with a list inside a loop.** `x in some_list` is O(n), so the whole loop is O(n²). Make it a set first.',
            '**Optimizing silently.** Say what you think. An interviewer can help you only if they know where you are.',
            '**Handing in without testing.** Walk through your code with the empty input, a single item, and duplicates.',
        ], '''
        def common_slow(a, b):
            checks = 0
            for x in a:
                for y in b:
                    checks += 1
                    if x == y:
                        break
            return checks

        def common_fast(a, b):
            return len(set(a) & set(b))

        a, b = list(range(0, 2000, 2)), list(range(1, 2001, 2))
        print(f"list: {common_slow(a, b):,} comparisons")
        print(f"set: about {len(a) + len(b):,} steps,", common_fast(a, b), "in common")

        def average(numbers):
            return sum(numbers) / len(numbers)

        for case in ([1, 2, 3], [5], []):
            try:
                print(case, average(case))
            except ZeroDivisionError:
                print(case, "fails: what should the answer be? Ask!")
        '''),
    ], [
        video('NeetCode', 'KLlXCFG5TnA', 'Two Sum, with a hash map in Python'),
        video('Ashish Pratap Singh', 'DjYZk8nrXVY', 'LeetCode was hard until I learned these 15 patterns'),
        fcc('p65AHm9MX80', 'Python algorithms for interviews'),
        docs('library/collections.html#collections.Counter', 'Counter'),
        rp('python-hash-table', 'Build a hash table in Python with TDD'),
        rp('python-coding-interview-tips', 'How to stand out in a Python coding interview'),
        HANDBOOK, NEETCODE,
    ], search='coding interview hash map problems python'),

    'Two pointers and sliding windows': extra([
        page('Worked example: the shortest part that is large enough', [
            '**Problem:** find the length of the shortest connected part with a sum of at least `target`. All the numbers are positive.',
            'Move the right edge until the sum is large enough. Then pull in the left edge for as long as it stays large enough, and note the length each time. Every number enters and leaves the window at most once, so it is O(n), even though there is a loop within a loop.',
        ], '''
        def shortest_part(numbers, target):
            left = total = 0
            best = None
            for right, number in enumerate(numbers):
                total += number
                while total >= target:
                    length = right - left + 1
                    print(f"  {numbers[left:right + 1]} = {total}")
                    best = length if best is None else min(best, length)
                    total -= numbers[left]
                    left += 1
            return best

        print(shortest_part([2, 3, 1, 2, 4, 3], 7))
        print(shortest_part([1, 1], 7))
        '''),
        page('Going deeper: pointers that write', [
            'With a "reading" and a "writing" position, you can clean up a list **in place**, without a second list. This is a favourite question, because it needs only O(1) extra memory.',
            'Another classic is *Container with most water*. Start with the widest one, and always move the **shorter** side: with that side, no narrower container can hold more, so you lose nothing by giving it up. This short argument is what interviewers want to hear.',
        ], '''
        def remove_duplicates(numbers):
            """numbers is sorted. Keep one of each, and return how many are left."""
            write = 0
            for number in numbers:
                if write == 0 or number != numbers[write - 1]:
                    numbers[write] = number
                    write += 1
            return write

        data = [1, 1, 2, 3, 3, 3, 4]
        count = remove_duplicates(data)
        print(count, data[:count])

        def most_water(heights):
            left, right, best = 0, len(heights) - 1, 0
            while left < right:
                best = max(best, (right - left) * min(heights[left], heights[right]))
                if heights[left] < heights[right]:
                    left += 1
                else:
                    right -= 1
            return best

        print(most_water([1, 8, 6, 2, 5, 4, 8, 3, 7]))
        '''),
        page('Common mistakes', [
            '**Wrong by one.** The window from `left` to `right` has `right - left + 1` items.',
            '**`<` instead of `<=`.** Ask what happens when both pointers meet. A pair needs two different items (`<`), but for the squares the last item counts too (`<=`).',
            '**A window with negative numbers.** If the numbers can be negative, the sum does not always grow with the window, and the pattern fails. Use prefix sums.',
        ], '''
        def is_palindrome(text):
            left, right = 0, len(text) - 1
            while left < right:
                if not text[left].isalnum():
                    left += 1
                elif not text[right].isalnum():
                    right -= 1
                elif text[left].lower() != text[right].lower():
                    return False
                else:
                    left, right = left + 1, right - 1
            return True

        for text in ("Was it a car, or a cat I saw?", "nope", "", "?!"):
            print(is_palindrome(text), repr(text))

        left, right = 2, 5
        window = list(range(10))[left:right + 1]
        print(len(window), "items:", right - left + 1, "and not", right - left)
        '''),
    ], [
        video('Ryan Schachte', 'MK-NZ4hN7rs', 'Sliding window technique, algorithmic mental models'),
        video('NeetCode', '1pkOgXD63yU', 'Sliding window: best time to buy and sell stock'),
        docs('library/collections.html#collections.deque', 'deque'),
        rp('python-practice-problems', 'Python practice problems: get ready for your next interview'),
        HANDBOOK, NEETCODE,
    ], search='two pointers sliding window python leetcode'),

    'Stacks, queues, and linked lists': extra([
        page('Worked example: an editor with undo and redo', [
            'Two stacks are enough. Each action goes onto the undo stack. Undo moves it to the redo stack, and redo moves it back.',
            'An important detail: after a *new* action, the redo stack must be emptied. The old future no longer fits.',
        ], '''
        class Editor:
            def __init__(self):
                self.text, self.undos, self.redos = "", [], []

            def type(self, words):
                self.undos.append(self.text)
                self.redos.clear()
                self.text += words

            def undo(self):
                if self.undos:
                    self.redos.append(self.text)
                    self.text = self.undos.pop()

            def redo(self):
                if self.redos:
                    self.undos.append(self.text)
                    self.text = self.redos.pop()

        editor = Editor()
        editor.type("Hello")
        editor.type(" world")
        editor.undo()
        print(editor.text)
        editor.redo()
        print(editor.text)
        editor.undo()
        editor.type(" Ada")
        editor.redo()                 # nothing to redo any more
        print(editor.text)
        '''),
        page('Going deeper: heaps, and circles in a list', [
            'A **heap** always gives you the *smallest* item first. Adding and removing take O(log n). Use `heapq` for "the k largest", "the next event", and "merge sorted lists". For the k largest, keep a heap of only k items, and throw out the smallest each time: O(n log k).',
            'Does a linked list run in a circle? Let a slow pointer take one step and a fast one two. If there is a circle, the fast one catches up with the slow one, as on a running track. This needs no extra memory, and is called **Floyd’s algorithm**.',
        ], '''
        import heapq

        def k_largest(numbers, k):
            heap = []
            for number in numbers:
                heapq.heappush(heap, number)
                if len(heap) > k:
                    heapq.heappop(heap)          # throw out the smallest
            return sorted(heap, reverse=True)

        print(k_largest([5, 1, 9, 3, 7, 8], 3))
        print(list(heapq.merge([1, 4, 9], [2, 3, 10])))

        tasks = []
        for priority, name in [(2, "write tests"), (1, "fix login"), (3, "update docs")]:
            heapq.heappush(tasks, (priority, name))
        print([heapq.heappop(tasks)[1] for _ in range(3)])

        def has_circle(links, start):
            slow = fast = start
            while fast in links and links[fast] in links:
                slow, fast = links[slow], links[links[fast]]
                if slow == fast:
                    return True
            return False

        print(has_circle({1: 2, 2: 3, 3: 4, 4: 2}, 1), has_circle({1: 2, 2: 3}, 1))
        '''),
        page('Common mistakes', [
            '**Taking from an empty stack.** Check `if stack` before `pop()`. For brackets, the text `)` is the test that finds this.',
            '**Forgetting what is left over.** `((` has no wrong bracket, but two are still open at the end.',
            '**Using `list.pop(0)` as a queue.** It works, but it is slow for long lists.',
            '**Overwriting `next` too early**, so that the rest of the list is lost.',
        ], '''
        class Node:
            def __init__(self, value, next=None):
                self.value, self.next = value, next

        def to_list(node):
            values = []
            while node:
                values.append(node.value)
                node = node.next
            return values

        def reverse_wrong(head):
            before, node = None, head
            while node:
                node.next = before          # the rest of the list is lost here
                before, node = node, node.next
            return before

        print(to_list(reverse_wrong(Node(1, Node(2, Node(3))))), "<- 2 and 3 are gone")

        def pop_safely(stack):
            return stack.pop() if stack else None

        print(pop_safely([]), pop_safely([1, 2]))
        '''),
    ], [
        fcc('8hly31xKli0', 'Algorithms and data structures, full course for beginners'),
        fcc('pkYVOmU3MgA', 'Data structures and algorithms in Python'),
        docs('library/heapq.html', 'heapq'),
        docs('library/collections.html#collections.deque', 'deque'),
        rp('how-to-implement-python-stack', 'How to implement a Python stack'),
        rp('linked-lists-python', 'Linked lists in Python: an introduction'),
        rp('python-heapq-module', 'The Python heapq module: using heaps and priority queues'),
        NEETCODE,
    ], search='stack queue linked list interview questions python'),

    'Binary trees': extra([
        page('Worked example: insert and search', [
            'Insert goes left or right until it finds an empty place. Search takes the same way. We count the steps.',
            'The same 15 values give two very different trees: in a mixed order, a search takes at most 4 steps. In sorted order, the tree is a chain, and a search takes up to 15.',
        ], '''
        class Node:
            def __init__(self, value):
                self.value, self.left, self.right = value, None, None

        def insert(root, value):
            if root is None:
                return Node(value)
            if value < root.value:
                root.left = insert(root.left, value)
            elif value > root.value:
                root.right = insert(root.right, value)
            return root

        def steps_to(root, value):
            steps = 0
            while root:
                steps += 1
                if value == root.value:
                    return steps
                root = root.left if value < root.value else root.right

        def build(values):
            root = None
            for value in values:
                root = insert(root, value)
            return root

        mixed = build([8, 4, 12, 2, 6, 10, 14, 1, 3, 5, 7, 9, 11, 13, 15])
        chain = build(range(1, 16))
        print("mixed: up to", max(steps_to(mixed, n) for n in range(1, 16)), "steps")
        print("sorted: up to", max(steps_to(chain, n) for n in range(1, 16)), "steps")
        '''),
        page('Going deeper: tries and common ancestors', [
            'A **trie** is a tree of letters. Each path from the root spells a word, so it finds all words that start with the same letters very quickly. Search boxes use it for their suggestions.',
            '**The lowest common ancestor** is a popular question: which node is the last one that two nodes have in common? Recursion answers it in a few lines. If one value is found on the left and the other on the right, then this node is the answer.',
        ], '''
        class Trie:
            def __init__(self, words=()):
                self.root = {}
                for word in words:
                    node = self.root
                    for letter in word:
                        node = node.setdefault(letter, {})
                    node["end"] = True

            def starting_with(self, text):
                node = self.root
                for letter in text:
                    if letter not in node:
                        return []
                    node = node[letter]
                found = []
                def walk(node, word):
                    for key in sorted(node):
                        if key == "end":
                            found.append(word)
                        else:
                            walk(node[key], word + key)
                walk(node, text)
                return found

        print(Trie(["tea", "team", "ten", "toast"]).starting_with("te"))

        def common(tree, a, b):
            if tree is None or tree[0] in (a, b):
                return tree and tree[0]
            left, right = common(tree[1], a, b), common(tree[2], a, b)
            return tree[0] if left and right else left or right

        leaf = lambda value: (value, None, None)
        tree = (8, (3, leaf(1), leaf(6)), (10, None, leaf(14)))
        print(common(tree, 1, 6), common(tree, 1, 14), common(tree, 3, 6))
        '''),
        page('Common mistakes', [
            '**Forgetting `None`.** The first lines of almost every tree function are `if node is None: return …`.',
            '**Comparing only with the children.** In a search tree, the *whole* left part must be smaller.',
            '**Calculating the depth again for every node.** It is easy to turn O(n) into O(n²). Return the depth together with the answer.',
        ], '''
        def build(depth):
            return None if depth == 0 else (depth, build(depth - 1), build(depth - 1))

        visits = 0
        def depth(tree):
            global visits
            visits += 1
            return 0 if tree is None else 1 + max(depth(tree[1]), depth(tree[2]))

        def balanced_slow(tree):
            if tree is None:
                return True
            return abs(depth(tree[1]) - depth(tree[2])) <= 1 and balanced_slow(tree[1]) and balanced_slow(tree[2])

        def check(tree):
            """Return the depth, or None if the tree is not balanced."""
            global visits
            visits += 1
            if tree is None:
                return 0
            left, right = check(tree[1]), check(tree[2])
            if left is None or right is None or abs(left - right) > 1:
                return None
            return 1 + max(left, right)

        tree = build(10)
        for function in (balanced_slow, check):
            visits = 0
            function(tree)
            print(function.__name__, "visits", f"{visits:,}", "nodes")
        '''),
    ], [
        fcc('fAAZixBzIAI', 'Binary tree algorithms for technical interviews, full course'),
        fcc('pkYVOmU3MgA', 'Data structures and algorithms in Python'),
        docs('library/collections.html#collections.deque', 'deque'),
        ('article', 'VisuAlgo: watch a binary search tree at work', 'https://visualgo.net/en/bst'),
        rp('python-thinking-recursively', 'Thinking recursively in Python'),
        NEETCODE,
    ], search='binary tree interview questions python'),

    'Graphs: BFS and DFS': extra([
        page('Worked example: out of the maze', [
            'In a maze, BFS numbers the cells like a wave: 0 at the start, then 1, 2, and so on. The number at the goal is the length of the shortest way.',
            'We print the numbers of the wave (the last digit only), so that you can see how it spreads.',
        ], '''
        from collections import deque

        MAZE = ["S.#.....",
                ".##.###.",
                ".....#..",
                ".###...G"]

        def solve(maze):
            cells = {(r, c): cell for r, row in enumerate(maze) for c, cell in enumerate(row)}
            start = next(place for place, cell in cells.items() if cell == "S")
            distance, queue = {start: 0}, deque([start])
            while queue:
                r, c = queue.popleft()
                for place in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if cells.get(place, "#") != "#" and place not in distance:
                        distance[place] = distance[r, c] + 1
                        queue.append(place)
            for r, row in enumerate(maze):
                print("".join(str(distance[r, c] % 10) if (r, c) in distance else "#" for c in range(len(row))))
            goal = next(place for place, cell in cells.items() if cell == "G")
            return distance.get(goal)

        print("steps:", solve(MAZE))
        '''),
        page('Going deeper: roads of different lengths', [
            'BFS counts steps. If the edges have different costs, such as minutes or prices, you need **Dijkstra’s algorithm**: always continue from the place that is *cheapest to reach so far*. A heap gives you this place quickly.',
            'When a place comes out of the heap for the first time, its cost is final, because every other way there would be at least as expensive. This works only if no edge has a negative cost.',
            'Navigation apps use improved versions of it, and network routers find their routes in the same way.',
        ], '''
        import heapq

        ROADS = {
            "home": {"school": 4, "shop": 1},
            "shop": {"school": 2, "office": 7},
            "school": {"office": 1},
            "office": {},
        }

        def cheapest(graph, start):
            costs, heap = {}, [(0, start)]
            while heap:
                cost, place = heapq.heappop(heap)
                if place in costs:
                    continue                      # we already knew a cheaper way
                costs[place] = cost
                print(f"  {place} costs {cost}")
                for neighbour, extra in graph[place].items():
                    if neighbour not in costs:
                        heapq.heappush(heap, (cost + extra, neighbour))
            return costs

        print("to the office:", cheapest(ROADS, "home")["office"], "minutes")
        '''),
        page('Common mistakes', [
            '**Marking nodes as seen too late.** Mark them when you put them *into* the queue. If you wait until they come out, the same node can be in the queue many times.',
            '**Storing an edge in one direction only.** A friendship goes both ways, so add both.',
            '**Mixing up rows and columns.** It is `grid[row][column]`, so first y and then x.',
        ], '''
        from collections import deque

        size = 9
        def neighbours(cell):
            r, c = cell
            return [(r + a, c + b) for a, b in ((0, 1), (1, 0)) if r + a < size and c + b < size]

        def visits(mark_early):
            queue, seen, count = deque([(0, 0)]), {(0, 0)} if mark_early else set(), 0
            while queue:
                cell = queue.popleft()
                count += 1
                seen.add(cell)
                for n in neighbours(cell):
                    if n not in seen:
                        if mark_early:
                            seen.add(n)
                        queue.append(n)
            return count

        print("marked when added:  ", visits(True), "visits")
        print("marked when visited:", f"{visits(False):,}", "visits")

        graph = {}
        for a, b in [("ada", "lin"), ("lin", "sam")]:
            graph.setdefault(a, []).append(b)
            graph.setdefault(b, []).append(a)
        print(graph)
        '''),
    ], [
        fcc('tWVWeAqZ0WU', 'Graph algorithms for technical interviews, full course'),
        video('NeetCode', 'utDu3Q7Flrw', 'Top 5 most common graph algorithms for coding interviews'),
        fcc('09_LlHjoEiY', 'Algorithms course, graph theory tutorial from a Google engineer'),
        docs('library/graphlib.html', 'graphlib: topological sorting'),
        ('article', 'VisuAlgo: watch DFS and BFS at work', 'https://visualgo.net/en/dfsbfs'),
        rp('queue-in-python', 'Python stacks, queues, and priority queues in practice'),
        NEETCODE,
    ], search='graph bfs dfs python tutorial'),

    'Dynamic programming and backtracking': extra([
        page('Worked example: how similar are two texts?', [
            'The **longest common subsequence** is the longest text that you get from both by crossing out letters. `git diff` is built on this idea.',
            '**State:** `best[i][j]` is the answer for the first `i` letters of `a` and the first `j` letters of `b`. **From smaller ones:** if the last letters are equal, take `best[i-1][j-1] + 1`. If not, leave one of the two letters out, and take the better result. **Base case:** with an empty text, the answer is 0.',
        ], '''
        def common_length(a, b):
            best = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
            for i in range(1, len(a) + 1):
                for j in range(1, len(b) + 1):
                    if a[i - 1] == b[j - 1]:
                        best[i][j] = best[i - 1][j - 1] + 1
                    else:
                        best[i][j] = max(best[i - 1][j], best[i][j - 1])
            print("     " + "  ".join(b))
            for letter, row in zip(" " + a, best):
                print(letter, row)
            return best[-1][-1]

        print(common_length("stone", "note"))
        '''),
        page('Going deeper: the knapsack, and less memory', [
            'The **knapsack** is the model for many problems: you have a budget, and each thing has a cost and a value. What is the most valuable choice? For each thing, you either take it or leave it.',
            'Often you need only the last row of the table, so one list is enough. Here, it is filled from right to left. From left to right, the same thing could be taken twice.',
            'The **N queens** show how backtracking rules out bad paths early. There are 16 million ways to place 8 queens in 8 columns, but the search looks at only about 2,000 positions.',
        ], '''
        def most_value(things, budget):
            best = [0] * (budget + 1)
            for cost, value in things:
                for money in range(budget, cost - 1, -1):
                    best[money] = max(best[money], best[money - cost] + value)
            return best[budget]

        print(most_value([(3, 40), (4, 50), (5, 70)], budget=8))

        tried = 0
        def queens(size, columns=()):
            global tried
            tried += 1
            row = len(columns)
            if row == size:
                return 1
            return sum(queens(size, columns + (c,)) for c in range(size)
                       if all(c != old and abs(c - old) != row - r for r, old in enumerate(columns)))

        print("solutions for 8 queens:", queens(8), "| positions tried:", f"{tried:,}", "instead of", f"{8 ** 8:,}")
        '''),
        page('Common mistakes', [
            '**Believing that the best next step is always best in the end.** That is a **greedy** solution. Sometimes it is right, but for coins such as 1, 3, and 4 it is wrong. Look for a counterexample.',
            '**Saving the list and not a copy.** With `result.append(chosen)`, all results point to the same list, which is empty at the end.',
            '**Starting with code.** First write down in one sentence what a state means.',
        ], '''
        def greedy(coins, amount):
            used = []
            for coin in sorted(coins, reverse=True):
                while amount >= coin:
                    amount -= coin
                    used.append(coin)
            return used

        print("greedy for 6:", greedy([1, 3, 4], 6), "but [3, 3] is shorter")

        def subsets(items, copy):
            result, chosen = [], []
            def choose(start):
                result.append(chosen[:] if copy else chosen)
                for i in range(start, len(items)):
                    chosen.append(items[i])
                    choose(i + 1)
                    chosen.pop()
            choose(0)
            return result

        print("without a copy:", subsets("ab", copy=False))
        print("with a copy:   ", subsets("ab", copy=True))
        '''),
    ], [
        video('CS Dojo', 'vYquumk4nWw', 'What is dynamic programming and how to use it'),
        fcc('oBt53YbR9Kk', 'Dynamic programming, learn to solve algorithmic problems'),
        docs('library/functools.html#functools.cache', 'functools.cache'),
        docs('library/itertools.html', 'itertools'),
        rp('fibonacci-sequence-python', 'A Python guide to the Fibonacci sequence'),
        EXERCISM, NEETCODE,
    ], search='dynamic programming python beginners'),
}

CHAPTERS = [CODING_1, CODING_2]
