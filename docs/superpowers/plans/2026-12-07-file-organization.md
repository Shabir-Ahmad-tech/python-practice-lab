# File organization

Goal: make the repository easier to navigate by grouping files by purpose.

Keep the existing Python server and Windows launcher at the root. Preserve web,
curriculum JSON, migrations, API routes, deployment configuration, and database
locations. Move the shared Worker into backend/, build and browser utilities
into scripts/, authored Python lesson sources into curriculum/source/, and
automated tests into tests/ (with curriculum checks in tests/curriculum/).
This keeps startup familiar while removing unrelated tools from the root.
A full server rewrite or framework migration is outside this change.

- [x] Move files and update imports, root paths, and package commands.
- [x] Document the layout and updated contributor commands.
- [x] Build the curriculum and Worker, run Python and JavaScript tests, and
      inspect the diff for accidental content or data changes.

Validation: build passed; 13 Python, 3 Sites, and 1 Vercel checks passed.
Curriculum checks: 13 passed, 3 failed. Re-running the original committed
tests in their original locations reproduced all three failures: Days 12
and 36 expect at least two grading cases, and Day 1 lacks learningCycle.recall.
Generated lesson/catalog files have no diff. These content issues are outside
the file organization task. The moved browser command's --help and course
builder imports also passed; a full browser session was not run.
