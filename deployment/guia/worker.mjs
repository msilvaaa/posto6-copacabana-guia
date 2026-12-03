// The old project is retired. Serve the guide at its canonical domain.
export const UPSTREAM = 'https://posto6-copacabana-guia.pages.dev';
export const CANONICAL = 'https://posto6copacabana.com.br';
export const PREFIX = '/guia';
export function localPath(path) {
  if (path === '/eua' || path === '/eua/') return '/en/';
  if (path.startsWith('/eua/')) return '/en/' + path.slice('/eua/'.length);
  return path;
}
export function rewriteText(text) {
  // Root-relative paths now work directly, without adding /guia to dates or assets.
  return text.replaceAll(UPSTREAM, CANONICAL);
}
const STATIC_TYPE = /text\/css|javascript|image\/|font\/|application\/(?:octet-stream|font|vnd\.ms-fontobject)/i;
const CACHE_REVISION = '20261201-canonical-domain-v1';
const STATIC_ASSET = /\.(?:css|m?js|svg|webp|avif|png|jpe?g|gif|ico|woff2?|ttf|otf)$/i;
export async function handle(request, fetcher = fetch, options = {}) {
  const url = new URL(request.url);
  if (url.hostname.endsWith('.workers.dev') || url.pathname === PREFIX || url.pathname.startsWith(PREFIX + '/')) {
    return new Response(request.method === 'HEAD' ? null : 'Este endereço temporário foi desativado.', {
      status:410, headers:{'content-type':'text/plain; charset=utf-8','cache-control':'no-store'}
    });
  }
  const path = localPath(url.pathname);
  if (url.origin !== CANONICAL || path !== url.pathname) {
    const destination = new URL(path, CANONICAL);
    destination.search = url.search;
    return Response.redirect(destination.href, 308);
  }
  if (path === '/') {
    return new Response(null, {status:302, headers:{location:CANONICAL + '/pt/' + url.search, 'cache-control':'no-store'}});
  }
  const target = new URL(path + url.search, UPSTREAM);
  const cacheable = request.method === 'GET' && STATIC_ASSET.test(target.pathname) && !/^\/(?:api|data)\//.test(target.pathname) && !request.headers.has('range');
  const cache = cacheable ? options.cache : null;
  const cacheUrl = new URL(url);
  cacheUrl.searchParams.set('__posto6_cache', CACHE_REVISION);
  const cacheKey = new Request(cacheUrl.href, {method:'GET'});
  if (cache) {
    try {
      const cached = await cache.match(cacheKey);
      if (cached && STATIC_TYPE.test(cached.headers.get('content-type') || '')) {
        const hit = new Response(cached.body, cached);
        hit.headers.set('x-guia-cache', 'HIT');
        return hit;
      }
    } catch { /* Cache failures must never prevent the guide from loading. */ }
  }
  const headers = new Headers(request.headers);
  for (const name of ['host', 'cookie', 'authorization']) headers.delete(name);
  let upstream;
  try {
    upstream = await fetcher(new Request(target, {method:request.method, headers, redirect:'manual', body:['GET','HEAD'].includes(request.method) ? undefined : request.body, duplex:'half'}));
  } catch {
    return new Response('Guia temporariamente indisponível. Tente novamente.', {status:502});
  }
  const responseHeaders = new Headers(upstream.headers);
  responseHeaders.delete('set-cookie');
  const location = responseHeaders.get('location');
  if (location) {
    const destination = new URL(location, target);
    if (destination.origin === UPSTREAM) {
      destination.pathname = localPath(destination.pathname);
      responseHeaders.set('location', CANONICAL + destination.pathname + destination.search + destination.hash);
    }
  }
  const type = responseHeaders.get('content-type') || '';
  let body = upstream.body;
  if (request.method !== 'HEAD' && ![204,205,304].includes(upstream.status) && /text\/|javascript|json|svg\+xml/i.test(type)) {
    body = rewriteText(await upstream.text());
    for (const name of ['content-length','content-encoding','etag','content-md5']) responseHeaders.delete(name);
  }
  const canStore = cacheable && STATIC_TYPE.test(type) && upstream.status === 200 && !/no-store|private|no-cache/i.test(responseHeaders.get('cache-control') || '') && !upstream.headers.has('set-cookie');
  if (canStore) responseHeaders.set('cache-control', 'public, max-age=300');
  const response = new Response(body, {status:upstream.status, headers:responseHeaders});
  if (cache && canStore) {
    response.headers.set('x-guia-cache', 'MISS');
    const saved = response.clone();
    const saving = Promise.resolve().then(() => cache.put(cacheKey, saved)).catch(() => {});
    if (options.waitUntil) options.waitUntil(saving);
    else await saving;
  }
  return response;
}
export default {fetch(request, env, ctx) {
  const url = new URL(request.url);
  if (url.origin === CANONICAL && url.pathname === '/api/airport-transfers') return sharedAirportConsultation(request,env);
  return handle(request, fetch, {cache:typeof caches !== 'undefined' ? caches.default : null, waitUntil:ctx ? promise=>ctx.waitUntil(promise) : null});
}};

