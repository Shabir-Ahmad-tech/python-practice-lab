"""Serve the course, learner accounts, and owner dashboard."""

import argparse
import base64
import binascii
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import threading
import time
from collections import deque
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
CURRICULUM = ROOT / 'curriculum'
SESSION_AGE = 30 * 24 * 3600
STATE_ACTIVITY = '0:state'   # one JSON record per learner: daily goal, XP history, review schedule, placement
MAX_PASSWORD = 128
MAX_CODE = 24000
HELP_REQUESTS_PER_DAY = 20
MAX_PROBLEMS = 200   # different ones; the same problem only adds to its count
# Every table that holds something about a person. A test fails if a new one is missing here.
PERSONAL_TABLES = ('sessions', 'work', 'learner_profiles', 'learning_days', 'certificates', 'account_details',
                   'account_events', 'quiz_results', 'account_recovery', 'exercise_failures', 'help_requests')

STATIC = {'/' if file.name == 'index.html' else f'/{file.name}': file for file in (ROOT / 'web').iterdir() if file.is_file()}
# The same safety headers as the hosted site, so a setting that breaks a page is noticed here first.
PAGE_HEADERS = [(re.compile(rule['source']), {header['key']: header['value'] for header in rule['headers']})
                for rule in json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))['headers']]


def page_headers(path):
    return {key: value for source, headers in PAGE_HEADERS if source.fullmatch(path) for key, value in headers.items()}


class RequestError(Exception):
    def __init__(self, status, message, code=None, retry_after=None):
        self.status = status
        self.code = code
        self.retry_after = retry_after
        super().__init__(message)


# Password hashes are self-describing ("scrypt$n$r$p$salt$hash") so the cost can be
# raised later: verify_password() reports when a stored hash should be upgraded, and
# a successful sign-in rewrites it. Hashes from older versions ("salt:hash", scrypt
# n=2**14 r=8 p=1) still verify and are upgraded on the next sign-in.
SCRYPT_COST = (2 ** 14, 8, 5)  # OWASP: N=2^14, r=8, p=5 (16 MiB per hash)
LEGACY_SCRYPT_COST = (2 ** 14, 8, 1)


def _scrypt(password, salt_hex, cost):
    n, r, p = cost
    return hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=n, r=r, p=p,
                          maxmem=256 * r * n + 1024 * 1024, dklen=64).hex()


def password_digest(password):
    salt = secrets.token_hex(16)
    n, r, p = SCRYPT_COST
    return f'scrypt${n}${r}${p}${salt}${_scrypt(password, salt, SCRYPT_COST)}'


def verify_password(stored, password):
    """Return (matches, needs_upgrade). Always does the full hash work, even when
    there is no stored hash, so response time does not reveal whether an account exists."""
    cost, salt, expected = SCRYPT_COST, '0' * 32, None
    if isinstance(stored, str):
        parts = stored.split('$')
        if len(parts) == 6 and parts[0] == 'scrypt' and all(part.isdigit() for part in parts[1:4]):
            cost, salt, expected = tuple(map(int, parts[1:4])), parts[4], parts[5]
        elif stored.count(':') == 1:
            cost = LEGACY_SCRYPT_COST
            salt, expected = stored.split(':')
    try:
        candidate = _scrypt(password, salt, cost)
    except (ValueError, OverflowError, MemoryError):  # a damaged stored hash never matches
        candidate, expected = '', None
    matches = expected is not None and hmac.compare_digest(candidate, expected)
    return matches, matches and cost != SCRYPT_COST


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


# Recovery codes carry 100 random bits, so a plain SHA-256 digest is enough to store them
# safely. The alphabet leaves out letters that are easily mistaken for digits.
RECOVERY_ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'


def recovery_code():
    return '-'.join(''.join(secrets.choice(RECOVERY_ALPHABET) for _ in range(4)) for _ in range(5))


def recovery_digest(code):
    plain = re.sub('[^A-Z0-9]', '', code.upper())
    return token_digest(plain.translate(str.maketrans('OIL', '011')))


def save_recovery(db, user_id, kind='code', expires=0):
    code = recovery_code()
    db.execute('INSERT INTO account_recovery(user_id,kind,token,expires) VALUES (?,?,?,?) ON CONFLICT(user_id,kind) '
               'DO UPDATE SET token = excluded.token,expires = excluded.expires',
               (user_id, kind, recovery_digest(code), expires))
    return code


class AttemptLimiter:
    """Sliding-window counter for sign-in throttling. In memory, which suits this
    single-process server; the hosted Worker keeps the same budget in its database."""

    def __init__(self, limit, window):
        self.limit, self.window = limit, window
        self.hits = {}
        self.lock = threading.Lock()

    def _recent(self, key, now):
        hits = self.hits.get(key)
        while hits and hits[0] <= now - self.window:
            hits.popleft()
        if hits is not None and not hits:
            del self.hits[key]
            return None
        return hits

    def retry_after(self, key):
        now = time.monotonic()
        with self.lock:
            hits = self._recent(key, now)
            if hits and len(hits) >= self.limit:
                return max(1, int(hits[0] + self.window - now) + 1)
        return 0

    def hit(self, key):
        with self.lock:
            now = time.monotonic()
            hits = self._recent(key, now)
            if hits is None:
                if len(self.hits) > 50000:  # keep memory bounded under a flood of unique keys
                    self.hits.clear()
                hits = self.hits[key] = deque()
            hits.append(now)

    def clear(self, key):
        with self.lock:
            self.hits.pop(key, None)


