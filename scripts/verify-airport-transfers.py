"""Verify airport links, adjacent times, dated captions and missing/expired responses."""
import functools
import json
import threading
from datetime import datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    instant = datetime(2026, 11, 17, 12, tzinfo=timezone.utc)
    checks = 0
    for width in (390, 1440):
        for lang, path in [('pt', 'localizacao'), ('en', 'location'), ('es', 'ubicacion')]:
            for scenario in ('missing', 'valid', 'expired'):
                page = browser.new_page(viewport={'width': width, 'height': 900})
                page.clock.install(time=instant)
                page.clock.pause_at(instant)
                page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
                requests = []
                def respond(route):
                    requests.append(route.request.url)
                    age = timedelta(hours=-1) if scenario == 'expired' else timedelta(minutes=30)
                    data = {'available': False, 'reason': 'not_configured'} if scenario == 'missing' else {
                        'available': True, 'updatedAt': instant.isoformat(), 'expiresAt': (instant + age).isoformat(),
                        'routes': [{'id': 'sdu', 'available': True, 'minutes': 20, 'distanceMeters': 8300},
                                   {'id': 'gig', 'available': True, 'minutes': 50, 'distanceMeters': 20000}]
                    }
                    route.fulfill(body=json.dumps(data), content_type='application/json')
                page.route('**/api/airport-transfers*', respond)
                page.goto(f'{origin}/{lang}/{path}/')
                page.wait_for_function('''valid=>valid
                    ? [...document.querySelectorAll('[data-transfer-time]')].every(e=>e.textContent)
                    : document.querySelector('[data-transfer-status]').textContent.length>0''', arg=scenario == 'valid')
                outputs = page.locator('[data-transfer-time]').all_text_contents()
                captions = page.locator('[data-transfer-checked]')
                if scenario == 'valid':
                    assert outputs == ['≈ 20 min', '≈ 50 min']
                    for line in page.locator('.airport-route-line').all():
                        link, time = line.locator('a').bounding_box(), line.locator('output').bounding_box()
                        assert abs(link['y']+link['height']/2-time['y']-time['height']/2)<2
                        assert 0<=time['x']-link['x']-link['width']<=8
                        if width == 1440:
                            assert abs(link['x']-line.bounding_box()['x'])<1
                    for caption in captions.all():
                        assert caption.is_visible() and '09:00' in caption.text_content()
                        assert caption.evaluate('(e)=>getComputedStyle(e).fontSize') == '9px'
                        assert caption.evaluate('(e)=>getComputedStyle(e).textAlign') == ('left' if width == 1440 else 'center')
                    with page.expect_response('**/api/airport-transfers*'):
                        page.clock.fast_forward(30 * 60 * 1000 + 1000)
                    assert len(requests) == 2, requests
                else:
                    assert not any(outputs), (scenario, outputs)
                    assert not any(caption.is_visible() for caption in captions.all())
                for index, link in enumerate(page.locator('.airport-route').all()):
                    query = parse_qs(urlparse(link.get_attribute('href')).query)
                    assert 'Raul Pompéia, 131' in query['destination'][0]
                    assert ('Santos Dumont' if index == 0 else 'Galeão') in query['origin'][0]
                    assert query['travelmode'] == ['driving']
                    link.click(trial=True)
                assert page.locator('body').evaluate('(e)=>e.scrollWidth<=innerWidth')
                page.close()
                checks += 1
    browser.close()
server.shutdown()
print(f'{checks} browser scenarios passed: adjacent route times, 9px dated captions, no stale/fabricated times, 30-minute refresh.')
