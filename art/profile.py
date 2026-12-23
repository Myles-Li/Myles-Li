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
JOKE = 'I need someone to Lean on.'

def save(name, lang, kind, height, alt, content):
    # The image takes the width allocated by GitHub, including in the mobile app.
    # A fixed intrinsic height and no viewBox keep glyphs at CSS pixel size.
    path = OUT / f'{name}-{lang}.svg'
    css = STYLE.split('/* essay */')[0]
    if kind in ('opening', 'closing'):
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
        intro = ('I’m Myles, a second-year computer science student at Temple University, Japan Campus. '
                 'I use Python and Java, and I’m looking for AI internships and research opportunities.')
        idea = ('I first asked AI for help with a matrix multiplication problem. Now I’m curious about how math '
                'could help us build better models. I don’t have much computing power, so I look for ideas I can '
                'test on my laptop.')
        work = ('I pick problems with Codex and other AI assistants. They do much of the reading, math, coding, '
                'testing and writing. I’m still learning, so I ask, “How can I check this step myself?” '
                'My notes explain how to reproduce the results and which parts of the proofs Lean has checked.')
    else:
        intro = ('我是 Myles，在天普大学日本校区读计算机科学，今年大二。'
                 '平时用 Python 和 Java，正在找 AI 方向的实习和研究机会。')
        idea = ('我第一次用 AI 做数学，挑的是一道矩阵乘法题。现在我也想知道，哪些数学问题解开了，能让我们把模型做得更好？'
                '手头算力有限，我尤其喜欢那些几句话能讲清楚、用自己的笔记本就能验证的题。')
        work = ('我和 Codex 等 AI 助手一起选题。读论文、推导、编程、测试和写作，大半靠它们。'
                '我还在学，常问「这一步，我自己怎么验？」我会写明怎么复现，哪些部分用 Lean 验过。')
    lead_alt = intro + ' AI for Math ↔ Math for AI. ' + idea
    body_alt = work + ' ' + JOKE
    bio = intro.replace('Myles', '<strong>Myles</strong>')
    bio = bio.replace('平时', '<br class="wide"/>平时')
    idea = idea.replace('I can test on my laptop.', '<span class="keep">I can test on my laptop.</span>')
    idea = idea.replace('现在我也', '<span class="together">现在我也</span>')
    opening = f"""
<p>{bio}</p>
<div class="headline"><h2>AI for Math</h2>{ARCS}<h2>Math for AI</h2></div>
<p>{idea}</p>"""
    work = work.replace('怎么验？', '<span class="keep">怎么验？</span>')
    closing = f"""
<p>{work}</p>
<div class="joke"><i>I need someone to <b>Lean</b> on.</i></div>"""

    # Viewport cutoffs followed by intrinsic heights of the two illustrations.
    sizes = {
        'en': [(349, 370, 240), (378, 317, 215), (388, 290, 215),
               (414, 290, 215), (449, 283, 215), (502, 283, 215),
               (614, 278, 191), (767, 239, 173), (871, 278, 200),
               (1011, 239, 173), (1140, 239, 147), (1240, 213, 147),
               (1279, 187, 121), (None, 187, 121)],
        'zh': [(349, 292, 189), (378, 278, 165), (388, 278, 165),
               (414, 278, 165), (449, 278, 151), (502, 255, 151),
               (614, 251, 151), (767, 205, 130), (871, 255, 151),
               (1011, 205, 130), (1140, 205, 130), (1240, 205, 130),
               (1279, 177, 102), (None, 177, 102)]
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

    return part('opening', 1, lead_alt, opening) + part('closing', 2, body_alt, closing)


def profile(lang):
    zh = lang == 'zh'

    def t(en, cn):
        return cn if zh else en

    def link(name, href, kind, width, height, alt, content):
        src = save(name, lang, kind, height, alt, content)
        length = f'{width}%' if isinstance(width, int) else width
        align = ' align="absmiddle"' if kind == 'ref' else ''
        return f'<a href="{href}"><img{align} width="{length}" src="{src}" alt="{escape(alt)}"></a>'

    def words(long, short):
        return f'<span class="long">{long}</span><span class="short">{short}</span>'

    atlas = WEB+'atlas.html'+t('','?lang=zh')
    pins = atlas + t('?pins=1', '&amp;pins=1')
    live = t('Explore the white hole', '探索白洞')
    switch = t('中文', 'English')
    viewer = WEB + t('', '?lang=zh')
    nav = link('hole',viewer,'nav hole',t('168','94'),36,live,live+'<i>↗</i>')
    nav += link('lang',t('./README.zh.md',GIT),'nav lang',t('59','82'),36,switch,switch+'<i>↗</i>')

    demo = t('47-second demo','47 秒演示')
    app = t('Offline Japanese flashcards that float over Android apps.',
            '安卓上的悬浮日语词卡，离线可用。')
    app_name = t('Cijian · 词间','词间 · Cijian')
    cijian = link('cijian',GIT+'/Cijian','app',75,78,app_name+'. '+app,
                  f'<div><b>{app_name}</b><span>{app}</span></div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',25,78,demo,
                   words(demo,t('47s demo','47 秒演示'))+'<span>↗</span>')

    caption = t('I’m a Libra. The bright stars mark my pinned projects.', '我是天秤座，就把置顶项目画成了星座。')
    explore = t('Explore all projects','查看全部项目')
    legend = link('caption',atlas,'legend',100,62,caption+' '+explore,
                  words(caption,t('I’m a Libra. The bright stars are my pins.','我是天秤座，亮星是我的置顶项目。')) +
                  f'<b>{explore} <i>↗</i></b>')

    essay = story(lang)
    title = t('That matrix problem · Difficulty <b>100/100</b>', '那道矩阵题，难度 <b>100/100</b>')
    label = title.replace('<b>', '').replace('</b>', '')
    small = t('Difficulty <b>100/100</b>', title)
    fold = save('first', lang, 'first', 26, label, words(title, small))
    lts = link('lts','https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0','ref',
               '104',22,'Left to Solve','Left to Solve<i>↗</i>')
    attempt = t('My attempt','我的尝试')
    log = link('attempt',GIT+'/matmul-4x4-rank-41','ref',t('99','80'),22,attempt,attempt+'<i>↗</i>')
    question = t(f'For my first serious try at AI for Math, I went straight for a {lts} problem rated 100/100. Can you multiply two 4×4 matrices over the rationals with just 47 multiplications? I didn’t solve it. {log}',
                 f'第一次正式尝试 AI for Math，我直接在 {lts} 上挑了道难度 100/100 的题。在有理数上，两个 4×4 矩阵相乘，只用 47 次乘法够吗？这道题我没解出来。{log}')
    suffix = t('','-zh')
    alt = t('Libra · Explore pinned projects, stars received, and eight weeks of daily contributions.',
            '天秤座 · 打开星图，查看置顶项目、收到的星标和近八周的每日贡献。')
    hero = t('Myles · Open the interactive white hole','Myles · 打开交互白洞')
    return f"""<p align="center">
  <a href="{viewer}">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="./assets/white-hole-still.webp">
      <img width="100%" src="./assets/white-hole-loop.webp" alt="{hero}">
    </picture>
  </a>
</p>

<p align="center">{nav}</p>

{essay}

<details>
<summary><picture><img align="absmiddle" width="91%" src="{fold}" alt="{label}"></picture></summary>

{question}

</details>

<p>{cijian}</p>

<a href="{pins}">
  <picture>
    <source media="(max-width: 1023px)" srcset="{ORBIT}libra-horizon{suffix}.svg?v=libra4">
    <img width="100%" src="{ORBIT}libra{suffix}.svg?v=libra4" alt="{alt}">
  </picture>
</a>

<p>{legend}</p>
"""


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for language, file in [('en','README.md'), ('zh','README.zh.md')]:
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
