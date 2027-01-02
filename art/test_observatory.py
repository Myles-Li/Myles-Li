"""Offline checks for public projects, pin changes, day counts and layout variants."""
import base64
from datetime import date, datetime, timedelta, timezone
import gzip
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
import observatory as sky


def repo(owner, name, **overrides):
    record = dict(id=int.from_bytes(name.lower().encode(), 'big'), name=name,
                  owner={'login': owner, 'id': sky.OWNER_IDS[owner]}, private=False, fork=False,
                  language='Lean', stargazers_count=1, description=None,
                  pushed_at='2026-01-01T04:00:00Z')
    return {**record, **overrides}


def contribution_calendar():
    today = datetime.now(sky.JST).date()
    return ''.join(
        f'<td data-date="{today-timedelta(days=i)}" data-level="0" id="d{i}"></td>'
        f'<tool-tip for="d{i}">No contributions on day {i}</tool-tip>'
        for i in range(sky.WINDOW))


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.notes = json.loads((sky.DOCS/'projects.json').read_text(encoding='utf8'))
        self.rows = {owner: [] for owner in (sky.OWNER, *sky.ORG_TOPICS)}
        for name, note in self.notes.items():
            if note['topic'] in {'memory', 'training', 'inference', 'verification', 'decisions'}:
                owner = sky.RESEARCH
            elif note['topic'] in {'math', 'puzzles'}:
                owner = sky.MATH
            elif note['topic'] == 'physics':
                owner = sky.PHYSICS
            else:
                owner = sky.OWNER
            self.rows[owner].append(repo(owner, name))
        self.personal = self.rows[sky.OWNER]
        self.research = self.rows[sky.RESEARCH]

    def listing(self, overrides):
        return patch.object(sky, 'fetch', side_effect=[json.dumps(overrides.get(owner, rows))
                                                       for owner, rows in self.rows.items()])

    def test_one_explicit_field_only_for_unregistered_personal_repositories(self):
        tags = ['python', 'field-economics']
        personal = [dict(r, topics=tags) for r in self.personal] + [
            repo(sky.OWNER, 'market', topics=tags),
            repo(sky.OWNER, 'soil', topics=['field-earth-science']),
            repo(sky.OWNER, 'misc', topics=['economics']),
            repo(sky.OWNER, 'untagged')]
        math = self.rows[sky.MATH] + [repo(sky.MATH, 'another', topics=tags)]
        with self.listing({sky.OWNER: personal, sky.MATH: math}) as read:
            projects = sky.public_projects()
        self.assertEqual(read.call_count, len(self.rows))
        self.assertEqual(len(projects), len(self.notes)+5)
        self.assertEqual({p['name']: p['topic'] for p in projects if 'topic' in p},
                         {'market': 'field-economics', 'soil': 'field-earth-science'})
        self.assertFalse(any('topics' in p for p in projects))

    def test_invalid_or_ambiguous_field_topics_are_ignored(self):
        field = 'field-economics'
        for tags in (None, field, {}, [field, None], [field, 'field-art'], [field, field],
                     [field, 'field-'], ['FIELD-economics'], ['field-a--b'], ['field-art-'],
                     ['field-123'], ['field-<tag>'], ['field-a/b'], ['field-x\n'],
                     ['field-'+'a'*45], [field]+['topic']*20):
            with self.subTest(tags=tags):
                self.assertIsNone(sky.personal_field(tags))
        self.assertEqual(sky.personal_field(['field-'+'a'*44]), 'field-'+'a'*44)

    def test_field_changes_are_detected_before_the_hourly_refresh(self):
        project = {'name': 'market', 'full_name': sky.OWNER+'/market'}
        tagged = dict(project, topic='field-economics')
        renamed = dict(project, topic='field-earth-science')
        for before, after in ((project, tagged), (tagged, renamed), (tagged, project),
                              (project, project), (tagged, tagged)):
            encoded = base64.b64encode(json.dumps([before]).encode()).decode()
            with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
                self.assertEqual(sky.pins_unchanged([], [after]), before == after)

    def test_transfer_union_uses_public_projects_and_qualified_links(self):
        first, second = (r['name'] for r in self.research[:2])
        # One transfer appears on both lists, another is still personal.
        personal = self.personal + [repo(sky.OWNER, first, stargazers_count=99),
            repo(sky.OWNER, second), repo(sky.OWNER, 'new-project'), repo(sky.OWNER, sky.OWNER),
            repo(sky.OWNER, 'fork', fork=True), repo(sky.OWNER, 'private', private=True),
            repo(sky.OWNER, 'empty', pushed_at=None)]
        research = self.research[:1] + self.research[2:] + [
            repo(sky.RESEARCH, '.github'), repo(sky.RESEARCH, 'new-ai'),
            repo(sky.RESEARCH, 'org-fork', fork=True), repo(sky.RESEARCH, 'internal', private=True),
            repo(sky.RESEARCH, 'internal-only', visibility='internal')]
        extras = {sky.MATH: 'new-math', sky.PHYSICS: 'new-physics', sky.CS: 'new-cs'}
        rows = {sky.OWNER: personal, sky.RESEARCH: research}
        for owner, name in extras.items():
            rows[owner] = self.rows[owner] + [repo(owner, '.github'), repo(owner, name)]
        rows[sky.CS].append(repo(sky.CS, 'disabled', disabled=True))
        with self.listing(rows) as fetch:
            projects = sky.public_projects()
        self.assertEqual(fetch.call_count, len(self.rows))
        self.assertIn('/users/Myles-Li/repos?type=owner', fetch.call_args_list[0].args[0])
        for i, org in enumerate(sky.ORG_TOPICS, 1):
            self.assertIn(f'/orgs/{org}/repos?type=public', fetch.call_args_list[i].args[0])
        additions = ['new-ai', 'new-project', 'new-physics', 'new-math', 'new-cs']
        self.assertEqual({p['name'] for p in projects}, set(self.notes) | set(additions))
        self.assertEqual(len(projects), len(self.notes)+len(additions))
        self.assertEqual(sum(p['stars'] for p in projects), len(projects))
        sky.arrange(projects, [sky.RESEARCH+'/new-ai', sky.OWNER+'/new-project',
                               sky.PHYSICS+'/new-physics', sky.MATH+'/new-math', sky.CS+'/new-cs'])
        self.assertEqual(sky.pin_order(projects), additions)
        for zh in (False, True):
            index = sky.index(projects, [date(2026, 1, 1)], [1], zh)
            self.assertIn(f'[{first}](https://github.com/{sky.RESEARCH}/{first})', index)
            self.assertIn(f'[{second}](https://github.com/{sky.OWNER}/{second})', index)
            self.assertIn('[Cijian](https://github.com/Myles-Li/Cijian)', index)
            self.assertIn('atlas.html'+('?lang=zh' if zh else '')+'#fields)', index)
            self.assertIn('[new-ai](https://github.com/Myles-AI-Research/new-ai)', index)
            for owner, name in extras.items():
                self.assertIn(f'[{name}](https://github.com/{owner}/{name})', index)
            suffix = '/.github/blob/main/profile/README.zh.md' if zh else ''
            orgs = [sky.RESEARCH, sky.CS, sky.MATH, sky.PHYSICS]
            self.assertCountEqual(orgs, sky.ORG_TOPICS)
            urls = re.findall(r'\]\((https://github\.com/[^)]+)\)', index.splitlines()[2])
            self.assertEqual(urls, [f'https://github.com/{org}{suffix}' for org in orgs])

    def test_incremental_math_physics_transfer_preserves_pins(self):
        moved = self.rows[sky.MATH]+self.rows[sky.PHYSICS]
        names = ['kerr-shadow-geometry', 'loopover-nrg-4x4', 'Cijian',
                 'matmul-4x4-rank-41', 'jr313-lean', 'isco-pressure-bounds']
        targets = {r['name']: owner for owner, rows in self.rows.items() for r in rows}
        for count in range(len(moved)+1):
            pending = {r['name'] for r in moved[count:]}
            rows = {owner: [r for r in records if r['name'] not in pending]
                    for owner, records in self.rows.items()}
            rows[sky.OWNER].extend(repo(sky.OWNER, name) for name in pending)
            if count:
                rows[sky.OWNER].append(repo(sky.OWNER, moved[count-1]['name']))
            with self.subTest(moved=count), self.listing(rows):
                projects = sky.public_projects()
                self.assertEqual(len(projects), len(self.notes))
                self.assertEqual({p['name'] for p in projects}, set(self.notes))
                expected = [(sky.OWNER if name in pending else targets[name])+'/'+name for name in names]
                for pins in [[targets[name]+'/'+name for name in names], [sky.OWNER+'/'+name for name in names]]:
                    sky.arrange(projects, pins)
                    self.assertEqual(sky.pin_order(projects, qualified=True), expected)
                encoded = base64.b64encode(json.dumps(projects).encode()).decode()
                with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
                    self.assertTrue(sky.pins_unchanged(expected))
                    self.assertFalse(sky.pins_unchanged(expected[::-1]))
                    after = [targets[name]+'/'+name for name in names]
                    self.assertEqual(sky.pins_unchanged(after), after == expected)

    def test_owner_ids_and_same_name_collisions(self):
        self.assertEqual(sky.OWNER_IDS, {'Myles-Li': 138879978, 'Myles-AI-Research': 375469250,
                                        'Myles-Math-Research': 375486153, 'Myles-Physics-Research': 375486184,
                                        'Myles-CS-Research': 376101999})
        for owner, rows in self.rows.items():
            wrong = repo(owner, 'wrong')
            wrong['owner']['id'] = 123
            with self.listing({owner: rows+[wrong]}):
                with self.assertRaisesRegex(ValueError, 'Unexpected repository owner'):
                    sky.public_projects()
        for owner, name in [(sky.RESEARCH, 'cijian'), (sky.PHYSICS, 'LOOPOVER-NRG-4X4')]:
            clash = repo(owner, name, id=123)
            with self.listing({owner: self.rows[owner]+[clash]}):
                with self.assertRaisesRegex(ValueError, 'Different repositories'):
                    sky.public_projects()

    def test_incomplete_transfer_aborts_before_writing(self):
        cases = [{owner: records[1:]} for owner, records in self.rows.items() if records]
        cases.extend([{sky.MATH: []}, {sky.PHYSICS: []}, {sky.RESEARCH: {'message': 'unavailable'}}])
        for missing in cases:
            with self.listing(missing), \
                    patch.object(sky, 'pinned', return_value=[]), patch.object(sky, 'OUT') as out:
                with self.assertRaises(ValueError):
                    sky.main()
                out.mkdir.assert_not_called()
        with patch.object(sky, 'fetch', side_effect=[json.dumps(self.personal), sky.URLError('offline')]):
            with self.assertRaises(sky.URLError):
                sky.public_projects()

    def test_public_list_paginates_before_filtering(self):
        skipped = [repo(sky.RESEARCH, 'fork-'+str(i), fork=True) for i in range(100)]
        pages = [json.dumps(rows) for rows in self.rows.values()]
        pages.insert(1, json.dumps(skipped))
        with patch.object(sky, 'fetch', side_effect=pages) as fetch:
            projects = sky.public_projects()
        self.assertEqual(len(projects), len(self.notes))
        self.assertTrue(fetch.call_args_list[2].args[0].endswith('&page=2'))

    def test_poll_discovers_unpinned_math_project_and_reuses_pages(self):
        name = 'four-point-circles-13'
        names = [sky.OWNER+'/Cijian']
        if not any(r['name'] == name for r in self.rows[sky.MATH]):
            self.rows[sky.MATH].append(repo(sky.MATH, name))
        with self.listing({}):
            previous = [p for p in sky.public_projects() if p['name'] != name]
        sky.arrange(previous, names)
        old = base64.b64encode(json.dumps(previous).encode()).decode()
        pages = [json.dumps(rows) for rows in self.rows.values()]
        pages.insert(2, json.dumps([repo(sky.MATH, f'fork-{i}', fork=True) for i in range(100)]))
        calendar = contribution_calendar()
        with TemporaryDirectory() as folder, patch.object(sky, 'OUT', Path(folder)), \
                patch.object(sky, 'pinned', return_value=names), \
                patch.object(sky, 'refreshed_this_hour', return_value=True) as recent, \
                patch.object(sky, 'fetch', side_effect=pages+[json.dumps({'content': old}), calendar]) as read:
            sky.main(if_pins_changed=True, ensure_hourly=True)
            recent.assert_not_called()
            self.assertEqual(read.call_count, len(pages)+2)
            self.assertIn('/orgs/Myles-Math-Research/repos?type=public&per_page=100&page=2',
                          read.call_args_list[3].args[0])
            current = (sky.OUT/'catalog.json').read_bytes()
            saved = json.loads(current)
            self.assertEqual(len(saved), len(previous)+1)
            self.assertIn(sky.MATH+'/'+name, [sky.full_name(p) for p in saved])
            self.assertEqual(sky.pin_order(saved, qualified=True), names)
            for file in ('README.md', 'README.zh.md'):
                self.assertIn(f'https://github.com/{sky.MATH}/{name}', (sky.OUT/file).read_text(encoding='utf8'))
            read.reset_mock()
            read.side_effect = pages+[json.dumps({'content': base64.b64encode(current).decode()})]
            with patch.object(sky, 'snapshot') as build:
                sky.main(if_pins_changed=True, ensure_hourly=True)
                build.assert_not_called()
            recent.assert_called_once_with()
            self.assertEqual(read.call_count, len(pages)+1)

    def test_poll_rejects_partial_or_untrusted_sources_before_writing(self):
        impostor = repo(sky.PHYSICS, 'new-project')
        impostor['owner']['id'] += 1
        for rows in ([], self.rows[sky.PHYSICS]+[impostor]):
            with self.listing({sky.PHYSICS: rows}), patch.object(sky, 'pinned', return_value=[]), \
                    patch.object(sky, 'OUT') as out, self.assertRaises(ValueError):
                sky.main(if_pins_changed=True, ensure_hourly=True)
            out.mkdir.assert_not_called()

    def test_poll_detects_replacements_and_transfers_but_ignores_push_order(self):
        a = dict(name='a', full_name=sky.MATH+'/a')
        b = dict(name='b', full_name=sky.OWNER+'/b')
        encoded = base64.b64encode(json.dumps([a, b]).encode()).decode()
        with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
            self.assertTrue(sky.pins_unchanged([], [b, dict(a, stars=99, pushed='2026-12-30T00:00:00Z')]))
            self.assertFalse(sky.pins_unchanged([], [a, dict(b, full_name=sky.RESEARCH+'/b')]))
            self.assertFalse(sky.pins_unchanged([], [a, dict(name='c')]))
            self.assertFalse(sky.pins_unchanged([], [a]))

    def test_mixed_pins_deduplicate_and_keep_order_across_catalog_versions(self):
        name = self.research[0]['name']
        old = f'{sky.OWNER}/{name}'
        new = f'{sky.RESEARCH}/{name}'
        app = f'{sky.OWNER}/Cijian'
        projects = [dict(name='Cijian'), dict(name=name, full_name=new)]
        sky.arrange(projects, ['other/'+name, old, app, new])
        self.assertEqual(sky.pin_order(projects), [name, 'Cijian'])
        self.assertEqual(sky.pin_order(projects, qualified=True), [new, app])
        encoded = base64.b64encode(json.dumps(projects).encode()).decode()
        with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
            self.assertTrue(sky.pins_unchanged([new.lower(), app]))
            self.assertTrue(sky.pins_unchanged([old, new, app, 'someone/other', sky.RESEARCH+'/.github']))
            self.assertFalse(sky.pins_unchanged([app, new]))
        projects[1].pop('full_name')
        encoded = base64.b64encode(json.dumps(projects).encode()).decode()
        with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
            self.assertTrue(sky.pins_unchanged([old, app]))
            self.assertFalse(sky.pins_unchanged([new, app]))
        sky.arrange(projects, [new, app])
        self.assertEqual(sky.pin_order(projects), [name, 'Cijian'])

    def test_offline_actions_and_anonymous_requests(self):
        pin = sky.RESEARCH+'/'+self.research[0]['name']
        pins = {'data': {'user': {'pinnedItems': {'nodes': [{'nameWithOwner': pin}]}}}}
        html = f'<h2>Pinned</h2><li class="pinned-item-list-item"><a href="/{pin}">project</a></li>'
        for token, replies in [('', [html]), ('test', [json.dumps(pins)]),
                               ('test', [json.dumps({'errors':[{}]}), html])]:
            responses = replies + [json.dumps(rows) for rows in self.rows.values()]
            streams = []
            for i, text in enumerate(responses):
                body = text.encode()
                stream = BytesIO(gzip.compress(body) if i % 2 else body)
                stream.headers = {'Content-Encoding': 'gzip'} if i % 2 else {}
                streams.append(stream)
            with patch.dict(sky.os.environ, {'GH_TOKEN': token}), \
                    patch.object(sky, 'urlopen', side_effect=streams) as send:
                self.assertEqual(sky.pinned(), [pin])
                self.assertEqual(len(sky.public_projects()), len(self.notes))
            self.assertEqual(send.call_count, len(responses))
            for call in send.call_args_list:
                req = call.args[0]
                self.assertEqual(req.get_header('Accept-encoding'), 'gzip')
                expected = 'Bearer test' if token and req.host == 'api.github.com' else None
                self.assertEqual(req.get_header('Authorization'), expected)
            self.assertEqual(send.call_args_list[0].args[0].get_method(), 'POST' if token else 'GET')


