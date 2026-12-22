"""Build a public-only, self-contained activity chart and project index."""
import base64
import json
import random
import math
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

OWNER = 'Myles-Li'
JST = timezone(timedelta(hours=9))
OUT = Path('observatory')
DOCS = Path(__file__).resolve().parents[1]/'docs'
COLORS = ['#a1d5ff', '#ffca9a', '#ccc4f6', '#ebafab']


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
    font = base64.b64encode((DOCS/'Manrope-latin.woff2').read_bytes()).decode('ascii')
    license_text = escape((DOCS/'OFL-Manrope.txt').read_text(encoding='utf8'))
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
@font-face{font-family:Manrope;src:url(data:font/woff2;base64,""" + font + """) format('woff2');font-weight:300 600}
text{font-family:Manrope,'Segoe UI',-apple-system,'PingFang SC','Microsoft YaHei UI','Noto Sans CJK SC',sans-serif;fill:#eef4fa;font-weight:420}
.meta{fill:#acbacb}.ice{fill:#c1def7}.gold{fill:#ffcea7}
.title{font-family:'Segoe UI Light','Helvetica Neue',Manrope,'PingFang SC','Microsoft YaHei Light',sans-serif;font-weight:300;fill:#f7faff}
.number{font-weight:330;font-variant-numeric:tabular-nums}
.label{paint-order:stroke;stroke:#02040a;stroke-opacity:.46;stroke-width:2.5px;stroke-linejoin:round}
.symbol{font-family:'Segoe UI',sans-serif;font-style:italic;font-weight:400}
</style>"""


def label(x,y,value,size=18,kind='',anchor='start',space=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'class="{kind}" letter-spacing="{space}">{escape(str(value))}</text>')


def caption(name, zh=False):
    # Optional display titles. Placement and links always come from the current pins.
    titles = {
        'Cijian': ('Cijian', '词间'),
        'matmul-4x4-rank-41': ('4×4 matrices', '4×4 矩阵乘法'),
        'lora-merge-capacity': ('LoRA merging', 'LoRA 合并'),
        'sharded-nucleus-sampling': ('Top-p sampling', '分片 Top-p 采样'),
        'moe-placement-regret': ('MoE placement', 'MoE 专家分配'),
        'first-symbol-memory': ('First symbol', '首符号记忆'),
    }
    if name in titles:
        return titles[name][int(zh)]
    words = name.replace('-', ' ').replace('_', ' ').split()
    title = ' '.join(words)
    while len(title)>16 and len(words)>1:
        words.pop()
        title = ' '.join(words)
    return title[:15]+'…' if len(title)>16 else title or name[:16]


def scene(projects, zh, compact):
    sky = DOCS/'sky.webp'
    data = base64.b64encode(sky.read_bytes()).decode('ascii')
    out = [f'<image x="-360" width="1000" height="354" xlink:href="data:image/webp;base64,{data}"/>']
    xy = list(map(coordinates, LIBRA))
    lines = ''.join(f'M{xy[a][0]} {xy[a][1]}L{xy[b][0]} {xy[b][1]}' for a,b in LINKS)
    out.append(f'<path d="{lines}" fill="none" stroke="url(#link)" stroke-width="1" opacity=".68"/>')
    for p in projects:
        if 'pin' not in p:
            out.append(f"""<g transform="translate({p['x']} {p['y']})"><circle r="7" fill="url(#glow)"/><circle r="1.3" fill="#e3f6ff"/></g>""")
    pins = {p['pin']:p for p in projects if 'pin' in p}
    for i,(x,y) in enumerate(xy):
        p = pins.get(i+1)
        sym,_,_,side,dy = LIBRA[i]
        glow = 'ember' if i in (0,3) else 'glow'
        scale = [1.09,1.21,.71,.86,.55,.73][i] if p else .35
        # Concentrate the light in a small core, with a restrained diffraction pattern.
        out.append(f"""<g transform="translate({x} {y}) scale({scale})">
<circle r="32" fill="url(#{glow})" opacity=".66"/>
<circle r="13" fill="url(#{glow})"/>
<use xlink:href="#flare" transform="rotate(-8) scale(.65 .49)" opacity=".68"/>
<circle r="2.45" fill="#fff"/></g>""")
        anchor = 'end' if side<0 else 'start'
        dy = {2:-12,4:23}.get(i,dy)
        ink = 'gold' if glow=='ember' else 'ice'
        out.append(label(x+side*20,y+dy,sym,17,'symbol '+ink,anchor))
        if p:
            short = caption(p['name'], zh)
            size = 21 if compact else 18
            room = (x if side<0 else 640-x)-62
            if compact and room<185:
                short = {'MoE placement':'MoE experts','Top-p sampling':'Top-p'}.get(short,short)
            # Leave the full slug in the index. Keep future names inside the frame
            # even if their pin moves to the shorter side of the map.
            def advance(text):
                return size*sum(1 if ord(c)>255 or c in 'WM' else
                                .32 if c in ' jilrtf.' else .60 for c in text)
            if advance(short)>room:
                while len(short)>1 and advance(short+'…')>room:
                    short = short[:-1]
                short = short.rstrip()+'…'
            pad = 49 if sym=='α²' else 43
            out.append(label(x+side*pad,y+dy,short,size,'label',anchor,.2))
    return '\n'.join(out)


def svg(w,h,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'<title>{escape(title)}</title>\n{definitions()}\n'
            f'<rect width="{w}" height="{h}" fill="#02040a"/>')


def horizon(projects, zh=False):
    """Small-screen cover. Details and the eight-week timeline live in the atlas."""
    stars = sum(p['stars'] for p in projects)
    count = len(projects)
    caption = (f'{count} 个项目  ·  {stars} 颗星' if zh else
               f'{count} {"project" if count == 1 else "projects"}  ·  {stars} {"star" if stars == 1 else "stars"}')
    sky = base64.b64encode((Path(__file__).with_name('horizon.webp')).read_bytes()).decode('ascii')
    # A single path keeps the lettering independent of the mobile client's fonts.
    title = """<path aria-label="LIBRA" transform="translate(78 177)"
 fill="none" stroke="#f5f8ff" stroke-width="3.6" stroke-linejoin="round" d="
 M0 0V65H35 M67 0V65
 M110 65V0H129C153 0 153 30 129 30H110
 M129 30C158 30 157 65 130 65H110
 M190 65V0H210C235 0 235 34 209 34H190 M205 34Q213 34 219 45L232 65
 M264 65L289 0L314 65 M271 46H307"/>"""
    out = [svg(1000,500,'Libra · '+caption),
           f'<image width="1000" height="500" xlink:href="data:image/webp;base64,{sky}"/>',
           title, label(77,305,caption,34 if len(caption)<25 else 30,'meta',space=.4)]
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
        power = (1.37,1.55,.93,1.15,.82,1.04)[i] if pin else .4
        glow = 'ember' if i in (0,3) else 'glow'
        tag = f"""<title>{escape(pin['name'])}</title>""" if pin else ''
        out.append(f"""<g transform="translate({x} {y}) scale({power})">{tag}
<circle r="40" fill="url(#{glow})" opacity=".64"/>
<circle r="17" fill="url(#{glow})"/>
<use xlink:href="#flare" transform="rotate(-9) scale(1.1 .85)" opacity=".77"/>
<circle r="3" fill="#fff"/></g>""")
    return '\n'.join(out+['</svg>'])+'\n'


def draw(projects, days, counts, zh=False, compact=False):
    width, height = (640, 708) if compact else (1000, 526)
    def t(en,cn):
        return cn if zh else en
    s = [svg(width,height,t('Libra · pinned projects and daily contributions','天秤座 · 置顶项目与每日贡献'))]
    offset = 0 if compact else 360
    s += [f'<g transform="translate({offset} 0)">', scene(projects,zh,compact), '</g>']
    stars = sum(p['stars'] for p in projects)
    langs = Counter(p['language'] for p in projects).most_common()
    if len(langs)>4:
        langs = langs[:3]+[('Other',sum(n for _,n in langs[3:]))]
    if compact:
        s += [label(34,365,t('LIBRA','天秤座'),41,'title',space=7),
              label(34,401,t('Project atlas ↗','打开项目星图 ↗'),24,'ice'),
              label(283,363,len(projects),42,'number'), label(283,401,t('Projects','公开项目'),22,'meta'),
              label(457,363,stars,42,'gold number'), label(457,401,t('Stars received','收到的星标'),21,'meta')]
    else:
        s += [label(44,70,t('LIBRA','天秤座'),49,'title',space=8),
              label(46,105,t('Project atlas ↗','打开项目星图 ↗'),20,'ice'),
              label(44,169,len(projects),42,'number'),label(44,198,t('Public projects','公开项目'),18,'meta'),
              label(219,169,stars,42,'gold number'),label(219,198,t('Stars received','收到的星标'),18,'meta')]
    for i,(lang,n) in enumerate(langs):
        x = 41+i*150 if compact else 51+165*(i%2)
        y = 441 if compact else 236+33*(i//2)
        s.append(f'<circle cx="{x}" cy="{y-6}" r="3.5" fill="{COLORS[i]}"/>')
        s.append(label(x+14,y,f"{lang[:8]}  {n}",21 if compact else 17))
    start = 474 if compact else 305
    edge = 35 if compact else 45
    end = width-edge
    if compact:
        s.append(f'<path d="M{edge} {start}H{end}" stroke="#1b2736"/>')
    s.append(label(edge,start+47,t(f'{sum(counts)} contributions in 8 weeks',f'近 8 周贡献 {sum(counts)} 次'),24))
    run = stats(counts)
    unit = 'day' if run == 1 else 'days'
    s.append(label(end,start+46,t(f'Best streak · {run} {unit}',f'最长连续 {run} 天'),20,'meta','end'))
    baseline = height-57
    span = (end-edge)/(len(counts)-1)
    peak = max(1,max(counts))
    path = []
    for i,n in enumerate(counts):
        x = round(edge+span*i,1)
        y = round(baseline-((81*n/peak)+6 if n else 0),1)
        path.append(f'{x},{y}')
        s.append(f'<g transform="translate({x} {y})"><title>{days[i]} · {n}</title>')
        if n:
            color = '#ffbf8d' if n==peak else '#d7f1ff'
            halo = 'ember' if n==peak else 'glow'
            s += [f'<rect x="-1.1" width="2.2" height="{baseline-y:.1f}" fill="url(#beam)"/>',
                  f'<circle r="11" fill="url(#{halo})"/><circle r="2.5" fill="{color}"/>']
            if n == peak:
                s.append('<use xlink:href="#flare" transform="scale(.6)"/>')
        else:
            s.append('<circle r="1.65" fill="#576781"/>')
        s.append('</g>')
    # Static here to keep the GitHub image cheap. The interactive atlas animates this trace.
    s.append(f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><polyline id="track" points="{" ".join(path)}" pathLength="1000" stroke="#94bcef" stroke-opacity=".22"/>')
    s.append('</g>')
    for i in ([0,28,55] if compact else [0,14,28,42,55]):
        stamp = days[i]
        name = t(stamp.strftime('%b %d'),f'{stamp.month} 月 {stamp.day} 日')
        s.append(label(round(edge+span*i),height-15,name,20 if compact else 16,'meta',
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
        save('libra-horizon'+suffix+'.svg',horizon(projects,zh))
        save('README.zh.md' if zh else 'README.md',index(projects,days,counts,zh))
    save('calendar.json',json.dumps(dict(zip(map(str,days),counts)))+'\n')
    save('catalog.json',json.dumps(projects,ensure_ascii=False,indent=2)+'\n')
    print(len(projects),'projects,',sum(counts),'contributions, through',days[-1])


if __name__ == '__main__':
    main()
