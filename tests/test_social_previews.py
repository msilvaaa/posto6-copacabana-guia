"""Every shared route exposes the active page photo without executing JavaScript."""
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from activities_topics import parse
from social_preview import ORIGIN, with_social_preview

ROOT = Path(__file__).resolve().parents[1]


class SharingPreviewTests(unittest.TestCase):
    def test_all_internal_routes_match_their_active_photo_and_language(self):
        count = 0
        for lang in ('pt', 'es', 'en'):
            for page in (ROOT / lang).rglob('index.html'):
                if page == ROOT / lang / 'index.html':
                    continue
                with self.subTest(page=page.relative_to(ROOT)):
                    doc = parse(page.read_text())
                    meta = {n.attrs['property']: n.attrs.get('content') for n in doc.all(lambda n: n.tag == 'meta' and 'property' in n.attrs)}
                    self.assertEqual(meta['og:url'], ORIGIN + '/' + str(page.relative_to(ROOT)).removesuffix('index.html'))
                    self.assertEqual(meta['og:locale'], {'pt':'pt_BR','es':'es_ES','en':'en_US'}[lang])
                    self.assertTrue(meta['og:title'])
                    self.assertTrue(meta['og:description'])
                    visual = doc.all(lambda n:n.has('native-photo') or n.has('section-visual'))[0]
                    photo = visual.all(lambda n:n.tag == 'img' and 'hidden' not in n.attrs)[0]
                    if photo.attrs['src'].startswith('https://'):
                        self.assertEqual(meta['og:image'], photo.attrs['src'])
                    else:
                        source = ROOT / photo.attrs['src'].lstrip('/')
                        expected = 'assets/share/' + sha256(source.read_bytes()).hexdigest()[:16] + '.jpg'
                        self.assertEqual(meta['og:image'], ORIGIN + '/' + expected)
                        with Image.open(ROOT / expected) as image:
                            self.assertEqual(image.format, 'JPEG')
                            self.assertEqual(image.size, (int(meta['og:image:width']), int(meta['og:image:height'])))
                            with Image.open(source) as original:
                                self.assertEqual(image.size, original.size)
                    count += 1
        self.assertEqual(count, 115)

    def test_shopping_supermarket_and_bar_cafe_images_are_distinct(self):
        def image(route):
            doc = parse((ROOT / route / 'index.html').read_text())
            return doc.all(lambda n:n.tag == 'meta' and n.attrs.get('property') == 'og:image')[0].attrs['content']
        self.assertNotEqual(image('pt/estabelecimentos'), image('pt/estabelecimentos/supermercados'))
        self.assertNotEqual(image('pt/bares'), image('pt/bares/cafes'))

    def test_reapplying_metadata_does_not_duplicate_tags(self):
        path = Path('pt/bares/index.html')
        result = with_social_preview((ROOT / path).read_text(), path)
        doc = parse(result)
        self.assertEqual(len(doc.all(lambda n:n.tag == 'meta' and n.attrs.get('property') == 'og:image')), 1)
        self.assertEqual(len(doc.all(lambda n:n.tag == 'link' and n.attrs.get('rel') == 'canonical')), 1)


if __name__ == '__main__':
    unittest.main()
