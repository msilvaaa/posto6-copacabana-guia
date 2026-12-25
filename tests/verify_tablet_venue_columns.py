"""Compare tablet venue columns against Restaurants on a local or deployed site."""
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8784'
routes = ['restaurantes', 'bares', 'bares/cafes', 'estabelecimentos',
          'estabelecimentos/supermercados']
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width, height in [(820, 1180), (1180, 820)]:
        page = browser.new_page(viewport={'width': width, 'height': height}, is_mobile=True,
                                has_touch=True, service_workers='block')
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base + '/') else r.abort())
        for route in routes:
            page.goto(f'{base}/pt/{route}/')
            page.evaluate('document.fonts.ready')
            columns = page.evaluate("""() => [
                '.place-website a',
                '.place-link-pair .walking-distance-symbol, .bakery-links .walking-distance-symbol'
            ].map(selector => [...new Set([...document.querySelectorAll(selector)]
                .filter(el => el.offsetWidth)
                .map(el => Math.round(el.getBoundingClientRect().left)))])""")
            if route == routes[0]:
                reference = columns
                assert all(len(column) == 1 for column in reference), reference
            assert columns == reference, (width, route, columns, reference)
            if route.startswith('estabelecimentos'):
                pins = page.locator('.shopping-chapter .geo-map-actions > .guide-icon-3d:visible')
                positions = pins.evaluate_all('items => items.map(el => Math.round(el.getBoundingClientRect().left))')
                assert len(positions) >= 5 and len(set(positions)) == 1, (width, route, positions)
        page.close()
    browser.close()
