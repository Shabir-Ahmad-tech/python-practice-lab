import json
import sqlite3
import sys
import threading
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from http.cookiejar import CookieJar
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import PERSONAL_TABLES, backup_database, configure_owner_login, make_server, provision_admin  # noqa: E402

CATALOG = json.loads((ROOT / 'curriculum/catalog.json').read_text(encoding='utf-8'))
LESSONS = json.loads((ROOT / 'curriculum/lessons.json').read_text(encoding='utf-8'))
QUIZZES = json.loads((ROOT / 'curriculum/quizzes.json').read_text(encoding='utf-8'))
IDS = json.loads((ROOT / 'curriculum/author/ids.json').read_text(encoding='utf-8'))
COURSE = CATALOG['lessons']
FREE = [lesson['day'] for lesson in COURSE if lesson['free']]
LOCKED = [lesson['day'] for lesson in COURSE if not lesson['free']]
FREE_QUIZ, LOCKED_QUIZ = str(CATALOG['chapters'][0]['quiz']), str(CATALOG['chapters'][-1]['quiz'])


def required(lesson):
    return [f"{lesson['day']}:{task['id']}" for task in lesson['tasks'] if not task.get('optional')]


class CourseTest(unittest.TestCase):
    def check_question(self, question):
        self.assertTrue(question['question'] and question['explanation'])
        self.assertEqual(len(question['choices']), 4)
        self.assertEqual(len(set(question['choices'])), 4)
        self.assertIn(question['correct'], range(4))

    def test_quiz_coverage_and_consistent_options(self):
        self.assertEqual(set(QUIZZES), {str(chapter['quiz']) for chapter in CATALOG['chapters']})
        for number, quiz in QUIZZES.items():
            with self.subTest(quiz=number):
                self.assertEqual(len(quiz['questions']), 10)
                self.assertEqual(len({question['question'] for question in quiz['questions']}), 10)
                for question in quiz['questions']:
                    self.check_question(question)

    def test_placement_covers_every_chapter_of_the_first_two_paths(self):
        chapters = [number for path in CATALOG['paths'][:2] for number in path['chapters']]
        self.assertEqual([question['chapter'] for question in CATALOG['placement']],
                         [number for number in chapters for _ in range(2)])
        for question in CATALOG['placement']:
            self.check_question(question)

    def test_progress_ids_are_permanent(self):
        """Saved work refers to these IDs. If this fails, fix ids.json; never renumber existing entries."""
        self.assertEqual({lesson['title']: lesson['day'] for lesson in COURSE}, IDS['lessons'])
        self.assertEqual({chapter['title']: chapter['quiz'] for chapter in CATALOG['chapters']}, IDS['quizzes'])
        self.assertEqual(len(set(IDS['lessons'].values())), len(COURSE))
        for title, lesson_id in (('Your first program', 1), ('Sorting lists', 15), ('Data formats and time', 113)):
            self.assertEqual(IDS['lessons'][title], lesson_id)
        self.assertEqual((IDS['quizzes']['Hello, Python'], IDS['quizzes']['Linux, Git, and data formats']), (101, 129))

    def test_course_data_and_public_metadata(self):
        self.assertEqual([lesson['number'] for lesson in COURSE], list(range(1, len(COURSE) + 1)))
        self.assertEqual(set(LESSONS), {str(lesson['day']) for lesson in COURSE})
        self.assertEqual([path['id'] for path in CATALOG['paths']],
                         ['fundamentals', 'intermediate', 'professional', 'foundations'])
        listed = [day for path in CATALOG['paths']
                  for day in [*(day for number in path['chapters'] for day in CATALOG['chapters'][number - 1]['lessons']),
                              path['project']]]
        self.assertEqual(listed, [lesson['day'] for lesson in COURSE])
        projects = {path['project'] for path in CATALOG['paths']}
        for summary in COURSE:
            with self.subTest(lesson=summary['title']):
                lesson = LESSONS[str(summary['day'])]['lesson']
                self.assertTrue(summary['goals'] and summary['minutes'] and lesson['resources'])
                self.assertEqual(lesson['free'], summary['free'])
                # The public catalog never carries starters, solutions, or answers.
                self.assertNotIn('cards', summary)
                self.assertTrue(all(set(task) <= {'id', 'title', 'type', 'optional'} for task in summary['tasks']))
                cards = lesson['cards']
                self.assertEqual([card['id'] for card in cards if 'id' in card], [task['id'] for task in summary['tasks']])
                self.assertGreaterEqual(sum(card['type'] == 'concept' for card in cards), 1 if summary['day'] in projects else 3)
                self.assertTrue(all(card['solution'] and card['expected'] is not None
                                    for card in cards if card['type'] in ('code', 'blanks', 'fix', 'order')))
        # The certificate covers the core paths and ends with the last core project.
        self.assertEqual({lesson['path'] for lesson in COURSE if lesson.get('certificate')},
                         {'fundamentals', 'intermediate', 'professional'})
        self.assertIn(CATALOG['finalProject'], [activity for lesson in COURSE if lesson.get('certificate') for activity in required(lesson)])


