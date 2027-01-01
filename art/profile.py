"""Generate the two profile READMEs and their responsive, static illustrations.

Run python art/profile.py from the repository after editing the copy below.
The illustrations use system fonts. No browser script or web fonts.
"""
import research
from constellation import band, icon, more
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
    common, rest = STYLE.split('/* links */')
    links, text = rest.split('/* essay */')
    essay, entry = text.split('/* research */')
    css = common + {'story': essay, 'bio': essay, 'research': entry}.get(kind, links)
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


def block(name, lang, kind, sizes, alt, content, href=None):
    """GitHub's desktop sidebar leaves less space just above 768px than below."""
    lines = ['<picture>']
    for limit, height in sizes:
        src = save(f'{name}-{height}', lang, kind, height, alt, content)
        lines.append('  '+night_source(src, '100%', limit))
        if limit:
            lines.append(f'  <source media="(max-width: {limit}px)" width="100%" srcset="{src}">')
        else:
            lines.append(f'  <img width="100%" src="{src}" alt="{escape(alt)}">')
    picture = '\n'.join(lines+['</picture>'])
    if href:
        picture = f'<a href="{href}">\n{picture}\n</a>'
    return f'<p>\n{picture}\n</p>'


def story(lang):
    zh = lang == 'zh'
    if zh:
        bio = ('我是 <strong>Myles</strong>，在天普大学日本校区<br class="tiny"/>'
               '<span class="keep">读计算机科学，</span>今年大二。<br class="tiny"/><br class="wide"/>'
               '平时用 Python 和 Java，<br class="tiny"/>正在找 AI 方向的实习和研究机会。')
        idea = ('有时我只有个模糊的想法，跟 Codex 聊过几轮，才知道自己想问的究竟是什么。'
                '有时我直接让它推荐几道题，再一起看看别人做到了哪一步，挑一道接着做。')
        work = ('我通常会同时跟进几道题，看进展再决定接下来试什么。查文献、做推导、写代码、跑实验和写文章，'
                '大多由 Codex 等 AI 助手完成。发布前，我也常让 AI 在另一个对话里单独复核一遍。')
        bio_sizes = [(406,101), (525,84), (582,81), (767,60), (871,84), (1240,62), (None,61)]
        note_sizes = [(340,384), (353,338), (378,322), (449,286), (529,281), (596,250),
                      (767,233), (871,266), (1116,235), (1240,206), (None,180)]
        phrases = ['聊过几轮，']
    else:
        bio = ('I’m <strong>Myles</strong>, a second-year <span class="cs-short">CS</span>'
               '<span class="cs-long">computer science</span> student '
               '<span class="campus">at Temple University, Japan Campus.</span> '
               '<span class="campus">I use Python</span> and Java, and I’m looking for AI internships '
               'and <span class="campus">research opportunities.</span>')
        idea = ('Sometimes I bring a rough idea to Codex and it takes a few conversations to work out what '
                'the question is. Other times I ask it to suggest a few problems. We look at what’s already '
                'been done before picking one.')
        work = ('I usually have a few projects going at once. Codex and other AI assistants do most of the '
                'reading, math, coding, experiments and writing. I decide what to try next and often ask AI '
                'to review the work in a separate chat before I publish it.')
        bio_sizes = [(353,141), (392,119), (510,104), (525,100), (767,81), (871,104), (1125,82), (None,57)]
        note_sizes = [(349,423), (385,381), (415,341), (507,327), (612,285), (767,249), (815,324),
                      (897,277), (1011,249), (1168,236), (1278,217), (None,195)]
        phrases = ['a separate chat.']
    bio_text = ET.fromstring('<p>'+bio.replace('<span class="cs-short">CS</span>', '')+'</p>')
    intro = block('bio', lang, 'bio', bio_sizes, ''.join(bio_text.itertext()), f'<p>{bio}</p>')
    note = f'<p>{idea}</p>\n<p>{work}</p>'
    for phrase in phrases:
        note = note.replace(phrase, f'<span class="keep">{phrase}</span>')
    note += '\n<div class="joke"><i>I need someone to <b>Lean</b> on.</i></div>'
    body = block('note', lang, 'story', note_sizes, f'{idea} {work} {JOKE}', note)
    return '\n\n'.join((intro, f'<p align="center">{field_links(lang)}</p>', body))


def gallery(lang):
    zh = lang == 'zh'
    title, label = ('研究展厅','动手试试') if zh else ('Research gallery','Explore')
    content = (f'<div class="headline"><b>{title}</b></div>'
               f'<div class="trail">{research.stream()}</div>'
               f'<div class="entry">{label}<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12">'
               f'{arrow_path(2,10)}</svg></div>')
    href = WEB + 'lab.html' + ('?lang=zh' if zh else '')
    return block('gallery', lang, 'research', [(None,60)], title+' · '+label, content, href)


