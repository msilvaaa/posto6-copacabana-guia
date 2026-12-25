"""Check the map pin column for banks and exchange, and the separate two-column services row."""
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:8784'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width, height in [(320, 568), (390, 844), (430, 932), (820, 1180), (1180, 820), (1440, 900)]:
        page = browser.new_page(viewport={'width': width, 'height': height},
                                is_mobile=width < 1400, has_touch=width < 1400, service_workers='block')
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base + '/') else r.abort())
        for path in ['/pt/bancos/', '/en/banks/', '/es/bancos/']:
            page.goto(base + path)
            page.evaluate('document.fonts.ready')
            pins = page.locator('.guide-content > .native-card .geo-map-actions > .guide-icon-3d:visible')
            centers = pins.evaluate_all("""items => items.map(el => {
                const rect = el.getBoundingClientRect();
                return rect.left + rect.width / 2;
            })""")
            assert len(centers) == 6 and max(centers) - min(centers) < 1, (width, path, centers)
            heading = page.locator('.native-card-heading:has(> .money) h2')
            x, lines = heading.evaluate("""el => {
                const range = document.createRange();
                range.selectNodeContents(el);
                const rects = range.getClientRects();
                return [rects[0].left, rects.length];
            }""")
            if path.startswith('/pt/'):
                pt_x, pt_pin = x, centers[0]
            assert abs(x - pt_x) < 1 and abs(centers[0] - pt_pin) < 1, (width, path, x, pt_x)
            if path.startswith('/es/'):
                assert lines == 1, (width, path, lines)
            services = page.locator('.information-services > .native-card:visible')
            assert services.count() == 2, (width, path)
            left, right = [card.bounding_box() for card in services.all()]
            assert abs(left['y'] - right['y']) < 1 and left['x'] + left['width'] <= right['x'], (width, path)
        page.close()
    browser.close()
