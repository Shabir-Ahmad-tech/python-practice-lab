"""Browser smoke check. Requires Playwright and Chrome."""

import argparse
import base64
import json
import sqlite3
import sys
import threading
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import make_server, provision_admin  # noqa: E402

CURRICULUM = ROOT / 'curriculum'
CATALOG = json.loads((CURRICULUM / 'catalog.json').read_text(encoding='utf-8'))
LESSONS = json.loads((CURRICULUM / 'lessons.json').read_text(encoding='utf-8'))
PASSWORD = 'browser-test-password'


blocked = []   # anything the safety headers in vercel.json stopped a page from doing


def open_page(browser, **options):
    page = browser.new_page(**options)
    page.on('console', lambda message: 'Content Security Policy' in message.text and blocked.append(message.text))
    return page


def auth(page, username, create=False):
    if create:
        page.locator('#auth').get_by_role('button', name='Create an account', exact=True).click()
    page.locator('#auth [name=username]').fill(username)
    page.locator('#auth [name=password]').fill(PASSWORD)
    if create:
        page.locator('#auth [name=confirmPassword]').fill(PASSWORD)
    page.locator('#auth').get_by_role('button', name='Create account' if create else 'Sign in', exact=True).click()
    if create:
        save_recovery_code(page)
    expect(page.get_by_role('link', name='My account', exact=True)).to_be_visible()


def save_recovery_code(page):
    expect(page.get_by_role('heading', name='Save your recovery code')).to_be_visible()
    code = page.locator('#recovery-code').inner_text()
    expect(page.locator('#recovery-done')).to_be_disabled()
    page.locator('#saved-code').check()
    page.locator('#recovery-done').click()
    return code


def fill_new_password(page, password):
    page.locator('#recover [name=newPassword]').fill(password)
    page.locator('#recover [name=confirmPassword]').fill(password)
    page.get_by_role('button', name='Set new password').click()


def check_recovery(page, base, database, screenshots):
    """Forgotten password, an older account without a code, and a reset link from the owner."""
    def shot(name):
        if screenshots:
            page.screenshot(path=str(screenshots / f'{name}.png'), full_page=True)

    def sign_out():
        page.goto(base + '/#account', wait_until='domcontentloaded')
        page.get_by_role('button', name='Sign out').click()
        expect(page.locator('#auth')).to_be_visible()

    page.goto(base + '/#account', wait_until='domcontentloaded')
    expect(page.locator('body')).not_to_contain_text('wner')
    page.get_by_role('button', name='Create an account', exact=True).click()
    page.locator('#auth [name=username]').fill('forgetful')
    page.locator('#auth [name=password]').fill(PASSWORD)
    page.locator('#auth [name=confirmPassword]').fill(PASSWORD)
    page.get_by_role('button', name='Create account', exact=True).click()
    expect(page.locator('#recovery-code')).to_be_visible()
    shot('recovery-code')
    code = save_recovery_code(page)
    expect(page.locator('#owner-link')).to_have_count(0)
    page.goto(base + '/#owner', wait_until='domcontentloaded')
    expect(page.locator('.path-card').first).to_be_visible()
    expect(page.locator('main')).not_to_contain_text('Owner')
    sign_out()

    page.get_by_role('link', name='Forgot your password?').click()
    page.locator('#recover [name=username]').fill('forgetful')
    page.locator('#recover [name=code]').fill(code.lower())
    shot('recover')
    fill_new_password(page, 'second-password')
    assert save_recovery_code(page) != code
    expect(page.locator('.path-card').first).to_be_visible()
    sign_out()

    with closing(sqlite3.connect(database)) as db, db:
        db.execute('DELETE FROM account_recovery')   # like an account from before recovery codes
    page.locator('#auth [name=username]').fill('forgetful')
    page.locator('#auth [name=password]').fill('second-password')
    page.locator('#auth').get_by_role('button', name='Sign in', exact=True).click()
    shot('offer-code')
    page.get_by_role('button', name='Create my recovery code').click()
    save_recovery_code(page)
    expect(page.locator('#new-code')).to_be_visible()
    sign_out()


