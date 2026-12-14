"""Check holiday expiry, Rio midnight and month preview in the real pages."""
from datetime import datetime
from playwright.sync_api import sync_playwright
import sys

base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8784'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for lang, route in [('pt', 'atividades'), ('en', 'activities'), ('es', 'actividades')]:
        context = browser.new_context(timezone_id='Pacific/Auckland', service_workers='block')
        page = context.new_page()
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base + '/') else r.abort())
        # It is already Dec 26 in UTC and Auckland, but still Christmas in Rio.
        page.clock.install(time=datetime.fromisoformat('2026-12-26T02:59:30+00:00'))
        page.goto(f'{base}/{lang}/{route}/')
        lists = page.locator('[data-holiday-list]')
        assert '25/12' in lists.first.inner_text()
        assert '24/12' not in lists.first.inner_text()
        assert '31/12' in lists.first.inner_text()
        # The existing minute refresh must expire Christmas without a reload.
        page.clock.fast_forward(60000)
        assert '25/12' not in lists.first.inner_text()
        assert '31/12' in lists.first.inner_text()
        christmas = {'pt': 'Natal', 'en': 'Christmas', 'es': 'Navidad'}[lang]
        assert christmas not in page.locator('[data-holiday-week]').text_content()
        assert lists.nth(1).is_hidden()
        page.clock.set_system_time(datetime.fromisoformat('2026-12-31T15:00:00+00:00'))
        page.evaluate('document.dispatchEvent(new Event("visibilitychange"))')
        assert '31/12' in lists.first.inner_text()
        assert lists.nth(1).is_visible()
        assert '01/01' in lists.nth(1).inner_text()
        page.clock.set_system_time(datetime.fromisoformat('2027-01-01T15:00:00+00:00'))
        page.evaluate('document.dispatchEvent(new Event("visibilitychange"))')
        assert '01/01' in lists.first.inner_text()
        assert '20/01' in lists.first.inner_text()
        assert lists.nth(1).is_hidden()
        page.clock.set_system_time(datetime.fromisoformat('2027-01-21T15:00:00+00:00'))
        page.evaluate('document.dispatchEvent(new Event("visibilitychange"))')
        assert '20/01' not in lists.first.inner_text()
        assert lists.first.locator('li').count() == 1  # Localized no-more-holidays note.
        assert not any(c.isdigit() for c in lists.first.inner_text())
        context.close()
        print(lang, 'expiry, Rio midnight, month preview and empty state passed', flush=True)
    browser.close()
