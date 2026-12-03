"""Two isolated browser contexts must share one server consultation."""
import functools,json,threading
from datetime import datetime,timedelta,timezone
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
instant=datetime(2026,12,3,12,tzinfo=timezone.utc)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for lang,path in [('pt','localizacao'),('en','location'),('es','ubicacion')]:
  state={'record':{'available':False,'routes':[]},'provider_calls':0,'failed':False}
  def respond(r):
   if 'refresh=1' in r.request.url:
    if state['failed']:r.fulfill(status=503,body='Unavailable');return
    state['provider_calls']+=1;n=state['provider_calls'];stamp=(instant+timedelta(minutes=n-1)).isoformat()
    state['record']={'available':True,'updatedAt':stamp,'routes':[{'id':id,'available':True,'minutes':mins,'distanceMeters':9000,'updatedAt':stamp} for id,mins in [('sdu',25 if n==1 else 30),('gig',67 if n==1 else 70)]]}
   r.fulfill(body=json.dumps(state['record']),content_type='application/json')
  pages=[]
  for width in [390,1440]:
   page=browser.new_page(viewport={'width':width,'height':900})
   page.clock.install(time=instant);page.clock.pause_at(instant)
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.abort())
   page.route('**/api/airport-transfers*',respond)
   page.goto(f'{origin}/{lang}/{path}/');page.locator('.airport-refresh').wait_for()
   pages.append(page)
  phone,desktop=pages
  assert state['provider_calls']==0
  phone.locator('.airport-refresh').click()
  phone.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent==='≈ 00:25'")
  desktop.clock.fast_forward(15000)
  desktop.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent==='≈ 00:25'")
  assert state['provider_calls']==1
  assert phone.locator('[data-transfer-checked]').all_text_contents()==desktop.locator('[data-transfer-checked]').all_text_contents()
  desktop.locator('.airport-refresh').click()
  desktop.wait_for_function("document.querySelector('[data-transfer-time=gig]').textContent==='≈ 01:10'")
  phone.clock.fast_forward(15000)
  phone.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent==='≈ 00:30'")
  dates=phone.locator('[data-transfer-checked]').all_text_contents()
  assert all('09:01' in date for date in dates)
  assert dates==desktop.locator('[data-transfer-checked]').all_text_contents()
  assert state['provider_calls']==2
  phone.reload();phone.locator('.airport-refresh').wait_for()
  phone.wait_for_function("document.querySelector('[data-transfer-time=sdu]').textContent==='≈ 00:30'")
  assert state['provider_calls']==2
  state['failed']=True
  with desktop.expect_response('**/api/airport-transfers*'):desktop.locator('.airport-refresh').click()
  desktop.wait_for_function("document.querySelector('.airport-refresh').disabled===false")
  assert desktop.locator('[data-transfer-checked]').all_text_contents()==dates
  for page in pages:page.close()
  print(lang,'independent phone/desktop synchronized; reads never consult Google; failed update retains shared result.')
 browser.close()
server.shutdown()
