// Route only posto6copacabana.com.br/guia* to this Worker.
// The existing DNS origin continues serving every other path.
export const UPSTREAM = 'https://posto6-copacabana-guia.pages.dev';
export const PREFIX = '/guia';
export function localPath(path) {
  return path.startsWith('/') && !path.startsWith('//') && path !== PREFIX && !path.startsWith(PREFIX + '/') ? PREFIX + path : path;
}
export function rewriteText(text) {
  // Root-relative HTML attributes, JS strings/template literals, JSON and CSS strings.
  text = text.replaceAll(UPSTREAM + '/', '/');
  text = text.replace(/(["'`])\/(?![/>])([^"'`\r\n]*?)\1/g, (_, quote, rest) => quote + localPath('/' + rest) + quote);
  // Refresh redirects must remain inside the guide, including without JavaScript.
  text = text.replace(/(\bcontent=["']\s*\d+\s*;\s*url=)(\/[^"']*)/gi, (_, before, path) => before + localPath(path));
  // Unquoted CSS resource references.
  text = text.replace(/url\(\s*(\/[^\s)'"`]+)\s*\)/g, (_, path) => 'url(' + localPath(path) + ')');
  text = text.replace(/\bsrcset=("|')([^"']*)\1/gi, (_, quote, value) => 'srcset=' + quote + value.split(',').map(part => part.replace(/^(\s*)(\/\S+)/, (_, space, path) => space + localPath(path))).join(',') + quote);
  return text;
}
// Cache only public visual assets. HTML, saved data and live APIs retain their freshness.
const STATIC_TYPE = /text\/css|javascript|image\/|font\/|application\/(?:octet-stream|font|vnd\.ms-fontobject)/i;
const CACHE_REVISION = '20261130-performance-v2';
const STATIC_ASSET = /\.(?:css|m?js|svg|webp|avif|png|jpe?g|gif|ico|woff2?|ttf|otf)$/i;
export async function handle(request, fetcher = fetch, options = {}) {
  const url = new URL(request.url);
  if (url.pathname !== PREFIX && !url.pathname.startsWith(PREFIX + '/')) return fetcher(request);
  if (url.pathname === PREFIX) {
    url.pathname += '/';
    return Response.redirect(url.href, 308);
  }
  const target = new URL(url.pathname.slice(PREFIX.length) + url.search, UPSTREAM);
  const cacheable = request.method === 'GET' && STATIC_ASSET.test(target.pathname) && !/^\/(?:api|data)\//.test(target.pathname) && !request.headers.has('range');
  const cache = cacheable ? options.cache : null;
  const cacheUrl = new URL(url);
  cacheUrl.searchParams.set('__guia_cache', CACHE_REVISION);
  const cacheKey = new Request(cacheUrl.href, {method:'GET'});
  if (cache) {
    try {
      const cached = await cache.match(cacheKey);
      if (cached && STATIC_TYPE.test(cached.headers.get('content-type') || '')) {
        const hit = new Response(cached.body, cached);
        hit.headers.set('x-guia-cache', 'HIT');
        return hit;
      }
    } catch { /* A cache failure must never prevent the guide from loading. */ }
  }
  const headers = new Headers(request.headers);
  // Guest-guide upstream is public; do not forward cookies/credentials from the old project.
  for (const name of ['host', 'cookie', 'authorization']) headers.delete(name);
  let upstream;
  try {
    upstream = await fetcher(new Request(target, {method:request.method, headers, redirect:'manual', body:['GET','HEAD'].includes(request.method) ? undefined : request.body}));
  } catch {
    return new Response('Guia temporariamente indisponível. Tente novamente.', {status:502});
  }
  const responseHeaders = new Headers(upstream.headers);
  responseHeaders.delete('set-cookie');
  const location = responseHeaders.get('location');
  if (location) {
    const destination = new URL(location, target);
    if (destination.origin === UPSTREAM) responseHeaders.set('location', url.origin + localPath(destination.pathname) + destination.search + destination.hash);
  }
  const type = responseHeaders.get('content-type') || '';
  const transform = request.method !== 'HEAD' && ![204,205,304].includes(upstream.status) && /text\/|javascript|json|svg\+xml/i.test(type);
  let body = upstream.body;
  if (transform) {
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
  return handle(request, fetch, {
    cache:typeof caches !== 'undefined' ? caches.default : null,
    waitUntil:ctx ? promise => ctx.waitUntil(promise) : null,
  });
}};
