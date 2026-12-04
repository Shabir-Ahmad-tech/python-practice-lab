"""Serve the course and its private classroom API."""

import argparse
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
WEB = ROOT / 'web'
SESSION_AGE = 30 * 24 * 3600
STATIC = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css',
          '/guided.js': 'guided.js', '/learning.css': 'learning.css', '/lesson-reader.js': 'lesson-reader.js',
          '/lesson-content-1.js': 'lesson-content-1.js', '/lesson-content-2.js': 'lesson-content-2.js',
          '/topic-drills.js': 'topic-drills.js',
          '/sheets.js': 'sheets.js', '/sheets.css': 'sheets.css',
          '/sheet-data.js': 'sheet-data.js', '/sheet-demos.js': 'sheet-demos.js',
          '/course.json': 'course.json', '/runner.html': 'runner.html',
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
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS work (
    user_id INTEGER NOT NULL REFERENCES users(id), activity TEXT NOT NULL,
    draft TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT '',
    class_status TEXT NOT NULL DEFAULT '', submitted TEXT NOT NULL DEFAULT '',
    PRIMARY KEY(user_id, activity)
);
'''


class RequestError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


def password_digest(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return f'{salt}:{digest.hex()}'


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def credentials(data):
    username, password = data.get('username'), data.get('password')
    if not isinstance(username, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{3,30}', username):
        raise RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.')
    if not isinstance(password, str) or not 10 <= len(password) <= 128:
        raise RequestError(400, 'Use a password with 10–128 characters.')
    return username, password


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


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type, cookie=None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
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
        elif path == '/':
            self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def reply(self, data, status=200, cookie=None):
        self.respond(status, json.dumps(data).encode(), 'application/json; charset=utf-8', cookie)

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
                if self.command == 'GET':
                    result = self.get_api(path, db, user)
                    token = None
                else:
                    result, token = self.post_api(path, db, user, session, self.read_object())
            self.reply(result, cookie=token)
        except RequestError as error:
            self.reply({'error': str(error)}, error.status)
        except sqlite3.DatabaseError:
            self.log_error('Database operation failed')
            self.reply({'error': 'The database is busy. Try again.'}, 503)

    @staticmethod
    def require(user, admin=False):
        if user is None:
            raise RequestError(401, 'Sign in first.')
        if admin and not user['admin']:
            raise RequestError(403, 'This page is for the class owner.')

    def get_api(self, path, db, user):
        if path == '/api/me':
            return {'user': {key: user[key] for key in ('username', 'admin', 'joined')} if user else None}
        if path == '/api/work':
            self.require(user)
            rows = db.execute('SELECT activity,draft,status,submitted FROM work WHERE user_id = ?', (user['id'],))
            return {row['activity']: dict(row) for row in rows}
        if path == '/api/class':
            self.require(user, admin=True)
            invite = db.execute("SELECT value FROM settings WHERE name = 'invite'").fetchone()
            learners = db.execute('SELECT id,username FROM users WHERE joined = 1 AND admin = 0 ORDER BY username')
            students = []
            for learner in learners:
                rows = db.execute('SELECT activity,class_status AS status,submitted FROM work '
                                  'WHERE user_id = ? AND (class_status != ? OR submitted != ?)', (learner['id'], '', ''))
                students.append({'username': learner['username'], 'work': [dict(row) for row in rows]})
            return {'invite': invite['value'] if invite else None, 'students': students}
        raise RequestError(404, 'Page not found.')

    def post_api(self, path, db, user, session, data):
        if path in ('/api/signup', '/api/login'):
            username, password = credentials(data)
            if path == '/api/signup':
                try:
                    db.execute('INSERT INTO users(username,password) VALUES (?,?)', (username, password_digest(password)))
                except sqlite3.IntegrityError as error:
                    raise RequestError(409, 'That username is already in use.') from error
            account = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            salt = account['password'].split(':')[0] if account else '0' * 32
            candidate = password_digest(password, salt)
            if not account or not hmac.compare_digest(account['password'], candidate):
                raise RequestError(401, 'Username or password did not match.')
            token = secrets.token_urlsafe(32)
            now = int(time.time())
            db.execute('DELETE FROM sessions WHERE expires <= ? OR token = ?', (now, session))
            db.execute('INSERT INTO sessions VALUES (?,?,?)', (token_digest(token), account['id'], now + SESSION_AGE))
            return {'ok': True}, token
        self.require(user)
        if path == '/api/logout':
            db.execute('DELETE FROM sessions WHERE token = ?', (session,))
            return {'ok': True}, ''
        if path == '/api/invite':
            self.require(user, admin=True)
            invite = secrets.token_urlsafe(12)
            db.execute("INSERT INTO settings VALUES ('invite',?) ON CONFLICT(name) DO UPDATE SET value = excluded.value", (invite,))
            return {'invite': invite}, None
        if path == '/api/join':
            invite = db.execute("SELECT value FROM settings WHERE name = 'invite'").fetchone()
            candidate = data.get('invite')
            if not invite or not isinstance(candidate, str) or not hmac.compare_digest(invite['value'].encode(), candidate.strip().encode()):
                raise RequestError(400, 'That invite code is invalid.')
            db.execute('UPDATE users SET joined = 1 WHERE id = ? AND admin = 0', (user['id'],))
            return {'ok': True}, None
        if path in ('/api/save', '/api/import', '/api/submit'):
            records = data.get('records') if path == '/api/import' else [data]
            if not isinstance(records, list) or len(records) > len(self.server.activities):
                raise RequestError(400, 'Invalid set of activities.')
            for record in records:
                self.save_work(db, user, path, record)
            return {'ok': True}, None
        raise RequestError(404, 'Page not found.')

    def save_work(self, db, user, path, data):
        if not isinstance(data, dict):
            raise RequestError(400, 'Invalid activity.')
        activity = data.get('activity')
        if not isinstance(activity, str) or activity not in self.server.activities:
            raise RequestError(400, 'Unknown activity.')
        key = (user['id'], activity)
        db.execute('INSERT OR IGNORE INTO work(user_id,activity) VALUES (?,?)', key)
        if path == '/api/submit':
            if not user['joined']:
                raise RequestError(403, 'Join the class before submitting work.')
            text = data.get('text')
            if not isinstance(text, str) or not 0 < len(text.strip()) <= 24000:
                raise RequestError(400, 'Enter code or verification notes to submit.')
            db.execute('UPDATE work SET submitted = ? WHERE user_id = ? AND activity = ?', (text, *key))
            return
        draft = data.get('draft')
        status = data.get('status', '')
        if draft is not None and (not isinstance(draft, str) or len(draft) > 24000):
            raise RequestError(400, 'Drafts can contain up to 24,000 characters.')
        allowed = ('', 'passed') if self.server.activities[activity] == 'python' else ('', 'recorded')
        if status not in allowed:
            raise RequestError(400, 'Invalid completion status.')
        if status == 'recorded' and (not isinstance(draft, str) or not draft.strip()):
            raise RequestError(400, 'Record your verification before marking this activity complete.')
        if path == '/api/import':
            db.execute('UPDATE work SET draft = COALESCE(?,draft), status = COALESCE(NULLIF(?,\'\'),status) '
                       'WHERE user_id = ? AND activity = ?', (draft, status, *key))
        else:
            db.execute('UPDATE work SET draft = COALESCE(?,draft), status = COALESCE(NULLIF(?,\'\'),status), '
                       'class_status = COALESCE(NULLIF(?,\'\'),class_status) WHERE user_id = ? AND activity = ?',
                       (draft, status, status if user['joined'] else '', *key))


def make_server(database, host='127.0.0.1', port=0, secure=False):
    with closing(connect(database)) as db, db:
        db.executescript(SCHEMA)
    course = json.loads((WEB / 'course.json').read_text(encoding='utf-8'))
    server = ThreadingHTTPServer((host, port), Handler)
    server.database, server.secure = database, secure
    server.activities = {f"{day['day']}:{task['id']}": task['kind'] for day in course for task in day['tasks']}
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', '8000')))
    parser.add_argument('--database', type=Path, default=ROOT / 'practice.sqlite3')
    parser.add_argument('--admin', help='Provision the initial class owner and exit.')
    parser.add_argument('--secure', action='store_true', help='Enable secure cookies behind HTTPS.')
    parser.add_argument('--open-browser', action='store_true', help='Open the lab in your browser.')
    args = parser.parse_args()
    if args.admin:
        import getpass
        provision_admin(args.database, args.admin, getpass.getpass('New admin password: '))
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
