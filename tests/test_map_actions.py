"""Pins and verified walking badges must remain one right-hand action group."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from activities_topics import parse
from content_layout import standardize_map_actions
ROOT=Path(__file__).resolve().parents[1]

class MapActionTests(unittest.TestCase):
    def test_nested_walking_badge_moves_with_pin_without_losing_text_or_destination(self):
        doc=parse('<a class="native-link" href="https://maps.app.goo.gl/example"><svg data-symbol="pin"></svg><span class="venue-name">Alva <span class="walking-label-tail">Padaria<img class="walking-distance-symbol" data-walking-m="700"/></span></span></a>')
        standardize_map_actions(doc)
        result=doc.html()
        standardize_map_actions(doc)
        self.assertEqual(doc.html(),result)
        link=doc.all(lambda n:n.tag=='a')[0]
        self.assertEqual(link.attrs['href'],'https://maps.app.goo.gl/example')
        group=link.all(lambda n:n.has('geo-map-actions'))[0]
        self.assertEqual([n.tag for n in group.children],['svg','img'])
        self.assertIn('Alva ',link.html());self.assertIn('Padaria',link.html())

    def test_all_generated_map_pins_and_walking_badges_share_an_action_group(self):
        count=0
        for lang in ['pt','en','es']:
            for page in (ROOT/lang).rglob('index.html'):
                doc=parse(page.read_text())
                for link in doc.all(lambda n:n.has('geo-map-link')):
                    with self.subTest(page=page.relative_to(ROOT),href=link.attrs['href']):
                        groups=link.all(lambda n:n.has('geo-map-actions'))
                        self.assertEqual(len(groups),1)
                        self.assertTrue(groups[0].all(lambda n:n.tag=='svg' and n.attrs.get('data-symbol')=='pin'))
                        for badge in link.all(lambda n:n.has('walking-distance-symbol')):
                            self.assertIs(badge.parent,groups[0])
                        count+=1
        self.assertGreater(count,400)

if __name__=='__main__':unittest.main()
