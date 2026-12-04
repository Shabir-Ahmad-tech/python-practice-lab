<h1 align="center">Python Practice Lab (Still in progress)</h1>

<p align="center">
  <img src="docs/course-cover.svg" alt="Learn Python beside an editable workspace. A running-total example prints 12." width="1120">
</p>

<p align="center">
  <img src="docs/course-badges.svg" alt="30 days, 132 topics, 30 projects, and 8 cheat sheets" width="636">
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

Each day ends with **two exercises and a project**. Expand a stage to see what you’ll learn and build.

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

Analyze orders with Pandas, then explore Flask, MongoDB, and APIs. Build and test a bookmark API.

</details>

## Classroom setup

<details>
<summary>Set up a local class</summary>

Run `python -B server.py --admin <username>` and choose a password. Start the lab, sign in as owner, and open **Class** to create an invite link. Local learner records use SQLite.

</details>

<details>
<summary>Deploy to Vercel and invite classmates</summary>

1. Import this repository into Vercel with the repository root as the project directory.
2. Create a Turso database. Copy [.env.example](.env.example) to `.env.local`, fill in `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`, then run `npm ci` and `npm run db:setup`.
3. Add both credentials and a private `ADMIN_SETUP_CODE` to Vercel, then deploy.
4. Visit `/#owner` on your deployed site to create the owner account. Open **Class** to generate an invite. Classmates sign in and select **Join class**.

The owner sees progress after enrollment and work students submit. Student drafts are private.

</details>

<details>
<summary>Tests and builds</summary>

- Local checks · `python -B -m unittest discover -s .`
- Browser checks · `python -B browser_check.py` with Chrome and Playwright
- Sites Worker · `node build_site.mjs` and `node --test test_site.mjs` with Node 22 or later
- Vercel checks · `npm run test:vercel`
- Regenerate the catalog · `python -B build_course.py` with an adjacent `30-Days-Of-Python` checkout

</details>

Curriculum adapted from [Asabeneh Yetayeh’s 30 Days of Python](https://github.com/Asabeneh/30-Days-Of-Python).
