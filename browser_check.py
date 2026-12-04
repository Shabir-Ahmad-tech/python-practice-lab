"""Browser smoke check. Requires Playwright and Chrome."""

import argparse
import re
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from server import make_server, provision_admin


def check(page, base, skip_python, screenshots):
    page.goto(base, wait_until='domcontentloaded')
    expect(page.locator('.day')).to_have_count(30)
    expect(page.locator('.stage')).to_have_count(5)
    page.get_by_role('button', name='Step').click()
    expect(page.locator('#hero-state')).to_contain_text('total = 2')
    if screenshots:
        page.screenshot(path=str(screenshots / 'python-lab-desktop.png'), timeout=12000)
    page.get_by_role('link', name='Start day 1').click()
    expect(page.locator('.book-reading')).to_be_visible()
    expect(page.locator('.book-workbench')).to_be_visible()
    page.get_by_role('link', name='Practice this topic').click()
    expect(page.locator('#book-reading-title')).to_have_text('Your task')
    expect(page.locator('#book-editor')).to_be_editable()
    page.goto(base + '/#day/1/practice/practice', wait_until='domcontentloaded')
    expect(page.get_by_role('link', name='Practice', exact=True)).to_have_attribute('aria-current', 'page')
    expect(page.get_by_role('heading', name='Lesson summary')).to_have_count(0)
    editor = page.get_by_role('textbox', name='Python code')
    editor.fill('print(42)')
    if not skip_python:
        page.get_by_role('button', name='Check answer').click()
        expect(page.locator('#output')).to_have_text(re.compile('Passed|could not start|Error|did not load'), timeout=60000)
        assert 'Passed' in page.locator('#output').inner_text(), page.locator('#output').inner_text()
    else:
        page.get_by_role('button', name='Save draft').click()
        expect(page.locator('#message')).to_have_text('Draft saved.')
    page.reload(wait_until='domcontentloaded')
    expect(editor).to_have_value('print(42)')
    if not skip_python:
        editor.fill('while True: pass')
        page.get_by_role('button', name='Run', exact=True).click()
        page.get_by_role('button', name='Stop', exact=True).click()
        expect(page.locator('#output')).to_have_text('Run stopped.')
        editor.fill('print(3)')
        page.get_by_role('button', name='Check answer').click()
        expect(page.locator('#output')).to_contain_text('try again', timeout=60000)
        editor.fill('print(missing_name)')
        page.get_by_role('button', name='Run', exact=True).click()
        expect(page.locator('#output')).to_contain_text('NameError', timeout=60000)
    for width in (1024, 768, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        page.goto(base + '/#day/10/learn/topic-1', wait_until='domcontentloaded')
        expect(page.locator('.book-visual-state')).to_contain_text('count = 3')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}px'
    if screenshots:
        page.screenshot(path=str(screenshots / 'python-lab-mobile.png'), timeout=12000)
    page.get_by_role('button', name='Next step', exact=True).click()
    expect(page.locator('.book-visual-state')).to_contain_text('count -= 1')
    page.goto(base + '/#day/2/source-26', wait_until='domcontentloaded')
    expect(page.get_by_role('heading', name='Calculating area')).to_be_visible()
    page.goto(base + '/#day/29/lab', wait_until='domcontentloaded')
    expect(page.get_by_role('heading', name='Build a telemetry API')).to_be_visible()
    page.locator('#verification').fill('POST returned 201, and GET returned the saved reading.')
    page.get_by_role('button', name='Record completion').click()
    expect(page.locator('#message')).to_have_text('Activity complete · +10 XP')
    page.get_by_role('button', name='Record completion').click()
    expect(page.locator('#message')).to_have_text('Completion recorded.')
    page.goto(base + '/#course', wait_until='domcontentloaded')
    expect(page.locator('.course-progress strong')).to_have_text('10 XP' if skip_python else '20 XP')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')


