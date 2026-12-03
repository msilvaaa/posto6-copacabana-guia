"""Verify map pins remain close to labels and aligned within each list column."""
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
    routes = ['pt/atividades/', 'pt/bancos/', 'pt/localizacao/', 'pt/transportes/', 'pt/emergencia/']
    checks = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        page = browser.new_page(reduced_motion='reduce')
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
        for width, height in ((390, 844), (768, 1024), (1024, 768), (1440, 900)):
            page.set_viewport_size({'width': width, 'height': height})
            for route in routes:
                page.goto(origin + '/' + route)
                page.evaluate('document.fonts.ready')
                page.wait_for_timeout(60)
                errors = page.evaluate('''() => {
                  const errors=[], groups=new Map(), scale=Number(document.documentElement.dataset.guideScale)||1;
                  for(const link of document.querySelectorAll('.geo-map-link:not(.phone-activity-map)')) {
                    if(link.closest('.place-locations') || !link.getBoundingClientRect().width) continue;
                    const label=link.querySelector('.geo-map-label'), actions=link.querySelector('.geo-map-actions');
                    const range=document.createRange();range.selectNodeContents(label);
                    const text=range.getBoundingClientRect(), pin=actions.getBoundingClientRect();
                    if(Math.abs(text.left-label.getBoundingClientRect().left)>1) errors.push(['text not left aligned',label.textContent]);
                    if(document.documentElement.hasAttribute('data-fluid-frame')) {
                      const labelBox=label.getBoundingClientRect(), row=link.getBoundingClientRect();
                      if(Math.abs((labelBox.left+pin.right-row.left-row.right)/2)>1.5) errors.push(['map group not centered',label.textContent]);
                    }
                    if(text.right>pin.left+1) errors.push(['overlap',label.textContent]);
                    const columns=groups.get(link.parentElement)||new Map();groups.set(link.parentElement,columns);
                    const column=Math.round(link.getBoundingClientRect().left/scale);
                    const entries=columns.get(column)||[];columns.set(column,entries);
                    entries.push({end:text.right/scale,pin:pin.left/scale,wrapped:text.height>parseFloat(getComputedStyle(label).lineHeight)+1});
                  }
                  for(const columns of groups.values()) for(const rows of columns.values()) {
                    const gap=Math.min(...rows.map(r=>r.pin-r.end));
                    if(!rows.some(r=>r.wrapped) && gap>12) errors.push(['excessive gap',gap]);
                    if(Math.max(...rows.map(r=>r.pin))-Math.min(...rows.map(r=>r.pin))>2) errors.push(['unaligned pins',rows]);
                  }
                  return errors;
                }''')
                assert not errors, (width, height, route, errors)
                checks += 1
        # Rotating/resizing must recover the original mobile and desktop compositions.
        for width, desktop in ((390, False), (768, True), (390, False), (1440, True)):
            page.set_viewport_size({'width': width, 'height': 900})
            page.wait_for_timeout(60)
            assert page.evaluate("document.documentElement.hasAttribute('data-desktop-frame')") == desktop
        browser.close()
    server.shutdown()
    print(f'{checks} map proximity/alignment route/viewport checks passed.')


if __name__ == '__main__':
    main()
