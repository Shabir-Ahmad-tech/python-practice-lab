r"""Computer Science & Backend Foundations, part 4: web scraping.

Lessons use the real Beautiful Soup library on small invented websites, so they always work and
bother nobody. Each lesson says how to do the same with a real site."""

from dsl import blanks, chapter, choice, code, extra, lesson, page, step
from extras_professional import video
from resources import corey, docs, fcc, rp

SOUP = ('beautifulsoup4',)
SOUP_SQL = ('beautifulsoup4', 'sqlite3')
BS_DOCS = ('docs', 'Beautiful Soup documentation', 'https://www.crummy.com/software/BeautifulSoup/bs4/doc/')
SANDBOX = ('practice', 'Books to Scrape: a website made for practising', 'https://books.toscrape.com/')

BOOKS = '''
from urllib.parse import urljoin
from bs4 import BeautifulSoup

HTML = """
<html><body>
  <h1>Books</h1>
  <article class="book featured">
    <h2><a href="/books/dune">Dune</a></h2>
    <p class="price">£9.99</p><p class="stock">In stock</p>
  </article>
  <article class="book">
    <h2><a href="/books/emma">  Emma </a></h2>
    <p class="price">£1,250.00</p><p class="stock">Sold out</p>
  </article>
  <article class="book">
    <h2><a href="/books/ubik">Ubik</a></h2>
    <p class="stock">In stock</p>
  </article>
  <article class="advert"><h2><a href="https://ads.example">Buy now!</a></h2></article>
</body></html>
"""
'''

CRAWL_SITE = '''
from collections import deque
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup

ROBOTS = """
User-agent: *
Disallow: /admin/
Crawl-delay: 2
"""
SITE = {
    "https://tea.example/": '<a href="/green">Green</a> <a href="/black">Black</a> <a href="/admin/users">Admin</a>',
    "https://tea.example/green": '<a href="/">Home</a> <a href="/black#price">Black</a> <a href="/green/matcha">Matcha</a>',
    "https://tea.example/black": '<a href="https://other.example/">A friend</a> <a href="green">Green</a>',
    "https://tea.example/green/matcha": "<p>No links here</p>",
    "https://tea.example/admin/users": "<p>Secret</p>",
    "https://other.example/": "<p>Another website</p>",
}
'''

SHOP_SITE = '''
import re
import sqlite3
from collections import Counter
from bs4 import BeautifulSoup

def build(items, next_page=None):
    cards = "".join(f'<li class="item"><a href="/p/{key}">{name}</a><b class="price">{price}</b></li>' for key, name, price in items)
    link = f'<a rel="next" href="{next_page}">Next</a>' if next_page else ""
    return f"<ul>{cards}</ul>{link}"

WEB = {
    1: {"/shop": build([("mug", "Mug", "£8.00"), ("lamp", "Lamp", "£1,030.50")], "/shop?page=2"),
        "/shop?page=2": build([("tea", "Tea", "£5.25"), ("rug", "Rug", "ask us")])},
    2: {"/shop": build([("mug", "Mug", "£6.00"), ("lamp", "Lamp", "£1,030.50")], "/shop?page=2"),
        "/shop?page=2": build([("tea", "Tea", "£5.50"), ("pen", "Pen", "£2.00")])},
}

def fetch(day, path):
    """Stands in for the network: the same shop on two different days."""
    return WEB[day][path]
'''

