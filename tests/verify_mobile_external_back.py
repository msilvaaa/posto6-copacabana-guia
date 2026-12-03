"""External links open another tab and leave the guide's URL intact on all devices."""
import functools,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass

def main():
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
 threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
  for width in [390,768,1024,1440]:
   for lang in ['pt','es','en']:
    context=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
    context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.fulfill(body='<h1>External destination</h1>',content_type='text/html'))
    page=context.new_page();guide=f'{origin}/{lang}/?source=sharing#guide';page.goto(guide)
    for selector in ['.home-cover-cta','.site-whatsapp']:
     link=page.locator(selector).first
     assert link.get_attribute('target')=='_blank'
     with page.expect_popup() as opened:link.click()
     popup=opened.value;popup.wait_for_load_state();assert page.url==guide
     assert len(context.pages)==2;popup.close()
    for destination in ['https://maps.app.goo.gl/example','https://www.youtube.com/watch?v=example','https://external.test/site']:
     page.evaluate('''url=>{document.querySelector('#external-check')?.remove();const a=document.createElement('a');a.id='external-check';a.href=url;a.target='_self';a.style.cssText='position:fixed;top:100px;left:20px;z-index:10000;background:white;padding:12px';a.innerHTML='<span>External destination</span>';document.body.append(a);}''',destination)
     with page.expect_popup() as opened:page.locator('#external-check span').click()
     popup=opened.value;popup.wait_for_load_state();assert popup.url==destination and page.url==guide
     assert page.locator('#external-check').get_attribute('target')=='_blank';popup.close()
    internal=page.locator(f'.cover-html-button[href="/{lang}/wifi/"]')
    assert internal.count()==1
    internal.click();page.wait_for_url(f'{origin}/{lang}/wifi/')
    assert len(context.pages)==1
    context.close()
    print(width,lang,'external destinations open another tab; internal navigation stays in the guide.')
  browser.close()
 server.shutdown()
if __name__=='__main__':main()