def open_reset_link(page, link, screenshots):
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(link, wait_until='domcontentloaded')
    expect(page.locator('#recover [name=username]')).to_have_value('forgetful')
    assert page.url.endswith('#recover'), 'The code must not stay in the address bar'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if screenshots:
        page.screenshot(path=str(screenshots / 'reset-link-mobile.png'), full_page=True)
    fill_new_password(page, 'third-password')
    expect(page.locator('#recovery-code')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')


def answer_placement(page, base, known_chapters):
    """Answer correctly for the first chapters only; the rest stay on “I don’t know”."""
    page.goto(base + '/#home', wait_until='domcontentloaded')   # leave an earlier result first
    page.goto(base + '/#placement', wait_until='domcontentloaded')
    expect(page.locator('#placement-form fieldset')).to_have_count(len(CATALOG['placement']))
    for index, question in enumerate(CATALOG['placement']):
        if question['chapter'] <= known_chapters:
            page.locator(f'[name=p{index}][value="{question["correct"]}"]').check()
    page.get_by_role('button', name='See my result').click()


def check(page, base, skip_python, screenshots):
    fundamentals = CATALOG['paths'][0]
    lessons = {lesson['day']: lesson for lesson in CATALOG['lessons']}
    first_of = {chapter['number']: lessons[chapter['lessons'][0]] for chapter in CATALOG['chapters']}
    locked = next(lesson for lesson in CATALOG['lessons'] if not lesson['free'])

    page.goto(base + '/#home', wait_until='domcontentloaded')
    expect(page.locator('.path-card')).to_have_count(len(CATALOG['paths']))
    page.goto(base + '/#path/fundamentals', wait_until='domcontentloaded')
    expect(page.locator('.chapter-card')).to_have_count(len(fundamentals['chapters']) + 1)
    expect(page.locator('.lesson-row.locked').first).to_be_visible()

    page.goto(base + f'/#lesson/{locked["day"]}', wait_until='domcontentloaded')
    expect(page.locator('#auth')).to_be_visible()
    expect(page.locator('.learn-panel')).to_have_count(0)
    auth(page, 'sample-learner', create=True)

    answer_placement(page, base, 0)
    expect(page.get_by_role('heading', name='Start from the beginning')).to_be_visible()
    answer_placement(page, base, 3)
    expect(page.get_by_role('heading', name='You can skip 3 chapters')).to_be_visible()
    if screenshots:
        page.screenshot(path=str(screenshots / 'placement-result.png'))
    expect(page.get_by_role('link', name='Start with')).to_have_attribute('href', f'#lesson/{first_of[4]["day"]}')
    page.wait_for_timeout(1500)   # the learner record is saved in the background
    page.goto(base + '/#path/fundamentals', wait_until='domcontentloaded')
    page.reload(wait_until='domcontentloaded')
    expect(page.locator('.tested-out')).to_have_count(3)

    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_label('Display name').fill('Sample Learner')
    # Choosing a picture saves it at once, shows it everywhere, and keeps what was typed.
    gif = base64.b64decode('R0lGODlhAQABAIAAAP8AAP///yH5BAAAAAAALAAAAAABAAEAAAICRAEAOw==')
    page.locator('[name=picture]').set_input_files({'name': 'me.gif', 'mimeType': 'image/gif', 'buffer': gif})
    expect(page.locator('#avatar-status')).to_have_text('Profile picture saved.')
    expect(page.locator('img.account-avatar')).to_have_count(3)
    expect(page.get_by_label('Display name')).to_have_value('Sample Learner')
    page.locator('[name=picture]').set_input_files({'name': 'me.heic', 'mimeType': 'image/heic', 'buffer': b'not a picture'})
    expect(page.locator('#avatar-status')).to_contain_text('can’t open that file')
    page.locator('[name=birthDate]').fill('2001-02-03')
    page.get_by_role('button', name='Save profile').click()
    expect(page.get_by_role('heading', name='Sample Learner')).to_be_visible()
    expect(page.locator('[name=birthDate]')).to_have_value('2001-02-03')
    if screenshots:
        page.screenshot(path=str(screenshots / 'learner-dashboard.png'))

    lesson, card, solution = next(
        (day, index, item['solution']) for day, record in LESSONS.items()
        for index, item in enumerate(record['lesson']['cards']) if item['type'] == 'code')
    page.goto(base + f'/#lesson/{lesson}/{card}', wait_until='domcontentloaded')
    if not skip_python:
        code_editor(page).fill('total = 5\nprint(totl)\n')
        page.get_by_role('button', name='Check my work').click()
        expect(page.locator('.error-help')).to_contain_text('Did you mean total?', timeout=90000)
        expect(page.locator('#output')).not_to_contain_text('_pyodide')
        page.get_by_role('button', name='Show me line 2').click()
        assert page.evaluate('getSelection().toString()') == 'print(totl)'
        expect(page.locator('.cm-error-line')).to_have_text('print(totl)')
        page.get_by_text('I’m stuck').click()
        page.locator('#stuck-form textarea').fill('What is <b>totl</b>?')
        page.get_by_role('button', name='Send note').click()
        expect(page.locator('#stuck-status')).to_contain_text('Sent')
        if screenshots:
            page.screenshot(path=str(screenshots / 'error-help.png'), full_page=True)
        code_editor(page).fill('print("hi"')
        page.locator('#steps').click()
        expect(page.locator('.stepper .error-help')).to_contain_text('never closed', timeout=30000)
        page.locator('.stepper').get_by_role('button', name='Back').click()
    code_editor(page).fill(solution)
    if not skip_python:
        page.get_by_role('button', name='Check my work').click()
        expect(page.locator('#output')).to_have_attribute('data-result', 'pass', timeout=90000)
        expect(page.locator('.error-help')).to_have_count(0)
        page.goto(base + '/#lesson/1/0', wait_until='domcontentloaded')
        page.locator('#steps').click()
        expect(page.locator('.step-count')).to_be_visible(timeout=30000)

    # A right answer earns XP and is scheduled for review. Both must be saved.
    day, index, card_info = next(
        (day, index, item) for day, record in LESSONS.items()
        for index, item in enumerate(record['lesson']['cards']) if item['type'] == 'predict')
    page.goto(base + f'/#lesson/{day}/{index}', wait_until='domcontentloaded')
    page.locator(f'[data-choice="{card_info["correct"]}"]').click()
    expect(page.locator('#explanation')).to_contain_text('Correct')
    page.wait_for_timeout(1000)   # the learner record is saved in the background
    saved = json.loads(page.evaluate("fetch('/api/me').then(response => response.json())")['work']['0:state']['draft'])
    assert sum(saved['xp'].values()) >= 10 and f'{day}:{card_info["id"]}' in saved['review'], saved

    page.goto(base + '/#certificate', wait_until='domcontentloaded')
    expect(page.get_by_role('heading', name='Certificate progress')).to_be_visible()
    expect(page.get_by_role('button', name='Get my certificate')).to_have_count(0)
    for width in (1024, 768, 390):
        page.set_viewport_size({'width': width, 'height': 844})
        for route in ('home', 'path/fundamentals', f'lesson/{lesson}/{card}', 'quiz/1', 'cheatsheet/1', 'placement', 'account'):
            page.goto(base + '/#' + route, wait_until='domcontentloaded')
            expect(page.locator('main h1, main h2').first).to_be_visible()
            page.wait_for_timeout(200)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}px on {route}'
            if screenshots and width != 768:
                page.screenshot(path=str(screenshots / f'{width}-{route.replace("/", "-")}.png'), full_page=True)
    expect(page.locator('#profile')).to_be_visible()
    page.get_by_role('button', name='Sign out').click()
    expect(page.locator('#auth')).to_be_visible()