SCRAPING = chapter(
    'Web scraping',
    'Read data out of web pages, follow links politely, and keep the results in a database.',
    [
        lesson(
            'Extracting data from HTML',
            ['Understand HTML as a tree', 'Find elements with CSS selectors', 'Deal with missing and messy values'],
            [
                '**Web scraping** means reading data out of pages that were made for people. Look for an official **API** or a download first: it is more reliable, and it is what the owner wants you to use.',
                'HTML is a **tree** of elements. `<a href="/dune" class="title">Dune</a>` has a name (`a`), **attributes** (`href`, `class`), and text. Elements contain other elements.',
                '**Beautiful Soup** turns HTML text into objects. `soup.select("article.book")` returns a list of all matches of a **CSS selector**, and `select_one` returns the first one, or `None`.',
                'You need only a few selectors: `p` (by name), `.price` (by class), `#main` (by id), `article h2` (an h2 anywhere inside an article), and `a[href]` (with an attribute).',
                'From an element, take the text with `.get_text(strip=True)` and an attribute with `element["href"]`. Links are often relative, so complete them with `urljoin(page_url, href)`.',
            ],
            BOOKS + '''
soup = BeautifulSoup(HTML, "html.parser")
print(soup.h1.get_text())
for card in soup.select("article.book"):
    link = card.select_one("h2 a")
    price = card.select_one(".price")
    print(link.get_text(strip=True), "|", urljoin("https://shop.example/list", link["href"]), "|",
          price.get_text() if price else "no price")
''',
            [
                blanks('Headlines from a news page', [
                    step('Select all links inside an `h3`, and print their text without spaces around it.',
                         ("lines[0] == \"['Rain in Oslo', 'New bridge opens']\"", 'The selector "h3 a" means: an a inside an h3.')),
                    step('Print the value of the attribute `datetime` of the first `time` element.',
                         ("lines[1] == '2026-05-01'", 'An attribute is read like a key of a dictionary: element["datetime"]')),
                ], '''
                from bs4 import BeautifulSoup

                html = """
                <div id="news">
                  <time datetime="2026-05-01">1 May</time>
                  <h3><a href="/1"> Rain in Oslo </a></h3>
                  <h3><a href="/2">New bridge opens</a></h3>
                  <a href="/about">About us</a>
                </div>
                """
                soup = BeautifulSoup(html, "html.parser")
                print([link.get_text(____=True) for link in soup.select("____")])
                print(soup.select_one("time")[____])
                ''', '''
                from bs4 import BeautifulSoup

                html = """
                <div id="news">
                  <time datetime="2026-05-01">1 May</time>
                  <h3><a href="/1"> Rain in Oslo </a></h3>
                  <h3><a href="/2">New bridge opens</a></h3>
                  <a href="/about">About us</a>
                </div>
                """
                soup = BeautifulSoup(html, "html.parser")
                print([link.get_text(strip=True) for link in soup.select("h3 a")])
                print(soup.select_one("time")["datetime"])
                '''),
                code('From cards to clean records', [
                    step('Write `parse_price(text)`, which turns `"£1,250.00"` into the number `1250.0`.',
                         ("call('parse_price', '£1,250.00') == 1250.0 and call('parse_price', ' £3.50 ') == 3.5", 'float(text.strip().lstrip("£").replace(",", ""))')),
                    step('Write `parse_books(html, base)`. It returns a dictionary for each `article.book`, with `title` and the complete `url`. Adverts are not included.',
                         ("[(b['title'], b['url']) for b in call('parse_books', var('HTML'), 'https://x.example/a/')] == [('Dune', 'https://x.example/books/dune'), ('Emma', 'https://x.example/books/emma'), ('Ubik', 'https://x.example/books/ubik')]", 'link = card.select_one("h2 a"), and then urljoin(base, link["href"])')),
                    step('Add `price`, which is `None` if the card has no price, and `in_stock`, which is `True` or `False`.',
                         ("[(b['price'], b['in_stock']) for b in call('parse_books', var('HTML'), 'https://x.example/')] == [(9.99, True), (1250.0, False), (None, True)]", 'price = card.select_one(".price"), and then parse_price(price.get_text()) if price else None')),
                    step('Run the starter.',
                         ("lines == ['Dune 9.99 True', 'Emma 1250.0 False', 'Ubik None True']", 'Keep the loop at the end as it is.')),
                ], BOOKS + '''
# Write parse_price and parse_books here


for book in parse_books(HTML, "https://shop.example/"):
    print(book["title"], book["price"], book["in_stock"])
''', BOOKS + '''
def parse_price(text):
    return float(text.strip().lstrip("£").replace(",", ""))

def parse_books(html, base):
    books = []
    for card in BeautifulSoup(html, "html.parser").select("article.book"):
        link = card.select_one("h2 a")
        price = card.select_one(".price")
        books.append({
            "title": link.get_text(strip=True),
            "url": urljoin(base, link["href"]),
            "price": parse_price(price.get_text()) if price else None,
            "in_stock": card.select_one(".stock").get_text(strip=True) == "In stock",
        })
    return books


for book in parse_books(HTML, "https://shop.example/"):
    print(book["title"], book["price"], book["in_stock"])
'''),
                choice('In the browser you can see the prices, but they are missing from the HTML that your program downloads. What is the most likely reason?', 'JavaScript loads them after the page has opened',
                       ['The prices are encrypted', 'Beautiful Soup cannot read numbers', 'Your computer is too slow'], 'Open the network tab of the developer tools. You will often find the JSON request that the page itself makes.'),
                choice('What does select_one(".price") return if nothing matches?', 'None',
                       ['An empty list', 'An empty text', 'It raises an error'], 'The error comes one step later, when you call .get_text() on None. So check first.'),
            ], minutes=24, packages=SOUP),
        lesson(
            'Crawling politely',
            ['Follow links without going in circles', 'Respect robots.txt and wait between requests', 'React properly to errors'],
            [
                'A **crawler** downloads a page, finds links, and continues with those. It needs a **queue** of pages to visit and a **set** of pages it has already seen. Without the set, two pages that link to each other keep it busy for ever.',
                'A program can send hundreds of requests per second, and a small website may break down under them. So be polite: send **one request at a time**, **wait** between them (a second or more), and keep copies, so that you never load a page twice.',
                '`/robots.txt` says which parts a site does not want robots to visit. Python can read it with `urllib.robotparser`. It is a request and not a lock, but a good crawler respects it.',
                'Say who you are in the `User-Agent` header, for example with a name and a web page for contact. And listen to the answers: **429 Too Many Requests** and **503** mean "slow down", and the header `Retry-After` says for how long.',
                'Being able to download something does not mean that you may use it. Read the terms of the site, do not collect personal data without a legal reason, do not get around logins or blocks, and do not republish the work of others. The rules differ between countries, so ask if it matters.',
            ],
            CRAWL_SITE + '''
robots = RobotFileParser()
robots.parse(ROBOTS.splitlines())
print("home: ", robots.can_fetch("learn-bot", "https://tea.example/"))
print("admin:", robots.can_fetch("learn-bot", "https://tea.example/admin/users"))
print("wait: ", robots.crawl_delay("learn-bot"), "seconds between requests")

page = "https://tea.example/green"
for link in BeautifulSoup(SITE[page], "html.parser").select("a[href]"):
    url, fragment = urldefrag(urljoin(page, link["href"]))
    print(f"{link['href']:<14} -> {url}")
''',
            [
                code('A crawler that knows its limits', [
                    step('Write `links(url)`, which returns the complete URLs of all links on a page, without the part after `#`.',
                         ("call('links', 'https://tea.example/green') == ['https://tea.example/', 'https://tea.example/black', 'https://tea.example/green/matcha']", 'urldefrag(urljoin(url, a["href"]))[0] for each a[href]')),
                    step('Write `crawl(start)`. Use a `deque` as the queue, and return the visited URLs in order. Visit every page only once.',
                         ("len(call('crawl', 'https://tea.example/')) == len(set(call('crawl', 'https://tea.example/')))", 'Put a URL into the set seen at the moment when you add it to the queue.'),
                         ("calls('popleft')", 'url = queue.popleft()')),
                    step('Stay on the website where you started.',
                         ("not any('other.example' in u for u in call('crawl', 'https://tea.example/'))", 'Compare urlsplit(link).netloc with urlsplit(start).netloc.')),
                    step('Skip pages that `allowed(url)` forbids. Then run the starter.',
                         ("lines == ['/', '/green', '/black', '/green/matcha']", 'if link not in seen and same host and allowed(link): ...')),
                ], CRAWL_SITE + '''
robots = RobotFileParser()
robots.parse(ROBOTS.splitlines())

def allowed(url):
    return robots.can_fetch("learn-bot", url)

# Write links(url) and crawl(start) here


for url in crawl("https://tea.example/"):
    print(urlsplit(url).path)
''', CRAWL_SITE + '''
robots = RobotFileParser()
robots.parse(ROBOTS.splitlines())

def allowed(url):
    return robots.can_fetch("learn-bot", url)

def links(url):
    soup = BeautifulSoup(SITE[url], "html.parser")
    return [urldefrag(urljoin(url, link["href"]))[0] for link in soup.select("a[href]")]

def crawl(start):
    host = urlsplit(start).netloc
    queue, seen, visited = deque([start]), {start}, []
    while queue:
        url = queue.popleft()
        visited.append(url)
        for link in links(url):
            if link not in seen and urlsplit(link).netloc == host and allowed(link):
                seen.add(link)
                queue.append(link)
    return visited


for url in crawl("https://tea.example/"):
    print(urlsplit(url).path)
'''),
                code('Listen to the server', [
                    step('Write `get(url, request, sleep, tries=4)`. `request(url)` returns `(status, headers, body)`. For the status 200, return the body. For 404, return `None`.',
                         ("call('get', 'u', lambda u: (200, {}, 'hi'), None) == 'hi' and call('get', 'u', lambda u: (404, {}, ''), None) is None", 'status, headers, body = request(url)')),
                    step('For 429 and 503, wait and try again. Wait as long as `Retry-After` says. Without this header, wait 1, 2, 4, … seconds.',
                         ("(lambda answers, waits: (call('get', 'u', lambda u: next(answers), waits.append), waits))(iter([(503, {}, ''), (429, {'Retry-After': '30'}, ''), (503, {}, ''), (200, {}, 'ok')]), []) == ('ok', [1, 30, 4])", 'sleep(int(headers.get("Retry-After", 2 ** attempt))), with attempt counting from 0')),
                    step('After `tries` attempts, raise `RuntimeError("gave up: URL")`, without another wait. Any other status raises `RuntimeError("status 500: URL")` at once.',
                         ("lines[-2:] == ['gave up: /busy', 'status 500: /broken']", 'Check attempt == tries - 1 before you sleep.'),
                         ("lines == ['waiting 5', 'fine', 'None', 'waiting 1', 'waiting 2', 'waiting 4', 'gave up: /busy', 'status 500: /broken']", 'Compare your output with the expected output line by line.')),
                ], '''
                answers = {
                    "/ok": [(429, {"Retry-After": "5"}, ""), (200, {}, "fine")],
                    "/gone": [(404, {}, "")],
                    "/busy": [(503, {}, "")] * 4,
                    "/broken": [(500, {}, "")],
                }

                def request(url):
                    return answers[url].pop(0)

                def sleep(seconds):
                    print("waiting", seconds)

                # Write get(url, request, sleep, tries=4) here


                for url in ("/ok", "/gone", "/busy", "/broken"):
                    try:
                        print(get(url, request, sleep))
                    except RuntimeError as error:
                        print(error)
                ''', '''
                answers = {
                    "/ok": [(429, {"Retry-After": "5"}, ""), (200, {}, "fine")],
                    "/gone": [(404, {}, "")],
                    "/busy": [(503, {}, "")] * 4,
                    "/broken": [(500, {}, "")],
                }

                def request(url):
                    return answers[url].pop(0)

                def sleep(seconds):
                    print("waiting", seconds)

                def get(url, request, sleep, tries=4):
                    for attempt in range(tries):
                        status, headers, body = request(url)
                        if status == 200:
                            return body
                        if status == 404:
                            return None
                        if status not in (429, 503):
                            raise RuntimeError(f"status {status}: {url}")
                        if attempt < tries - 1:
                            sleep(int(headers.get("Retry-After", 2 ** attempt)))
                    raise RuntimeError(f"gave up: {url}")


                for url in ("/ok", "/gone", "/busy", "/broken"):
                    try:
                        print(get(url, request, sleep))
                    except RuntimeError as error:
                        print(error)
                '''),
                choice('A site blocks your scraper after a few pages. What should you do?', 'Stop, and look for an API or ask for permission',
                       ['Change your IP address for each request', 'Pretend to be a browser', 'Send the requests faster, before the block works'], 'A block is a clear answer. Getting around it can be against the law, and against the terms of the site.'),
                choice('Why does a crawler need the set of pages it has already seen?', 'Pages link to each other, so it would never finish',
                       ['Sets keep the pages in order', 'To count the links', 'The server demands it'], 'Almost every page links back to the home page.'),
            ], minutes=26, packages=SOUP),
        lesson(
            'From pages to a database',
            ['Build a scraper that can run every day', 'Notice what has changed', 'Survive bad data'],
            [
                'A scraper is rarely run only once. Tomorrow you want to know: what is new, and what has changed? That is a job for a database.',
                'Split the work into three steps that you can test separately: **fetch** (URL to HTML), **parse** (HTML to records), and **store** (records to the database). When the site changes its design, only `parse` has to change.',
                'Make it **idempotent**: running it twice on the same day must not create duplicates. A natural key, such as the URL, and an upsert take care of that.',
                'Expect bad data. One broken card must not stop the other 10,000. Skip it, **count** it, and look at the number. If half of the cards suddenly fail, the website has probably changed.',
                'Save the raw HTML as well if you can. If you find a mistake in your parser later, you can repeat the work without downloading anything again.',
            ],
            SHOP_SITE + '''
def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    records = [(item.a["href"], item.a.get_text(), item.select_one(".price").get_text()) for item in soup.select(".item")]
    next_link = soup.select_one("a[rel=next]")
    return records, next_link["href"] if next_link else None

path = "/shop"
while path:
    records, next_path = parse(fetch(1, path))
    print(path, records)
    path = next_path
''',
            [
                code('A price watcher', [
                    step('Create the tables `products` (`url` as the primary key, `name`, `cents`) and `history` (`url`, `day`, `cents`, with `url` and `day` together as the primary key).',
                         ("[[r[1] for r in var('db').execute(f'PRAGMA table_info({t})')] for t in ('products', 'history')] == [['url', 'name', 'cents'], ['url', 'day', 'cents']]", 'PRIMARY KEY (url, day) at the end of the second table')),
                    step('Write `to_cents(text)`, which turns `"£1,030.50"` into `103050`. Text without a price raises `ValueError`.',
                         ("call('to_cents', '£1,030.50') == 103050 and call('to_cents', '£0.07') == 7 and call('to_cents', '£19.99') == 1999", 're.fullmatch(r"£([\\d,]+)\\.(\\d\\d)", text), and then int(pounds.replace(",", "")) * 100 + int(pence)'),
                         ("has(r'raise\\s+ValueError')", 'if match is None: raise ValueError(f"no price in {text!r}")')),
                    step('Write `save(url, name, cents, day)`. In one transaction, update `products` and write the price of the day into `history`. Return `"new"`, `"changed"`, or `"same"`.',
                         ("[call('save', '/check', 'C', c, d) for c, d in ((5, 90), (5, 91), (6, 92))] == ['new', 'same', 'changed']", 'First SELECT the old cents. Then use an INSERT … ON CONFLICT (url) DO UPDATE.'),
                         ("(call('save', '/twice', 'T', 5, 90), call('save', '/twice', 'T', 5, 90), var('db').execute(\"SELECT COUNT(*) FROM history WHERE url = '/twice'\").fetchone()[0])[1:] == ('same', 1)", 'INSERT OR REPLACE INTO history keeps a single row for each day.')),
                    step('Write `scrape(day)`. Go through all pages with `fetch` and `parse`, save each item, and return a `Counter` of the results. Count an item without a valid price as `"skipped"`.',
                         ("lines[:2] == [\"day 1 {'new': 3, 'skipped': 1}\", \"day 2 {'changed': 2, 'new': 1, 'same': 1}\"]", 'try: results[save(...)] += 1, and except ValueError: results["skipped"] += 1')),
                    step('Write `drops()`, which returns the rows `(name, before, after)` of all products whose price on day 2 is lower than on day 1.',
                         ("lines[2] == \"[('Mug', 800, 600)]\"", 'Join history with itself: FROM history a JOIN history b ON a.url = b.url AND a.day = 1 AND b.day = 2, and then products for the name.')),
                ], SHOP_SITE + '''
def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    records = [(item.a["href"], item.a.get_text(), item.select_one(".price").get_text()) for item in soup.select(".item")]
    next_link = soup.select_one("a[rel=next]")
    return records, next_link["href"] if next_link else None

db = sqlite3.connect(":memory:")

# Create the tables, and write to_cents, save, scrape, and drops here


for day in (1, 2):
    print("day", day, dict(sorted(scrape(day).items())))
print(drops())
''', SHOP_SITE + '''
def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    records = [(item.a["href"], item.a.get_text(), item.select_one(".price").get_text()) for item in soup.select(".item")]
    next_link = soup.select_one("a[rel=next]")
    return records, next_link["href"] if next_link else None

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE products (url TEXT PRIMARY KEY, name TEXT NOT NULL, cents INTEGER NOT NULL);
    CREATE TABLE history (url TEXT NOT NULL, day INTEGER NOT NULL, cents INTEGER NOT NULL, PRIMARY KEY (url, day));
""")

def to_cents(text):
    match = re.fullmatch(r"£([\\d,]+)\\.(\\d\\d)", text.strip())
    if match is None:
        raise ValueError(f"no price in {text!r}")
    pounds, pence = match.groups()
    return int(pounds.replace(",", "")) * 100 + int(pence)

def save(url, name, cents, day):
    old = db.execute("SELECT cents FROM products WHERE url = ?", (url,)).fetchone()
    with db:
        db.execute("""
            INSERT INTO products VALUES (?, ?, ?)
            ON CONFLICT (url) DO UPDATE SET name = excluded.name, cents = excluded.cents
        """, (url, name, cents))
        db.execute("INSERT OR REPLACE INTO history VALUES (?, ?, ?)", (url, day, cents))
    if old is None:
        return "new"
    return "same" if old[0] == cents else "changed"

def scrape(day):
    results, path = Counter(), "/shop"
    while path:
        records, path = parse(fetch(day, path))
        for url, name, price in records:
            try:
                results[save(url, name, to_cents(price), day)] += 1
            except ValueError:
                results["skipped"] += 1
    return results

def drops():
    return db.execute("""
        SELECT name, a.cents, b.cents
        FROM history a
        JOIN history b ON b.url = a.url AND a.day = 1 AND b.day = 2
        JOIN products ON products.url = a.url
        WHERE b.cents < a.cents ORDER BY name
    """).fetchall()


for day in (1, 2):
    print("day", day, dict(sorted(scrape(day).items())))
print(drops())
''', hint='Work from the inside out: to_cents, then save, then scrape. Test each one with a print before you go on.'),
                choice('Your scraper normally skips 1% of the items. Today it skipped 60%. What is the most likely reason?', 'The website has changed its HTML',
                       ['60% of the products were removed', 'The database is full', 'Python was updated'], 'That is why you count the skipped items and raise an alarm when the share jumps.'),
                choice('Why are fetch, parse, and store separate functions?', 'You can test and change each one without the others',
                       ['Python runs short functions faster', 'SQLite requires it', 'So that they can run in any order'], 'Parsing can be tested with a saved page, without a network or a database.'),
            ], minutes=32, packages=SOUP_SQL),
    ],
    [
        ('What should you look for before you scrape a website?', 'An official API or download', ['A faster computer', 'The password of the owner', 'A way around the login'], 'It is more reliable, and you know that you are allowed to use it.'),
        ('Which CSS selector finds <p class="price">?', '.price', ['#price', 'price', '<price>'], 'A dot means a class, and # means an id.'),
        ('What does this code print?', 'https://a.example/c', ['https://a.example/b/c', '/c', 'https://a.example//c'], 'A path that starts with / begins at the root of the site.', 'from urllib.parse import urljoin\nprint(urljoin("https://a.example/b/", "/c"))'),
        ('What does select() return?', 'A list of all matches', ['The first match', 'The number of matches', 'Text'], 'select_one returns only the first one, or None.'),
        ('What is robots.txt?', 'A file that says which parts robots should not visit', ['A list of all pages', 'A program that blocks robots', 'A log of all visitors'], 'Good crawlers read it before anything else.'),
        ('What does this code print?', 'False', ['True', 'None', '/private'], 'The path /private/ is forbidden for all robots.', 'from urllib.robotparser import RobotFileParser\nr = RobotFileParser()\nr.parse(["User-agent: *", "Disallow: /private/"])\nprint(r.can_fetch("bot", "https://a.example/private/x"))'),
        ('A server answers with 429. What does that mean?', 'You are sending too many requests', ['The page does not exist', 'You are not signed in', 'Everything is fine'], 'Wait, and respect the header Retry-After.'),
        ('What keeps a crawler from going in circles?', 'A set of the URLs it has already seen', ['A faster queue', 'A longer pause', 'A larger database'], 'Add a URL to the set when you put it into the queue.'),
        ('Why should a scraper be idempotent?', 'Running it twice must not create duplicates', ['So that it runs faster', 'So that it needs no database', 'So that it can be run only once'], 'Use a natural key, such as the URL, and an upsert.'),
        ('Why save the raw HTML?', 'You can parse it again without another download', ['It takes less space than the data', 'The law requires it', 'It makes parsing faster'], 'Parsers have bugs, and pages change.'),
    ],
    [
        ('Parse and select', 'from bs4 import BeautifulSoup\nsoup = BeautifulSoup("<p class=\'x\'>Hi <b>you</b></p>", "html.parser")\nprint(soup.select_one("p.x b").get_text())', 'select gives a list, and select_one the first match or None.'),
        ('Complete a link', 'from urllib.parse import urljoin\nprint(urljoin("https://a.example/list/", "item?id=3"))', 'Use the URL of the page as the base.'),
        ('Crawl loop', 'from collections import deque\nLINKS = {"a": ["b", "a"], "b": ["a"]}\nqueue, seen = deque(["a"]), {"a"}\nwhile queue:\n    page = queue.popleft()\n    print(page)\n    for link in LINKS[page]:\n        if link not in seen:\n            seen.add(link)\n            queue.append(link)', 'A queue and a set.'),
        ('For real websites', 'PROGRAM = """import requests, time\nr = requests.get(url, headers={"User-Agent": "my-bot (contact page)"}, timeout=10)\nr.raise_for_status()\ntime.sleep(1)"""\nprint(PROGRAM)', 'One at a time, with a pause, a name, and a timeout.'),
    ],
)

