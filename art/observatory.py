"""Build a public-only, self-contained activity chart and project index."""
import argparse
import base64
import gzip
import json
import random
import math
import os
import re
from datetime import date, datetime, timedelta, timezone
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

OWNER = 'Myles-Li'
RESEARCH = 'Myles-AI-Research'
MATH = 'Myles-Math-Research'
PHYSICS = 'Myles-Physics-Research'
CS = 'Myles-CS-Research'
OWNER_IDS = {OWNER: 138879978, RESEARCH: 375469250, MATH: 375486153, PHYSICS: 375486184, CS: 376101999}
AI_TOPICS = {'memory', 'training', 'inference', 'verification', 'decisions'}
ORG_TOPICS = {RESEARCH: AI_TOPICS, MATH: {'math', 'puzzles'}, PHYSICS: {'physics'}, CS: {'cs'}}
JST = timezone(timedelta(hours=9))
OUT = Path('observatory')
DOCS = Path(__file__).resolve().parents[1]/'docs'


def fetch(url, data=None):
    headers = {'User-Agent': 'Myles-Li-profile', 'Accept-Encoding': 'gzip'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers, data=data), timeout=25) as reply:
        body = reply.read()
        if reply.headers.get('Content-Encoding') == 'gzip':
            body = gzip.decompress(body)
        return body.decode()


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days, self.counts, self.tag = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('data-date') and 'data-level' in a:
            self.days[date.fromisoformat(a['data-date'])] = a['id']
        if tag == 'tool-tip':
            self.tag = a.get('for')

    def handle_data(self, data):
        m = re.match(r'(No|[0-9,]+) contributions? on ', data.strip())
        if self.tag and m:
            self.counts[self.tag] = int(m[1].replace(',', '')) if m[1] != 'No' else 0

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.tag = None


class Pins(HTMLParser):
    """Fallback for public profiles if the token cannot query GraphQL."""
    def __init__(self):
        super().__init__()
        self.names = []
        self.card = self.heading = False
        self.section = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'h2':
            self.heading = True
        if tag == 'li':
            self.card = 'pinned-item-list-item' in a.get('class', '').split()
        if self.card and tag == 'a':
            m = re.fullmatch(r'/([\w.-]+/[\w.-]+)', a.get('href', ''))
            if m:
                self.names.append(m[1])
                self.card = False

    def handle_endtag(self, tag):
        if tag == 'li':
            self.card = False
        if tag == 'h2':
            self.heading = False

    def handle_data(self, data):
        if self.heading and data.strip() in ('Pinned', 'Popular repositories'):
            self.section = data.strip()


def pinned():
    if os.getenv('GH_TOKEN'):
        query = 'query {user(login:"'+OWNER+'"){pinnedItems(first:6, types:[REPOSITORY]){nodes{... on Repository{nameWithOwner}}}}}'
        try:
            result = json.loads(fetch('https://api.github.com/graphql', json.dumps({'query': query}).encode()))
            if not result.get('errors'):
                return [r['nameWithOwner'] for r in result['data']['user']['pinnedItems']['nodes']]
        except (URLError, TimeoutError, KeyError, TypeError, ValueError):
            pass
    cards = Pins()
    cards.feed(fetch(f'https://github.com/{OWNER}'))
    if cards.section == 'Popular repositories':
        return []
    if cards.section != 'Pinned' or not 1 <= len(cards.names) <= 6:
        raise ValueError('Pinned list unavailable')
    return cards.names


# J2000 right ascension (hours), declination (degrees), label side and baseline shift.
LIBRA = [
    ('α²', 14.8480, -16.0416, 1, 6), ('β', 15.2833, -9.3828, 1, 6),
    ('γ', 15.5921, -14.7896, -1, -9), ('σ', 15.0679, -25.2819, 1, 6),
    ('θ', 15.8971, -16.7296, -1, 18), ('υ', 15.6171, -28.1351, -1, 6)]
LINKS = [(0, 1), (1, 2), (2, 3), (3, 0), (2, 4), (4, 5)]
WINDOW = 56


def coordinates(star):
    _, ra, dec, *_ = star
    x = 320 + (15.37-ra)*15*math.cos(math.radians(18.75))*12
    return round(x, 1), round(150-(dec+18.75)*12, 1)


def full_name(project):
    # Catalogs published before the transfer only stored the short name.
    return project.get('full_name') or f"{OWNER}/{project['name']}"


def project_keys():
    # Short names are also the stable project keys and atlas URL fragments.
    notes = json.loads((DOCS/'projects.json').read_text(encoding='utf8'))
    required = {name.lower() for name in notes}
    targets = {topic: owner.lower() for owner, topics in ORG_TOPICS.items() for topic in topics}
    destinations = {name.lower(): targets[note['topic']] for name, note in notes.items()
                    if note['topic'] in targets}
    if not destinations or len(required) != len(notes):
        raise ValueError('Incomplete or ambiguous project list')
    return required, destinations


