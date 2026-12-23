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
THEME, STYLES = (ART/'profile.css').read_text(encoding='utf8').split('/* fixed labels */\n')
LABELS, FLOW = STYLES.split('/* flowing text */\n')
STYLE = THEME + FLOW
ARCS = (ART/'transfer.svg').read_text(encoding='utf8').strip()
JOKE = 'I need someone to Lean on.'
CAPTION_HEIGHT = 39  # Room for two lines when a phone uses wider glyphs.

def write_svg(name, lang, doc):
    path = OUT / f'{name}-{lang}.svg'
    ET.fromstring(doc)
    path.write_bytes(doc.encode('utf8'))
    return './'+path.relative_to(ROOT).as_posix()


def save(name, lang, kind, height, alt, content):
    # The image takes the width allocated by GitHub, including in the mobile app.
    # A fixed intrinsic height and no viewBox keep glyphs at CSS pixel size.
    css = STYLE.split('/* essay */')[0]
    if kind == 'story':
        css = STYLE.split('/* links */')[0] + STYLE.split('/* essay */')[1]
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" id="night" width="100%" height="{height}" role="img">
<title>{escape(alt)}</title>
<style>{css}</style>
<foreignObject width="100%" height="100%">
<div xmlns="http://www.w3.org/1999/xhtml" lang="{lang}" class="{kind}">{content}</div>
</foreignObject>
</svg>
"""
    return write_svg(name, lang, doc)


def night_source(src, width, limit=None):
    # Some image renderers see a light canvas even inside a dark page.
    # The page selects a fragment on the same SVG, without a second image.
    media = '(prefers-color-scheme: dark)'
    if limit:
        media += f' and (max-width: {limit}px)'
    return f'<source media="{media}" width="{width}" srcset="{src}#night">'


def anchor(href, src, length, alt, inline=False):
    align = ' align="absmiddle"' if inline else ''
    image = f'<img{align} width="{length}" src="{src}" alt="{escape(alt)}">'
    return f'<a href="{href}"><picture>{night_source(src, length)}{image}</picture></a>'


def arrow_path(x, y):
    return (f'<path d="M{x} {y}l8-8m-6 0h6v6" stroke="var(--warm)" fill="none" '
            'stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>')


def label(name, lang, href, text, width, left, advance):
    # An anonymous right-aligned flex item can start outside its SVG on phones.
    # Fit only the label to its allotted space. The arrow is font-independent.
    inline = name in ('lts', 'attempt')
    if inline:
        height, baseline, size, gap = 22, 16, 15, 4
    elif name == 'all':
        height, baseline, size, gap = CAPTION_HEIGHT, 25, 15, 6
    else:
        height, baseline, size, gap = 36, 18, 14, 6
    arrow = left + advance + gap
    if left < 4 or arrow + 8 > width - 4:
        raise ValueError(f'{name}-{lang} needs more space at the edges')
    line = ''
    if name == 'lang':
        line = '<path d="M.5 5v15" stroke="var(--line)"/>'
    if inline:
        line = f'<path d="M0 21.5h{width}" stroke="var(--line)"/>'
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" id="night" lang="{lang}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>{escape(text)}</title>
<style>{THEME}{LABELS}</style>
{line}
<text x="{left}" y="{baseline}" font-size="{size}" textLength="{advance}" lengthAdjust="spacingAndGlyphs">{escape(text)}</text>
{arrow_path(arrow, baseline-2)}
</svg>
"""
    src = write_svg(name+'-link', lang, doc)
    return anchor(href, src, width, text, inline)


def story(lang):
    if lang == 'en':
        intro = ('I’m Myles, a second-year computer science student at Temple University, Japan Campus. '
                 'I use Python and Java, and I’m looking for AI internships and research opportunities.')
        idea = ('I started by asking AI for help with a matrix multiplication problem. Now I wonder which math problems '
                'could change how we build AI. I don’t have much computing power, so '
                'I look for ideas I can test on my laptop.')
        work = ('I pick problems with Codex and other AI assistants. They do much of the reading, math, coding, '
                'testing and writing. I’m still learning, so I keep asking, “How can I check this step myself?” '
                'My notes explain how to reproduce the results and which parts of the proofs Lean has checked.')
    else:
        intro = ('我是 Myles，在天普大学日本校区读计算机科学，今年大二。'
                 '平时用 Python 和 Java，正在找 AI 方向的实习和研究机会。')
        idea = ('起初，我想看看 AI 能不能帮我解一道矩阵乘法题。现在选题时，我还会想，这道题要是解出来了，'
                '对做 AI 的人有什么用？手头算力有限，我尤其喜欢那些几句话就能讲清楚、用笔记本就能验证的题。')
        work = ('我和 Codex 等 AI 助手一起选题。读论文、推导、编程、测试和写作，大半靠它们。'
                '我还在学，常追问「这一步我自己怎么验？」项目里有复现步骤，也标出了 Lean 验过的部分。')
    lead_alt = intro + ' AI for Math ↔ Math for AI. ' + idea
    body_alt = work + ' ' + JOKE
    bio = intro.replace('Myles', '<strong>Myles</strong>')
    bio = bio.replace('平时', '<br class="wide"/>平时')
    idea = idea.replace('I can test on my laptop.', '<span class="keep">I can test on my laptop.</span>')
    idea = idea.replace('现在选题', '<span class="together">现在选题</span>')
    work = work.replace('怎么验？', '<span class="keep">怎么验？</span>')
    content = f"""
<p>{bio}</p>
<div class="headline"><h2>AI for Math</h2>{ARCS}<h2>Math for AI</h2></div>
<p>{idea}</p>
<p>{work}</p>
<div class="joke"><i>I need someone to <b>Lean</b> on.</i></div>"""

    # A single column shares the space between paragraphs. Each pair is
    # (maximum page width, image height) for the app and web layouts.
    sizes = {
        'en': [(349, 628), (378, 550), (414, 514), (449, 493),
               (502, 476), (550, 456), (614, 421), (767, 357), (871, 464),
               (1011, 413), (1140, 365), (1240, 350), (None, 305)],
        'zh': [(349, 502), (378, 478), (414, 436), (449, 421),
               (614, 401), (767, 329), (871, 401),
               (1240, 329), (None, 282)]
    }
    alt = lead_alt + ' ' + body_alt
    lines = ['<picture>']
    for limit, height in sizes[lang]:
        src = save(f'story-{height}', lang, 'story', height, alt, content)
        lines.append('  '+night_source(src, '100%', limit))
        if limit:
            lines.append(f'  <source media="(max-width: {limit}px)" width="100%" srcset="{src}">')
        else:
            lines.append(f'  <img width="100%" src="{src}" alt="{escape(alt)}">')
    return '\n'.join(lines+['</picture>'])


