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
WEB = ROOT / 'web'
CURRICULUM = ROOT / 'curriculum'
SESSION_AGE = 30 * 24 * 3600
STATE_ACTIVITY = '0:state'   # one JSON record per learner: daily goal, XP history, review schedule, placement
STATIC = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css',
          '/learning.css': 'learning.css', '/course.css': 'course.css', '/course.js': 'course.js', '/stepper.js': 'stepper.js',
          '/errors.js': 'errors.js', '/analytics.js': 'analytics.js',
          '/runner.html': 'runner.html',
          '/runner.js': 'runner.js', '/python-worker.js': 'python-worker.js'}

SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, username TEXT COLLATE NOCASE UNIQUE NOT NULL,
    password TEXT NOT NULL, admin INTEGER DEFAULT 0, joined INTEGER DEFAULT 0
);
CREATE UNIQUE INDEX IF NOT EXISTS one_admin ON users(admin) WHERE admin = 1;
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS active_sessions ON sessions(user_id, expires);
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS work (
    user_id INTEGER NOT NULL REFERENCES users(id), activity TEXT NOT NULL,
    draft TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT '',
    class_status TEXT NOT NULL DEFAULT '', submitted TEXT NOT NULL DEFAULT '',
    PRIMARY KEY(user_id, activity)
);
CREATE TABLE IF NOT EXISTS learner_profiles (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    display_name TEXT NOT NULL DEFAULT '', birth_date TEXT NOT NULL DEFAULT '',
    last_login INTEGER NOT NULL DEFAULT 0, sign_ins INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS learning_days (
    user_id INTEGER NOT NULL REFERENCES users(id), day TEXT NOT NULL,
    PRIMARY KEY(user_id, day)
);
CREATE TABLE IF NOT EXISTS certificates (
    user_id INTEGER PRIMARY KEY REFERENCES users(id), code TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL, issued_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS account_details (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    email TEXT COLLATE NOCASE UNIQUE,
    avatar TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS account_events (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    kind TEXT NOT NULL CHECK(kind IN ('signup','login','completion')),
    occurred_at INTEGER NOT NULL,
    activity TEXT
);
CREATE INDEX IF NOT EXISTS account_events_by_time ON account_events(occurred_at, kind);
CREATE INDEX IF NOT EXISTS account_events_by_account ON account_events(user_id, kind, occurred_at);
CREATE UNIQUE INDEX IF NOT EXISTS account_events_first_completion ON account_events(user_id, activity)
    WHERE kind='completion';
CREATE INDEX IF NOT EXISTS learning_days_by_date ON learning_days(day, user_id);
CREATE TABLE IF NOT EXISTS quiz_results (
    user_id INTEGER NOT NULL REFERENCES users(id),
    day INTEGER NOT NULL CHECK(day > 0),
    attempts INTEGER NOT NULL CHECK(attempts > 0),
    best_score INTEGER NOT NULL CHECK(best_score BETWEEN 0 AND 15),
    last_score INTEGER NOT NULL CHECK(last_score BETWEEN 0 AND 15),
    updated_at INTEGER NOT NULL,
    PRIMARY KEY(user_id, day)
);
CREATE TABLE IF NOT EXISTS account_recovery (
    user_id INTEGER NOT NULL REFERENCES users(id),
    kind TEXT NOT NULL CHECK(kind IN ('code','reset')),
    token TEXT NOT NULL UNIQUE,
    expires INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(user_id, kind)
);
CREATE TABLE IF NOT EXISTS exercise_failures (
    user_id INTEGER NOT NULL REFERENCES users(id), activity TEXT NOT NULL,
    failures INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY(user_id, activity)
);
CREATE TABLE IF NOT EXISTS help_requests (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), activity TEXT NOT NULL,
    message TEXT NOT NULL, code TEXT NOT NULL DEFAULT '', created_at INTEGER NOT NULL,
    resolved INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS help_requests_open ON help_requests(resolved, created_at);
CREATE INDEX IF NOT EXISTS help_requests_by_account ON help_requests(user_id, created_at);
'''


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
MAX_PASSWORD = 128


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
RESET_LINK_SECONDS = 24 * 3600
HELP_REQUESTS_PER_DAY = 20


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


def credentials(data, allow_email=False):
    """Validate a new account (or owner email setup). Sign-in uses login_fields()."""
    username, password = data.get('username'), data.get('password')
    username = username.strip() if isinstance(username, str) else username
    if allow_email and isinstance(username, str) and '@' in username:
        username = owner_email(username)
    elif not isinstance(username, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{3,30}', username):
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


def valid_completions(rows, activities):
    return {row['activity'] for row in rows
            if row['activity'] in activities
            and row['status'] == ('passed' if activities[row['activity']] == 'python' else 'recorded')}


def connect(path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def provision_admin(path, username, password):
    credentials({'username': username, 'password': password})
    with closing(connect(path)) as db, db:
        db.executescript(SCHEMA)
        existing = db.execute('SELECT username FROM users WHERE admin = 1').fetchone()
        if existing and existing['username'].lower() != username.lower():
            raise ValueError('An administrator already exists.')
        db.execute('INSERT OR IGNORE INTO users(username,password,admin) VALUES (?,?,1)',
                   (username, password_digest(password)))
        if not db.execute('SELECT 1 FROM users WHERE username = ? AND admin = 1', (username,)).fetchone():
            raise ValueError('Choose an administrator username that is unused.')


def configure_owner_login(path, email, password):
    email = owner_email(email)
    credentials({'username': email, 'password': password}, allow_email=True)
    with closing(connect(path)) as db, db:
        db.executescript(SCHEMA)
        owner = db.execute('SELECT id FROM users WHERE admin = 1').fetchone()
        if owner is None:
            raise ValueError('Create the owner account before changing its sign-in email.')
        db.execute('INSERT INTO account_details(user_id,email) VALUES (?,?) '
                   'ON CONFLICT(user_id) DO UPDATE SET email = excluded.email', (owner['id'], email))
        db.execute('UPDATE users SET password = ? WHERE id = ?', (password_digest(password), owner['id']))
        db.execute('DELETE FROM sessions WHERE user_id = ?', (owner['id'],))


class Handler(BaseHTTPRequestHandler):
    # A client that sends a short body (or stalls) can no longer hold a thread forever.
    timeout = 30

    def respond(self, status, body, content_type, cookie=None, headers=None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        if cookie is not None:
            max_age = SESSION_AGE if cookie else 0
            secure = '; Secure' if self.server.secure else ''
            self.send_header('Set-Cookie', f'pythonlab={cookie}; Path=/; Max-Age={max_age}; HttpOnly; SameSite=Strict{secure}')
        path = urlsplit(self.path).path
        if path == '/runner.html':
            self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'self' https://cdn.jsdelivr.net 'wasm-unsafe-eval'; worker-src blob:; connect-src https://cdn.jsdelivr.net; base-uri 'none'")
        elif path == '/api/owner-picture':
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        elif path == '/':
            self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def reply(self, data, status=200, cookie=None, headers=None):
        self.respond(status, json.dumps(data).encode(), 'application/json; charset=utf-8', cookie, headers)

    def read_object(self):
        if self.headers.get_content_type() != 'application/json':
            raise RequestError(415, 'Send JSON.')
        if self.headers.get('Sec-Fetch-Site') in ('cross-site', 'same-site'):
            raise RequestError(403, 'Open this page directly before trying again.')
        origin = self.headers.get('Origin')
        if origin and (origin == 'null' or urlsplit(origin).netloc != self.headers.get('Host')):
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

    def session(self, db):
        cookie = SimpleCookie(self.headers.get('Cookie', ''))
        token = cookie.get('pythonlab')
        if not token:
            return None, ''
        digest = token_digest(token.value)
        user = db.execute('SELECT users.* FROM sessions JOIN users ON users.id = sessions.user_id '
                          'WHERE token = ? AND expires > ?', (digest, int(time.time()))).fetchone()
        return user, digest

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/favicon.ico':
            self.respond(204, b'', 'image/x-icon')
            return
        if path in STATIC:
            asset = WEB / STATIC[path]
            content_type = mimetypes.guess_type(asset.name)[0] or 'application/octet-stream'
            self.respond(200, asset.read_bytes(), content_type + '; charset=utf-8')
            return
        self.handle_api(path)

    def do_POST(self):
        self.handle_api(urlsplit(self.path).path)

    def handle_api(self, path):
        try:
            with closing(connect(self.server.database)) as db, db:
                user, session = self.session(db)
                if self.command == 'GET' and path == '/api/owner-picture':
                    self.require(user, admin=True)
                    names = parse_qs(urlsplit(self.path).query).get('username', [])
                    row = db.execute("""
                        SELECT avatar FROM account_details JOIN users ON users.id = account_details.user_id
                        WHERE username = ? AND users.admin = 0 AND avatar <> ''
                    """, (names[0],)).fetchone() if len(names) == 1 else None
                    if row is None:
                        raise RequestError(404, 'Profile picture not found.')
                    self.respond(200, base64.b64decode(row['avatar'].split(',', 1)[1]), 'image/jpeg')
                    return
                elif self.command == 'GET':
                    result = self.get_api(path, db, user)
                    # A cookie for an expired or revoked session is cleared rather than resent forever.
                    token = '' if session and user is None else None
                else:
                    result, token = self.post_api(path, db, user, session, self.read_object())
            self.reply(result, cookie=token)
        except RequestError as error:
            body = {'error': str(error)}
            if error.code:
                body['code'] = error.code
            headers = {'Retry-After': str(error.retry_after)} if error.retry_after else None
            # An expired session also clears its cookie, so the browser stops sending it.
            cookie = '' if error.code == 'signin_required' and 'pythonlab=' in self.headers.get('Cookie', '') else None
            self.reply(body, error.status, cookie, headers)
        except sqlite3.DatabaseError:
            self.log_error('Database operation failed')
            self.reply({'error': 'The database is busy. Try again.'}, 503)

    @staticmethod
    def require(user, admin=False):
        if user is None:
            raise RequestError(401, 'Sign in first.', code='signin_required')
        if admin and not user['admin']:
            # Learners get the same answer as for any address that does not exist.
            raise RequestError(404, 'Page not found.')

    def get_api(self, path, db, user):
        if path == '/api/catalog':
            return self.server.catalog
        if path == '/api/quiz':
            day, questions = self.quiz_for(user)
            return {'questions': [{'question': item['question'], 'choices': item['choices']} for item in questions],
                    'record': self.quiz_record(db, user, day)}
        if path == '/api/lesson':
            query = parse_qs(urlsplit(self.path).query)
            days = query.get('day', [])
            lesson = self.server.lessons.get(days[0]) if len(days) == 1 else None
            if lesson is None:
                raise RequestError(404, 'Lesson not found.')
            if not lesson['lesson']['free']:
                self.require(user)
            return lesson
        if path == '/api/me':
            return {'user': self.public_user(db, user), 'work': self.work(db, user)} if user else {'user': None}
        if path == '/api/work':
            self.require(user)
            return self.work(db, user)
        if path == '/api/owner':
            self.require(user, admin=True)
            db.execute('BEGIN')
            return self.owner_metrics(db)
        if path == '/api/certificate':
            self.require(user)
            return self.certificate(db, user)
        raise RequestError(404, 'Page not found.')

    @staticmethod
    def work(db, user):
        rows = db.execute('SELECT activity,draft,status FROM work WHERE user_id = ?', (user['id'],))
        return {row['activity']: dict(row) for row in rows}

    def quiz_for(self, user):
        days = parse_qs(urlsplit(self.path).query).get('day', [])
        quiz = self.server.quizzes.get(days[0]) if len(days) == 1 else None
        if quiz is None:
            raise RequestError(404, 'Quiz not found.')
        if not quiz['free']:
            self.require(user)
        return int(days[0]), quiz['questions']

    @staticmethod
    def quiz_record(db, user, day):
        if user is None:
            return None
        row = db.execute('SELECT attempts,best_score AS bestScore,last_score AS lastScore FROM quiz_results '
                         'WHERE user_id = ? AND day = ?', (user['id'], day)).fetchone()
        return dict(row) if row else None

    def grade_quiz(self, db, user, data):
        day, questions = self.quiz_for(user)
        answers = data.get('answers')
        if (not isinstance(answers, list) or len(answers) != len(questions)
                or any(type(answer) is not int or not 0 <= answer < 4 for answer in answers)):
            raise RequestError(400, 'Choose one answer for every question.')
        results = [{'correct': answer == item['correct'], 'correctIndex': item['correct'],
                    'explanation': item['explanation']} for answer, item in zip(answers, questions)]
        score = sum(result['correct'] for result in results)
        if user:
            db.execute("""
                INSERT INTO quiz_results (user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
                ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1,
                    best_score = max(quiz_results.best_score, excluded.best_score),
                    last_score = excluded.last_score, updated_at = excluded.updated_at
            """, (user['id'], day, score, score, int(time.time())))
        return {'score': score, 'results': results, 'record': self.quiz_record(db, user, day)}

    @staticmethod
    def profile(db, user_id):
        row = db.execute('SELECT display_name,birth_date FROM learner_profiles WHERE user_id = ?', (user_id,)).fetchone()
        return row or {'display_name': '', 'birth_date': ''}

    def public_user(self, db, user):
        profile = self.profile(db, user['id'])
        details = db.execute('SELECT email,avatar FROM account_details WHERE user_id = ?', (user['id'],)).fetchone()
        recovery = db.execute("SELECT 1 FROM account_recovery WHERE user_id = ? AND kind = 'code'", (user['id'],)).fetchone()
        current, longest = streaks(db.execute('SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', (user['id'],)))
        return {'username': user['username'], 'admin': bool(user['admin']),
                'displayName': profile['display_name'], 'birthDate': profile['birth_date'],
                'hasRecoveryCode': recovery is not None, 'currentStreak': current, 'longestStreak': longest,
                'avatar': details['avatar'] if details else '',
                'ownerEmail': details['email'] if details and user['admin'] else None}

    def owner_metrics(self, db):
        now = int(time.time())
        today = datetime.fromtimestamp(now, timezone.utc).date()
        rows = db.execute('''
            SELECT users.id,users.username,COALESCE(learner_profiles.display_name,'') AS display_name,
                   COALESCE(learner_profiles.last_login,0) AS last_login,COALESCE(learner_profiles.sign_ins,0) AS sign_ins,
                   EXISTS(SELECT 1 FROM sessions WHERE user_id = users.id AND expires > ?) AS signed_in,
                   (SELECT max(day) FROM learning_days WHERE user_id = users.id) AS last_study,
                   (SELECT min(occurred_at) FROM account_events WHERE user_id = users.id AND kind = 'signup') AS created_at,
                   EXISTS(SELECT 1 FROM account_details WHERE user_id = users.id AND avatar <> '') AS has_avatar,
                   certificates.issued_at AS certificate_at
            FROM users LEFT JOIN learner_profiles ON learner_profiles.user_id = users.id
            LEFT JOIN certificates ON certificates.user_id = users.id
            WHERE users.admin = 0 ORDER BY last_login DESC,users.username
        ''', (now,))
        completed = {}
        for row in db.execute("""
            SELECT work.user_id,activity,status FROM work JOIN users ON users.id = work.user_id
            WHERE users.admin = 0 AND status IN ('passed','recorded')
        """):
            completed.setdefault(row['user_id'], []).append(row)

        lesson_counts = [{'day': lesson['day'], 'started': 0, 'completed': 0} for lesson in self.server.course]
        totals = {'totalAccounts': 0, 'signedInAccounts': 0, 'activeThisWeek': 0,
                  'totalSignIns': 0, 'certificatesIssued': 0, 'learners': [], 'lessons': lesson_counts}
        week_start = (today - timedelta(days=6)).isoformat()
        final_project = self.server.catalog['finalProject']
        for row in rows:
            activities = valid_completions(completed.get(row['id'], ()), self.server.activities)
            started, finished = [], []
            for lesson_count, required in zip(lesson_counts, self.server.review_groups):
                if required & activities:
                    started.append(lesson_count['day'])
                    lesson_count['started'] += 1
                if required <= activities:
                    finished.append(lesson_count['day'])
                    lesson_count['completed'] += 1
            active = row['last_login'] >= now - 7 * 86400 or bool(row['last_study'] and row['last_study'] >= week_start)
            certified = row['certificate_at'] is not None
            totals['totalAccounts'] += 1
            totals['signedInAccounts'] += row['signed_in']
            totals['activeThisWeek'] += active
            totals['totalSignIns'] += row['sign_ins']
            totals['certificatesIssued'] += certified
            totals['learners'].append({'username': row['username'], 'displayName': row['display_name'],
                                       'lastLogin': row['last_login'], 'signIns': row['sign_ins'],
                                       'completedDays': len(finished), 'certified': certified,
                                       'signedIn': bool(row['signed_in']), 'active': active,
                                       'createdAt': row['created_at'], 'lastStudyDay': row['last_study'],
                                       'completedActivities': len(activities), 'completedDayNumbers': finished,
                                       'startedDayNumbers': started, 'finalProjectComplete': final_project in activities,
                                       'certificateIssuedAt': row['certificate_at'], 'hasAvatar': bool(row['has_avatar'])})
        totals['trend'] = self.owner_trend(db, today)
        totals['struggles'] = [dict(row) for row in db.execute("""
            SELECT f.activity, COUNT(*) AS learners, SUM(f.failures) AS failures,
              SUM(CASE WHEN w.status IN ('passed','recorded') THEN 0 ELSE 1 END) AS unsolved
            FROM exercise_failures f JOIN users ON users.id = f.user_id
            LEFT JOIN work w ON w.user_id = f.user_id AND w.activity = f.activity
            WHERE users.admin = 0 GROUP BY f.activity ORDER BY unsolved DESC, learners DESC, failures DESC LIMIT 15
        """)]
        totals['helpRequests'] = [dict(row) for row in db.execute("""
            SELECT h.id, users.username, h.activity, h.message, h.code, h.created_at AS createdAt
            FROM help_requests h JOIN users ON users.id = h.user_id
            WHERE h.resolved = 0 AND users.admin = 0 ORDER BY h.created_at DESC, h.id DESC LIMIT 50
        """)]
        return totals

    @staticmethod
    def owner_trend(db, today):
        first = today - timedelta(days=13)
        series = {}
        for offset in range(14):
            label = (first + timedelta(days=offset)).isoformat()
            series[label] = {'date': label, 'signIns': 0, 'newLearners': 0, 'completions': 0, 'activeLearners': 0}
        start = int(datetime.combine(first, datetime.min.time(), timezone.utc).timestamp())
        end = start + 14 * 86400
        labels = {'signup': 'newLearners', 'login': 'signIns', 'completion': 'completions'}
        for row in db.execute("""
            SELECT date(e.occurred_at,'unixepoch') AS day, e.kind, count(*) AS total
            FROM account_events e JOIN users u ON u.id = e.user_id
            WHERE u.admin = 0 AND e.occurred_at >= ? AND e.occurred_at < ?
            GROUP BY day,e.kind
        """, (start, end)):
            series[row['day']][labels[row['kind']]] = row['total']
        for row in db.execute("""
            SELECT d.day,count(*) AS total FROM learning_days d JOIN users u ON u.id = d.user_id
            WHERE u.admin = 0 AND d.day BETWEEN ? AND ? GROUP BY d.day
        """, (first.isoformat(), today.isoformat())):
            series[row['day']]['activeLearners'] = row['total']
        return list(series.values())

    def certificate(self, db, user, issue=False):
        user_id = user['id']
        progress = valid_completions(db.execute('SELECT activity,status FROM work WHERE user_id = ?', (user_id,)),
                                     self.server.activities)
        eligible = bool(self.server.required_reviews) and self.server.required_reviews <= progress
        lookup = 'SELECT code,display_name AS displayName,issued_at AS issuedAt FROM certificates WHERE user_id = ?'
        row = db.execute(lookup, (user_id,)).fetchone()
        if issue and row is None:
            if not eligible:
                raise RequestError(409, 'Finish the required exercises and final project before claiming a certificate.')
            name = self.profile(db, user_id)['display_name'] or user['username']
            db.execute('INSERT INTO certificates(user_id,code,display_name,issued_at) VALUES (?,?,?,?) '
                       'ON CONFLICT(user_id) DO NOTHING', (user_id, secrets.token_hex(12), name, int(time.time())))
            row = db.execute(lookup, (user_id,)).fetchone()
        return {'eligible': eligible, 'certificate': dict(row) if row else None}

    def post_api(self, path, db, user, session, data):
        if path == '/api/quiz':
            return self.grade_quiz(db, user, data), None
        if path in ('/api/signup', '/api/login', '/api/recover'):
            return self.authenticate(path, db, session, data)
        if path == '/api/logout':
            # Signing out always succeeds and always clears the cookie, even when the
            # session has already expired, so nobody is stuck "signed in" in the UI.
            if session:
                db.execute('DELETE FROM sessions WHERE token = ?', (session,))
            return {'ok': True}, ''
        if path not in ('/api/profile', '/api/avatar', '/api/password', '/api/recovery-code', '/api/owner-reset',
                        '/api/owner-resolve', '/api/attempt', '/api/help', '/api/certificate', '/api/save', '/api/import'):
            raise RequestError(404, 'Page not found.')
        self.require(user)
        if path == '/api/profile':
            name, birthday = profile_fields(data)
            if user['admin'] and 'ownerEmail' in data:
                email = owner_email(data['ownerEmail']) if data['ownerEmail'] != '' else None
                db.execute('INSERT INTO account_details(user_id,email) VALUES (?,?) '
                           'ON CONFLICT(user_id) DO UPDATE SET email = excluded.email', (user['id'], email))
            db.execute('INSERT INTO learner_profiles(user_id,display_name,birth_date) VALUES (?,?,?) '
                       'ON CONFLICT(user_id) DO UPDATE SET display_name = excluded.display_name,birth_date = excluded.birth_date',
                       (user['id'], name, birthday))
            return {'ok': True}, None
        if path == '/api/avatar':
            avatar = avatar_field(data.get('avatar'))
            db.execute('INSERT INTO account_details(user_id,avatar) VALUES (?,?) '
                       'ON CONFLICT(user_id) DO UPDATE SET avatar = excluded.avatar', (user['id'], avatar))
            return {'ok': True}, None
        if path == '/api/password':
            new = new_password(data.get('newPassword'))
            if new == data.get('currentPassword'):
                raise RequestError(400, 'Choose a new password that differs from your current one.')
            self.confirm_password(user, data.get('currentPassword'))
            result = db.execute('UPDATE users SET password = ? WHERE id = ? AND password = ?',
                                (password_digest(new), user['id'], user['password']))
            if not result.rowcount:
                raise RequestError(409, 'Your password changed. Sign in again and retry.')
            db.execute('DELETE FROM sessions WHERE user_id = ? AND token <> ?', (user['id'], session))
            # The old recovery code stops working too, in case someone else learned the old password.
            db.execute('DELETE FROM account_recovery WHERE user_id = ?', (user['id'],))
            if user['admin']:
                return {'ok': True}, None
            return {'ok': True, 'recoveryCode': save_recovery(db, user['id'])}, None
        if path == '/api/recovery-code':
            if user['admin']:
                raise RequestError(404, 'Page not found.')
            self.confirm_password(user, data.get('currentPassword'))
            return {'ok': True, 'recoveryCode': save_recovery(db, user['id'])}, None
        if path == '/api/owner-resolve':
            self.require(user, admin=True)
            if type(data.get('id')) is not int:
                raise RequestError(400, 'Choose a help request.')
            db.execute('UPDATE help_requests SET resolved = 1 WHERE id = ?', (data['id'],))
            return {'ok': True}, None
        if path in ('/api/attempt', '/api/help'):
            activity = data.get('activity')
            if not isinstance(activity, str) or self.server.activities.get(activity) != 'python':
                raise RequestError(400, 'Unknown activity.')
            if path == '/api/attempt':
                # Counts wrong answers until the exercise is solved. The code itself is not stored.
                db.execute("""
                    INSERT INTO exercise_failures(user_id,activity) SELECT ?, ? WHERE NOT EXISTS (
                        SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = 'passed')
                    ON CONFLICT(user_id,activity) DO UPDATE SET failures = min(failures + 1, 1000)
                """, (user['id'], activity, user['id'], activity))
            else:
                self.ask_for_help(db, user, activity, data)
            return {'ok': True}, None
        if path == '/api/owner-reset':
            self.require(user, admin=True)
            username = data.get('username')
            learner = db.execute('SELECT id,username FROM users WHERE username = ? AND admin = 0',
                                 (username,)).fetchone() if isinstance(username, str) else None
            if learner is None:
                raise RequestError(404, 'Learner not found.')
            expires = int(time.time()) + RESET_LINK_SECONDS
            return {'username': learner['username'], 'code': save_recovery(db, learner['id'], 'reset', expires),
                    'expires': expires}, None
        if path == '/api/certificate':
            return self.certificate(db, user, issue=True), None
        records = data.get('records') if path == '/api/import' else [data]
        if not isinstance(records, list) or len(records) > 40:
            raise RequestError(400, 'Invalid set of activities.')
        for record in records:
            self.save_work(db, user, path, record)
        return {'ok': True}, None

    @staticmethod
    def ask_for_help(db, user, activity, data):
        message, code = data.get('message'), data.get('code', '')
        if not isinstance(message, str) or not message.strip() or len(message) > 1000:
            raise RequestError(400, 'Describe what’s confusing in up to 1,000 characters.')
        if not isinstance(code, str) or len(code) > 24000:
            raise RequestError(400, 'The code is too long to send.')
        now = int(time.time())
        recent = db.execute('SELECT count(*) FROM help_requests WHERE user_id = ? AND created_at > ?',
                            (user['id'], now - 86400)).fetchone()[0]
        if recent >= HELP_REQUESTS_PER_DAY:
            raise RequestError(429, 'You’ve sent a lot of notes today. Try again tomorrow.')
        db.execute('INSERT INTO help_requests(user_id,activity,message,code,created_at) VALUES (?,?,?,?,?)',
                   (user['id'], activity, message.strip(), code, now))

    def confirm_password(self, user, password):
        """A stolen session must not be enough to change how an account is protected,
        and must not allow unlimited guesses at the password either."""
        if not isinstance(password, str) or not password or len(password) > MAX_PASSWORD:
            raise RequestError(400, 'Enter your current password.')
        limiter_key = f"password:{user['id']}"
        wait = self.server.account_failures.retry_after(limiter_key)
        if wait:
            raise too_many(wait, 'Too many incorrect current passwords.')
        if not verify_password(user['password'], password)[0]:
            self.server.account_failures.hit(limiter_key)
            raise RequestError(401, 'Your current password did not match.')
        self.server.account_failures.clear(limiter_key)

    def recover(self, db, data):
        """Set a new password using a learner's recovery code or a reset link from the owner.
        Either one works once: success replaces the code and signs the account out everywhere else."""
        username, code = data.get('username'), data.get('code')
        if (not isinstance(username, str) or not username.strip() or len(username) > 254
                or not isinstance(code, str) or not code.strip() or len(code) > 100):
            raise RequestError(400, 'Enter your username and recovery code.')
        password = new_password(data.get('newPassword'))
        username = username.strip()
        used = recovery_digest(code)
        account = db.execute('SELECT users.* FROM account_recovery r JOIN users ON users.id = r.user_id '
                             'WHERE r.token = ? AND users.username = ? AND users.admin = 0 '
                             'AND (r.expires = 0 OR r.expires > ?)', (used, username, int(time.time()))).fetchone()
        # Deleting first claims the code, so two requests racing with it cannot both succeed.
        if not account or not db.execute('DELETE FROM account_recovery WHERE token = ?', (used,)).rowcount:
            raise RequestError(401, 'That username and code did not match, or the code was already used or has expired.')
        db.execute('DELETE FROM account_recovery WHERE user_id = ?', (account['id'],))
        db.execute('UPDATE users SET password = ? WHERE id = ?', (password_digest(password), account['id']))
        db.execute('DELETE FROM sessions WHERE user_id = ?', (account['id'],))
        self.server.account_failures.clear(f'account:{username.lower()}')
        return account, save_recovery(db, account['id'])

    def authenticate(self, path, db, session, data):
        """Sign in, create a learner account, or recover one; then start a session.
        The owner account is made with --admin, never over the web."""
        client = f'ip:{self.client_address[0]}'
        wait = self.server.client_attempts.retry_after(client)
        if wait:
            raise too_many(wait, 'Too many sign-in attempts from this device.')
        self.server.client_attempts.hit(client)
        reply = {'ok': True}

        if path == '/api/login':
            username, password = login_fields(data)
            # Throttle by account as well as by address, so one account cannot be guessed
            # at from many addresses. Unknown names are throttled the same way.
            account_key = f'account:{username.lower()}'
            wait = self.server.account_failures.retry_after(account_key)
            if wait:
                raise too_many(wait, 'Too many failed sign-in attempts for this account.')
            if '@' in username:
                account = db.execute('SELECT users.* FROM users JOIN account_details ON users.id = account_details.user_id '
                                     'WHERE account_details.email = ? AND users.admin = 1', (username,)).fetchone()
            else:
                account = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            matches, upgrade = verify_password(account['password'] if account else None, password)
            if not account or not matches:
                self.server.account_failures.hit(account_key)
                raise RequestError(401, 'Sign-in details did not match.')
            self.server.account_failures.clear(account_key)
            if upgrade:
                db.execute('UPDATE users SET password = ? WHERE id = ? AND password = ?',
                           (password_digest(password), account['id'], account['password']))
        elif path == '/api/recover':
            account, reply['recoveryCode'] = self.recover(db, data)
        else:
            username, password = credentials(data)
            try:
                cursor = db.execute('INSERT INTO users(username,password,admin) VALUES (?,?,0)',
                                    (username, password_digest(password)))
            except sqlite3.IntegrityError as error:
                raise RequestError(409, 'That username is already in use.') from error
            account = db.execute('SELECT * FROM users WHERE id = ?', (cursor.lastrowid,)).fetchone()
            reply['recoveryCode'] = save_recovery(db, account['id'])

        token = secrets.token_urlsafe(32)
        now = int(time.time())
        # Drop the previous session (prevents session fixation) and any expired ones.
        db.execute('DELETE FROM sessions WHERE expires <= ? OR token = ?', (now, session))
        db.execute('INSERT INTO sessions VALUES (?,?,?)', (token_digest(token), account['id'], now + SESSION_AGE))
        db.execute('INSERT INTO learner_profiles(user_id,last_login,sign_ins) VALUES (?,?,1) '
                   'ON CONFLICT(user_id) DO UPDATE SET last_login = excluded.last_login,sign_ins = sign_ins + 1',
                   (account['id'], now))
        if not account['admin']:
            if path == '/api/signup':
                db.execute("INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,'signup',?)", (account['id'], now))
            db.execute("INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,'login',?)", (account['id'], now))
        return reply, token

    def save_work(self, db, user, path, data):
        if not isinstance(data, dict):
            raise RequestError(400, 'Invalid activity.')
        activity = data.get('activity')
        if not isinstance(activity, str) or activity not in self.server.activities:
            raise RequestError(400, 'Unknown activity.')
        if path == '/api/import' and activity not in self.server.free_activities:
            raise RequestError(403, 'Only progress from the free chapters can be imported.')
        draft = data.get('draft')
        status = data.get('status', '')
        if draft is not None and (not isinstance(draft, str) or len(draft) > 24000):
            raise RequestError(400, 'Drafts can contain up to 24,000 characters.')
        kind = self.server.activities[activity]
        allowed = ('', 'passed') if kind == 'python' else ('',) if kind == 'state' else ('', 'recorded')
        if status not in allowed:
            raise RequestError(400, 'Invalid completion status.')
        if status == 'recorded' and (not isinstance(draft, str) or not draft.strip()):
            raise RequestError(400, 'Record your verification before marking this activity complete.')
        values = (user['id'], activity, draft, status)
        if path == '/api/import':
            db.execute("INSERT OR IGNORE INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)", values)
            return
        if status and not user['admin']:
            db.execute("""
                INSERT OR IGNORE INTO account_events(user_id,kind,occurred_at,activity)
                SELECT ?, 'completion', ?, ?
                WHERE NOT EXISTS (SELECT 1 FROM work WHERE user_id = ? AND activity = ? AND status = ?)
            """, (user['id'], int(time.time()), activity, user['id'], activity, status))
        db.execute("""
            INSERT INTO work(user_id,activity,draft,status) VALUES (?,?,COALESCE(?,''),?)
            ON CONFLICT(user_id,activity) DO UPDATE SET draft = COALESCE(?,work.draft),
            status = COALESCE(NULLIF(excluded.status,''),work.status)
        """, (*values, draft))
        if status:
            db.execute('INSERT OR IGNORE INTO learning_days(user_id,day) VALUES (?,?)', (user['id'], utc_today().isoformat()))


def make_server(database, host='127.0.0.1', port=0, secure=False):
    with closing(connect(database)) as db, db:
        db.execute('PRAGMA journal_mode = WAL')
        db.executescript(SCHEMA)
    catalog = json.loads((CURRICULUM / 'catalog.json').read_text(encoding='utf-8'))
    lessons = json.loads((CURRICULUM / 'lessons.json').read_text(encoding='utf-8'))
    quizzes = json.loads((CURRICULUM / 'quizzes.json').read_text(encoding='utf-8'))
    course = catalog['lessons']
    server = ThreadingHTTPServer((host, port), Handler)
    server.database, server.secure = database, secure
    server.catalog, server.lessons = catalog, lessons
    server.quizzes = quizzes
    server.client_attempts = AttemptLimiter(limit=40, window=600)   # any auth request, per address
    server.account_failures = AttemptLimiter(limit=8, window=900)   # failed passwords, per account
    server.course = course
    server.activities = {f"{lesson['day']}:{task['id']}": task['kind'] for lesson in course for task in lesson['tasks']}
    server.activities[STATE_ACTIVITY] = 'state'
    server.free_activities = {STATE_ACTIVITY} | {f"{lesson['day']}:{task['id']}" for lesson in course
                                                 if lesson['free'] for task in lesson['tasks']}
    # A lesson is complete when its required exercises pass; bonus challenges are optional.
    server.review_groups = [{f"{lesson['day']}:{task['id']}" for task in lesson['tasks'] if not task.get('optional')}
                            for lesson in course]
    # The certificate covers the core career path (Fundamentals, Intermediate, Professional).
    server.required_reviews = set().union(*(group for lesson, group in zip(course, server.review_groups)
                                            if lesson.get('certificate')))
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