class ProfileFileTests(unittest.TestCase):
    start = '<!-- projects:auto:start -->'
    end = '<!-- projects:auto:end -->'

    @staticmethod
    def project(owner, name):
        return dict(name=name, full_name=f'{owner}/{name}', language='Lean', stars=0,
                    pushed='2026-01-01T04:00:00Z')

    @staticmethod
    def link(name, path, owner=sky.MATH, branch='main'):
        href = f'https://github.com/{owner}/{name}/blob/{branch}/{path}'
        return f'<a href="{href}"><img src="icon.svg" height="30" alt="file"></a>'

    @staticmethod
    def response(text, owner=sky.MATH, lang='en'):
        reply = BytesIO(text.encode() if isinstance(text, str) else text)
        reply.status = 200
        filename = 'README.zh.md' if lang == 'zh' else 'README.md'
        reply.url = f'https://raw.githubusercontent.com/{owner}/.github/main/profile/{filename}'
        return reply

    @staticmethod
    def card(owner, name, label, picture=False, suffix=''):
        icon = '<img src="open.svg">'
        if picture:
            icon = f'<picture><source media="(max-width: 389px)" srcset="small.svg">{icon}</picture>'
        return f'{label}<br>\n<a href="https://github.com/{owner}/{name}{suffix}">{icon}</a>'

    def test_bilingual_cards_for_every_org_with_manual_notes_taking_priority(self):
        projects, replies = [], []
        for owner in sky.ORG_TOPICS:
            name = 'future-' + owner.split('-')[1].lower()
            projects.append(self.project(owner, name))
            for lang, title in [('en', 'Time &amp; space'), ('zh', '算法&ensp;·&ensp;时间与空间')]:
                card = self.card(owner, name, title, picture=True)
                pdf = self.link(name, 'paper.pdf' if lang == 'en' else 'other.pdf', owner)
                card += pdf.replace('<img ', '<picture><img ').replace('></a>', '></picture></a>')
                if owner == sky.RESEARCH:
                    card += '\n' + self.card(owner, 'attention-visibility', title)
                replies.append(self.response(f'{self.start}\n{card}\n{self.end}', owner, lang))
        manual = self.project(sky.RESEARCH, 'attention-visibility')
        with patch.object(sky, 'urlopen', side_effect=replies) as read, \
                patch.object(sky, 'published_catalog') as previous:
            sky.add_profile_files(projects + [manual])
            previous.assert_not_called()
        self.assertEqual([c.args[0].full_url for c in read.call_args_list], [r.url for r in replies])
        self.assertEqual(manual, self.project(sky.RESEARCH, 'attention-visibility'))
        for project in projects:
            self.assertEqual(project['en'], 'Time & space')
            self.assertEqual(project['zh'], '时间与空间')
            self.assertEqual(project['pdf'], 'paper.pdf')

    def test_translation_outage_keeps_titles_only_for_the_matching_public_project(self):
        owner = sky.PHYSICS
        old = [dict(self.project(owner, 'clock'), en='Old title', zh='旧的中文说明', lean='stale.lean', pin=2),
               dict(self.project(sky.MATH, 'new'), zh='不同组织'),
               dict(self.project(owner, 'gone'), zh='不再公开')]
        blob = json.dumps({'content': base64.b64encode(json.dumps(old).encode()).decode()})
        en = self.card(owner, 'clock', 'New title') + self.link('clock', 'clock.pdf', owner)
        for bad in (TimeoutError(), '', self.card(owner, 'clock', 'English fallback'),
                    self.card(owner, 'clock', '中文&lt;b&gt;'), self.card(sky.MATH, 'clock', '错误组织'),
                    self.card(owner, 'clock', '标题甲') + '\n' + self.card(owner, 'clock', '标题乙')):
            projects = [self.project(owner, name) for name in ('clock', 'new')]
            zh = bad if isinstance(bad, Exception) else self.response(f'{self.start}\n{bad}\n{self.end}', owner, 'zh')
            replies = [self.response(f'{self.start}\n{en}\n{self.end}', owner), zh]
            with self.subTest(bad=bad), patch.object(sky, 'urlopen', side_effect=replies), \
                    patch.object(sky, 'fetch', return_value=blob) as read:
                sky.add_profile_files(projects)
                read.assert_called_once_with('https://api.github.com/repos/Myles-Li/Myles-Li/contents/catalog.json?ref=orbits')
                self.assertEqual(projects, [
                    dict(self.project(owner, 'clock'), en='New title', zh='旧的中文说明', pdf='clock.pdf'),
                    self.project(owner, 'new')])

    def test_chinese_is_independent_of_english_and_previous_catalog(self):
        card = self.card(sky.MATH, 'future', '有几种答案？', suffix='/blob/main/README.zh.md')
        for history in (sky.URLError('offline'), 'not json', json.dumps({'content': 'e30='})):
            project = self.project(sky.MATH, 'future')
            zh = self.response(f'{self.start}\n{card}\n{self.end}', lang='zh')
            with self.subTest(history=history), patch.object(sky, 'urlopen', side_effect=[TimeoutError(), zh]), \
                    patch.object(sky, 'fetch', side_effect=[history]):
                sky.add_profile_files([project])
            self.assertEqual(project, dict(self.project(sky.MATH, 'future'), zh='有几种答案？'))

    def test_computer_science_links_use_the_cs_directory(self):
        project = self.project(sky.CS, 'future-algorithm')
        links = ''.join(self.link(project['name'], path, sky.CS)
                        for path in ('paper/paper.pdf', 'lean/Check.lean'))
        base = f'https://github.com/{sky.CS}/future-algorithm'
        def card(title, suffix):
            link = f'<a href="{base}{suffix}"><img src="open.svg"></a>'
            result = self.response(f'{self.start}\n{title}<br>\n{link}{links}\n{self.end}', sky.CS)
            if suffix:
                result.url = result.url.replace('README.md', 'README.zh.md')
            return result
        en = card('Time &amp; space', '')
        zh = card('时间与空间', '/blob/main/README.zh.md')
        with patch.object(sky, 'urlopen', side_effect=[en, zh]) as read:
            sky.add_profile_files([project])
        self.assertEqual([call.args[0].full_url for call in read.call_args_list], [en.url, zh.url])
        self.assertEqual(project['en'], 'Time & space')
        self.assertEqual(project['zh'], '时间与空间')
        self.assertEqual(project['pdf'], 'paper/paper.pdf')
        self.assertEqual(project['lean'], 'lean/Check.lean')

    def test_files_reach_catalog_once_per_org_only_when_redrawing(self):
        projects = [self.project(sky.PHYSICS, 'future-physics'), self.project(sky.MATH, 'future-a'),
                    self.project(sky.MATH, 'future-b'), self.project(sky.MATH, 'matmul-4x4-rank-41')]
        links = (self.link('future-a', 'papers/Note%20%281%29.pdf') +
                 self.link('future-a', 'src/%E8%AF%81%E6%98%8E.lean') +
                 self.link('future-b', 'B%2BC.PDF') +
                 self.link('matmul-4x4-rank-41', 'ignore.pdf'))
        outside = self.link('future-b', 'ignore.lean')
        response = self.response(f'{outside}\r\n{self.start}\r\n  {links}\r\n{self.end}\r\n{outside}')
        with TemporaryDirectory() as folder, patch.object(sky, 'OUT', Path(folder)), \
                patch.object(sky, 'pinned', return_value=[]), patch.object(sky, 'public_projects', return_value=projects), \
                patch.object(sky, 'fetch', return_value=contribution_calendar()), \
                patch.object(sky, 'published_catalog', return_value=[]) as previous, \
                patch.object(sky, 'urlopen', side_effect=[sky.URLError('offline'), TimeoutError(),
                                                         response, self.response('', lang='zh')]) as read:
            sky.main()
            self.assertEqual(read.call_count, 4)
            self.assertEqual(read.call_args_list[2].args[0].full_url, response.url)
            self.assertTrue(all(c.args[0].get_header('Authorization') is None for c in read.call_args_list))
            raw = (sky.OUT/'catalog.json').read_bytes()
            physics, first, second, manual = json.loads(raw)
            self.assertEqual(physics['name'], 'future-physics')
            self.assertNotIn('pdf', physics)
            self.assertEqual(first['pdf'], 'papers/Note (1).pdf')
            self.assertEqual(first['lean'], 'src/证明.lean')
            self.assertEqual(second['pdf'], 'B+C.PDF')
            self.assertNotIn('lean', second)
            self.assertNotIn('pdf', manual)
            previous.return_value = json.loads(raw)
            read.reset_mock()
            sky.main(if_pins_changed=True)
            read.assert_not_called()

    def test_no_requests_for_existing_notes_and_personal_projects(self):
        with patch.object(sky, 'urlopen') as read:
            sky.add_profile_files([self.project(sky.MATH, 'four-point-circles-13'),
                                   self.project(sky.OWNER, 'future-personal')])
            read.assert_not_called()

    def test_named_blocks_and_original_skip_manual_chapters(self):
        owner = sky.RESEARCH
        projects = [self.project(owner, name) for name in ('first', 'other', 'last')]
        manual = self.link('first', 'manual.pdf', owner) + self.link('other', 'manual.lean', owner)
        text = '\r\n'.join([
            '\ufeff## Memory', manual, '<!-- projects:auto:memory:start -->',
            self.link('first', 'proof.lean', owner) + self.link('first', 'paper.pdf', owner),
            '<!-- projects:auto:memory:end -->', '## More', manual, 'See `projects:auto:memory`.',
            self.start, self.link('other', 'other.pdf', owner), self.end, manual,
            '<!-- projects:auto:topic-2:start -->', self.link('last', 'src/Last.lean', owner),
            '<!-- projects:auto:topic-2:end -->', manual,
            '<!-- projects:auto:empty:start -->', '<!-- projects:auto:empty:end -->'])
        replies = [self.response(text, owner), self.response('', owner, 'zh')]
        with patch.object(sky, 'urlopen', side_effect=replies) as read, \
                patch.object(sky, 'published_catalog', return_value=[]):
            sky.add_profile_files(projects)
            self.assertEqual(read.call_count, 2)
        self.assertEqual(projects, [
            dict(self.project(owner, 'first'), pdf='paper.pdf', lean='proof.lean'),
            dict(self.project(owner, 'other'), pdf='other.pdf'),
            dict(self.project(owner, 'last'), lean='src/Last.lean')])

    def test_conflicting_paths_in_different_blocks_are_still_ambiguous(self):
        text = '\n'.join([self.start, self.link('future', 'one.pdf'), self.end,
                          '<!-- projects:auto:math:start -->', self.link('future', 'two.pdf'),
                          '<!-- projects:auto:math:end -->'])
        with patch.object(sky, 'urlopen', return_value=self.response(text)):
            self.assertEqual(sky.profile_files(sky.MATH), {})

    def test_reject_entire_profile_if_any_block_is_malformed(self):
        start = '<!-- projects:auto:math:start -->'
        end = '<!-- projects:auto:math:end -->'
        link = self.link('future', 'paper.pdf')
        original = '\n'.join([self.start, link, self.end])
        chapter = '\n'.join([start, link, end])
        invalid = [chapter, original+'\n'+original, start+'\n'+original+'\n'+end,
                   '\n'.join([self.start, start, link, self.end, end])]
        for bad in (chapter+'\n'+chapter, start, end, end+'\n'+start,
                    chapter.replace(end, end.replace('math', 'puzzles')),
                    chapter.replace('math', 'bad_key'), chapter.replace('math', '2math'),
                    chapter.replace('math', 'Math'), ' '+chapter, chapter+' extra'):
            invalid.append(original+'\n'+bad)
        for text in invalid:
            with self.subTest(text=text), patch.object(sky, 'urlopen', return_value=self.response(text)):
                self.assertEqual(sky.profile_files(sky.MATH), {})

    def test_ignore_ambiguous_offsite_cross_repo_and_unsafe_paths(self):
        name = 'future-a'
        links = [self.link(name, path) for path in (
            '../a.lean', 'dir/./a.lean', '/root.lean', 'dir//a.lean', 'a%2Fb.lean',
            '%2E%2E/a.lean', '%252E%252E/a.lean', 'a%5Cb.lean', 'src/%00a.lean',
            'a.lean?file=b.lean', 'a.lean#x', 'file.txt', 'first.pdf', 'second.pdf')]
        links.extend([self.link('other', 'elsewhere.lean'),
                      self.link(name, 'other.lean', owner=sky.RESEARCH),
                      self.link(name, 'wrong.lean', branch='dev'),
                      self.link(name, 'offsite.lean').replace('github.com/', 'github.com.example/'),
                      self.link(name, 'text.lean').replace('<img ', '<span ')])
        text = f"{self.start}\n{''.join(links)}\n{self.end}"
        project = self.project(sky.MATH, name)
        with patch.object(sky, 'urlopen', side_effect=[self.response(text), self.response('', lang='zh')]), \
                patch.object(sky, 'published_catalog', return_value=[]):
            sky.add_profile_files([project])
        self.assertEqual(project, self.project(sky.MATH, name))

    def test_malformed_profiles_fall_back_without_blocking_the_project(self):
        valid = f"{self.start}\n{self.link('future-a', 'real.pdf')}\n{self.end}"
        moved = self.response(valid)
        moved.url = 'https://example.org/README.md'
        for reply in (moved, self.response(valid+self.end), self.response(valid.replace(self.start, '')),
                      self.response('text '+valid), self.response(b'\xff'+valid.encode()),
                      self.response(valid+'\n'+'a'*(512*1024)), TimeoutError()):
            project = self.project(sky.MATH, 'future-a')
            with patch.object(sky, 'urlopen', side_effect=[reply, TimeoutError()]), \
                    patch.object(sky, 'published_catalog', return_value=[]):
                sky.add_profile_files([project])
            self.assertNotIn('pdf', project)


