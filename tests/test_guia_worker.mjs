import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import worker,{handle,rewriteText,UPSTREAM} from '../deployment/guia/worker.mjs';
test('prefixes HTML, JS, CSS and srcset without changing external URLs',()=>{
 const out=rewriteText(`<a href="/pt/">PT</a><script>fetch('/api/weather');let x='/guia/es/';let y='https://example.com/pt';</script><style>x{background:url(/assets/a.png)}</style><img srcset="/assets/a.png 1x, /assets/b.png 2x">`);
 assert.match(out,/href="\/guia\/pt\//);assert.match(out,/fetch\('\/guia\/api\/weather'\)/);
 assert.match(out,/let x='\/guia\/es\//);assert.match(out,/https:\/\/example.com\/pt/);
 assert.match(out,/url\(\/guia\/assets\/a.png\)/);assert.match(out,/\/guia\/assets\/b.png 2x/);
});
test('old routes bypass the new upstream entirely',async()=>{
 for(const path of ['/pt','/es','/eua','/','/_assets/old.js','/guiabc']) {
  const request=new Request('https://posto6copacabana.com.br'+path);let seen;
  const response=await handle(request,async input=>{seen=input;return new Response('old')});
  assert.equal(seen,request);assert.equal(await response.text(),'old');
 }
});
test('entry redirect retains query and APIs preserve their query',async()=>{
 const root=await handle(new Request('https://posto6copacabana.com.br/guia?x=1'));
 assert.equal(root.status,308);assert.equal(root.headers.get('location'),'https://posto6copacabana.com.br/guia/?x=1');
 let seen;await handle(new Request('https://posto6copacabana.com.br/guia/api/weather?refresh=1'),async request=>{seen=request.url;return new Response('{}',{headers:{'content-type':'application/json'}})});
 assert.equal(seen,UPSTREAM+'/api/weather?refresh=1');
});
test('rewrites upstream redirects and strips credentials/invalid body metadata',async()=>{
 let seen;const response=await handle(new Request('https://posto6copacabana.com.br/guia/pt/',{headers:{Cookie:'old=private',Authorization:'Bearer private'}}),async request=>{
  seen=request;return new Response('<a href="/es/">ES</a>',{headers:{'content-type':'text/html','set-cookie':'private=x','content-length':'1','etag':'old','location':'/es/'}});
 });
 assert.equal(seen.headers.get('cookie'),null);assert.equal(seen.headers.get('authorization'),null);
 assert.equal(response.headers.get('set-cookie'),null);assert.equal(response.headers.get('etag'),null);assert.equal(response.headers.get('content-length'),null);
 assert.equal(response.headers.get('location'),'https://posto6copacabana.com.br/guia/es/');
 assert.match(await response.text(),/\/guia\/es\//);
});
test('Cloudflare module fetch accepts env as its second argument',async()=>{
 const old=globalThis.fetch;
 try {globalThis.fetch=async()=>new Response('ok');assert.equal(await (await worker.fetch(new Request('https://posto6copacabana.com.br/guia/a.png'),{})).text(),'ok');}
 finally {globalThis.fetch=old;}
});

test('preserves real SVG markup and self-closing tags',()=>{
 for(const path of ['assets/flags/pt.svg','assets/flags/en-round.svg','assets/quality/wifi-blue.svg']) {
  const source=readFileSync(new URL('../'+path,import.meta.url),'utf8');
  assert.equal(rewriteText(source),source,path);
 }
 const html='<img src="/assets/a.png"/><svg><path d="M0 0"/><use href="#x"/></svg>';
 assert.equal(rewriteText(html),'<img src="/guia/assets/a.png"/><svg><path d="M0 0"/><use href="#x"/></svg>');
});
test('prefixes meta refresh redirects',()=>{
 assert.equal(rewriteText('<meta http-equiv="refresh" content="0; url=/pt/">'),'<meta http-equiv="refresh" content="0; url=/guia/pt/">');
});

function memoryCache() {
 const entries=new Map();
 return {entries,async match(key){return entries.get(key.url)?.clone();},async put(key,response){entries.set(key.url,response.clone());}};
}
test('reuses rewritten static assets at the edge and enables brief browser caching',async()=>{
 const cache=memoryCache();let calls=0;
 const fetcher=async()=>{calls++;return new Response('a{background:url(/assets/a.webp)}',{headers:{'content-type':'text/css','cache-control':'public, max-age=0, must-revalidate'}});};
 const request=new Request('https://example.com/guia/home.css?v=2');
 const first=await handle(request,fetcher,{cache});
 assert.equal(first.headers.get('cache-control'),'public, max-age=300');
 assert.equal(first.headers.get('x-guia-cache'),'MISS');
 assert.match(await first.text(),/\/guia\/assets\/a.webp/);
 const second=await handle(request,fetcher,{cache});
 assert.equal(second.headers.get('x-guia-cache'),'HIT');assert.equal(calls,1);
 assert.match(await second.text(),/\/guia\/assets\/a.webp/);
 await handle(new Request('https://example.com/guia/home.css?v=3'),fetcher,{cache});assert.equal(calls,2);
});
test('HTML, data, live APIs, partial files and errors never enter the asset cache',async()=>{
 const cache=memoryCache();let calls=0;
 for(const path of ['/pt/','/data/weather.json','/data/script.js','/api/weather?refresh=1','/api/example.svg']) {
  const request=new Request('https://example.com/guia'+path);
  for(let i=0;i<2;i++) {
   const response=await handle(request,async()=>{calls++;return new Response('{}',{headers:{'content-type':'application/json','cache-control':'no-store'}});},{cache});
   assert.equal(response.headers.get('cache-control'),'no-store');
  }
 }
 assert.equal(calls,10);assert.equal(cache.entries.size,0);
 for(const status of [404,500])await handle(new Request('https://example.com/guia/missing.css'),async()=>new Response('error',{status}),{cache});
 await handle(new Request('https://example.com/guia/a.webp',{headers:{Range:'bytes=0-20'}}),async()=>new Response('part',{status:206}),{cache});
 for(const cc of ['private, max-age=300','no-store','no-cache'])await handle(new Request('https://example.com/guia/private.svg'),async()=>new Response('private',{headers:{'cache-control':cc}}),{cache});
 await handle(new Request('https://example.com/guia/cookie.svg'),async()=>new Response('private',{headers:{'set-cookie':'x=y'}}),{cache});
 assert.equal(cache.entries.size,0);
});
test('cache outages fall back to upstream and bodyless responses remain valid',async()=>{
 const cache={async match(){throw Error('offline');},async put(){throw Error('offline');}};
 assert.equal(await (await handle(new Request('https://example.com/guia/a.css'),async()=>new Response('ok'),{cache})).text(),'ok');
 for(const status of [204,205,304]) {
  const response=await handle(new Request('https://example.com/guia/a.css'),async()=>new Response(null,{status,headers:{'content-type':'text/css'}}),{cache});
  assert.equal(response.status,status);assert.equal(await response.text(),'');
 }
});

test('Pages HTML fallbacks for missing assets never poison the static cache',async()=>{
 const cache=memoryCache();const request=new Request('https://example.com/guia/new-photo.webp');
 await handle(request,async()=>new Response('<meta http-equiv="refresh" content="0; url=/pt/">',{headers:{'content-type':'text/html'}}),{cache});
 assert.equal(cache.entries.size,0);
 const response=await handle(request,async()=>new Response('photo',{headers:{'content-type':'image/webp'}}),{cache});
 assert.equal(await response.text(),'photo');assert.equal(cache.entries.size,1);
});
