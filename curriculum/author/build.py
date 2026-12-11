"""Verify every lesson by running it, then write the files the lab serves.

    python -B curriculum/author/build.py

For each coding exercise the reference solution must pass every step check and the
starter must not. Example and "predict" outputs come from running the code, never
from typing them by hand. The step checks run through the same helper text the
browser uses (web/python-worker.js), so a check cannot pass here and fail there.
"""

import ast
import asyncio
import contextlib
import io
import json
import os
import random
import re
import sys
import tempfile
import time
import urllib.parse
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
CURRICULUM = HERE.parent
ROOT = CURRICULUM.parent
sys.path.insert(0, str(HERE))

import matplotlib  # noqa: E402

matplotlib.use('Agg')
import matplotlib.pyplot  # noqa: E402
warnings.filterwarnings('ignore')

sys.path.insert(0, str(HERE / "content"))
from content import EXTRAS, PATHS, PLACEMENT  # noqa: E402
from dsl import RESOURCE_KINDS  # noqa: E402

FREE_CHAPTERS = 2          # guests can study the first two chapters
QUIZ_BASE = 100            # chapter quizzes are stored under IDs above this
IDS_FILE = HERE / 'ids.json'
QUIZ_LENGTH = 10
PACKAGES = {'numpy', 'pandas', 'matplotlib', 'scikit-learn', 'sqlite3', 'beautifulsoup4'}
LEVELS = ('Beginner', 'Intermediate', 'Advanced')


class AuthoringError(Exception):
    pass


def _checks_runner():
    source = (ROOT / 'web/python-worker.js').read_text(encoding='utf-8')
    match = re.search(r'# CHECKS-BEGIN\n(.*?)# CHECKS-END', source, re.S)
    namespace = {}
    exec(match.group(1), namespace)  # noqa: S102 - our own helper text
    return namespace['_run_checks']


RUN_CHECKS = _checks_runner()


class LimitedBuffer(io.StringIO):
    """Stops runaway printing, like the browser's output cap."""

    def write(self, text):
        if self.tell() > 200_000:
            raise TimeoutError('too much output (endless loop?)')
        return super().write(text)


def deadline_tracer(limit):
    """A trace function that raises once code has run for `limit` seconds (endless loops in starters)."""
    end = time.monotonic() + limit

    def tracer(frame, event, arg):
        if time.monotonic() > end:
            raise TimeoutError(f'stopped after {limit} seconds (endless loop?)')
        return tracer
    return tracer