class RefreshTests(unittest.TestCase):
    def test_window_boundaries_and_delayed_runs(self):
        for now, created, covered in [
            ('2026-12-30T00:02+00:00', '2026-12-29T23:56:59Z', False),
            ('2026-12-30T00:02+00:00', '2026-12-29T23:57:00Z', True),
            ('2026-12-30T09:56:59+09:00', '2026-12-30T00:01:00Z', True),
            ('2026-12-30T09:57:00+09:00', '2026-12-30T00:56:59Z', False),
            ('2026-12-30T10:08+00:00', '2026-12-30T04:00:00Z', False),
            ('2026-12-30T10:08+00:00', '2026-12-30T11:00:00Z', False),
        ]:
            last = dict(created_at=created, conclusion='success')
            with self.subTest(now=now, created=created), patch.object(
                    sky, 'fetch', return_value=json.dumps({'workflow_runs': [last]})) as read:
                self.assertEqual(sky.refreshed_this_hour(datetime.fromisoformat(now)), covered)
                read.assert_called_once_with(
                    'https://api.github.com/repos/Myles-Li/Myles-Li/actions/workflows/'
                    'observatory.yml/runs?branch=main&status=success&per_page=1')

    def test_missing_or_unusable_history_requires_full_refresh(self):
        now = datetime(2026, 12, 30, 10, 2, tzinfo=timezone.utc)
        failed = dict(created_at='2026-12-30T09:57:00Z', conclusion='failure')
        for reply in ('{}', '{"workflow_runs":[]}', 'bad json',
                      json.dumps({'workflow_runs': [failed]}),
                      sky.URLError('offline'), TimeoutError()):
            with self.subTest(reply=reply), patch.object(sky, 'fetch', side_effect=[reply]):
                self.assertFalse(sky.refreshed_this_hour(now))

    def test_missed_hour_recovers_once_without_changing_output(self):
        projects = [dict(name='Cijian', full_name='Myles-Li/Cijian', language='Java',
                         stars=1, pushed='2026-01-01T04:00:00Z')]
        names = ['Myles-Li/Cijian']
        sky.arrange(projects, names)
        days = [date(2026, 1, 1) + timedelta(days=i) for i in range(sky.WINDOW)]
        with TemporaryDirectory() as folder, patch.object(sky, 'OUT', Path(folder)), \
                patch.object(sky, 'pinned', return_value=names), \
                patch.object(sky, 'public_projects', return_value=projects), \
                patch.object(sky, 'snapshot', return_value=(projects, days, [0]*sky.WINDOW)) as build, \
                patch.object(sky, 'datetime', wraps=datetime) as clock, patch.object(sky, 'fetch') as read:
            sky.main()  # Manual or push runs always rebuild without checking history.
            read.assert_not_called()
            before = {f.name: f.read_bytes() for f in sky.OUT.iterdir()}
            blob = json.dumps({'content': base64.b64encode(before['catalog.json']).decode()})
            def success(when):
                return json.dumps({'workflow_runs': [dict(created_at=when, conclusion='success')]})
            read.side_effect = [blob, success('2026-12-30T03:12:00Z'),
                                blob, success('2026-12-30T09:02:00Z')]
            clock.now.return_value = datetime(2026, 12, 30, 9, 2, tzinfo=timezone.utc)
            build.reset_mock()
            sky.main(if_pins_changed=True, ensure_hourly=True)
            build.assert_called_once_with(names, projects)
            self.assertEqual({f.name: f.read_bytes() for f in sky.OUT.iterdir()}, before)
            clock.now.return_value += timedelta(minutes=5)
            sky.main(if_pins_changed=True, ensure_hourly=True)
            build.assert_called_once_with(names, projects)
            self.assertEqual(read.call_count, 4)

    def test_pin_change_never_waits_for_the_hour(self):
        with patch.object(sky, 'pinned', return_value=[]), \
                patch.object(sky, 'public_projects', return_value=[]), \
                patch.object(sky, 'pins_unchanged', return_value=False), \
                patch.object(sky, 'refreshed_this_hour') as history, \
                patch.object(sky, 'snapshot', side_effect=RuntimeError('building')) as build:
            with self.assertRaisesRegex(RuntimeError, 'building'):
                sky.main(if_pins_changed=True, ensure_hourly=True)
            build.assert_called_once_with([], [])
            history.assert_not_called()


