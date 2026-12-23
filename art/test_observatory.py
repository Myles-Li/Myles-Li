"""Offline checks for pin changes, day counts and layout variants."""
from datetime import date, timedelta
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
import observatory as sky


class AtlasTests(unittest.TestCase):
    def test_choices(self):
        for names in ([], ['b'], ['b', 'a'], ['c','a','b'], ['b','c','a','d','e','f']):
            projects = [dict(name=n) for n in 'abcdefgh']
            sky.arrange(projects, [sky.OWNER+'/'+n for n in names])
            pins = sorted((p['pin'],p['name']) for p in projects if 'pin' in p)
            self.assertEqual([name for _,name in pins], names)
            self.assertEqual(len({(p['x'],p['y']) for p in projects}),len(projects))
            for i,name in enumerate(names):
                p = next(p for p in projects if p['name']==name)
                self.assertEqual(p['star'],sky.LIBRA[i][0])

    @patch.dict(sky.os.environ, {'GH_TOKEN':''})
    def test_fallback(self):
        with patch.object(sky, 'fetch', return_value='<h2>Popular repositories</h2>'):
            self.assertEqual(sky.pinned(),[])
        with patch.object(sky, 'fetch', return_value='<h2>Pinned</h2><li class="pinned-item-list-item"><a href="/Myles-Li/a">a</a></li>'):
            self.assertEqual(sky.pinned(),['Myles-Li/a'])
        with patch.object(sky, 'fetch', return_value='Incomplete page'), self.assertRaises(ValueError):
            sky.pinned()

    def test_future_labels(self):
        self.assertEqual(sky.fit('Cijian',21,120),'Cijian')
        self.assertEqual(sky.fit('Java',19,78),'Java')
        self.assertTrue(sky.fit('W'*16,21,166).endswith('…'))
        for compact in (True,False):
            projects = [dict(name='W'*45+str(i),language='JavaScript',stars=i) for i in range(6)]
            sky.arrange(projects,[sky.OWNER+'/'+p['name'] for p in projects])
            days = [date(2026,1,1)+timedelta(days=i) for i in range(56)]
            root = ElementTree.fromstring(sky.draw(projects,days,[1]*56,False,compact))
            labels = root.findall('.//{*}text[@class="label"]')
            self.assertEqual(len(labels),6)
            self.assertTrue(all(node.text.endswith('…') for node in labels))

    def test_phone_cover(self):
        for names in ([], ['a'], list('abcdef')):
            projects = [dict(name=n,stars=i) for i,n in enumerate('abcdef')]
            sky.arrange(projects, [sky.OWNER+'/'+name for name in names])
            for cn in (True,False):
                cover = sky.horizon(projects,cn)
                root = ElementTree.fromstring(cover)
                self.assertEqual(root.get('viewBox'),'0 0 1000 500')
                self.assertEqual(len(root.findall('.//{*}text')),1)
                self.assertEqual(len(root.findall('.//{*}g/{*}title')),len(names))
                self.assertIn('6 个项目' if cn else '6 projects',cover)
                self.assertIn('收到 15 个星标' if cn else '15 GitHub stars',cover)
                self.assertIn('data:image/webp;base64,',cover)
                self.assertNotIn('<script',cover)

    def test_activity(self):
        days = [date(2026,1,1)+timedelta(days=i) for i in range(56)]
        for counts, peaks in [([0]*56, 0), ([5]*56, 2), ([7]+[0]*55, 1),
                              ([2, 2, 0, 1]*14, 2)]:
            root = ElementTree.fromstring(sky.draw([], days, counts))
            columns = root.findall('.//{*}g[@class="day"]')
            self.assertEqual(len(columns), 56)
            self.assertEqual(sum(c.find('{*}use') is not None for c in columns), peaks)
            for day, n, column in zip(days, counts, columns):
                self.assertEqual(column.find('{*}title').text, f'{day} · {n}')
                if n:
                    bar = column.find('{*}rect')
                    self.assertAlmostEqual(float(bar.get('height')), 47*n/max(counts), delta=.06)
                else:
                    self.assertIsNone(column.find('{*}rect'))

    def test_layout(self):
        self.assertEqual(sky.stats([0,3,1,2,0,8,9]),3)
        days = [date(2026,1,1)+timedelta(days=n) for n in range(56)]
        for cn in (True,False):
            for small in (True,False):
                projects = [dict(name='a', language='C++', stars=9)]
                sky.arrange(projects,[])
                chart = sky.draw(projects,days,[0]*56,cn,small)
                root = ElementTree.fromstring(chart)
                self.assertEqual(root.get('viewBox'), '0 0 640 563' if small else '0 0 1000 480')
                self.assertIn('data:font/woff2;base64,',chart)
                self.assertIn('SIL OPEN FONT LICENSE',chart)
                self.assertIn('Source Serif 4 Project Authors',chart)
                self.assertIn('font-style:italic',chart)
                self.assertNotIn('https://fonts.gstatic.com',chart)
                self.assertIn('>9</text>',chart)
                self.assertNotIn('<script',chart)


if __name__ == '__main__':
    unittest.main()
