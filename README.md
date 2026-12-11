<h1 align="center">Python Practice Lab (Still in progress)</h1>

<p align="center">
  <img src="docs/course-cover.svg" alt="Learn Python beside an editable workspace. A running-total example prints 12." width="1120">
</p>

<p align="center">
  <img src="docs/course-badges.svg" alt="114 lessons, 4 paths, 388 exercises, and 290 quiz questions" width="636">
</p>

<p align="center">
  <a href="#quick-start"><img src="docs/quick-start.svg" alt="Quick start" width="158"></a>
  <a href="#course-map"><img src="docs/course-map.svg" alt="Course map" width="158"></a>
  <a href="#see-it-in-action"><img src="docs/watch-demo.svg" alt="Watch the demo" width="158"></a>
</p>

## See it in action

Read a short page, then write Python beside it and get feedback on every step. **Step through** runs any program one line at a time and shows how each variable changes.

![Stepping through a loop that adds up three readings while the variables update](docs/step-through.gif)

<details>
<summary><strong>Mini challenge · Predict the output</strong></summary>

What does this print?

```python
total = 0
for reading in [2, 4, 6]:
    total += reading
print(total)
```

<details>
<summary>Reveal the answer</summary>

**12.** The loop adds 2, then 4, then 6. The `print()` call runs once after the loop.

</details>

</details>

## Quick start

**Windows** · Double-click [Start Python Practice Lab.cmd](Start%20Python%20Practice%20Lab.cmd).

**Terminal** · Run `python -B server.py` with Python 3.8 or later.

