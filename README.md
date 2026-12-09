<h1 align="center">Python Practice Lab (Still in progress)</h1>

<p align="center">
  <img src="docs/course-cover.svg" alt="Learn Python beside an editable workspace. A running-total example prints 12." width="1120">
</p>

<p align="center">
  <img src="docs/course-badges.svg" alt="48 lessons, Beginner to Advanced, 48 projects, and 72 challenges" width="636">
</p>

<p align="center">
  <a href="#quick-start"><img src="docs/quick-start.svg" alt="Quick start" width="158"></a>
  <a href="#course-map"><img src="docs/course-map.svg" alt="Course map" width="158"></a>
  <a href="#see-it-in-action"><img src="docs/watch-demo.svg" alt="Watch the demo" width="158"></a>
</p>

## See it in action

Read on the left and run Python on the right. Follow a walkthrough, try a change, then use hints and answer checks as you practice.

![Day 10 walkthrough stepping through a countdown beside the Python editor](docs/loops-demo.gif)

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

Once the server starts, [open the lab](http://127.0.0.1:8000) or [start Day 1](http://127.0.0.1:8000/#day/1/learn). The first browser run downloads Pyodide.

## Course map

48 lessons in four levels: **Beginner** (days 1–12), **Intermediate** (13–24), **Applied** (25–36), and **Advanced** (37–48). Each lesson opens with what you’ll learn and an estimated study time. You then read short topic pages, each with a quick checkpoint and a runnable practice task that gives instant feedback.

After the topic pages, take a **15-question quiz** with five easy, five medium, and five hard questions. Review the explanations, then finish the day’s **two exercises and project**. Most days also offer optional **stretch and expert challenges** for learners who want more. Signed-in learners can see their best quiz score and attempt count.

<details>
<summary><strong>Days 01–06 · First steps</strong></summary>

Write scripts with variables, operators, strings, lists, and tuples. Your first project is a gallery station card.

</details>

<details>
<summary><strong>Days 07–12 · Control flow</strong></summary>

Work with sets and dictionaries, make decisions, and use loops, functions, and modules. Build a greenhouse sensor batch report.

</details>

<details>
<summary><strong>Days 13–18 · Work with data</strong></summary>

Use comprehensions, higher-order functions, dates, exceptions, and regular expressions. Build a tea-stand promotion menu.

</details>

<details>
<summary><strong>Days 19–24 · Tools and projects</strong></summary>

Handle files and packages, explore classes and web scraping, and work with NumPy. Export a supply inventory as JSON.

</details>

<details>
<summary><strong>Days 25–30 · Build for the web</strong></summary>

Analyze orders with Pandas, build Flask pages, and work with MongoDB. Use FastAPI to build and test a bookmark API.

</details>

<details>
<summary><strong>Days 31–36 · Python for AI</strong></summary>

Build model inputs with NumPy, check data quality, chart the results with Matplotlib, and use SciPy to explore patterns. Train and evaluate a scikit-learn model.

</details>

<details>
<summary><strong>Days 37–42 · Advanced Python</strong></summary>

Master iterators and generators, closures and decorators, and context managers. Then go deeper into object-oriented design, dataclasses, enums and type hints, and the standard library toolbox.

</details>

<details>
<summary><strong>Days 43–48 · Professional Python</strong></summary>

Write tests with unittest, handle errors and logging, run concurrent work with asyncio, and measure performance and algorithms. Apply design patterns and clean architecture, then build a tested event-ticketing engine as the capstone.

</details>

## Accounts and progress

Days 1–3 are open to guests. Create an account to keep learning and save progress across sessions. **My account** shows progress, streaks, and achievements, with settings for your profile picture, display name, optional date of birth, and password.

Complete both daily exercises and the project for each day, including the capstone project on Day 48, to claim a printable course completion certificate.

<details>
<summary>Open the owner dashboard locally</summary>

The lab uses SQLite locally. Run `python -B server.py --admin <username>` and choose a password if you are setting up a new owner account. Sign in as the owner and open **Owner dashboard** for learner activity and progress. To configure email sign-in and rotate the existing owner password locally, run `python -B server.py --owner-email <email>` and enter the password at the prompt.

The dashboard shows 14 days of activity, participation and completion for each lesson, individual learner progress, and a CSV export of the filtered learner list. Sign-in, signup, and completion events appear from the reporting update onward. Existing lesson progress and study streaks carry forward.

To copy the local database while the lab is running, use `python -B server.py --backup practice-backup.sqlite3`. Choose a new filename for each backup. You can open a backup with `python -B server.py --database practice-backup.sqlite3`.

</details>

<details>
<summary>Deploy with a shared database</summary>

1. Import this repository into Vercel with the repository root as the project directory.
2. Create a Turso database. Copy [.env.example](.env.example) to `.env.local`, fill in `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`, then run `npm ci` and `npm run db:setup`.
3. Add both credentials and a private `ADMIN_SETUP_CODE` to Vercel, then deploy.
4. Open `/#owner/setup` to create the owner account. Learners open the site and create their own accounts.

For an existing shared database, run `npm run db:setup` before redeploying to add the reporting tables and indexes.

The owner dashboard shows account and progress summaries. A date of birth is visible only in the learner’s own profile.

</details>

<details>
<summary>Tests and builds</summary>

- Local checks · `python -B -m unittest discover -s .`
- Browser checks · `python -B browser_check.py` with Chrome and Playwright
- Sites Worker · `node build_site.mjs` and `node --test test_site.mjs` with Node 22 or later
- Vercel checks · `npm run test:vercel`
- Verify authored advanced lessons, challenges, and quizzes · `python -B curriculum/author/compile.py` (runs every solution and quiz snippet)
- Rebuild lesson data after curriculum edits · `npm run build:curriculum`

</details>