def check_owner(page, base, screenshots, skip_python):
    page.goto(base + '/#account', wait_until='domcontentloaded')
    auth(page, 'owner')   # an ordinary sign-in opens the dashboard for the owner
    expect(page.get_by_role('link', name='Owner dashboard')).to_be_visible()
    expect(page.get_by_role('heading', name='Learner activity')).to_be_visible()
    expect(page.get_by_role('row').filter(has_text='sample-learner')).to_be_visible()
    expect(page.get_by_text('2001-02-03')).to_have_count(0)
    if not skip_python:
        expect(page.locator('#owner-help')).to_contain_text('What is <b>totl</b>?')
        expect(page.locator('.owner-help-grid .owner-table tbody tr')).to_have_count(1)
        if screenshots:
            page.screenshot(path=str(screenshots / 'owner-help.png'), full_page=True)
        page.get_by_role('button', name='Mark as done').click()
        expect(page.locator('#owner-help-empty')).to_be_visible()
    page.locator('#owner-trend-metric').select_option('signIns')
    expect(page.locator('.owner-trend-summary')).to_contain_text('Sign-ins')
    page.locator('#owner-lesson-stage').select_option('fundamentals')
    expect(page.locator('#owner-lesson-rows tr')).to_have_count(
        sum(lesson['path'] == 'fundamentals' for lesson in CATALOG['lessons']))
    page.locator('#owner-learner-search').fill('sample-learner')
    page.locator('[data-owner-learner="sample-learner"]').click()
    expect(page.get_by_role('dialog')).to_contain_text('Lesson-by-lesson progress')
    page.get_by_role('dialog').get_by_role('button', name='Close').click()
    page.locator('#owner-learner-search').fill('forgetful')
    page.locator('[data-owner-learner="forgetful"]').click()
    page.get_by_role('button', name='Create reset link').click()
    expect(page.locator('#owner-reset-link')).to_be_visible()
    if screenshots:
        page.screenshot(path=str(screenshots / 'owner-reset.png'))
    return page.locator('#owner-reset-link').input_value()