def too_many(retry_after, message):
    minutes = max(1, (retry_after + 59) // 60)
    return RequestError(429, f'{message} Try again in {minutes} minute{"s" if minutes != 1 else ""}.',
                        retry_after=retry_after)


def owner_email(value):
    if (not isinstance(value, str) or len(value) > 254
            or not re.fullmatch(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+', value)):
        raise RequestError(400, 'Enter a valid email address.')
    return value.lower()


def new_password(password):
    if not isinstance(password, str) or not 10 <= len(password) <= MAX_PASSWORD:
        raise RequestError(400, f'Use a password with 10–{MAX_PASSWORD} characters.')
    if not password.strip():
        raise RequestError(400, 'Use a password that is not only spaces.')
    return password


def credentials(data):
    """Validate a new account. Sign-in uses login_fields()."""
    username, password = data.get('username'), data.get('password')
    username = username.strip() if isinstance(username, str) else username
    if not isinstance(username, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{3,30}', username):
        raise RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.')
    return username, new_password(password)


def login_fields(data):
    """Sign-in only checks shape, never the sign-up policy, so a policy change can
    never lock out an existing account, and every mismatch gets the same answer."""
    username, password = data.get('username'), data.get('password')
    if (not isinstance(username, str) or not isinstance(password, str)
            or not username.strip() or not password or len(password) > MAX_PASSWORD):
        raise RequestError(400, 'Enter your username and password.')
    username = username.strip()
    if len(username) > 254:
        raise RequestError(401, 'Sign-in details did not match.')
    return (username.lower() if '@' in username else username), password


def avatar_field(value):
    if value == '':
        return value
    prefix = 'data:image/jpeg;base64,'
    if isinstance(value, str) and len(value) <= 120000 and value.startswith(prefix):
        try:
            image = base64.b64decode(value[len(prefix):], validate=True)
            if image.startswith(b'\xff\xd8\xff') and image.endswith(b'\xff\xd9'):
                return value
        except (ValueError, binascii.Error):
            pass
    raise RequestError(400, 'Choose a valid profile picture.')


def utc_today():
    return datetime.now(timezone.utc).date()


def profile_fields(data):
    name = data.get('displayName')
    birthday = data.get('birthDate')
    if not isinstance(name, str) or len(name.strip()) > 80 or any(ord(char) < 32 for char in name):
        raise RequestError(400, 'Use a display name of up to 80 characters.')
    if not isinstance(birthday, str):
        raise RequestError(400, 'Enter a valid date of birth or leave it blank.')
    birthday = birthday.strip()
    if birthday:
        try:
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', birthday) or date.fromisoformat(birthday) > utc_today():
                raise ValueError
        except ValueError as error:
            raise RequestError(400, 'Enter a valid date of birth in the past or leave it blank.') from error
    return name.strip(), birthday


def streaks(rows):
    today = utc_today()
    previous = None
    run = longest = 0
    for row in rows:
        day = date.fromisoformat(row['day'])
        run = run + 1 if previous and (day - previous).days == 1 else 1
        longest = max(longest, run)
        previous = day
    current = run if previous in (today, today - timedelta(days=1)) else 0
    return current, longest


def connect(path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def create_tables(db):
    """Creates the tables, or adds whatever a newer version needs. Safe to run again at any time."""
    for script in sorted((ROOT / 'migrations').glob('*.sql')):
        db.executescript(script.read_text(encoding='utf-8'))


def provision_admin(path, username, password):
    credentials({'username': username, 'password': password})
    with closing(connect(path)) as db, db:
        create_tables(db)
        existing = db.execute('SELECT username FROM users WHERE admin = 1').fetchone()
        if existing and existing['username'].lower() != username.lower():
            raise ValueError('An administrator already exists.')
        db.execute('INSERT OR IGNORE INTO users(username,password,admin) VALUES (?,?,1)',
                   (username, password_digest(password)))
        if not db.execute('SELECT 1 FROM users WHERE username = ? AND admin = 1', (username,)).fetchone():
            raise ValueError('Choose an administrator username that is unused.')


def configure_owner_login(path, email, password):
    email = owner_email(email)
    new_password(password)
    with closing(connect(path)) as db, db:
        create_tables(db)
        owner = db.execute('SELECT id FROM users WHERE admin = 1').fetchone()
        if owner is None:
            raise ValueError('Create the owner account before changing its sign-in email.')
        db.execute('INSERT INTO account_details(user_id,email) VALUES (?,?) '
                   'ON CONFLICT(user_id) DO UPDATE SET email = excluded.email', (owner['id'], email))
        db.execute('UPDATE users SET password = ? WHERE id = ?', (password_digest(password), owner['id']))
        db.execute('DELETE FROM sessions WHERE user_id = ?', (owner['id'],))


class Handler(BaseHTTPRequestHandler):
    """Serves the pages and the API. backend/ holds the hosted version of the same API; keep them in step."""
    timeout = 30   # a client that stalls cannot hold a thread forever

    # ---------- requests and responses ----------
    def respond(self, status, body, content_type, headers=None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        defaults = {'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Cache-Control': 'no-store'}
        for name, value in {**defaults, **(headers or {})}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def reply(self, data, status=200, headers=None):
        headers = dict(headers or {})
        if self.cookie is not None:   # an empty value removes the cookie
            max_age = SESSION_AGE if self.cookie else 0
            secure = '; Secure' if self.server.secure else ''
            headers['Set-Cookie'] = f'pythonlab={self.cookie}; Path=/; Max-Age={max_age}; HttpOnly; SameSite=Strict{secure}'
        self.respond(status, json.dumps(data).encode(), 'application/json; charset=utf-8', headers)

    def read_object(self):
        if self.headers.get_content_type() != 'application/json':
            raise RequestError(415, 'Send JSON.')
        origin = self.headers.get('Origin')
        if (self.headers.get('Sec-Fetch-Site') in ('cross-site', 'same-site')
                or origin and (origin == 'null' or urlsplit(origin).netloc != self.headers.get('Host'))):
            raise RequestError(403, 'Open this page directly before trying again.')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 512000:
                raise ValueError
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError) as error:
            raise RequestError(400, 'Send a valid JSON object.') from error
        if not isinstance(data, dict):
            raise RequestError(400, 'Send a JSON object.')
        return data

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in STATIC:
            asset = STATIC[path]
            content_type = mimetypes.guess_type(asset.name)[0] or 'application/octet-stream'
            self.respond(200, asset.read_bytes(), content_type + '; charset=utf-8', page_headers(path))
        else:
            self.handle_api()

    def do_POST(self):
        self.handle_api()

    def handle_api(self):
        address = urlsplit(self.path)
        self.query, self.cookie = parse_qs(address.query), None
        try:
            access, method = self.ROUTES.get(f'{self.command} {address.path}', (None, None))
            if method is None:
                raise RequestError(404, 'Page not found.')
            self.data = self.read_object() if self.command == 'POST' else None
            with closing(connect(self.server.database)) as self.db, self.db:
                self.user, self.session = self.find_session()
                if access:
                    self.require_user(owner=access == 'owner')
                result = method(self)
            if isinstance(result, bytes):
                self.respond(200, result, 'image/jpeg', {'Cross-Origin-Resource-Policy': 'same-origin'})
            else:
                self.reply(result)
        except RequestError as error:
            # An expired session clears its cookie, so the browser stops sending it.
            if error.code == 'signin_required' and 'pythonlab=' in self.headers.get('Cookie', ''):
                self.cookie = ''
            self.reply({'error': str(error), **({'code': error.code} if error.code else {})}, error.status,
                       {'Retry-After': str(error.retry_after)} if error.retry_after else None)
        except sqlite3.DatabaseError:
            self.log_error('Database operation failed')
            self.reply({'error': 'The database is busy. Try again.'}, 503)

    def parameter(self, name):
        """A value from the address, or None unless it appears exactly once."""
        values = self.query.get(name, [])
        return values[0] if len(values) == 1 else None

    def row(self, sql, *values):
        return self.db.execute(sql, values).fetchone()

    # ---------- sessions ----------
    def find_session(self):
        token = SimpleCookie(self.headers.get('Cookie', '')).get('pythonlab')
        if not token:
            return None, ''
        digest = token_digest(token.value)
        return self.row('SELECT users.* FROM sessions JOIN users ON users.id = sessions.user_id WHERE token = ? AND expires > ?',
                        digest, int(time.time())), digest

    def require_user(self, owner=False):
        if self.user is None:
            raise RequestError(401, 'Sign in first.', code='signin_required')
        if owner and not self.user['admin']:
            raise RequestError(404, 'Page not found.')   # the same answer as for an address that does not exist

    def start_session(self, account):
        """Replaces the browser's earlier session, which prevents session fixation."""
        self.cookie, now = secrets.token_urlsafe(32), int(time.time())
        self.db.execute('DELETE FROM sessions WHERE expires <= ? OR token = ?', (now, self.session))
        self.db.execute('INSERT INTO sessions(token,user_id,expires) VALUES (?,?,?)',
                        (token_digest(self.cookie), account['id'], now + SESSION_AGE))
        self.db.execute('INSERT INTO learner_profiles(user_id,last_login,sign_ins) VALUES (?,?,1) '
                        'ON CONFLICT(user_id) DO UPDATE SET last_login = excluded.last_login, sign_ins = sign_ins + 1',
                        (account['id'], now))
        if not account['admin']:
            self.record_event(account, 'login')

    def record_event(self, account, kind):
        self.db.execute('INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,?,?)', (account['id'], kind, int(time.time())))

    def limit_address(self):
        """Every attempt to sign in, sign up, or recover counts against the visitor's address."""
        client = f'ip:{self.client_address[0]}'
        wait = self.server.client_attempts.retry_after(client)
        if wait:
            raise too_many(wait, 'Too many sign-in attempts from this device.')
        self.server.client_attempts.hit(client)

    def check_password(self, key, stored, password, mismatch, throttled):
        """Wrong passwords also count per account, so one account cannot be guessed at from many
        addresses. Returns whether the stored hash should be upgraded."""
        wait = self.server.account_failures.retry_after(key)
        if wait:
            raise too_many(wait, throttled)
        matches, upgrade = verify_password(stored, password)
        if not matches:
            self.server.account_failures.hit(key)
            raise RequestError(401, mismatch)
        self.server.account_failures.clear(key)
        return upgrade

    def login(self):
        self.limit_address()
        username, password = login_fields(self.data)
        if '@' in username:
            account = self.row('SELECT users.* FROM users JOIN account_details ON users.id = account_details.user_id '
                               'WHERE account_details.email = ? AND users.admin = 1', username)
        else:
            account = self.row('SELECT * FROM users WHERE username = ?', username)
        if self.check_password(f'account:{username.lower()}', account['password'] if account else None, password,
                               'Sign-in details did not match.', 'Too many failed sign-in attempts for this account.'):
            self.db.execute('UPDATE users SET password = ? WHERE id = ?', (password_digest(password), account['id']))
        self.start_session(account)
        return {'ok': True}

    def signup(self):
        """Creates learner accounts only. The owner account is made with --admin, never over the web."""
        self.limit_address()
        username, password = credentials(self.data)
        try:
            self.db.execute('INSERT INTO users(username,password,admin) VALUES (?,?,0)', (username, password_digest(password)))
        except sqlite3.IntegrityError as error:
            raise RequestError(409, 'That username is already in use.') from error
        account = self.row('SELECT * FROM users WHERE username = ?', username)
        self.record_event(account, 'signup')
        self.start_session(account)
        return {'ok': True, 'recoveryCode': save_recovery(self.db, account['id'])}

    def logout(self):
        """Always succeeds and clears the cookie, even when the session already expired."""
        self.db.execute('DELETE FROM sessions WHERE token = ?', (self.session,))
        self.cookie = ''
        return {'ok': True}

    # ---------- passwords and recovery ----------
    def replace_password(self, account, password, keep_session=''):
        """Other sessions and old recovery codes stop working, in case someone else learned them."""
        self.db.execute('UPDATE users SET password = ? WHERE id = ?', (password_digest(password), account['id']))
        self.db.execute('DELETE FROM sessions WHERE user_id = ? AND token <> ?', (account['id'], keep_session))
        self.db.execute('DELETE FROM account_recovery WHERE user_id = ?', (account['id'],))
        return {'ok': True} if account['admin'] else {'ok': True, 'recoveryCode': save_recovery(self.db, account['id'])}

    def confirm_password(self):
        """A stolen session must not be enough to change how an account is protected."""
        password = self.data.get('currentPassword')
        if not isinstance(password, str) or not password or len(password) > MAX_PASSWORD:
            raise RequestError(400, 'Enter your current password.')
        self.check_password(f"password:{self.user['id']}", self.user['password'], password,
                            'Your current password did not match.', 'Too many incorrect current passwords.')

    def change_password(self):
        password = new_password(self.data.get('newPassword'))
        if password == self.data.get('currentPassword'):
            raise RequestError(400, 'Choose a new password that differs from your current one.')
        self.confirm_password()
        return self.replace_password(self.user, password, self.session)

    def new_recovery_code(self):
        if self.user['admin']:
            raise RequestError(404, 'Page not found.')
        self.confirm_password()
        return {'ok': True, 'recoveryCode': save_recovery(self.db, self.user['id'])}

    def recover(self):
        """Sets a new password using a recovery code or a reset link. Either one works once."""
        self.limit_address()
        username, code = self.data.get('username'), self.data.get('code')
        if (not isinstance(username, str) or not username.strip() or len(username) > 254
                or not isinstance(code, str) or not code.strip() or len(code) > 100):
            raise RequestError(400, 'Enter your username and recovery code.')
        password = new_password(self.data.get('newPassword'))
        username, used = username.strip(), recovery_digest(code)
        account = self.row('SELECT users.* FROM account_recovery r JOIN users ON users.id = r.user_id '
                           'WHERE r.token = ? AND users.username = ? AND users.admin = 0 '
                           'AND (r.expires = 0 OR r.expires > ?)', used, username, int(time.time()))
        # Deleting first claims the code, so two requests racing with it cannot both succeed.
        if not account or not self.db.execute('DELETE FROM account_recovery WHERE token = ?', (used,)).rowcount:
            raise RequestError(401, 'That username and code did not match, or the code was already used or has expired.')
        result = self.replace_password(account, password)
        self.server.account_failures.clear(f'account:{username.lower()}')
        self.start_session(account)
        return result

    # ---------- deleting an account ----------
    def erase_learner(self, learner):
        """Erases a learner and everything about them. Callers make sure it is not the owner."""
        for table in PERSONAL_TABLES:
            self.db.execute(f'DELETE FROM {table} WHERE user_id = ?', (learner['id'],))
        self.db.execute('DELETE FROM users WHERE id = ? AND admin = 0', (learner['id'],))
        self.server.account_failures.clear(f"account:{learner['username'].lower()}")
        self.server.account_failures.clear(f"password:{learner['id']}")
        return {'ok': True}

    def delete_account(self):
        if self.user['admin']:
            raise RequestError(404, 'Page not found.')
        self.confirm_password()
        self.cookie = ''
        return self.erase_learner(self.user)

    # ---------- the learner's account ----------
    def get_account(self):
        user = self.user
        if user is None:
            self.cookie = '' if self.session else None
            return {'user': None}
        profile = self.row('SELECT display_name,birth_date FROM learner_profiles WHERE user_id = ?', user['id'])
        details = self.row('SELECT email,avatar FROM account_details WHERE user_id = ?', user['id'])
        recovery = self.row("SELECT 1 FROM account_recovery WHERE user_id = ? AND kind = 'code'", user['id'])
        current, longest = streaks(self.db.execute('SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', (user['id'],)))
        work = self.db.execute('SELECT activity,draft,status FROM work WHERE user_id = ?', (user['id'],))
        return {'user': {'username': user['username'], 'admin': bool(user['admin']),
                         'displayName': profile['display_name'] if profile else '',
                         'birthDate': profile['birth_date'] if profile else '',
                         'avatar': details['avatar'] if details else '',
                         'ownerEmail': details['email'] if details and user['admin'] else None,
                         'hasRecoveryCode': recovery is not None, 'currentStreak': current, 'longestStreak': longest},
                'work': {row['activity']: dict(row) for row in work}}

    def save_profile(self):
        name, birthday = profile_fields(self.data)
        self.db.execute('INSERT INTO learner_profiles(user_id,display_name,birth_date) VALUES (?,?,?) ON CONFLICT(user_id) '
                        'DO UPDATE SET display_name = excluded.display_name, birth_date = excluded.birth_date',
                        (self.user['id'], name, birthday))
        if self.user['admin'] and 'ownerEmail' in self.data:
            email = self.data['ownerEmail']
            self.db.execute('INSERT INTO account_details(user_id,email) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET email = excluded.email',
                            (self.user['id'], owner_email(email) if email != '' else None))
        return {'ok': True}

    def save_avatar(self):
        self.db.execute('INSERT INTO account_details(user_id,avatar) VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET avatar = excluded.avatar',
                        (self.user['id'], avatar_field(self.data.get('avatar'))))
        return {'ok': True}

    # ---------- lessons and saved work ----------
    def get_catalog(self):
        return self.server.course.catalog

    def get_lesson(self):
        lesson = self.server.course.lessons.get(self.parameter('day'))
        if lesson is None:
            raise RequestError(404, 'Lesson not found.')
        if not lesson['lesson']['free']:
            self.require_user()
        return lesson

    def check_work(self, data):
        if not isinstance(data, dict):
            raise RequestError(400, 'Invalid activity.')
        activity, draft, status = data.get('activity'), data.get('draft'), data.get('status', '')
        exercise = self.server.course.is_exercise(activity)
        if not exercise and activity != STATE_ACTIVITY:
            raise RequestError(400, 'Unknown activity.')
        if draft is not None and (not isinstance(draft, str) or len(draft) > MAX_CODE):
            raise RequestError(400, 'Drafts can contain up to 24,000 characters.')
        if status != '' and (status != 'passed' or not exercise):
            raise RequestError(400, 'Invalid completion status.')
        return activity, draft, status

    def save_work(self):
        """Without a draft or a status, the saved one stays as it is."""
        activity, draft, status = self.check_work(self.data)
        user_id = self.user['id']
        if status and not self.user['admin']:
            self.db.execute("""
                INSERT OR IGNORE INTO account_events(user_id,kind,occurred_at,activity) SELECT ?, 'completion', ?, ?
                WHERE NOT EXISTS (SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = ?)
            """, (user_id, int(time.time()), activity, user_id, activity, status))
        self.db.execute("""
            INSERT INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)
            ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
            status = COALESCE(NULLIF(excluded.status,''),work.status)
        """, (user_id, activity, draft, status, draft))
        if status:
            self.db.execute('INSERT OR IGNORE INTO learning_days(user_id,day) VALUES (?,?)', (user_id, utc_today().isoformat()))
        return {'ok': True}

    def import_work(self):
        """Brings in what a guest did before creating an account. Anything already saved is kept."""
        records = self.data.get('records')
        if not isinstance(records, list) or len(records) > 40:
            raise RequestError(400, 'Invalid set of activities.')
        for record in records:
            activity, draft, status = self.check_work(record)
            if activity not in self.server.course.free_activities:
                raise RequestError(403, 'Only progress from the free chapters can be imported.')
            self.db.execute("INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)",
                            (self.user['id'], activity, draft, status))
        return {'ok': True}

    # ---------- chapter quizzes ----------
    def open_quiz(self):
        day = self.parameter('day')
        quiz = self.server.course.quizzes.get(day)
        if quiz is None:
            raise RequestError(404, 'Quiz not found.')
        if not quiz['free']:
            self.require_user()
        return int(day), quiz['questions']

    def quiz_record(self, day):
        row = self.user and self.row('SELECT attempts,best_score AS bestScore,last_score AS lastScore FROM quiz_results '
                                     'WHERE user_id = ? AND day = ?', self.user['id'], day)
        return dict(row) if row else None

    def get_quiz(self):
        day, questions = self.open_quiz()
        return {'questions': [{'question': item['question'], 'choices': item['choices']} for item in questions],
                'record': self.quiz_record(day)}

    def grade_quiz(self):
        day, questions = self.open_quiz()
        answers = self.data.get('answers')
        if (not isinstance(answers, list) or len(answers) != len(questions)
                or any(type(answer) is not int or not 0 <= answer < 4 for answer in answers)):
            raise RequestError(400, 'Choose one answer for every question.')
        results = [{'correct': answer == item['correct'], 'correctIndex': item['correct'],
                    'explanation': item['explanation']} for answer, item in zip(answers, questions)]
        score = sum(result['correct'] for result in results)
        if self.user:
            self.db.execute("""
                INSERT INTO quiz_results(user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
                ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1,
                    best_score = max(quiz_results.best_score, excluded.best_score),
                    last_score = excluded.last_score, updated_at = excluded.updated_at
            """, (self.user['id'], day, score, score, int(time.time())))
        return {'score': score, 'results': results, 'record': self.quiz_record(day)}

    # ---------- getting stuck ----------
    def exercise(self):
        activity = self.data.get('activity')
        if not self.server.course.is_exercise(activity):
            raise RequestError(400, 'Unknown activity.')
        return activity

    def count_failure(self):
        """Counts wrong answers until the exercise is solved. The code itself is not stored."""
        user_id, activity = self.user['id'], self.exercise()
        self.db.execute("""
            INSERT INTO exercise_failures(user_id,activity) SELECT ?, ? WHERE NOT EXISTS (
                SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = 'passed')
            ON CONFLICT(user_id,activity) DO UPDATE SET failures = min(failures + 1, 1000)
        """, (user_id, activity, user_id, activity))
        return {'ok': True}

    def ask_for_help(self):
        activity, message, code = self.exercise(), self.data.get('message'), self.data.get('code', '')
        if not isinstance(message, str) or not message.strip() or len(message) > 1000:
            raise RequestError(400, 'Describe what’s confusing in up to 1,000 characters.')
        if not isinstance(code, str) or len(code) > MAX_CODE:
            raise RequestError(400, 'The code is too long to send.')
        now = int(time.time())
        recent = self.row('SELECT count(*) AS total FROM help_requests WHERE user_id = ? AND created_at > ?', self.user['id'], now - 86400)
        if recent['total'] >= HELP_REQUESTS_PER_DAY:
            raise RequestError(429, 'You’ve sent a lot of notes today. Try again tomorrow.')
        self.db.execute('INSERT INTO help_requests(user_id,activity,message,code,created_at) VALUES (?,?,?,?,?)',
                        (self.user['id'], activity, message.strip(), code, now))
        return {'ok': True}

    # ---------- certificate ----------
    def get_certificate(self):
        certificate = self.row('SELECT code,display_name AS displayName,issued_at AS issuedAt FROM certificates WHERE user_id = ?', self.user['id'])
        passed = {row['activity'] for row in self.db.execute("SELECT activity FROM work WHERE user_id = ? AND status = 'passed'", (self.user['id'],))}
        return {'eligible': certificate is not None or self.server.course.certificate_plan <= passed,
                'certificate': dict(certificate) if certificate else None}

    def issue_certificate(self):
        """A certificate keeps the name it was issued with."""
        status = self.get_certificate()
        if status['certificate']:
            return status
        if not status['eligible']:
            raise RequestError(409, 'Complete every lesson and the final project first.')
        profile = self.row('SELECT display_name FROM learner_profiles WHERE user_id = ?', self.user['id'])
        self.db.execute('INSERT INTO certificates(user_id,code,display_name,issued_at) VALUES (?,?,?,?) ON CONFLICT(user_id) DO NOTHING',
                        (self.user['id'], 'PPL-' + secrets.token_hex(8).upper(),
                         profile and profile['display_name'] or self.user['username'], int(time.time())))
        return self.get_certificate()

    # ---------- owner dashboard ----------
    def get_report(self):
        self.db.execute('BEGIN')   # every query below sees the same moment
        now, today = int(time.time()), utc_today()
        accounts = self.db.execute('''
            SELECT users.id, users.username, COALESCE(p.display_name,'') AS displayName,
                   COALESCE(p.last_login,0) AS lastLogin, COALESCE(p.sign_ins,0) AS signIns,
                   EXISTS(SELECT 1 FROM sessions WHERE user_id = users.id AND expires > ?) AS signedIn,
                   (COALESCE(p.last_login,0) >= ? OR EXISTS(
                       SELECT 1 FROM learning_days WHERE user_id = users.id AND day >= ?)) AS active,
                   (SELECT min(occurred_at) FROM account_events WHERE user_id = users.id AND kind = 'signup') AS createdAt,
                   (SELECT max(day) FROM learning_days WHERE user_id = users.id) AS lastStudyDay,
                   EXISTS(SELECT 1 FROM account_details WHERE user_id = users.id AND avatar <> '') AS hasAvatar,
                   (SELECT issued_at FROM certificates WHERE user_id = users.id) AS certificateIssuedAt
            FROM users LEFT JOIN learner_profiles p ON p.user_id = users.id
            WHERE users.admin = 0 ORDER BY lastLogin DESC, users.username
        ''', (now, now - 7 * 86400, (today - timedelta(days=6)).isoformat())).fetchall()
        passed = {account['id']: set() for account in accounts}
        for row in self.db.execute("SELECT user_id,activity FROM work JOIN users ON users.id = user_id WHERE admin = 0 AND status = 'passed'"):
            if self.server.course.is_exercise(row['activity']):
                passed[row['user_id']].add(row['activity'])

        lessons = [{'day': day, 'started': 0, 'completed': 0} for day, _ in self.server.course.plan]
        learners = []
        for account in accounts:
            activities, started, finished = passed[account['id']], [], []
            for lesson, (day, required) in zip(lessons, self.server.course.plan):
                if required & activities:
                    started.append(day)
                    lesson['started'] += 1
                if required <= activities:
                    finished.append(day)
                    lesson['completed'] += 1
            learner = dict(account)
            del learner['id']
            learners.append({**learner, **{name: bool(learner[name]) for name in ('signedIn', 'active', 'hasAvatar')},
                             'completedActivities': len(activities), 'completedDays': len(finished),
                             'completedDayNumbers': finished, 'startedDayNumbers': started,
                             'finalProjectComplete': self.server.course.catalog['finalProject'] in activities,
                             'certified': learner['certificateIssuedAt'] is not None})
        struggles = self.db.execute("""
            SELECT f.activity, COUNT(*) AS learners, SUM(f.failures) AS failures,
              SUM(CASE WHEN w.status = 'passed' THEN 0 ELSE 1 END) AS unsolved
            FROM exercise_failures f JOIN users ON users.id = f.user_id
            LEFT JOIN work w ON w.user_id = f.user_id AND w.activity = f.activity
            WHERE users.admin = 0 GROUP BY f.activity ORDER BY unsolved DESC, learners DESC, failures DESC LIMIT 15
        """)
        help_requests = self.db.execute("""
            SELECT h.id, users.username, h.activity, h.message, h.code, h.created_at AS createdAt
            FROM help_requests h JOIN users ON users.id = h.user_id
            WHERE h.resolved = 0 AND users.admin = 0 ORDER BY h.created_at DESC, h.id DESC LIMIT 50
        """)
        problems = self.db.execute('SELECT id, page, message, browser, total, last_seen AS lastSeen FROM site_problems '
                                   'ORDER BY last_seen DESC, id DESC LIMIT 30')
        return {'totalAccounts': len(learners), 'signedInAccounts': sum(learner['signedIn'] for learner in learners),
                'activeThisWeek': sum(learner['active'] for learner in learners),
                'totalSignIns': sum(learner['signIns'] for learner in learners),
                'certificatesIssued': sum(learner['certified'] for learner in learners),
                'learners': learners, 'lessons': lessons, 'trend': self.trend(today),
                'struggles': [dict(row) for row in struggles], 'helpRequests': [dict(row) for row in help_requests],
                'problems': [dict(row) for row in problems]}

    def trend(self, today):
        days = [(today - timedelta(days=offset)).isoformat() for offset in reversed(range(14))]
        series = {day: {'date': day, 'signIns': 0, 'newLearners': 0, 'completions': 0, 'activeLearners': 0} for day in days}
        fields = {'signup': 'newLearners', 'login': 'signIns', 'completion': 'completions'}
        for row in self.db.execute("""
            SELECT date(occurred_at,'unixepoch') AS day, kind, count(*) AS total
            FROM account_events JOIN users ON users.id = user_id
            WHERE admin = 0 AND date(occurred_at,'unixepoch') BETWEEN ? AND ? GROUP BY day, kind
        """, (days[0], days[-1])):
            series[row['day']][fields[row['kind']]] = row['total']
        for row in self.db.execute("""
            SELECT day, count(*) AS total FROM learning_days JOIN users ON users.id = user_id
            WHERE admin = 0 AND day BETWEEN ? AND ? GROUP BY day
        """, (days[0], days[-1])):
            series[row['day']]['activeLearners'] = row['total']
        return list(series.values())

    def get_picture(self):
        row = self.row("SELECT avatar FROM account_details JOIN users ON users.id = user_id "
                       "WHERE username = ? AND admin = 0 AND avatar <> ''", self.parameter('username'))
        if row is None:
            raise RequestError(404, 'Profile picture not found.')
        return base64.b64decode(row['avatar'].split(',', 1)[1])

    def find_learner(self):
        username = self.data.get('username')
        learner = isinstance(username, str) and self.row('SELECT id,username FROM users WHERE username = ? AND admin = 0', username)
        if not learner:
            raise RequestError(404, 'Learner not found.')
        return learner

    def delete_learner(self):
        return self.erase_learner(self.find_learner())

    def create_reset_link(self):
        """A reset link works once, for a day. Making another one cancels the first."""
        learner = self.find_learner()
        expires = int(time.time()) + 86400
        return {'username': learner['username'], 'code': save_recovery(self.db, learner['id'], 'reset', expires), 'expires': expires}

    def resolve_help(self):
        if type(self.data.get('id')) is not int:
            raise RequestError(400, 'Choose a help request.')
        self.db.execute('UPDATE help_requests SET resolved = 1 WHERE id = ?', (self.data['id'],))
        return {'ok': True}

    # ---------- pages that broke ----------
    def report_problem(self):
        page, message, browser = (value.strip()[:length] if isinstance(value := self.data.get(name), str) else ''
                                  for name, length in (('page', 60), ('message', 300), ('browser', 60)))
        if not message or not re.fullmatch(r'/[a-z0-9/-]*', page):
            raise RequestError(400, 'Describe the problem.')
        client = f'report:{self.client_address[0]}'
        if not self.server.client_reports.retry_after(client):
            self.server.client_reports.hit(client)
            self.db.execute(f"""
                INSERT INTO site_problems(page,message,browser,last_seen) SELECT ?,?,?,?
                WHERE (SELECT COUNT(*) FROM site_problems) < {MAX_PROBLEMS} OR EXISTS (SELECT 1 FROM site_problems WHERE page = ? AND message = ?)
                ON CONFLICT(page,message) DO UPDATE SET total = total + 1, browser = excluded.browser, last_seen = excluded.last_seen
            """, (page, message, browser, int(time.time()), page, message))
        return {'ok': True}

    def resolve_problem(self):
        """A fixed problem is deleted. If it happens again, it comes back."""
        if type(self.data.get('id')) is not int:
            raise RequestError(400, 'Choose a problem.')
        self.db.execute('DELETE FROM site_problems WHERE id = ?', (self.data['id'],))
        return {'ok': True}

    # Every address of the API, who may use it, and the method that answers it.
    # None: everyone, though a locked lesson or quiz still asks for an account.
    ROUTES = {
        'GET /api/catalog': (None, get_catalog),
        'GET /api/lesson': (None, get_lesson),
        'GET /api/quiz': (None, get_quiz),
        'POST /api/quiz': (None, grade_quiz),
        'GET /api/me': (None, get_account),
        'POST /api/login': (None, login),
        'POST /api/signup': (None, signup),
        'POST /api/recover': (None, recover),
        'POST /api/logout': (None, logout),
        'POST /api/profile': ('member', save_profile),
        'POST /api/avatar': ('member', save_avatar),
        'POST /api/password': ('member', change_password),
        'POST /api/recovery-code': ('member', new_recovery_code),
        'POST /api/delete-account': ('member', delete_account),
        'POST /api/save': ('member', save_work),
        'POST /api/import': ('member', import_work),
        'POST /api/attempt': ('member', count_failure),
        'POST /api/help': ('member', ask_for_help),
        'GET /api/certificate': ('member', get_certificate),
        'POST /api/certificate': ('member', issue_certificate),
        'GET /api/owner': ('owner', get_report),
        'GET /api/owner-picture': ('owner', get_picture),
        'POST /api/owner-reset': ('owner', create_reset_link),
        'POST /api/owner-delete': ('owner', delete_learner),
        'POST /api/owner-resolve': ('owner', resolve_help),
        'POST /api/problem': (None, report_problem),
        'POST /api/owner-problem': ('owner', resolve_problem),
    }


class Course:
    """The course content, and what can be looked up from it."""

    def __init__(self):
        self.catalog, self.lessons, self.quizzes = (
            json.loads((CURRICULUM / name).read_text(encoding='utf-8')) for name in ('catalog.json', 'lessons.json', 'quizzes.json'))
        lessons = self.catalog['lessons']

        def ids(lesson, optional=True):
            return {f"{lesson['day']}:{task['id']}" for task in lesson['tasks'] if optional or not task.get('optional')}

        self.exercises = set().union(*map(ids, lessons))
        self.free_activities = {STATE_ACTIVITY}.union(*(ids(lesson) for lesson in lessons if lesson['free']))
        # Bonus exercises are optional. The certificate covers the core paths.
        self.plan = [(lesson['day'], ids(lesson, optional=False)) for lesson in lessons]
        self.certificate_plan = set().union(*(ids(lesson, optional=False) for lesson in lessons if lesson.get('certificate')))

    def is_exercise(self, activity):
        return isinstance(activity, str) and activity in self.exercises


def make_server(database, host='127.0.0.1', port=0, secure=False):
    with closing(connect(database)) as db, db:
        db.execute('PRAGMA journal_mode = WAL')
        create_tables(db)
    server = ThreadingHTTPServer((host, port), Handler)
    server.database, server.secure, server.course = database, secure, Course()
    server.client_attempts = AttemptLimiter(limit=40, window=600)   # any auth request, per address
    server.client_reports = AttemptLimiter(limit=20, window=600)    # error reports, per address
    server.account_failures = AttemptLimiter(limit=8, window=900)   # failed passwords, per account
    return server


def backup_database(database, destination):
    source = database.resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(source, uri=True, timeout=10)) as db:
        with destination.open('xb'):
            pass
        try:
            with closing(sqlite3.connect(destination)) as snapshot:
                db.backup(snapshot)
        except sqlite3.Error:
            destination.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', '8000')))
    parser.add_argument('--database', type=Path, default=ROOT / 'practice.sqlite3')
    parser.add_argument('--admin', help='Provision the initial site owner and exit.')
    parser.add_argument('--owner-email', help='Update the existing owner’s sign-in email and password.')
    parser.add_argument('--backup', type=Path, help='Write a SQLite backup to a new file and exit.')
    parser.add_argument('--secure', action='store_true', help='Enable secure cookies behind HTTPS.')
    parser.add_argument('--open-browser', action='store_true', help='Open the lab in your browser.')
    args = parser.parse_args()
    if args.backup:
        backup_database(args.database, args.backup)
        print(f'Database backup written to {args.backup}')
        return
    if args.owner_email or args.admin:
        import getpass
        password = getpass.getpass('New owner password: ' if args.owner_email else 'New admin password: ')
        if getpass.getpass('Repeat the password: ') != password:
            parser.exit(1, 'The passwords did not match. Nothing was changed.\n')
        try:
            if args.owner_email:
                configure_owner_login(args.database, args.owner_email, password)
            else:
                provision_admin(args.database, args.admin, password)
        except (RequestError, ValueError) as error:
            parser.exit(1, f'{error}\n')
        print('Owner account saved.')
        return
    with make_server(args.database, args.host, args.port, args.secure) as server:
        url = f'http://{args.host}:{server.server_port}'
        print(f'Python Practice Lab is listening on {url}', flush=True)
        if args.open_browser:
            import webbrowser
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
