"""Free learning resources. Every URL here was checked to load (videos through YouTube's oEmbed,
which confirms the video exists and returns its title). Re-check with: python -B curriculum/author/check_links.py"""

YOUTUBE = 'https://www.youtube.com/watch?v='


def corey(video_id, title):
    return ('video', f'Corey Schafer: {title}', YOUTUBE + video_id)


def fcc(video_id, title):
    return ('video', f'freeCodeCamp: {title}', YOUTUBE + video_id)


def mosh(video_id, title):
    return ('video', f'Programming with Mosh: {title}', YOUTUBE + video_id)


def docs(path, title):
    return ('docs', f'Python docs: {title}', 'https://docs.python.org/3/' + path)


def rp(slug, title):
    return ('article', f'Real Python: {title}', f'https://realpython.com/{slug}/')


def w3(slug, title):
    return ('article', f'W3Schools: {title} (with “Try it yourself” editor)', f'https://www.w3schools.com/python/{slug}.asp')


CS50_TOPICS = {0: 'Functions, Variables', 1: 'Conditionals', 2: 'Loops', 3: 'Exceptions', 4: 'Libraries',
               5: 'Unit Tests', 6: 'File I/O', 7: 'Regular Expressions', 8: 'Object-Oriented Programming', 9: 'Et Cetera'}


def cs50(week):
    return ('course', f'Harvard CS50P lecture {week}: {CS50_TOPICS[week]} (free video, notes, and problem sets)',
            f'https://cs50.harvard.edu/python/weeks/{week}/')


# Full free courses, useful as a second explanation of a whole chapter.
FCC_FULL = fcc('rfscVS0vtbw', 'Learn Python, full course for beginners')
PY4E = fcc('8DvywoWv6fI', 'Python for Everybody, full university course')
CS50_FULL = fcc('nLRL_NcnK-4', 'Harvard CS50’s Introduction to Programming with Python, full course')
OOP_FULL = fcc('Ej_02ICOIgs', 'Object Oriented Programming with Python, full course')
MOSH_HOUR = mosh('kqtD5dpn9C8', 'Python for Beginners in 1 hour')
