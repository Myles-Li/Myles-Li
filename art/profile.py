"""Generate the two profile READMEs and their responsive, static illustrations.

Run python art/profile.py from the repository after editing the copy below.
The illustrations use system fonts. No browser script or web fonts.
"""
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'profile'
WEB = 'https://myles-li.github.io/Myles-Li/'
GIT = 'https://github.com/Myles-Li'
ORBIT = 'https://raw.githubusercontent.com/Myles-Li/Myles-Li/orbits/'
ART = Path(__file__).parent
STYLE = (ART/'profile.css').read_text(encoding='utf8')
ARCS = (ART/'transfer.svg').read_text(encoding='utf8').strip()
TRAIL = (ART/'orbit.svg').read_text(encoding='utf8').strip()
JOKE = 'I need someone to Lean on.'

# Each picture has its own outer link. Links inside an embedded SVG are inert.
ICON = {
    'hole': '<path d="M1 14q6-1 9-8a7 7 0 0 1 11 4l2 .2M23 10q-6 1-9 8a7 7 0 0 1-11-4L1 14"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="3"/>',
    'atlas': '<path d="M2 13 8 9 14 3 21 10 16 20 8 9 M2 13 6 21"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="1.3" fill="currentColor"/>' for x,y in [(2,13),(8,9),(14,3),(21,10),(16,20),(6,21)]),
    'projects': '<path d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
    'lang': '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.2" ry="9.5"/><path d="M3 9h18M3 15h18"/>',
    'play': '<circle cx="12" cy="12" r="10"/><path d="M10 8.5v7l5.5-3.5z" fill="currentColor" stroke-width="1"/>',
}


def icon(key):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.55" stroke-linejoin="round" '
            f'stroke-linecap="round">{ICON[key]}</svg>')


def save(name, lang, kind, height, alt, content):
    # The image takes the width allocated by GitHub, including in the mobile app.
    # A fixed intrinsic height and no viewBox keep glyphs at CSS pixel size.
    path = OUT / f'{name}-{lang}.svg'
    css = STYLE.split('/* essay */')[0]
    if kind in ('opening', 'turn', 'sample', 'closing'):
        css = STYLE.split('/* links */')[0] + STYLE.split('/* essay */')[1]
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{height}" role="img">
<title>{escape(alt)}</title>
<style>{css}</style>
<foreignObject width="100%" height="100%">
<div xmlns="http://www.w3.org/1999/xhtml" lang="{lang}" class="{kind}">{content}</div>
</foreignObject>
</svg>
"""
    ET.fromstring(doc)
    path.write_bytes(doc.encode('utf8'))
    return './'+path.relative_to(ROOT).as_posix()


def story(lang):
    if lang == 'en':
        intro = 'I’m <strong>Myles</strong>, a second-year computer science student at Temple University, Japan Campus.'
        next_line = 'I use Python and Java. I’m looking for AI internships and research opportunities.'
        start = 'How far could AI get on a hard math problem?'
        turn = 'Then I flipped the question.'
        question = 'What math could change<span> how we build AI?</span>'
        example = ('In top-p sampling across devices, why can drawing a token '
                   'take less communication than reporting its exact probability?')
        taste = 'I like problems I can explain in five minutes and check on my laptop. Solving them takes longer.'
        work = ('I pick problems with AI and keep asking, “How would I check that?” '
                'Codex and other AI assistants do much of the reading, math, coding, testing and writing. '
                'I’m learning as I go. My notes say which parts Lean has checked.')
    else:
        intro = '我是 <strong>Myles</strong>，在天普大学日本校区读计算机科学，今年大二。'
        next_line = '常用 Python 和 Java，正在找 AI 方向的实习和研究机会。'
        start = '起初我想知道，AI 能解多难的题？'
        turn = '后来，我把问题倒过来问。'
        question = '哪道数学题一旦解开，<span>会改变我们做 AI 的方式？</span>'
        example = ('词表分在不同设备上。用 top-p 采样时，为什么抽出一个词元，'
                   '有时比算出它被抽中的精确概率还省通信量？')
        taste = '我喜欢几分钟就能讲清、用笔记本就能验的题。至于解出来要多久，另说。'
        work = ('我和 AI 一起挑题，常追问它：“这一步，我自己怎么验？”'
                '查资料、推导、编程、实验和写作，大半靠 Codex 等 AI 助手。我边做边学，'
                '也在项目里标明哪些部分用 Lean 验过。')
    lead_alt = ' '.join([intro.replace('<strong>', '').replace('</strong>', ''), next_line,
                         'AI for Math ↔ Math for AI.', start])
    turn_alt = ' '.join([turn, question.replace('<span>', '').replace('</span>', '')])
    body_alt = ' '.join([taste, work, JOKE])
    work = work.replace(' I’m learning', ' <br class="wide"/>I’m learning')
    taste = taste.replace('至于', '<br class="phone"/>至于')
    opening = f"""
