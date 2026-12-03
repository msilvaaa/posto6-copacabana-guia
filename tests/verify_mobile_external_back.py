"""Browser regression check: mobile external navigation returns to the guide."""
import functools, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def main():
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(ROOT)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{server.server_port}'
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
  for lang in ('pt','es','en'):
   context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 WhatsApp/2.24')
   context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(origin) else route.fulfill(status=200,content_type='text/html',body='<h1>External destination</h1>'))
   page=context.new_page();url=f'{origin}/{lang}/?source=whatsapp'
   page.goto(url);page.wait_for_function("document.querySelector('.home-cover-cta').target === '_self'")
   page.evaluate("document.body.insertAdjacentHTML('beforeend','<a id=ordinary href=https://external.test/ordinary>External website</a>')")
   link=page.locator('#ordinary')
   before=page.url;link.click();page.wait_for_url('https://external.test/ordinary')
   assert len(context.pages)==1
   page.go_back();assert page.url==before
   # A dynamically inserted link and a click on a child icon use the same history.
   page.evaluate("document.body.insertAdjacentHTML('beforeend','<a id=dynamic href=https://external.test/ target=_blank><span>Map</span></a>')")
   page.locator('#dynamic span').click();page.wait_for_url('https://external.test/')
   assert len(context.pages)==1;page.go_back();assert page.url==before
   assert page.locator('.home-cover-cta').get_attribute('href')=='https://www.airbnb.com.br/rooms/48382177'
   page.locator('.home-cover-cta').click();page.wait_for_url('https://www.airbnb.com.br/rooms/48382177')
   assert len(context.pages)==1
   page.go_back();assert page.url==before
   assert page.locator('.site-whatsapp').first.get_attribute('target')=='_blank'
   print(lang,'mobile external and dynamic links return to exact guide URL; contact preserved')
   context.close()
  context=browser.new_context(viewport={'width':1440,'height':1000})
  context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(origin) else route.fulfill(status=200,content_type='text/html',body='<h1>External destination</h1>'))
  page=context.new_page();page.goto(origin+'/pt/')
  page.wait_for_function("document.querySelector('a[href^=\"https://www.airbnb\"]').target === '_blank'")
  with page.expect_popup() as popup:page.locator('a[href^="https://www.airbnb"]').first.click()
  assert page.url==origin+'/pt/';popup.value.close();print('Desktop keeps external links in a separate tab')
  browser.close()
 server.shutdown()

if __name__ == "__main__":
 main()
