"""Build a public-only, self-contained activity chart and project index."""
import base64
import json
import random
import math
import os
import re
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

OWNER = 'Myles-Li'
JST = timezone(timedelta(hours=9))
OUT = Path('observatory')


def fetch(url, data=None):
    headers = {'User-Agent': 'Myles-Li-profile'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers, data=data), timeout=25) as reply:
        return reply.read().decode()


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


def arrange(projects, names):
    by_name = {f"{OWNER}/{p['name']}".lower(): p for p in projects}
    coords = list(map(coordinates, LIBRA))
    assigned = [by_name[n.lower()] for n in names if n.lower() in by_name][:6]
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


def snapshot():
    projects = []
    for page in range(1, 101):
        batch = json.loads(fetch(f'https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}'))
        for r in batch:
            if (r['private'] or r['fork'] or r['name'].lower() == OWNER.lower()
                    or r['owner']['login'] != OWNER or not r['pushed_at']):
                continue
            assert re.fullmatch('[A-Za-z0-9._-]+', r['name'])
            projects.append(dict(name=r['name'], language=r['language'] or 'Other',
                                 stars=r['stargazers_count'], pushed=r['pushed_at'],
                                 description=r['description'] or ''))
        if len(batch) < 100:
            break
    projects.sort(key=lambda x: x['pushed'], reverse=True)
    arrange(projects, pinned())
    cal = Calendar()
    cal.feed(fetch(f'https://github.com/users/{OWNER}/contributions'))
    end = max(cal.days)
    days = [end-timedelta(days=i) for i in reversed(range(WINDOW))]
    counts = [cal.counts[cal.days[d]] for d in days]
    if not projects or abs((datetime.now(JST).date()-end).days) > 2:
        raise ValueError('Incomplete public data. Keeping the previous snapshot.')
    return projects, days, counts


def stats(counts):
    best = run = 0
    for n in counts:
        run = run+1 if n else 0
        best = max(best, run)
    return best


def definitions():
    return """<defs>
<linearGradient id="fade" x2="0" y2="1"><stop stop-color="#02040a"/><stop offset="1" stop-color="#02040a" stop-opacity="0"/></linearGradient>
<radialGradient id="glow"><stop stop-color="white"/><stop offset=".07" stop-color="white" stop-opacity=".97"/>
<stop offset=".17" stop-color="#b4dbff" stop-opacity=".56"/><stop offset=".42" stop-color="#6797ff" stop-opacity=".18"/>
<stop offset="1" stop-color="#3b85fc" stop-opacity="0"/></radialGradient>
<radialGradient id="ember"><stop stop-color="white"/><stop offset=".1" stop-color="#fff8ee"/>
<stop offset=".26" stop-color="#ffb887" stop-opacity=".49"/><stop offset="1" stop-color="#ef7f54" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x2="0" y2="1"><stop stop-color="#c7eaff"/><stop offset="1" stop-color="#5694fe" stop-opacity=".05"/></linearGradient>
<path id="flare" d="M0 -23 Q1 -2 3 -1 L32 0 L3 1 Q1 2 0 23 Q-1 2 -3 1 L-32 0 L-3 -1 Q-1 -2 0 -23Z" fill="#f2fbff"/>
</defs>
<style>
text{font-family:'Segoe UI',-apple-system,Arial,'Microsoft YaHei','PingFang SC',sans-serif;fill:#f7faff}
.meta{fill:#b4c8df}.ice{fill:#bfe3ff}.gold{fill:#ffcca0}
.large{font-weight:550}.serif{font-family:Georgia,'Times New Roman','Songti SC',serif}
.label{paint-order:stroke;stroke:#030613;stroke-opacity:.72;stroke-width:4px;stroke-linejoin:round}
</style>"""


def label(x,y,value,size=18,kind='',anchor='start',space=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'class="{kind}" letter-spacing="{space}">{escape(str(value))}</text>')


def caption(name, zh=False):
    # Optional display titles. Placement and links always come from the current pins.
    titles = {
        'Cijian': ('Cijian', '词间'),
        'matmul-4x4-rank-41': ('4×4 rank', '4×4 矩阵'),
        'lora-merge-capacity': ('LoRA merge', 'LoRA 合并'),
        'sharded-nucleus-sampling': ('Top-p sampling', '分片采样'),
        'moe-placement-regret': ('MoE experts', 'MoE 分配'),
        'first-symbol-memory': ('First symbol', '首符号记忆'),
    }
    if name in titles:
        return titles[name][int(zh)]
    words = name.replace('-', ' ').replace('_', ' ').split()
    title = ' '.join(words)
    while len(title)>12 and len(words)>1:
        words.pop()
        title = ' '.join(words)
    return title[:10]+'…' if len(title)>12 else title or name[:12]