def pin_keys(projects, names, *, polling=False):
    # During a transfer, profile pins and REST listings can briefly disagree.
    # A new organization pin must still trigger a refresh of an old catalog.
    personal = OWNER.lower()
    orgs = {org.lower() for org in ORG_TOPICS}
    current = {p['name'].lower(): full_name(p).lower().partition('/')[0] for p in projects}
    _, destinations = project_keys()
    ordered = {}
    for qualified in names:
        owner, _, key = qualified.lower().partition('/')
        if owner in orgs and key != '.github':
            if not polling and current.get(key) == personal and destinations.get(key) == owner:
                owner = personal
        elif owner == personal and key != personal:
            if current.get(key) in orgs:
                owner = current[key]
        else:
            continue
        ordered[f'{owner}/{key}'] = None
    return list(ordered)[:6]


def arrange(projects, names):
    # A previously pinned project may now be an ordinary star, or move slots.
    for project in projects:
        project.pop('pin', None)
        project.pop('star', None)
    by_name = {full_name(p).lower(): p for p in projects}
    coords = list(map(coordinates, LIBRA))
    assigned = [by_name[key] for key in pin_keys(projects, names) if key in by_name]
    for i, p in enumerate(assigned):
        p.update(pin=i+1, star=LIBRA[i][0], x=coords[i][0], y=coords[i][1])
    # Scatter the other repositories deterministically. Keep the constellation legible.
    for p in sorted(projects, key=lambda p: p['name']):
        if 'pin' in p:
            continue
        rng = random.Random(p['name'])
        best = -1
        for _ in range(32):
            x, y = rng.randrange(24, 617), rng.randrange(23, 278)
            dist = min((x-a)**2+(y-b)**2 for a,b in coords)
            if dist > best:
                best, point = dist, (x, y)
            if dist > 47**2:
                break
        p.update(x=point[0], y=point[1])
        coords.append(point)


def pin_order(projects, *, qualified=False):
    # The catalog itself is sorted by push date, not by the profile's order.
    pins = (p for p in projects if 'pin' in p)
    return [full_name(p) if qualified else p['name'] for p in sorted(pins, key=lambda p: p['pin'])]


def published_catalog():
    """Read the last public snapshot from the branch, including its translations."""
    url = f'https://api.github.com/repos/{OWNER}/{OWNER}/contents/catalog.json?ref=orbits'
    blob = json.loads(fetch(url))
    return json.loads(base64.b64decode(blob['content']))


def pins_unchanged(names, projects=None):
    try:
        previous = published_catalog()
        # Transfers, replacements and field edits can leave the count unchanged.
        # Push dates and stars wait until :57.
        if projects is not None:
            def membership(rows):
                return sorted((full_name(p).lower(), p.get('topic')) for p in rows)
            if membership(previous) != membership(projects):
                return False
        ordered = pin_order(previous, qualified=True)
        return pin_keys(previous, names, polling=True) == [n.lower() for n in ordered]
    except (URLError, TimeoutError, AttributeError, KeyError, TypeError, ValueError):
        # A first run, unavailable index or a new format needs a full refresh.
        return False


def refreshed_this_hour(now=None):
    """Whether a successful run already covers this :57-to-:57 UTC window.

    A full check can leave the orbits tree and its commit time unchanged.
    Every first successful run in a window must therefore refresh, even if
    GitHub skipped the :57 schedule. Later runs can use its success as proof.
    Use creation time so a late completion cannot cover the next window.
    """
    now = datetime.now(timezone.utc) if now is None else now.astimezone(timezone.utc)
    start = now.replace(minute=57, second=0, microsecond=0)
    if now < start:
        start -= timedelta(hours=1)
    url = (f'https://api.github.com/repos/{OWNER}/{OWNER}/actions/workflows/'
           'observatory.yml/runs?branch=main&status=success&per_page=1')
    try:
        runs = json.loads(fetch(url))['workflow_runs']
        if not runs:
            return False
        last = runs[0]
        created = datetime.fromisoformat(last['created_at'].replace('Z', '+00:00'))
        return last['conclusion'] == 'success' and start <= created <= now
    except (URLError, TimeoutError, AttributeError, KeyError, TypeError, ValueError):
        print('Could not confirm the last successful check. Refreshing the full snapshot.')
        return False


def repositories(owner):
    endpoint = f'users/{owner}/repos?type=owner' if owner == OWNER else f'orgs/{owner}/repos?type=public'
    profile = OWNER.lower() if owner == OWNER else '.github'
    for page in range(1, 101):
        batch = json.loads(fetch(f'https://api.github.com/{endpoint}&per_page=100&page={page}'))
        if not isinstance(batch, list):
            raise ValueError(f'Invalid repository listing for {owner}')
        for r in batch:
            if r['owner']['login'].lower() != owner.lower() or r['owner']['id'] != OWNER_IDS[owner]:
                raise ValueError(f'Unexpected repository owner for {owner}')
            if r['private'] or r.get('visibility', 'public') != 'public' or r['fork']:
                continue
            if not r['pushed_at'] or r['name'].lower() == profile or r.get('disabled'):
                continue
            if not re.fullmatch('[A-Za-z0-9._-]+', r['name']) or r['name'] in ('.', '..'):
                raise ValueError('Invalid public repository name')
            yield r
        if len(batch) < 100:
            return
    raise ValueError(f'Incomplete repository listing for {owner}')


