r"""Computer Science & Backend Foundations, part 3: databases, and the path project.

Every lesson uses a real SQLite database in memory (the sqlite3 package in Pyodide)."""

from dsl import blanks, chapter, choice, code, extra, fix, lesson, page, project, step
from extras_professional import video
from resources import corey, docs, fcc, rp

SQL = ('sqlite3',)

SHOP = '''
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL);
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        item TEXT NOT NULL,
        price REAL NOT NULL
    );
    INSERT INTO customers VALUES (1, 'Ada', 'London'), (2, 'Lin', 'Oslo'), (3, 'Sam', 'Oslo'), (4, 'Kai', 'Rome');
    INSERT INTO orders VALUES
        (1, 1, 'mug', 8), (2, 1, 'tea', 5), (3, 2, 'mug', 8), (4, 2, 'lamp', 30), (5, 3, 'tea', 5), (6, 2, 'tea', 5);
""")
'''

QUERIES = chapter(
    'Databases and SQL',
    'Store data in tables, ask precise questions with SQL, combine tables, and stay safe from injection.',
    [
        lesson(
            'Tables, keys, and SELECT',
            ['Create a table with sensible columns', 'Ask questions with SELECT, WHERE, and ORDER BY', 'Know what a primary key is for'],
            [
                'Files are fine for small things. But what if two programs write at the same time, or you need one record out of ten million? A **database** solves these problems. Most backends use a **relational** one, such as PostgreSQL, MySQL, or SQLite.',
                'Data lives in **tables**. Each **row** is one thing, and each **column** is one fact about it, with a type. The **primary key** identifies every row, so it must be unique and should never change.',
                'You talk to the database in **SQL**. You describe *what* you want, and the database works out *how* to get it. `SELECT name, price FROM products WHERE price < 10 ORDER BY price` reads almost like a sentence.',
                '**NULL** means "unknown". It is not zero and not empty text. Nothing is equal to NULL, not even NULL, so you must write `IS NULL`.',
                'We use SQLite, which is built into Python and needs no server. The SQL here works in almost the same way in PostgreSQL and MySQL. `":memory:"` creates a database that disappears at the end of the program.',
            ],
            '''
            import sqlite3

            db = sqlite3.connect(":memory:")
            db.execute("""
                CREATE TABLE products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    sold_out_since TEXT
                )
            """)
            db.execute("INSERT INTO products (name, price) VALUES ('mug', 8), ('tea', 5), ('lamp', 30)")
            db.execute("INSERT INTO products (name, price, sold_out_since) VALUES ('rug', 60, '2026-03-01')")

            for row in db.execute("SELECT id, name, price FROM products WHERE price < 50 ORDER BY price DESC"):
                print(row)

            print(db.execute("SELECT name FROM products WHERE sold_out_since IS NULL LIMIT 2").fetchall())
            print(db.execute("SELECT COUNT(*) FROM products WHERE sold_out_since = NULL").fetchone(), "<- = NULL never matches")
            ''',
            [
                blanks('Your first queries', [
                    step('Select the title and year of all films from before 1990, oldest first.',
                         ("lines[0] == \"[('Metropolis', 1927), ('Alien', 1979)]\"", 'WHERE year < 1990 ORDER BY year')),
                    step('Select the titles of the two films with the highest rating. Films without a rating must not appear.',
                         ("lines[1] == \"[('Alien',), ('Arrival',)]\"", 'WHERE rating IS NOT NULL ORDER BY rating DESC LIMIT 2')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE films (id INTEGER PRIMARY KEY, title TEXT, year INTEGER, rating REAL)")
                db.execute("""INSERT INTO films (title, year, rating) VALUES
                    ('Alien', 1979, 8.5), ('Arrival', 2016, 7.9), ('Metropolis', 1927, NULL), ('Cube', 1997, 7.1)""")

                print(db.execute("SELECT title, year FROM films WHERE ____ ORDER BY ____").fetchall())
                print(db.execute("SELECT title FROM films WHERE rating ____ ORDER BY rating ____ LIMIT ____").fetchall())
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE films (id INTEGER PRIMARY KEY, title TEXT, year INTEGER, rating REAL)")
                db.execute("""INSERT INTO films (title, year, rating) VALUES
                    ('Alien', 1979, 8.5), ('Arrival', 2016, 7.9), ('Metropolis', 1927, NULL), ('Cube', 1997, 7.1)""")

                print(db.execute("SELECT title, year FROM films WHERE year < 1990 ORDER BY year").fetchall())
                print(db.execute("SELECT title FROM films WHERE rating IS NOT NULL ORDER BY rating DESC LIMIT 2").fetchall())
                '''),
                code('Design a table', [
                    step('Create a table `tasks` with `id` as the primary key, `title` (text, never NULL), and `done` (an integer that is never NULL and is 0 unless given).',
                         ("[(r[1], r[2].upper(), r[3], r[5]) for r in var('db').execute('PRAGMA table_info(tasks)')] == [('id', 'INTEGER', 0, 1), ('title', 'TEXT', 1, 0), ('done', 'INTEGER', 1, 0)]", 'done INTEGER NOT NULL DEFAULT 0')),
                    step('Insert `buy tea`, `call Lin` (already done), and `fix lamp`, in this order.',
                         ("var('db').execute('SELECT title, done FROM tasks ORDER BY id').fetchall() == [('buy tea', 0), ('call Lin', 1), ('fix lamp', 0)]", "INSERT INTO tasks (title) VALUES ('buy tea'), and add the done column for the second one.")),
                    step('Print the id and title of all open tasks in alphabetical order of their titles, one row per line.',
                         ("lines == [\"(1, 'buy tea')\", \"(3, 'fix lamp')\"]", "for row in db.execute(\"SELECT id, title FROM tasks WHERE done = 0 ORDER BY title\"): print(row)")),
                ], 'import sqlite3\n\ndb = sqlite3.connect(":memory:")\n', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("""
                    CREATE TABLE tasks (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL,
                        done INTEGER NOT NULL DEFAULT 0
                    )
                """)
                db.execute("INSERT INTO tasks (title, done) VALUES ('buy tea', 0), ('call Lin', 1), ('fix lamp', 0)")

                for row in db.execute("SELECT id, title FROM tasks WHERE done = 0 ORDER BY title"):
                    print(row)
                '''),
                choice('Why is an email address a poor primary key for users?', 'People change their email address',
                       ['Text cannot be a key', 'Emails are too short', 'Two people often share one'], 'Other tables point to the key, so it should never change. Use a number as the key, and make the email UNIQUE.'),
                choice('Without ORDER BY, in which order do rows come back?', 'In no guaranteed order',
                       ['Always by primary key', 'Always in the order in which they were inserted', 'Alphabetically'], 'It often looks sorted, until one day it is not.'),
            ], minutes=22, packages=SQL),
        lesson(
            'Joins and grouping',
            ['Combine tables with JOIN', 'Summarize rows with GROUP BY', 'Choose between INNER and LEFT JOIN'],
            [
                'An order belongs to a customer. Instead of copying the name into every order, the order stores only the customer’s id. Such a column is called a **foreign key**. Each fact is stored once, so there is only one place to correct.',
                'A **JOIN** brings the tables together again: `FROM orders JOIN customers ON customers.id = orders.customer_id`. For each order, the database finds the matching customer.',
                'A plain `JOIN` (an inner join) keeps only rows with a match. A **`LEFT JOIN`** keeps *every* row of the left table and fills the gaps with NULL. Use it when "none" is an interesting answer, such as customers without orders.',
                '**`GROUP BY`** puts rows with the same value together, and `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX` summarize each group. `WHERE` filters rows *before* grouping, and `HAVING` filters groups *afterwards*.',
            ],
            SHOP + '''
rows = db.execute("""
    SELECT customers.name, orders.item, orders.price
    FROM orders JOIN customers ON customers.id = orders.customer_id
    WHERE orders.price > 5 ORDER BY orders.id
""").fetchall()
print(rows)

for row in db.execute("""
    SELECT c.name, COUNT(o.id) AS orders, COALESCE(SUM(o.price), 0) AS total
    FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.id
    GROUP BY c.id ORDER BY total DESC
"""):
    print(row)
''',
            [
                code('Questions about a shop', [
                    step('Store the total sales per item in `items`, as `(item, number, total)` rows, with the highest total first.',
                         ("var('items') == [('lamp', 1, 30.0), ('mug', 2, 16.0), ('tea', 3, 15.0)]", 'SELECT item, COUNT(*), SUM(price) FROM orders GROUP BY item ORDER BY SUM(price) DESC')),
                    step('Store the sales per city in `cities`, as `(city, total)` rows in alphabetical order. Cities without sales do not appear.',
                         ("var('cities') == [('London', 13.0), ('Oslo', 48.0)]", 'Join orders with customers, and GROUP BY city.')),
                    step('Store the names of the customers who have never ordered anything in `silent`, as a list of rows.',
                         ("var('silent') == [('Kai',)]", 'LEFT JOIN orders, and then WHERE orders.id IS NULL.')),
                    step('Store the names of the customers with at least 2 orders in `regulars`, in alphabetical order.',
                         ("var('regulars') == [('Ada',), ('Lin',)]", 'GROUP BY customers.id HAVING COUNT(*) >= 2 ORDER BY name'),
                         ("has(r'(?i)having')", 'WHERE cannot filter by COUNT. Use HAVING.')),
                ], SHOP + '\nitems = []\ncities = []\nsilent = []\nregulars = []\n\nprint(items, cities, silent, regulars, sep="\\n")\n',
                SHOP + '''
items = db.execute("""
    SELECT item, COUNT(*), SUM(price) FROM orders GROUP BY item ORDER BY SUM(price) DESC
""").fetchall()
cities = db.execute("""
    SELECT city, SUM(price) FROM orders JOIN customers ON customers.id = customer_id
    GROUP BY city ORDER BY city
""").fetchall()
silent = db.execute("""
    SELECT name FROM customers LEFT JOIN orders ON customer_id = customers.id WHERE orders.id IS NULL
""").fetchall()
regulars = db.execute("""
    SELECT name FROM customers JOIN orders ON customer_id = customers.id
    GROUP BY customers.id HAVING COUNT(*) >= 2 ORDER BY name
""").fetchall()

print(items, cities, silent, regulars, sep="\\n")
'''),
                fix('A report that counts wrongly', [
                    step('The report should list every customer with the number of their orders, but Kai is missing. Use the right kind of join.',
                         ("any(row[0] == 'Kai' for row in var('report'))", 'LEFT JOIN keeps customers without orders.')),
                    step('Kai has 0 orders, not 1. `COUNT(*)` counts rows, even the one filled with NULL.',
                         ("var('report') == [('Ada', 2), ('Kai', 0), ('Lin', 3), ('Sam', 1)]", 'COUNT(orders.id) counts only values that are not NULL.')),
                ], SHOP + '''
report = db.execute("""
    SELECT name, COUNT(*) FROM customers JOIN orders ON orders.customer_id = customers.id
    GROUP BY customers.id ORDER BY name
""").fetchall()
print(report)
''', SHOP + '''
report = db.execute("""
    SELECT name, COUNT(orders.id) FROM customers LEFT JOIN orders ON orders.customer_id = customers.id
    GROUP BY customers.id ORDER BY name
""").fetchall()
print(report)
'''),
                choice('You want cities with more than 100 customers, counting only active customers. Where do the conditions go?', 'active in WHERE, and the count in HAVING',
                       ['Both in WHERE', 'Both in HAVING', 'The count in WHERE, and active in HAVING'], 'First choose the rows, then group them, and then choose the groups.'),
                choice('A table of 4 customers is joined with a table of 6 orders, but the ON condition is forgotten. How many rows do you get?', '24',
                       ['10', '6', '4'], 'Every customer is combined with every order: 4 × 6. This is called a cross join, and it is rarely what you want.'),
            ], minutes=24, packages=SQL),
        lesson(
            'SQL from Python, safely',
            ['Use placeholders for every value', 'Let the database protect your data with constraints', 'Insert, update, and delete'],
            [
                'Never build SQL by joining text. If a user types `\' OR 1=1 --` into your form, the text becomes part of the *command*. This is **SQL injection**, and it has exposed millions of accounts.',
                'Use **placeholders** instead: `db.execute("SELECT * FROM users WHERE name = ?", (name,))`. The value travels separately from the command, so it can never turn into SQL. The second argument is a tuple, so a single value needs a comma: `(name,)`.',
                '**Constraints** are rules that the database enforces, whichever program is writing: `NOT NULL`, `UNIQUE`, `CHECK (price >= 0)`, and foreign keys. If a rule is broken, you get an `sqlite3.IntegrityError`, and nothing is saved.',
                '`UPDATE` and `DELETE` change *every* row that matches `WHERE`. Without a `WHERE`, that is the whole table. `cursor.rowcount` tells you how many rows were changed.',
                'Set `db.row_factory = sqlite3.Row` to read columns by name: `row["price"]`.',
            ],
            '''
            import sqlite3

            db = sqlite3.connect(":memory:")
            db.row_factory = sqlite3.Row
            db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, age INTEGER CHECK (age >= 0))")
            db.executemany("INSERT INTO users (name, age) VALUES (?, ?)", [("ada", 36), ("lin", 29)])

            typed = "nobody' OR '1'='1"
            unsafe = db.execute(f"SELECT name FROM users WHERE name = '{typed}'").fetchall()
            safe = db.execute("SELECT name FROM users WHERE name = ?", (typed,)).fetchall()
            print("unsafe finds", len(unsafe), "users, safe finds", len(safe))

            row = db.execute("SELECT * FROM users WHERE name = ?", ("ada",)).fetchone()
            print(row["name"], row["age"], dict(row))

            for values in [("ada", 50), ("sam", -1)]:
                try:
                    db.execute("INSERT INTO users (name, age) VALUES (?, ?)", values)
                except sqlite3.IntegrityError as error:
                    print("refused:", error)

            changed = db.execute("UPDATE users SET age = age + 1 WHERE name = ?", ("lin",)).rowcount
            print("changed", changed, "row")
            ''',
            [
                fix('Close the hole', [
                    step('`find` builds its SQL from text. Use a placeholder, so that the attack finds nothing.',
                         ("call('find', \"x' OR '1'='1\") == []", 'db.execute("SELECT name FROM users WHERE name = ?", (name,))'),
                         ("not has(r'execute\\(\\s*f')", 'Remove the f-string.')),
                    step('Names with an apostrophe, such as `O\'Brien`, must work as well.',
                         ("call('find', \"O'Brien\") == [(\"O'Brien\",)]", 'With a placeholder, this works without any extra code.')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE users (name TEXT)")
                db.executemany("INSERT INTO users VALUES (?)", [("ada",), ("O'Brien",)])

                def find(name):
                    return db.execute(f"SELECT name FROM users WHERE name = '{name}'").fetchall()

                print(find("ada"))
                print(find("x' OR '1'='1"))
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE users (name TEXT)")
                db.executemany("INSERT INTO users VALUES (?)", [("ada",), ("O'Brien",)])

                def find(name):
                    return db.execute("SELECT name FROM users WHERE name = ?", (name,)).fetchall()

                print(find("ada"))
                print(find("x' OR '1'='1"))
                '''),
                code('A stock list that protects itself', [
                    step('Create the table `stock` with `item` (text, the primary key) and `amount` (an integer that is never NULL and never below 0, enforced with `CHECK`).',
                         ("(lambda db: (db.execute(\"INSERT INTO stock VALUES ('check', 1)\"), db.execute(\"DELETE FROM stock WHERE item = 'check'\").rowcount)[1])(var('db')) == 1", 'CREATE TABLE stock (item TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK (amount >= 0))')),
                    step('Write `add(item, amount)`. It inserts the item, or adds to the amount if the item already exists. Use `ON CONFLICT (item) DO UPDATE SET amount = amount + excluded.amount`.',
                         ("(call('add', 'pen', 2), call('add', 'pen', 3), var('db').execute(\"SELECT amount FROM stock WHERE item = 'pen'\").fetchone())[2] == (5,)", 'INSERT INTO stock VALUES (?, ?) ON CONFLICT (item) DO UPDATE SET amount = amount + excluded.amount')),
                    step('Write `take(item, amount)`. Reduce the amount and return `True`. If there is not enough, or the item is unknown, change nothing and return `False`.',
                         ("(call('add', 'cup', 2), call('take', 'cup', 2), call('take', 'cup', 1), call('take', 'nothing', 1))[1:] == (True, False, False)", 'UPDATE stock SET amount = amount - ? WHERE item = ? AND amount >= ?, and then return rowcount == 1')),
                    step('Run the starter.',
                         ("lines == ['True', 'False', 'False', \"[('mug', 3)]\"]", 'Keep the code at the end as it is.')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")

                # Create the table, and write add and take here


                add("mug", 5)
                add("mug", 2)
                print(take("mug", 4))
                print(take("mug", 4))
                print(take("lamp", 1))
                print(db.execute("SELECT * FROM stock").fetchall())
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE stock (item TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK (amount >= 0))")

                def add(item, amount):
                    db.execute("""
                        INSERT INTO stock VALUES (?, ?)
                        ON CONFLICT (item) DO UPDATE SET amount = amount + excluded.amount
                    """, (item, amount))

                def take(item, amount):
                    cursor = db.execute(
                        "UPDATE stock SET amount = amount - ? WHERE item = ? AND amount >= ?", (amount, item, amount))
                    return cursor.rowcount == 1


                add("mug", 5)
                add("mug", 2)
                print(take("mug", 4))
                print(take("mug", 4))
                print(take("lamp", 1))
                print(db.execute("SELECT * FROM stock").fetchall())
                '''),
                choice('Why put the condition amount >= ? into the UPDATE, instead of reading the amount first?', 'Nobody can change the amount between the check and the update',
                       ['It is shorter, but otherwise the same', 'UPDATE cannot use values from Python', 'SELECT is not allowed before UPDATE'], 'Checking first and acting later is the race condition that you know from threads.'),
                choice('A user may choose the sort column, and placeholders work only for values. What is safe?', 'Look the name up in a list of allowed columns',
                       ['Put the text directly into the SQL', 'Remove all apostrophes first', 'Use a placeholder for the column'], 'For example: {"name": "name", "price": "price"}[choice]. Anything else raises a KeyError.'),
            ], minutes=24, packages=SQL),
    ],
    [
        ('What is a primary key?', 'A value that identifies each row', ['The first column of a table', 'The password of the database', 'The most important row'], 'It is unique and never NULL.'),
        ('What does this code print?', '[(2,), (3,)]', ['[(3,), (2,)]', '[2, 3]', '[(1,), (2,), (3,)]'], 'Each row is a tuple, even with a single column.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (n INTEGER)")\ndb.execute("INSERT INTO t VALUES (3), (1), (2)")\nprint(db.execute("SELECT n FROM t WHERE n > 1 ORDER BY n").fetchall())'),
        ('How do you find rows where city is unknown?', 'WHERE city IS NULL', ['WHERE city = NULL', "WHERE city = ''", 'WHERE city = 0'], 'A comparison with NULL is never true.'),
        ('What does a foreign key do?', 'Points to a row in another table', ['Encrypts a column', 'Sorts the table', 'Opens a database abroad'], 'For example, orders.customer_id points to customers.id.'),
        ('Which join also keeps customers without orders?', 'customers LEFT JOIN orders', ['customers JOIN orders', 'customers INNER JOIN orders', 'None of them'], 'The missing values are filled with NULL.'),
        ('What does this code print?', "[('a', 2), ('b', 1)]", ["[('a', 1), ('a', 1), ('b', 1)]", "[('a', 3)]", '[2, 1]'], 'GROUP BY makes one row for each different value.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (x TEXT)")\ndb.execute("INSERT INTO t VALUES (\'a\'), (\'b\'), (\'a\')")\nprint(db.execute("SELECT x, COUNT(*) FROM t GROUP BY x ORDER BY x").fetchall())'),
        ('What is the difference between WHERE and HAVING?', 'WHERE filters rows, HAVING filters groups', ['They are the same', 'WHERE is for text, HAVING is for numbers', 'HAVING comes before WHERE'], 'HAVING can use COUNT and SUM.'),
        ('What prevents SQL injection?', 'Placeholders for all values', ['Long table names', 'Upper-case SQL', 'A faster server'], 'The value is never read as part of the command.'),
        ('What happens with DELETE FROM users, without WHERE?', 'All users are deleted', ['Nothing', 'An error', 'Only the last user is deleted'], 'Write the WHERE first, or try it as a SELECT.'),
        ('What does this code print?', 'refused', ['saved', '-5', 'None'], 'The CHECK constraint protects the table from wrong data.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (n INTEGER CHECK (n >= 0))")\ntry:\n    db.execute("INSERT INTO t VALUES (?)", (-5,))\n    print("saved")\nexcept sqlite3.IntegrityError:\n    print("refused")'),
    ],
    [
        ('Select', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (name TEXT, n INTEGER)")\ndb.execute("INSERT INTO t VALUES (\'a\', 3), (\'b\', 7)")\nprint(db.execute("SELECT name FROM t WHERE n > 2 ORDER BY n DESC LIMIT 1").fetchall())', 'SELECT … FROM … WHERE … ORDER BY … LIMIT …'),
        ('Placeholder', 'import sqlite3\ndb = sqlite3.connect(":memory:")\nprint(db.execute("SELECT ? + ?", (2, 3)).fetchone())', 'Never put values into the SQL text yourself.'),
        ('Join and group', 'JOIN = """\nSELECT c.name, COUNT(o.id)\nFROM customers c LEFT JOIN orders o ON o.customer_id = c.id\nWHERE c.active = 1\nGROUP BY c.id\nHAVING COUNT(o.id) > 2\nORDER BY c.name\n"""\nprint(JOIN.strip())', 'The parts must stand in this order.'),
        ('Insert or update', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE s (k TEXT PRIMARY KEY, n INTEGER)")\nfor _ in range(2):\n    db.execute("INSERT INTO s VALUES (\'a\', 1) ON CONFLICT (k) DO UPDATE SET n = n + excluded.n")\nprint(db.execute("SELECT * FROM s").fetchall())', 'Also called an upsert.'),
    ],
)

INTERNALS = chapter(
    'How databases work',
    'Why indexes make queries fast, what transactions guarantee, and how to choose a design and a database.',
    [
        lesson(
            'Indexes and query plans',
            ['Explain what an index does', 'Read a query plan', 'Decide when an index is worth it'],
            [
                'Without help, the database has to look at every row to find one. That is a **full scan**: with ten million rows, ten million looks. An **index** is like the one at the back of a book: a sorted list of values, each with the place where the row is.',
                'Most indexes are **B-trees**. Every node holds hundreds of sorted values, so even a billion rows are only about four or five steps deep. It is binary search, adapted to disks.',
                'Because it is sorted, the index also helps with ranges (`price BETWEEN 5 AND 10`), with `ORDER BY`, and with the beginning of a text. It cannot help with `LIKE \'%tea%\'`, just as you cannot look up words by their middle in a dictionary.',
                'Indexes are not free. They need space, and every `INSERT`, `UPDATE`, and `DELETE` has to update them too. Create them for the questions that you ask often.',
                '`EXPLAIN QUERY PLAN` shows how the database will work: **SCAN** means that it reads everything, and **SEARCH … USING INDEX** means that it jumps straight there.',
            ],
            '''
            import sqlite3

            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, age INTEGER)")
            db.executemany("INSERT INTO users (email, age) VALUES (?, ?)",
                           ((f"user{n}@example.com", n % 80) for n in range(5000)))

            def plan(sql):
                return db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3]

            find = "SELECT * FROM users WHERE email = 'user4711@example.com'"
            print("before:", plan(find))
            db.execute("CREATE INDEX users_email ON users (email)")
            print("after: ", plan(find))
            print("by key:", plan("SELECT * FROM users WHERE id = 7"))
            print("middle:", plan("SELECT * FROM users WHERE email LIKE '%4711%'"))
            ''',
            [
                code('Make two queries fast', [
                    step('`by_customer` finds the orders of one customer, newest first. Create one index with **two columns** that helps with both the filter and the order.',
                         ("'USING INDEX' in call('plan', var('by_customer')) and 'TEMP B-TREE' not in call('plan', var('by_customer'))", 'CREATE INDEX orders_customer ON orders (customer_id, created)')),
                    step('`open_orders` reads orders with the status `open`. Create an index for this as well.',
                         ("'USING INDEX' in call('plan', var('open_orders'))", 'CREATE INDEX orders_status ON orders (status)')),
                    step('Do not create more than two indexes.',
                         ("var('db').execute(\"SELECT COUNT(*) FROM sqlite_master WHERE type = 'index'\").fetchone()[0] == 2", 'Two are enough. Every additional one makes writing slower.')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, created TEXT, status TEXT)")
                db.executemany("INSERT INTO orders (customer_id, created, status) VALUES (?, ?, ?)",
                               ((n % 500, f"2026-01-{n % 28 + 1:02}", "open" if n % 50 == 0 else "sent") for n in range(3000)))

                by_customer = "SELECT * FROM orders WHERE customer_id = 7 ORDER BY created DESC"
                open_orders = "SELECT * FROM orders WHERE status = 'open'"

                def plan(sql):
                    return " | ".join(row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql))

                # Create your indexes here


                print(plan(by_customer))
                print(plan(open_orders))
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, created TEXT, status TEXT)")
                db.executemany("INSERT INTO orders (customer_id, created, status) VALUES (?, ?, ?)",
                               ((n % 500, f"2026-01-{n % 28 + 1:02}", "open" if n % 50 == 0 else "sent") for n in range(3000)))

                by_customer = "SELECT * FROM orders WHERE customer_id = 7 ORDER BY created DESC"
                open_orders = "SELECT * FROM orders WHERE status = 'open'"

                def plan(sql):
                    return " | ".join(row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql))

                db.execute("CREATE INDEX orders_customer ON orders (customer_id, created)")
                db.execute("CREATE INDEX orders_status ON orders (status)")

                print(plan(by_customer))
                print(plan(open_orders))
                '''),
                code('Build an index yourself', [
                    step('Write a class `Index(rows, column)`. It stores `self.entries`, a sorted list of `(value, position)` pairs, where the position is the place of the row in `rows`.',
                         ("call('Index', [{'a': 3}, {'a': 1}], 'a').entries == [(1, 1), (3, 0)]", 'sorted((row[column], position) for position, row in enumerate(rows))')),
                    step('Write `between(low, high)`, which returns the rows whose value is from `low` to `high`, both included, in sorted order. Find the first entry with `bisect_left`, and stop at the first value that is too large.',
                         ("[r['a'] for r in call('Index', [{'a': n} for n in (5, 1, 4, 2, 4)], 'a').between(2, 4)] == [2, 4, 4]", 'start = bisect_left(self.entries, (low,)), and then go on while value <= high.'),
                         ("calls('bisect_left')", 'bisect_left finds the place in O(log n) steps.')),
                    step('Count every entry you look at in `self.looked_at`. The starter shows how few are needed.',
                         ("lines == ['3 rows, looked at 4 of 10000 entries']", 'Count each entry of the loop, including the one at which you stop.')),
                ], '''
                from bisect import bisect_left

                # Write the class Index here


                rows = [{"id": n, "price": n * 7919 % 10000} for n in range(10000)]
                index = Index(rows, "price")
                found = index.between(500, 502)
                print(f"{len(found)} rows, looked at {index.looked_at} of {len(rows)} entries")
                ''', '''
                from bisect import bisect_left

                class Index:
                    def __init__(self, rows, column):
                        self.rows = rows
                        self.entries = sorted((row[column], position) for position, row in enumerate(rows))
                        self.looked_at = 0

                    def between(self, low, high):
                        found = []
                        for value, position in self.entries[bisect_left(self.entries, (low,)):]:
                            self.looked_at += 1
                            if value > high:
                                break
                            found.append(self.rows[position])
                        return found


                rows = [{"id": n, "price": n * 7919 % 10000} for n in range(10000)]
                index = Index(rows, "price")
                found = index.between(500, 502)
                print(f"{len(found)} rows, looked at {index.looked_at} of {len(rows)} entries")
                '''),
                choice('There is an index on (last_name, first_name). Which query can it NOT speed up?', "WHERE first_name = 'Ada'",
                       ["WHERE last_name = 'Byron'", "WHERE last_name = 'Byron' AND first_name = 'Ada'", "WHERE last_name LIKE 'By%', in a phone book"], 'A phone book is sorted by last name first. First names alone are spread over the whole book.'),
                choice('A table of logs is written 10,000 times a second and read once a month. How many indexes should it have?', 'As few as possible',
                       ['One for each column', 'At least ten', 'The number makes no difference'], 'Every index makes every write slower.'),
            ], minutes=24, packages=SQL),
        lesson(
            'Transactions and ACID',
            ['Group changes so that all or none happen', 'Explain the four letters of ACID', 'Avoid lost updates'],
            [
                'Moving money takes two steps: take 50 from Ada, and give 50 to Lin. If the program stops in between, the money is gone. A **transaction** joins the steps: either all of them happen, or none.',
                '`COMMIT` makes the changes permanent, and `ROLLBACK` undoes everything since the start. In Python, `with db:` does this for you: it commits at the end, or rolls back if there is an exception.',
                '**ACID** names the four promises. **Atomicity**: all or nothing. **Consistency**: the rules of the database hold before and after. **Isolation**: transactions that run at the same time do not see each other’s half-finished work. **Durability**: after a commit, the data survives a power cut.',
                'For durability, the database first writes each change to a **log** (the write-ahead log, WAL) and only later to the tables. After a crash, it reads the log and finishes or undoes the work.',
                'Perfect isolation costs speed, so databases offer **levels**. At the usual ones, two transactions can still read the same value and then overwrite each other. This is the **lost update**.',
            ],
            '''
            import sqlite3

            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
            with db:
                db.execute("INSERT INTO accounts VALUES ('ada', 100), ('lin', 20)")

            def transfer(source, target, amount):
                with db:                                   # commit, or roll back on an error
                    db.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (amount, target))
                    db.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?", (amount, source))

            transfer("ada", "lin", 30)
            print(db.execute("SELECT * FROM accounts").fetchall())
            try:
                transfer("ada", "lin", 500)
            except sqlite3.IntegrityError as error:
                print("failed:", error)
            print(db.execute("SELECT * FROM accounts").fetchall(), "<- Lin did not keep the 500")
            ''',
            [
                code('Order without half-finished work', [
                    step('Write `place_order(customer, items)`, where `items` maps names to amounts. In one transaction, insert a row into `orders` and reduce the stock of each item.',
                         ("calls('execute') and uses('With')", 'with db: and then all the statements inside.'),
                         ("lines[0] == \"ok [('mug', 3), ('tea', 1)] 1\"", 'INSERT INTO orders (customer) VALUES (?), and UPDATE stock SET amount = amount - ? WHERE item = ?')),
                    step('If an item does not exist or there is not enough of it, raise `ValueError("not enough ITEM")`. Then nothing may be saved, not even the order.',
                         ("lines[1] == \"not enough tea [('mug', 3), ('tea', 1)] 1\"", 'Add AND amount >= ? to the UPDATE, and raise an error if rowcount is 0. The with block rolls everything back.'),
                         ("lines[2] == \"not enough rug [('mug', 3), ('tea', 1)] 1\"", 'An unknown item changes 0 rows as well.')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.executescript("""
                    CREATE TABLE stock (item TEXT PRIMARY KEY, amount INTEGER NOT NULL);
                    CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT NOT NULL);
                    INSERT INTO stock VALUES ('mug', 5), ('tea', 2);
                """)

                # Write place_order(customer, items) here


                for items in [{"mug": 2, "tea": 1}, {"mug": 1, "tea": 9}, {"mug": 1, "rug": 1}]:
                    try:
                        place_order("ada", items)
                        result = "ok"
                    except ValueError as error:
                        result = error
                    stock = db.execute("SELECT * FROM stock ORDER BY item").fetchall()
                    print(result, stock, db.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.executescript("""
                    CREATE TABLE stock (item TEXT PRIMARY KEY, amount INTEGER NOT NULL);
                    CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT NOT NULL);
                    INSERT INTO stock VALUES ('mug', 5), ('tea', 2);
                """)

                def place_order(customer, items):
                    with db:
                        db.execute("INSERT INTO orders (customer) VALUES (?)", (customer,))
                        for item, amount in items.items():
                            changed = db.execute(
                                "UPDATE stock SET amount = amount - ? WHERE item = ? AND amount >= ?",
                                (amount, item, amount)).rowcount
                            if not changed:
                                raise ValueError(f"not enough {item}")


                for items in [{"mug": 2, "tea": 1}, {"mug": 1, "tea": 9}, {"mug": 1, "rug": 1}]:
                    try:
                        place_order("ada", items)
                        result = "ok"
                    except ValueError as error:
                        result = error
                    stock = db.execute("SELECT * FROM stock ORDER BY item").fetchall()
                    print(result, stock, db.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
                '''),
                code('Detect a lost update', [
                    step('Two people edit the same page. Write `save(page_id, text, seen_version)`, which changes the text and increases the version by 1, but only if the version is still `seen_version`. Return `True` if the page was saved.',
                         ("(lambda v: call('save', 1, 'x', v))(call('load', 1)[1]) is True", 'UPDATE pages SET text = ?, version = version + 1 WHERE id = ? AND version = ?'),
                         ("call('save', 1, 'old', 0) is False", 'return rowcount == 1')),
                    step('Run the starter: Lin’s save must fail, and succeed after loading the page again.',
                         ("lines == ['Ada saves: True', 'Lin saves: False', 'Lin tries again: True', \"('Hello world! Bye.', 3)\"]", 'Keep the code at the end as it is.')),
                ], '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE pages (id INTEGER PRIMARY KEY, text TEXT, version INTEGER)")
                db.execute("INSERT INTO pages VALUES (1, 'Hello', 1)")

                def load(page_id):
                    return db.execute("SELECT text, version FROM pages WHERE id = ?", (page_id,)).fetchone()

                # Write save(page_id, text, seen_version) here


                ada_text, ada_version = load(1)
                lin_text, lin_version = load(1)                     # both see version 1
                print("Ada saves:", save(1, ada_text + " world!", ada_version))
                print("Lin saves:", save(1, lin_text + " Bye.", lin_version))
                lin_text, lin_version = load(1)
                print("Lin tries again:", save(1, lin_text + " Bye.", lin_version))
                print(load(1))
                ''', '''
                import sqlite3

                db = sqlite3.connect(":memory:")
                db.execute("CREATE TABLE pages (id INTEGER PRIMARY KEY, text TEXT, version INTEGER)")
                db.execute("INSERT INTO pages VALUES (1, 'Hello', 1)")

                def load(page_id):
                    return db.execute("SELECT text, version FROM pages WHERE id = ?", (page_id,)).fetchone()

                def save(page_id, text, seen_version):
                    cursor = db.execute(
                        "UPDATE pages SET text = ?, version = version + 1 WHERE id = ? AND version = ?",
                        (text, page_id, seen_version))
                    return cursor.rowcount == 1


                ada_text, ada_version = load(1)
                lin_text, lin_version = load(1)                     # both see version 1
                print("Ada saves:", save(1, ada_text + " world!", ada_version))
                print("Lin saves:", save(1, lin_text + " Bye.", lin_version))
                lin_text, lin_version = load(1)
                print("Lin tries again:", save(1, lin_text + " Bye.", lin_version))
                print(load(1))
                ''', intro='This technique is called **optimistic locking**: nobody has to wait, and conflicts are noticed when saving.'),
                choice('The power fails one second after COMMIT has returned. What does durability promise?', 'The changes are still there after the restart',
                       ['The changes are undone', 'Half of the changes are there', 'The database cannot start any more'], 'The log was written to disk before COMMIT returned.'),
                choice('Why should a transaction be short?', 'Others may have to wait for the rows it has locked',
                       ['Long transactions are not allowed', 'COMMIT works only within a second', 'Short ones are more accurate'], 'Never wait for a user or a slow web service inside a transaction.'),
            ], minutes=24, packages=SQL),
        lesson(
            'Schema design and NoSQL',
            ['Split data into tables without duplicates', 'Model many-to-many relations', 'Choose a kind of database for a job'],
            [
                'Good design follows one idea: **store every fact once**. If the city of a customer is copied into each of their orders, then one day two orders will disagree. Splitting tables to avoid this is called **normalization**.',
                'There are three kinds of relations. **One to many**: a customer has many orders, so the order holds the customer’s id. **Many to many**: a student takes many courses, and a course has many students, so you need a third table with both ids. **One to one** is rare.',
                'A quick test: does each column depend on *the key, the whole key, and nothing but the key*? The price of an item belongs to the item and not to the customer.',
                'Sometimes you copy data on purpose to make reading faster (**denormalization**), or because the past must not change: an invoice keeps the price *at that time*.',
                '**NoSQL** covers several other kinds. **Key-value** stores such as Redis are extremely fast and good for caches and sessions. **Document** databases such as MongoDB store whole JSON objects. **Wide-column** stores such as Cassandra handle huge numbers of writes. **Graph** databases such as Neo4j follow connections. When in doubt, start with a relational database such as PostgreSQL.',
            ],
            '''
            import sqlite3

            db = sqlite3.connect(":memory:")
            db.executescript("""
                CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
                CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
                CREATE TABLE enrolments (
                    student_id INTEGER NOT NULL REFERENCES students(id),
                    course_id INTEGER NOT NULL REFERENCES courses(id),
                    PRIMARY KEY (student_id, course_id)       -- nobody enrols twice
                );
                INSERT INTO students VALUES (1, 'Ada'), (2, 'Lin');
                INSERT INTO courses VALUES (1, 'SQL'), (2, 'HTTP');
                INSERT INTO enrolments VALUES (1, 1), (1, 2), (2, 1);
            """)
            for row in db.execute("""
                SELECT courses.title, GROUP_CONCAT(students.name, ', ')
                FROM courses
                JOIN enrolments ON enrolments.course_id = courses.id
                JOIN students ON students.id = enrolments.student_id
                GROUP BY courses.id ORDER BY courses.title
            """):
                print(row)
            ''',
            [
                code('Split a messy table', [
                    step('`SHEET` repeats the author and the country in every row. Create the tables `authors` (`id`, `name` UNIQUE, `country`) and `books` (`id`, `title`, `author_id` pointing to `authors`).',
                         ("[r[1] for r in var('db').execute('PRAGMA table_info(authors)')] == ['id', 'name', 'country'] and [r[1] for r in var('db').execute('PRAGMA table_info(books)')] == ['id', 'title', 'author_id']", 'author_id INTEGER NOT NULL REFERENCES authors(id)')),
                    step('Fill both tables from `SHEET`. Each author is stored only once.',
                         ("var('db').execute('SELECT name FROM authors ORDER BY name').fetchall() == [('Herbert',), ('Shelley',)]", 'INSERT INTO authors (name, country) VALUES (?, ?) ON CONFLICT (name) DO NOTHING'),
                         ("var('db').execute('SELECT COUNT(*) FROM books JOIN authors ON authors.id = author_id').fetchone() == (3,)", 'Insert a book with INSERT INTO books (title, author_id) SELECT ?, id FROM authors WHERE name = ?')),
                    step('Correct the country of Herbert to `USA` with a single `UPDATE`, and print all books with their country, sorted by title.',
                         ("lines == [\"('Dune', 'USA')\", \"('Frankenstein', 'UK')\", \"('Whipping Star', 'USA')\"]", 'One change in authors corrects both of his books. Print one row per line.')),
                ], '''
                import sqlite3

                SHEET = [
                    ("Dune", "Herbert", "US"),
                    ("Frankenstein", "Shelley", "UK"),
                    ("Whipping Star", "Herbert", "US"),
                ]
                db = sqlite3.connect(":memory:")
                ''', '''
                import sqlite3

                SHEET = [
                    ("Dune", "Herbert", "US"),
                    ("Frankenstein", "Shelley", "UK"),
                    ("Whipping Star", "Herbert", "US"),
                ]
                db = sqlite3.connect(":memory:")
                db.executescript("""
                    CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, country TEXT);
                    CREATE TABLE books (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL,
                        author_id INTEGER NOT NULL REFERENCES authors(id)
                    );
                """)
                for title, author, country in SHEET:
                    db.execute("INSERT INTO authors (name, country) VALUES (?, ?) ON CONFLICT (name) DO NOTHING",
                               (author, country))
                    db.execute("INSERT INTO books (title, author_id) SELECT ?, id FROM authors WHERE name = ?",
                               (title, author))

                db.execute("UPDATE authors SET country = 'USA' WHERE name = 'Herbert'")
                for row in db.execute("SELECT title, country FROM books JOIN authors ON authors.id = author_id ORDER BY title"):
                    print(row)
                '''),
                code('A tiny key-value store', [
                    step('Stores such as Redis keep values in memory and let them expire. Write a class `Store` with `set(key, value, now, ttl=None)` and `get(key, now)`. Without a `ttl`, a value stays for ever. A missing key gives `None`.',
                         ("(lambda s: (s.set('a', 1, 0), s.get('a', 10**9), s.get('b', 0)))(call('Store')) == (None, 1, None)", 'Save (value, expires) in a dictionary, where expires is None or now + ttl.')),
                    step('From the moment `now + ttl` on, the value is gone. `get` then also deletes it from `self.data`.',
                         ("(lambda s: (s.set('a', 1, 0, ttl=5), s.get('a', 4), s.get('a', 5), len(s.data)))(call('Store')) == (None, 1, None, 0)", 'if expires is not None and now >= expires: del self.data[key]; return None')),
                    step('Add `increase(key, now, ttl)`, which adds 1 to a counter and returns it. A new counter starts at 1 and gets the `ttl`. An existing one keeps its expiry time.',
                         ("(lambda s: [s.increase('a', t, 10) for t in (0, 9, 10)])(call('Store')) == [1, 2, 1]", 'If get returns None, call set with 1. Otherwise replace only the value, and keep expires.')),
                    step('Run the starter, which uses the counter as a rate limit.',
                         ("lines == ['0 ok', '1 ok', '2 ok', '3 too many requests', '60 ok']", 'Keep the code at the end as it is.')),
                ], '''
                # Write the class Store here


                store = Store()
                for second in (0, 1, 2, 3, 60):
                    count = store.increase("requests:ada", now=second, ttl=60)
                    print(second, "ok" if count <= 3 else "too many requests")
                ''', '''
                class Store:
                    def __init__(self):
                        self.data = {}

                    def set(self, key, value, now, ttl=None):
                        self.data[key] = (value, None if ttl is None else now + ttl)

                    def get(self, key, now):
                        if key not in self.data:
                            return None
                        value, expires = self.data[key]
                        if expires is not None and now >= expires:
                            del self.data[key]
                            return None
                        return value

                    def increase(self, key, now, ttl):
                        value = self.get(key, now)
                        if value is None:
                            self.set(key, 1, now, ttl)
                            return 1
                        self.data[key] = (value + 1, self.data[key][1])
                        return value + 1


                store = Store()
                for second in (0, 1, 2, 3, 60):
                    count = store.increase("requests:ada", now=second, ttl=60)
                    print(second, "ok" if count <= 3 else "too many requests")
                '''),
                choice('A bank needs to store accounts and transfers. Which database fits best?', 'PostgreSQL, with transactions and constraints',
                       ['Redis, because it is fast', 'A JSON file', 'MongoDB, because money has no fixed columns'], 'Correct data with clear relations is exactly what relational databases are made for.'),
                choice('Why does an invoice store the price, although the product has one too?', 'The price on an old invoice must not change later',
                       ['To save a join, and for no other reason', 'By mistake: every copy is wrong', 'Prices cannot be joined'], 'They are two different facts: the price today, and the price on that day.'),
            ], minutes=26, packages=SQL),
    ],
    [
        ('What is an index?', 'A sorted structure that helps to find rows quickly', ['The number of the first row', 'A copy of the whole database', 'A list of all tables'], 'It is usually a B-tree.'),
        ('What does SCAN mean in a query plan?', 'The database reads the whole table', ['It uses an index', 'It looks for viruses', 'It reads one row'], 'That is fine for small tables, and slow for large ones.'),
        ('What does this code print?', 'True', ['False', 'None', 'An error'], 'The primary key can be searched directly, without another index.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (id INTEGER PRIMARY KEY)")\nplan = db.execute("EXPLAIN QUERY PLAN SELECT * FROM t WHERE id = 1").fetchone()[3]\nprint(plan.startswith("SEARCH"))'),
        ('What is the price of an index?', 'Every write becomes a little slower', ['Reading becomes slower', 'The data is less accurate', 'There is none'], 'The index has to be updated too, and it needs space.'),
        ('What does the A in ACID stand for?', 'Atomicity: all or nothing', ['Accuracy: correct data', 'Access: who may read', 'Availability: always online'], 'The others are consistency, isolation, and durability.'),
        ('What does this code print?', '[]', ['[(1,)]', '[(None,)]', 'An error'], 'The exception leaves the with block, so the INSERT is rolled back.', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (n)")\ntry:\n    with db:\n        db.execute("INSERT INTO t VALUES (1)")\n        raise ValueError\nexcept ValueError:\n    pass\nprint(db.execute("SELECT * FROM t").fetchall())'),
        ('What is a lost update?', 'Two people overwrite each other’s changes', ['A commit without a network', 'A deleted table', 'An update without WHERE'], 'A version number lets you notice it.'),
        ('How do you model students and courses?', 'With a third table that holds both ids', ['With a list of ids in a text column', 'With one column for each course', 'With one table for each student'], 'Many-to-many relations need a table of their own.'),
        ('What is the goal of normalization?', 'To store every fact only once', ['To make all tables the same size', 'To sort the rows', 'To use fewer tables'], 'Then data cannot contradict itself.'),
        ('Which job suits a key-value store such as Redis?', 'A cache or login sessions', ['Reports with many joins', 'An accounting system', 'Searching long texts'], 'You look up one key, very quickly.'),
    ],
    [
        ('Create an index', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (a, b)")\ndb.execute("CREATE INDEX t_a_b ON t (a, b)")\nprint(db.execute("EXPLAIN QUERY PLAN SELECT * FROM t WHERE a = 1").fetchone()[3][:6])', 'It helps with a, and with a and b, but not with b alone.'),
        ('Transaction', 'import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("CREATE TABLE t (n)")\nwith db:\n    db.execute("INSERT INTO t VALUES (1)")\nprint(db.in_transaction)', 'Commits at the end, and rolls back on an error.'),
        ('Optimistic locking', 'SQL = "UPDATE pages SET text = ?, version = version + 1 WHERE id = ? AND version = ?"\nprint(SQL)', 'If rowcount is 0, somebody else was faster.'),
        ('Many to many', 'SQL = """CREATE TABLE enrolments (\n    student_id INTEGER REFERENCES students(id),\n    course_id INTEGER REFERENCES courses(id),\n    PRIMARY KEY (student_id, course_id)\n)"""\nprint(SQL)', 'A table of its own for the relation.'),
        ('Which database?', 'CHOICE = {"most things": "PostgreSQL", "on a phone or small site": "SQLite", "cache": "Redis", "flexible documents": "MongoDB", "full-text search": "Elasticsearch"}\nfor need, name in CHOICE.items():\n    print(f"{need}: {name}")', 'When in doubt: PostgreSQL.'),
    ],
)

SERVICE = '''
import hashlib
import json
import sqlite3
from http import HTTPStatus
from urllib.parse import parse_qsl

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row

def reply(status, data=None, **headers):
    """Build a complete HTTP response as text."""
    body = "" if data is None else json.dumps(data)
    lines = [f"HTTP/1.1 {status} {HTTPStatus(status).phrase}", f"Content-Length: {len(body.encode())}"]
    lines += [f"{name.replace('_', '-')}: {value}" for name, value in headers.items()]
    return "\\r\\n".join(lines) + "\\r\\n\\r\\n" + body

'''

SCENARIO = '''

def send(method, target, data=None, **headers):
    """Act as the client: send a request, and return the status, headers, and data."""
    body = "" if data is None else data if isinstance(data, str) else json.dumps(data)
    head = [f"{method} {target} HTTP/1.1", "Host: bookmarks.example"]
    head += [f"{name.replace('_', '-')}: {value}" for name, value in headers.items()]
    raw = handle("\\r\\n".join(head) + "\\r\\n\\r\\n" + body)
    head, _, body = raw.partition("\\r\\n\\r\\n")
    first, *rest = head.split("\\r\\n")
    return int(first.split(" ")[1]), dict(line.split(": ", 1) for line in rest), json.loads(body) if body else None

if __name__ == "__main__":
    print(send("POST", "/bookmarks", {"url": "https://python.org", "tags": ["python", "docs"]})[::2])
    print(send("POST", "/bookmarks", {"url": "https://sqlite.org", "tags": ["docs"]})[::2])
    print(send("POST", "/bookmarks", {"url": "https://python.org", "tags": []})[::2])
    print(send("POST", "/bookmarks", "not json")[::2])
    print(send("GET", "/bookmarks?tag=python")[::2])
    status, headers, data = send("GET", "/bookmarks/2")
    print(status, data)
    print(send("GET", "/bookmarks/2", If_None_Match=headers["ETag"])[::2])
    print(send("DELETE", "/bookmarks/2")[::2], send("GET", "/bookmarks/2")[0], send("PUT", "/bookmarks")[0])
'''

PROJECT = project(
    'Project: A bookmark service over HTTP',
    ['Combine HTTP, SQL, and caching in one program', 'Map errors to the right status codes', 'Keep related changes in one transaction'],
    [
        'In this project, you build a complete small backend without a framework. It receives raw HTTP requests as text, stores bookmarks with tags in a relational database, and answers with raw HTTP responses. Frameworks such as Flask and FastAPI do the same work for you, and after this you will know what happens inside them.',
        'The plan: three tables (bookmarks, tags, and the many-to-many table between them), a function that parses requests, and a function `handle` that chooses what to do.',
        'A helper `reply` builds the responses, and `send` plays the client. Both are given. Work through the steps one at a time, and press Run after each one.',
        'The example shows how the pieces fit together, with a single route that only counts visits.',
    ],
    '''
    import sqlite3

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE visits (path TEXT PRIMARY KEY, count INTEGER NOT NULL)")

    def handle(raw):
        method, target, _ = raw.partition("\\r\\n")[0].split(" ")
        if method != "GET":
            return "HTTP/1.1 405 Method Not Allowed\\r\\n\\r\\n"
        with db:
            db.execute("INSERT INTO visits VALUES (?, 1) ON CONFLICT (path) DO UPDATE SET count = count + 1", (target,))
        count, = db.execute("SELECT count FROM visits WHERE path = ?", (target,)).fetchone()
        return f"HTTP/1.1 200 OK\\r\\n\\r\\n{target} has {count} visits"

    for line in ("GET /home HTTP/1.1", "GET /home HTTP/1.1", "POST /home HTTP/1.1"):
        response = handle(line + "\\r\\nHost: x\\r\\n\\r\\n")
        print(response.splitlines()[0], "|", response.partition("\\r\\n\\r\\n")[2])
    ''',
    [
        code('Build the bookmark service', [
            step('**Tables.** Create `bookmarks` (`id` as the primary key, `url` text, UNIQUE and NOT NULL), `tags` (`id`, `name` UNIQUE and NOT NULL), and `bookmark_tags` (`bookmark_id` and `tag_id`, which together form the primary key).',
                 ("[[r[1] for r in var('db').execute(f'PRAGMA table_info({t})')] for t in ('bookmarks', 'tags', 'bookmark_tags')] == [['id', 'url'], ['id', 'name'], ['bookmark_id', 'tag_id']]", 'Use db.executescript with three CREATE TABLE statements. The last one ends with PRIMARY KEY (bookmark_id, tag_id).')),
            step('**Parsing.** Write `parse(raw)`, which returns `(method, path, query, headers, body)`. `query` and `headers` are dictionaries, and the header names are in lower case.',
                 ("tuple(call('parse', 'GET /a?x=1 HTTP/1.1\\r\\nHost: h:80\\r\\n\\r\\nhi')) == ('GET', '/a', {'x': '1'}, {'host': 'h:80'}, 'hi')", 'You wrote almost the same function in the lesson on requests and responses.')),
            step('**Create.** In `handle(raw)`, `POST /bookmarks` with JSON such as `{"url": "https://…", "tags": ["docs"]}` saves the bookmark and its tags in one transaction, and returns 201 with `{"id": 1}`.',
                 ("(lambda s: s[0] == 201 and s[2] == {'id': s[2]['id']})(call('send', 'POST', '/bookmarks', {'url': 'https://check.example/1', 'tags': ['t1', 't1', 't2']}))", 'with db: insert the bookmark and take cursor.lastrowid. For each tag in set(tags): INSERT ... ON CONFLICT (name) DO NOTHING, and then INSERT INTO bookmark_tags SELECT ?, id FROM tags WHERE name = ?')),
            step('Invalid JSON, or a `url` that does not start with `http://` or `https://`, returns 400 with `{"error": "…"}`. A URL that is already saved returns 409.',
                 ("[call('send', 'POST', '/bookmarks', d)[0] for d in ('{', {'tags': []}, {'url': 'ftp://x'}, {'url': 5}, [1])] == [400] * 5", 'Catch json.JSONDecodeError. Check isinstance(data, dict), and that the url is text that starts with ("http://", "https://").'),
                 ("[call('send', 'POST', '/bookmarks', {'url': 'https://check.example/2'})[0] for _ in range(2)] == [201, 409]", 'Catch sqlite3.IntegrityError and return 409. The tags may be missing: data.get("tags", []).')),
            step('**Read one.** `GET /bookmarks/1` returns 200 with `{"id": 1, "url": "…", "tags": ["…"]}`, with the tags in alphabetical order, and an `ETag` header. If `If-None-Match` contains this ETag, return 304 without a body. An unknown id returns 404.',
                 ("(lambda r: (lambda s: (s[0], s[2], call('send', 'GET', f'/bookmarks/{r}', If_None_Match=s[1]['ETag'])[::2]) == (200, {'id': r, 'url': 'https://check.example/3', 'tags': ['a', 'b']}, (304, None)))(call('send', 'GET', f'/bookmarks/{r}')))(call('send', 'POST', '/bookmarks', {'url': 'https://check.example/3', 'tags': ['b', 'a']})[2]['id'])", 'Make the ETag from a hash of the JSON: \'"\' + hashlib.sha256(...).hexdigest()[:16] + \'"\'. Pass it as reply(200, data, ETag=etag).'),
                 ("call('send', 'GET', '/bookmarks/99999')[0] == 404 and call('send', 'GET', '/bookmarks/x')[0] == 404", 'Check isdigit() before you convert the id.')),
            step('**List.** `GET /bookmarks` returns all bookmarks in the order of their ids. `?tag=docs` returns only those with this tag.',
                 ("(lambda a, b: a[0] == 200 and [x['url'] for x in a[2]] == ['https://check.example/4'] and len(b[2]) == var('db').execute('SELECT COUNT(*) FROM bookmarks').fetchone()[0])((call('send', 'POST', '/bookmarks', {'url': 'https://check.example/4', 'tags': ['only-here']}), call('send', 'GET', '/bookmarks?tag=only-here'))[1], call('send', 'GET', '/bookmarks'))", 'Join bookmarks, bookmark_tags, and tags, with WHERE tags.name = ?.'),
                 ("call('send', 'GET', '/bookmarks?tag=x%27%20OR%201=1--')[2] == []", 'Use a placeholder for the tag.')),
            step('**Delete.** `DELETE /bookmarks/1` removes the bookmark and its tag links, and returns 204. Other methods return 405, and other paths return 404.',
                 ("(lambda r: (call('send', 'DELETE', f'/bookmarks/{r}')[::2], call('send', 'DELETE', f'/bookmarks/{r}')[0], var('db').execute('SELECT COUNT(*) FROM bookmark_tags WHERE bookmark_id = ?', (r,)).fetchone()[0]))(call('send', 'POST', '/bookmarks', {'url': 'https://check.example/5', 'tags': ['z']})[2]['id']) == ((204, None), 404, 0)", 'Delete from bookmark_tags first and then from bookmarks, in one transaction.'),
                 ("[call('send', m, p)[0] for m, p in (('PUT', '/bookmarks'), ('PATCH', '/bookmarks/1'), ('GET', '/'), ('GET', '/users'))] == [405, 405, 404, 404]", 'Decide on the path first, and then on the method.')),
            step('**The whole story.** The scenario at the end prints the expected output.',
                 ("lines == ['(201, {\\'id\\': 1})', '(201, {\\'id\\': 2})', lines[2], lines[3], \"(200, [{'id': 1, 'url': 'https://python.org', 'tags': ['docs', 'python']}])\", \"200 {'id': 2, 'url': 'https://sqlite.org', 'tags': ['docs']}\", '(304, None)', '(204, None) 404 405'] and lines[2].startswith('(409') and lines[3].startswith('(400')", 'Compare your output with the expected output line by line.')),
        ], SERVICE + '''# 1. Create the tables


# 2. parse(raw)


# 3. handle(raw): routes for /bookmarks and /bookmarks/ID
''' + SCENARIO, SERVICE + '''db.executescript("""
    CREATE TABLE bookmarks (id INTEGER PRIMARY KEY, url TEXT UNIQUE NOT NULL);
    CREATE TABLE tags (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
    CREATE TABLE bookmark_tags (
        bookmark_id INTEGER NOT NULL REFERENCES bookmarks(id),
        tag_id INTEGER NOT NULL REFERENCES tags(id),
        PRIMARY KEY (bookmark_id, tag_id)
    );
""")

def parse(raw):
    head, _, body = raw.partition("\\r\\n\\r\\n")
    first, *rest = head.split("\\r\\n")
    method, target, _ = first.split(" ")
    path, _, query = target.partition("?")
    headers = {}
    for line in rest:
        name, _, value = line.partition(":")
        headers[name.lower()] = value.strip()
    return method, path, dict(parse_qsl(query)), headers, body

def load(bookmark_id):
    row = db.execute("SELECT id, url FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    if row is None:
        return None
    tags = db.execute("""
        SELECT name FROM tags JOIN bookmark_tags ON tag_id = tags.id WHERE bookmark_id = ? ORDER BY name
    """, (bookmark_id,))
    return {**dict(row), "tags": [tag["name"] for tag in tags]}

def create(body):
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return reply(400, {"error": "the body is not valid JSON"})
    url = data.get("url") if isinstance(data, dict) else None
    if not isinstance(url, str) or not url.startswith(("http://", "https://")):
        return reply(400, {"error": "url must start with http:// or https://"})
    try:
        with db:
            bookmark_id = db.execute("INSERT INTO bookmarks (url) VALUES (?)", (url,)).lastrowid
            for tag in set(data.get("tags", [])):
                db.execute("INSERT INTO tags (name) VALUES (?) ON CONFLICT (name) DO NOTHING", (tag,))
                db.execute("INSERT INTO bookmark_tags SELECT ?, id FROM tags WHERE name = ?", (bookmark_id, tag))
    except sqlite3.IntegrityError:
        return reply(409, {"error": "this url is already saved"})
    return reply(201, {"id": bookmark_id})

def show(bookmark_id, headers):
    data = load(bookmark_id)
    if data is None:
        return reply(404, {"error": "not found"})
    etag = '"' + hashlib.sha256(json.dumps(data).encode()).hexdigest()[:16] + '"'
    if headers.get("if-none-match") == etag:
        return reply(304, ETag=etag)
    return reply(200, data, ETag=etag)

def list_all(query):
    if "tag" in query:
        rows = db.execute("""
            SELECT bookmark_id AS id FROM bookmark_tags JOIN tags ON tags.id = tag_id WHERE name = ? ORDER BY 1
        """, (query["tag"],)).fetchall()
    else:
        rows = db.execute("SELECT id FROM bookmarks ORDER BY id").fetchall()
    return reply(200, [load(row["id"]) for row in rows])

def delete(bookmark_id):
    with db:
        db.execute("DELETE FROM bookmark_tags WHERE bookmark_id = ?", (bookmark_id,))
        removed = db.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,)).rowcount
    return reply(204) if removed else reply(404, {"error": "not found"})

def handle(raw):
    method, path, query, headers, body = parse(raw)
    parts = path.strip("/").split("/")
    if parts == ["bookmarks"]:
        if method == "GET":
            return list_all(query)
        if method == "POST":
            return create(body)
        return reply(405, {"error": "method not allowed"})
    if len(parts) == 2 and parts[0] == "bookmarks" and parts[1].isdigit():
        if method == "GET":
            return show(int(parts[1]), headers)
        if method == "DELETE":
            return delete(int(parts[1]))
        return reply(405, {"error": "method not allowed"})
    return reply(404, {"error": "not found"})
''' + SCENARIO, hint='Write one small function for each route, such as create(body) and show(bookmark_id, headers). Then handle only has to choose between them.'),
    ], packages=SQL)

EXTRAS = {
    'Tables, keys, and SELECT': extra([
        page('Worked example: from a question to a query', [
            'Build a query step by step. Where is the data (`FROM`)? Which rows (`WHERE`)? Which columns (`SELECT`)? In which order (`ORDER BY`)? How many (`LIMIT`)?',
            '`CASE` chooses a value, much like `if`, and `AS` gives a column a name. `DISTINCT` removes duplicates.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE trips (id INTEGER PRIMARY KEY, city TEXT, country TEXT, days INTEGER, cost REAL)")
        db.execute("""INSERT INTO trips (city, country, days, cost) VALUES
            ('Oslo', 'Norway', 3, 900), ('Rome', 'Italy', 5, 750), ('Milan', 'Italy', 2, 400), ('Bergen', 'Norway', 4, 1000)""")

        print("countries:", [row[0] for row in db.execute("SELECT DISTINCT country FROM trips ORDER BY country")])

        query = """
            SELECT city,
                   cost / days AS per_day,
                   CASE WHEN days > 3 THEN 'long' ELSE 'short' END AS kind
            FROM trips
            WHERE country IN ('Norway', 'Italy') AND cost < 1000
            ORDER BY per_day
            LIMIT 3
        """
        for row in db.execute(query):
            print(row)
        '''),
        page('Going deeper: the real order of a query', [
            'You write `SELECT` first, but the database works in another order: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. That explains why `WHERE` usually cannot use a name that you define in `SELECT`.',
            'For **pages** of results, `LIMIT 20 OFFSET 100000` is slow, because the database has to read and skip 100,000 rows. **Keyset pagination** remembers the last id and asks for what comes after it. That is fast at any depth, and nothing is shown twice when new rows arrive.',
            'A query can also contain another one. `WITH name AS (…)` gives the inner query a name and keeps it readable.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, likes INTEGER)")
        db.executemany("INSERT INTO posts (title, likes) VALUES (?, ?)", [(f"post {n}", n * 37 % 11) for n in range(1, 8)])

        last_id = 0
        while page := db.execute("SELECT id, title FROM posts WHERE id > ? ORDER BY id LIMIT 3", (last_id,)).fetchall():
            print([title for _, title in page])
            last_id = page[-1][0]

        print(db.execute("""
            WITH average AS (SELECT AVG(likes) AS value FROM posts)
            SELECT title, likes FROM posts, average WHERE likes > average.value ORDER BY likes DESC
        """).fetchall())
        '''),
        page('Common mistakes', [
            '**Using `= NULL`.** It is never true. Write `IS NULL`.',
            '**`SELECT *` in programs.** You load columns that you do not need, and the program may break when somebody adds one. Name the columns.',
            '**Mixing up AND and OR.** AND is stronger than OR. Use brackets.',
            '**Storing money as REAL.** Decimal fractions are not exact. Store whole cents as an INTEGER.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE people (name TEXT, city TEXT, active INTEGER)")
        db.execute("INSERT INTO people VALUES ('Ada', 'Oslo', 0), ('Lin', 'Rome', 1), ('Sam', 'Oslo', 1)")

        wrong = "SELECT name FROM people WHERE city = 'Oslo' OR city = 'Rome' AND active = 1"
        right = "SELECT name FROM people WHERE (city = 'Oslo' OR city = 'Rome') AND active = 1"
        print("wrong:", db.execute(wrong).fetchall())
        print("right:", db.execute(right).fetchall())
        print("0.1 + 0.2 =", db.execute("SELECT 0.1 + 0.2 = 0.3").fetchone()[0] == 1)
        print("10 + 20 cents =", db.execute("SELECT 10 + 20 = 30").fetchone()[0] == 1)
        '''),
    ], [
        fcc('HXV3zeQKqGY', 'SQL tutorial, full database course for beginners'),
        corey('pd-0G0MigUA', 'SQLite tutorial, complete overview'),
        docs('library/sqlite3.html', 'sqlite3'),
        ('course', 'SQLBolt: learn SQL with simple, interactive exercises', 'https://sqlbolt.com/'),
        ('article', 'W3Schools: SQL tutorial', 'https://www.w3schools.com/sql/'),
    ], search='sql tutorial for beginners select where'),

    'Joins and grouping': extra([
        page('Worked example: joins drawn out', [
            'Let us do a join by hand with Python loops: for every customer, look for the matching orders. The database has the same result, but uses much faster methods.',
            'With the inner join, Kai disappears. With the left join, Kai stays, with `None` for the missing order.',
        ], SHOP + '''
customers = db.execute("SELECT id, name FROM customers").fetchall()
orders = db.execute("SELECT customer_id, item FROM orders").fetchall()

inner, left = [], []
for customer_id, name in customers:
    matches = [(name, item) for order_customer, item in orders if order_customer == customer_id]
    inner += matches
    left += matches or [(name, None)]
print("inner:", len(inner), "rows, left:", len(left), "rows, the last one is", left[-1])

sql = "SELECT name, item FROM customers {} JOIN orders ON customer_id = customers.id"
print("same as SQL:", sorted(db.execute(sql.format(""))) == sorted(inner),
      set(db.execute(sql.format("LEFT"))) == set(left))
'''),
        page('Going deeper: window functions', [
            '`GROUP BY` melts many rows into one. A **window function** calculates over a group but keeps every row. `SUM(price) OVER (PARTITION BY customer_id ORDER BY id)` is a running total for each customer.',
            '`ROW_NUMBER()` solves a classic task: the most expensive order of each customer. Number the rows of each group, and then keep number 1.',
            'These questions come up again and again in job interviews for backend and data roles.',
        ], SHOP + '''
for row in db.execute("""
    SELECT id, customer_id, price, SUM(price) OVER (PARTITION BY customer_id ORDER BY id) AS running
    FROM orders WHERE customer_id < 3 ORDER BY customer_id, id
"""):
    print(row)

print(db.execute("""
    WITH ranked AS (
        SELECT c.name, o.item, ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY o.price DESC, o.id) AS place
        FROM customers c JOIN orders o ON o.customer_id = c.id
    )
    SELECT name, item FROM ranked WHERE place = 1 ORDER BY name
""").fetchall())
'''),
        page('Common mistakes', [
            '**Undoing a LEFT JOIN with WHERE.** A condition on the right table removes the NULL rows again. Put it into `ON` instead.',
            '**Multiplying rows by accident.** If you join two "many" tables, such as orders and phone numbers, every order appears once for each phone number, and the sums are wrong.',
            '**The N+1 problem.** One query for the list, and then another one for each row, makes 101 queries for 100 customers. Use a join.',
        ], SHOP + '''
wrong = """SELECT name, COUNT(orders.id) FROM customers LEFT JOIN orders ON customer_id = customers.id
           WHERE item = 'lamp' GROUP BY customers.id ORDER BY name"""
right = """SELECT name, COUNT(orders.id) FROM customers LEFT JOIN orders ON customer_id = customers.id
           AND item = 'lamp' GROUP BY customers.id ORDER BY name"""
print("WHERE:", db.execute(wrong).fetchall())
print("ON:   ", db.execute(right).fetchall())

db.execute("CREATE TABLE phones (customer_id INTEGER, number TEXT)")
db.execute("INSERT INTO phones VALUES (2, '111'), (2, '222')")
print("Lin really spent", db.execute("SELECT SUM(price) FROM orders WHERE customer_id = 2").fetchone()[0])
print("with phones joined:", db.execute("""
    SELECT SUM(price) FROM orders JOIN phones ON phones.customer_id = orders.customer_id""").fetchone()[0])
'''),
    ], [
        fcc('HXV3zeQKqGY', 'SQL tutorial, full database course for beginners'),
        ('article', 'W3Schools: SQL joins', 'https://www.w3schools.com/sql/sql_join.asp'),
        ('course', 'SQLBolt: learn SQL with simple, interactive exercises', 'https://sqlbolt.com/'),
        docs('library/sqlite3.html', 'sqlite3'),
        rp('python-sql-libraries', 'Introduction to Python SQL libraries'),
    ], search='sql joins group by explained'),

    'SQL from Python, safely': extra([
        page('Worked example: an attack, step by step', [
            'This login form joins text. The attacker types a name and then `--`, which starts a comment in SQL. The check of the password becomes part of the comment.',
            'With placeholders, the same text is just a very strange name that nobody has.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE users (name TEXT, password_hash TEXT)")
        db.execute("INSERT INTO users VALUES ('admin', 'f00d')")

        def login_unsafe(name, password_hash):
            sql = f"SELECT name FROM users WHERE name = '{name}' AND password_hash = '{password_hash}'"
            print("  SQL:", sql)
            return db.execute(sql).fetchone()

        def login(name, password_hash):
            return db.execute("SELECT name FROM users WHERE name = ? AND password_hash = ?", (name, password_hash)).fetchone()

        print("unsafe:", login_unsafe("admin' --", "whatever"))
        print("safe:  ", login("admin' --", "whatever"))
        print("normal:", login("admin", "f00d"))
        '''),
        page('Going deeper: migrations and ORMs', [
            'Your tables will change while real data is in them. A **migration** is a small numbered script for each change. The database remembers which ones have already run, so every computer reaches the same state. Tools such as Alembic and Django migrations do exactly this.',
            'An **ORM**, such as SQLAlchemy or the Django ORM, turns rows into objects and writes the SQL for you. It saves a lot of typing and uses placeholders by itself. But you still have to understand the SQL it creates, above all to notice N+1 queries.',
        ], '''
        import sqlite3

        MIGRATIONS = [
            "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)",
            "ALTER TABLE users ADD COLUMN email TEXT",
            "CREATE UNIQUE INDEX users_email ON users (email)",
        ]

        def migrate(db, migrations):
            done = db.execute("PRAGMA user_version").fetchone()[0]
            for number, sql in enumerate(migrations[done:], start=done + 1):
                with db:
                    db.execute(sql)
                    db.execute(f"PRAGMA user_version = {number}")
                print("applied", number)
            return len(migrations) - done

        db = sqlite3.connect(":memory:")
        migrate(db, MIGRATIONS[:1])                        # last month
        db.execute("INSERT INTO users (name) VALUES ('ada')")
        migrate(db, MIGRATIONS)                            # today, with two new ones
        print("again:", migrate(db, MIGRATIONS), "changes")
        print(db.execute("SELECT * FROM users").fetchall())
        '''),
        page('Common mistakes', [
            '**Forgetting the comma: `("ada")` is text, not a tuple.** Then each letter counts as one value. Write `("ada",)`.',
            '**Foreign keys are off by default in SQLite.** Switch them on for each connection with `PRAGMA foreign_keys = ON`. PostgreSQL and MySQL always check them.',
            '**Deleting without trying first.** Run the `WHERE` as a `SELECT COUNT(*)` before you use it in a `DELETE`.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        try:
            db.execute("SELECT ?", ("ada"))
        except sqlite3.ProgrammingError as error:
            print(error)

        db.execute("CREATE TABLE authors (id INTEGER PRIMARY KEY)")
        db.execute("CREATE TABLE books (title TEXT, author_id INTEGER REFERENCES authors(id))")
        db.commit()
        for setting in ("OFF", "ON"):
            db.execute(f"PRAGMA foreign_keys = {setting}")
            try:
                with db:
                    db.execute("INSERT INTO books VALUES ('Ghost book', 99)")
                print(setting, "-> saved, although author 99 does not exist")
            except sqlite3.IntegrityError as error:
                print(setting, "->", error)
        '''),
    ], [
        corey('pd-0G0MigUA', 'SQLite tutorial, complete overview'),
        docs('library/sqlite3.html#sqlite3-placeholders', 'sqlite3 placeholders'),
        rp('prevent-python-sql-injection', 'Preventing SQL injection attacks with Python'),
        rp('python-sqlite-sqlalchemy', 'Data management with Python, SQLite, and SQLAlchemy'),
        ('article', 'OWASP: SQL injection prevention cheat sheet', 'https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html'),
    ], search='python sqlite3 sql injection placeholders'),

    'Indexes and query plans': extra([
        page('Worked example: count the steps', [
            'SQLite can tell us how many steps its virtual machine takes. We ask the same question with and without an index.',
            'The time of a full scan grows with the table. The time of an index search hardly changes at all.',
        ], '''
        import sqlite3

        def steps(db, sql):
            counter = [0]
            def count():
                counter[0] += 1
            db.set_progress_handler(count, 1)
            db.execute(sql).fetchall()
            db.set_progress_handler(None, 1)
            return counter[0]

        for size in (100, 1000, 10000):
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE t (name TEXT)")
            db.executemany("INSERT INTO t VALUES (?)", ((f"name{n}",) for n in range(size)))
            question = "SELECT * FROM t WHERE name = 'name42'"
            without = steps(db, question)
            db.execute("CREATE INDEX t_name ON t (name)")
            print(f"{size:>6} rows: more than {size} steps without an index: {without > size},",
                  f"fewer than 30 with one: {steps(db, question) < 30}")
        '''),
        page('Going deeper: B-trees and covering indexes', [
            'In a binary tree, every node has two children, so a million values are about 20 levels deep, and each level may mean one slow read from the disk. A **B-tree** node fills a whole disk page with hundreds of values. Three levels are enough for a million.',
            'If an index contains *all* the columns that a query needs, the database does not have to look at the table at all. This is called a **covering index**.',
            'An index helps only if it is **selective**. If half of all rows match, reading the whole table is faster than jumping back and forth.',
            'For very large numbers of writes, some databases use an **LSM tree** instead of a B-tree: they collect changes in memory, write them out as sorted files, and merge these files later. RocksDB and Cassandra work this way.',
        ], '''
        import math
        import sqlite3

        for children in (2, 300):
            print(f"{children} children per node: {math.ceil(math.log(1_000_000, children))} levels for a million values")

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, city TEXT, name TEXT, bio TEXT)")
        db.execute("CREATE INDEX users_city_name ON users (city, name)")

        def plan(sql):
            return db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3]

        print(plan("SELECT name FROM users WHERE city = 'Oslo'"))
        print(plan("SELECT bio FROM users WHERE city = 'Oslo'"))
        '''),
        page('Common mistakes', [
            '**Calculating with the column.** With `WHERE lower(email) = …`, the normal index on `email` is useless. Create an index on the expression, or store the value in lower case.',
            '**The wrong order of columns.** An index on `(a, b)` does not help with `b` alone.',
            '**An index on everything.** Writing becomes slow, and the database grows. Look at the slowest queries first.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, age INTEGER)")
        db.execute("CREATE INDEX users_email ON users (email)")

        def uses_index(sql):
            return "USING INDEX" in db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3]

        print("plain column:   ", uses_index("SELECT age FROM users WHERE email = 'a@b.c'"))
        print("with a function:", uses_index("SELECT age FROM users WHERE lower(email) = 'a@b.c'"))
        db.execute("CREATE INDEX users_email_lower ON users (lower(email))")
        print("index on it:    ", uses_index("SELECT age FROM users WHERE lower(email) = 'a@b.c'"))
        '''),
    ], [
        video('Laracon EU', 'HubezKbFL7E', 'Things every developer needs to know about database indexing'),
        video('Hussein Nasser', '-qNSXK7s7_w', 'Database indexing explained (with PostgreSQL)'),
        video('Abdul Bari', 'aZjYr87r1b8', 'B trees and B+ trees, and how they are useful in databases'),
        docs('library/sqlite3.html', 'sqlite3'),
        ('article', 'Use The Index, Luke: a guide to database performance', 'https://use-the-index-luke.com/'),
        ('article', 'SQLite: EXPLAIN QUERY PLAN', 'https://www.sqlite.org/eqp.html'),
    ], search='database index b-tree explain query plan'),

    'Transactions and ACID': extra([
        page('Worked example: two connections', [
            'Here, two programs use the same database file. The reader does not see the new order until the writer has committed it. This is **isolation**.',
            'If the writer rolls back, the reader never finds out that there was anything.',
        ], '''
        import sqlite3
        from pathlib import Path

        Path("shop.db").unlink(missing_ok=True)
        writer = sqlite3.connect("shop.db")
        reader = sqlite3.connect("shop.db")
        writer.execute("CREATE TABLE orders (item TEXT)")
        writer.commit()

        def seen_by_reader():
            return reader.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

        writer.execute("INSERT INTO orders VALUES ('mug')")
        print("writer sees", writer.execute("SELECT COUNT(*) FROM orders").fetchone()[0], "| reader sees", seen_by_reader())
        writer.commit()
        print("after commit, reader sees", seen_by_reader())

        writer.execute("INSERT INTO orders VALUES ('lamp')")
        writer.rollback()
        print("after rollback, reader sees", seen_by_reader())
        writer.close()
        reader.close()
        '''),
        page('Going deeper: recovery, isolation levels, and locks', [
            'This model of a **write-ahead log** shows durability. After a crash, the database reads the log from the beginning. Changes with a commit are repeated, and those without one are ignored.',
            '**Isolation levels**, from weak to strong: *read committed* (you see only committed data, but it can change while you work), *repeatable read* (you always see the same snapshot), and *serializable* (as if all transactions ran one after another). PostgreSQL uses read committed unless you say otherwise.',
            '**Optimistic** locking checks for conflicts when saving. **Pessimistic** locking, `SELECT … FOR UPDATE` in PostgreSQL and MySQL, makes the others wait. Use it when conflicts are common. If two transactions lock rows in a different order, a **deadlock** is possible. The database notices it and cancels one of them, so be ready to try again.',
        ], '''
        log = [
            ("T1", "set", "ada", 70),
            ("T1", "set", "lin", 50),
            ("T2", "set", "ada", 0),
            ("T1", "commit"),
            # the power fails here: T2 never committed
        ]

        def recover(table, log):
            committed = {entry[0] for entry in log if entry[1] == "commit"}
            for transaction, action, *change in log:
                if action == "set" and transaction in committed:
                    name, value = change
                    table[name] = value
                    print("repeat", transaction, change)
                elif action == "set":
                    print("ignore", transaction, change)
            return table

        print(recover({"ada": 100, "lin": 20}, log))
        '''),
        page('Common mistakes', [
            '**Forgetting to commit.** When the program ends, your changes are gone. Use `with db:`.',
            '**Catching the error inside the `with` block.** Then the block ends normally and *commits* the half-finished work. Catch it outside.',
            '**Sending an email inside a transaction.** An email cannot be rolled back. First commit, and then send.',
        ], '''
        import sqlite3

        def run(catch_inside):
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE steps (name TEXT)")
            db.commit()

            def work():
                db.execute("INSERT INTO steps VALUES ('first half')")
                raise ValueError("something failed")

            try:
                with db:
                    if catch_inside:
                        try:
                            work()
                        except ValueError:
                            pass
                    else:
                        work()
            except ValueError:
                pass
            return db.execute("SELECT * FROM steps").fetchall()

        print("caught inside: ", run(True), "<- half of the work was saved")
        print("caught outside:", run(False))
        '''),
    ], [
        fcc('HXV3zeQKqGY', 'SQL tutorial, full database course for beginners'),
        docs('library/sqlite3.html#sqlite3-controlling-transactions', 'transaction control in sqlite3'),
        ('article', 'SQLite: transactions', 'https://www.sqlite.org/lang_transaction.html'),
        ('article', 'PostgreSQL: official tutorial', 'https://www.postgresql.org/docs/current/tutorial.html'),
    ], search='database transactions acid isolation levels explained'),

    'Schema design and NoSQL': extra([
        page('Worked example: the same data as a document', [
            'A document database stores an order as one JSON object. Reading one order needs no join. But a question across all orders, such as the total per item, has to open every document.',
            'In the relational version, every question is possible. The price is that you have to put the pieces together again.',
        ], '''
        import json
        import sqlite3

        documents = {
            "order:1": {"customer": "Ada", "lines": [{"item": "mug", "amount": 2}, {"item": "tea", "amount": 1}]},
            "order:2": {"customer": "Lin", "lines": [{"item": "tea", "amount": 4}]},
        }
        print("one order, one look-up:", json.dumps(documents["order:1"]))

        totals = {}
        for document in documents.values():                # has to read everything
            for line in document["lines"]:
                totals[line["item"]] = totals.get(line["item"], 0) + line["amount"]
        print("total per item, by hand:", totals)

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE lines (order_id INTEGER, item TEXT, amount INTEGER)")
        for key, document in documents.items():
            for line in document["lines"]:
                db.execute("INSERT INTO lines VALUES (?, ?, ?)", (key.split(":")[1], line["item"], line["amount"]))
        print("total per item, SQL:    ", db.execute("SELECT item, SUM(amount) FROM lines GROUP BY item ORDER BY item").fetchall())
        '''),
        page('Going deeper: replication, sharding, and CAP', [
            'One server is not enough for ever. **Replication** keeps copies on several servers. One, the leader, accepts the writes, and the others help with reading. A copy may be a little behind, so a user might not see their own new comment at once (**eventual consistency**).',
            '**Sharding** splits the data itself, for example by user id. Every server has only a part, so writing scales too. But joins across servers are hard, so relational databases shard only when nothing else helps.',
            'The **CAP theorem**: if the network between the servers fails, you must choose. Either you refuse some requests (**consistency**), or you answer with data that may be old (**availability**). A bank chooses the first, and a social feed the second.',
            'The example shows why simple sharding is painful when you add a server, and how **rendezvous hashing** moves far fewer keys. You will go deeper in the path on backend system engineering.',
        ], '''
        import hashlib

        def number(text):
            return int(hashlib.sha256(text.encode()).hexdigest(), 16)

        def simple(key, servers):
            return servers[number(key) % len(servers)]

        def rendezvous(key, servers):
            return max(servers, key=lambda server: number(server + key))

        keys = [f"user{n}" for n in range(1000)]
        before, after = ["A", "B", "C"], ["A", "B", "C", "D"]
        for choose in (simple, rendezvous):
            moved = sum(choose(key, before) != choose(key, after) for key in keys)
            print(f"{choose.__name__:<10} moves about {round(moved / len(keys), 1):.0%} of the keys")
        '''),
        page('Common mistakes', [
            '**Lists in a text column**, such as `"docs,python"`. You cannot search them properly, and the database cannot check them. Use a table of their own.',
            '**Choosing a database because it is fashionable.** Start with the questions you want to ask, and the guarantees you need.',
            '**Believing that "no schema" means no planning.** The structure then exists only in your code, and you will meet old documents in five different shapes.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE posts (title TEXT, tags TEXT)")
        db.execute("INSERT INTO posts VALUES ('A', 'java,sql'), ('B', 'javascript'), ('C', 'sql,java')")
        print("looking for java:", db.execute("SELECT title FROM posts WHERE tags LIKE '%java%'").fetchall(), "<- B is wrong")

        db.execute("CREATE TABLE post_tags (title TEXT, tag TEXT)")
        for title, tags in db.execute("SELECT * FROM posts").fetchall():
            db.executemany("INSERT INTO post_tags VALUES (?, ?)", [(title, tag) for tag in tags.split(",")])
        print("looking for java:", db.execute("SELECT title FROM post_tags WHERE tag = 'java' ORDER BY title").fetchall())

        old_and_new = [{"name": "Ada Byron"}, {"first": "Lin", "last": "Chen"}]
        print([document.get("name", "???") for document in old_and_new])
        '''),
    ], [
        video('Decomplexify', 'GFQaEYEc8_8', 'Learn database normalization, 1NF to 5NF'),
        video('Fireship', 'W2Z7fbCLSTw', '7 database paradigms'),
        docs('library/sqlite3.html', 'sqlite3'),
        ('article', 'MongoDB: NoSQL databases explained', 'https://www.mongodb.com/resources/basics/databases/nosql-explained'),
        ('article', 'PostgreSQL: official tutorial', 'https://www.postgresql.org/docs/current/tutorial.html'),
    ], search='database schema design normalization sql vs nosql'),

    'Project: A bookmark service over HTTP': extra([
        page('Plan before you code', [
            'Write down what the service promises before you start. This table is called a **contract**, and it answers most questions that come up later.',
            'Then build in small steps: the tables, the parser, one route, and then the next one. After each step, the program should run.',
        ], '''
        CONTRACT = [
            ("POST", "/bookmarks", "save a bookmark", "201, 400, 409"),
            ("GET", "/bookmarks?tag=", "list bookmarks", "200"),
            ("GET", "/bookmarks/ID", "show one", "200, 304, 404"),
            ("DELETE", "/bookmarks/ID", "remove one", "204, 404"),
        ]
        for method, path, meaning, statuses in CONTRACT:
            print(f"{method:<7}{path:<17}{meaning:<17}{statuses}")
        '''),
        page('Ideas for later', [
            '**Run it for real.** On your computer, connect your `handle` function to `http.server`, and open the service in your browser. This page prints the few lines you need.',
            'Other ideas: pages of results with keyset pagination, changing the tags with PATCH, a search for text, user accounts with sessions, and tests with `unittest`.',
            'When you put it on GitHub, explain in the README what each part does and why you chose it. That tells an employer more than the code alone.',
        ], """
        PROGRAM = '''
        from http.server import BaseHTTPRequestHandler, HTTPServer

        from service import handle                  # your project, saved as service.py

        class Server(BaseHTTPRequestHandler):
            def answer(self):
                size = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(size).decode("utf-8")
                head = [f"{self.command} {self.path} HTTP/1.1", *(f"{k}: {v}" for k, v in self.headers.items())]
                self.wfile.write(handle("\\\\r\\\\n".join(head) + "\\\\r\\\\n\\\\r\\\\n" + body).encode("utf-8"))

            do_GET = do_POST = do_DELETE = do_PUT = answer

        HTTPServer(("127.0.0.1", 8000), Server).serve_forever()
        '''
        print(PROGRAM)
        compile(PROGRAM, "run.py", "exec")
        """),
    ], [
        fcc('HXV3zeQKqGY', 'SQL tutorial, full database course for beginners'),
        video('Traversy Media', 'iYM2zFP3Zn0', 'HTTP crash course and exploration'),
        docs('library/http.server.html', 'http.server'),
        docs('library/sqlite3.html', 'sqlite3'),
        docs('library/json.html', 'json'),
        rp('python-http-server', 'How to launch an HTTP server in one line of Python code'),
    ], search='build http server from scratch python'),
}

CHAPTERS = [QUERIES, INTERNALS]