def scene(projects, zh, compact):
    sky = Path(__file__).resolve().parents[1]/'docs/sky.webp'
    data = base64.b64encode(sky.read_bytes()).decode('ascii')
    out = [f'<image x="-360" width="1000" height="300" xlink:href="data:image/webp;base64,{data}"/>']
    out.append('<rect x="-360" width="1000" height="56" fill="url(#fade)"/>')
    xy = list(map(coordinates, LIBRA))
    lines = ''.join(f'M{xy[a][0]} {xy[a][1]}L{xy[b][0]} {xy[b][1]}' for a,b in LINKS)
    out.append(f'<path d="{lines}" fill="none" stroke="#b7daff" stroke-width="1.3" opacity=".85"/>')
    for p in projects:
        if 'pin' not in p:
            out.append(f"""<g transform="translate({p['x']} {p['y']})"><circle r="8" fill="url(#glow)"/><circle r="1.6" fill="#e3f6ff"/></g>""")
    pins = {p['pin']:p for p in projects if 'pin' in p}
    for i,(x,y) in enumerate(xy):
        p = pins.get(i+1)
        side = LIBRA[i][3]
        glow = 'ember' if i in (0,3) else 'glow'
        scale = [1.18,1.36,.86,1.04,.78,.9][i] if p else .46
        out.append(f"""<g transform="translate({x} {y}) scale({scale})">
<circle r="34" fill="url(#{glow})"/><use xlink:href="#flare"/>
<circle r="3.2" fill="#fff"/></g>""")
        if p:
            # The chart only needs one label per pin. The full record is in the atlas.
            short = caption(p['name'], zh)
            if compact and short=='Top-p sampling':
                short = 'Top-p'
            # Leave room for future wider names when a repository moves across the sky.
            size = 34 if compact else 29
            available = (x if side<0 else 640-x)-50
            def advance(text):
                return size*sum(1 if ord(c)>255 or c in 'WM' else
                                .31 if c in ' jilrtf.' else .57 for c in text)
            if advance(short)>available:
                if ' ' in short and advance(short.split()[0])<available:
                    short = short.split()[0]
                else:
                    while len(short)>1 and advance(short+'…')>available:
                        short = short[:-1]
                    short = short+'…'
            anchor = 'end' if side<0 else 'start'
            # Move the two western labels apart without changing their star coordinates.
            dy = {2:-16,4:32}.get(i,11)
            out.append(label(x+side*27,y+dy,short,size,'label large',anchor))
    return '\n'.join(out)


def svg(w,h,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'<title>{escape(title)}</title>\n{definitions()}\n'
            f'<rect width="{w}" height="{h}" fill="#02040a"/>')