def check_deletion(page, owner_page, base, screenshots):
    """`page` is signed in as forgetful, who leaves. The owner then removes sample-learner."""
    page.locator('#saved-code').check()
    page.locator('#recovery-done').click()
    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_text('Delete my account', exact=True).click()
    page.locator('#delete-account [name=currentPassword]').fill('not-my-password')
    page.get_by_role('button', name='Delete my account for good').click()
    expect(page.locator('#delete-status')).to_contain_text('did not match')
    if screenshots:
        page.screenshot(path=str(screenshots / 'delete-account-mobile.png'), full_page=True)
    page.locator('#delete-account [name=currentPassword]').fill('third-password')
    page.get_by_role('button', name='Delete my account for good').click()
    expect(page.get_by_role('heading', name='Everything is erased')).to_be_visible()
    expect(page.get_by_role('link', name='Sign in')).to_be_visible()

    owner_page.goto(base + '/#owner', wait_until='domcontentloaded')
    owner_page.reload(wait_until='domcontentloaded')
    expect(owner_page.locator('[data-owner-learner="forgetful"]')).to_have_count(0)
    owner_page.locator('[data-owner-learner="sample-learner"]').click()
    owner_page.get_by_text('Delete this learner').click()
    button = owner_page.get_by_role('button', name='Delete for good')
    owner_page.locator('#owner-delete [name=username]').fill('sample')
    expect(button).to_be_disabled()
    owner_page.locator('#owner-delete [name=username]').fill('sample-learner')
    if screenshots:
        owner_page.wait_for_timeout(500)
        owner_page.screenshot(path=str(screenshots / 'owner-delete.png'))
    button.click()
    expect(owner_page.locator('#owner-notice')).to_contain_text('@sample-learner')
    expect(owner_page.locator('[data-owner-learner]')).to_have_count(0)


def code_editor(page):
    return page.locator('.cm-content[aria-label="solution.py"]')


def first_exercise():
    return next(f'/#lesson/{day}/{index}' for day, record in LESSONS.items()
                for index, item in enumerate(record['lesson']['cards']) if item['type'] == 'code')


