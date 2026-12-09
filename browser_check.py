"""Browser smoke check. Requires Playwright and Chrome."""

import argparse
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from server import make_server, provision_admin

PASSWORD = 'browser-test-password'


def auth(page, username, create=False):
    if create:
        page.locator('#auth').get_by_role('button', name='Create an account', exact=True).click()
    page.locator('#auth [name=username]').fill(username)
    page.locator('#auth [name=password]').fill(PASSWORD)
    if create:
        page.locator('#auth [name=confirmPassword]').fill(PASSWORD)
    page.locator('#auth').get_by_role('button', name='Create account' if create else 'Sign in', exact=True).click()
    expect(page.get_by_role('link', name='My account', exact=True)).to_be_visible()


def check(page, base, skip_python, screenshots):
    page.goto(base + '/#course', wait_until='domcontentloaded')
    expect(page.locator('.day')).to_have_count(48)
    expect(page.locator('.day-locked')).to_have_count(45)
    expect(page.locator('a[href^="#guided/"], a[href^="#sheets"]')).to_have_count(0)
    page.get_by_role('button', name='Step').click()
    expect(page.locator('#hero-state')).to_contain_text('total = 2')
    page.get_by_role('link', name='Start day 1').click()
    expect(page.locator('.book-reading')).to_be_visible()
    expect(page.locator('.book-workbench')).to_be_visible()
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

    page.goto(base + '/#certificate', wait_until='domcontentloaded')
    expect(page.get_by_role('heading', name='Certificate progress')).to_be_visible()
    expect(page.get_by_role('button', name='Get my certificate')).to_have_count(0)
    page.goto(base + '/#day/48/practice/project', wait_until='domcontentloaded')
    expect(page.locator('.book-position')).to_have_text('Final project')
    for width in (1024, 768, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        page.goto(base + '/#account', wait_until='domcontentloaded')
        expect(page.locator('#profile')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}px'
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
            check(browser.new_page(viewport={'width': 1440, 'height': 900}), base, args.skip_python, args.screenshots)
            check_owner(browser.new_page(viewport={'width': 1440, 'height': 900}), base)
            browser.close()
            print('Browser checks passed.' + (' Python runtime skipped.' if args.skip_python else ''))
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