def execute(code, label, files=None, checks=None):
    """Run code like the browser: fresh __main__ namespace, top-level await allowed,
    stdout and stderr together, in an empty folder. Returns (namespace, output, error), plus the
    results of `checks` evaluated in that same folder when checks are given (as the browser does)."""
    buffer = LimitedBuffer()
    namespace = {'__name__': '__main__'}
    error = None
    previous = os.getcwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.chdir(folder)
        for name, contents in (files or {}).items():
            Path(name).write_text(contents, encoding='utf-8')
        try:
            with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
                compiled = compile(code, f'<{label}>', 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                sys.settrace(deadline_tracer(20))
                try:
                    result = eval(compiled, namespace)  # noqa: S307 - authored lesson code
                finally:
                    sys.settrace(None)
                if asyncio.iscoroutine(result):
                    asyncio.run(result)
        except Exception as caught:  # noqa: BLE001 - reported to the author
            error = f'{type(caught).__name__}: {caught}'
        output = buffer.getvalue().strip()
        try:
            results = RUN_CHECKS(namespace, code, output, checks) if checks is not None else None
        finally:
            os.chdir(previous)
            matplotlib.pyplot.close('all')
        if folder in output or str(ROOT) in output:
            raise AuthoringError(f'{label} printed a local path:\n{output[:600]}')
    return (namespace, output, error) if checks is None else (namespace, output, error, results)


def run(code, label, files=None):
    namespace, output, error = execute(code, label, files)
    if error:
        raise AuthoringError(f'{label} raised {error}\n{output[:800]}')
    if 'Traceback (most recent call last)' in output:
        raise AuthoringError(f'{label} printed a traceback:\n{output[:800]}')
    return namespace, output


def shuffled(choices, seed, slot):
    """The correct choice is written first. Place it at a balanced slot and shuffle the rest."""
    wrong = list(choices[1:])
    random.Random(seed).shuffle(wrong)
    position = slot % len(choices)
    return wrong[:position] + [choices[0]] + wrong[position:], position


class Slots:
    """Hands out correct-answer positions so each position is used about equally."""

    def __init__(self, seed):
        self.random = random.Random(seed)
        self.counts = {}

    def take(self, width):
        counts = self.counts.setdefault(width, [0] * width)
        fewest = min(counts)
        options = [slot for slot, count in enumerate(counts) if count == fewest]
        slot = self.random.choice(options)
        counts[slot] += 1
        return slot


def check_choices(choices, label):
    if len(choices) < 3 or len(set(map(str, choices))) != len(choices):
        raise AuthoringError(f'{label} needs at least three different choices')


def compile_extras(source, label, packages):
    """Extra Learn pages and the free resources for one lesson."""
    item = EXTRAS.get(source['title'])
    if item is None:
        raise AuthoringError(f'{label} has no entry in EXTRAS (extra pages and resources)')
    if not source.get('project') and len(item['pages']) < 2:
        raise AuthoringError(f'{label} needs at least two extra Learn pages')
    cards = []
    for index, extra_page in enumerate(item['pages'], 1):
        if not extra_page['heading'] or not extra_page['text']:
            raise AuthoringError(f'{label} page {index} needs a heading and text')
        page_packages = sorted({*packages, *extra_page['packages']})
        _, output = run(extra_page['example'], f'{label} page {index}')
        cards.append({'type': 'concept', 'heading': extra_page['heading'], 'text': extra_page['text'],
                      'code': extra_page['example'], 'output': output, 'packages': page_packages})
    resources = list(item['resources'])
    kinds = {resource['kind'] for resource in resources}
    if not {'video', 'docs'} <= kinds:
        raise AuthoringError(f'{label} needs at least one video and one docs resource')
    for resource in resources:
        if resource['kind'] not in RESOURCE_KINDS or not resource['url'].startswith('https://') or not resource['title']:
            raise AuthoringError(f'{label}: bad resource {resource}')
    if len({resource['url'] for resource in resources}) != len(resources):
        raise AuthoringError(f'{label} lists a resource twice')
    search = item['search'] or f"python {source['title']}"
    resources.append({'kind': 'video', 'title': f'More videos: search YouTube for “{search}”',
                      'url': 'https://www.youtube.com/results?search_query=' + urllib.parse.quote_plus(search)})
    return cards, resources


def compile_coding(item, label, packages):
    for name in item['packages']:
        if name not in PACKAGES:
            raise AuthoringError(f'{label}: unknown package {name}')
    if not item['steps']:
        raise AuthoringError(f'{label} has no steps')
    if item['type'] == 'blanks' and '____' not in item['starter']:
        raise AuthoringError(f'{label}: a blanks exercise needs ____ in the starter')
    checks = [check for step in item['steps'] for check in step['checks']]
    for expression in checks:
        compile(expression, f'<{label} check>', 'eval')
    files = item['files']
    _, expected, error, results = execute(item['solution'], label, files, checks)
    if error:
        raise AuthoringError(f'{label} solution raised {error}\n{expected[:600]}')
    if not all(results):
        failing = [expression for expression, passed in zip(checks, results) if not passed]
        raise AuthoringError(f'{label}: the solution fails checks {failing}\nOutput:\n{expected[:600]}')
    *_, starter_results = execute(item['starter'], label + ' starter', files, checks)
    if all(starter_results):
        raise AuthoringError(f'{label}: the starter already passes every check')
    return {'type': item['type'], 'title': item['title'], 'intro': item['intro'], 'steps': item['steps'],
            'starter': item['starter'], 'solution': item['solution'], 'expected': expected, 'hint': item['hint'],
            'packages': sorted({*packages, *item['packages']}), 'files': files}


def compile_exercise(item, label, slots, packages):
    kind = item['type']
    if kind in ('code', 'blanks', 'fix'):
        return compile_coding(item, label, packages)
    if kind == 'predict':
        check_choices(item['choices'], label)
        _, output = run(item['code'], label)
        if output != item['choices'][0]:
            raise AuthoringError(f'{label}: the code prints {output!r}, the answer says {item["choices"][0]!r}')
        choices, correct = shuffled(item['choices'], label, slots.take(len(item['choices'])))
        return {'type': kind, 'title': item['title'], 'code': item['code'], 'choices': choices, 'correct': correct,
                'explanation': item['explanation'], 'packages': sorted({*packages, *item['packages']})}
    if kind == 'choice':
        check_choices(item['choices'], label)
        if item['code']:
            run(item['code'], label)
        choices, correct = shuffled(item['choices'], label, slots.take(len(item['choices'])))
        return {'type': kind, 'title': item['title'], 'question': item['question'], 'code': item['code'],
                'choices': choices, 'correct': correct, 'explanation': item['explanation']}
    if kind == 'order':
        lines = item['solution'].split('\n')
        if len(lines) < 3:
            raise AuthoringError(f'{label}: ordering needs at least three lines')
        _, expected = run(item['solution'], label)
        if not expected:
            raise AuthoringError(f'{label}: the ordered program must print something')
        shuffled_lines = list(lines)
        generator = random.Random(label)
        while shuffled_lines == lines:
            generator.shuffle(shuffled_lines)
        return {'type': kind, 'title': item['title'], 'prompt': item['prompt'], 'lines': shuffled_lines,
                'solution': item['solution'], 'expected': expected, 'explanation': item['explanation'],
                'packages': list(packages)}
    raise AuthoringError(f'{label}: unknown exercise type {kind}')


def compile_quiz(number, questions, label):
    if len(questions) != QUIZ_LENGTH:
        raise AuthoringError(f'{label} quiz has {len(questions)} questions; it needs {QUIZ_LENGTH}')
    slots = Slots(f'quiz-{number}')
    compiled = []
    for index, item in enumerate(questions):
        question, correct, wrong, explanation = item[:4]
        source = item[4] if len(item) > 4 else None
        choices = [correct, *wrong]
        if len(choices) != 4 or len(set(choices)) != 4:
            raise AuthoringError(f'{label} quiz question {index + 1} needs four different choices')
        if source is not None:
            _, output = run(source, f'{label} quiz question {index + 1}')
            if output != correct:
                raise AuthoringError(f'{label} quiz question {index + 1}: code prints {output!r}, answer says {correct!r}')
            question = f'{question}\n\n{source}'
        options, answer = shuffled(choices, f'quiz-{number}-{index}', slots.take(4))
        compiled.append({'question': question, 'choices': options, 'correct': answer, 'explanation': explanation})
    return compiled


class PermanentIds:
    """Saved progress is stored under a lesson's or quiz's ID, so an ID must never change or be reused.
    ids.json remembers every ID by title. New lessons get the next free ID wherever they are inserted;
    the position shown to learners is a separate number."""

    def __init__(self):
        self.saved = json.loads(IDS_FILE.read_text(encoding='utf-8')) if IDS_FILE.exists() else {'lessons': {}, 'quizzes': {}}
        self.used = {'lessons': set(), 'quizzes': set()}
        for kind, entries in self.saved.items():
            if len(set(entries.values())) != len(entries):
                raise AuthoringError(f'{IDS_FILE.name} uses one ID twice under {kind}')

    def get(self, kind, title):
        entries = self.saved[kind]
        if title not in entries:
            entries[title] = max(entries.values(), default=QUIZ_BASE if kind == 'quizzes' else 0) + 1
        self.used[kind].add(title)
        return entries[title]

    def save(self):
        for kind, entries in self.saved.items():
            gone = sorted(set(entries) - self.used[kind])
            if gone:
                raise AuthoringError(f'{IDS_FILE.name} lists {kind} that no longer exist: {gone}. If you renamed one, '
                                     'rename it there too, so learners keep their progress.')
        IDS_FILE.write_text(json.dumps(self.saved, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def main():
    catalog = {'paths': [], 'chapters': [], 'lessons': [], 'placement': []}
    lessons, quizzes = {}, {}
    ids = PermanentIds()
    number = 0
    chapter_number = 0
    certificate_tasks = []
    seen_titles = set()
    used_titles = set()
    for path in PATHS:
        if path['level'] not in LEVELS:
            raise AuthoringError(f"{path['title']}: level must be one of {LEVELS}")
        path_chapters = []
        units = [(chapter, False) for chapter in path['chapters']] + [(None, True)]
        for chapter, is_project in units:
            if is_project:
                chapter_lessons = [path['project']]
                current_chapter = None
            else:
                chapter_number += 1
                current_chapter = chapter_number
                chapter_lessons = chapter['lessons']
                path_chapters.append(chapter_number)
            lesson_ids = []
            for source in chapter_lessons:
                number += 1
                label = f"Lesson {number} ({source['title']})"
                if source['title'] in seen_titles:
                    raise AuthoringError(f'Duplicate lesson title: {source["title"]}')
                seen_titles.add(source['title'])
                lesson_id = ids.get('lessons', source['title'])
                if not source['goals'] or not source['concept'] or not source['exercises']:
                    raise AuthoringError(f'{label} needs goals, a concept, and exercises')
                slots = Slots(f'lesson-{number}')
                packages = source['packages']
                _, example_output = run(source['example'], label + ' example')
                extra_cards, resources = compile_extras(source, label, packages)
                used_titles.add(source['title'])
                cards = [{'type': 'concept', 'heading': 'Learn', 'text': source['concept'], 'code': source['example'],
                          'output': example_output, 'packages': packages}, *extra_cards]
                tasks = []
                for index, item in enumerate(source['exercises'], 1):
                    exercise = compile_exercise(item, f'{label} exercise {index}', slots, packages)
                    exercise['id'] = f'ex-{index}'
                    cards.append(exercise)
                    tasks.append({'id': exercise['id'], 'kind': 'python', 'title': exercise['title'], 'type': exercise['type']})
                for index, item in enumerate(source['bonus'], 1):
                    exercise = compile_exercise(item, f'{label} bonus {index}', slots, packages)
                    exercise['id'] = f'bonus-{index}'
                    exercise['optional'] = True
                    cards.append(exercise)
                    tasks.append({'id': exercise['id'], 'kind': 'python', 'title': exercise['title'],
                                  'type': exercise['type'], 'optional': True})
                free = current_chapter is not None and current_chapter <= FREE_CHAPTERS
                summary = {'day': lesson_id, 'number': number, 'title': source['title'], 'path': path['id'], 'chapter': current_chapter,
                           'level': path['level'], 'minutes': source['minutes'] + 3 * len(extra_cards), 'goals': source['goals'],
                           'learn': len(cards) - len(tasks), 'resources': resources,
                           'free': free, 'project': bool(source.get('project')), 'tasks': tasks}
                if path['kind'] == 'core':
                    summary['certificate'] = True
                    certificate_tasks += [f"{lesson_id}:{task['id']}" for task in tasks if not task.get('optional')]
                catalog['lessons'].append(summary)
                lessons[str(lesson_id)] = {'lesson': {**summary, 'cards': cards}}
                lesson_ids.append(lesson_id)
            if is_project:
                project_id = lesson_ids[0]
            else:
                label = f"Chapter {current_chapter} ({chapter['title']})"
                quiz_number = ids.get('quizzes', chapter['title'])
                quizzes[str(quiz_number)] = {'free': current_chapter <= FREE_CHAPTERS,
                                             'questions': compile_quiz(quiz_number, chapter['quiz'], label)}
                sheet = []
                for title, source_code, note in chapter['cheatsheet']:
                    run(source_code, f'{label} cheat sheet {title}')
                    sheet.append({'title': title, 'code': C(source_code), 'note': note})
                catalog['chapters'].append({'number': current_chapter, 'title': chapter['title'],
                                            'summary': chapter['summary'], 'path': path['id'],
                                            'lessons': lesson_ids, 'quiz': quiz_number, 'cheatsheet': sheet})
        catalog['paths'].append({'id': path['id'], 'title': path['title'], 'level': path['level'],
                                 'summary': path['summary'], 'kind': path['kind'], 'docs': path['docs'],
                                 'chapters': path_chapters, 'project': project_id})
    titles = {chapter['title']: chapter['number'] for chapter in catalog['chapters']}
    slots = Slots('placement')
    for index, (chapter_title, question, correct, wrong, explanation, *source) in enumerate(PLACEMENT):
        if chapter_title not in titles:
            raise AuthoringError(f'Placement question {index + 1} names an unknown chapter: {chapter_title}')
        choices = [correct, *wrong]
        check_choices(choices, f'Placement question {index + 1}')
        if source:
            _, output = run(source[0], f'Placement question {index + 1}')
            if output != correct:
                raise AuthoringError(f'Placement question {index + 1}: code prints {output!r}, answer says {correct!r}')
        options, answer = shuffled(choices, f'placement-{index}', slots.take(len(choices)))
        catalog['placement'].append({'chapter': titles[chapter_title], 'question': question,
                                     'code': source[0] if source else '', 'choices': options, 'correct': answer,
                                     'explanation': explanation})
    unused = set(EXTRAS) - used_titles
    if unused:
        raise AuthoringError(f'EXTRAS has entries for lessons that do not exist: {sorted(unused)}')
    core_projects = [path['project'] for path in catalog['paths'] if path['kind'] == 'core']
    catalog['finalProject'] = f'{core_projects[-1]}:ex-1'
    catalog['certificateTasks'] = len(certificate_tasks)
    ids.save()
    write('catalog.json', catalog)
    write('lessons.json', lessons)
    write('quizzes.json', quizzes)
    exercises = sum(len(item['lesson']['tasks']) for item in lessons.values())
    print(f"Verified {len(catalog['paths'])} paths, {len(catalog['chapters'])} chapters, {number} lessons, "
          f"{exercises} exercises, {sum(len(q['questions']) for q in quizzes.values())} quiz questions, "
          f"and {len(catalog['placement'])} placement questions.")


def C(text):
    from textwrap import dedent
    return dedent(text).strip('\n')


def write(name, data):
    (CURRICULUM / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    try:
        main()
    except AuthoringError as error:
        sys.exit(f'Authoring check failed: {error}')