Once the server starts, [open the lab](http://127.0.0.1:8000) or [start lesson 1](http://127.0.0.1:8000/#lesson/1). The first browser run downloads Pyodide.

## Course map

114 lessons in four paths. Each lesson has short Learn pages with runnable examples, about three exercises that check your work step by step, and links to free videos and reading. Every chapter ends with a **10-question quiz** and a **cheat sheet**, and every path ends with a **portfolio project**.

Already know some Python? The [placement test](http://127.0.0.1:8000/#placement) finds the chapters you can skip.

<details>
<summary><strong>1 · Python Fundamentals</strong> (beginner, 33 lessons)</summary>

Variables, strings, decisions, lists, loops, functions, dictionaries and sets, errors, and files.

</details>

<details>
<summary><strong>2 · Intermediate Python</strong> (25 lessons)</summary>

Comprehensions, the standard library, classes, decorators, generators, context managers, and regular expressions.

</details>

<details>
<summary><strong>3 · Professional Python</strong> (advanced, 28 lessons)</summary>

Robust code, type hints and dataclasses, testing, performance, async, design, and packaging, ending in a tested capstone.

</details>

<details>
<summary><strong>Specialization · Computer Science &amp; Backend Foundations</strong> (28 lessons)</summary>

Operating systems, networking, HTTP and HTTPS, databases and SQL, web scraping, coding tests, Linux, Git, and data formats.

</details>

More paths are planned in [curriculum/PLAN.md](curriculum/PLAN.md).

## Accounts and progress

The first two chapters are open to guests. Create an account to keep learning and save progress across sessions. A daily goal, streaks, and spaced review help you keep what you learn. **My account** shows progress and achievements, with settings for your profile picture, display name, optional date of birth, and password.

Finish every required exercise in the three core paths, including the capstone project, to claim a printable certificate. Bonus exercises and specializations are optional.

<details>
<summary>Open the owner dashboard locally</summary>

The lab uses SQLite locally. Run `python -B server.py --admin <username>` and choose a password if you are setting up a new owner account. Sign in as the owner and open **Owner dashboard** for learner activity and progress. To configure email sign-in and rotate the existing owner password locally, run `python -B server.py --owner-email <email>` and enter the password at the prompt.

The dashboard shows notes from learners who pressed **I’m stuck**, the exercises learners get wrong most, 14 days of activity, participation and completion for each lesson, individual learner progress, and a CSV export of the filtered learner list. Sign-in, signup, and completion events appear from the reporting update onward. Existing lesson progress and study streaks carry forward.

To copy the local database while the lab is running, use `python -B server.py --backup practice-backup.sqlite3`. Choose a new filename for each backup. You can open a backup with `python -B server.py --database practice-backup.sqlite3`.

</details>

<details>
<summary>Deploy with a shared database</summary>

1. Import this repository into Vercel with the repository root as the project directory.
2. Create a Turso database. Copy [.env.example](.env.example) to `.env.local`, fill in `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`, then run `npm ci` and `npm run db:setup`.
3. Add both credentials to Vercel, then deploy.
4. Run `npm run owner` and choose the owner's username and password. Learners open the site and create their own accounts.

The owner account cannot be created from the website. `npm run owner` needs the database credentials in `.env.local`, and it also resets a forgotten owner password or moves ownership to another account. Sign in as the owner to open the dashboard; nobody else sees a link to it.

For an existing shared database, run `npm run db:setup` **before** redeploying a newer version. It adds any new tables and keeps existing data.

**Back up regularly.** `npm run backup` copies the live database to a checked file in `backups/`, which Git ignores because it holds private information. `npm run restore -- backups/<file>` puts a copy into a new, empty database; it refuses to touch one that already has data. Copy the file somewhere other than this computer too.

If a page breaks for a visitor, the owner dashboard lists the error under **Pages with errors**.

Learners get a one-time recovery code when they sign up and can use it under **Forgot your password?** If they lose the code too, open the learner in the owner dashboard and create a reset link. It works once, for 24 hours.

Learners can delete their account at the bottom of **My account**, and you can delete a learner from their entry in the owner dashboard. Either way, everything about them is erased and cannot be brought back. The owner account cannot be deleted from the website.

The [privacy page](web/privacy.js) tells learners what is stored. If you change that, or run your own copy, update it.

The owner dashboard shows account and progress summaries. A date of birth is visible only in the learner’s own profile.

</details>

<details>
<summary>How the code is organised</summary>

| Folder | What it does |
| --- | --- |
| `web/` | The pages. `app.js` picks a page for each address; every other file has one job, named in its first line. |
| `api/`, `backend/` | The hosted server on Vercel. `backend/app.mjs` lists every API address and who may use it. |
| `server.py` | The same API for running the lab on your own computer with only Python. Change both together. |
| `migrations/` | The database tables, used by both servers. Add a new numbered file to change them. |
| `curriculum/` | The lessons in `author/`, and the JSON files built from them. |
| `scripts/` | `npm run db:setup`, `npm run owner`, `npm run backup`, the list of CodeMirror parts the code editor uses, and `python_names.py`, which writes the names it suggests. |
| `tests/` | Every test. |

</details>

<details>
<summary>Tests and builds</summary>

GitHub runs the first three on every change.

- Hosted server, backups, and error explanations · `npm test`
- Local server and course content · `python -B -m unittest discover -s tests`
- The whole site in Chrome · `python -B tests/browser_check.py` (needs Playwright)
- Verify and rebuild the course · `npm run build:curriculum` (needs Matplotlib and Beautiful Soup)
- Update the code editor’s library, CodeMirror · `npm run build:editor` (writes `web/codemirror.js`)
- Update the names the editor suggests · `python -B scripts/python_names.py` (writes `web/python-names.js`)
- Check the free resource links · `python -B curriculum/author/check_links.py`

Lessons live in `curriculum/author/content/`. The build runs every example, solution, and quiz snippet, and writes the JSON files the site serves. Do not edit those by hand.

Saved progress refers to the permanent IDs in `curriculum/author/ids.json`. New lessons get a new ID automatically, wherever you insert them. If you rename a lesson or chapter, rename it in that file too.

</details>
