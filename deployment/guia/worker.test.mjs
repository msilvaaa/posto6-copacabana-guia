import test from 'node:test';
import assert from 'node:assert/strict';
import {handle, CANONICAL, UPSTREAM} from './worker.mjs';

test('canonical entry and language aliases preserve paths and query', async () => {
  const cases = [
    [CANONICAL+'/',302,CANONICAL+'/pt/'],
    [CANONICAL+'/eua',308,CANONICAL+'/en/'],
    [CANONICAL+'/eua/',308,CANONICAL+'/en/'],
    [CANONICAL+'/eua/activities/',308,CANONICAL+'/en/activities/'],
    ['https://www.posto6copacabana.com.br/es/',308,CANONICAL+'/es/'],
    ['http://posto6copacabana.com.br/pt/',308,CANONICAL+'/pt/'],
  ];
  for (const [url,status,destination] of cases) {
    const response=await handle(new Request(url),()=>{throw new Error('Redirect must not fetch the origin');});
    assert.equal(response.status,status,url); assert.equal(response.headers.get('location'),destination,url);
  }
});

test('root paths, dates and methods work without /guia or credential forwarding', async () => {
  let actual;
  const response=await handle(new Request(CANONICAL+'/api/check?x=1',{method:'POST',headers:{cookie:'private=1',authorization:'secret','content-type':'text/plain'},body:'olá'}),async request=>{
    actual={url:request.url,method:request.method,body:await request.text(),cookie:request.headers.get('cookie'),authorization:request.headers.get('authorization')};
    return new Response('<a href="/pt/">30/11</a><img src="/assets/a.svg"><a href="'+UPSTREAM+'/es/">ES</a>',{headers:{'content-type':'text/html','set-cookie':'private=2','etag':'old'}});
  });
  assert.deepEqual(actual,{url:UPSTREAM+'/api/check?x=1',method:'POST',body:'olá',cookie:null,authorization:null});
  assert.equal(await response.text(),'<a href="/pt/">30/11</a><img src="/assets/a.svg"><a href="'+CANONICAL+'/es/">ES</a>');
  assert.equal(response.headers.get('set-cookie'),null);assert.equal(response.headers.get('etag'),null);
});

test('upstream redirects and errors keep correct status and canonical location', async () => {
  const response=await handle(new Request(CANONICAL+'/pt?x=1'),async ()=>new Response(null,{status:301,headers:{location:'/pt/?x=1'}}));
  assert.equal(response.status,301);assert.equal(response.headers.get('location'),CANONICAL+'/pt/?x=1');
  assert.equal((await handle(new Request(CANONICAL+'/missing/'),async()=>new Response('missing',{status:404}))).status,404);
  assert.equal((await handle(new Request(CANONICAL+'/pt/'),async()=>{throw new Error('network');})).status,502);
  const head=await handle(new Request(CANONICAL+'/pt/',{method:'HEAD'}),async()=>new Response(null,{headers:{'content-type':'text/html'}}));
  assert.equal(await head.text(),'');
});

test('public assets cache while HTML, APIs, data and private responses stay fresh', async () => {
  const entries=new Map();const cache={match:async key=>entries.get(key.url)?.clone(),put:async(key,value)=>entries.set(key.url,value.clone())};
  let calls=0;const fetcher=async()=>{calls++;return new Response('body{background:url(/assets/p.webp)}',{headers:{'content-type':'text/css'}});};
  const first=await handle(new Request(CANONICAL+'/site.css?v=1'),fetcher,{cache});assert.equal(first.headers.get('x-guia-cache'),'MISS');await first.text();
  const second=await handle(new Request(CANONICAL+'/site.css?v=1'),fetcher,{cache});assert.equal(second.headers.get('x-guia-cache'),'HIT');assert.equal(calls,1);
  assert.match(await second.text(),/url\(\/assets\/p.webp\)/);
  await handle(new Request(CANONICAL+'/site.css?v=2'),fetcher,{cache});assert.equal(calls,2);
  for (const path of ['/pt/','/api/live.js','/data/schedule.js']) {
    const before=entries.size;await handle(new Request(CANONICAL+path),fetcher,{cache});await handle(new Request(CANONICAL+path),fetcher,{cache});assert.equal(entries.size,before,path);
  }
  const before=entries.size;await handle(new Request(CANONICAL+'/private.css'),async()=>new Response('private',{headers:{'content-type':'text/css','cache-control':'private'}}),{cache});assert.equal(entries.size,before);
});

test('retired temporary paths and Worker addresses never reach the origin', async () => {
  for (const url of [CANONICAL+'/guia',CANONICAL+'/guia/',CANONICAL+'/guia/pt/?x=1',CANONICAL+'/guia/assets/a.css','https://posto6-guia-router.msilvawork.workers.dev/','https://posto6-guia-router.msilvawork.workers.dev/guia/en/']) {
    for (const method of ['GET','HEAD']) {
      const response=await handle(new Request(url,{method}),()=>{throw Error('Retired address must not fetch upstream');});
      assert.equal(response.status,410,url);assert.equal(response.headers.get('location'),null);
      if (method==='HEAD') assert.equal(await response.text(),'');
    }
  }
});

import {AirportConsultationStore,sharedAirportConsultation} from './worker.mjs';
test('independent devices read the same persistent consultation; reads never call Google',async()=>{
 const saved=new Map();const storage={get:async key=>saved.get(key),put:async(key,value)=>saved.set(key,value),transaction:async fn=>fn(storage)};
 const object=new AirportConsultationStore({storage});
 const env={AIRPORT_CONSULTATION_STORE:{idFromName:x=>x,get:()=>({fetch:(url,init)=>object.fetch(new Request(url,init))})}};
 let calls=0;
 const provider=async()=>{calls++;return Response.json({available:true,updatedAt:'2026-12-03T13:00:00Z',routes:[{id:'sdu',available:true,minutes:25,distanceMeters:9000},{id:'gig',available:true,minutes:67,distanceMeters:23000}]});};
 const read=()=>sharedAirportConsultation(new Request(CANONICAL+'/api/airport-transfers'),env,provider);
 assert.equal((await (await read()).json()).available,false);assert.equal(calls,0);
 const updated=await (await sharedAirportConsultation(new Request(CANONICAL+'/api/airport-transfers?refresh=1'),env,provider)).json();
 assert.equal(calls,1);
 assert.deepEqual(await (await read()).json(),updated);assert.deepEqual(await (await read()).json(),updated);assert.equal(calls,1);
 const restarted=new AirportConsultationStore({storage});assert.deepEqual(await (await restarted.fetch(new Request('https://store/latest'))).json(),updated);
 await object.fetch(new Request('https://store/latest',{method:'POST',body:JSON.stringify({updatedAt:'2026-12-03T12:00:00Z',routes:[{id:'sdu',available:true,minutes:99,distanceMeters:9000}]})}));
 assert.deepEqual(await (await read()).json(),updated);
});