def check_code_editor(browser, base, screenshots):
    """Typing feels like a real editor, work is kept, and a plain box remains if the editor can't load."""
    page = open_page(browser, viewport={'width': 390, 'height': 844})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    code = page.locator('#code')   # the hidden plain box always holds the same text
    page.goto(base + first_exercise(), wait_until='domcontentloaded')
    expect(page.locator('.cm-lineNumbers')).to_be_visible()
    starter = code.input_value()
    code_editor(page).press('Control+a')
    page.keyboard.type('def add(a, b):\nreturn a + b\n')
    page.keyboard.press('Shift+Tab')
    page.keyboard.type('print(add(1, 2))')
    expect(code).to_have_value('def add(a, b):\n    return a + b\nprint(add(1, 2))')
    assert page.locator('.cm-line').first.locator('span').count() >= 2, 'The code must be coloured'
    if screenshots:
        page.screenshot(path=str(screenshots / 'code-editor-mobile.png'), full_page=True)
    page.keyboard.press('Enter')
    page.keyboard.type('#')
    page.keyboard.press('Tab')
    expect(code).to_have_value('def add(a, b):\n    return a + b\nprint(add(1, 2))\n#   ')
    page.reload(wait_until='domcontentloaded')
    expect(code).to_have_value('def add(a, b):\n    return a + b\nprint(add(1, 2))\n#   ')
    expect(page.locator('.cm-lineNumbers')).to_be_visible()
    page.get_by_role('button', name='Reset').click()
    expect(code).to_have_value(starter)
    page.reload(wait_until='domcontentloaded')
    expect(code).to_have_value(starter)
    expect(page.locator('.cm-lineNumbers')).to_be_visible()

    suggestions = page.locator('.cm-tooltip-autocomplete li')
    code_editor(page).fill('name = "Ada"\n')
    code_editor(page).press('Control+End')
    page.keyboard.type('pri')
    expect(suggestions.first).to_contain_text('print')
    page.keyboard.press('Tab')
    page.keyboard.type('(')
    expect(page.locator('.cm-about')).to_contain_text('Shows values on the screen')
    page.keyboard.type('name.')
    expect(page.get_by_role('option', name='upper', exact=True)).to_be_visible()
    page.keyboard.type('upp')
    page.keyboard.press('Tab')
    page.keyboard.type('()')
    expect(code).to_have_value('name = "Ada"\nprint(name.upper())')
    page.keyboard.press('End')
    page.keyboard.press('Enter')
    page.keyboard.type('nam')
    expect(suggestions.first).to_contain_text('name')
    page.keyboard.press('Enter')   # Enter never takes a suggestion the learner didn't choose
    expect(code).to_have_value('name = "Ada"\nprint(name.upper())\nnam\n')
    code_editor(page).fill('y' * 22000)
    page.keyboard.type('zz')
    expect(code).to_have_value('y' * 22000)
    code_editor(page).press('Escape')   # closes any suggestions
    page.keyboard.press('Escape')   # lets Tab leave the editor
    page.keyboard.press('Tab')
    expect(page.locator('#run')).to_be_focused()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors, errors

    plain = open_page(browser)
    plain.route('**/codemirror.js', lambda route: route.abort())
    plain.goto(base + first_exercise(), wait_until='domcontentloaded')
    plain.wait_for_timeout(500)
    expect(plain.locator('textarea#code')).to_be_visible()
    plain.locator('#code').fill('if True:')
    plain.locator('#code').press('End')
    plain.keyboard.press('Enter')
    plain.keyboard.type('print(1)')
    plain.reload(wait_until='domcontentloaded')
    expect(plain.locator('#code')).to_have_value('if True:\n    print(1)')