def browser():
    return build_opener(HTTPCookieProcessor(CookieJar()))


class LearningApiTest(unittest.TestCase):
    password = 'a-test-password'

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.database = Path(tmp.name) / 'test.sqlite3'
        provision_admin(self.database, 'owner', self.password)
        self.server = make_server(self.database)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'
        self.owner, self.learner, self.peer = browser(), browser(), browser()

    def api(self, client, path, body=None):
        request = Request(f'{self.base}/api/{path}', data=None if body is None else json.dumps(body).encode(),
                          headers={'Content-Type': 'application/json'})
        try:
            with client.open(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            with error:
                return error.code, json.load(error)

    def sign_up(self, client, username='learner'):
        self.assertEqual(self.api(client, 'signup', {'username': username, 'password': self.password})[0], 200)

    def sign_in(self, client, username='owner', password=None):
        return self.api(client, 'login', {'username': username, 'password': password or self.password})[0]

    def test_guest_can_read_free_chapters_and_owner_routes_are_private(self):
        status, catalog = self.api(self.learner, 'catalog')
        self.assertEqual(status, 200)
        self.assertEqual(len(catalog['lessons']), len(COURSE))
        for day in FREE:
            status, record = self.api(self.learner, f'lesson?day={day}')
            self.assertEqual(status, 200)
            self.assertTrue(record['lesson']['cards'][0]['code'])
        for day in (LOCKED[0], LOCKED[-1]):
            self.assertEqual(self.api(self.learner, f'lesson?day={day}')[0], 401)
        self.assertEqual(self.api(self.learner, 'lesson?day=9999')[0], 404)
        self.assertEqual(self.api(self.learner, 'owner')[0], 401)
        for path in ('/catalog.json', '/quizzes.json', '/../server.py', '/curriculum/lessons.json'):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                self.learner.open(self.base + path, timeout=5)
            self.assertEqual(error.exception.code, 404)
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, f'lesson?day={LOCKED[-1]}')[0], 200)
        self.assertEqual(self.api(self.learner, 'owner'), self.api(self.learner, 'no-such-page'))

    def test_profile_password_and_owner_metrics(self):
        self.sign_up(self.learner)
        self.assertEqual(self.sign_in(self.peer, 'learner'), 200)
        self.assertEqual(self.api(self.learner, 'profile', {'displayName': 'Mina', 'birthDate': '2024-02-30'})[0], 400)
        self.assertEqual(self.api(self.learner, 'profile', {'displayName': 'Mina Kim', 'birthDate': '2001-02-03'})[0], 200)
        profile = self.api(self.learner, 'me')[1]['user']
        self.assertEqual((profile['displayName'], profile['birthDate']), ('Mina Kim', '2001-02-03'))
        self.assertEqual(self.api(self.learner, 'password', {'currentPassword': 'incorrect-password', 'newPassword': 'my-new-password'})[0], 401)
        self.assertEqual(self.api(self.learner, 'password', {'currentPassword': self.password, 'newPassword': 'my-new-password'})[0], 200)
        self.assertIsNone(self.api(self.peer, 'me')[1]['user'])
        self.assertEqual(self.sign_in(self.peer, 'learner'), 401)
        self.assertEqual(self.sign_in(self.peer, 'learner', 'my-new-password'), 200)
        self.assertEqual(self.sign_in(self.owner), 200)
        metrics = self.api(self.owner, 'owner')[1]
        self.assertEqual(metrics['totalAccounts'], 1)
        self.assertEqual(metrics['signedInAccounts'], 1)
        self.assertGreaterEqual(metrics['totalSignIns'], 2)
        self.assertEqual(metrics['learners'][0]['displayName'], 'Mina Kim')
        self.assertNotIn('birthDate', metrics['learners'][0])
        self.assertEqual(self.api(self.owner, 'class')[0], 404)

    def test_quiz_grades_on_server_and_preserves_personal_best(self):
        status, quiz = self.api(self.learner, f'quiz?day={FREE_QUIZ}')
        self.assertEqual(status, 200)
        self.assertTrue(all(set(question) == {'question', 'choices'} for question in quiz['questions']))
        answers = [question['correct'] for question in QUIZZES[FREE_QUIZ]['questions']]
        status, guest_result = self.api(self.learner, f'quiz?day={FREE_QUIZ}', {'answers': answers})
        self.assertEqual(status, 200)
        self.assertEqual(guest_result['score'], 10)
        self.assertIsNone(guest_result['record'])
        locked = f'quiz?day={LOCKED_QUIZ}'
        self.assertEqual(self.api(self.learner, locked)[0], 401)
        self.assertEqual(self.api(self.learner, locked, {'answers': answers})[0], 401)
        self.assertEqual(self.api(self.learner, f'quiz?day={FREE_QUIZ}', {'answers': answers[:-1]})[0], 400)
        self.sign_up(self.learner)
        answers = [question['correct'] for question in QUIZZES[LOCKED_QUIZ]['questions']]
        result = self.api(self.learner, locked, {'answers': answers})[1]
        self.assertEqual(result['record'], {'attempts': 1, 'bestScore': 10, 'lastScore': 10})
        wrong = [(answer + 1) % 4 for answer in answers]
        self.assertEqual(self.api(self.learner, locked, {'answers': wrong})[1]['score'], 0)
        self.assertEqual(self.api(self.learner, locked)[1]['record'],
                         {'attempts': 2, 'bestScore': 10, 'lastScore': 0})
        self.sign_up(self.peer, 'peer')
        self.assertIsNone(self.api(self.peer, locked)[1]['record'])

    def test_learner_state_is_saved_and_cannot_be_marked_complete(self):
        self.sign_up(self.learner)
        state = json.dumps({'placed': [101, 102]})
        self.assertEqual(self.api(self.learner, 'save', {'activity': '0:state', 'draft': state})[0], 200)
        self.assertEqual(self.api(self.learner, 'me')[1]['work']['0:state']['draft'], state)
        self.assertEqual(self.api(self.learner, 'save', {'activity': '0:state', 'draft': state, 'status': 'passed'})[0], 400)
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['currentStreak'], 0)

    def test_learning_days_are_unique_and_drafts_do_not_extend_streak(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'save', {'activity': '1:ex-1', 'draft': 'print(1)'})[0], 200)
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['currentStreak'], 0)
        today = datetime.now(timezone.utc).date()
        with closing(sqlite3.connect(self.database)) as db, db:
            learner_id = db.execute("SELECT id FROM users WHERE username = 'learner'").fetchone()[0]
            db.executemany('INSERT INTO learning_days(user_id,day) VALUES(?,?)',
                           [(learner_id, (today - timedelta(days=offset)).isoformat()) for offset in (1, 2, 4)])
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['currentStreak'], 2)
        for activity in ('1:ex-1', '1:ex-2', '1:ex-1'):
            self.assertEqual(self.api(self.learner, 'save', {'activity': activity, 'draft': 'print(1)', 'status': 'passed'})[0], 200)
        profile = self.api(self.learner, 'me')[1]['user']
        self.assertEqual((profile['currentStreak'], profile['longestStreak']), (3, 3))

    def test_private_avatar_and_owner_email_sign_in(self):
        self.assertEqual(self.sign_in(self.owner), 200)
        configure_owner_login(self.database, 'Owner@example.com', 'updated-test-password')
        self.assertIsNone(self.api(self.owner, 'me')[1]['user'])
        self.assertEqual(self.sign_in(self.owner, 'OWNER@example.com', 'updated-test-password'), 200)
        self.assertEqual(self.api(self.owner, 'me')[1]['user']['ownerEmail'], 'owner@example.com')
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'avatar', {'avatar': 'data:image/svg+xml,<svg/>'})[0], 400)
        avatar = 'data:image/jpeg;base64,/9j//9k='
        self.assertEqual(self.api(self.learner, 'avatar', {'avatar': avatar})[0], 200)
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['avatar'], avatar)
        learner = self.api(self.owner, 'owner')[1]['learners'][0]
        self.assertTrue(learner['hasAvatar'])
        self.assertNotIn('avatar', learner)
        picture_url = self.base + '/api/owner-picture?username=learner'
        self.assertEqual(self.api(self.learner, 'owner-picture?username=learner')[0], 404)
        with self.owner.open(picture_url, timeout=5) as picture:
            self.assertEqual(picture.headers['Content-Type'], 'image/jpeg')
            self.assertEqual(picture.read(), b'\xff\xd8\xff\xff\xd9')
        self.assertEqual(self.api(self.learner, 'avatar', {'avatar': ''})[0], 200)
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['avatar'], '')
        self.assertEqual(self.api(self.owner, 'owner-picture?username=learner')[0], 404)

    def test_owner_reports_history_lesson_progress_and_safe_database_backup(self):
        self.sign_up(self.learner)
        self.assertEqual(self.sign_in(self.learner, 'learner'), 200)
        self.assertEqual(self.sign_in(self.owner), 200)
        first = required(COURSE[0])
        # Saving the same exercise twice counts once.
        for activity in (*first, first[-1], required(COURSE[1])[0]):
            response = self.api(self.learner, 'save', {'activity': activity, 'draft': 'private notes', 'status': 'passed'})
            self.assertEqual(response[0], 200)
        self.assertEqual(self.api(self.learner, 'owner'), self.api(self.learner, 'no-such-page'))
        snapshot = self.api(self.owner, 'owner')[1]
        self.assertEqual(len(snapshot['trend']), 14)
        day = datetime.now(timezone.utc).date().isoformat()
        self.assertEqual(snapshot['trend'][-1], {'date': day, 'signIns': 2, 'newLearners': 1,
                                                  'completions': len(first) + 1, 'activeLearners': 1})
        self.assertEqual(snapshot['lessons'][:2], [{'day': 1, 'started': 1, 'completed': 1},
                                                   {'day': 2, 'started': 1, 'completed': 0}])
        learner = snapshot['learners'][0]
        self.assertEqual(learner['completedActivities'], len(first) + 1)
        self.assertEqual(learner['completedDayNumbers'], [1])
        self.assertEqual(learner['startedDayNumbers'], [1, 2])
        self.assertEqual(learner['lastStudyDay'], day)
        self.assertTrue(learner['createdAt'])
        self.assertNotIn('private notes', json.dumps(snapshot))
        backup = self.database.with_name('backup.sqlite3')
        backup_database(self.database, backup)
        with closing(sqlite3.connect(backup)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM account_events WHERE kind='completion'").fetchone()[0], len(first) + 1)
        with self.assertRaises(FileExistsError):
            backup_database(self.database, backup)

    def test_sign_in_accepts_any_stored_password_and_gives_one_answer_for_mismatches(self):
        self.sign_up(self.learner)
        self.assertEqual(self.sign_in(self.peer, '  learner  '), 200)
        self.assertEqual(self.sign_in(self.peer, 'LEARNER'), 200)
        # Sign-in never re-applies the sign-up rules: a short guess is just a mismatch.
        for username, password in (('learner', 'short'), ('nobody', self.password), ('bad name!', self.password)):
            with self.subTest(username=username):
                self.assertEqual(self.api(self.peer, 'login', {'username': username, 'password': password}),
                                 (401, {'error': 'Sign-in details did not match.'}))
        self.assertEqual(self.api(self.peer, 'login', {'username': 'learner', 'password': ''})[0], 400)
        self.assertEqual(self.api(self.peer, 'signup', {'username': 'x', 'password': self.password})[0], 400)
        self.assertEqual(self.api(self.peer, 'signup', {'username': 'other', 'password': ' ' * 12})[0], 400)
        self.assertEqual(self.api(self.peer, 'signup', {'username': 'Learner', 'password': self.password})[0], 409)

    def test_legacy_password_hash_still_signs_in_and_is_upgraded(self):
        import hashlib, secrets
        salt = secrets.token_hex(16)
        legacy = f"{salt}:{hashlib.scrypt(self.password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()}"
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("INSERT INTO users(username,password) VALUES ('veteran',?)", (legacy,))
        self.assertEqual(self.sign_in(self.learner, 'veteran'), 200)
        with closing(sqlite3.connect(self.database)) as db:
            self.assertTrue(db.execute("SELECT password FROM users WHERE username='veteran'").fetchone()[0].startswith('scrypt$'))
        self.assertEqual(self.sign_in(self.peer, 'veteran'), 200)

    def test_failed_sign_ins_are_throttled_per_account(self):
        self.sign_up(self.learner)
        for _ in range(8):
            self.assertEqual(self.sign_in(self.peer, 'learner', 'wrong-password'), 401)
        status, body = self.api(self.peer, 'login', {'username': 'learner', 'password': self.password})
        self.assertEqual(status, 429)
        self.assertIn('Try again', body['error'])
        # Other accounts are unaffected.
        self.assertEqual(self.sign_in(self.owner), 200)

    def test_sign_out_always_clears_the_session_even_after_expiry(self):
        self.sign_up(self.learner)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute('UPDATE sessions SET expires = 0')
        status, body = self.api(self.learner, 'certificate')
        self.assertEqual((status, body.get('code')), (401, 'signin_required'))
        self.assertEqual(self.api(self.learner, 'logout', {}), (200, {'ok': True}))
        self.assertEqual(self.api(self.peer, 'logout', {}), (200, {'ok': True}))
        self.sign_in(self.learner, 'learner')
        self.assertEqual(self.api(self.learner, 'logout', {})[0], 200)
        self.assertIsNone(self.api(self.learner, 'me')[1]['user'])

    def test_password_change_rules(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'password', {'currentPassword': self.password, 'newPassword': self.password})[0], 400)
        self.assertEqual(self.api(self.learner, 'password', {'currentPassword': '', 'newPassword': 'a-new-password'})[0], 400)
        for _ in range(8):
            self.assertEqual(self.api(self.learner, 'password', {'currentPassword': 'not-it-at-all', 'newPassword': 'a-new-password'})[0], 401)
        self.assertEqual(self.api(self.learner, 'password', {'currentPassword': self.password, 'newPassword': 'a-new-password'})[0], 429)

    def test_owner_cannot_be_created_over_the_web(self):
        self.assertEqual(self.api(self.learner, 'owner-setup', {'code': 'x', 'username': 'boss', 'password': self.password})[0], 404)
        self.assertEqual(self.api(self.learner, 'signup', {'username': 'boss', 'password': self.password, 'admin': 1})[0], 200)
        self.assertFalse(self.api(self.learner, 'me')[1]['user']['admin'])

    def recover(self, client, code, username='learner', password='a-recovered-password'):
        return self.api(client, 'recover', {'username': username, 'code': code, 'newPassword': password})

    def test_recovery_code_works_once_and_signs_out_other_devices(self):
        code = self.api(self.learner, 'signup', {'username': 'learner', 'password': self.password})[1]['recoveryCode']
        self.assertRegex(code, r'^([0-9A-HJKMNP-TV-Z]{4}-){4}[0-9A-HJKMNP-TV-Z]{4}$')
        self.assertTrue(self.api(self.learner, 'me')[1]['user']['hasRecoveryCode'])
        with closing(sqlite3.connect(self.database)) as db:
            self.assertNotIn(code.replace('-', ''), str(db.execute('SELECT * FROM account_recovery').fetchall()))
        self.sign_up(self.owner, 'someone')
        self.assertEqual(self.recover(self.peer, 'AAAA-AAAA-AAAA-AAAA-AAAA')[0], 401)
        self.assertEqual(self.recover(self.peer, code, 'someone')[0], 401)
        self.assertEqual(self.recover(self.peer, code, password='short')[0], 400)
        for _ in range(8):
            self.sign_in(self.peer, 'learner', 'forgotten-password')
        status, body = self.recover(self.peer, code.lower().replace('-', ' ').replace('0', 'o'))
        self.assertEqual(status, 200)
        self.assertNotEqual(body['recoveryCode'], code)
        self.assertEqual(self.api(self.peer, 'me')[1]['user']['username'], 'learner')
        self.assertIsNone(self.api(self.learner, 'me')[1]['user'])
        self.assertEqual(self.recover(self.learner, code)[0], 401)
        self.assertEqual(self.sign_in(self.learner, 'learner'), 401)
        self.assertEqual(self.sign_in(self.learner, 'learner', 'a-recovered-password'), 200)

    def test_new_recovery_code_needs_the_password_and_replaces_the_old_one(self):
        first = self.api(self.learner, 'signup', {'username': 'learner', 'password': self.password})[1]['recoveryCode']
        self.assertEqual(self.api(self.peer, 'recovery-code', {'currentPassword': self.password})[0], 401)
        self.assertEqual(self.api(self.learner, 'recovery-code', {'currentPassword': 'not-my-password'})[0], 401)
        second = self.api(self.learner, 'recovery-code', {'currentPassword': self.password})[1]['recoveryCode']
        self.assertEqual(self.recover(self.peer, first)[0], 401)
        third = self.api(self.learner, 'password', {'currentPassword': self.password, 'newPassword': 'a-changed-password'})[1]['recoveryCode']
        self.assertEqual(self.recover(self.peer, second)[0], 401)
        self.assertEqual(self.recover(self.peer, third)[0], 200)

    def test_only_the_owner_can_create_reset_links_and_they_expire(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'owner-reset', {'username': 'learner'})[0], 404)
        self.assertEqual(self.sign_in(self.owner), 200)
        self.assertEqual(self.api(self.owner, 'recovery-code', {'currentPassword': self.password})[0], 404)
        for username in ('owner', 'nobody', None):
            self.assertEqual(self.api(self.owner, 'owner-reset', {'username': username})[0], 404)
        old = self.api(self.owner, 'owner-reset', {'username': 'learner'})[1]['code']
        new = self.api(self.owner, 'owner-reset', {'username': 'learner'})[1]['code']
        self.assertTrue(self.api(self.learner, 'me')[1]['user'], 'creating a link changes nothing by itself')
        self.assertEqual(self.recover(self.peer, old)[0], 401)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE account_recovery SET expires = 1 WHERE kind = 'reset'")
        self.assertEqual(self.recover(self.peer, new)[0], 401)
        fresh = self.api(self.owner, 'owner-reset', {'username': 'learner'})[1]['code']
        self.assertEqual(self.recover(self.peer, fresh)[0], 200)
        self.assertEqual(self.recover(self.peer, fresh)[0], 401)

    def test_deleting_an_account_erases_everything_about_that_person(self):
        self.sign_in(self.owner)
        for client, username in ((self.learner, 'learner'), (self.peer, 'peer')):
            self.sign_up(client, username)
            self.api(client, 'save', {'activity': '1:ex-1', 'draft': 'x', 'status': 'passed'})
            self.api(client, 'help', {'activity': '1:ex-1', 'message': 'Help'})
        with closing(sqlite3.connect(self.database)) as db:
            tables = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND sql LIKE '%user_id%'")}
        self.assertEqual(tables, set(PERSONAL_TABLES))

        self.assertEqual(self.api(self.learner, 'delete-account', {'currentPassword': 'not-my-password'})[0], 401)
        self.assertEqual(self.api(self.owner, 'delete-account', {'currentPassword': self.password})[0], 404)
        self.assertEqual(self.api(self.learner, 'delete-account', {'currentPassword': self.password})[0], 200)
        self.assertIsNone(self.api(self.learner, 'me')[1]['user'])
        self.assertEqual(self.sign_in(self.learner, 'learner'), 401)

        self.assertEqual(self.api(self.peer, 'owner-delete', {'username': 'peer'})[0], 404)
        self.assertEqual(self.api(self.owner, 'owner-delete', {'username': 'owner'})[0], 404)
        self.assertEqual([learner['username'] for learner in self.api(self.owner, 'owner')[1]['learners']], ['peer'])
        self.assertEqual(self.api(self.owner, 'owner-delete', {'username': 'peer'})[0], 200)
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual([name for name, in db.execute('SELECT username FROM users')], ['owner'])
            for table in tables:
                self.assertEqual(db.execute(f'SELECT count(*) FROM {table} WHERE user_id <> (SELECT id FROM users)').fetchone()[0], 0, table)

    def test_broken_pages_are_reported_to_the_owner(self):
        self.sign_in(self.owner)
        self.sign_up(self.learner)
        problem = {'page': '/lesson/3', 'message': 'TypeError: x is not a function', 'browser': 'Safari 26 on Mac'}
        for client in (self.learner, self.peer):
            self.assertEqual(self.api(client, 'problem', problem)[0], 200)
        self.assertEqual(self.api(self.peer, 'problem', {'page': 'x', 'message': 'x'})[0], 400)
        found, = self.api(self.owner, 'owner')[1]['problems']
        self.assertEqual({key: found[key] for key in problem} | {'total': found['total']}, problem | {'total': 2})
        self.assertEqual(self.api(self.learner, 'owner-problem', {'id': found['id']})[0], 404)
        self.assertEqual(self.api(self.owner, 'owner-problem', {'id': found['id']})[0], 200)
        self.assertEqual(self.api(self.owner, 'owner')[1]['problems'], [])

    def test_pages_carry_the_safety_headers_of_the_hosted_site(self):
        with self.peer.open(self.base + '/') as page, self.peer.open(self.base + '/runner.html') as runner:
            self.assertIn("frame-ancestors 'none'", page.headers['Content-Security-Policy'])
            self.assertEqual(page.headers['X-Frame-Options'], 'DENY')
            self.assertIn("worker-src blob:", runner.headers['Content-Security-Policy'])
            self.assertIsNone(runner.headers['X-Frame-Options'])

    def test_help_requests_and_hard_exercises_reach_the_owner_only(self):
        self.assertEqual(self.api(self.learner, 'help', {'activity': '1:ex-1', 'message': 'hi'})[0], 401)
        self.sign_up(self.learner)
        self.sign_up(self.peer, 'peer')
        for client, tries in ((self.learner, 3), (self.peer, 1)):
            for _ in range(tries):
                self.assertEqual(self.api(client, 'attempt', {'activity': '1:ex-1'})[0], 200)
        self.api(self.peer, 'save', {'activity': '1:ex-1', 'draft': 'x', 'status': 'passed'})
        self.api(self.peer, 'attempt', {'activity': '1:ex-1'})   # already solved, so not counted
        for body in ({'activity': 'nope', 'message': 'hi'}, {'activity': '0:state', 'message': 'hi'},
                     {'activity': '1:ex-1', 'message': '  '}, {'activity': '1:ex-1', 'message': 'x' * 1001}):
            self.assertEqual(self.api(self.learner, 'help', body)[0], 400)
        self.assertEqual(self.api(self.learner, 'help', {'activity': '1:ex-1', 'message': ' What is print? ', 'code': 'prnt()'})[0], 200)
        self.assertEqual(self.sign_in(self.owner), 200)
        metrics = self.api(self.owner, 'owner')[1]
        self.assertEqual(metrics['struggles'], [{'activity': '1:ex-1', 'learners': 2, 'failures': 4, 'unsolved': 1}])
        request = metrics['helpRequests'][0]
        self.assertEqual((request['username'], request['message'], request['code']), ('learner', 'What is print?', 'prnt()'))
        self.assertEqual(self.api(self.learner, 'owner-resolve', {'id': request['id']})[0], 404)
        self.assertEqual(self.api(self.owner, 'owner-resolve', {'id': request['id']})[0], 200)
        self.assertEqual(self.api(self.owner, 'owner')[1]['helpRequests'], [])
        for _ in range(19):
            self.api(self.learner, 'help', {'activity': '1:ex-1', 'message': 'again'})
        self.assertEqual(self.api(self.learner, 'help', {'activity': '1:ex-1', 'message': 'again'})[0], 429)

    def test_certificate_requires_every_core_lesson_and_final_project(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'certificate', {})[0], 409)
        final = CATALOG['finalProject']
        self.assertEqual(self.api(self.learner, 'import', {'records': [{'activity': final, 'status': 'passed'}]})[0], 403)
        self.assertEqual(self.api(self.learner, 'import', {'records': [{'activity': '1:ex-1', 'status': 'passed'}]})[0], 200)
        tasks = [activity for lesson in COURSE if lesson.get('certificate') for activity in required(lesson)]
        for activity in tasks:
            if activity != final:
                self.assertEqual(self.api(self.learner, 'save', {'activity': activity, 'draft': 'Verified sample', 'status': 'passed'})[0], 200)
        self.assertFalse(self.api(self.learner, 'certificate')[1]['eligible'])
        self.assertEqual(self.api(self.learner, 'save', {'activity': final, 'status': 'passed', 'draft': 'Final capstone'})[0], 200)
        status, result = self.api(self.learner, 'certificate', {})
        self.assertEqual(status, 200)
        self.assertTrue(result['certificate']['code'])
        self.assertEqual(result['certificate'], self.api(self.learner, 'certificate', {})[1]['certificate'])
        self.sign_up(self.peer, 'peer')
        self.assertIsNone(self.api(self.peer, 'certificate')[1]['certificate'])
        self.assertEqual(self.api(self.peer, 'me')[1]['work'], {})


if __name__ == '__main__':
    unittest.main()
