"""Offline checks for pin changes, day counts and layout variants."""
import base64
from datetime import date, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
import observatory as sky


class AtlasTests(unittest.TestCase):
    def test_pin_poll_compares_order_and_skips_unchanged_catalog(self):
        projects = [dict(name='a', pin=2), dict(name='c'), dict(name='b', pin=1)]
        encoded = base64.b64encode(json.dumps(projects).encode()).decode()
        a, b, c = [sky.OWNER + '/' + n for n in 'abc']
        with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
            self.assertTrue(sky.pins_unchanged([b,a]))
            for pins in ([a,b], [b,c], [b], [], [b,a,c]):
                self.assertFalse(sky.pins_unchanged(pins))
            with patch.object(sky, 'pinned', return_value=[b,a]), patch.object(sky, 'snapshot') as build:
                sky.main(if_pins_changed=True)
                build.assert_not_called()
        with patch.object(sky, 'fetch', return_value='{}'):
            self.assertFalse(sky.pins_unchanged([]))

    def test_pin_replacement_reorder_and_removal_reach_every_chart(self):
        projects = [dict(name=name, language='Lean', stars=1, pushed='2026-01-01T04:00:00Z')
                    for name in ['a','b','c']]
        days = [date(2026,1,1) + timedelta(days=i) for i in range(sky.WINDOW)]

        def build(names):
            sky.arrange(projects, names)
            return projects, days, [1] * sky.WINDOW

        with TemporaryDirectory() as folder, patch.object(sky, 'OUT', Path(folder)), \
                patch.object(sky, 'snapshot', side_effect=build), \
                patch.object(sky, 'pins_unchanged', return_value=False):
            for order in (['a','b'], ['c','b'], ['b','c'], []):
                names = [sky.OWNER+'/'+n for n in order]
                with patch.object(sky, 'pinned', return_value=names):
                    sky.main(if_pins_changed=True)
                saved = json.loads((sky.OUT/'catalog.json').read_text(encoding='utf8'))
                self.assertEqual(sky.pin_order(saved), order)
                self.assertEqual(sum('star' in p for p in saved), len(order))
                charts = list(sky.OUT.glob('libra*.svg'))
                self.assertEqual(len(charts), 6)
                for chart in charts:
                    root = ElementTree.parse(chart)
                    titles = [t.text for t in root.findall('.//{*}g/{*}title')]
                    self.assertEqual([t for t in titles if t in ('a','b','c')], order, chart.name)
                    if 'horizon' not in chart.name:
                        self.assertEqual([t.text for t in root.findall('.//{*}text[@class="label"]')],
                                         order, chart.name)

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

    def test_project_and_star_spacing(self):
        for zh in (False, True):
            for count, stars in [(1, 0), (26, 4), (97, 65), (103, 1000), (1024, 100000)]:
                root = ElementTree.fromstring('<g>'+sky.totals(56, 187, count, stars, zh, 24)+'</g>')
                projects, number = root.findall('text')
                size = int(projects.get('font-size'))
                star_x = float(root.find('g').get('transform').split('(')[1].split()[0])
                self.assertGreaterEqual(star_x - 56, size * (6.3 if zh else 7.0))
                self.assertGreaterEqual(float(number.get('x'))-star_x, .89*size)
                self.assertLess(float(number.get('x'))+.61*size*len(str(stars)), 302)
                self.assertEqual(number.text, str(stars))

    def test_named_pins(self):
        names = ['Cijian','matmul-4x4-rank-41','lora-merge-capacity',
                 'sharded-nucleus-sampling','moe-placement-regret','first-symbol-memory',
                 'kerr-shadow-geometry','jr313-lean','loopover-nrg-4x4']
        for zh in (False, True):
            for name in names:
                title = sky.caption(name, zh)
                self.assertEqual(sky.fit(title, 21, 174), title)

    def test_phone_cover(self):
        for names in ([], ['a'], list('abcdef')):
            projects = [dict(name=n,stars=i) for i,n in enumerate('abcdef')]
            sky.arrange(projects, [sky.OWNER+'/'+name for name in names])
            for cn in (True,False):
                cover = sky.horizon(projects,cn)
                root = ElementTree.fromstring(cover)
                self.assertEqual(root.get('viewBox'),'0 0 1000 500')
                self.assertEqual([x.text for x in root.findall('.//{*}text')],
                                 ['6 个项目' if cn else '6 projects', '15'])
                self.assertEqual(len(root.findall('.//{*}g/{*}title')),len(names)+1)
                self.assertEqual(len(root.findall('.//{*}path[@class="marker"]')),1)
                self.assertIn('6 个项目' if cn else '6 projects',cover)
                self.assertIn('收到 15 个星标' if cn else '15 GitHub stars',cover)
                self.assertIn('data:image/webp;base64,',cover)
                self.assertEqual(len(root.findall('.//{*}g[@class="phone-totals"]/{*}text')), 2)
                self.assertIn('max-width:365px',cover)
                self.assertIn('max-width:320px',cover)
                self.assertNotIn('<script',cover)

    def test_phone_totals_fit(self):
        for zh in (False, True):
            for count, stars in [(1, 0), (26, 4), (128, 4096), (1000, 100000)]:
                values = sky.totals(78, 289, count, stars, zh, 38, available=350)
                root = ElementTree.fromstring('<g>'+values+'</g>')
                word, number = root.findall('text')
                self.assertTrue(word.text.startswith(str(count)))
                self.assertEqual(number.text, str(stars))
                size = float(number.get('font-size'))
                self.assertLessEqual(float(number.get('x'))+.61*size*len(str(stars)), 428.1)
                if count < 1000 and stars <= 4096:
                    self.assertGreaterEqual(size, 31)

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
                self.assertEqual('font-family:LibraCaption' in chart, cn)
                self.assertEqual('2017-2023 Adobe' in chart, cn)


if __name__ == '__main__':
    unittest.main()
