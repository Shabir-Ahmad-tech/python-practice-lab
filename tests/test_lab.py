import json
import sqlite3
import threading
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from http.cookiejar import CookieJar
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

from server import backup_database, configure_owner_login, make_server, provision_admin

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / 'curriculum/catalog.json').read_text(encoding='utf-8'))
LESSONS = json.loads((ROOT / 'curriculum/lessons.json').read_text(encoding='utf-8'))
QUIZZES = {}
REVIEW_MAP = json.loads((ROOT / 'curriculum/review-map.json').read_text(encoding='utf-8'))
for part in range(1, 4):
    QUIZZES.update(json.loads((ROOT / f'curriculum/quizzes-{part}.json').read_text(encoding='utf-8')))
REQUIRED_TASKS = {'exercise-1', 'exercise-2', 'project'}


class CourseTest(unittest.TestCase):
    def test_quiz_coverage_and_consistent_options(self):
        self.assertEqual(sorted(map(int, QUIZZES)), list(range(1, 37)))
        for day, questions in QUIZZES.items():
            with self.subTest(day=day):
                self.assertEqual(len(questions), 15)
                self.assertEqual(len({question['question'] for question in questions}), 15)
                for question in questions:
                    self.assertTrue(question['question'] and question['explanation'])
                    self.assertEqual(len(question['choices']), 4)
                    self.assertEqual(len(set(question['choices'])), 4)
                    self.assertIn(question['correct'], range(4))

    def test_course_data_and_public_metadata(self):
        self.assertEqual([day['day'] for day in CATALOG], list(range(1, 37)))
        self.assertEqual(sum(day['title'] == 'Pandas' for day in CATALOG), 1)
        self.assertEqual(CATALOG[31]['title'], 'Data quality for machine learning')
        for day in CATALOG:
            self.assertTrue(day['topicTitles'] and day['guide']['ideas'])
            self.assertNotIn('example', day)
            self.assertTrue(all(set(task) <= {'id', 'kind', 'title', 'optional'} for task in day['tasks']))
            lesson = LESSONS[str(day['day'])]
            self.assertTrue(lesson['topics'] and lesson['trace'])
            self.assertEqual([task['id'] for task in lesson['lesson']['tasks'] if task['id'] in REQUIRED_TASKS],
                             ['exercise-1', 'exercise-2', 'project'])
        self.assertEqual(sum(task['id'].startswith('source-') for item in LESSONS.values()
                             for task in item['lesson']['tasks']), 308)
        for item in list(LESSONS.values())[30:]:
            self.assertGreaterEqual(len(item['topics']), 4)
            self.assertTrue(all(topic['code'] and topic['practice']['hint'] for topic in item['topics']))

    def test_review_links_every_quiz_question_to_a_lesson_concept(self):
        self.assertEqual(set(REVIEW_MAP) - {'prompts', 'coding'}, set(QUIZZES))
        for day, questions in QUIZZES.items():
            with self.subTest(day=day):
                mapping = REVIEW_MAP[day]
                self.assertEqual(len(mapping), len(questions))
                self.assertTrue(all(0 <= int(index) < len(LESSONS[day]['topics']) for index in mapping))
        for key, (prompt, _, reference) in REVIEW_MAP['prompts'].items():
            day, index = key.split(':')
            self.assertIn(index, REVIEW_MAP[day])
            self.assertTrue(prompt and reference)


def browser():
    return build_opener(HTTPCookieProcessor(CookieJar()))


