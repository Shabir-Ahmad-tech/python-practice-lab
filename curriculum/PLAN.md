# Curriculum plan

Every lesson has three Learn pages (introduction, worked example, common mistakes), exercises with
step-by-step checks, and free resources. Every chapter has a 10-question quiz and a cheat sheet.
Every path ends with a portfolio project.

| # | Path | Level | Status |
|---|---|---|---|
| 1 | Python Fundamentals | Beginner | Done |
| 2 | Intermediate Python | Intermediate | Done |
| 3 | Professional Python (28 lessons, including 9 deep dives) | Advanced | Done |
| 4 | Data Analysis | Beginner to Intermediate | Planned |
| 5 | Computer Science & Backend Foundations | Intermediate | Done (28 lessons) |
| 6 | Backend System Engineering | Intermediate to Advanced | Planned |
| – | Machine Learning | – | From the earlier plan; to be confirmed |

The chapter lists for paths 4–6 are proposals and can still change.
The "Web & APIs" path from the earlier plan is absorbed by paths 5 and 6.

## 4. Data Analysis (beginner to intermediate)

Needs: Python Fundamentals.

1. **NumPy basics**: arrays, calculations on whole arrays, filtering, summary statistics
2. **pandas basics**: Series and DataFrames, reading CSV files, selecting and sorting
3. **Cleaning data**: missing values, wrong types, duplicates, messy text and dates
4. **Grouping and combining**: groupby, pivot tables, merging tables
5. **Charts**: matplotlib, choosing the right chart, making it readable
6. **Statistics for analysis**: spread, outliers, correlation, comparing groups, common traps
7. **SQL for analysts**: SELECT, WHERE, GROUP BY, and JOIN with sqlite3, and reading results into pandas

Project: analyze a realistic data set from raw file to a short report with charts.

## 5. Computer Science & Backend Foundations

The concepts behind every backend. Needs: Intermediate Python.

1. **Operating systems**: processes and threads, memory, files and permissions, environment variables, the command line
2. **Networking**: IP addresses, ports, DNS, TCP and UDP, sockets, what happens when you open a URL
3. **HTTP and HTTPS**: requests and responses, methods, status codes, headers, cookies, caching, TLS and certificates
4. **Databases**: tables and keys, SQL, joins, indexes, transactions (ACID), schema design, SQL and NoSQL
5. **Web scraping**: fetching pages, parsing HTML, pagination, robots.txt, rate limits, and legal and ethical limits
6. **Coding tests I**: arrays, strings, hash maps, two pointers, sliding window, stacks and queues
7. **Coding tests II**: recursion, binary search, linked lists, trees, graphs (BFS and DFS), basic dynamic programming
8. **Other essentials**: Git, Linux basics, data formats (JSON, encoding), concurrency concepts

Project (done): a bookmark service that handles raw HTTP requests and stores its data with SQL.
The polite scraper with a database becomes the final exercise of the web scraping chapter.
Databases became two chapters: "Databases and SQL" and "How databases work".

## 6. Backend System Engineering

Needs: Professional Python and path 5.

1. **Building web APIs**: routing, REST design, validation, errors, pagination
2. **Data layer**: repositories, migrations, query performance, connection pools
3. **Authentication and security**: password hashing, sessions, tokens, permissions, common attacks (OWASP)
4. **Caching and background work**: cache strategies, job queues, retries, idempotency
5. **Scaling**: load balancing, replication, sharding, CAP theorem, rate limiting
6. **Distributed systems and messaging**: services, message queues, events, consistency, failure handling
7. **Running in production**: Docker, CI/CD, configuration, logging, metrics, tracing
8. **System design**: requirements, estimates, trade-offs, worked designs (URL shortener, chat, news feed)

Project: design, build, and test a URL shortener service with a cache, rate limits, and a written design document.

## Premium features (added 2026-12-11)

Planned, except where marked done. Listed in the proposed build order. None of these needs a paid AI service.

1. **Better explanations**: done: the step-by-step code viewer ("Step through", `web/stepper.js`; the
   recorder is in `web/python-worker.js`). Still planned: animations for recursion, async, TCP, and database indexes, later short videos of our own
2. **Adaptive learning**: done: the placement test. Still planned: a skill map, extra practice for weak topics, a weekly plan.
   Rule-based, from the exercise and quiz results that are already saved
3. **Motivation**: badges, weekly challenges, leaderboards that learners choose to join, email reminders
   with an unsubscribe link, a weekly report. XP, a daily goal, and streaks exist already
4. **Interview preparation**: 150+ problems by pattern and difficulty, timed mock tests with a report,
   SQL and system design questions
5. **Real projects**: 15-20 projects with a brief, starter files, and automatic checks; an editor with
   several files; export to GitHub; a public portfolio page that is private until the learner shares it
6. **Trusted certificates**: a timed final exam for each path and a public page to check a certificate.
   One certificate with an ID exists already. Exams must be checked on the server, not in the browser

Not included for now: the AI tutor, and polish (dark mode, better editor, offline use, other languages).
Before anyone pays: replace the leaked secrets, and move hosting to a plan that allows commercial use.

## Technical note

Lessons run in the browser (Pyodide), which has no raw sockets, processes, threads, or Docker.
Those topics need simulations, saved responses, or clearly marked "run this on your own computer" tasks.

## Finishing work

Done on 2026-12-11: the placement test (28 questions, chapters 1-14), permanent lesson and quiz IDs
(`author/ids.json`), removal of the old curriculum files, and updated test suites and README.