class AtlasTests(unittest.TestCase):
    def test_pin_poll_compares_order_and_skips_unchanged_catalog(self):
        projects = [dict(name='a', pin=2), dict(name='c'), dict(name='b', pin=1)]
        encoded = base64.b64encode(json.dumps(projects).encode()).decode()
        a, b, c = [sky.OWNER + '/' + n for n in 'abc']
        with patch.object(sky, 'fetch', return_value=json.dumps({'content': encoded})):
            self.assertTrue(sky.pins_unchanged([b,a]))
            for pins in ([a,b], [b,c], [b], [], [b,a,c]):
                self.assertFalse(sky.pins_unchanged(pins))
            with patch.object(sky, 'pinned', return_value=[b,a]), \
                    patch.object(sky, 'public_projects', return_value=projects), patch.object(sky, 'snapshot') as build:
                sky.main(if_pins_changed=True)
                build.assert_not_called()
        with patch.object(sky, 'fetch', return_value='{}'):
            self.assertFalse(sky.pins_unchanged([]))

    def test_pin_replacement_reorder_and_removal_reach_every_chart(self):
        projects = [dict(name=name, language='Lean', stars=1, pushed='2026-01-01T04:00:00Z')
                    for name in ['a','b','c']]
        days = [date(2026,1,1) + timedelta(days=i) for i in range(sky.WINDOW)]

        def build(names, projects):
            sky.arrange(projects, names)
            return projects, days, [1] * sky.WINDOW

        with TemporaryDirectory() as folder, patch.object(sky, 'OUT', Path(folder)), \
                patch.object(sky, 'public_projects', return_value=projects), \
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
                self.assertEqual(len(charts), 8)
                self.assertEqual({c.name for c in charts if '-ja.' in c.name},
                                 {'libra-ja.svg', 'libra-horizon-ja.svg'})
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
            root = ElementTree.fromstring(sky.draw(projects,days,[1]*56,'en',compact))
            labels = root.findall('.//{*}text[@class="label"]')
            self.assertEqual(len(labels),6)
            self.assertTrue(all(node.text.endswith('…') for node in labels))

    def test_project_and_star_spacing(self):
        for lang, gap in [('en',7.0), ('zh',6.3), ('ja',8.9)]:
            for count, stars in [(1, 0), (26, 4), (97, 65), (103, 1000), (1024, 100000)]:
                root = ElementTree.fromstring('<g>'+sky.totals(56, 187, count, stars, lang, 24)+'</g>')
                projects, number = root.findall('text')
                size = int(projects.get('font-size'))
                star_x = float(root.find('g').get('transform').split('(')[1].split()[0])
                self.assertGreaterEqual(star_x - 56, size * gap)
                self.assertGreaterEqual(float(number.get('x'))-star_x, .89*size)
                self.assertLess(float(number.get('x'))+.61*size*len(str(stars)), 302)
                self.assertEqual(number.text, str(stars))

    def test_named_pins(self):
        names = ['Cijian','matmul-4x4-rank-41','lora-merge-capacity',
                 'sharded-nucleus-sampling','moe-placement-regret','first-symbol-memory',
                 'kerr-shadow-geometry','jr313-lean','loopover-nrg-4x4']
        for lang in ('en', 'zh', 'ja'):
            for name in names:
                title = sky.caption(name, lang)
                self.assertEqual(sky.fit(title, 21, 174), title)

    def test_phone_cover(self):
        for names in ([], ['a'], list('abcdef')):
            projects = [dict(name=n,stars=i) for i,n in enumerate('abcdef')]
            sky.arrange(projects, [sky.OWNER+'/'+name for name in names])
            for lang, count, stars in [('zh','6 个项目','收到 15 个星标'), ('en','6 projects','15 GitHub stars'),
                                       ('ja','6 プロジェクト','スター 15 件')]:
                cover = sky.horizon(projects,lang)
                root = ElementTree.fromstring(cover)
                self.assertEqual(root.get('lang'), lang)
                self.assertEqual(root.get('viewBox'),'0 0 1000 500')
                self.assertEqual([x.text for x in root.findall('.//{*}text')], [count, '15'])
                self.assertEqual(len(root.findall('.//{*}g/{*}title')),len(names)+1)
                self.assertEqual(len(root.findall('.//{*}path[@class="marker"]')),1)
                self.assertIn(f'{count} · {stars}',cover)
                self.assertIn('data:image/webp;base64,',cover)
                self.assertEqual(len(root.findall('.//{*}g[@class="phone-totals"]/{*}text')), 2)
                self.assertIn('max-width:365px',cover)
                self.assertIn('max-width:320px',cover)
                self.assertNotIn('<script',cover)

    def test_phone_totals_fit(self):
        for lang in ('en', 'zh', 'ja'):
            for count, stars in [(1, 0), (26, 4), (128, 4096), (1000, 100000)]:
                values = sky.totals(78, 289, count, stars, lang, 38, available=350)
                root = ElementTree.fromstring('<g>'+values+'</g>')
                word, number = root.findall('text')
                self.assertTrue(word.text.startswith(str(count)))
                self.assertEqual(number.text, str(stars))
                size = float(number.get('font-size'))
                self.assertLessEqual(float(number.get('x'))+.61*size*len(str(stars)), 428.1)
                if count < 1000 and stars <= 4096:
                    self.assertGreaterEqual(size, 27 if lang == 'ja' else 31)

    def test_japanese_activity(self):
        days = [date(2026,1,1)+timedelta(days=i) for i in range(56)]
        root = ElementTree.fromstring(sky.draw([], days, [2]*12+[0]*44, 'ja'))
        self.assertEqual(root.get('lang'), 'ja')
        labels = [x.text for x in root.findall('.//{*}text')]
        self.assertIn('過去8週間のコントリビューション · 24件', labels)
        self.assertIn('最長連続記録 · 12日', labels)
        self.assertEqual(labels[-2:], ['1月1日', '2月25日'])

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
                chart = sky.draw(projects,days,[0]*56,'zh' if cn else 'en',small)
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
