"""Place C3 previous/next links at the two ends of the Home/language toolbar."""
import re
from urllib.parse import urlparse
from pathlib import Path
import json
import hashlib
from functools import lru_cache
from activities_topics import parse
from content_layout import with_centered_content


@lru_cache(maxsize=1)
def release_id():
    root=Path(__file__).resolve().parents[1]
    files=[*root.glob('*.js'),*root.glob('*.css'),*root.glob('scripts/*.py'),*root.glob('data/*.json'),*root.glob('templates/*.html')]
    digest=hashlib.sha256()
    for file in sorted(files):
        digest.update(str(file.relative_to(root)).encode());digest.update(file.read_bytes())
    return digest.hexdigest()[:16]


ANALYTICS = '''<script>
if (location.hostname === 'posto6copacabana.com.br') {
  const id = 'G-M2XB8RDLMR';
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', id, {allow_google_signals: false, allow_ad_personalization_signals: false});
  const tag = document.createElement('script');
  tag.async = true;
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
  document.head.appendChild(tag);
}
</script>'''


def with_toolbar_navigation(source, path=None):
    navigation = re.search(r'<nav\b[^>]*class="[^"]*\bsite-pagination\b[^"]*"[^>]*>.*?</nav>', source, re.S)
    if navigation is None:
        raise ValueError('Missing page navigation')
    links = re.findall(r'<a\b[^>]*>.*?</a>', navigation.group(), re.S)
    previous = [link for link in links if 'rel="prev"' in link or 'translate(64 0) scale(-1 1)' in link]
    following = [link for link in links if link not in previous]
    if len(previous) > 1 or len(following) > 1:
        raise ValueError('Unexpected page navigation links')
    source = source[:navigation.start()] + source[navigation.end():]
    source = re.sub(r'<div class="(?:native-actions|section-actions)">\s*</div>', '', source)
    toolbar = re.search(r'<(?P<tag>nav|div)\b[^>]*class="[^"]*\b(?:site-toolbar|main-html-topbar)\b[^"]*"[^>]*>', source)
    if toolbar is None:
        raise ValueError('Missing Home/language toolbar')
    end = source.index('</' + toolbar['tag'] + '>', toolbar.end())
    placeholder = '<span class="navigation-space" aria-hidden="true"></span>'
    controls = (previous[0] if previous else placeholder) + source[toolbar.end():end] + (following[0] if following else placeholder)
    source = source[:toolbar.end()] + controls + source[end:]
    result = with_centered_content(re.sub(r'(?m)^[ \t]+$', '', source))
    doc = parse(result)
    listing = json.loads((Path(__file__).resolve().parents[1] / 'data/airbnb-rating.json').read_text())['listing_id']
    # Resolve after layout so walking distances still use their original keys.
    maps = json.loads((Path(__file__).resolve().parents[1] / 'data/direct-map-links.json').read_text())
    for link in doc.all(lambda n:n.tag == 'a'):
        href = link.attrs.get('href', '')
        if href in maps:
            link.attrs['href'] = maps[href]
        if urlparse(link.attrs.get('href', '')).scheme in ('http', 'https'):
            url = urlparse(link.attrs['href'])
            if url.hostname in ('www.airbnb.com','airbnb.com','www.airbnb.com.br','airbnb.com.br') and url.path.rstrip('/') == '/h/posto6copa':
                link.attrs['href'] = 'https://www.airbnb.com.br/rooms/' + str(listing) + ('?' + url.query if url.query else '')
            link.attrs['target'] = '_self' if url.hostname in ('posto6copacabana.com.br','www.posto6copacabana.com.br') else '_blank'
            if link.attrs['target']=='_blank':link.attrs['rel']='noopener noreferrer'
            for old, new in [('Abre nesta aba','Abre em outra aba'),('Opens in this tab','Opens in a new tab'),('Abre en esta pestaña','Abre en otra pestaña')]:
                if 'title' in link.attrs:
                    link.attrs['title'] = link.attrs['title'].replace(old, new)
    result = re.sub(r'(?m)^[ \t]+$', '', doc.html())
    if 'href="https://www.google.com/maps/' in result:
        result = result.replace('</head>', '<link rel="preconnect" href="https://www.google.com"/></head>')
    if path is not None:
        from social_preview import with_social_preview
        result = with_social_preview(result, path)
    result = result.replace("</head>", '<link rel="manifest" href="/manifest.webmanifest"/><link rel="apple-touch-icon" href="/assets/pwa/icon-192.png"/><script defer src="/pwa.js?v=20261211-idle-offline"></script></head>')
    result = result.replace("</head>", '<link rel="stylesheet" href="/typography.css?v=20261211-instruction-spacing"/></head>')
    from authorship import notice
    lang = re.search(r'<html[^>]*lang="([a-z]+)"', result)[1][:2]
    result = result.replace('</head>', f'<link rel="icon" type="image/png" sizes="72x72" href="/assets/flag-{lang}.png"/></head>')
    result = result.replace('</head>', '<meta name="author" content="Posto6 Copacabana"/><meta name="copyright" content="Posto6 Copacabana — conteúdo próprio; terceiros conforme créditos e licenças"/></head>')
    result = result.replace('</details></dialog>', notice(lang) + '</details></dialog>')
    result = result.replace('</body>', '<footer class="guide-source-signature">Posto6 Copacabana · posto6copacabana.com.br</footer></body>')
    if 'data-rio-holidays' in result:
        result=result.replace('</head>','<script defer src="/rio-holidays.js?v=20261214-upcoming-only"></script></head>')
    if 'centered-stay-copy' in result and 'data-rio-holidays' not in result:
        result=result.replace('</head>','<script defer src="/welcome-alignment.js?v=20261207-subtitle-axis"></script></head>')
    result=result.replace('</head>',f'<meta name="posto6-release" content="{release_id()}"/><script defer src="/site-update.js?v=20261207-auto-refresh"></script></head>')
    if 'home-cover-hero' in result:
        result=result.replace('</head>','<link rel="stylesheet" href="/tablet-home.css?v=20261208-stable-theme-colors"/></head>')
    return result.replace('</head>', ANALYTICS + '</head>')
