"""Compile the authored lessons into the JSON files the lab serves.

Every topic example, practice solution, task solution, and code-based quiz question
is executed here, so expected outputs are produced by Python rather than typed by
hand. Reference solutions stay in this folder and are never sent to learners.

    python -B curriculum/author/compile.py      # then: npm run build:curriculum
"""

import ast
import asyncio
import contextlib
import io
import json
import os
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CURRICULUM = HERE.parent
sys.path.insert(0, str(HERE))

from advanced_1 import DAYS as ADVANCED_1  # noqa: E402
from advanced_2 import DAYS as ADVANCED_2  # noqa: E402
from challenges import CHALLENGES  # noqa: E402
from quizzes_advanced import QUIZZES  # noqa: E402


class AuthoringError(Exception):
    pass


def run(code, label):
    """Run code the way the browser lab does: a fresh __main__ namespace, top-level
    await allowed, stdout and stderr captured together, inside an empty folder."""
    buffer = io.StringIO()
    namespace = {'__name__': '__main__'}
    previous = os.getcwd()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.chdir(folder)
        try:
            with contextlib.redirect_stdout(buffer), contextlib.redirect_stderr(buffer):
                compiled = compile(code, f'<{label}>', 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                result = eval(compiled, namespace)  # noqa: S307 - authored lesson code
                if asyncio.iscoroutine(result):
                    asyncio.run(result)
        except Exception as error:
            raise AuthoringError(f'{label} raised {type(error).__name__}: {error}\n{buffer.getvalue()}') from error
        finally:
            os.chdir(previous)
    output = buffer.getvalue().strip()
    # Output is shown to learners as the expected answer: it must not be an accidental
    # traceback, and must not depend on where this machine keeps its files.
    if 'Traceback (most recent call last)' in output or str(Path(__file__).parent.parent.parent) in output or folder in output:
        raise AuthoringError(f'{label} printed a traceback or a local path:\n{output[:800]}')
    return output


def check_starter(code, label):
    compile(code, f'<{label} starter>', 'exec', flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)


def shuffled(choices, seed, slot):
    """Authors list the correct choice first. Put it at a balanced position (slot cycles
    through every position) and shuffle the wrong answers around it reproducibly."""
    wrong = list(choices[1:])
    random.Random(seed).shuffle(wrong)
    position = slot % len(choices)
    return wrong[:position] + [choices[0]] + wrong[position:], position


def balanced_slots(count, width, seed):
    """Correct-answer positions used equally often, in an unpredictable order."""
    generator = random.Random(seed)
    start = generator.randrange(width)
    slots = [(start + slot) % width for slot in range(count)]
    generator.shuffle(slots)
    return slots


def compile_task(task, label):
    check_starter(task['starter'], label)
    expected = run(task['solution'], label)
    if not expected:
        raise AuthoringError(f'{label} prints nothing')
    starter_output = None
    with contextlib.suppress(AuthoringError):
        starter_output = run(task['starter'], label + ' starter')
    if starter_output == expected:
        raise AuthoringError(f'{label}: the starter already solves the task')
    result = {'id': task['id'], 'title': task['title'], 'kind': 'python', 'prompt': task['prompt'],
              'starter': task['starter'], 'expected': expected, 'hint': task['hint']}
    if task.get('optional'):
        result['optional'] = True
    if task.get('packages'):
        result['packages'] = task['packages']
    return result


def compile_day(day):
    label = f"Day {day['day']}"
    topics = []
    check_slots = balanced_slots(len(day['topics']), 3, f"check-slots-{day['day']}")
    for index, topic in enumerate(day['topics']):
        name = f'{label} topic {index + 1}'
        compiled = {'title': topic['title'], 'text': topic['text'], 'code': topic['code'],
                    'output': run(topic['code'], name)}
        if topic.get('variation'):
            compiled['variation'] = topic['variation']
        question, choices, explanation = topic['check']
        options, correct = shuffled(choices, f"{day['day']}-check-{index}", check_slots[index])
        compiled['check'] = [question, options, correct, explanation]
        practice = topic['practice']
        check_starter(practice['starter'], name + ' practice')
        compiled['practice'] = {'prompt': practice['prompt'], 'starter': practice['starter'],
                                'expected': run(practice['solution'], name + ' practice'), 'hint': practice['hint']}
        topics.append(compiled)
    tasks = [compile_task(task, f"{label} {task['id']}") for task in day['tasks']]
    ids = [task['id'] for task in tasks]
    if ids[:3] != ['exercise-1', 'exercise-2', 'project']:
        raise AuthoringError(f'{label}: tasks must start with exercise-1, exercise-2, project')
    return {
        'day': day['day'], 'title': day['title'], 'summary': day['summary'], 'source': day['source'],
        'guide': day['guide'],
        'example': {'code': day['example'], 'result': run(day['example'], label + ' example')},
        'traceTitle': day['traceTitle'], 'trace': day['trace'], 'topics': topics, 'tasks': tasks,
    }


def compile_quiz(day, questions):
    if len(questions) != 15:
        raise AuthoringError(f'Quiz {day} has {len(questions)} questions; it needs 15 (5 easy, 5 medium, 5 hard)')
    compiled = []
    slots = balanced_slots(len(questions), 4, f'quiz-slots-{day}')
    for index, item in enumerate(questions):
        question, correct, wrong, explanation = item[:4]
        code = item[4] if len(item) > 4 else None
        choices = [correct, *wrong]
        if len(choices) != 4 or len(set(choices)) != 4:
            raise AuthoringError(f'Quiz {day} question {index + 1} needs four different choices')
        if code is not None:
            actual = run(code, f'Quiz {day} question {index + 1}')
            if actual != correct:
                raise AuthoringError(f'Quiz {day} question {index + 1}: code prints {actual!r}, answer says {correct!r}')
            question = f'{question}\n\n{code}'
        options, answer = shuffled(choices, f'quiz-{day}-{index}', slots[index])
        compiled.append({'question': question, 'choices': options, 'correct': answer, 'explanation': explanation})
    return compiled


def write(name, data):
    (CURRICULUM / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    days = [compile_day(day) for day in [*ADVANCED_1, *ADVANCED_2]]
    numbers = [day['day'] for day in days]
    if numbers != list(range(37, 37 + len(days))):
        raise AuthoringError(f'Advanced days must be consecutive from 37: {numbers}')
    challenges = {}
    for day, tasks in sorted(CHALLENGES.items()):
        challenges[str(day)] = [compile_task({**task, 'optional': True}, f'Day {day} {task["id"]}') for task in tasks]
    quizzes = {str(day): compile_quiz(day, questions) for day, questions in sorted(QUIZZES.items())}
    if sorted(map(int, quizzes)) != numbers:
        raise AuthoringError('Every advanced day needs a quiz')
    write('advanced-course.json', days)
    write('challenges.json', challenges)
    write('quizzes-4.json', quizzes)
    tasks = sum(len(day['tasks']) for day in days) + sum(map(len, challenges.values()))
    print(f'Compiled {len(days)} advanced days, {tasks} verified tasks, and {sum(map(len, quizzes.values()))} quiz questions.')


if __name__ == '__main__':
    try:
        main()
    except AuthoringError as error:
        sys.exit(f'Authoring check failed: {error}')