def check_guided(page, base, skip_python):
    page.goto(base)
    page.get_by_role('link', name='Start learning').click()
    expect(page.get_by_role('heading', name='Make a café total')).to_be_visible()
    expect(page.locator('#guided-state')).to_contain_text('price')
    page.get_by_role('button', name='Next line').click()
    expect(page.locator('#guided-state')).to_contain_text('quantity')
    page.get_by_role('button', name='Previous line').click()
    expect(page.locator('#guided-state')).not_to_contain_text('quantity')
    page.get_by_role('button', name='12', exact=True).click()
    expect(page.locator('#guided-prediction')).to_contain_text('Correct')
    page.get_by_role('link', name='Make a decision').click()
    page.get_by_role('textbox', name='Your solution').fill('print("Free delivery")')
    if not skip_python:
        page.get_by_role('button', name='Check my code').click()
        expect(page.locator('#guided-result')).to_contain_text('Input 49', timeout=90000)
        expect(page.locator('#guided-result')).to_contain_text('Needs another try')
        page.get_by_role('textbox', name='Your solution').fill(
            'total = int(input())\nif total >= 50:\n    print("Free delivery")\nelse:\n    print("Delivery fee")'
        )
        page.get_by_role('button', name='Check my code').click()
        expect(page.locator('#guided-result')).to_contain_text('Lesson complete', timeout=90000)
    for width in (768, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-python', action='store_true')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as directory, make_server(Path(directory) / 'test.db') as server, sync_playwright() as playwright:
        provision_admin(server.database, 'owner', 'browser-test-password')
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            browser = playwright.chromium.launch(channel='chrome', headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            page.on('pageerror', lambda error: print(f'Browser error: {error}', flush=True))
            page.on('requestfailed', lambda request: print(f'Browser request failed: {request.url} {request.failure}', flush=True))
            base = f'http://127.0.0.1:{server.server_port}'
            check(page, base, args.skip_python, args.screenshots)
            check_guided(page, base, args.skip_python)
            check_invite(browser, base)
            browser.close()
            print('Browser checks passed.' + (' Python runtime skipped.' if args.skip_python else ''))
        finally:
            server.shutdown()
            thread.join()


def check_invite(browser, base):
    owner = browser.new_context(permissions=['clipboard-read', 'clipboard-write']).new_page()
    owner.goto(base + '/#account', wait_until='domcontentloaded')
    owner.get_by_label('Username').fill('owner')
    owner.get_by_label('Password').fill('browser-test-password')
    owner.get_by_role('button', name='Sign in').click()
    owner.get_by_role('link', name='Class', exact=True).click()
    owner.get_by_role('button', name='Create invite link').click()
    field = owner.get_by_label('Class invite link')
    expect(field).to_have_value(re.compile(r'/#join/[A-Za-z0-9_-]+$'))
    invite = field.input_value()
    owner.get_by_role('button', name='Copy link').click()
    expect(owner.locator('#message')).to_have_text('Invite link copied.')
    assert owner.evaluate('navigator.clipboard.readText()') == invite

    learner = browser.new_context(viewport={'width': 390, 'height': 844}).new_page()
    learner.goto(invite, wait_until='domcontentloaded')
    expect(learner.get_by_role('heading', name='Join Python Practice Lab')).to_be_visible()
    learner.get_by_label('Username').fill('classmate')
    learner.get_by_label('Password').fill('browser-test-password')
    learner.get_by_role('button', name='Create account').click()
    expect(learner.get_by_text('Your drafts stay private.', exact=False)).to_be_visible()
    learner.get_by_role('button', name='Join class').click()
    expect(learner.get_by_role('link', name='Go to the course')).to_be_visible()
    assert '#join/' not in learner.url
    learner.reload(wait_until='domcontentloaded')
    expect(learner.get_by_role('link', name='Go to the course')).to_be_visible()
    owner.reload(wait_until='domcontentloaded')
    expect(owner.get_by_text('classmate', exact=True)).to_be_visible()

    owner.get_by_text('Invite settings').click()
    owner.get_by_role('button', name='Replace link').click()
    expect(field).not_to_have_value(invite)
    second = browser.new_context().new_page()
    second.goto(invite, wait_until='domcontentloaded')
    second.get_by_label('Username').fill('other-learner')
    second.get_by_label('Password').fill('browser-test-password')
    second.get_by_role('button', name='Create account').click()
    second.get_by_role('button', name='Join class').click()
    expect(second.locator('#message')).to_contain_text('no longer valid')


if __name__ == '__main__':
    main()
