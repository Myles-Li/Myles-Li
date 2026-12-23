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
    if kind in ('opening', 'sample', 'closing'):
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
        idea = ('I started by asking AI for help with a matrix multiplication problem. Now I’m also looking for '
                'math that could help us build better models. I don’t have much computing power, so I look for '
                'ideas I can test on my laptop.')
        example = ('What surprised me about top-p sampling was the cost of one extra number. Say a language model '
                   'just picked “Hi” as its next token. If the vocabulary is split across machines, '
                   'they may have to exchange far more data to tell you the exact probability of “Hi” than to pick it.')
        work = ('I pick problems with Codex and other AI assistants. They do much of the reading, math, coding, '
                'testing and writing. I’m still learning, so I keep asking, “How can I check this step myself?” '
                'My project notes cover how to reproduce the results and which parts of the proofs Lean has checked.')
    else:
        intro = ('我是 Myles，在天普大学日本校区读计算机科学，今年大二。'
                 '平时用 Python 和 Java，正在找 AI 方向的实习和研究机会。')
        idea = ('一开始，我想试试 AI 能不能帮我解一道矩阵乘法题。现在我也想知道，哪些数学问题一旦弄明白，'
                '能让我们把模型做得更好。手头算力有限，挑题时我总会先想想，自己的笔记本能验证什么。')
        example = ('做 top-p 采样这个项目时，最让我意外的是多报一个数的代价。模型回了你一个「好」，'
                   '选中它的精确概率是多少？如果词表分在几台机器上，它们为此交换的数据，有时比选字时多得多。')
        work = ('我和 Codex 等 AI 助手一起挑题。读论文、推导、写代码、测试和写作，大半靠它们。'
                '我还在学，常问「这一步，我自己怎么验？」我会在项目里写清复现方法和 Lean 验过的部分。')
    lead_alt = intro + ' AI for Math ↔ Math for AI. ' + idea
    body_alt = work + ' ' + JOKE
    bio = intro.replace('Myles', '<strong>Myles</strong>')
    bio = bio.replace('平时', '<br class="wide"/>平时')
    opening = f"""
<p>{bio}</p>
<div class="headline"><h2>AI for Math</h2>{ARCS}<h2>Math for AI</h2></div>
<p>{idea}</p>"""
    topic = 'top-p sampling' if lang == 'en' else 'top-p 采样'
    sample = '<p>' + example.replace(topic, f'<span class="ref">{topic}</span>') + '</p>'
    work = work.replace('怎么验？', '<span class="keep">怎么验？</span>')
    closing = f"""
<p>{work}</p>
<div class="joke"><i>I need someone to <b>Lean</b> on.</i></div>"""

    # Viewport cutoffs followed by intrinsic heights of the three illustrations.
    sizes = {
        'en': [(349, 370, 225, 257), (378, 308, 203, 235), (388, 290, 159, 226),
               (414, 290, 159, 226), (449, 278, 159, 226), (502, 278, 154, 226),
               (614, 278, 130, 188), (767, 239, 111, 173), (871, 278, 154, 200),
               (1011, 239, 130, 173), (1140, 239, 111, 147), (1240, 213, 111, 147),
               (1279, 187, 85, 121), (None, 187, 85, 121)],
        'zh': [(349, 292, 155, 186), (378, 278, 131, 162), (388, 278, 131, 162),
               (414, 278, 131, 162), (449, 278, 118, 151), (502, 255, 118, 151),
               (614, 251, 118, 151), (767, 205, 96, 130), (871, 255, 118, 151),
               (1011, 205, 96, 130), (1140, 205, 96, 130), (1240, 205, 96, 102),
               (1279, 177, 67, 102), (None, 177, 67, 102)]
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

    sample_card = part('sample', 2, example, sample)
    link = f'<a href="{GIT}/sharded-nucleus-sampling">{sample_card}</a>'
    return (part('opening', 1, lead_alt, opening) + link +
            part('closing', 3, body_alt, closing))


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
    live = t('Interactive white hole', '探索白洞')
    switch = t('中文', 'English')
    nav = link('hole',WEB,'nav hole',70,26,live,live+' <span>↗</span>')
    nav += link('lang',t('./README.zh.md',GIT),'nav lang',30,26,switch,switch)

    demo = t('47-second demo','47 秒演示')
    app = t('Offline Japanese flashcards that float over Android apps.',
            '安卓上的悬浮日语词卡，离线可用。')
    app_name = t('Cijian · 词间','词间 · Cijian')
    cijian = link('cijian',GIT+'/Cijian','app',75,78,app_name+'. '+app,
                  f'<div><b>{app_name}</b><span>{app}</span></div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',25,78,demo,
                   words(demo,t('47s demo','47 秒演示'))+'<span>↗</span>')

    caption = t('I’m a Libra. The brightest stars are my pinned projects.',
                '我是天秤座，图里最亮的几颗星是我置顶的项目。')
    legend = link('caption',atlas,'legend',100,45,caption,
                  words(caption,t('I’m a Libra. The bright stars are my pins.', '我是天秤座，亮星是我的置顶项目。'))+' <span>↗</span>')
    footer = ''
    for name, url, width, title, short in [
        ('projects',index,30,t('All projects','项目列表'),t('Projects','全部项目')),
        ('random',WEB+'#discover',36,t('Random project','随机看一个项目'),t('Random pick','随机项目')),
        ('making',t('./whitehole/README.md','./whitehole/README.zh.md'),34,t('Making the white hole','白洞制作记录'),t('White hole notes','白洞制作'))]:
        footer += link(name,url,'foot '+name,width,38,title,words(title,short))

    essay = story(lang)
    title = t('That matrix problem · Difficulty <b>100/100</b>', '那道矩阵题，难度 <b>100/100</b>')
    label = title.replace('<b>', '').replace('</b>', '')
    small = t('Difficulty <b>100/100</b>', title)
    fold = save('first', lang, 'first', 26, label, words(title, small))
    question = t('For my first real try at AI for Math, I picked a problem with a difficulty rating of 100/100 on [Left to Solve]({url}). Can you multiply two 4×4 matrices over the rationals with just 47 multiplications? I didn’t solve it, but [here’s what I tried]({repo}).',
                 '第一次正式尝试 AI for Math，我直接在 [Left to Solve]({url}) 上挑了道难度 100/100 的题。在有理数上，两个 4×4 矩阵相乘，只用 47 次乘法够吗？我没解出来，[这是我试过的办法]({repo})。')
    question = question.format(url='https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0',
                               repo=GIT+'/matmul-4x4-rank-41')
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

<p>{nav}</p>

{essay}

<details>
<summary><picture><img align="absmiddle" width="91%" src="{fold}" alt="{label}"></picture></summary>

{question}

</details>

<p>{cijian}</p>

<a href="{pins}">
  <picture>
    <source media="(max-width: 1023px)" srcset="{ORBIT}libra-horizon{suffix}.svg?v=earthrise3">
    <img width="100%" src="{ORBIT}libra{suffix}.svg?v=earthrise3" alt="{alt}">
  </picture>
</a>

<p>{legend}<br>{footer}</p>
"""


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for language, file in [('en','README.md'), ('zh','README.zh.md')]:
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
