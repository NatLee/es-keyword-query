"""Capture the optional server's compiler, connections and sign-in screens for the README.

Run only against an isolated loopback demo that already has a local account `demo`:
SERVER_CAPTURE_URL=http://127.0.0.1:8670 SERVER_CAPTURE_PASSWORD_FILE=/private/demo/password python docs/capture-server.py
Optional: PLAYWRIGHT_CHROMIUM_PATH=/path/to/chromium. Nothing is created or changed on the server.
"""
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/images'
BASE = os.environ.get('SERVER_CAPTURE_URL', 'http://127.0.0.1:8670').rstrip('/')
assert urlparse(BASE).scheme == 'http' and urlparse(BASE).hostname in {'127.0.0.1', 'localhost', '::1'}, 'Use isolated loopback only'
PASSWORD = Path(os.environ['SERVER_CAPTURE_PASSWORD_FILE']).read_text()
EXPRESSION = '(electric car|EV)&(review|range)!(used|toy)'
errors = []


def settle(page):
    page.wait_for_load_state('networkidle')
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'horizontal overflow'


with sync_playwright() as p:
    path = os.environ.get('PLAYWRIGHT_CHROMIUM_PATH')
    browser = p.chromium.launch(**({'executable_path': path} if path else {'channel': 'chrome'}))
    context = browser.new_context(viewport={'width': 1440, 'height': 1000}, color_scheme='light', reduced_motion='reduce')
    page = context.new_page()
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until='networkidle')
    expect(page).to_have_url(BASE + '/login')
    providers = context.request.get(BASE + '/api/access/providers').json()['items']
    if not any(item['enabled'] for item in providers):
        settle(page)
        page.screenshot(path=str(OUT / 'access-login-unconfigured.png'), full_page=True, animations='disabled')
    page.get_by_label('Username', exact=True).fill('demo')
    page.get_by_label('Password', exact=True).fill(PASSWORD)
    page.get_by_role('button', name='Sign in', exact=True).click()
    expect(page.get_by_role('button', name='Sign out', exact=True)).to_be_visible()
    page.get_by_label('Keyword expression').fill(EXPRESSION)
    page.get_by_role('button', name='Compile and inspect', exact=True).click()
    expect(page.get_by_text('("electric car" OR "EV") AND ("review" OR "range") NOT ("used" OR "toy")', exact=True)).to_be_visible()
    for name, scheme, viewport in [
        ('server-compiler.png', 'light', {'width': 1440, 'height': 1000}),
        ('server-compiler-dark.png', 'dark', {'width': 1440, 'height': 1000}),
        ('server-compiler-mobile.png', 'light', {'width': 390, 'height': 844}),
    ]:
        page.emulate_media(color_scheme=scheme, reduced_motion='reduce')
        page.set_viewport_size(viewport)
        settle(page)
        page.screenshot(path=str(OUT / name), full_page=True, animations='disabled')
    page.goto(BASE + '/connections', wait_until='networkidle')
    expect(page.get_by_role('heading', name='Connections and access', exact=True)).to_be_visible()
    expect(page.get_by_role('heading', name='Usage and audit', exact=True)).to_be_visible()
    for name, scheme, viewport in [
        ('server-connections.png', 'light', {'width': 1440, 'height': 1000}),
        ('server-connections-mobile.png', 'dark', {'width': 390, 'height': 844}),
    ]:
        page.emulate_media(color_scheme=scheme, reduced_motion='reduce')
        page.set_viewport_size(viewport)
        page.evaluate('window.scrollTo(0, 0)')
        settle(page)
        page.screenshot(path=str(OUT / name), animations='disabled')
    assert not errors, errors
    context.close()
    browser.close()
print('PASS: server compiler light/dark/mobile and connections light/mobile captured; no overflow or page errors')