const airportJson = (data,status=200) => Response.json(data,{status,headers:{'cache-control':'no-store'}});
export class AirportConsultationStore {
 constructor(state) {this.storage=state.storage;}
 async fetch(request) {
  if (request.method==='POST') {
   const incoming=await request.json();
   await this.storage.transaction(async storage=>{
    const previous=await storage.get('latest') || {routes:[]};
    const routes=new Map(previous.routes.map(route=>[route.id,route]));
    for(const route of incoming.routes || []) {
     const stamp=route.updatedAt || incoming.updatedAt;
     if(!['sdu','gig'].includes(route.id) || !route.available || !Number.isFinite(route.minutes) || route.minutes<=0 || !Number.isFinite(route.distanceMeters) || route.distanceMeters<=0 || !Number.isFinite(Date.parse(stamp))) continue;
     const saved=routes.get(route.id);
     if(!saved || Date.parse(stamp)>=Date.parse(saved.updatedAt)) routes.set(route.id,{id:route.id,available:true,minutes:route.minutes,distanceMeters:route.distanceMeters,updatedAt:stamp});
    }
    if(routes.size) {
     const all=[...routes.values()];
     await storage.put('latest',{available:true,routes:all,updatedAt:all.map(route=>route.updatedAt).sort().at(-1)});
    }
   });
  }
  const record=await this.storage.get('latest') || {available:false,routes:[]};
  if(record.available) record.expiresAt=new Date(Date.parse(record.updatedAt)+30*60*1000).toISOString();
  return airportJson(record);
 }
}
export async function sharedAirportConsultation(request,env,fetcher=fetch) {
 if(request.method!=='GET') return airportJson({available:false,reason:'method_not_allowed'},405);
 if(!env.AIRPORT_CONSULTATION_STORE) return airportJson({available:false,reason:'shared_store_unavailable'},503);
 const store=env.AIRPORT_CONSULTATION_STORE.get(env.AIRPORT_CONSULTATION_STORE.idFromName('airport-consultation'));
 try {
  if(new URL(request.url).searchParams.get('refresh')!=='1') return await store.fetch('https://airport-store/latest');
  const upstream=await fetcher(new Request(UPSTREAM+'/api/airport-transfers?refresh=1',{headers:{accept:'application/json'},cache:'no-store'}));
  if(!upstream.ok) return airportJson({available:false,reason:'provider_unavailable'},502);
  const data=await upstream.json();
  if(!data.available) return airportJson(data);
  return await store.fetch('https://airport-store/latest',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(data)});
 } catch {return airportJson({available:false,reason:'shared_store_unavailable'},503);}
}
