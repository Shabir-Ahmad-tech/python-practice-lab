"""A small language for writing lessons. Content modules build paths with these helpers;
build.py verifies every piece by running it and writes the JSON the site serves.

Shapes
------
path(id, title, level, summary, chapters, project, kind='core')
chapter(title, summary, lessons, quiz, cheatsheet)
lesson(title, goals, concept, example, exercises, minutes=10, bonus=())
    concept: list of short paragraphs. `backticks` render as code.
    example: runnable code shown with a Run button.

Exercises (the correct choice is always written first; the compiler shuffles):
    code(title, steps, starter, solution, intro='', hint='')   guided code with checked steps
    blanks(...)   same as code; the starter contains ____ to fill in
    fix(...)      same as code; the starter contains a bug to fix
    predict(code, correct, wrong, explain)                      predict the printed output
    order(prompt, solution, explain='')                          put shuffled lines in order
    choice(question, correct, wrong, explain, code=None)         one correct answer

    step(text, *checks)  where each check is (python_expression, message_if_false)
    Expressions see: output, lines, var(name), call(fn, *args), printed(fn, *args),
    calls(name), defines(name), uses('For'), has(regex), count(regex), ns, code, isclose.

quiz entries: (question, correct, [wrong, wrong, wrong], explanation[, code])
cheatsheet entries: (title, code, note)
"""

from textwrap import dedent


def C(text):
    """Dedent a triple-quoted code block."""
    return dedent(text).strip('\n')


def step(text, *checks):
    for check in checks:
        assert isinstance(check, tuple) and len(check) == 2, f'Each check is (expression, message): {text}'
    return {'text': text, 'checks': [expression for expression, _ in checks],
            'messages': [message for _, message in checks]}


def _coding(kind, title, steps, starter, solution, intro='', hint='', packages=(), files=None, optional=False):
    return {'type': kind, 'title': title, 'intro': intro, 'steps': list(steps), 'starter': C(starter),
            'solution': C(solution), 'hint': hint, 'packages': list(packages), 'files': files or {},
            'optional': optional}


def code(title, steps, starter, solution, **options):
    return _coding('code', title, steps, starter, solution, **options)


def blanks(title, steps, starter, solution, **options):
    return _coding('blanks', title, steps, starter, solution, **options)


def fix(title, steps, starter, solution, **options):
    return _coding('fix', title, steps, starter, solution, **options)


def predict(source, correct, wrong, explain, packages=()):
    return {'type': 'predict', 'title': 'Predict the output', 'code': C(source), 'choices': [correct, *wrong],
            'explanation': explain, 'packages': list(packages)}


def order(prompt, solution, explain=''):
    return {'type': 'order', 'title': 'Put the code in order', 'prompt': prompt, 'solution': C(solution),
            'explanation': explain}


def choice(question, correct, wrong, explain, source=None):
    return {'type': 'choice', 'title': 'Quick check', 'question': question, 'code': C(source) if source else '',
            'choices': [correct, *wrong], 'explanation': explain}


def lesson(title, goals, concept, example, exercises, minutes=10, bonus=(), packages=()):
    return {'title': title, 'goals': list(goals), 'concept': list(concept), 'example': C(example),
            'exercises': list(exercises), 'bonus': list(bonus), 'minutes': minutes, 'packages': list(packages)}


def page(heading, text, example, packages=()):
    """An extra Learn page: a heading, a few paragraphs, and runnable code (worked example, common mistakes...)."""
    return {'heading': heading, 'text': list(text), 'example': C(example), 'packages': list(packages)}


RESOURCE_KINDS = ('video', 'docs', 'article', 'course', 'practice')


def extra(pages=(), resources=(), search=None):
    """Extra pages and free resources for one lesson, keyed by lesson title in an EXTRAS dictionary.
    resources are (kind, title, url) with kind in RESOURCE_KINDS. search is a YouTube search phrase."""
    return {'pages': list(pages), 'resources': [{'kind': k, 'title': t, 'url': u} for k, t, u in resources], 'search': search}


def project(title, goals, concept, example, exercises, minutes=45, packages=()):
    result = lesson(title, goals, concept, example, exercises, minutes, packages=packages)
    result['project'] = True
    return result


def chapter(title, summary, lessons, quiz, cheatsheet):
    return {'title': title, 'summary': summary, 'lessons': list(lessons), 'quiz': list(quiz),
            'cheatsheet': list(cheatsheet)}


def path(id, title, level, summary, chapters, project, kind='core', docs=''):
    return {'id': id, 'title': title, 'level': level, 'summary': summary, 'chapters': list(chapters),
            'project': project, 'kind': kind, 'docs': docs}