EXTRAS = {
    'Extracting data from HTML': extra([
        page('Worked example: a table', [
            'Tables are the easiest case. The header row gives the keys, and each of the other rows becomes a dictionary.',
            '`zip(headers, cells)` pairs each cell with its column, so the code works for any table of this kind.',
        ], '''
        from bs4 import BeautifulSoup

        html = """
        <table id="cities">
          <tr><th>City</th><th>Country</th><th>People</th></tr>
          <tr><td>Oslo</td><td>Norway</td><td>717,710</td></tr>
          <tr><td>Rome</td><td><a href="/it">Italy</a></td><td>2,754,719</td></tr>
        </table>
        """
        rows = BeautifulSoup(html, "html.parser").select("#cities tr")
        headers = [cell.get_text(strip=True).lower() for cell in rows[0].select("th")]
        records = []
        for row in rows[1:]:
            cells = [cell.get_text(strip=True) for cell in row.select("td")]
            record = dict(zip(headers, cells))
            record["people"] = int(record["people"].replace(",", ""))
            records.append(record)
        for record in records:
            print(record)
        ''', packages=SOUP),
        page('Going deeper: data hidden in the page', [
            'Many pages contain the same data a second time, as clean JSON, for search engines (`application/ld+json`) or for their own JavaScript. If you find it, use it: it is far more stable than the design.',
            'What does a parser actually do? Python has a simple one built in. `HTMLParser` calls your methods for each tag and text. Beautiful Soup uses it, and builds the tree for you.',
            'If the data appears only after JavaScript has run, look for the request in the **network** tab of your browser’s developer tools. Only if there is none do you need a real browser that you control from Python, such as Playwright or Selenium.',
        ], '''
        import json
        from html.parser import HTMLParser
        from bs4 import BeautifulSoup

        html = """
        <h1 class="x9-title">Super <i>Mug</i></h1>
        <script type="application/ld+json">
          {"@type": "Product", "name": "Mug", "offers": {"price": "8.00", "priceCurrency": "GBP"}}
        </script>
        """
        data = json.loads(BeautifulSoup(html, "html.parser").select_one('script[type="application/ld+json"]').string)
        print(data["name"], data["offers"]["price"], data["offers"]["priceCurrency"])

        class Outline(HTMLParser):
            depth = 0
            def handle_starttag(self, tag, attrs):
                print("  " * self.depth + f"<{tag}>", dict(attrs))
                self.depth += 1
            def handle_endtag(self, tag):
                self.depth -= 1
            def handle_data(self, text):
                if text.strip():
                    print("  " * self.depth + repr(text.strip()))

        Outline().feed('<h1 class="x9-title">Super <i>Mug</i></h1>')
        ''', packages=SOUP),
        page('Common mistakes', [
            '**Using regular expressions on HTML.** A new attribute or a line break is enough to break them. Use a parser.',
            '**Very long selectors copied from the browser**, such as `body > div:nth-child(3) > div > span`. Any small change breaks them. Choose a class or an id that has a meaning.',
            '**Forgetting that something may be missing.** `select_one` then returns `None`, and the next call fails.',
        ], '''
        import re
        from bs4 import BeautifulSoup

        old = '<b class="price">8.00</b>'
        new = '<b id="p1" class="price big">8.00</b>'
        for html in (old, new):
            found = re.search(r'<b class="price">(.*?)</b>', html)
            soup = BeautifulSoup(html, "html.parser").select_one(".price")
            print("regex:", found and found.group(1), "| parser:", soup.get_text())

        try:
            BeautifulSoup(old, "html.parser").select_one(".discount").get_text()
        except AttributeError as error:
            print(error)
        ''', packages=SOUP),
    ], [
        corey('ng2o98k983k', 'Web scraping with Beautiful Soup and Requests'),
        fcc('XVv6mJpFOb0', 'Web scraping with Python, Beautiful Soup crash course'),
        BS_DOCS,
        docs('library/html.parser.html', 'html.parser'),
        rp('beautiful-soup-web-scraper-python', 'Beautiful Soup: build a web scraper with Python'),
        ('article', 'MDN: basic HTML syntax', 'https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Basic_HTML_syntax'),
        SANDBOX,
    ], search='beautiful soup python tutorial css selectors'),

    'Crawling politely': extra([
        page('Worked example: a fetcher with manners', [
            'This class brings the rules together: it keeps copies of pages, and waits long enough between two requests. The clock is a parameter, so we can watch it without waiting.',
            'The copy of the first page is returned at once, without a request and without a pause.',
        ], '''
        class Clock:
            now = 0.0
            def time(self):
                return self.now
            def sleep(self, seconds):
                self.now += seconds

        class PoliteFetcher:
            def __init__(self, request, clock, delay=2):
                self.request, self.clock, self.delay = request, clock, delay
                self.copies, self.last = {}, None

            def get(self, url):
                if url in self.copies:
                    return self.copies[url]
                if self.last is not None:
                    self.clock.sleep(max(0, self.last + self.delay - self.clock.time()))
                self.last = self.clock.time()
                self.copies[url] = self.request(url)
                return self.copies[url]

        def request(url):
            print(f"  request at {clock.time():.1f} s")
            return "page " + url

        clock = Clock()
        fetcher = PoliteFetcher(request, clock)
        for url in ("/a", "/b", "/a", "/c"):
            print(fetcher.get(url))
            clock.sleep(0.5)                # the time that our own work takes
        '''),
        page('Going deeper: crawling on a larger scale', [
            'URLs that look different may be the same page: `/a?x=1&y=2` and `/a?y=2&x=1`, or with `utm_source` from an advert. **Normalize** them before you compare.',
            'Some sites have endless pages, such as a calendar with a link to the next month. Limit the **depth** and the number of pages.',
            'Large crawlers use several workers, but only **one for each website** at a time. They keep the queue in a database, so that they can continue after a crash. The framework **Scrapy** does all of this for you.',
        ], '''
        from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

        IGNORED = {"utm_source", "utm_medium", "session"}

        def normalize(url):
            parts = urlsplit(url)
            query = sorted((k, v) for k, v in parse_qsl(parts.query) if k not in IGNORED)
            path = parts.path.rstrip("/") or "/"
            return urlunsplit((parts.scheme, parts.netloc.lower(), path, urlencode(query), ""))

        urls = ["https://Shop.example/tea/?b=2&a=1", "https://shop.example/tea?a=1&b=2#top",
                "https://shop.example/tea?a=1&b=2&utm_source=mail"]
        print({normalize(url) for url in urls})

        def crawl(start, links, max_depth):
            queue, seen = [(start, 0)], {start}
            for page, depth in queue:
                if depth < max_depth:
                    for link in links(page):
                        if link not in seen:
                            seen.add(link)
                            queue.append((link, depth + 1))
            return sorted(seen)

        print(crawl(1, lambda month: [month + 1], max_depth=4), "<- an endless calendar, stopped")
        '''),
        page('Common mistakes', [
            '**No timeout.** `requests.get(url)` can wait for ever. Always write `timeout=10`.',
            '**Trying again without end.** If a server is down, stop after a few attempts.',
            '**Downloading while you develop.** Save one page in a file, and work on your parser with that.',
            '**Ignoring the encoding.** If you see `cafÃ©`, the bytes were decoded with the wrong encoding.',
        ], '''
        from pathlib import Path

        downloads = 0

        def download(url):
            global downloads
            downloads += 1
            return "<h1>Café</h1>".encode("utf-8")

        def cached(url):
            path = Path(url.strip("/").replace("/", "_") + ".html")
            if not path.exists():
                path.write_bytes(download(url))
            return path.read_bytes()

        Path("menu.html").unlink(missing_ok=True)
        for _ in range(20):                       # 20 test runs of your parser
            html = cached("/menu")
        print("downloads:", downloads)
        print("wrong:", html.decode("latin-1"))
        print("right:", html.decode("utf-8"))
        '''),
    ], [
        video('Tech With Tim', 'gRLHr664tXA', 'Beautiful Soup 4 tutorial, web scraping with Python'),
        docs('library/urllib.robotparser.html', 'urllib.robotparser'),
        ('docs', 'Scrapy tutorial', 'https://docs.scrapy.org/en/latest/intro/tutorial.html'),
        ('article', 'Google: introduction to robots.txt', 'https://developers.google.com/search/docs/crawling-indexing/robots/intro'),
        ('article', 'RFC 9309: the robots exclusion protocol', 'https://www.rfc-editor.org/rfc/rfc9309.html'),
        ('practice', 'Quotes to Scrape: a website with many pages, made for practising', 'https://quotes.toscrape.com/'),
    ], search='python web crawler robots.txt rate limit'),

    'From pages to a database': extra([
        page('Worked example: check before you save', [
            'Check each record against simple rules, and collect the reasons for the failures. A short report at the end tells you at once whether the run was healthy.',
            'The limit of 20% is a choice. Above it, we do not trust the run at all.',
        ], '''
        from collections import Counter

        def problems(record):
            if not record.get("name"):
                yield "name is missing"
            if not isinstance(record.get("cents"), int):
                yield "price is not a number"
            elif not 0 < record["cents"] < 1_000_000:
                yield "price is not plausible"

        def check(records):
            good, reasons = [], Counter()
            for record in records:
                found = list(problems(record))
                reasons.update(found)
                if not found:
                    good.append(record)
            share = 1 - len(good) / len(records)
            print(f"{len(good)} good, {share:.0%} bad", dict(reasons))
            return good if share <= 0.2 else None

        normal = [{"name": f"item {n}", "cents": 100 + n} for n in range(9)] + [{"name": "", "cents": 5}]
        redesigned = [{"name": f"item {n}", "cents": None} for n in range(10)]
        for records in (normal, redesigned):
            print("save" if check(records) else "STOP: did the website change?")
        '''),
        page('Going deeper: run it every day', [
            'On Linux, **cron** starts programs at fixed times. The line `30 6 * * * /usr/bin/python3 /home/ada/watch.py` runs every day at 6:30. The five fields are minute, hour, day of the month, month, and day of the week.',
            'A program that runs alone must tell you when something goes wrong: write a log, return an exit code other than 0, and send yourself a message.',
            'A long run may be interrupted. If you save your progress after every page, the next run can continue where this one stopped. That is called a **checkpoint**.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE progress (page INTEGER PRIMARY KEY)")

        def run(pages, crash_at=None):
            done = {row[0] for row in db.execute("SELECT page FROM progress")}
            for page in pages:
                if page in done:
                    continue
                if page == crash_at:
                    raise ConnectionError(f"lost the network at page {page}")
                with db:                                  # the data and the progress together
                    print("scraped page", page)
                    db.execute("INSERT INTO progress VALUES (?)", (page,))

        try:
            run(range(1, 6), crash_at=3)
        except ConnectionError as error:
            print(error)
        run(range(1, 6))

        def cron_matches(field, value):
            if field.startswith("*/"):
                return value % int(field[2:]) == 0
            return field == "*" or value in {int(part) for part in field.split(",")}

        print([minute for minute in range(60) if cron_matches("*/15", minute)])
        ''', packages=('sqlite3',)),
        page('Common mistakes', [
            '**Saving the price as text.** Then you cannot sort or calculate. Clean the data before it goes into the database.',
            '**Deleting everything and starting again.** If the run fails in the middle, you have nothing left. Update the rows instead.',
            '**Forgetting products that disappear.** Save the day on which you last saw each item. Then you can find the ones that are gone.',
        ], '''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE t (name TEXT, price TEXT, cents INTEGER, last_seen INTEGER)")
        db.executemany("INSERT INTO t VALUES (?, ?, ?, ?)",
                       [("mug", "£8.00", 800, 2), ("lamp", "£30.00", 3000, 2), ("rug", "£100.00", 10000, 1)])

        print("sorted as text:   ", [r[0] for r in db.execute("SELECT name FROM t ORDER BY price")])
        print("sorted as numbers:", [r[0] for r in db.execute("SELECT name FROM t ORDER BY cents")])
        print("gone since day 2: ", [r[0] for r in db.execute("SELECT name FROM t WHERE last_seen < 2")])
        ''', packages=('sqlite3',)),
    ], [
        video('Alex The Analyst', '8dTpNajxaH0', 'Scraping data from a real website'),
        corey('ng2o98k983k', 'Web scraping with Beautiful Soup and Requests'),
        BS_DOCS,
        docs('library/sqlite3.html', 'sqlite3'),
        rp('python-web-scraping-practical-introduction', 'A practical introduction to web scraping in Python'),
        SANDBOX,
    ], search='python web scraper save to sqlite database'),
}

CHAPTERS = [SCRAPING]