def draw(projects, days, counts, zh=False, compact=False):
    width, height = (640, 854) if compact else (1000, 598)
    def t(en,cn):
        return cn if zh else en
    s = [svg(width,height,t('Libra · pinned projects and daily contributions','天秤座 · 置顶项目与每日贡献'))]
    dx,dy = (0,99) if compact else (360,25)
    s += [f'<g transform="translate({dx} {dy})">', scene(projects,zh,compact), '</g>']
    stars = sum(p['stars'] for p in projects)
    run = stats(counts)
    edge = 33 if compact else 43
    end = width-edge
    if compact:
        s += [label(edge,72,t('LIBRA','天秤座'),63,'serif',space=4),
              label(end,65,t('Project atlas ↗','项目星图 ↗'),35,'ice','end')]
        for x,value,text in [(111,len(projects),t('Projects','公开项目')),
                             (303,stars,t('Stars','收到的星标')),
                             (508,t(f'{run}d',f'{run} 天'),t('Best streak','最长连续'))]:
            s += [label(x,476,value,66,'gold' if x==303 else '','middle'),
                  label(x,527,text,33,'meta','middle')]
        start = 563
    else:
        s += [label(edge,106,t('LIBRA','天秤座'),77,'serif',space=6),
              label(edge,158,t('Project atlas ↗','项目星图 ↗'),33,'ice'),
              label(edge,255,len(projects),72), label(edge,306,t('Projects','公开项目'),30,'meta'),
              label(228,255,stars,72,'gold'), label(228,306,t('Stars','收到星标'),30,'meta')]
        start = 352
    s.append(f'<path d="M{edge} {start}H{end}" stroke="#374761"/>')
    s.append(label(edge,start+62,t(f'{sum(counts)} contributions in 8 weeks',f'近 8 周贡献 {sum(counts)} 次'),39 if compact else 35,'large'))
    if not compact:
        unit = 'day' if run==1 else 'days'
        s.append(label(end,start+62,t(f'Best streak · {run} {unit}',f'最长连续 {run} 天'),28,'meta','end'))
    baseline = height-78
    span = (end-edge)/(len(counts)-1)
    peak = max(1,max(counts))
    path = []
    for i,n in enumerate(counts):
        x = round(edge+span*i,1)
        y = round(baseline-(((110 if compact else 75)*n/peak)+9 if n else 0),1)
        path.append(f'{x},{y}')
        s.append(f'<g transform="translate({x} {y})"><title>{days[i]} · {n}</title>')
        if n:
            color = '#ffbf8d' if n==peak else '#d7f1ff'
            halo = 'ember' if n==peak else 'glow'
            s += [f'<rect x="-2.4" width="4.8" height="{baseline-y:.1f}" fill="url(#beam)"/>',
                  f'<circle r="14" fill="url(#{halo})"/><circle r="3" fill="{color}"/>']
            if n == peak:
                s.append('<use xlink:href="#flare" transform="scale(.6)"/>')
        else:
            s.append('<circle r="2.1" fill="#576781"/>')
        s.append('</g>')
    # Static here to keep the GitHub image cheap. The interactive atlas animates this trace.
    s.append(f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><polyline id="track" points="{" ".join(path)}" pathLength="1000" stroke="#94bcef" stroke-opacity=".22"/>')
    s.append('</g>')
    for i in [0,28,55]:
        stamp = days[i]
        name = t(stamp.strftime('%b %d'),f'{stamp.month} 月 {stamp.day} 日')
        s.append(label(round(edge+span*i),height-22,name,32 if compact else 27,'meta',
                       'start' if i==0 else 'end' if i==55 else 'middle'))
    return '\n'.join(s+['</svg>'])+'\n'


def index(projects, days, counts, zh):
    def t(en,cn):
        return cn if zh else en
    lang = '?lang=zh' if zh else ''
    other = '[English](README.md)' if zh else '[中文](README.zh.md)'
    ill = 'libra-zh.svg' if zh else 'libra.svg'
    link = f'https://myles-li.github.io/Myles-Li/atlas.html{lang}'
    lines = ['# Myles · '+t('Project atlas','项目星图'),'',other+' · ['+t('Explore Libra','探索天秤座')+f']({link})','',
             f'[![{sum(counts)} · {days[0]} – {days[-1]}]({ill})]({link})','',
             t('The brightest stars in Libra show my pinned projects in GitHub order. Each day in the last eight weeks has one dot. Higher points mean more contributions. The brightest spike marks the busiest day.',
               '天秤座的亮星按 GitHub 置顶顺序分配。下方每个点是一天，越高代表当天贡献越多，最亮处是这八周里贡献最多的一天。'),'',
             t('Stars received and primary language counts cover my public projects, excluding forks and the profile repository. The calendar comes from my public GitHub profile. Sorted by latest push, in UTC+9.',
               '星标和主要语言按公开项目统计，排除 fork 和主页仓库。贡献数据取自 GitHub 公开日历。项目按最近推送时间排列，时区为 UTC+9。'),'',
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
        lines.append(f"| [{name}](https://github.com/{OWNER}/{name}) | {p.get('star','')} | {p['stars']} | {p['language']} | {stamp:%Y-%m-%d %H:%M} |")
    return '\n'.join(lines)+'\n'


def main():
    projects,days,counts = snapshot()
    OUT.mkdir(exist_ok=True)
    def save(name,content):
        (OUT/name).write_text(content,encoding='utf8')
    for zh in [False,True]:
        suffix = '-zh' if zh else ''
        save('libra'+suffix+'.svg',draw(projects,days,counts,zh))
        save('libra-mobile'+suffix+'.svg',draw(projects,days,counts,zh,True))
        save('README.zh.md' if zh else 'README.md',index(projects,days,counts,zh))
    save('calendar.json',json.dumps(dict(zip(map(str,days),counts)))+'\n')
    save('catalog.json',json.dumps(projects,ensure_ascii=False,indent=2)+'\n')
    print(len(projects),'projects,',sum(counts),'contributions, through',days[-1])


if __name__ == '__main__':
    main()