def personal_field(topics):
    """Use one explicit field- topic from the public repository listing."""
    if not isinstance(topics, list) or len(topics) > 20 or not all(isinstance(t, str) for t in topics):
        return None
    fields = [t for t in topics if t.strip().lower().startswith('field-')]
    if len(fields) != 1 or len(fields[0]) > 50:
        return None
    if re.fullmatch(r'field-[a-z][a-z0-9]*(?:-[a-z0-9]+)*', fields[0]):
        return fields[0]
    return None


def public_projects():
    # The manifest is a completeness check, not a limit on new repositories.
    required, _ = project_keys()
    projects, ids = {}, {}
    for owner in (OWNER, *ORG_TOPICS):
        for r in repositories(owner):
            key = r['name'].lower()
            if key in ids and ids[key] != r['id']:
                raise ValueError(f'Different repositories share the atlas key {key}')
            ids[key] = r['id']
            # If both listings include a transfer, prefer the new owner.
            projects[key] = dict(name=r['name'], full_name=f"{owner}/{r['name']}",
                                 language=r['language'] or 'Other', stars=r['stargazers_count'],
                                 pushed=r['pushed_at'], description=r['description'] or '')
            if owner == OWNER and key not in required:
                field = personal_field(r.get('topics'))
                if field:
                    projects[key]['topic'] = field
    missing = required - projects.keys()
    if missing:
        raise ValueError('Keeping the previous snapshot. Missing public projects: ' + ', '.join(sorted(missing)))
    return sorted(projects.values(), key=lambda p: p['pushed'], reverse=True)


def profile_blocks(text):
    """Only accept complete, disjoint pairs, including the original unnamed block."""
    pattern = r'^<!-- projects:auto(?::([a-z][a-z0-9-]*))?:(start|end) -->$'
    markers = list(re.finditer(pattern, text, re.MULTILINE))
    if len(markers) % 2 or len(markers) != len(re.findall(r'<!--\s*projects:auto:', text)):
        return []
    seen, blocks = set(), []
    for start, end in zip(markers[::2], markers[1::2]):
        key = start[1]
        if start[2] != 'start' or end[2] != 'end' or key != end[1] or key in seen:
            return []
        seen.add(key)
        blocks.append(text[start.end():end.start()])
    return blocks if None in seen else []


def valid_title(title, lang):
    """A directory can temporarily show an English fallback on its Chinese page."""
    return (isinstance(title, str) and 0 < len(title) <= 220 and title.isprintable()
            and not any(c in title for c in '<>')
            and re.search(r'[\u3400-\u9fff]' if lang == 'zh' else r'[A-Za-z]', title) is not None)


def profile_files(owner, lang='en'):
    """Read titles and verified file links from a generated public directory."""
    filename = 'README.zh.md' if lang == 'zh' else 'README.md'
    url = f'https://raw.githubusercontent.com/{owner}/.github/main/profile/{filename}'
    limit = 512 * 1024
    with urlopen(Request(url, headers={'User-Agent': 'Myles-Li-profile'}), timeout=10) as reply:
        if reply.status != 200 or reply.url != url:
            return {}
        body = reply.read(limit+1)
    if len(body) > limit:
        return {}
    text = body.decode('utf-8-sig').replace('\r\n', '\n')
    blocks = profile_blocks(text)

    # Only accept a plain heading followed by the same organization's project
    # button. Some buttons have a second, narrower icon for phone screens.
    anchor = rf'<a href="https://github\.com/{re.escape(owner)}/([\w.-]+)'
    button = r'">(?:<img [^<>\r\n]+>|<picture>(?:<source [^<>\r\n]+>)*<img [^<>\r\n]+></picture>)</a>'
    cards = re.compile(r'^([^<>\r\n]{1,220})<br>\n' + anchor +
                       r'(?:/blob/main/README\.zh\.md)?' + button, re.MULTILINE)
    candidates = {}
    body = '\n'.join(blocks)
    for label, name in cards.findall(body):
        title = unescape(label.split('&ensp;·&ensp;')[-1]).strip()
        if valid_title(title, lang):
            candidates.setdefault((name, lang), set()).add(title)
    if lang == 'zh':
        return {key: next(iter(values)) for key, values in candidates.items() if len(values) == 1}
    # Only the English directory supplies file paths. The atlas re-encodes each
    # segment, so reject ambiguous and noncanonical encodings.
    links = re.compile(anchor + r'/blob/main/([^"\r\n]+)' + button)
    for name, target in links.findall(body):
        path = unquote(target)
        if (not re.fullmatch(r'[\w./ +()-]+', path) or quote(path, safe='/') != target
                or any(part in ('', '.', '..') for part in path.split('/'))):
            continue
        kind = path.rpartition('.')[2].lower()
        if kind in ('pdf', 'lean') and '.' in path:
            candidates.setdefault((name, kind), set()).add(path)
    return {key: next(iter(paths)) for key, paths in candidates.items() if len(paths) == 1}


