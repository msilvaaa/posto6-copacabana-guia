"""Browser regression: external Back navigation preserves the guide on all devices."""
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
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox'])
        for width in (390, 768, 1024, 1440):
            for lang in ('pt', 'es', 'en'):
                context = browser.new_context(viewport={'width':width, 'height':900}, is_mobile=width<=1024, reduced_motion='reduce')
                context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.fulfill(status=200, content_type='text/html', body='<h1>External destination</h1>'))
                page = context.new_page()
                guide = f'{origin}/{lang}/?source=sharing#guide'
                page.goto(guide)
                page.wait_for_function("document.querySelector('.home-cover-cta').target === '_self'")
                assert page.locator('.home-cover-cta').get_attribute('href') == 'https://www.airbnb.com.br/rooms/48382177'
                page.locator('.home-cover-cta').click()
                page.wait_for_url('https://www.airbnb.com.br/rooms/48382177')
                assert len(context.pages)==1
                page.go_back()
                assert page.url == guide
                for destination in ('https://maps.app.goo.gl/example', 'https://www.youtube.com/watch?v=example', 'https://external.test/site'):
                    # Newly added links must use the same policy, including child-icon clicks.
                    page.evaluate('''url=>{document.querySelector('#external-check')?.remove();const a=document.createElement('a');a.id='external-check';a.style.cssText='position:fixed;top:100px;left:20px;z-index:10000;background:white;padding:12px';a.href=url;a.target='_blank';a.innerHTML='<span>External destination</span>';document.body.append(a);}''', destination)
                    page.locator('#external-check span').click()
                    page.wait_for_url(destination)
                    assert len(context.pages)==1
                    page.go_back()
                    assert page.url == guide
                contact = page.locator('.site-whatsapp').first
                assert contact.get_attribute('target') == '_self'
                destination = contact.get_attribute('href')
                contact.click()
                page.wait_for_url(destination)
                page.go_back()
                assert page.url==guide and len(context.pages)==1
                print(width, lang, 'Airbnb, Maps, YouTube, ordinary links and WhatsApp return to exact guide URL')
                context.close()
        browser.close()
    server.shutdown()


if __name__ == '__main__':
    main()
