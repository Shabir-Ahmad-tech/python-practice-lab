"""All paths in course order. Core paths first (they make up the certificate), then specializations."""

from dsl import path
from extras_fundamentals import EXTRAS as FUNDAMENTALS_EXTRAS
from extras_intermediate import EXTRAS as INTERMEDIATE_EXTRAS
from extras_intermediate_2 import EXTRAS as INTERMEDIATE_2_EXTRAS
from extras_professional import EXTRAS as PROFESSIONAL_EXTRAS
from foundations_1 import CHAPTERS as FOUNDATIONS_1, EXTRAS as FOUNDATIONS_1_EXTRAS
from foundations_2 import CHAPTERS as FOUNDATIONS_2, EXTRAS as FOUNDATIONS_2_EXTRAS
from foundations_3 import CHAPTERS as FOUNDATIONS_3, EXTRAS as FOUNDATIONS_3_EXTRAS, PROJECT as FOUNDATIONS_PROJECT
from foundations_4 import CHAPTERS as FOUNDATIONS_4, EXTRAS as FOUNDATIONS_4_EXTRAS
from foundations_5 import CHAPTERS as FOUNDATIONS_5, EXTRAS as FOUNDATIONS_5_EXTRAS
from foundations_6 import CHAPTERS as FOUNDATIONS_6, EXTRAS as FOUNDATIONS_6_EXTRAS
from fundamentals_1 import CHAPTERS as FUNDAMENTALS_1
from fundamentals_2 import CHAPTERS as FUNDAMENTALS_2, PROJECT as FUNDAMENTALS_PROJECT
from intermediate import CHAPTERS as INTERMEDIATE, PROJECT as INTERMEDIATE_PROJECT
from intermediate_2 import CHAPTERS as INTERMEDIATE_2
from placement import PLACEMENT
from professional_1 import CHAPTERS as PROFESSIONAL_1
from professional_2 import CHAPTERS as PROFESSIONAL_2, PROJECT as PROFESSIONAL_PROJECT
from professional_3 import EXTRAS as DEEP_DIVE_EXTRAS, extend

# Extra Learn pages and free resources, keyed by lesson title.
EXTRAS = {**FUNDAMENTALS_EXTRAS, **INTERMEDIATE_EXTRAS, **INTERMEDIATE_2_EXTRAS, **PROFESSIONAL_EXTRAS, **DEEP_DIVE_EXTRAS,
          **FOUNDATIONS_1_EXTRAS, **FOUNDATIONS_2_EXTRAS, **FOUNDATIONS_3_EXTRAS,
          **FOUNDATIONS_4_EXTRAS, **FOUNDATIONS_5_EXTRAS, **FOUNDATIONS_6_EXTRAS}

PATHS = [
    path('fundamentals', 'Python Fundamentals', 'Beginner',
         'Variables, strings, decisions, lists, loops, functions, and files — the foundation for everything else.',
         FUNDAMENTALS_1 + FUNDAMENTALS_2, FUNDAMENTALS_PROJECT,
         docs='https://docs.python.org/3/tutorial/'),
    path('intermediate', 'Intermediate Python', 'Intermediate',
         'Comprehensions, the standard library, classes, decorators, generators, context managers, and regular expressions.',
         INTERMEDIATE + INTERMEDIATE_2, INTERMEDIATE_PROJECT,
         docs='https://docs.python.org/3/tutorial/classes.html'),
    path('professional', 'Professional Python', 'Advanced',
         'Robust code, dataclasses, testing, performance, async, and clean design — ending in a tested capstone.',
         extend(PROFESSIONAL_1 + PROFESSIONAL_2), PROFESSIONAL_PROJECT,
         docs='https://docs.python.org/3/library/'),
    path('foundations', 'Computer Science & Backend Foundations', 'Intermediate',
         'Operating systems, networking, HTTP, databases, web scraping, coding tests, Linux, and Git — the ideas behind every backend.',
         FOUNDATIONS_1 + FOUNDATIONS_2 + FOUNDATIONS_3 + FOUNDATIONS_4 + FOUNDATIONS_5 + FOUNDATIONS_6, FOUNDATIONS_PROJECT, kind='specialization',
         docs='https://developer.mozilla.org/en-US/docs/Web/HTTP'),
]