def restore_missing_titles(missing):
    """Carry over only labels, never old memberships, attachments or pin data."""
    if not missing:
        return
    try:
        previous = published_catalog()
        for row in previous:
            if not isinstance(row, dict) or not isinstance(row.get('full_name'), str):
                continue
            project = missing.get(row['full_name'])
            if project is None or row.get('name') != project['name']:
                continue
            for lang in ('en', 'zh'):
                if not valid_title(project.get(lang), lang) and valid_title(row.get(lang), lang):
                    project[lang] = row[lang]
    except Exception as error:
        print(f'Could not recover previous project titles ({type(error).__name__}).')


def add_profile_files(projects):
    known, _ = project_keys()
    pending = {}
    for project in projects:
        owner, _, name = full_name(project).partition('/')
        if owner in ORG_TOPICS and name == project['name'] and name.lower() not in known:
            pending.setdefault(owner, {})[name] = project
    for owner, targets in pending.items():
        for lang in ('en', 'zh'):
            try:
                metadata = profile_files(owner, lang)
            except Exception as error:
                # A missing translation must not hide a project or its verified files.
                print(f'Skipping optional {lang} metadata for {owner} ({type(error).__name__}).')
                continue
            for (name, kind), value in metadata.items():
                if name in targets:
                    targets[name][kind] = value
    restore_missing_titles({full_name(p): p for targets in pending.values() for p in targets.values()
                            if not all(valid_title(p.get(lang), lang) for lang in ('en', 'zh'))})


def snapshot(names, projects):
    arrange(projects, names)
    print('Public pins in display order:', ', '.join(pin_order(projects)) or '(none)')
    cal = Calendar()
    cal.feed(fetch(f'https://github.com/users/{OWNER}/contributions'))
    end = max(cal.days)
    days = [end-timedelta(days=i) for i in reversed(range(WINDOW))]
    counts = [cal.counts[cal.days[d]] for d in days]
    if not projects or abs((datetime.now(JST).date()-end).days) > 2:
        raise ValueError('Incomplete public data. Keeping the previous snapshot.')
    add_profile_files(projects)
    return projects, days, counts


def stats(counts):
    best = run = 0
    for n in counts:
        run = run+1 if n else 0
        best = max(best, run)
    return best


