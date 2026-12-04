import json
import threading
import unittest
from http.cookiejar import CookieJar
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

ROOT = Path(__file__).parent


class CourseTest(unittest.TestCase):
    def test_order_and_activities(self):
        days = json.loads((ROOT / 'web/course.json').read_text(encoding='utf-8'))
        self.assertEqual([day['day'] for day in days], list(range(1, 31)))
        for day in days:
            self.assertTrue(day['source'].startswith('https://github.com/Asabeneh/'))
            self.assertTrue(day['tasks'])
            self.assertTrue(day['example']['code'])
            self.assertTrue(all(day['guide'][field] for field in ('concept', 'build', 'check')))
            self.assertEqual(len(day['guide']['ideas']), 3)
            ids = [task['id'] for task in day['tasks']]
            self.assertEqual([item for item in ids if item in {'exercise-1', 'exercise-2', 'project'}],
                             ['exercise-1', 'exercise-2', 'project'])
            self.assertEqual(len(ids), len(set(ids)))
            self.assertNotIn('loops-pilot', ids)
            for task in day['tasks']:
                self.assertIn(task['kind'], ('python', 'local', 'source'))
                self.assertTrue(task['prompt'])
        numbered = [task for day in days for task in day['tasks'] if task['id'].startswith('source-')]
        self.assertEqual(len(numbered), 308)
        self.assertTrue(all(task['focus'] for task in numbered))


class ClassroomTest(unittest.TestCase):
    def setUp(self):
        from server import make_server, provision_admin

        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        database = Path(tmp.name) / 'test.sqlite3'
        provision_admin(database, 'owner', 'a-test-password')
        self.server = make_server(database)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.base = f'http://127.0.0.1:{self.server.server_port}'
        self.owner = build_opener(HTTPCookieProcessor(CookieJar()))
        self.student = build_opener(HTTPCookieProcessor(CookieJar()))
        self.peer = build_opener(HTTPCookieProcessor(CookieJar()))

    def call(self, client, route, data=None):
        request = Request(self.base + '/api/' + route,
                          data=None if data is None else json.dumps(data).encode(),
                          headers={'Content-Type': 'application/json'})
        try:
            with client.open(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as error:
            with error:
                return error.code, json.load(error)

    def test_guided_curriculum_is_served_to_the_browser(self):
        with self.student.open(self.base + '/guided.js', timeout=5) as response:
            self.assertIn('javascript', response.headers['Content-Type'])
            self.assertIn(b'export const guidedLessons', response.read())

    def test_learning_assets_are_served_to_the_browser(self):
        assets = {
            '/learning.css': ('text/css', b'.book-spread'),
            '/lesson-reader.js': ('javascript', b'export function showBook'),
            '/topic-drills.js': ('javascript', b'export const topicDrills'),
            '/lesson-content-1.js': ('javascript', b'export const lessons1'),
            '/lesson-content-2.js': ('javascript', b'export const lessons2'),
            '/sheets.css': ('text/css', b'.sheet-command'),
            '/sheets.js': ('javascript', b'export function showSheets'),
            '/sheet-data.js': ('javascript', b'export const sheets'),
            '/sheet-demos.js': ('javascript', b'export const demos'),
        }
        for path, (mime, marker) in assets.items():
            with self.subTest(path=path), self.student.open(self.base + path, timeout=5) as response:
                self.assertIn(mime, response.headers['Content-Type'])
                self.assertIn(marker, response.read())

    def test_joined_learner_can_submit_lesson_exercise(self):
        password = 'a-test-password'
        self.assertEqual(self.call(self.owner, 'login', {'username': 'owner', 'password': password})[0], 200)
        self.assertEqual(self.call(self.student, 'signup', {'username': 'student', 'password': password})[0], 200)
        invite = self.call(self.owner, 'invite', {})[1]['invite']
        solution = 'print(sum(n for n in map(int, input().split()) if n > 0))'
        activity = '10:exercise-1'
        payload = {'activity': activity, 'text': solution}
        self.assertEqual(self.call(self.student, 'submit', payload)[0], 403)
        self.assertEqual(self.call(self.student, 'join', {'invite': invite})[0], 200)
        self.assertEqual(self.call(self.student, 'save', {'activity': activity, 'draft': solution, 'status': 'passed'})[0], 200)
        self.assertEqual(self.call(self.student, 'submit', payload)[0], 200)
        result = self.call(self.owner, 'class')[1]['students'][0]['work']
        self.assertEqual(result, [{'activity': activity, 'status': 'passed', 'submitted': solution}])

    def test_progress_and_work_are_scoped_to_learner_and_owner(self):
        password = 'a-test-password'
        self.assertEqual(self.call(self.owner, 'login', {'username': 'owner', 'password': password})[0], 200)
        self.assertEqual(self.call(self.student, 'signup', {'username': 'student', 'password': password})[0], 200)
        self.assertEqual(self.call(self.peer, 'signup', {'username': 'peer', 'password': password})[0], 200)
        invite = self.call(self.owner, 'invite', {})[1]['invite']
        self.assertEqual(self.call(self.student, 'join', {'invite': 'bad-invite'})[0], 400)
        self.assertEqual(self.call(self.student, 'save', {'activity': '1:practice', 'draft': 'before join', 'status': 'passed'})[0], 200)
        self.assertEqual(self.call(self.student, 'join', {'invite': invite})[0], 200)
        self.assertEqual(self.call(self.owner, 'class')[1]['students'][0]['work'], [])
        self.assertEqual(self.call(self.student, 'save', {'activity': '20:lab', 'draft': ' ', 'status': 'recorded'})[0], 400)
        self.assertEqual(self.call(self.student, 'save', {'activity': '2:practice', 'draft': 'private', 'status': 'passed'})[0], 200)
        self.assertEqual(self.call(self.student, 'submit', {'activity': '2:practice', 'text': 'print(6)'})[0], 200)
        self.assertEqual(self.call(self.student, 'work')[1]['2:practice']['draft'], 'private')
        self.assertEqual(self.call(self.peer, 'work')[1], {})
        self.assertEqual(self.call(self.peer, 'class')[0], 403)
        self.assertEqual(self.call(self.owner, 'work')[1], {})
        record = self.call(self.owner, 'class')[1]['students'][0]['work'][0]
        self.assertEqual(record, {'activity': '2:practice', 'status': 'passed', 'submitted': 'print(6)'})


if __name__ == '__main__':
    unittest.main()
