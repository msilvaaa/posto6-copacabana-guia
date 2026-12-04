"""Exercise real service-worker downloads and disconnected navigation."""
from playwright.sync_api import sync_playwright
import sys
base=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8766'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--ignore-certificate-errors'])
 for lang,route in [('pt','restaurantes/outras-opcoes'),('en','transportation'),('es','verja/cafes')]:
  context=browser.new_context(viewport={'width':390,'height':844},ignore_https_errors=True)
  page=context.new_page();page.goto(base+'/'+lang+'/',wait_until='domcontentloaded')
  import time
  deadline=time.monotonic()+180
  while not page.evaluate("async () => {const c=await caches.open('posto6-offline-state');return !!await c.match('/offline-ready/'+document.documentElement.lang.slice(0,2));}"):
   assert time.monotonic()<deadline,'Offline download incomplete'
   page.wait_for_timeout(250)
  print(lang,'complete download',flush=True)
  context.set_offline(True)
  page.goto(base+'/'+lang+'/'+route+'/?offline-test=1',wait_until='load')
  assert page.locator('body').is_visible()
  assert 'Conecte-se para baixar' not in page.content()
  page.wait_for_function("[...document.images].filter(i=>i.offsetWidth>0).every(i=>i.complete&&i.naturalWidth>0)",timeout=20000)
  assert page.locator('link[rel=manifest]').count()==1
  page.reload(wait_until='load')
  assert 'Conecte-se para baixar' not in page.content()
  print(lang,'unvisited page, images and reload offline passed',flush=True)
  context.close()
 browser.close()
