# Python Practice Lab

**Read a topic. Run the code. Build something.**

A 30-day Python course for beginners, with lessons beside a live code editor. Follow animated walkthroughs, try an example, then solve it yourself with hints and answer checks.

[Quick start](#quick-start) · [Lesson flow](#lesson-flow) · [Classroom setup](#classroom-setup)

![Day 10 walkthrough showing a countdown from 3 to 0 next to the editable Python example](docs/loops-demo.gif)

## Lesson flow

**Learn → Run → Practice → Build**

- Work through **132 topics** one page at a time. Each day ends with **two exercises and a project**.
- Use **eight searchable cheat sheets** for quick examples in Python, NumPy, Pandas, and more.
- Pick up saved drafts and progress on your device. The workspace adapts to phones and desktop screens.

## Quick start

**Windows** · Double-click [Start Python Practice Lab.cmd](Start%20Python%20Practice%20Lab.cmd).

**Terminal** · Run `python -B server.py` with Python 3.8 or later.

Once it starts, [open the lab](http://127.0.0.1:8000) or [jump to Day 10](http://127.0.0.1:8000/#day/10/learn/topic-1). The first browser run downloads Pyodide. A few setup activities use local tools.

## Classroom setup

<details>
<summary>Set up a local class</summary>

Run `python -B server.py --admin <username>` and choose a password. Start the lab, sign in, and open **Class** to create an invite link. Local learner records use SQLite.

</details>

<details>
<summary>Deploy to Vercel and invite classmates</summary>

1. Import this repository into Vercel with the repository root as the project directory.
2. Create a Turso database. Copy [.env.example](.env.example) to `.env.local`, fill in `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`, then run `npm ci` and `npm run db:setup`.
3. Add both credentials and a private `ADMIN_SETUP_CODE` to Vercel, then deploy.
4. Visit `/#owner` on your deployed site to create the owner account. Open **Class** to generate an invite. Classmates sign in and select **Join class**.

The owner sees progress after enrollment and work students submit. Student drafts are private. Guest progress stays in the browser.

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
