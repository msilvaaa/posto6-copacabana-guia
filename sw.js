'use strict';
const PREFIX='posto6-offline-';
const META=PREFIX+'state';
const pending=new Map();
async function tell(client,message){if(client)client.postMessage(message);}
async function download(lang,client){
 if(pending.has(lang))return pending.get(lang);
 const task=(async()=>{
  const response=await fetch('/offline-resources.json',{cache:'no-store'});
  if(!response.ok)throw new Error('manifest');
  const manifest=await response.json();
  const urls=manifest.languages[lang];if(!urls)throw new Error('language');
  const name=PREFIX+lang+'-'+manifest.version;
  const meta=await caches.open(META);const saved=await meta.match('/offline-ready/'+lang);const prior=saved?await saved.json():null;
  // A completed, unchanged guide needs no per-file cache scan on navigation.
  if(prior?.name===name && await caches.has(name)) {
   await meta.put('/offline-last-language',new Response(lang));
   await tell(client,{type:'ready'});return;
  }
  const cache=await caches.open(name);let done=0;let failed=false;
  const previous=prior?await caches.open(prior.name):null;
  await tell(client,{type:'progress',done,total:urls.length});
  const queue=[...urls];
  await Promise.all(Array.from({length:4},async()=>{
   while(queue.length){
    const url=queue.shift();
    try{
     const existing=await cache.match(url);
     if(!existing){const reused=previous&&prior.hashes?.[url]===manifest.hashes[url]?await previous.match(url):null;const r=reused||await fetch(url,{cache:'reload',priority:'low',signal:AbortSignal.timeout(20000)});if(!r.ok||(r.url&&new URL(r.url).origin!==self.location.origin))throw new Error('resource');await cache.put(url,new Response(r.body,{status:r.status,headers:r.headers}));}
     done++;if(done%10===0)await tell(client,{type:'progress',done,total:urls.length});
    }catch(_){failed=true;}
   }
  }));
  if(failed)throw new Error('incomplete');
  await meta.put('/offline-ready/'+lang,new Response(JSON.stringify({name,at:Date.now(),hashes:manifest.hashes})));
  for(const key of await caches.keys())if(key.startsWith(PREFIX+lang+'-')&&key!==name)await caches.delete(key);
  await meta.put('/offline-last-language',new Response(lang));
  await tell(client,{type:'ready'});
 })().catch(async()=>{await tell(client,{type:'error'});}).finally(()=>pending.delete(lang));
 pending.set(lang,task);return task;
}
self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()));
self.addEventListener('message',event=>{
 const {type,lang}=event.data||{};if(!['pt','en','es'].includes(lang))return;
 if(type==='download')event.waitUntil(download(lang,event.source));
 if(type==='status')event.waitUntil((async()=>{const cache=await caches.open(META);const r=await cache.match('/offline-ready/'+lang);await tell(event.source,{type:r?'ready':'missing'});})());
});
async function stored(request){
 const url=new URL(request.url);url.search='';
 const direct=await caches.match(request);if(direct)return direct;
 return caches.match(url.href);
}
self.addEventListener('fetch',event=>{
 const request=event.request,url=new URL(request.url);
 if(request.method!=='GET'||url.origin!==self.location.origin)return;
 if(['/sw.js','/offline-resources.json'].includes(url.pathname))return;
 if(url.pathname.startsWith('/api/'))return; // Never persist or replay traffic consultation mutations.
 if(request.headers.get('X-Posto6-Update')==='1')return;
 if(request.mode==='navigate')event.respondWith((async()=>{
  try{return await fetch(request,{cache:'no-store'});}catch(_){
   let hit=await stored(request);if(!hit&&url.pathname==='/'){const meta=await caches.open(META);const last=await meta.match('/offline-last-language');hit=await caches.match('/'+(last?await last.text():'pt')+'/');}if(hit)return hit;
   return new Response('<!doctype html><meta charset="utf-8"><p>Esta página ainda não foi salva. Conecte-se para baixar o guia. / Connect to save this guide. / Conéctate para guardar la guía.</p>',{status:503,headers:{'content-type':'text/html; charset=utf-8'}});
  }
 })());
 else if(/\.(?:css|js)$/.test(url.pathname))event.respondWith((async()=>{try{const response=await fetch(request,{cache:'no-cache'});if(response.ok)return response;}catch(_){}const hit=await stored(request);return hit||fetch(request);})());
 else event.respondWith((async()=>{const hit=await stored(request);return hit||fetch(request);})());
});
