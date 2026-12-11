r"""Computer Science & Backend Foundations, part 2: HTTP and HTTPS.

The browser's Python cannot open connections of its own, so the lessons work on the real text of
HTTP messages. The cryptography is for understanding only, and the lessons say so."""

from dsl import chapter, choice, code, extra, lesson, page, step
from extras_professional import video
from resources import corey, docs, rp


def mdn(path, title):
    return ('article', f'MDN: {title}', f'https://developer.mozilla.org/en-US/docs/Web/{path}')


HTTP = chapter(
    'HTTP and HTTPS',
    'The language of the web: requests, responses, cookies, caching, and the encryption that protects them.',
    [
        lesson(
            'HTTP requests and responses',
            ['Read raw HTTP messages', 'Choose the right method and status code', 'Build a small router'],
            [
                'Every time you open a page, your browser sends a **request** and the server sends back a **response**. In HTTP/1.1, both are plain text, so you can read them yourself.',
                'A request starts with a line such as `GET /books?page=2 HTTP/1.1`: the **method**, the **path**, and the version. **Headers** follow, one per line, such as `Host: shop.example`. Then comes an empty line, and then the **body**, if there is one. Lines end with `\\r\\n`.',
                'The method says what you want. **GET** reads, **POST** creates or starts something, **PUT** replaces, **PATCH** changes a part, and **DELETE** removes. GET is **safe**: it must not change anything. GET, PUT, and DELETE are **idempotent**: doing them twice has the same effect as doing them once. POST is neither.',
                'The response starts with a **status code**. 2xx means success (200 OK, 201 Created, 204 No Content). 3xx means look elsewhere (301, 302, 304). 4xx means that the *client* made a mistake (400, 401, 403, 404, 429). 5xx means that the *server* failed (500, 503).',
                'HTTP is **stateless**: the server does not remember earlier requests. Everything it needs has to be in the request.',
            ],
            '''
            from http import HTTPStatus

            raw = (
                "POST /books?draft=1 HTTP/1.1\\r\\n"
                "Host: shop.example\\r\\n"
                "Content-Type: application/json\\r\\n"
                "Content-Length: 17\\r\\n"
                "\\r\\n"
                '{"title": "Dune"}'
            )

            head, _, body = raw.partition("\\r\\n\\r\\n")
            request_line, *header_lines = head.split("\\r\\n")
            method, target, version = request_line.split(" ")
            print("method: ", method)
            print("target: ", target)
            print("headers:", len(header_lines))
            print("body:   ", body)

            for status in (200, 201, 404, 503):
                print(status, HTTPStatus(status).phrase)
            ''',
            [
                code('Parse a request', [
                    step('Write `parse_request(raw)`, which returns a dictionary with `method`, `path`, `query`, `headers`, and `body`. Start with `method` and `body`.',
                         ("(lambda r: (r['method'], r['body']))(call('parse_request', 'PUT /a HTTP/1.1\\r\\nHost: x\\r\\n\\r\\nhi\\r\\n\\r\\nthere')) == ('PUT', 'hi\\r\\n\\r\\nthere')", 'raw.partition("\\r\\n\\r\\n") splits only at the first empty line. The body may contain more of them.')),
                    step('`path` is the part before `?`, and `query` is a dictionary of the values after it, such as `{"page": "2"}`. Without a `?`, it is empty.',
                         ("(lambda r: (r['path'], r['query']))(call('parse_request', 'GET /a/b?page=2&q=red%20tea HTTP/1.1\\r\\n\\r\\n')) == ('/a/b', {'page': '2', 'q': 'red tea'})", 'path, _, query = target.partition("?"), then dict(parse_qsl(query)), which also decodes %20.'),
                         ("call('parse_request', 'GET / HTTP/1.1\\r\\n\\r\\n')['query'] == {}", 'dict(parse_qsl("")) is an empty dictionary.')),
                    step('Header names are not case-sensitive, so store them in lower case. A value may contain a colon.',
                         ("call('parse_request', 'GET / HTTP/1.1\\r\\nHOST: a.example:8000\\r\\nAccept: */*\\r\\n\\r\\n')['headers'] == {'host': 'a.example:8000', 'accept': '*/*'}", 'name, _, value = line.partition(":"), then headers[name.lower()] = value.strip()')),
                    step('A request line without exactly three parts raises `ValueError("bad request line")`.',
                         ("lines[-1] == 'bad request line'", 'parts = request_line.split(" "); if len(parts) != 3: raise ValueError(...)')),
                ], '''
                from urllib.parse import parse_qsl

                # Write parse_request(raw) here


                request = parse_request("GET /search?q=tea HTTP/1.1\\r\\nHost: shop.example\\r\\n\\r\\n")
                print(request["method"], request["path"], request["query"], request["headers"])
                try:
                    parse_request("hello\\r\\n\\r\\n")
                except ValueError as error:
                    print(error)
                ''', '''
                from urllib.parse import parse_qsl

                def parse_request(raw):
                    head, _, body = raw.partition("\\r\\n\\r\\n")
                    request_line, *header_lines = head.split("\\r\\n")
                    parts = request_line.split(" ")
                    if len(parts) != 3:
                        raise ValueError("bad request line")
                    method, target, _ = parts
                    path, _, query = target.partition("?")
                    headers = {}
                    for line in header_lines:
                        name, _, value = line.partition(":")
                        headers[name.lower()] = value.strip()
                    return {"method": method, "path": path, "query": dict(parse_qsl(query)),
                            "headers": headers, "body": body}


                request = parse_request("GET /search?q=tea HTTP/1.1\\r\\nHost: shop.example\\r\\n\\r\\n")
                print(request["method"], request["path"], request["query"], request["headers"])
                try:
                    parse_request("hello\\r\\n\\r\\n")
                except ValueError as error:
                    print(error)
                '''),
                code('Pick the right status code', [
                    step('Write `handle(method, path, body="")`, which returns a `(status, text)` pair. `GET /books/1` returns 200 and the title. A number that does not exist returns `(404, "not found")`.',
                         ("call('handle', 'GET', '/books/1') == (200, 'Dune') and call('handle', 'GET', '/books/99') == (404, 'not found')", 'parts = path.strip("/").split("/"), and the number is int(parts[1]).')),
                    step('`POST /books` with a title in the body saves the book under the next number and returns `(201, "/books/N")`. An empty body returns `(400, "title is missing")`.',
                         ("(lambda before: call('handle', 'POST', '/books', 'Test') == (201, f'/books/{before + 1}'))(max(var('books')))", 'number = max(books, default=0) + 1'),
                         ("call('handle', 'POST', '/books', '') == (400, 'title is missing')", 'Check the body before you save anything.')),
                    step('`DELETE /books/1` removes the book and returns `(204, "")`. Any other method on these two kinds of path returns `(405, "method not allowed")`, and any other path returns 404.',
                         ("call('handle', 'PATCH', '/books') == (405, 'method not allowed') and call('handle', 'PUT', '/books/2') == (405, 'method not allowed')", 'The path exists, but the method does not fit.'),
                         ("call('handle', 'GET', '/pens') == (404, 'not found') and call('handle', 'GET', '/books/abc') == (404, 'not found')", 'Check parts[1].isdigit() before int().')),
                    step('Run the starter.',
                         ("lines == [\"GET /books/2 -> (200, 'Emma')\", \"DELETE /books/2 -> (204, '')\", \"GET /books/2 -> (404, 'not found')\", \"POST /books -> (201, '/books/2')\"]", 'After deleting book 2, the next free number is 2 again.')),
                ], '''
                books = {1: "Dune", 2: "Emma"}

                # Write handle(method, path, body="") here


                for method, path, body in [("GET", "/books/2", ""), ("DELETE", "/books/2", ""),
                                           ("GET", "/books/2", ""), ("POST", "/books", "Ubik")]:
                    print(method, path, "->", handle(method, path, body))
                ''', '''
                books = {1: "Dune", 2: "Emma"}

                def handle(method, path, body=""):
                    parts = path.strip("/").split("/")
                    if parts == ["books"]:
                        if method != "POST":
                            return 405, "method not allowed"
                        if not body:
                            return 400, "title is missing"
                        number = max(books, default=0) + 1
                        books[number] = body
                        return 201, f"/books/{number}"
                    if len(parts) == 2 and parts[0] == "books" and parts[1].isdigit():
                        number = int(parts[1])
                        if method not in ("GET", "DELETE"):
                            return 405, "method not allowed"
                        if number not in books:
                            return 404, "not found"
                        if method == "GET":
                            return 200, books[number]
                        del books[number]
                        return 204, ""
                    return 404, "not found"


                for method, path, body in [("GET", "/books/2", ""), ("DELETE", "/books/2", ""),
                                           ("GET", "/books/2", ""), ("POST", "/books", "Ubik")]:
                    print(method, path, "->", handle(method, path, body))
                ''', hint='Split the path first. Then handle ["books"] and ["books", number] separately.'),
                choice('A request has timed out, and you do not know whether it arrived. Which one can you repeat without worry?', 'PUT /users/7 with the new address',
                       ['POST /orders', 'POST /payments', 'None of them'], 'PUT is idempotent: after one or two of them, the address is the same. Two POSTs may create two orders.'),
                choice('A signed-in user asks for a page that only administrators may see. Which status fits?', '403 Forbidden',
                       ['401 Unauthorized', '404 Not Found, always', '500 Internal Server Error'], '401 means "I do not know who you are". 403 means "I know who you are, and the answer is no".'),
            ], minutes=24),
        lesson(
            'Headers, cookies, and caching',
            ['Keep users signed in with a cookie', 'Avoid sending the same data twice', 'Set cookies safely'],
            [
                'Headers carry facts *about* a message. `Content-Type: application/json` says what the body is, `Accept` says what the client would like, and `Authorization` carries a key or token.',
                'HTTP forgets you after each request. A **cookie** solves this: the server sends `Set-Cookie: session=abc123`, and from then on the browser sends `Cookie: session=abc123` with every request. The server keeps a table from session IDs to users. The ID must be long and random, so that nobody can guess it.',
                'Three settings make cookies safer. `HttpOnly` hides the cookie from JavaScript, `Secure` sends it only over HTTPS, and `SameSite=Lax` keeps it from being sent along by most requests that come from other sites.',
                'A **cache** keeps a copy so that the next request is faster. `Cache-Control: max-age=3600` allows the browser to reuse a response for an hour without asking. `no-store` forbids keeping it at all.',
                'What if the copy may be out of date? The server gives each version a label, the **ETag**. The browser later asks with `If-None-Match: "label"`. If nothing has changed, the server answers **304 Not Modified** with no body, which saves the download.',
            ],
            '''
            import hashlib

            page = "<h1>News</h1>" * 100

            def respond(request_headers):
                etag = '"' + hashlib.sha256(page.encode()).hexdigest()[:8] + '"'
                headers = {"ETag": etag, "Cache-Control": "max-age=60"}
                if request_headers.get("If-None-Match") == etag:
                    return 304, headers, ""
                return 200, headers, page

            status, headers, body = respond({})
            print("first visit: ", status, len(body), "characters")

            saved_etag = headers["ETag"]
            status, _, body = respond({"If-None-Match": saved_etag})
            print("second visit:", status, len(body), "characters")

            page += "<p>Breaking news</p>"
            status, _, body = respond({"If-None-Match": saved_etag})
            print("after change:", status, len(body), "characters")
            ''',
            [
                code('Sessions with a cookie', [
                    step('Write `parse_cookies(header)`, which turns `"theme=dark; session=abc"` into a dictionary.',
                         ("call('parse_cookies', 'theme=dark; session=abc') == {'theme': 'dark', 'session': 'abc'} and call('parse_cookies', '') == {}", 'Split at ";", strip each part, skip empty ones, and partition at "=".')),
                    step('Write `login(user)`. It creates an ID with `secrets.token_urlsafe(32)`, stores the user under it in `sessions`, and returns the value of the `Set-Cookie` header: `session=ID; HttpOnly; Secure; SameSite=Lax`.',
                         ("(lambda c: c.startswith('session=') and c.endswith('; HttpOnly; Secure; SameSite=Lax'))(call('login', 'zoe'))", 'return f"session={key}; HttpOnly; Secure; SameSite=Lax"'),
                         ("calls('token_urlsafe')", 'Use secrets, not random. The numbers of random can be predicted.')),
                    step('Write `current_user(cookie_header)`, which returns the user of the session, or `None`.',
                         ("(lambda c: call('current_user', 'a=1; ' + c.split(';')[0]))(call('login', 'zoe')) == 'zoe'", 'sessions.get(parse_cookies(cookie_header).get("session"))'),
                         ("call('current_user', 'session=guess') is None and call('current_user', '') is None", 'Use .get, so that unknown sessions give None.')),
                    step('Write `logout(cookie_header)`, which deletes the session on the server. Then run the starter.',
                         ("lines == ['ada', 'None', 'None']", 'sessions.pop(key, None) never fails.')),
                ], '''
                import secrets

                sessions = {}

                # Write parse_cookies, login, current_user, and logout here


                cookie = login("ada").split(";")[0]      # the browser keeps only name=value
                print(current_user("theme=dark; " + cookie))
                print(current_user("session=123"))
                logout(cookie)
                print(current_user(cookie))
                ''', '''
                import secrets

                sessions = {}

                def parse_cookies(header):
                    cookies = {}
                    for part in header.split(";"):
                        name, _, value = part.strip().partition("=")
                        if name:
                            cookies[name] = value
                    return cookies

                def login(user):
                    key = secrets.token_urlsafe(32)
                    sessions[key] = user
                    return f"session={key}; HttpOnly; Secure; SameSite=Lax"

                def current_user(cookie_header):
                    return sessions.get(parse_cookies(cookie_header).get("session"))

                def logout(cookie_header):
                    sessions.pop(parse_cookies(cookie_header).get("session"), None)


                cookie = login("ada").split(";")[0]      # the browser keeps only name=value
                print(current_user("theme=dark; " + cookie))
                print(current_user("session=123"))
                logout(cookie)
                print(current_user(cookie))
                '''),
                code('A browser cache', [
                    step('Write a class `Browser(server)`. `get(path, now)` calls `self.server(path, etag)` and returns the body. `etag` is `None` on the first visit. The server returns `(status, etag, max_age, body)`.',
                         ("call('Browser', lambda path, etag: (200, 'x', 0, 'hi ' + path)).get('/a', 0) == 'hi /a'", 'Save (etag, body, now + max_age) in a dictionary, keyed by the path.')),
                    step('While the copy is fresh (`now` is before the moment it was saved plus `max_age`), return it without asking the server.',
                         ("(lambda log: (lambda b: (b.get('/a', 0), b.get('/a', 9), len(log)))(call('Browser', lambda path, etag: (log.append(etag), (200, 'x', 10, 'hi'))[1])))([]) == ('hi', 'hi', 1)", 'if path in self.saved and now < fresh_until: return body')),
                    step('After that, ask again and send the saved ETag. For a 304, use the saved body and make the copy fresh again.',
                         ("(lambda log: (lambda b: (b.get('/a', 0), b.get('/a', 10), b.get('/a', 15), log))(call('Browser', lambda path, etag: (log.append(etag), (304, 'x', 10, '') if etag == 'x' else (200, 'x', 10, 'hi'))[1])))([]) == ('hi', 'hi', 'hi', [None, 'x'])", 'if status == 304: body = the saved body. Then save everything with the new time.')),
                    step('Run the starter.',
                         ("lines == ['server: 200', 'version 1', 'version 1', 'server: 304', 'version 1', 'server: 200', 'version 2']", 'Keep the code at the end as it is.')),
                ], '''
                version = 1

                def server(path, etag):
                    current = f"v{version}"
                    status = 304 if etag == current else 200
                    print("server:", status)
                    return status, current, 60, "" if status == 304 else f"version {version}"

                # Write the class Browser here


                browser = Browser(server)
                print(browser.get("/news", now=0))
                print(browser.get("/news", now=30))      # fresh: no request
                print(browser.get("/news", now=70))      # old, but not changed
                version = 2
                print(browser.get("/news", now=200))     # old and changed
                ''', '''
                version = 1

                def server(path, etag):
                    current = f"v{version}"
                    status = 304 if etag == current else 200
                    print("server:", status)
                    return status, current, 60, "" if status == 304 else f"version {version}"

                class Browser:
                    def __init__(self, server):
                        self.server = server
                        self.saved = {}

                    def get(self, path, now):
                        etag, body, fresh_until = self.saved.get(path, (None, "", None))
                        if fresh_until is not None and now < fresh_until:
                            return body
                        status, etag, max_age, new_body = self.server(path, etag)
                        if status != 304:
                            body = new_body
                        self.saved[path] = (etag, body, now + max_age)
                        return body


                browser = Browser(server)
                print(browser.get("/news", now=0))
                print(browser.get("/news", now=30))      # fresh: no request
                print(browser.get("/news", now=70))      # old, but not changed
                version = 2
                print(browser.get("/news", now=200))     # old and changed
                '''),
                choice('Which header should a page with bank details have?', 'Cache-Control: no-store',
                       ['Cache-Control: max-age=3600', 'Cache-Control: public', 'ETag: "bank"'], 'Private data should not be kept in any cache.'),
                choice('What does the HttpOnly setting of a cookie do?', 'JavaScript on the page cannot read the cookie',
                       ['The cookie is sent only over HTTP, not HTTPS', 'The cookie is encrypted', 'The cookie never expires'], 'If an attacker manages to run a script on your page, the script still cannot read the session.'),
            ], minutes=26),
        lesson(
            'HTTPS, keys, and certificates',
            ['Tell hashing, signing, and encryption apart', 'Follow a TLS handshake', 'Understand what a certificate proves'],
            [
                'With plain HTTP, everybody on the way can read and change your data: the owner of the café Wi-Fi, for example. **HTTPS** is HTTP inside an encrypted **TLS** connection. It gives you three things: **secrecy**, proof that nothing was **changed**, and proof of **who** the server is.',
                'A **hash** such as SHA-256 is a fingerprint. The same data always gives the same one, and you cannot go back from the fingerprint to the data. An **HMAC** is a fingerprint with a secret key: only somebody who has the key can create or check it.',
                '**Symmetric** encryption uses one key for both directions and is very fast, but how do both sides get the same key? **Asymmetric** cryptography uses a pair of keys: a **public** one that everybody may have, and a **private** one that never leaves the server.',
                'In the TLS handshake, both sides agree on a secret over an open line (**Diffie–Hellman**), and the server signs its part with its private key. After that, fast symmetric encryption takes over.',
                'But whose public key is it? A **certificate** says "this key belongs to shop.example", signed by a **certificate authority** (CA). Your browser trusts about a hundred CAs and checks the name, the dates, and the chain of signatures.',
                'This lesson shows the ideas with tiny numbers. **Never write your own cryptography** for real use. Use the tools that exist, such as TLS itself.',
            ],
            '''
            import hashlib
            import hmac

            print(hashlib.sha256(b"pay 10").hexdigest()[:16])
            print(hashlib.sha256(b"pay 11").hexdigest()[:16], "<- completely different")

            key = b"only the server knows this"
            def sign(message):
                return hmac.new(key, message, hashlib.sha256).hexdigest()

            signature = sign(b"pay 10")
            print("unchanged:", hmac.compare_digest(signature, sign(b"pay 10")))
            print("changed:  ", hmac.compare_digest(signature, sign(b"pay 99")))

            # Diffie-Hellman with tiny numbers. Real ones have hundreds of digits.
            prime, base = 23, 5                       # public
            ada_secret, server_secret = 6, 15         # never sent
            ada_sends = pow(base, ada_secret, prime)
            server_sends = pow(base, server_secret, prime)
            print("on the open line:", ada_sends, server_sends)
            print("both now share:  ", pow(server_sends, ada_secret, prime), pow(ada_sends, server_secret, prime))
            ''',
            [
                code('A signed token', [
                    step('A server can hand out a token that nobody can change. Write `make_token(user, key)`, which returns `user.signature`. The signature is the HMAC-SHA256 of the user name as hexadecimal text.',
                         ("call('make_token', 'ada', b'k') == 'ada.' + __import__('hmac').new(b'k', b'ada', 'sha256').hexdigest()", 'hmac.new(key, user.encode(), hashlib.sha256).hexdigest()')),
                    step('Write `read_token(token, key)`, which returns the user if the signature is right, and `None` if it is not. A user name may contain dots.',
                         ("call('read_token', call('make_token', 'a.b', b'k'), b'k') == 'a.b'", 'user, _, signature = token.rpartition(".")'),
                         ("call('read_token', call('make_token', 'ada', b'k').replace('ada', 'bob'), b'k') is None and call('read_token', call('make_token', 'ada', b'k'), b'other') is None and call('read_token', 'nonsense', b'k') is None", 'Create the token again and compare.')),
                    step('Compare with `hmac.compare_digest`. A plain `==` stops at the first wrong character, and the time it takes can give away how much was right.',
                         ("calls('compare_digest')", 'hmac.compare_digest(token, make_token(user, key))')),
                    step('Run the starter.',
                         ("lines == ['ada', 'None']", 'Keep the code at the end as it is.')),
                ], '''
                import hashlib
                import hmac

                # Write make_token and read_token here


                key = b"a long random secret"
                token = make_token("ada", key)
                print(read_token(token, key))
                print(read_token("admin" + token[3:], key))
                ''', '''
                import hashlib
                import hmac

                def make_token(user, key):
                    return user + "." + hmac.new(key, user.encode(), hashlib.sha256).hexdigest()

                def read_token(token, key):
                    user, _, _ = token.rpartition(".")
                    if hmac.compare_digest(token.encode(), make_token(user, key).encode()):
                        return user
                    return None


                key = b"a long random secret"
                token = make_token("ada", key)
                print(read_token(token, key))
                print(read_token("admin" + token[3:], key))
                '''),
                code('Would your browser accept it?', [
                    step('Write `check(host, chain, today)`, which returns `"ok"` or the first problem. `chain[0]` is the certificate of the server, and each certificate was issued by the next one. First compare the names: `wrong name`. A name such as `*.shop.example` matches exactly one extra part, so it fits `www.shop.example`, but not `shop.example`.',
                         ("call('check', 'bank.example', var('CHAIN'), '2026-06-01') == 'wrong name'", 'If the name starts with "*.", compare name[2:] with host.partition(".")[2]. Otherwise, compare the whole names.'),
                         ("call('check', 'shop.example', var('CHAIN'), '2026-06-01') == 'wrong name' and call('check', 'a.b.shop.example', var('CHAIN'), '2026-06-01') == 'wrong name'", 'The star stands for exactly one part.')),
                    step('If any certificate in the chain is past its `until` date, return `expired: NAME`. Dates such as `2026-01-31` can be compared as text.',
                         ("call('check', 'www.shop.example', var('CHAIN'), '2027-01-01') == 'expired: *.shop.example'", 'for item in chain: if today > item["until"]: ...')),
                    step('The `issuer` of each certificate must be the `name` of the next. The issuer of the last one must be in `TRUSTED`. Otherwise, return `not trusted`.',
                         ("call('check', 'www.shop.example', var('CHAIN')[:1], '2026-06-01') == 'not trusted'", 'A common mistake on real servers: the certificate in the middle was not installed.'),
                         ("call('check', 'x.example', [{'name': 'x.example', 'issuer': 'x.example', 'until': '2030-01-01'}], '2026-06-01') == 'not trusted'", 'Nobody vouches for a self-signed certificate.')),
                    step('Run the starter.',
                         ("lines == ['ok', 'wrong name', 'expired: *.shop.example']", 'Return "ok" at the end.')),
                ], '''
                TRUSTED = {"Good Root CA"}
                CHAIN = [
                    {"name": "*.shop.example", "issuer": "Good CA 3", "until": "2026-12-31"},
                    {"name": "Good CA 3", "issuer": "Good Root CA", "until": "2031-01-01"},
                ]

                # Write check(host, chain, today) here


                print(check("www.shop.example", CHAIN, "2026-06-01"))
                print(check("www.bank.example", CHAIN, "2026-06-01"))
                print(check("www.shop.example", CHAIN, "2027-02-01"))
                ''', '''
                TRUSTED = {"Good Root CA"}
                CHAIN = [
                    {"name": "*.shop.example", "issuer": "Good CA 3", "until": "2026-12-31"},
                    {"name": "Good CA 3", "issuer": "Good Root CA", "until": "2031-01-01"},
                ]

                def name_matches(name, host):
                    if name.startswith("*."):
                        return host.partition(".")[2] == name[2:]
                    return host == name

                def check(host, chain, today):
                    if not name_matches(chain[0]["name"], host):
                        return "wrong name"
                    for item in chain:
                        if today > item["until"]:
                            return f"expired: {item['name']}"
                    for item, issuer in zip(chain, chain[1:]):
                        if item["issuer"] != issuer["name"]:
                            return "not trusted"
                    if chain[-1]["issuer"] not in TRUSTED:
                        return "not trusted"
                    return "ok"


                print(check("www.shop.example", CHAIN, "2026-06-01"))
                print(check("www.bank.example", CHAIN, "2026-06-01"))
                print(check("www.shop.example", CHAIN, "2027-02-01"))
                '''),
                choice('What does the padlock in the browser tell you?', 'The connection is encrypted, and the server really has that name',
                       ['The website is honest and safe', 'The website has no viruses', 'Nobody knows which site you are visiting'], 'A fraudulent site can have a valid certificate for its own name. Always read the name.'),
                choice('Why does TLS switch to symmetric encryption after the handshake?', 'It is much faster',
                       ['It is safer against guessing', 'It needs no key', 'Certificates require it'], 'Asymmetric cryptography is slow, so it is used only to agree on a shared key.'),
            ], minutes=26),
    ],
    [
        ('What separates the headers from the body in an HTTP message?', 'An empty line', ['A comma', 'The word BODY', 'A semicolon'], 'In bytes, that is \\r\\n\\r\\n.'),
        ('Which method should only read data?', 'GET', ['POST', 'DELETE', 'PATCH'], 'GET is safe: it must not change anything.'),
        ('What does this code print?', '404 Not Found', ['404', 'NOT_FOUND', '404 Error'], 'HTTPStatus knows the official phrase of each code.', 'from http import HTTPStatus\ns = HTTPStatus(404)\nprint(s.value, s.phrase)'),
        ('A server answers with 503. Whose problem is it?', 'The server’s, and trying again later may help', ['The client’s: the URL is wrong', 'The client’s: they must sign in', 'Nobody’s: 503 means success'], '5xx codes are errors on the server side.'),
        ('What does idempotent mean?', 'Doing it twice has the same effect as doing it once', ['It never changes anything', 'It is encrypted', 'It can be done only once'], 'PUT and DELETE are idempotent, but they do change something.'),
        ('What does this code print?', "{'q': 'a b', 'n': '2'}", ["{'q': 'a%20b', 'n': '2'}", "{'q': 'a b', 'n': 2}", "['q', 'n']"], 'parse_qsl decodes the text. The values stay text.', 'from urllib.parse import parse_qsl\nprint(dict(parse_qsl("q=a%20b&n=2")))'),
        ('How does a server recognise you on the next request?', 'Your browser sends back a session cookie', ['HTTP remembers the connection for ever', 'By the colour of your browser', 'It cannot, not even with cookies'], 'HTTP itself is stateless.'),
        ('What does 304 Not Modified save?', 'Sending the body again', ['Sending the request', 'Looking up the address', 'Encrypting the headers'], 'The browser asks with If-None-Match, and uses its own copy.'),
        ('What can you do with a SHA-256 hash?', 'Check whether data has changed', ['Turn it back into the data', 'Encrypt a message', 'Make files smaller and restore them'], 'A hash works in one direction only.'),
        ('What does a certificate prove?', 'That a public key belongs to a certain name', ['That a company is honest', 'That a server is fast', 'That a page has no bugs'], 'A certificate authority has checked and signed it.'),
    ],
    [
        ('Parse a message', 'raw = "GET /a?x=1 HTTP/1.1\\r\\nHost: h\\r\\n\\r\\nbody"\nhead, _, body = raw.partition("\\r\\n\\r\\n")\nprint(head.split("\\r\\n")[0].split(" "), body)', 'Request line, headers, empty line, body.'),
        ('Status codes', 'from http import HTTPStatus\nfor code in (200, 201, 204, 301, 304, 400, 401, 403, 404, 429, 500, 503):\n    print(code, HTTPStatus(code).phrase)', '2xx success, 3xx elsewhere, 4xx client, 5xx server.'),
        ('Safe session cookie', 'import secrets\nprint("session=" + "x" * len(secrets.token_urlsafe(32)) + "; HttpOnly; Secure; SameSite=Lax")', 'Long and random, and hidden from JavaScript.'),
        ('Sign data', 'import hashlib, hmac\nprint(hmac.new(b"key", b"data", hashlib.sha256).hexdigest()[:12])', 'Compare with hmac.compare_digest.'),
        ('Build a URL', 'from urllib.parse import urlencode\nprint("/search?" + urlencode({"q": "red tea", "page": 2}))', 'Encodes spaces and special characters.'),
    ],
)