def field_links(lang):
    """Keep four direct links legible while the full directory grows."""
    zh = lang == 'zh'
    suffix = '/.github/blob/main/profile/README.zh.md' if zh else ''
    labels = ('AI','计算机','数学','物理') if zh else ('AI','CS','Math','Physics')
    links = []
    for i,org in enumerate(('AI','CS','Math','Physics')):
        alt = ('AI 研究','计算机科学研究项目','数学研究项目','物理研究项目')[i] if zh else (
            'AI research','Computer science research','Math research','Physics research')[i]
        href = f'https://github.com/Myles-{org}-Research'+suffix
        art = band(i, labels[i], lang, alt)
        src = write_svg('orbit-'+org.lower(), lang, art)
        links.append(f'<a href="{href}"><img width="25%" align="absmiddle" src="{src}" alt="{alt}"></a>')
    title = '按领域浏览' if zh else 'Browse by field'
    src = write_svg('fields', lang, more(title, lang))
    href = WEB + 'atlas.html' + ('?lang=zh' if zh else '') + '#fields'
    return ''.join(links) + f'<a href="{href}"><img width="100%" align="absmiddle" src="{src}" alt="{title}"></a>'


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

    # The demo page owns the recording length. The video changes between releases.
    demo = t('Watch demo', '观看演示')
    app = t('Study Japanese on Android with floating flashcards that read examples aloud.',
            '在安卓上用悬浮词卡背日语单词、听例句。')
    app_name = t('Cijian · 词间','词间 · Cijian')
    compact = t('Floating Japanese flashcards with audio on Android.',
                '<i>安卓悬浮日语词卡，</i><i>能听发音和例句。</i>')
    description = f'<span class="full">{app}</span><span class="shorter">{compact}</span>'
    cijian = link('cijian',GIT+'/Cijian','app',75,78,app_name+'. '+app,
                  f'<div><b>{app_name}</b>{description}</div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',25,78,demo,
                   words(demo,t('Demo', '观看演示')) +
                   f'<span class="tiny">{t("Demo","演示")}</span>'
                   f'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">{arrow_path(1, 9)}</svg>')

    caption = t('I’m a Libra. Open the map for pinned projects.', '我是天秤座，点开星图就能看到我的置顶项目。')
    short = t('I’m a Libra. Tap the map for my pins.', '我是天秤座，点开星图看我的置顶。')
    explore = t('Explore all projects','查看全部项目')
    # Two targets sit together on a wide display and wrap on phones.
    legend = link('caption',pins,'legend',t('332','340'),CAPTION_HEIGHT,caption,words(caption,short))
    all_projects = label('all', lang, atlas+'#projects', explore, *t((154, 7, 125), (129, 12, 91)))
    legend += all_projects
    back = label('back', lang, t(GIT, GIT+'/Myles-Li/blob/main/README.zh.md'),
                 t('Profile','个人主页'), *t((76, 8, 43), (94, 11, 56)))
    other = t('./AI-Research.zh.md', './AI-Research.md')
    research.write(lang, back+anchor(other, f'./assets/profile/lang-link-{lang}.svg',
                                     t(59, 82), switch), all_projects)

    essay = story(lang)
    title = t('The matrix problem · Difficulty <b>100/100</b>', '最初那道矩阵题 · 难度 <b>100/100</b>')
    summary = title.replace('<b>', '').replace('</b>', '')
    small = t('The 4×4 matrix problem', '矩阵题 · 难度 <b>100/100</b>')
    fold = save('first', lang, 'first', 26, summary, words(title, small))
    lts = label('lts', lang, 'https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0',
                'Left to Solve', 104, 5, 82)
    attempt = t('My attempt','我的尝试')
    log = label('attempt', lang, 'https://github.com/Myles-Math-Research/matmul-4x4-rank-41',
                attempt, *t((99, 5, 77), (80, 4, 60)))
    question = t(f'Can you multiply two 4×4 matrices over the rationals with just 47 multiplications? For my first serious try at AI for Math, I picked a problem rated 100/100 for difficulty on {lts}. I didn’t solve it. {log}',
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

{gallery(lang)}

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
    icons = ROOT/'docs'/'fields'
    icons.mkdir(exist_ok=True)
    for index, field in enumerate(('ai', 'cs', 'math', 'physics')):
        (icons/f'{field}.svg').write_bytes(icon(index).encode('utf8'))
    for language, file in [('en','README.md'), ('zh','README.zh.md')]:
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