def definitions(cover, zh=False):
    def face(name, file, style='normal', weight='400'):
        data = base64.b64encode((DOCS/file).read_bytes()).decode('ascii')
        return (f'@font-face{{font-family:{name};font-style:{style};font-weight:{weight};'
                f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')

    # Keep the phone illustration to one typeface. The wide map retains its wordmark.
    css = face('SourceSerif','SourceSerif4.woff2')
    licenses = ['OFL-SourceSerif4.txt']
    if zh:
        css += face('LibraCaption','LibraCaption.woff2')
        licenses.append('OFL-LibraCaption.txt')
    if not cover:
        css += face('SourceSerif','SourceSerif4-Italic.woff2','italic')
        css += face('Manrope','Manrope-latin.woff2',weight='300 600')
        licenses.append('OFL-Manrope.txt')
    license_text = escape('\n'.join((DOCS/name).read_text(encoding='utf8') for name in licenses))
    return f'<metadata>{license_text}</metadata>\n' + """<defs>
<radialGradient id="glow"><stop stop-color="white"/><stop offset=".07" stop-color="white" stop-opacity=".97"/>
<stop offset=".17" stop-color="#b4dbff" stop-opacity=".56"/><stop offset=".42" stop-color="#6797ff" stop-opacity=".18"/>
<stop offset="1" stop-color="#3b85fc" stop-opacity="0"/></radialGradient>
<radialGradient id="ember"><stop stop-color="white"/><stop offset=".1" stop-color="#fff8ee"/>
<stop offset=".26" stop-color="#ffb887" stop-opacity=".49"/><stop offset="1" stop-color="#ef7f54" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x2="0" y2="1"><stop stop-color="#c7eaff"/><stop offset="1" stop-color="#5694fe" stop-opacity=".05"/></linearGradient>
<linearGradient id="link" gradientUnits="userSpaceOnUse" x1="238" y1="30" x2="400" y2="196">
<stop stop-color="#9ecaff"/><stop offset=".52" stop-color="#d5e8ff"/><stop offset="1" stop-color="#ffd0a8"/>
</linearGradient>
<path id="flare" d="M0 -23 Q1 -2 3 -1 L32 0 L3 1 Q1 2 0 23 Q-1 2 -3 1 L-32 0 L-3 -1 Q-1 -2 0 -23Z" fill="#f2fbff"/>
</defs>
<style>
""" + css + """
text{font-family:SourceSerif,Georgia,'Songti SC',STSong,'Noto Serif CJK SC',SimSun,serif;fill:#edf1f7;font-weight:400}
.meta{fill:#bdc9d9}.ice{fill:#bcd5f0}.gold{fill:#ffcfaa}
.title{font-family:'Segoe UI Light','Helvetica Neue',Manrope,'PingFang SC','Microsoft YaHei Light',sans-serif;font-weight:300;fill:#f7faff}
.number{font-variant-numeric:lining-nums}
.label,.note{font-style:italic;font-synthesis:none}
.label{paint-order:stroke;stroke:#050814;stroke-opacity:.66;stroke-width:3px;stroke-linejoin:round}
.leader{fill:none;stroke:#cbe2fb;stroke-opacity:.45;stroke-width:.9}
svg[lang="zh"] text:not(.title){font-family:SourceSerif,LibraCaption,'Songti SC','Noto Serif CJK SC',serif;font-style:normal;letter-spacing:.35px;font-variant-numeric:lining-nums}
.marker{fill:none;stroke:#ffcfaa;stroke-width:1.6;stroke-linejoin:round}
</style>"""


def label(x,y,value,size=18,kind='',anchor='start',space=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'class="{kind}" letter-spacing="{space}">{escape(str(value))}</text>')


def caption(name, lang='en'):
    # Optional display titles. Placement and links always come from the current pins.
    titles = {
        'kerr-shadow-geometry': ('Kerr shadow', 'Kerr 黑洞阴影', 'カー時空の影'),
        'jr313-lean': ('JR 3.13', 'JR 猜想 3.13', 'JR 予想 3.13'),
        'loopover-nrg-4x4': ('Loopover NRG', 'Loopover NRG', 'Loopover NRG'),
        'Cijian': ('Cijian', '词间', 'Cijian'),
        'matmul-4x4-rank-41': ('4×4 matrices', '4×4 矩阵乘法', '4×4 行列積'),
        'lora-merge-capacity': ('LoRA merging', 'LoRA 合并', 'LoRA の統合'),
        'sharded-nucleus-sampling': ('Top-p sampling', 'Top-p 采样', 'Top-p 法'),
        'moe-placement-regret': ('MoE placement', 'MoE 部署', 'MoE の配置'),
        'first-symbol-memory': ('First symbol', '首符号记忆', '先頭記号の記憶'),
    }
    if name in titles:
        return titles[name][('en', 'zh', 'ja').index(lang)]
    words = name.replace('-', ' ').replace('_', ' ').split()
    title = ' '.join(words)
    while len(title)>16 and len(words)>1:
        words.pop()
        title = ' '.join(words)
    return title[:15]+'…' if len(title)>16 else title or name[:16]


def fit(text, size, room):
    """Leave room for future pins and for the counts in the language key."""
    def advance(c):
        if ord(c) > 255 or c in 'WM':
            return 1
        if c in ' ijlrtf.':
            return .35
        if c in 'mw' or c.isupper():
            return .8
        return .57
    width = sum(map(advance,text))
    if width*size <= room:
        return text
    while text and (width+1)*size > room:
        width -= advance(text[-1])
        text = text[:-1]
    return text.rstrip()+'…'


WIDE_OFFSET = 303


def scene(projects, lang, compact):
    sky = DOCS/'sky.webp'
    data = base64.b64encode(sky.read_bytes()).decode('ascii')
    offset = 360 if compact else WIDE_OFFSET
    out = [f'<image x="{-offset}" width="1000" height="480" xlink:href="data:image/webp;base64,{data}"/>']
    xy = list(map(coordinates, LIBRA))
    if not compact:
        xy = [(round(320+(x-320)*1.14, 1), y) for x,y in xy]
    lines = ''.join(f'M{xy[a][0]} {xy[a][1]}L{xy[b][0]} {xy[b][1]}' for a,b in LINKS)
    out.append(f'<path d="{lines}" fill="none" stroke="url(#link)" stroke-width="1" opacity=".68"/>')
    baselines = (120, 40, 69, 232, 167, 260)
    for p in projects:
        if 'pin' not in p:
            # Keep the smaller stars, but dim any falling directly behind a label.
            x, y = p['x'], p['y']
            dim = any(abs(y-line+6) < 18 and (x < 201 if LIBRA[i][3] < 0 else x > 420)
                      for i, line in enumerate(baselines))
            out.append(f"""<g transform="translate({x} {y})" opacity="{.09 if dim else .84}"><circle r="7" fill="url(#glow)"/><circle r="1.3" fill="#e3f6ff"/></g>""")
    pins = {p['pin']:p for p in projects if 'pin' in p}
    # Keep labels outside the constellation on two fixed rails. The same slot
    # gets the same amount of space as its pinned repository changes.
    for i, (x, y) in enumerate(xy):
        p = pins.get(i+1)
        if not p:
            out.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#9caec4"/>')
            continue
        side = LIBRA[i][3]
        glow = 'ember' if i in (0, 3) else 'glow'
        scale = [1.22, 1.28, .82, .97, .69, .84][i]
        out.append(f"""<g transform="translate({x} {y}) scale({scale})">
<title>{escape(p['name'])}</title>
<circle r="38" fill="url(#{glow})" opacity=".76"/>
<circle r="15" fill="url(#{glow})"/>
<use xlink:href="#flare" transform="rotate(-8) scale(.78 .68)" opacity=".84"/>
<circle r="2.5" fill="#fff"/></g>""")
        tx, ty = (182 if side < 0 else 449), baselines[i]
        if not compact:
            tx += side * 20
        anchor = 'end' if side < 0 else 'start'
        mid = tx - side*11
        out.append(f'<path class="leader" d="M{mid} {ty-6}h{-side*13}L{x} {y}"/>')
        size = 22 if compact else 21
        text = caption(p['name'], lang)
        if compact:
            text = {'MoE placement':'MoE experts','Top-p sampling':'Top-p'}.get(text, text)
        out.append(label(tx, ty, fit(text, size, 165 if compact else 174), size, 'label', anchor, .08))
    return '\n'.join(out)


def svg(w,h,title,cover=False,lang='en'):
    style = ''
    if lang == 'ja':
        style = ("<style>text:not(.title){font-family:SourceSerif,'Hiragino Mincho ProN',"
                 "'Yu Mincho','Noto Serif JP','Noto Serif CJK JP',serif;"
                 "font-style:normal;font-variant-numeric:lining-nums}</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'lang="{lang}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'<title>{escape(title)}</title>\n{definitions(cover, lang == "zh")}{style}\n'
            f'<rect width="{w}" height="{h}" fill="#02040a"/>')


def horizon(projects, lang='en'):
    """Small-screen cover. Details and the eight-week timeline live in the atlas."""
    stars = sum(p['stars'] for p in projects)
    count = len(projects)
    projects_label, stars_label, _ = totals_text(count, stars, lang)
    caption = f'{projects_label} · {stars_label}'
    sky = base64.b64encode((Path(__file__).with_name('horizon.webp')).read_bytes()).decode('ascii')
    # A single path keeps the lettering independent of the mobile client's fonts.
    title = """<path aria-label="LIBRA" transform="translate(78 164)"
 fill="none" stroke="#f5f8ff" stroke-width="3.6" stroke-linejoin="round" d="
 M0 0V65H35 M67 0V65
 M110 65V0H129C153 0 153 30 129 30H110
 M129 30C158 30 157 65 130 65H110
 M190 65V0H210C235 0 235 34 209 34H190 M205 34Q213 34 219 45L232 65
 M264 65L289 0L314 65 M271 46H307"/>"""
    out = [svg(1000,500,'Libra · '+caption,cover=True,lang=lang),
           f'<image width="1000" height="500" xlink:href="data:image/webp;base64,{sky}"/>',
           title,
           '<path transform="translate(422 176)" d="M-12 12L12 -12M-10 -12H12V10" '
           'fill="none" stroke="#ffcfaa" stroke-width="3"/>',
           # Enlarge the existing two values on narrow screens without
           # duplicating the star count or the accessible label.
           '<style>.phone-totals{transform-origin:78px 289px}'
           '@media(max-width:365px){.phone-totals{transform:translateY(7px) scale(1.21)}}'
           '@media(max-width:320px){.phone-totals{transform:translateY(7px) scale(1.30)}}'
           '</style><g class="phone-totals">',
           totals(78, 289, count, stars, lang, 38, available=350), '</g>']
    # Project the same six J2000 positions as the wide view, above the limb.
    xy = [(round(705+(x-320)*1.19,1),round(184+(y-150)*1.19,1))
          for x,y in map(coordinates, LIBRA)]
    links = ''.join(f'M{xy[a][0]} {xy[a][1]}L{xy[b][0]} {xy[b][1]}' for a,b in LINKS)
    out.append(f'<path d="{links}" fill="none" stroke="#c9e0ff" stroke-width="1.8" opacity=".62"/>')
    pins = {p['pin']:p for p in projects if 'pin' in p}
    for p in projects:
        if 'pin' not in p:
            x,y = 705+(p['x']-320)*.9, 184+(p['y']-150)*1.02
            out.append(f'<g transform="translate({x:.1f} {y:.1f})"><circle r="9" fill="url(#glow)"/><circle r="1.6" fill="#dbeeff"/></g>')
    for i,(x,y) in enumerate(xy):
        pin = pins.get(i+1)
        if not pin:
            out.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#9caec4"/>')
            continue
        power = (1.47,1.61,1.06,1.28,.91,1.13)[i]
        glow = 'ember' if i in (0,3) else 'glow'
        tag = f"""<title>{escape(pin['name'])}</title>""" if pin else ''
        out.append(f"""<g transform="translate({x} {y}) scale({power})">{tag}
<circle r="40" fill="url(#{glow})" opacity=".64"/>
<circle r="17" fill="url(#{glow})"/>
<use xlink:href="#flare" transform="rotate(-9) scale(1.1 .85)" opacity=".77"/>
<circle r="3" fill="#fff"/></g>""")
    return '\n'.join(out+['</svg>'])+'\n'


def totals_text(count, stars, lang):
    # Label, accessible star count and space to the star centre in em.
    if lang == 'ja':
        return f'{count} プロジェクト', f'スター {stars} 件', 8.93
    if lang == 'zh':
        return f'{count} 个项目', f'收到 {stars} 个星标', 6.36
    return (f'{count} {"project" if count == 1 else "projects"}',
            f'{stars} GitHub {"star" if stars == 1 else "stars"}', 7.08)


def totals(x, y, count, stars, lang, size, *, available=245):
    # A five-point GitHub star, distinct from the diffraction spikes on the map.
    name, text, dx = totals_text(count, stars, lang)
    dx += max(0, len(str(count))-2)*.61
    # Leave a gutter before the left-hand labels even with larger totals.
    size = min(size, int(available / (dx + .91 + .61*len(str(stars)))))
    sx = round(x + dx*size, 1)
    return (label(x, y, name, size, 'ice number') +
            f'<g transform="translate({sx} {y-size*.365:.1f}) scale({size/24:.3f})">'
            f'<title>{text}</title><path class="marker" d="M0-11 3-3.8 10.6-3.3 4.6 1.8 6.5 9 0 5.1 -6.5 9 -4.6 1.8 -10.6-3.3 -3-3.8Z"/></g>' +
            label(round(sx+size*.91,1), y, stars, size, 'gold number'))


def draw(projects, days, counts, lang='en', compact=False):
    width, height = (640, 563) if compact else (1000, 480)
    def t(en, cn, ja):
        return {'en':en, 'zh':cn, 'ja':ja}[lang]
    title = t('Libra · pinned projects and daily contributions', '天秤座 · 置顶项目与每日贡献',
              '天秤座 · ピン留めしたプロジェクトと日別のコントリビューション')
    s = [svg(width, height, title, lang=lang)]
    offset = 0 if compact else WIDE_OFFSET
    s += [f'<g transform="translate({offset} 0)">', scene(projects, lang, compact), '</g>']
    stars = sum(p['stars'] for p in projects)
    edge = 35 if compact else 56
    end = width - edge
    if compact:
        s += [label(edge, 367, 'LIBRA', 45, 'title', space=8),
              totals(350, 364, len(projects), stars, lang, 24)]
    else:
        s += [label(edge-3, 137, 'LIBRA', 63, 'title', space=13),
              '<path transform="translate(277 102)" d="M-7 7L7 -7M-5 -7H7V5" '
              'fill="none" stroke="#ffcfaa" stroke-width="1.65"/>',
              totals(edge, 187, len(projects), stars, lang, 24)]

    # Keep one ray per active day. Preserve the linear scale even on quiet days.
    total = sum(counts)
    noun = 'contribution' if total == 1 else 'contributions'
    row = height - 119
    s.append(label(edge,row,t(f'{total} {noun} in 8 weeks',f'近 8 周贡献 {total} 次',
                              f'過去8週間のコントリビューション · {total}件'),21,'ice'))
    run = stats(counts)
    unit = 'day' if run == 1 else 'days'
    s.append(label(end,row,t(f'Best streak · {run} {unit}',f'最长连续 {run} 天',
                             f'最長連続記録 · {run}日'),20,'note meta','end'))
    baseline = height - 46
    span = (end - edge) / (len(counts)-1)
    peak = max(counts)
    peaks = [i for i, n in enumerate(counts) if n and n == peak]
    marks = set(peaks[:1] + peaks[-1:])
    s.append(f'<path d="M{edge} {baseline}H{end}" stroke="#384a63"/>')
    for i, n in enumerate(counts):
        x = round(edge+span*i, 1)
        y = round(baseline - 47*n/peak, 1) if n else baseline
        s.append(f'<g class="day" transform="translate({x} {y})"><title>{days[i]} · {n}</title>')
        if n:
            s.append(f'<rect x="-1.25" width="2.5" height="{baseline-y:.1f}" fill="url(#beam)"/>')
            if i in marks:
                s.append('<circle r="9" fill="url(#ember)"/><use xlink:href="#flare" transform="scale(.32)"/>')
            else:
                s.append('<circle r="1.65" fill="#cbe2ff"/>')
        elif i % 7 == 0:
            s.append('<circle r="1.6" fill="#8291aa"/>')
        s.append('</g>')
    for i in (0, len(days)-1):
        stamp = days[i]
        name = t(stamp.strftime('%d %b'), f'{stamp.month} 月 {stamp.day} 日', f'{stamp.month}月{stamp.day}日')
        s.append(label(edge if i == 0 else end, height-15, name, 18, 'meta',
                       'start' if i == 0 else 'end'))
    return '\n'.join(s+['</svg>'])+'\n'


def index(projects, days, counts, zh):
    def t(en,cn):
        return cn if zh else en
    lang = '?lang=zh' if zh else ''
    other = '[English](README.md)' if zh else '[中文](README.zh.md)'
    ill = 'libra-zh.svg' if zh else 'libra.svg'
    link = f'https://myles-li.github.io/Myles-Li/atlas.html{lang}'
    profile = '/.github/blob/main/profile/README.zh.md' if zh else ''
    nav = [other, '['+t('Explore Libra','探索天秤座')+f']({link})',
           '['+t('Browse by field','按领域浏览')+f']({link}#fields)']
    for org, title in [(RESEARCH, t('AI research','AI 研究')),
                       (CS, t('Computer science','计算机科学')),
                       (MATH, t('Mathematics & puzzles','数学与组合谜题')),
                       (PHYSICS, t('Physics','理论物理'))]:
        nav.append(f'[{title}](https://github.com/{org}{profile})')
    lines = ['# Myles · '+t('Project atlas','项目星图'),'',' · '.join(nav),'',
             f'[![{sum(counts)} · {days[0]} – {days[-1]}]({ill})]({link})','',
             t('The brightest stars in Libra show my pinned projects in GitHub order. Each ray shows a day with contributions in the last eight weeks. Taller rays mean more contributions. Gold marks the first and last days to reach the peak.',
               '天秤座的亮星按 GitHub 置顶顺序分配。下方每条光线代表近八周内有贡献的一天，越高代表贡献越多。金色标出贡献数达到峰值的首日和末日。'),'',
             t('Stars and languages cover public projects on my personal account and in my research organizations. Forks and profile repositories are excluded. Contributions come from my public GitHub calendar. Projects are sorted by latest push, in UTC+9.',
               '星标和主要语言统计涵盖个人账号与各研究组织的公开项目，排除 fork 和主页仓库。贡献数据取自 GitHub 公开日历。项目按最近推送时间排列，时区为 UTC+9。'),'',
             t('| Project | Pin | Stars | Primary language | Last push |','| 项目 | 置顶星位 | 星标 | 主要语言 | 最近推送 |'),
             '| --- | --- | ---: | --- | --- |']
    totals = {}
    for p in projects:
        lang = p['language']
        totals[lang] = totals.get(lang, 0)+1
    lines[-2:-2] = [t('Projects by primary language','按主要语言统计项目数')+'  ·  '+'  ·  '.join(f'{lang} {n}' for lang,n in sorted(totals.items(),key=lambda kv:-kv[1])),'']
    for p in projects:
        name = p['name']
        stamp = datetime.fromisoformat(p['pushed']).astimezone(JST)
        lines.append(f"| [{name}](https://github.com/{full_name(p)}) | {p.get('star','')} | {p['stars']} | {p['language']} | {stamp:%Y-%m-%d %H:%M} |")
    return '\n'.join(lines)+'\n'


def main(if_pins_changed=False, ensure_hourly=False):
    # Read pins before the listings in case a newly created project is pinned.
    # Reuse the validated pages for a redraw instead of querying each owner twice.
    names = pinned()
    projects = public_projects()
    if if_pins_changed and pins_unchanged(names, projects):
        if not ensure_hourly or refreshed_this_hour():
            print('Public projects and pin order are unchanged. Skipping the redraw.')
            return
        print('No confirmed refresh since the latest :57 UTC. Checking all projects.')
    projects,days,counts = snapshot(names, projects)
    OUT.mkdir(exist_ok=True)
    def save(name,content):
        (OUT/name).write_text(content,encoding='utf8')
    for lang in ('en', 'zh', 'ja'):
        suffix = '' if lang == 'en' else '-'+lang
        save('libra'+suffix+'.svg',draw(projects,days,counts,lang))
        save('libra-horizon'+suffix+'.svg',horizon(projects,lang))
        # The old compact embeds and the branch directory only exist in English and Chinese.
        if lang in ('en', 'zh'):
            save('libra-mobile'+suffix+'.svg',draw(projects,days,counts,lang,True))
            save('README.zh.md' if lang == 'zh' else 'README.md',index(projects,days,counts,lang == 'zh'))
    save('calendar.json',json.dumps(dict(zip(map(str,days),counts)))+'\n')
    save('catalog.json',json.dumps(projects,ensure_ascii=False,indent=2)+'\n')
    print(len(projects),'projects,',sum(counts),'contributions, through',days[-1])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--if-pins-changed', action='store_true',
                        help='Skip rendering when the public projects and pin order still match GitHub.')
    parser.add_argument('--ensure-hourly', action='store_true',
                        help='Also refresh if the current UTC hour starting at :57 was missed.')
    main(**vars(parser.parse_args()))
