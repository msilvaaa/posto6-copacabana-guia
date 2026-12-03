"""Verify portrait tablets use stacked content while landscape retains desktop panels."""
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    routes = ['pt/', 'es/', 'en/', 'pt/atividades/', 'pt/bares/', 'pt/restaurantes/',
              'pt/estabelecimentos/', 'pt/bancos/', 'pt/localizacao/', 'pt/comodidades/', 'pt/emergencia/']
    checks = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        page = browser.new_page(reduced_motion='reduce')
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
        for width, height in ((390, 844), (744, 1133), (768, 1024), (820, 1180), (834, 1194), (1024, 1366), (1024, 768), (1194, 834), (1366, 1024), (1440, 900)):
            page.set_viewport_size({'width': width, 'height': height})
            for route in routes:
                page.goto(origin + '/' + route)
                page.evaluate('document.fonts.ready')
                page.wait_for_timeout(60)
                errors = page.evaluate('''() => {
                  const errors = [], root = document.documentElement;
                  const desktop=innerWidth>1100 || (innerWidth>=641 && innerWidth>innerHeight);
                  if(root.hasAttribute('data-desktop-frame')!==desktop) errors.push('wrong orientation layout');
                  if (root.scrollWidth > innerWidth + 1) errors.push('horizontal page overflow');
                  const photo = document.querySelector('.native-visual,.section-visual,.home-cover-photo');
                  const panel = document.querySelector('.native-panel,.section-panel');
                  if (panel && photo) {
                    const a = photo.getBoundingClientRect(), b = panel.getBoundingClientRect();
                    if(desktop && (Math.abs(a.top-b.top)>1 || Math.abs(a.right-b.left)>1)) errors.push('landscape panels are not side by side');
                    if(!desktop && (a.bottom>b.top+1 || Math.abs(a.width-b.width)>1)) errors.push('portrait photo is not above full-width content');
                    if (panel.scrollWidth>panel.clientWidth+2) errors.push('content overflows reading panel');
                  }
                  for (const control of document.querySelectorAll('.site-toolbar>.site-round,.main-html-topbar>a,.cover-html-button')) {
                    const r = control.getBoundingClientRect();
                    if (r.width && (r.left<0 || r.right>innerWidth+1)) errors.push('clipped navigation control');
                  }
                  return errors;
                }''')
                assert not errors, (width, height, route, errors)
                checks += 1
        # Rotating/resizing must recover the original mobile and desktop compositions.
        for width, desktop in ((390, False), (768, False), (1024, True), (768, False), (1440, True)):
            page.set_viewport_size({'width': width, 'height': 900})
            page.wait_for_timeout(60)
            assert page.evaluate("document.documentElement.hasAttribute('data-desktop-frame')") == desktop
        browser.close()
    server.shutdown()
    print(f'{checks} tablet route/viewport checks passed; mobile/desktop resize recovery passed.')


if __name__ == '__main__':
    main()
