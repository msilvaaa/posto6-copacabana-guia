"""Only an explicit button click may request an airport travel estimate."""
import functools,json,threading
from datetime import datetime,timedelta,timezone
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
instant=datetime(2026,12,3,12,tzinfo=timezone.utc)
checks=0
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for width in (390,1440):
  for lang,path in [('pt','localizacao'),('en','location'),('es','ubicacion')]:
   page=browser.new_page(viewport={'width':width,'height':900})
   page.clock.install(time=instant);page.clock.pause_at(instant)
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.abort())
   requests=[];state={'failed':False}
   def respond(r):
    requests.append(r.request.url)
    if state['failed']:r.fulfill(status=503,body='Unavailable');return
    now=instant+timedelta(minutes=31)
    data={'available':True,'updatedAt':now.isoformat(),'expiresAt':(now+timedelta(minutes=30)).isoformat(),
          'routes':[{'id':id,'available':True,'minutes':minutes,'distanceMeters':9000} for id,minutes in [('sdu',25),('gig',67)]]}
    r.fulfill(body=json.dumps(data),content_type='application/json')
   page.route('**/api/airport-transfers*',respond)
   page.route('https://www.google.com/maps/dir/**',lambda r:r.fulfill(body='<h1>Directions</h1>',content_type='text/html'))
   page.goto(f'{origin}/{lang}/{path}/');page.locator('.airport-refresh').wait_for()
   page.evaluate("sessionStorage.setItem('posto6-airport-route-return','1');dispatchEvent(new Event('focus'));document.dispatchEvent(new Event('visibilitychange'))")
   page.clock.fast_forward(31*60*1000)
   assert requests==[],requests
   page.locator('.airport-refresh').click()
   page.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent==='≈ 00:25'")
   assert len(requests)==1 and 'refresh=1' in requests[0],requests
   assert page.locator('[data-transfer-time=gig]').text_content()=='≈ 01:07'
   saved=page.locator('[data-transfer-checked]').all_text_contents()
   assert all('09:31' in x for x in saved)
   page.reload();page.locator('.airport-refresh').wait_for()
   assert len(requests)==1,requests
   assert page.locator('[data-transfer-checked]').all_text_contents()==saved
   page.locator('.airport-route').first.click();page.wait_for_url('https://www.google.com/maps/dir/**');page.go_back()
   page.locator('.airport-refresh').wait_for()
   assert len(requests)==1,requests
   assert page.locator('[data-transfer-checked]').all_text_contents()==saved
   state['failed']=True
   with page.expect_response('**/api/airport-transfers*'):page.locator('.airport-refresh').click()
   page.wait_for_function("document.querySelector('.airport-refresh').disabled===false")
   assert len(requests)==2 and page.locator('[data-transfer-checked]').all_text_contents()==saved
   assert page.locator('[data-transfer-time=sdu]').text_content()=='≈ 00:25'
   page.close();checks+=1
 browser.close()
server.shutdown()
print(f'{checks} manual-only browser flows passed: zero queries on entry/reload/return/focus/elapsed time; one per click; persistence and failure handling preserved.')
