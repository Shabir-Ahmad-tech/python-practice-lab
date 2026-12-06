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
import time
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
FREE_DAYS = 3
REVIEW_IDS = {'exercise-1', 'exercise-2', 'project'}
REVIEWS_PER_DAY = 3
STATIC = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css',
          '/icons.js': 'icons.js',
          '/learning.css': 'learning.css', '/lesson-reader.js': 'lesson-reader.js', '/tracer.js': 'tracer.js', '/quiz.js': 'quiz.js',
          '/project.js': 'project.js', '/review.js': 'review.js',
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
''' + '\n'.join((ROOT / ('drizzle/' + name)).read_text(encoding='utf-8') for name in
                 ['0005_review_cards.sql', '0006_coding_review_cards.sql', '0007_learning_evidence.sql'])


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


def owner_email(value):
    if (not isinstance(value, str) or len(value) > 254
            or not re.fullmatch(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+', value)):
        raise RequestError(400, 'Enter a valid email address.')
    return value.lower()


def credentials(data, allow_email=False):
    username, password = data.get('username'), data.get('password')
    if isinstance(username, str):
        username = username.strip()
    if allow_email and isinstance(username, str) and '@' in username:
        username = owner_email(username)
    elif isinstance(username, str) and '@' in username:
        raise RequestError(400, 'Use a username (3–30 letters, numbers, dots, hyphens, or underscores) to create an account.')
    elif not isinstance(username, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{3,30}', username):
        raise RequestError(400, 'Use 3–30 letters, numbers, dots, hyphens, or underscores for your username.')
    if not isinstance(password, str) or not 10 <= len(password) <= 128:
        raise RequestError(400, 'Use a password with 10–128 characters.')
    return username, password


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
        elif path == '/api/owner-picture':
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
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
            raise RequestError(403, 'This page is for the site owner.')

    def get_api(self, path, db, user):
        if path == '/api/catalog':
            return self.server.catalog
        if path == '/api/review':
            preview = parse_qs(urlsplit(self.path).query).get('preview') == ['1']
            return self.review_queue(db, user, preview=preview)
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
            if lesson['lesson']['day'] > FREE_DAYS:
                self.require(user)
            return lesson
        if path == '/api/me':
            return {'user': self.public_user(db, user) if user else None}
        if path == '/api/work':
            self.require(user)
            rows = db.execute('SELECT activity,draft,status FROM work WHERE user_id = ?', (user['id'],))
            result = {row['activity']: dict(row, assessment=None) for row in rows}
            evidence = db.execute('SELECT * FROM activity_evidence WHERE user_id = ?', (user['id'],))
            for row in evidence:
                record = result.get(row['activity'])
                if record and record['status'] and token_digest(record['draft']) == row['draft_hash']:
                    record['assessment'] = {'kind': row['kind'], 'checks': row['checks'],
                                            'hintUsed': bool(row['hint_used']), 'source': 'browser' if row['kind'] != 'local' else 'self',
                                            'draftHash': row['draft_hash'], 'checkedAt': row['updated_at']}
            return result
        if path == '/api/owner':
            self.require(user, admin=True)
            db.execute('BEGIN')
            return self.owner_metrics(db)
        if path == '/api/certificate':
            self.require(user)
            return self.certificate(db, user)
        raise RequestError(404, 'Page not found.')

    def quiz_for(self, user):
        days = parse_qs(urlsplit(self.path).query).get('day', [])
        questions = self.server.quizzes.get(days[0]) if len(days) == 1 else None
        if questions is None:
            raise RequestError(404, 'Quiz not found.')
        day = int(days[0])
        if day > FREE_DAYS:
            self.require(user)
        return day, questions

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
        review_count = 0
        if user:
            now = int(time.time())
            db.execute("""
                INSERT INTO quiz_results (user_id,day,attempts,best_score,last_score,updated_at) VALUES (?,?,1,?,?,?)
                ON CONFLICT(user_id,day) DO UPDATE SET attempts = attempts + 1,
                    best_score = max(quiz_results.best_score, excluded.best_score),
                    last_score = excluded.last_score, updated_at = excluded.updated_at
            """, (user['id'], day, score, score, now))
            mapping = self.server.review_map.get(str(day), '')
            topics = {int(topic) for topic, result in zip(mapping, results) if not result['correct']}
            db.executemany("""
                INSERT INTO review_cards(user_id,day,topic,misses,due_day) VALUES(?,?,?,1,?)
                ON CONFLICT(user_id,day,topic) DO UPDATE SET misses = misses + 1, stage = 0,
                    due_day = min(coalesce(review_cards.due_day, excluded.due_day), excluded.due_day)
            """, [(user['id'], day, topic, now // 86400 + 1) for topic in topics])
            review_count = len(topics)
        return {'score': score, 'results': results, 'record': self.quiz_record(db, user, day),
                'reviewCount': review_count}

    def review_card(self, row):
        day, index = row['day'], row['topic']
        topic = self.server.lessons[str(day)]['topics'][index]
        key = f'{day}:{index}'
        custom = self.server.review_map.get('prompts', {}).get(key)
        if custom:
            prompt, starter, expected = custom
        else:
            practice = topic.get('practice', {})
            if practice.get('expected') and topic.get('language', 'python') == 'python':
                prompt = (f"{practice['prompt']} Write your edit and predict the output before running it. "
                          "Then choose another input and explain how it would change the output.")
                starter = practice.get('starter', topic['code'])
                expected = ('Output for the first edit\n' + practice['expected'] + '\n\n'
                            + practice['hint'] + '\n\nUse the same reasoning to check the input you chose.')
            else:
                prompt = ('Describe a new situation where you would use this technique. '
                          'Write the command, code, or steps you would use and explain why.')
                starter = ''
                expected = '\n\n'.join(topic['text'])
                if topic.get('code'):
                    expected += '\n\n' + topic['code']
        return {'id': key, 'day': day, 'title': topic['title'], 'prompt': prompt,
                'starter': starter, 'expected': expected}

    def queue_coding_review(self, db, user, data):
        self.require(user)
        day = data.get('day')
        task_id = data.get('taskId')
        passed = bool(data.get('passed'))
        if type(day) is not int or day < 1 or not isinstance(task_id, str):
            raise RequestError(400, 'Invalid review trigger.')
        if passed and task_id != 'debug':
            return {'queued': False}
        card_id = '10:bus-fare' if day == 10 else None
        if not card_id or card_id not in self.server.review_map.get('coding', {}):
            return {'queued': False}
        due_day = (int(time.time()) // 86400) + 2
        db.execute('''
            INSERT INTO coding_review_cards(user_id,card_id,day,misses,due_day) VALUES(?,?,?,1,?)
            ON CONFLICT(user_id,card_id) DO UPDATE SET
                misses = misses + CASE WHEN ? THEN 0 ELSE 1 END,
                stage = 0,
                due_day = min(coalesce(coding_review_cards.due_day, excluded.due_day), excluded.due_day)
        ''', (user['id'], card_id, day, due_day, 1 if passed else 0))
        return {'queued': True, 'cardId': card_id, 'dueDay': due_day}

    def review_queue(self, db, user, today=None, preview=False):
        if user is None:
            return {'signedIn': False, 'due': [], 'completed': 0, 'pending': 0, 'nextDue': None}
        if today is None:
            today = (int(time.time()) // 86400) + (2 if preview else 0)
        rows = db.execute('''
            SELECT day,topic,due_day,reviewed_day FROM review_cards WHERE user_id = ?
            ORDER BY misses DESC, due_day, day, topic
        ''', (user['id'],)).fetchall()
        coding_rows = db.execute('''
            SELECT card_id,day,due_day,reviewed_day FROM coding_review_cards WHERE user_id = ?
            ORDER BY misses DESC, due_day, card_id
        ''', (user['id'],)).fetchall()
        completed = sum(row['reviewed_day'] == today for row in rows) + sum(row['reviewed_day'] == today for row in coding_rows)
        pending = [row for row in rows if row['due_day'] is not None]
        coding_pending = [row for row in coding_rows if row['due_day'] is not None]
        budget = max(0, REVIEWS_PER_DAY - completed)
        due_cards = [
            {'id': row['card_id'], 'kind': 'coding', **self.server.review_map['coding'][row['card_id']]}
            for row in coding_pending if row['due_day'] <= today and row['card_id'] in self.server.review_map.get('coding', {})
        ] + [self.review_card(row) for row in pending if row['due_day'] <= today]
        due = due_cards[:budget]
        all_due_days = [row['due_day'] for row in pending] + [row['due_day'] for row in coding_pending]
        next_day = min(all_due_days, default=None)
        next_due = date(1970, 1, 1) + timedelta(days=max(today + 1, next_day)) if next_day is not None else None
        return {'signedIn': True, 'due': due, 'completed': completed,
                'pending': len(pending) + len(coding_pending), 'nextDue': next_due.isoformat() if next_due else None}

    def assess_review(self, db, user, data, preview=False):
        self.require(user)
        key, recalled = data.get('id'), data.get('recalled')
        today = (int(time.time()) // 86400) + (2 if preview else 0)
        if isinstance(key, str) and key in self.server.review_map.get('coding', {}):
            if type(recalled) is not bool:
                raise RequestError(400, 'Choose how well you recalled this prompt.')
            hint_used = 1 if data.get('hintUsed') else 0
            saved = db.execute('''
                UPDATE coding_review_cards SET reviewed_day = :today,
                    stage = CASE WHEN :recalled THEN stage + 1 ELSE 0 END,
                    due_day = CASE WHEN NOT :recalled THEN :today + 1
                                   WHEN stage = 0 THEN :today + 3
                                   WHEN stage = 1 THEN :today + 7 ELSE NULL END,
                    misses = misses + (NOT :recalled),
                    hint_used = :hint_used
                WHERE user_id = :user AND card_id = :card_id AND due_day <= :today
                    AND (reviewed_day IS NULL OR reviewed_day < :today)
                    AND ((SELECT count(*) FROM review_cards WHERE user_id = :user AND reviewed_day = :today)
                       + (SELECT count(*) FROM coding_review_cards WHERE user_id = :user AND reviewed_day = :today)) < :limit
            ''', dict(today=today, recalled=recalled, hint_used=hint_used, user=user['id'], card_id=key,
                      limit=REVIEWS_PER_DAY))
            if not saved.rowcount:
                raise RequestError(409, 'This prompt is no longer due today. Refresh your review to continue.')
            return self.review_queue(db, user, today)
        if type(recalled) is not bool or not isinstance(key, str) or not re.fullmatch(r'[1-9][0-9]?:[0-9]', key):
            raise RequestError(400, 'Choose how well you recalled this prompt.')
        day, topic = map(int, key.split(':'))
        saved = db.execute('''
            UPDATE review_cards SET reviewed_day = :today,
                stage = CASE WHEN :recalled THEN stage + 1 ELSE 0 END,
                due_day = CASE WHEN NOT :recalled THEN :today + 1
                               WHEN stage = 0 THEN :today + 3
                               WHEN stage = 1 THEN :today + 7 ELSE NULL END,
                misses = misses + (NOT :recalled)
            WHERE user_id = :user AND day = :day AND topic = :topic AND due_day <= :today
                AND (reviewed_day IS NULL OR reviewed_day < :today)
                AND ((SELECT count(*) FROM review_cards WHERE user_id = :user AND reviewed_day = :today)
                   + (SELECT count(*) FROM coding_review_cards WHERE user_id = :user AND reviewed_day = :today)) < :limit
        ''', dict(today=today, recalled=recalled, user=user['id'], day=day, topic=topic,
                  limit=REVIEWS_PER_DAY))
        if not saved.rowcount:
            raise RequestError(409, 'This prompt is no longer due today. Refresh your review to continue.')
        return self.review_queue(db, user, today)

    @staticmethod
    def profile(db, user_id):
        row = db.execute('SELECT display_name,birth_date FROM learner_profiles WHERE user_id = ?', (user_id,)).fetchone()
        return row or {'display_name': '', 'birth_date': ''}

    def public_user(self, db, user):
        profile = self.profile(db, user['id'])
        details = db.execute('SELECT email,avatar FROM account_details WHERE user_id = ?', (user['id'],)).fetchone()
        current, longest = streaks(db.execute('SELECT day FROM learning_days WHERE user_id = ? ORDER BY day', (user['id'],)))
        return {'username': user['username'], 'admin': bool(user['admin']),
                'displayName': profile['display_name'], 'birthDate': profile['birth_date'],
                'currentStreak': current, 'longestStreak': longest,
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

        lesson_counts = [{'day': lesson['day'], 'started': 0, 'completed': 0} for lesson in self.server.catalog]
        totals = {'totalAccounts': 0, 'signedInAccounts': 0, 'activeThisWeek': 0,
                  'totalSignIns': 0, 'certificatesIssued': 0, 'learners': [], 'lessons': lesson_counts}
        week_start = (today - timedelta(days=6)).isoformat()
        final_project = f"{self.server.catalog[-1]['day']}:project"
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
        if path == '/api/review':
            preview = parse_qs(urlsplit(self.path).query).get('preview') == ['1']
            return self.assess_review(db, user, data, preview=preview), None
        if path == '/api/review-queue':
            return self.queue_coding_review(db, user, data), None
        if path == '/api/quiz':
            return self.grade_quiz(db, user, data), None
        if path in ('/api/signup', '/api/login'):
            username, password = credentials(data, allow_email=path == '/api/login')
            if path == '/api/signup':
                try:
                    db.execute('INSERT INTO users(username,password) VALUES (?,?)', (username, password_digest(password)))
                except sqlite3.IntegrityError as error:
                    raise RequestError(409, 'That username is already in use.') from error
            if '@' in username:
                account = db.execute('SELECT users.* FROM users JOIN account_details ON users.id = account_details.user_id '
                                     'WHERE account_details.email = ? AND users.admin = 1', (username,)).fetchone()
            else:
                account = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            salt = account['password'].split(':')[0] if account else '0' * 32
            candidate = password_digest(password, salt)
            if not account or not hmac.compare_digest(account['password'], candidate):
                raise RequestError(401, 'Sign-in details did not match.')
            token = secrets.token_urlsafe(32)
            now = int(time.time())
            db.execute('DELETE FROM sessions WHERE expires <= ? OR token = ?', (now, session))
            db.execute('INSERT INTO sessions VALUES (?,?,?)', (token_digest(token), account['id'], now + SESSION_AGE))
            db.execute('INSERT INTO learner_profiles(user_id,last_login,sign_ins) VALUES (?,?,1) '
                       'ON CONFLICT(user_id) DO UPDATE SET last_login = excluded.last_login,sign_ins = sign_ins + 1',
                       (account['id'], now))
            if not account['admin']:
                if path == '/api/signup':
                    db.execute("INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,'signup',?)", (account['id'], now))
                db.execute("INSERT INTO account_events(user_id,kind,occurred_at) VALUES (?,'login',?)", (account['id'], now))
            return {'ok': True}, token
        if path not in ('/api/logout', '/api/profile', '/api/avatar', '/api/password', '/api/certificate', '/api/save', '/api/import'):
            raise RequestError(404, 'Page not found.')
        self.require(user)
        if path == '/api/logout':
            db.execute('DELETE FROM sessions WHERE token = ?', (session,))
            return {'ok': True}, ''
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
            current = data.get('currentPassword')
            _, new = credentials({'username': user['username'], 'password': data.get('newPassword')})
            previous = user['password']
            if (not isinstance(current, str) or len(current) > 128
                    or not hmac.compare_digest(previous, password_digest(current, previous.split(':')[0]))):
                raise RequestError(401, 'Your current password did not match.')
            result = db.execute('UPDATE users SET password = ? WHERE id = ? AND password = ?',
                                (password_digest(new), user['id'], previous))
            if not result.rowcount:
                raise RequestError(409, 'Your password changed. Sign in again and retry.')
            db.execute('DELETE FROM sessions WHERE user_id = ? AND token <> ?', (user['id'], session))
            return {'ok': True}, None
        if path == '/api/certificate':
            return self.certificate(db, user, issue=True), None
        records = data.get('records') if path == '/api/import' else [data]
        if not isinstance(records, list) or len(records) > 40:
            raise RequestError(400, 'Invalid set of activities.')
        for record in records:
            self.save_work(db, user, path, record)
        return {'ok': True}, None

    def save_work(self, db, user, path, data):
        if not isinstance(data, dict):
            raise RequestError(400, 'Invalid activity.')
        activity = data.get('activity')
        if not isinstance(activity, str) or activity not in self.server.activities:
            raise RequestError(400, 'Unknown activity.')
        if path == '/api/import' and int(activity.split(':', 1)[0]) > FREE_DAYS:
            raise RequestError(403, 'Only progress from the first three days can be imported.')
        draft = data.get('draft')
        status = data.get('status', '')
        if draft is not None and (not isinstance(draft, str) or len(draft) > 24000):
            raise RequestError(400, 'Drafts can contain up to 24,000 characters.')
        allowed = ('', 'passed') if self.server.activities[activity] == 'python' else ('', 'recorded')
        if status not in allowed:
            raise RequestError(400, 'Invalid completion status.')
        if status == 'recorded' and (not isinstance(draft, str) or not draft.strip()):
            raise RequestError(400, 'Record your verification before marking this activity complete.')
        assessment = data.get('assessment')
        if assessment is not None:
            if (not isinstance(assessment, dict) or assessment.get('kind') not in ('sample', 'tests', 'local')
                    or type(assessment.get('checks')) is not int or not 0 <= assessment['checks'] <= 100
                    or type(assessment.get('hintUsed')) is not bool or not isinstance(draft, str) or not status
                    or (assessment['kind'] == 'local') != (status == 'recorded')
                    or (assessment['kind'] == 'tests' and assessment['checks'] < 2)):
                raise RequestError(400, 'Invalid assessment evidence.')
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
            status = CASE WHEN excluded.status <> '' THEN excluded.status
                          WHEN ? IS NOT NULL AND ? <> work.draft THEN '' ELSE work.status END
        """, (*values, draft, draft, draft))
        if status:
            db.execute('DELETE FROM activity_evidence WHERE user_id = ? AND activity = ?', (user['id'], activity))
            if assessment:
                db.execute('INSERT INTO activity_evidence VALUES (?,?,?,?,?,?,?)',
                           (user['id'], activity, token_digest(draft), assessment['kind'],
                            assessment['checks'], int(assessment['hintUsed']), int(time.time())))
        if status:
            db.execute('INSERT OR IGNORE INTO learning_days(user_id,day) VALUES (?,?)', (user['id'], utc_today().isoformat()))


def make_server(database, host='127.0.0.1', port=0, secure=False):
    with closing(connect(database)) as db, db:
        db.execute('PRAGMA journal_mode = WAL')
        db.executescript(SCHEMA)
    catalog = json.loads((CURRICULUM / 'catalog.json').read_text(encoding='utf-8'))
    lessons = json.loads((CURRICULUM / 'lessons.json').read_text(encoding='utf-8'))
    quizzes = {}
    for part in range(1, 4):
        quizzes.update(json.loads((CURRICULUM / f'quizzes-{part}.json').read_text(encoding='utf-8')))
    course = [payload['lesson'] for payload in lessons.values()]
    server = ThreadingHTTPServer((host, port), Handler)
    server.database, server.secure = database, secure
    server.catalog, server.lessons = catalog, lessons
    server.quizzes = quizzes
    server.review_map = json.loads((CURRICULUM / 'review-map.json').read_text(encoding='utf-8'))
    server.activities = {f"{day['day']}:{task['id']}": task['kind'] for day in course for task in day['tasks']}
    server.review_groups = [{f"{day['day']}:{task_id}" for task_id in REVIEW_IDS} for day in course]
    server.required_reviews = set().union(*server.review_groups)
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
    if args.owner_email:
        import getpass
        configure_owner_login(args.database, args.owner_email, getpass.getpass('New owner password: '))
        return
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