<div class="bio"><p>{intro}</p> <p>{next_line}</p></div>
<div class="headline"><h2>AI for Math</h2>{ARCS}<h2>Math for AI</h2><div class="tail">{TRAIL}</div></div>
<p>{start}</p>"""
    reverse = f'<div class="reverse"><p>{turn}</p><h3>{question}</h3></div>'
    phrasing = (example.replace('top-p 采样时，', '<em>top-p 采样时，</em><br class="narrow"/>')
                .replace('一个词元，', '一个词元，<br class="broad"/>')
                .replace('算出它', '算出它<br class="narrow"/>'))
    sample = f'<p>{phrasing}&#160;<span>↗</span></p>'
    closing = f"""
<p class="taste">{taste}</p>
<p class="work">{work}</p>
<div class="joke"><i>I need someone to <b>Lean</b> on.</i></div>"""

    # Each range accounts for both GitHub's responsive sidebar and webview gutters.
    # Each entry gives a viewport cutoff and heights for the four text sections.
    sizes = {
        'en': [(350, 234, 95, 131, 330), (383, 234, 95, 110, 288),
               (431, 209, 95, 101, 270), (500, 187, 95, 92, 270),
               (615, 187, 95, 92, 228), (767, 187, 95, 77, 210),
               (871, 187, 95, 92, 228), (1007, 187, 95, 77, 210),
               (None, 187, 76, 84, 207)],
        'zh': [(350, 209, 94, 125, 282), (383, 189, 94, 119, 260),
               (500, 177, 94, 102, 244), (615, 177, 94, 84, 205),
               (767, 177, 94, 78, 182), (871, 177, 94, 99, 222),
               (1007, 177, 94, 84, 194), (None, 177, 79, 90, 184)]
    }

    def part(kind, field, alt, content):
        lines = ['<picture>']
        ranges = sizes[lang]
        for i, variant in enumerate(ranges):
            limit, height = variant[0], variant[field]
            if limit and ranges[i+1][field] == height:
                continue
            src = save(f'{kind}-{height}', lang, kind, height, alt, content)
            if limit:
                lines.append(f'  <source media="(max-width: {limit}px)" width="100%" srcset="{src}">')
            else:
                lines.append(f'  <img width="100%" src="{src}" alt="{escape(alt)}">')
        return '\n'.join(lines+['</picture>'])

    sample_card = part('sample', 3, example, sample)
    question_link = f'<a href="{GIT}/sharded-nucleus-sampling">{sample_card}</a>'
    after = part('turn', 2, turn_alt, reverse) + question_link + part('closing', 4, body_alt, closing)
    return part('opening', 1, lead_alt, opening), after


def profile(lang):
    zh = lang == 'zh'

    def t(en, cn):
        return cn if zh else en

    def link(name, href, kind, width, height, alt, content):
        src = save(name, lang, kind, height, alt, content)
        return f'<a href="{href}"><img width="{width}%" src="{src}" alt="{escape(alt)}"></a>'

    def words(long, short):
        return f'<span class="long">{long}</span><span class="short">{short}</span>'

    atlas = WEB+'atlas.html'+t('','?lang=zh')
    index = GIT+'/Myles-Li/'+t('tree/orbits','blob/orbits/README.zh.md')
    pins = atlas + t('?pins=1', '&amp;pins=1')
    nav = []
    for name, target, title, small in [
        ('hole',WEB,t('Live white hole','探索白洞'),t('White hole','白洞')),
        ('atlas',atlas,t('Star map','天秤座星图'),t('Star map','星图')),
        ('projects',index,t('Project index','全部项目'),t('Projects','项目')),
        ('lang',t('./README.zh.md',GIT),t('中文','English'),t('中文','English'))]:
        nav.append(link(name,target,'nav '+name,25,53,title,icon(name)+words(title,small)))

    demo = t('47-second demo','47 秒演示')
    app = t('Offline Japanese flashcards that float over Android apps.',
            '悬浮在安卓应用上的离线日语词卡。')
    cijian = link('cijian',GIT+'/Cijian','app',74,82,'Cijian · 词间 — '+app,
                  f'<div><b>Cijian · 词间</b><span>{app}</span></div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',26,82,demo,
                   icon('play')+words(demo,t('47s','47 秒')))

    caption = t('I’m a Libra, so I put my pinned projects in the stars.',
                '我是天秤座，索性把置顶项目挂到了星星上。')
    legend = link('caption',pins,'legend',100,54,caption,words(caption,t('I’m a Libra. The bright stars are my pins.', '我是天秤座，索性把置顶项目挂到了星星上。')))
    left = t('Pick a random project','随机看个项目')
    right = t('Making the white hole','白洞是怎么画的')
    footer = link('random',WEB+'#discover','foot random',50,52,left,
                  words(left,t('Random project','随机看个项目'))+'<span>↗</span>')
    footer += link('making','./whitehole/README.md','foot making',50,52,right,
                   words(right,t('White hole notes','白洞是怎么画的'))+'<span>↗</span>')

    opening, closing = story(lang)
    title = t('My warm-up? Difficulty <b>100/100</b>', '第一道练手题，难度 <b>100/100</b>')
    label = title.replace('<b>', '').replace('</b>', '')
    fold = save('first', lang, 'first', 31, label, f'<span>{title}</span>')
    question = t('For my first serious try at AI for Math, I picked a problem rated **100/100** on [Left to Solve]({url}). Can you multiply two 4×4 matrices over the rationals with just 47 multiplications?',
                 '第一次正式尝试 AI for Math，我在 [Left to Solve]({url}) 挑了这道难度 **100/100** 的题。两个 4×4 矩阵相乘，在有理数上能只用 47 次乘法吗？')
    question = question.format(url='https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0')
    end = t('[We didn’t settle it.]({url})','[这次尝试]({url})没有解出原题。').format(url=GIT+'/matmul-4x4-rank-41')
    suffix = t('','-zh')
    alt = t('Libra · Explore pinned projects, stars received, and eight weeks of daily contributions.',
            '天秤座 · 打开星图，查看置顶项目、收到的星标和近八周的每日贡献。')
    hero = t('Myles · Open the interactive white hole','Myles · 打开交互白洞')
    return f"""<p align="center">
  <a href="{WEB}">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="./assets/white-hole-still.webp">
      <img width="100%" src="./assets/white-hole-loop.webp" alt="{hero}">
    </picture>
  </a>
</p>

<p>{''.join(nav)}</p>

{opening}

<details>
<summary><picture><img align="absmiddle" width="91%" src="{fold}" alt="{label}"></picture></summary>

{question}

{end}

</details>

{closing}

<p>{cijian}</p>

<a href="{pins}">
  <picture>
    <source media="(max-width: 700px)" srcset="{ORBIT}libra-horizon{suffix}.svg?v=dawn2">
    <source media="(max-width: 1023px)" srcset="{ORBIT}libra-mobile{suffix}.svg?v=dawn2">
    <img width="100%" src="{ORBIT}libra{suffix}.svg?v=dawn2" alt="{alt}">
  </picture>
</a>

<p>{legend}<br>{footer}</p>
"""


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for language, file in [('en','README.md'), ('zh','README.zh.md')]:
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
