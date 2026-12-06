"""Browser smoke check. Requires Playwright and Chrome."""

import argparse
import sys
import sqlite3
import threading
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import make_server, provision_admin

PASSWORD = 'browser-test-password'


def auth(page, username, create=False):
    page.locator('#auth [name=username]').fill(username)
    page.locator('#auth [name=password]').fill(PASSWORD)
    page.locator('#auth').get_by_role('button', name='Create account' if create else 'Sign in', exact=True).click()
    expect(page.get_by_role('link', name='My account', exact=True)).to_be_visible()


def check(page, base, database, skip_python, screenshots):
    page.goto(base + '/#course', wait_until='domcontentloaded')
    expect(page.locator('.day')).to_have_count(36)
    expect(page.locator('.day-locked')).to_have_count(33)
    expect(page.locator('#finder-status')).to_have_text('Pick up from Day 1.')
    expect(page.locator('a[href^="#guided/"], a[href^="#sheets"]')).to_have_count(0)
    page.get_by_role('button', name='Step').click()
    expect(page.locator('#hero-state')).to_contain_text('total = 2')
    page.get_by_role('link', name='Start day 1').click()
    expect(page.locator('.book-reading')).to_be_visible()
    expect(page.locator('.book-workbench')).to_be_visible()
    starter = page.locator('#book-editor')
    expect(starter).to_be_visible()
    assert starter.input_value().strip(), 'Day 1 should open with code in the editor'
    if screenshots:
        page.screenshot(path=str(screenshots / 'lesson-start.png'))
    if not skip_python:
        page.locator('#book-run').click()
        expect(page.locator('#book-output')).to_have_attribute('data-result', 'ran', timeout=90000)
    page.get_by_role('link', name='Practice this topic').click()
    expect(page.locator('#book-reading-title')).to_have_text('Your task')

    page.goto(base + '/#day/4/learn', wait_until='domcontentloaded')
    expect(page.locator('#auth')).to_be_visible()
    expect(page.locator('.book-reading')).to_have_count(0)
    auth(page, 'sample-learner', create=True)
    expect(page.locator('.book .eyebrow')).to_contain_text('Day 04')
    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_label('Display name').fill('Sample Learner')
    page.locator('[name=birthDate]').fill('2001-02-03')
    page.get_by_role('button', name='Save profile').click()
    expect(page.get_by_role('heading', name='Sample Learner')).to_be_visible()
    expect(page.locator('[name=birthDate]')).to_have_value('2001-02-03')
    if screenshots:
        page.screenshot(path=str(screenshots / 'learner-dashboard.png'))

    page.goto(base + '/#day/1/practice/practice', wait_until='domcontentloaded')
    editor = page.get_by_role('textbox', name='Python code')
    editor.fill('print(42)')
    if not skip_python:
        page.get_by_role('button', name='Check answer').click()
        expect(page.locator('#output')).to_contain_text('Passed', timeout=90000)
    else:
        page.get_by_role('button', name='Save draft').click()
        expect(page.locator('#message')).to_have_text('Draft saved.')
    page.reload(wait_until='domcontentloaded')
    expect(editor).to_have_value('print(42)')

    page.goto(base + '/#account', wait_until='domcontentloaded')
    resume = page.get_by_role('link', name='Continue learning')
    expect(resume).to_have_attribute('href', '#day/1/practice/practice')
    resume.click()
    expect(editor).to_have_value('print(42)')

    draft_url = base + '/#day/1/practice/exercise-1'
    page.goto(draft_url, wait_until='domcontentloaded')
    draft = page.locator('#book-editor')
    draft.fill('print("first device")')
    with page.expect_response(lambda response: response.url.endswith('/api/save') and response.ok):
        page.get_by_role('button', name='Save draft').click()
    second_device = page.context.browser.new_page()
    try:
        second_device.goto(base + '/#account', wait_until='domcontentloaded')
        auth(second_device, 'sample-learner')
        second_device.goto(draft_url, wait_until='domcontentloaded')
        second_draft = second_device.locator('#book-editor')
        expect(second_draft).to_have_value('print("first device")')
        second_draft.fill('print("second device")')
        with second_device.expect_response(lambda response: response.url.endswith('/api/save') and response.ok):
            second_device.get_by_role('button', name='Save draft').click()
    finally:
        second_device.close()
    page.reload(wait_until='domcontentloaded')
    expect(draft).to_have_value('print("second device")')

    if not skip_python:
        page.goto(base + '/#day/4/practice/exercise-1', wait_until='domcontentloaded')
        answer = page.locator('#book-editor')
        check_answer = page.get_by_role('button', name='Check answer')
        feedback = page.locator('#book-output')
        heading = "heading = '  River   TRAIL\\tGuide '\n"
        answer.fill(heading + "print('river-trail-guide')")
        check_answer.click()
        expect(feedback).to_have_attribute('data-result', 'fail', timeout=90000)
        expect(feedback).to_contain_text('Mixed case and extra whitespace')
        answer.fill(heading + "print('-'.join(heading.lower().split()))")
        check_answer.click()
        expect(feedback).to_have_attribute('data-result', 'pass', timeout=90000)

    page.goto(base + '/#certificate', wait_until='domcontentloaded')
    expect(page.get_by_role('heading', name='Certificate progress')).to_be_visible()
    expect(page.get_by_role('button', name='Get my certificate')).to_have_count(0)
    page.goto(base + '/#day/36/practice/project', wait_until='domcontentloaded')
    expect(page.locator('.book-position')).to_have_text('Final project')
    for width in (1024, 768, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        page.goto(base + '/#account', wait_until='domcontentloaded')
        expect(page.locator('#profile')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}px'

    page.goto(base + '/#day/29/learn', wait_until='domcontentloaded')
    expect(page.locator('#book-editor')).to_be_visible()
    assert page.locator('#book-editor').input_value().strip(), 'A local-first topic needs a browser example'
    assert page.locator('#book-run').bounding_box()['y'] < 650, 'The mobile example should open above the reading'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Lesson overflow on mobile'
    if screenshots:
        page.screenshot(path=str(screenshots / 'lesson-mobile.png'), full_page=True)

    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_role('link', name='Quick review', exact=True).click()
    expect(page.get_by_role('heading', name='Quick review')).to_be_visible()
    expect(page.get_by_role('heading', name='No prompts due today')).to_be_visible()
    page.goto(base + '/#day/4/quiz', wait_until='domcontentloaded')
    for level in ('Easy', 'Medium', 'Hard'):
        page.get_by_role('button', name=level, exact=True).click()
        for question in page.locator('.quiz-question:visible').all():
            question.get_by_role('radio').first.check()
    page.get_by_role('button', name='Check answers').click()
    expect(page.locator('#quiz-results')).to_be_visible()
    with closing(sqlite3.connect(database)) as db, db:
        db.execute('UPDATE review_cards SET due_day = 0')
    page.goto(base + '/#review', wait_until='domcontentloaded')
    page.get_by_label('Your answer').fill('My attempt before viewing the reference')
    page.get_by_role('button', name='Show reference').click()
    expect(page.get_by_role('heading', name='Reference answer')).to_be_visible()
    with page.expect_response(lambda response: response.url.endswith('/api/review') and response.ok):
        page.get_by_role('button', name='I recalled it').click()

    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_role('link', name='Build a project').click()
    expect(page.get_by_role('heading', name='CSV data quality tool')).to_be_visible()
    expect(page).to_have_url(base + '/#build/1')
    project_draft = page.get_by_label('validator.py draft')
    expect(project_draft).to_have_value('')
    project_draft.fill('def validate_rows(rows):\n    return {"valid": [], "errors": []}')
    if not skip_python:
        page.get_by_role('button', name='Check the sample').click()
        expect(page.locator('#project-output')).to_have_attribute('data-result', 'fail', timeout=90000)
    page.reload(wait_until='domcontentloaded')
    expect(project_draft).to_contain_text('def validate_rows')
    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_role('button', name='Sign out').click()
    expect(page.locator('#auth')).to_be_visible()


def check_owner(page, base):
    page.goto(base + '/#owner', wait_until='domcontentloaded')
    auth(page, 'owner')
    expect(page.get_by_role('heading', name='Learner activity')).to_be_visible()
    expect(page.get_by_role('row').filter(has_text='sample-learner')).to_be_visible()
    expect(page.get_by_text('2001-02-03')).to_have_count(0)
    page.locator('#owner-trend-metric').select_option('signIns')
    expect(page.locator('.owner-trend-summary')).to_contain_text('Sign-ins')
    page.locator('#owner-lesson-stage').select_option('0')
    expect(page.locator('#owner-lesson-rows tr')).to_have_count(6)
    page.locator('#owner-learner-search').fill('sample-learner')
    page.locator('[data-owner-learner="sample-learner"]').click()
    expect(page.get_by_role('dialog')).to_contain_text('Lesson-by-lesson progress')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-python', action='store_true')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as directory, make_server(Path(directory) / 'test.db') as server, sync_playwright() as playwright:
        provision_admin(server.database, 'owner', PASSWORD)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            browser = playwright.chromium.launch(channel='chrome', headless=True)
            base = f'http://127.0.0.1:{server.server_port}'
            check(browser.new_page(viewport={'width': 1440, 'height': 900}), base, server.database, args.skip_python, args.screenshots)
            check_owner(browser.new_page(viewport={'width': 1440, 'height': 900}), base)
            browser.close()
            print('Browser checks passed.' + (' Python runtime skipped.' if args.skip_python else ''))
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
