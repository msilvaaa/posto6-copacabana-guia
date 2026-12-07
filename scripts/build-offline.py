"""Build a deterministic per-language list of local guide pages and their assets."""
from pathlib import Path
import re,json,hashlib
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
def build():
 result={}
 for lang in ['pt','en','es']:
  pages=sorted(p for p in (ROOT/lang).rglob('index.html') if 'site.js' in p.read_text())
  urls={'/'+str(p.relative_to(ROOT)).removesuffix('index.html') for p in pages}
  queue=list(pages);seen=set()
  while queue:
   p=queue.pop()
   if p in seen:continue
   seen.add(p)
   if p.suffix not in ['.html','.css','.js']:continue
   s=p.read_text()
   for raw in re.findall(r'''(?:["'(\s])(/[^\s"'<>),;]+)''',s):
    raw=raw.replace('&amp;','&');path=unquote(urlsplit(raw).path);file=ROOT/path.lstrip('/')
    if path.startswith('//') or not file.is_file() or file.suffix not in ['.css','.js','.svg','.webp','.jpg','.jpeg','.png','.avif','.woff','.woff2','.ttf','.json']:continue
    if path.startswith('/api/') or path in ['/sw.js','/offline-resources.json']:continue
    urls.add(raw)
    if file.suffix in ['.css','.js']:queue.append(file)
  urls.update(['/manifest.webmanifest','/assets/pwa/icon-192.png','/assets/pwa/icon-512.png'])
  result[lang]=sorted(urls)
 digest=hashlib.sha256()
 for url in sorted(set(sum(result.values(),[]))):
  f=ROOT/unquote(urlsplit(url).path).lstrip('/')
  if f.is_dir():f=f/'index.html'
  digest.update(url.encode());digest.update(f.read_bytes())
 hashes={}
 for url in sorted(set(sum(result.values(),[]))):
  f=ROOT/unquote(urlsplit(url).path).lstrip('/')
  if f.is_dir():f=f/'index.html'
  hashes[url]=hashlib.sha256(f.read_bytes()).hexdigest()[:16]
 release=re.search(r'<meta name="posto6-release" content="([^"]+)"', (ROOT/'pt/checkin/index.html').read_text())
 out={'version':digest.hexdigest()[:16],'release':release[1] if release else None,'languages':result,'hashes':hashes}
 (ROOT/'offline-resources.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
 print('Offline resources:',{k:len(v) for k,v in result.items()})
if __name__=='__main__':build()
