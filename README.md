# Python Practice Lab

The public course follows Asabeneh Yetayeh’s 30 Days of Python. Each day is organized as a book of topic pages. Read the explanation beside the Python workspace, then open the topic practice page to try a change. Each day ends with two exercises and a project. Use **Lesson contents** to jump between topics or see more practice activities. The course map awards 10 XP once per completed course activity. All 308 original numbered exercises have an individual description, a link to the source requirements, and a workspace where learners can run code and record how they verified it. Some source exercises and later labs require a local Python environment.

## Put it on Vercel

1. Extract the Vercel source ZIP and push its contents to a Git repository. Import that repository into Vercel. Use the directory containing `vercel.json` as the project root. The configuration serves `web/` and routes classroom requests to a Node.js function. [Vercel project configuration](https://vercel.com/docs/project-configuration/vercel-json)
2. For sign-in and classroom accounts, create an empty Turso libSQL database and obtain its database URL and auth token. Copy `.env.example` to `.env.local`, enter `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`, then run `npm ci` and `npm run db:setup` from the project root to create the tables. [Turso TypeScript reference](https://docs.turso.tech/sdk/ts/reference)
3. In the Vercel project's environment settings, add those two variables and `ADMIN_SETUP_CODE` for Production. Choose a new random setup code and keep all three values private. Deploy or redeploy after adding them. Guests can use the course without database configuration.
4. Open `/#owner` on the Vercel domain and enter the setup code. Choose the administrator username and password, then open **Class**, select **Create invite link**, and select **Copy link**. Classmates open the link, sign in or create an account, and select **Join class**. A fresh Vercel deployment uses a new database and separate learner accounts. Browser-saved guest progress is specific to the original domain.

## Run locally

On Windows, double-click **Start Python Practice Lab.cmd**. It starts the local server and opens the lab in your browser. Keep the launcher window open while you study.

Open **Cheat sheets** to search the eight interactive references. The previews use built-in sample data. **Run Python** downloads the browser runtime and the relevant library when needed.

From a terminal, run `python -B server.py` and open `http://127.0.0.1:8000`. Browser exercises download a pinned Pyodide runtime. The server keeps local learner records in SQLite.

To create a local owner, run `python -B server.py --admin <username>` and choose a password when prompted. Sign in with that account and create a class invite from the Class dashboard. Local and hosted accounts use separate databases.

## Classroom

Guests can use the full course and keep progress in their browser. Signed-in learners can save drafts and progress across devices. The owner sees class progress from enrollment onward and explicit submissions. Drafts and pre-enrollment progress remain private. Browser results describe practice checks. Local lab results and original exercise completion are recorded by learners.

## Verify and build

- `python -B -m unittest discover -s .` checks the local catalog and classroom API.
- `python -B browser_check.py` checks desktop and mobile navigation, browser Python, saving, and local lab recording with Chrome and Playwright installed.
- `node build_site.mjs` builds the Sites Worker. Run `node --test test_site.mjs` on Node 22 or later to verify hosted account separation against a local SQLite adapter.
- `npm run test:vercel` exercises the Vercel handler against a temporary libSQL database using the production database adapter.
- `python -B build_course.py` regenerates the catalog from the adjacent source checkout. The catalog links pin the upstream revision used when mapping the exercises.
