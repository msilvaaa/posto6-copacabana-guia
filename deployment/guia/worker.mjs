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
  return handle(request, fetch, {cache:typeof caches !== 'undefined' ? caches.default : null, waitUntil:ctx ? promise=>ctx.waitUntil(promise) : null});
}};
