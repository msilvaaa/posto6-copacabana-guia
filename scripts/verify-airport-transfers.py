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
    # Real previous values survive refresh failure, reload, and a partial update.
    page = browser.new_page(viewport={'width':390,'height':900})
    page.clock.install(time=instant)
    page.clock.pause_at(instant)
    page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
    state = {'mode':'initial'}
    def retained_response(route):
        if state['mode']=='failure':
            route.fulfill(status=503,body='Unavailable')
            return
        updated = instant if state['mode']=='initial' else instant+timedelta(minutes=31)
        values = (20,50) if state['mode']=='initial' else (22,50)
        data = {'available':True,'updatedAt':updated.isoformat(),'expiresAt':(updated+timedelta(minutes=30)).isoformat(),
                'routes':[{'id':'sdu','available':True,'minutes':values[0],'distanceMeters':8300},
                          {'id':'gig','available':state['mode']!='partial','minutes':values[1],'distanceMeters':20000}]}
        route.fulfill(body=json.dumps(data),content_type='application/json')
    page.route('**/api/airport-transfers*',retained_response)
    page.goto(origin+'/pt/localizacao/')
    page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent.includes('20 min')")
    original = page.locator('[data-transfer-checked]').all_text_contents()
    state['mode']='failure'
    with page.expect_response('**/api/airport-transfers*'):
        page.clock.fast_forward(31*60*1000)
    assert page.locator('[data-transfer-time]').all_text_contents()==['≈ 20 min','≈ 50 min']
    assert page.locator('[data-transfer-checked]').all_text_contents()==original
    page.reload()
    page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent.includes('20 min')")
    assert page.locator('[data-transfer-checked]').all_text_contents()==original
    state['mode']='partial'
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent.includes('22 min')")
    assert page.locator('[data-transfer-time=gig]').text_content()=='≈ 50 min'
    assert page.locator('[data-transfer-checked=gig]').text_content()==original[1]
    assert '09:31' in page.locator('[data-transfer-checked=sdu]').text_content()
    page.close()
    print('Persistence, failed refresh, partial update and original timestamps passed.')
    page = browser.new_page(viewport={'width':390,'height':900})
    page.clock.install(time=instant)
    page.clock.pause_at(instant)
    page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
    route_requests = []
    def after_directions(route):
        route_requests.append(route.request.url)
        fresh = 'refresh=1' in route.request.url
        updated = instant if fresh else instant-timedelta(minutes=10)
        data = {'available':True,'updatedAt':updated.isoformat(),'expiresAt':(instant+timedelta(minutes=30)).isoformat(),
                'routes':[{'id':'sdu','available':True,'minutes':25 if fresh else 20,'distanceMeters':8300},
                          {'id':'gig','available':True,'minutes':55 if fresh else 50,'distanceMeters':20000}]}
        route.fulfill(body=json.dumps(data),content_type='application/json')
    page.route('**/api/airport-transfers*',after_directions)
    page.route('https://www.google.com/maps/dir/**',lambda route:route.fulfill(body='<h1>Directions</h1>',content_type='text/html'))
    page.goto(origin+'/pt/localizacao/')
    page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent.includes('20 min')")
    page.locator('.airport-route').first.click()
    page.wait_for_url('https://www.google.com/maps/dir/**')
    page.go_back()
    page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent.includes('25 min')")
    assert any('refresh=1' in url for url in route_requests),route_requests
    assert '09:00' in page.locator('[data-transfer-checked=sdu]').text_content()
    assert page.locator('[data-transfer-time=gig]').text_content()=='≈ 55 min'
    count=len(route_requests)
    page.clock.fast_forward(60000)
    with page.expect_response('**/api/airport-transfers*'):
        page.locator('.airport-refresh').click()
    assert len(route_requests)==count+1,route_requests
    assert 'refresh=1' in route_requests[-1] and 'requestedAt=' in route_requests[-1]
    assert route_requests[-1]!=route_requests[-2]
    page.close()
    print('Returning from Google Maps bypasses fresh cache and updates time/date.')
    browser.close()
server.shutdown()
print(f'{checks} browser scenarios passed: adjacent route times, 9px dated captions, dated real estimates, 30-minute refresh.')
