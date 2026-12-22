"""Build a public-only, self-contained activity chart and project index."""
import json
import math
import os
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = 'Myles-Li'
JST = timezone(timedelta(hours=9))
OUT = Path('observatory')
COLORS = ['#8fcfff', '#ffbc86', '#bcabff', '#ff97aa', '#82ddcb']


def fetch(url):
    headers = {'User-Agent': 'Myles-Li-profile'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=25) as reply:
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
                                 pushed=r['pushed_at'], description=r['description'] or ''))
        if len(batch) < 100:
            break
    projects.sort(key=lambda x: x['pushed'], reverse=True)
    cal = Calendar()
    cal.feed(fetch(f'https://github.com/users/{OWNER}/contributions'))
    end = max(cal.days)
    days = [(end - timedelta(days=i)) for i in reversed(range(56))]
    counts = [cal.counts[cal.days[d]] for d in days]
    if len(projects) < 3 or abs((datetime.now(JST).date()-end).days) > 2:
        raise ValueError('Incomplete public data. Keeping the previous snapshot.')
    return projects, days, counts


def draw(projects, days, counts, compact=False):
    s = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 366" width="960" height="366" role="img">
<title>GitHub activity over 56 days and recent projects</title>
<defs>
<radialGradient id="sky" cx=".2" cy=".48" r=".75"><stop stop-color="#142641"/><stop offset=".45" stop-color="#0a1222"/><stop offset="1" stop-color="#060912"/></radialGradient>
<linearGradient id="trail"><stop stop-color="#679fe0" stop-opacity="0"/><stop offset="1" stop-color="#d7f3ff"/></linearGradient>
</defs>
<style>
text{font-family:ui-monospace,Consolas,monospace;fill:#eaf4ff}
.sub{fill:#99b3ce;letter-spacing:1.7px}
.orbit{transform-origin:185px 175px;animation:scan 10s linear 2}
@keyframes scan{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){.orbit{animation:none}}
</style>
<rect width="960" height="366" rx="16" fill="url(#sky)"/>
<path d="M365 34V332 M397 150H921" stroke="#273448"/>
''']
    if compact:
        s[0]=s[0].replace('960 366','588 740').replace('width="960" height="366"','width="588" height="740"')
        s[0]=s[0].replace('M365 34V332 M397 150H921','M32 378H556 M32 530H556')
        s.append('<g transform="translate(109 6)">')
    def label(x,y,value,size=16,extra=''):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" {extra}>{escape(str(value))}</text>')
    sub = 'class="sub"'
    middle = 'text-anchor="middle"'
    for radius in (85, 106, 131, 156):
        s.append(f'<circle cx="185" cy="175" r="{radius}" fill="none" stroke="#2b415a" stroke-dasharray="2 5"/>')
    for i,n in enumerate(counts):
        a = i*math.tau/56
        radius = 94+round(58*math.sqrt(n/max(1,max(counts))))
        col = '#ffba84' if n and n==max(counts) else '#8bcaff' if n else '#435671'
        def pos(r):
            return f'{185+r*math.sin(a):.1f} {175-r*math.cos(a):.1f}'
        s.append(f'<path d="M{pos(90)}L{pos(radius)}" stroke="{col}" stroke-width="5" stroke-linecap="round"><title>{days[i]} · {n}</title></path>')
        if n:
            x,y=pos(radius+6).split()
            s.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#e4f4ff"/>')
    s.append('<g class="orbit"><path d="M57 175a128 128 0 0 1 128-128" stroke="url(#trail)" stroke-width="1.4" fill="none"/><circle cx="185" cy="47" r="4" fill="white"/><circle cx="185" cy="47" r="9" fill="#bbdbff" opacity=".17"/></g>')
    label(185,161,sum(counts),46,middle)
    label(185,189,'contributions',16,middle)
    label(185,217,'56 DAYS',14,middle+' '+sub)
    label(185,345,days[0].strftime('%d %b')+'  —  '+days[-1].strftime('%d %b %Y'),15,middle+' '+sub)
    if compact:
        s.append('</g><g transform="translate(-365 380)">')
    label(397,49,f'{len(projects)} PUBLIC PROJECTS',17,sub)
    langs=Counter(p['language'] for p in projects).most_common()
    if len(langs)>4:
        langs=langs[:3]+[('Other',sum(n for _,n in langs[3:]))]
    x=397
    for i,(lang,n) in enumerate(langs):
        w=524*n/len(projects)
        s.append(f'<rect x="{x:.1f}" y="71" width="{max(1,w-3):.1f}" height="8" rx="3" fill="{COLORS[i]}"/>')
        x+=w
        u=397+round(i*524/len(langs))
        s.append(f'<circle cx="{u+4}" cy="110" r="4" fill="{COLORS[i]}"/>')
        label(u+17,116,f'{lang[:8]} {n}',16)
    label(397,187,'LATEST PUSHES',16,sub)
    label(921,187,'JST',15,sub+' text-anchor="end"')
    for i,p in enumerate(projects[:3]):
        y=232+43*i
        stamp=datetime.fromisoformat(p['pushed']).astimezone(JST)
        name=p['name']
        label(397,y,name if len(name)<34 else name[:31]+'…',18)
        label(921,y,stamp.strftime('%m/%d %H:%M'),16,'text-anchor="end" style="fill:#ffca9f"')
    if compact:
        s.append('</g>')
    return '\n'.join(s+['</svg>'])+'\n'


def main():
    projects,days,counts=snapshot()
    image=draw(projects,days,counts)
    OUT.mkdir(exist_ok=True)
    (OUT/'activity.svg').write_text(image,encoding='utf8')
    (OUT/'compact.svg').write_text(draw(projects,days,counts,compact=True),encoding='utf8')
    (OUT/'catalog.json').write_text(json.dumps(projects,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    index=['# Myles · Public projects','',f'![{sum(counts)} contributions in the 56 days to {days[-1]}](activity.svg)','',
        'Each spoke shows one day, clockwise from the top. Longer spokes mean more contributions. Orange marks the busiest days. Language counts use the primary language of each public repository, excluding forks and the profile itself.','','| Project | Primary language | Latest push in Tokyo |','| --- | --- | --- |']
    for p in projects:
        name=p['name']
        stamp=datetime.fromisoformat(p['pushed']).astimezone(JST)
        index.append(f"| [{name}](https://github.com/{OWNER}/{name}) | {p['language']} | {stamp:%Y-%m-%d %H:%M} |")
    (OUT/'README.md').write_text('\n'.join(index)+'\n',encoding='utf8')
    print(len(projects),'projects,',sum(counts),'contributions, through',days[-1])


if __name__=='__main__':
    main()