def profile(lang):
    zh = lang == 'zh'

    def t(en, cn):
        return cn if zh else en

    def link(name, href, kind, width, height, alt, content):
        src = save(name, lang, kind, height, alt, content)
        length = f'{width}%' if isinstance(width, int) else width
        return anchor(href, src, length, alt)

    def words(long, short):
        return f'<span class="long">{long}</span><span class="short">{short}</span>'

    atlas = WEB+'atlas.html'+t('','?lang=zh')
    pins = atlas + t('?pins=1', '&amp;pins=1')
    live = t('Explore the white hole', '探索白洞')
    switch = t('中文', 'English')
    viewer = WEB + t('', '?lang=zh')
    nav = label('hole', lang, viewer, live, *t((168, 6, 137), (94, 11, 56)))
    nav += label('lang', lang, t('./README.zh.md', GIT), switch, *t((59, 12, 28), (82, 13, 44)))

    demo = t('47-second demo','47 秒演示')
    app = t('Offline Japanese flashcards that float over Android apps.',
            '安卓上的悬浮日语词卡，离线可用。')
    app_name = t('Cijian · 词间','词间 · Cijian')
    cijian = link('cijian',GIT+'/Cijian','app',75,78,app_name+'. '+app,
                  f'<div><b>{app_name}</b><span>{app}</span></div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',25,78,demo,
                   words(demo,t('47s demo','47 秒演示')) +
                   f'<span class="tiny">{t("Demo","演示")}</span>'
                   f'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">{arrow_path(1, 9)}</svg>')

    caption = t('I’m a Libra. Open the star map to see my pins.', '我是天秤座，点开星图就能看到我的置顶项目。')
    short = t('I’m a Libra. Tap the stars for my pins.', '我是天秤座，点开星图看我的置顶。')
    explore = t('Explore all projects','查看全部项目')
    # Two targets sit together on a wide display and wrap on phones.
    legend = link('caption',pins,'legend',t('332','340'),CAPTION_HEIGHT,caption,words(caption,short))
    legend += label('all', lang, atlas, explore, *t((154, 7, 125), (129, 12, 91)))

    essay = story(lang)
    title = t('My first pick · Difficulty <b>100/100</b>', '第一次就挑了道难度 <b>100/100</b> 的题')
    summary = title.replace('<b>', '').replace('</b>', '')
    small = t('First pick · Difficulty <b>100/100</b>', '第一题，难度 <b>100/100</b>')
    fold = save('first', lang, 'first', 26, summary, words(title, small))
    lts = label('lts', lang, 'https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0',
                'Left to Solve', 104, 5, 82)
    attempt = t('My attempt','我的尝试')
    log = label('attempt', lang, GIT+'/matmul-4x4-rank-41', attempt, *t((99, 5, 77), (80, 4, 60)))
    question = t(f'Can you multiply two 4×4 matrices over the rationals with just 47 multiplications? I picked this {lts} problem for my first serious try at AI for Math. I didn’t solve it. {log}',
                 f'在有理数上，两个 4×4 矩阵相乘，只用 47 次乘法够吗？这是我第一次正式尝试 AI for Math 时从 {lts} 挑的题。我没解出来。{log}')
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
<summary><picture>{night_source(fold, '91%')}<img align="absmiddle" width="91%" src="{fold}" alt="{summary}"></picture></summary>

{question}

</details>

<p>{cijian}</p>

<a href="{pins}">
  <picture>
    <source media="(max-width: 1023px)" srcset="{ORBIT}libra-horizon{suffix}.svg?v=libra5">
    <img width="100%" src="{ORBIT}libra{suffix}.svg?v=libra5" alt="{alt}">
  </picture>
</a>

<p align="center">{legend}</p>
"""


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for language, file in [('en','README.md'), ('zh','README.zh.md')]:
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