class LearningApiTest(unittest.TestCase):
    def test_assessment_tracks_hints_and_changed_drafts_clear_completion(self):
        self.sign_up(self.learner)
        evidence = {'kind': 'tests', 'checks': 2, 'hintUsed': True}
        record = {'activity': '1:project', 'draft': 'print(24)', 'status': 'passed', 'assessment': evidence}
        self.assertEqual(self.api(self.learner, 'save', record)[0], 200)
        work = self.api(self.learner, 'work')[1]['1:project']
        self.assertEqual(work['assessment']['kind'], 'tests')
        self.assertTrue(work['assessment']['hintUsed'])
        self.assertEqual(work['assessment']['source'], 'browser')
        self.api(self.learner, 'save', {'activity': '1:project', 'draft': 'print(24)'})
        self.assertEqual(self.api(self.learner, 'work')[1]['1:project']['status'], 'passed')
        self.api(self.learner, 'save', {'activity': '1:project', 'draft': 'broken('})
        changed = self.api(self.learner, 'work')[1]['1:project']
        self.assertEqual(changed['status'], '')
        self.assertIsNone(changed['assessment'])
        record['assessment']['checks'] = -1
        self.assertEqual(self.api(self.learner, 'save', record)[0], 400)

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

    def test_guest_can_read_three_lessons_and_owner_routes_are_private(self):
        status, catalog = self.api(self.learner, 'catalog')
        self.assertEqual(status, 200)
        self.assertEqual(len(catalog), 36)
        for day in range(1, 4):
            status, record = self.api(self.learner, f'lesson?day={day}')
            self.assertEqual(status, 200)
            self.assertTrue(record['topics'][0]['code'])
        for day in (4, 25, 36):
            self.assertEqual(self.api(self.learner, f'lesson?day={day}')[0], 401)
        self.assertEqual(self.api(self.learner, 'owner')[0], 401)
        for path in ('/course.json', '/ai-course.json', '/lesson-content-1.js', '/curriculum/lessons.json'):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                self.learner.open(self.base + path, timeout=5)
            self.assertEqual(error.exception.code, 404)
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'lesson?day=36')[0], 200)
        self.assertEqual(self.api(self.learner, 'owner')[0], 403)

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
        status, quiz = self.api(self.learner, 'quiz?day=1')
        self.assertEqual(status, 200)
        self.assertTrue(all(set(question) == {'question', 'choices'} for question in quiz['questions']))
        answers = [question['correct'] for question in QUIZZES['1']]
        status, guest_result = self.api(self.learner, 'quiz?day=1', {'answers': answers})
        self.assertEqual(status, 200)
        self.assertEqual(guest_result['score'], 15)
        self.assertIsNone(guest_result['record'])
        self.assertEqual(self.api(self.learner, 'quiz?day=4')[0], 401)
        self.assertEqual(self.api(self.learner, 'quiz?day=4', {'answers': answers})[0], 401)
        self.assertEqual(self.api(self.learner, 'quiz?day=1', {'answers': answers[:-1]})[0], 400)
        self.sign_up(self.learner)
        answers = [question['correct'] for question in QUIZZES['4']]
        result = self.api(self.learner, 'quiz?day=4', {'answers': answers})[1]
        self.assertEqual(result['record'], {'attempts': 1, 'bestScore': 15, 'lastScore': 15})
        wrong = [(answer + 1) % 4 for answer in answers]
        self.assertEqual(self.api(self.learner, 'quiz?day=4', {'answers': wrong})[1]['score'], 0)
        self.assertEqual(self.api(self.learner, 'quiz?day=4')[1]['record'],
                         {'attempts': 2, 'bestScore': 15, 'lastScore': 0})
        self.sign_up(self.peer, 'peer')
        self.assertIsNone(self.api(self.peer, 'quiz?day=4')[1]['record'])

    def test_review_queues_distinct_missed_concepts_and_limits_daily_practice(self):
        self.assertFalse(self.api(self.learner, 'review')[1].get('signedIn'))
        self.assertEqual(self.api(self.learner, 'review', {'id': '4:0', 'recalled': True})[0], 401)
        self.sign_up(self.learner)
        self.sign_up(self.peer, 'peer')
        right = [question['correct'] for question in QUIZZES['4']]
        wrong = [(answer + 1) % 4 for answer in right]
        self.assertEqual(self.api(self.learner, 'quiz?day=4', {'answers': right})[1]['reviewCount'], 0)
        self.assertGreater(self.api(self.learner, 'quiz?day=4', {'answers': wrong})[1]['reviewCount'], 3)
        queue = self.api(self.learner, 'review')[1]
        self.assertEqual(queue['due'], [])
        self.assertGreater(queue['pending'], 3)
        self.assertEqual(self.api(self.peer, 'review')[1]['pending'], 0)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute('UPDATE review_cards SET due_day = 1')
        queue = self.api(self.learner, 'review')[1]
        self.assertEqual(len(queue['due']), 3)
        first = queue['due'][0]
        self.assertTrue(first['prompt'] and first['expected'])
        self.assertTrue(all(first['prompt'] != item['question'] for item in QUIZZES['4']))
        assessment = {'id': first['id'], 'recalled': True}
        self.assertEqual(self.api(self.peer, 'review', assessment)[0], 409)
        self.assertEqual(self.api(self.learner, 'review', assessment)[1]['completed'], 1)
        self.assertEqual(self.api(self.learner, 'review', assessment)[0], 409)
        for card in queue['due'][1:]:
            self.assertEqual(self.api(self.learner, 'review', {'id': card['id'], 'recalled': False})[0], 200)
        queue = self.api(self.learner, 'review')[1]
        self.assertEqual(queue['completed'], 3)
        self.assertEqual(queue['due'], [])

    def test_learning_days_are_unique_and_drafts_do_not_extend_streak(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'save', {'activity': '1:exercise-1', 'draft': 'print(1)'})[0], 200)
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['currentStreak'], 0)
        today = datetime.now(timezone.utc).date()
        with closing(sqlite3.connect(self.database)) as db, db:
            learner_id = db.execute("SELECT id FROM users WHERE username = 'learner'").fetchone()[0]
            db.executemany('INSERT INTO learning_days(user_id,day) VALUES(?,?)',
                           [(learner_id, (today - timedelta(days=offset)).isoformat()) for offset in (1, 2, 4)])
        self.assertEqual(self.api(self.learner, 'me')[1]['user']['currentStreak'], 2)
        for activity in ('1:exercise-1', '1:exercise-2', '1:exercise-1'):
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
        self.assertEqual(self.api(self.learner, 'owner-picture?username=learner')[0], 403)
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
        for activity in ('1:exercise-1', '1:exercise-2', '1:project', '1:project', '2:exercise-1'):
            response = self.api(self.learner, 'save', {'activity': activity, 'draft': 'private notes', 'status': 'passed'})
            self.assertEqual(response[0], 200)
        self.assertEqual(self.api(self.learner, 'owner')[0], 403)
        snapshot = self.api(self.owner, 'owner')[1]
        self.assertEqual(len(snapshot['trend']), 14)
        day = datetime.now(timezone.utc).date().isoformat()
        self.assertEqual(snapshot['trend'][-1], {'date': day, 'signIns': 2, 'newLearners': 1,
                                                  'completions': 4, 'activeLearners': 1})
        self.assertEqual(snapshot['lessons'][:2], [{'day': 1, 'started': 1, 'completed': 1},
                                                   {'day': 2, 'started': 1, 'completed': 0}])
        learner = snapshot['learners'][0]
        self.assertEqual(learner['completedActivities'], 4)
        self.assertEqual(learner['completedDayNumbers'], [1])
        self.assertEqual(learner['startedDayNumbers'], [1, 2])
        self.assertEqual(learner['lastStudyDay'], day)
        self.assertTrue(learner['createdAt'])
        self.assertNotIn('private notes', json.dumps(snapshot))
        backup = self.database.with_name('backup.sqlite3')
        backup_database(self.database, backup)
        with closing(sqlite3.connect(backup)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM account_events WHERE kind='completion'").fetchone()[0], 4)
        with self.assertRaises(FileExistsError):
            backup_database(self.database, backup)

    def test_certificate_requires_every_day_and_final_project(self):
        self.sign_up(self.learner)
        self.assertEqual(self.api(self.learner, 'certificate', {})[0], 409)
        self.assertEqual(self.api(self.learner, 'import', {'records': [{'activity': '36:project', 'status': 'passed'}]})[0], 403)
        tasks = [(day['day'], task) for day in CATALOG for task in day['tasks'] if task['id'] in REQUIRED_TASKS]
        for day, task in tasks:
            if day == 36 and task['id'] == 'project':
                continue
            status = 'passed' if task['kind'] == 'python' else 'recorded'
            self.assertEqual(self.api(self.learner, 'save', {'activity': f"{day}:{task['id']}", 'draft': 'Verified sample', 'status': status})[0], 200)
        self.assertFalse(self.api(self.learner, 'certificate')[1]['eligible'])
        self.assertEqual(self.api(self.learner, 'save', {'activity': '36:project', 'status': 'passed', 'draft': 'Final model'})[0], 200)
        status, result = self.api(self.learner, 'certificate', {})
        self.assertEqual(status, 200)
        self.assertTrue(result['certificate']['code'])
        self.assertEqual(result['certificate'], self.api(self.learner, 'certificate', {})[1]['certificate'])
        self.sign_up(self.peer, 'peer')
        self.assertIsNone(self.api(self.peer, 'certificate')[1]['certificate'])
        self.assertEqual(self.api(self.peer, 'work')[1], {})

    def test_coding_review_queue_and_hint_tracking(self):
        self.sign_up(self.learner)
        status, queued = self.api(self.learner, 'review-queue', {'day': 10, 'taskId': 'debug', 'passed': True})
        self.assertEqual(status, 200)
        self.assertTrue(queued['queued'])
        self.assertEqual(queued['cardId'], '10:bus-fare')
        _, today_queue = self.api(self.learner, 'review')
        self.assertEqual(today_queue['due'], [])
        self.assertEqual(today_queue['pending'], 1)
        _, preview_queue = self.api(self.learner, 'review?preview=1')
        self.assertEqual(len(preview_queue['due']), 1)
        self.assertEqual(preview_queue['due'][0]['id'], '10:bus-fare')
        self.assertEqual(preview_queue['due'][0]['kind'], 'coding')
        status, after = self.api(self.learner, 'review?preview=1', {'id': '10:bus-fare', 'recalled': True, 'hintUsed': False})
        self.assertEqual(status, 200)
        self.assertEqual(after['completed'], 1)
        with closing(sqlite3.connect(self.database)) as db:
            hint_used = db.execute("SELECT hint_used FROM coding_review_cards WHERE card_id='10:bus-fare'").fetchone()[0]
            self.assertEqual(hint_used, 0)


if __name__ == '__main__':
    unittest.main()
