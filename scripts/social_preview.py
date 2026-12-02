"""Server-rendered previews for internal routes, using the active page photograph."""
from hashlib import sha256
from html import escape
from pathlib import Path
import re
from PIL import Image
from activities_topics import parse, Node

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://posto6copacabana.com.br'
START = '<!-- Page sharing preview -->'
END = '<!-- /Page sharing preview -->'


def text_content(node):
    return ''.join(text_content(child) if isinstance(child, Node) else str(child) for child in node.children)


def with_social_preview(source, path):
    source = re.sub(re.escape(START) + '.*?' + re.escape(END), '', source, flags=re.S)
    doc = parse(source)
    lang = doc.all(lambda n: n.tag == 'html')[0].attrs.get('lang', 'pt').split('-')[0]
    head = doc.all(lambda n: n.tag == 'head')[0]
    title = text_content(head.all(lambda n: n.tag == 'title')[0]).strip()
    descriptions = head.all(lambda n: n.tag == 'meta' and n.attrs.get('name') == 'description')
    description = (descriptions[0].attrs.get('content') if descriptions else None) or title
    visual = doc.all(lambda n: n.has('native-photo') or n.has('section-visual'))[0]
    photo = visual.all(lambda n: n.tag == 'img' and 'hidden' not in n.attrs)[0]
    if photo.attrs['src'].startswith('https://'):
        # Some apartment photos are served directly by the public Airbnb image CDN.
        photo_url = photo.attrs['src']
        width, height = int(photo.attrs['width']), int(photo.attrs['height'])
    else:
        original = (ROOT / photo.attrs['src'].lstrip('/')).resolve()
        if not original.is_relative_to(ROOT):
            raise ValueError('Preview image must belong to this site')
        image_path = ROOT / 'assets/share' / (sha256(original.read_bytes()).hexdigest()[:16] + '.jpg')
        image_path.parent.mkdir(parents=True, exist_ok=True)
        # Format encoding only: current photo unchanged, with no crop or resize.
        with Image.open(original) as image:
            width, height = image.size
            if not image_path.exists():
                image.convert('RGB').save(image_path, 'JPEG', quality=82, optimize=True)
        photo_url = ORIGIN + '/' + str(image_path.relative_to(ROOT))
    route = '/' + str(path).lstrip('/').removesuffix('index.html')
    if not route.endswith('/'):
        route += '/'
    url = ORIGIN + route
    locale = {'pt': 'pt_BR', 'es': 'es_ES', 'en': 'en_US'}[lang]
    properties = {'og:type': 'website', 'og:site_name': 'Posto 6 Copacabana',
                  'og:title': title, 'og:description': description, 'og:url': url,
                  'og:locale': locale, 'og:image': photo_url, 'og:image:secure_url': photo_url,
                  'og:image:type': 'image/jpeg', 'og:image:width': width,
                  'og:image:height': height, 'og:image:alt': photo.attrs.get('alt') or title}
    e = lambda value: escape(str(value), quote=True)
    tags = [START, f'<link rel="canonical" href="{e(url)}"/>']
    tags += [f'<meta property="{key}" content="{e(value)}"/>' for key, value in properties.items()]
    tags += [f'<meta name="twitter:{key}" content="{e(value)}"/>' for key, value in
             {'card': 'summary_large_image', 'title': title, 'description': description, 'image': photo_url}.items()]
    tags.append(END)
    return source.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
