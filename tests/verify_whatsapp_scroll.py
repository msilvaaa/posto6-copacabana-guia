"""Check native mobile contact placement in both scroll directions and after rotation."""
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8784'
with sync_playwright() as p:
    browser = (p.webkit.launch() if 'webkit' in sys.argv else
               p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']))
    page = browser.new_page(is_mobile=True, has_touch=True, service_workers='block',
                            viewport={'width': 390, 'height': 844})
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base + '/') else r.abort())
    for route in ('/pt/', '/pt/bares/cafes/', '/pt/comodidades/'):
        page.goto(base + route, wait_until='domcontentloaded')
        page.evaluate('document.fonts.ready')
        for width, height in ((390, 844), (320, 568), (820, 1180), (1180, 820), (390, 700)):
            page.set_viewport_size({'width': width, 'height': height})
            button = page.locator('.site-contact-corner')
            desktop = width > height
            for y in ([0] if desktop else [0, 90, 240, 10000, 240, 90, 0]):
                page.evaluate('y => scrollTo({top:y,behavior:"instant"})', y)
                page.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
                result = button.evaluate("""contact => {
                    const rect = selector => document.querySelector(selector).getBoundingClientRect();
                    const b = rect('.site-whatsapp');
                    const target = document.elementFromPoint(b.x + b.width/2, b.y + b.height/2);
                    const anchor = rect('.home-cover-cta, h1:not(.home-page h1)');
                    const stop = rect('.site-toolbar,.main-html-topbar').bottom + 12;
                    const expected = Math.max(stop, Math.min(innerHeight - b.height - 32,
                        anchor.top + (anchor.height - b.height)/2));
                    return [getComputedStyle(contact).position, !!target?.closest('.site-whatsapp'),
                            Math.abs(b.top - expected)];
                }""")
                assert result[0] == ('fixed' if desktop else 'sticky'), (route, width, y, result)
                assert result[1] and (desktop or result[2] <= 1), (route, width, y, result)
    browser.close()