def check_privacy(page, base, screenshots):
    page.goto(base + '/#account', wait_until='domcontentloaded')
    page.get_by_role('button', name='Create an account', exact=True).click()
    page.get_by_role('link', name='what we keep about you').click()
    expect(page.get_by_role('heading', name='Your privacy')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if screenshots:
        page.wait_for_timeout(700)
        page.screenshot(path=str(screenshots / f"privacy-{page.viewport_size['width']}.png"), full_page=True)
    page.locator('footer').get_by_role('link', name='Privacy').click()
    page.locator('.privacy').get_by_role('link', name='My account').first.click()
    expect(page.locator('#auth')).to_be_visible()


def check_phone(page, base, owner=False):
    """Nothing runs off the side of a small phone."""
    ordering = next(f'#lesson/{day}/{index}' for day, record in LESSONS.items() for index, item in enumerate(record['lesson']['cards'])
                    if item['type'] == 'order' and day != '1')
    page.set_viewport_size({'width': 320, 'height': 700})
    for address in ['#owner'] if owner else ['#home', '#path/fundamentals', '#account', '#certificate', '#quiz/1', '#cheatsheet/1', ordering]:
        page.goto(f'{base}/{address}', wait_until='domcontentloaded')
        page.wait_for_timeout(600)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{address} is too wide for a phone'


def check_error_alert(browser, owner_page, base, screenshots):
    """A mistake in a page reaches the owner, and a browser that got a mix of old and new files recovers by itself."""
    visitor = open_page(browser)
    visitor.goto(base + '/#quiz/1', wait_until='domcontentloaded')
    expect(visitor.locator('.quiz-choices').first).to_be_visible()
    with visitor.expect_response('**/api/problem'):
        visitor.evaluate("dispatchEvent(new ErrorEvent('error', { message: 'the test broke this page', filename: location.origin + '/quiz.js' }))")
    owner_page.goto(base + '/#owner', wait_until='domcontentloaded')
    owner_page.reload(wait_until='domcontentloaded')
    problem = owner_page.locator('.owner-problems li')
    expect(problem).to_contain_text('the test broke this page')
    expect(problem).to_contain_text('/quiz/1')
    if screenshots:
        owner_page.wait_for_timeout(700)
        owner_page.screenshot(path=str(screenshots / 'owner-problems.png'))
    owner_page.get_by_role('button', name='Mark as fixed').click()
    expect(owner_page.locator('.owner-problems')).to_have_count(0)

    mixed = open_page(browser)
    old_files = iter(['export const nothing = 1;'])
    mixed.route('**/progress.js', lambda route: route.fulfill(body=body, content_type='text/javascript') if (body := next(old_files, None)) else route.continue_())
    mixed.goto(base + '/', wait_until='domcontentloaded')
    expect(mixed.locator('.home-hero')).to_be_visible(timeout=15000)


def check_stuck_note(page, base, text):
    """Guests and the owner see the button too, with an explanation instead of the form."""
    page.goto(base + '/#lesson/1/3', wait_until='domcontentloaded')
    page.get_by_text('I’m stuck').click()
    expect(page.locator('.stuck')).to_contain_text(text)
    expect(page.locator('#stuck-form')).to_have_count(0)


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
            check(open_page(browser, viewport={'width': 1440, 'height': 900}), base, args.skip_python, args.screenshots)
            check_code_editor(browser, base, args.screenshots)
            for width in (390, 1280):
                check_privacy(open_page(browser, viewport={'width': width, 'height': 844}), base, args.screenshots)
            check_stuck_note(open_page(browser), base, 'create a free account')
            check_recovery(open_page(browser, viewport={'width': 1440, 'height': 900}), base, server.database, args.screenshots)
            owner_page = open_page(browser, viewport={'width': 1440, 'height': 900})
            link = check_owner(owner_page, base, args.screenshots, args.skip_python)
            check_stuck_note(owner_page, base, 'Learners can send you a note')
            check_error_alert(browser, owner_page, base, args.screenshots)
            reset_page = open_page(browser)
            open_reset_link(reset_page, link, args.screenshots)
            check_deletion(reset_page, owner_page, base, args.screenshots)
            phone = open_page(browser, has_touch=True)
            phone.goto(base + '/#account', wait_until='domcontentloaded')
            auth(phone, 'a-long-username-for-a-phone', create=True)
            check_phone(phone, base)
            check_phone(owner_page, base, owner=True)
            browser.close()
            assert not blocked, blocked
            print('Browser checks passed.' + (' Python runtime skipped.' if args.skip_python else ''))
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