EXTRAS = {
    'HTTP requests and responses': extra([
        page('Worked example: a complete answer', [
            '`build_response` creates the exact bytes that a server sends. `Content-Length` counts the **bytes** of the body, not the characters. Otherwise, the browser would cut off text with special characters.',
            'The last lines read the response again, just as a client does.',
        ], '''
        import json
        from http import HTTPStatus

        def build_response(status, data):
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            head = [
                f"HTTP/1.1 {status} {HTTPStatus(status).phrase}",
                "Content-Type: application/json; charset=utf-8",
                f"Content-Length: {len(body)}",
            ]
            return "\\r\\n".join(head).encode("ascii") + b"\\r\\n\\r\\n" + body

        response = build_response(200, {"city": "Malmö"})
        print(response.decode("utf-8").replace("\\r\\n", "\\n"))

        head, _, body = response.partition(b"\\r\\n\\r\\n")
        status = int(head.split(b" ")[1])
        print("----")
        print("the client sees", status, "and", json.loads(body)["city"])
        '''),
        page('Going deeper: HTTP/2, HTTP/3, and CORS', [
            'HTTP/1.1 handles one request at a time on each connection, so browsers open about six of them. **HTTP/2** sends many requests over one connection at the same time, in binary **frames**, and compresses the headers. **HTTP/3** does this over QUIC instead of TCP, so that one lost packet delays only one of them. The meaning of methods, headers, and status codes stays the same.',
            '**REST** is a style for APIs that uses HTTP as intended: paths name *things* (`/books/7`) and methods name *actions*. So it is `DELETE /books/7`, not `POST /deleteBook?id=7`.',
            '**CORS**: for safety, a script on one site may not read answers from another, unless that other server allows it with `Access-Control-Allow-Origin`. The rule is enforced by the *browser*. Python programs do not care about it, so CORS does not protect your API from them.',
        ], '''
        ALLOWED = {"https://shop.example", "https://admin.shop.example"}

        def cors_headers(origin):
            if origin in ALLOWED:
                return {"Access-Control-Allow-Origin": origin, "Vary": "Origin"}
            return {}

        for origin in ("https://shop.example", "https://evil.example"):
            print(origin, "->", cors_headers(origin) or "the browser hides the answer from the script")

        def rounds(files, connections, at_once):
            per_round = connections * at_once
            return -(-files // per_round)          # division, rounded up

        print("30 files with HTTP/1.1 and 6 connections:", rounds(30, 6, 1), "rounds")
        print("30 files with HTTP/2 and 1 connection:   ", rounds(30, 1, 100), "round")
        '''),
        page('Common mistakes', [
            '**Changing data with GET.** Browsers, search engines, and link previews call GET links whenever they like. A link such as `/delete?id=7` will one day delete something by itself.',
            '**Answering 200 with an error in the body.** Programs look at the status code first. Use 4xx or 5xx.',
            '**Building URLs by joining text.** A `&` or a space in the value breaks the URL. Use `urlencode`.',
            '**Trusting the client.** Anybody can send any header and any body. Check everything on the server.',
        ], '''
        from urllib.parse import parse_qsl, urlencode

        title = "Salt & Pepper"
        wrong = "title=" + title
        right = urlencode({"title": title})
        print(wrong, "->", dict(parse_qsl(wrong)))
        print(right, "->", dict(parse_qsl(right)))

        order = {"item": "mug", "price": 0.01}         # sent by a clever client
        PRICES = {"mug": 8.0}
        print("charge", PRICES[order["item"]], "and not", order["price"])
        '''),
    ], [
        video('Traversy Media', 'iYM2zFP3Zn0', 'HTTP crash course and exploration'),
        video('CrashCourse', 'guvsH5OFizE', 'The World Wide Web'),
        corey('tb8gHvYlCFs', 'Requests, request web pages, download images, POST data, read JSON'),
        mdn('HTTP/Guides/Overview', 'An overview of HTTP'),
        mdn('HTTP/Reference/Status', 'HTTP response status codes'),
        mdn('HTTP/Guides/CORS', 'Cross-origin resource sharing (CORS)'),
        docs('library/http.html', 'http'),
        docs('library/urllib.parse.html', 'urllib.parse'),
        rp('urllib-request', 'Python’s urllib.request for HTTP requests'),
    ], search='http protocol explained for beginners'),

    'Headers, cookies, and caching': extra([
        page('Worked example: which copy is used?', [
            'A request may pass several caches: the browser, then a **CDN** near you, then the server’s own cache. Each one that has a fresh copy saves the rest of the trip.',
            'The times are typical values. You can see why large sites put so much effort into caching.',
        ], '''
        LAYERS = [("browser", 1), ("CDN", 20), ("server cache", 80), ("database", 200)]
        stored = {"browser": set(), "CDN": {"/logo.png"}, "server cache": {"/news"}}

        def get(path):
            visited = []
            for name, milliseconds in LAYERS:
                if name == "database" or path in stored[name]:
                    for layer in visited:
                        stored[layer].add(path)          # keep a copy on the way back
                    return f"{path} from the {name} in {milliseconds} ms"
                visited.append(name)

        for path in ("/logo.png", "/logo.png", "/news", "/cart", "/cart"):
            print(get(path))
        '''),
        page('Going deeper: sessions or tokens?', [
            'With **sessions**, the cookie is only a random ID, and the data stays on the server. You can end a session at once, but every request needs a look-up.',
            'With **signed tokens**, such as JWT, the cookie or header carries the data itself plus a signature. No look-up is needed, which is practical for many servers. But a token stays valid until it expires, even if you have blocked the user. So keep the lifetime short.',
            'A signed token is **not secret**: anybody can read what is inside. The signature only stops them from changing it.',
            'To throw out old copies of files, put a fingerprint into the name, such as `app.3f9a.js`. Then the file can be cached for a year, because a new version has a new name.',
        ], '''
        import base64
        import hashlib
        import hmac
        import json

        KEY = b"server secret"

        def encode(data):
            return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

        def decode(text):
            return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

        def make(payload):
            body = encode(json.dumps(payload).encode())
            return body + "." + encode(hmac.new(KEY, body.encode(), hashlib.sha256).digest())

        def read(token, now):
            body, _, signature = token.partition(".")
            expected = encode(hmac.new(KEY, body.encode(), hashlib.sha256).digest())
            if not hmac.compare_digest(signature, expected):
                return "bad signature"
            payload = json.loads(decode(body))
            return payload["user"] if now < payload["until"] else "expired"

        token = make({"user": "ada", "until": 900})
        print("anybody can read it:", json.loads(decode(token.partition(".")[0])))
        print(read(token, now=100), "|", read(token, now=1000))

        forged = encode(json.dumps({"user": "admin", "until": 900}).encode()) + "." + token.partition(".")[2]
        print(read(forged, now=100))
        print("file name:", "app." + hashlib.sha256(b"console.log(1)").hexdigest()[:8] + ".js")
        '''),
        page('Common mistakes', [
            '**Session IDs that can be guessed**, such as 1, 2, 3. Use `secrets.token_urlsafe(32)`.',
            '**Keeping the old session ID after signing in.** Create a new one at that moment, so that an ID that somebody planted earlier is worthless.',
            '**Caching personal pages in a shared cache.** Others may see them. Use `private` or `no-store`.',
            '**Treating data in a cookie as true.** Users can edit their cookies. `admin=1` proves nothing.',
        ], '''
        import random
        import secrets

        # random can be predicted if you know, or find out, the start value:
        server = random.Random(42)
        attacker = random.Random(42)
        print("predicted:", server.randrange(10**6) == attacker.randrange(10**6))
        print("secrets gives", len(secrets.token_urlsafe(32)), "characters that cannot be predicted")

        shared_cache = {}
        def profile(user, cache_key):
            return shared_cache.setdefault(cache_key, f"private page of {user}")

        profile("ada", "/profile")
        print("Lin sees:", profile("lin", "/profile"), "<- wrong")
        '''),
    ], [
        video('Traversy Media', 'iYM2zFP3Zn0', 'HTTP crash course and exploration'),
        mdn('HTTP/Guides/Cookies', 'Using HTTP cookies'),
        mdn('HTTP/Guides/Caching', 'HTTP caching'),
        docs('library/http.cookies.html', 'http.cookies'),
        docs('library/secrets.html', 'secrets'),
    ], search='http cookies sessions caching etag explained'),

    'HTTPS, keys, and certificates': extra([
        page('Worked example: a toy secure connection', [
            'This shows the three phases in order: agree on a secret, turn it into a key, and then encrypt and sign every message.',
            'The cipher here mixes the message with bytes made from the key, using XOR. It is **only for learning**. Real TLS uses AES-GCM or ChaCha20-Poly1305.',
        ], '''
        import hashlib
        import hmac

        prime, base = 2_147_483_647, 7
        client_secret, server_secret = 123_456, 654_321
        client_key = pow(pow(base, server_secret, prime), client_secret, prime)
        server_key = pow(pow(base, client_secret, prime), server_secret, prime)
        print("1. same secret on both sides:", client_key == server_key)

        key = hashlib.sha256(str(client_key).encode()).digest()

        def mix(data, number):
            stream = hashlib.sha256(key + number.to_bytes(4, "big")).digest()
            return bytes(a ^ b for a, b in zip(data, stream))

        def seal(text, number):
            secret = mix(text.encode(), number)
            return secret, hmac.new(key, secret, hashlib.sha256).digest()

        def unseal(secret, tag, number):
            if not hmac.compare_digest(tag, hmac.new(key, secret, hashlib.sha256).digest()):
                return "rejected: the message was changed"
            return mix(secret, number).decode()

        secret, tag = seal("card 1234", number=1)
        print("2. on the line:", secret != b"card 1234", len(secret), "unreadable bytes")
        print("3. received:", unseal(secret, tag, number=1))
        print("4. attacked:", unseal(bytes([secret[0] ^ 1]) + secret[1:], tag, number=1))
        '''),
        page('Going deeper: what TLS hides, and what it does not', [
            'An observer still sees the **IP address**, how much data flows, and when. In most cases, they also see the **host name**, because the browser sends it at the start of the handshake (SNI). Path, headers, cookies, and body are hidden.',
            'In TLS 1.3, the handshake takes one round trip. Each connection has fresh keys (**forward secrecy**). If somebody steals the server’s private key next year, they still cannot read the traffic they recorded today.',
            'On your own server, **Let’s Encrypt** issues free certificates, which tools such as Certbot or Caddy renew automatically. An expired certificate is one of the most common causes of an outage.',
            'For passwords, a fast hash is wrong, because an attacker can try billions per second. Use a slow one with a random **salt**, such as scrypt or Argon2. The loop below shows the idea. In a real program, call `hashlib.scrypt` or a library.',
        ], '''
        import hashlib
        import os

        visible = ["IP address", "usually the host name", "amount and time"]
        hidden = ["path", "headers", "cookies", "body"]
        print("visible:", ", ".join(visible))
        print("hidden: ", ", ".join(hidden))

        def hash_password(password, salt=None):
            salt = salt or os.urandom(16)
            result = salt + password.encode()
            for _ in range(20_000):                      # slow on purpose
                result = hashlib.sha256(salt + result).digest()
            return salt, result

        def check_password(password, salt, saved):
            return hash_password(password, salt)[1] == saved

        salt, saved = hash_password("correct horse")
        print(check_password("correct horse", salt, saved), check_password("wrong", salt, saved))
        print("same password, different result:", hash_password("correct horse")[1] != saved)
        '''),
        page('Common mistakes', [
            '**Switching off the certificate check**, for example with `verify=False`, because of an error. The connection is still encrypted, but perhaps to the attacker. Fix the certificate instead.',
            '**Mixing up encoding and encryption.** Base64 hides nothing. Anybody can decode it.',
            '**Putting secrets in URLs.** TLS protects them on the way, but they end up in server logs and in the browser history.',
        ], '''
        import base64
        import hashlib

        hidden = base64.b64encode(b"password123")
        print(hidden, "->", base64.b64decode(hidden))

        # A fast hash without a salt is found in a list of common passwords:
        leaked = hashlib.sha256(b"dragon").hexdigest()
        common = ["123456", "qwerty", "dragon"]
        table = {hashlib.sha256(word.encode()).hexdigest(): word for word in common}
        print("found:", table.get(leaked))
        '''),
    ], [
        video('ByteByteGo', 'j9QmMEWmcfo', 'SSL, TLS, HTTPS explained'),
        video('kubucation', 'T4Df5_cojAs', 'How does HTTPS work? What is a CA?'),
        video('Computerphile', 'NmM9HA2MQGI', 'Secret key exchange (Diffie-Hellman)'),
        docs('library/hashlib.html', 'hashlib'),
        docs('library/hmac.html', 'hmac'),
        docs('library/ssl.html', 'ssl'),
        rp('python-https', 'Exploring HTTPS and cryptography in Python'),
    ], search='tls handshake certificates explained'),
}

CHAPTERS = [HTTP]
