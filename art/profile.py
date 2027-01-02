"""Generate the profile READMEs and their responsive, static illustrations.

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
EDITIONS = {'en': ('README.md', 'English', 62, 44),
            'zh': ('README.zh.md', '中文', 44, 28),
            'ja': ('README.ja.md', '日本語', 60, 42)}
JA_FONT = ('-apple-system, BlinkMacSystemFont, "Segoe UI", "Hiragino Sans", '
           '"Yu Gothic Medium", "Noto Sans JP", "Noto Sans CJK JP", Meiryo, sans-serif')
JA_CSS = (ART/'profile-ja.css').read_text(encoding='utf8')

def write_svg(name, lang, doc):
    path = OUT / f'{name}-{lang}.svg'
    if lang == 'ja':
        # Use Japanese glyph forms on multilingual systems, including the SVG labels.
        style = f'<style>svg[lang="ja"] text, foreignObject > div[lang="ja"] {{font-family:{JA_FONT}}}</style>'
        doc = doc.replace('</title>', '</title>'+style, 1)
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
    if lang == 'ja':
        css += JA_CSS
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


def anchor(href, src, length, alt, inline=False, narrow=None):
    align = ' align="absmiddle"' if inline else ''
    options = ''
    if narrow:
        # Let each SVG supply its own width. On narrow screens the shorter label
        # keeps both language switches on the same line as the white hole.
        small, width, limit = narrow
        options = (night_source(small, width, limit) +
                   f'<source media="(max-width: {limit}px)" width="{width}" srcset="{small}">')
    image = f'<img{align} width="{length}" src="{src}" alt="{escape(alt)}">'
    return f'<a href="{href}"><picture>{options}{night_source(src, length)}{image}</picture></a>'


def arrow_path(x, y):
    return (f'<path d="M{x} {y}l8-8m-6 0h6v6" stroke="var(--warm)" fill="none" '
            'stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>')


def label_svg(name, lang, text, width, left, advance):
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
    switch = name == 'switch'
    if left < 4 or (left + advance if switch else arrow + 8) > width - 4:
        raise ValueError(f'{name}-{lang} needs more space at the edges')
    line = ''
    if name == 'lang' or switch:
        line = '<path d="M.5 5v15" stroke="var(--line)"/>'
    if inline:
        line = f'<path d="M0 21.5h{width}" stroke="var(--line)"/>'
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" id="night" lang="{lang}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>{escape(text)}</title>
<style>{THEME}{LABELS}</style>
{line}
<text x="{left}" y="{baseline}" font-size="{size}" textLength="{advance}" lengthAdjust="spacingAndGlyphs">{escape(text)}</text>
{'' if switch else arrow_path(arrow, baseline-2)}
</svg>
"""
    return write_svg(name+'-link', lang, doc)


def label(name, lang, href, text, width, left, advance, narrow=None):
    src = label_svg(name, lang, text, width, left, advance)
    return anchor(href, src, width, text, name in ('lts', 'attempt'), narrow)


def navigation(lang, viewer):
    if lang == 'en':
        compact = label_svg('compact', lang, 'White hole', 98, 6, 70)
        nav = label('hole', lang, viewer, 'Explore the white hole', 168, 6, 137,
                    narrow=(compact, 98, 383))
    elif lang == 'zh':
        nav = label('hole', lang, viewer, '探索白洞', 94, 11, 56)
    else:
        nav = label('hole', lang, viewer, 'ホワイトホール', 116, 4, 92)
    for code, (file, name, width, advance) in EDITIONS.items():
        if code != lang:
            nav += label('switch', code, GIT if code == 'en' else './'+file,
                         name, width, (width-advance)//2, advance)
    return nav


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
    if lang == 'ja':
        bio = ('<strong>Myles</strong> です。テンプル大学ジャパンキャンパスの<span class="keep">2年生</span>で、'
               'コンピュータサイエンスを専攻しています。<br class="sentence"/>普段は Python と Java を使っています。'
               '<span class="keep">AI 分野</span>でのインターンシップや研究の機会を<span class="keep">探しています。</span>')
        idea = ('ぼんやりしたアイデアを Codex に話して、何度かやり取りするうちに、'
                'ようやく自分が何を知りたいのか分かることがあります。先にいくつか問題を提案してもらい、'
                '一緒に先行研究を調べてから一つ選ぶこともあります。')
        work = ('普段は複数のテーマを並行して進め、途中の結果を見ながら次に試すことを決めます。'
                '文献調査や数式の導出、実装、実験、執筆の多くは Codex などの AI に任せています。'
                '公開前には、別のチャットで AI にもう一度確認してもらうこともよくあります。')
        bio_sizes = [(355,179), (406,154), (490,140), (618,113), (767,92),
                     (893,113), (1249,92), (None,63)]
        note_sizes = [(334,490), (366,417), (411,369), (479,344), (516,317), (568,291),
                      (767,264), (790,317), (845,291), (1112,264), (1310,229), (None,201)]
        phrases = []
    elif zh:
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
    title, label = {'en': ('Research gallery','Explore'), 'zh': ('研究展厅','动手试试'),
                    'ja': ('研究ギャラリー','試してみる')}[lang]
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
    labels = {'en': ('AI','CS','Math','Physics'), 'zh': ('AI','计算机','数学','物理'),
              'ja': ('AI','CS','数学','物理')}[lang]
    names = {'en': ('AI research','Computer science research','Math research','Physics research'),
             'zh': ('AI 研究','计算机科学研究项目','数学研究项目','物理研究项目'),
             'ja': ('人工知能の研究','コンピュータサイエンスの研究','数学の研究','物理学の研究')}[lang]
    links = []
    for i,org in enumerate(('AI','CS','Math','Physics')):
        alt = names[i]
        href = f'https://github.com/Myles-{org}-Research'+suffix
        art = band(i, labels[i], lang, alt)
        src = write_svg('orbit-'+org.lower(), lang, art)
        links.append(f'<a href="{href}"><img width="25%" align="absmiddle" src="{src}" alt="{alt}"></a>')
    title = {'en':'Browse by field', 'zh':'按领域浏览', 'ja':'分野別に見る'}[lang]
    src = write_svg('fields', lang, more(title, lang))
    href = WEB + 'atlas.html' + ('?lang=zh' if zh else '') + '#fields'
    return ''.join(links) + f'<a href="{href}"><img width="100%" align="absmiddle" src="{src}" alt="{title}"></a>'


def profile(lang):
    zh = lang == 'zh'

    def t(en, cn, ja):
        return {'en':en, 'zh':cn, 'ja':ja}[lang]

    def link(name, href, kind, width, height, alt, content):
        src = save(name, lang, kind, height, alt, content)
        length = f'{width}%' if isinstance(width, int) else width
        return anchor(href, src, length, alt)

    def words(long, short):
        return f'<span class="long">{long}</span><span class="short">{short}</span>'

    # The interactive site currently serves English and Chinese.
    query = '?lang=zh' if zh else ''
    atlas = WEB+'atlas.html'+query
    pins = atlas + ('&amp;pins=1' if zh else '?pins=1')
    viewer = WEB + query
    nav = navigation(lang, viewer)

    # The demo page owns the recording length. The video changes between releases.
    demo = t('Watch demo', '观看演示', 'デモを見る')
    app = t('Study Japanese on Android with floating flashcards that read examples aloud.',
            '在安卓上用悬浮词卡背日语单词、听例句。',
            'ほかのアプリに重ねて使える Android 用の日本語単語帳。例文の読み上げにも対応しています。')
    app_name = t('Cijian · 词间','词间 · Cijian','Cijian · 词间')
    compact = t('Floating Japanese flashcards with audio on Android.',
                '<i>安卓悬浮日语词卡，</i><i>能听发音和例句。</i>',
                '<i>Android 用の</i><i>音声付き日本語単語帳。</i>')
    description = f'<span class="full">{app}</span><span class="shorter">{compact}</span>'
    cijian = link('cijian',GIT+'/Cijian','app',75,78,app_name+'. '+app,
                  f'<div><b>{app_name}</b>{description}</div>')
    cijian += link('demo','https://myles-li.github.io/Cijian/','demo',25,78,demo,
                   words(demo,t('Demo', '观看演示', 'デモ')) +
                   f'<span class="tiny">{t("Demo","演示","デモ")}</span>'
                   f'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">{arrow_path(1, 9)}</svg>')

    caption = t('I’m a Libra. Open the map for pinned projects.', '我是天秤座，点开星图就能看到我的置顶项目。',
                '私の星座は天秤座。明るい星がピン留めしたプロジェクトです。')
    short = t('I’m a Libra. Tap the map for my pins.', '我是天秤座，点开星图看我的置顶。',
              '私は天秤座。明るい星がピン留めしたプロジェクトです。')
    explore = t('Explore all projects','查看全部项目', 'すべてのプロジェクト')
    # Two targets sit together on a wide display and wrap on phones.
    legend = link('caption',pins,'legend',t('332','340','464'),CAPTION_HEIGHT,caption,words(caption,short))
    all_projects = label('all', lang, atlas+'#projects', explore, *t((154, 7, 125), (129, 12, 91), (181, 8, 150)))
    legend += all_projects
    if lang in ('en','zh'):
        back = label('back', lang, GIT+'/Myles-Li/blob/main/README.zh.md' if zh else GIT,
                     '个人主页' if zh else 'Profile', *((94, 11, 56) if zh else (76, 8, 43)))
        other = './AI-Research.md' if zh else './AI-Research.zh.md'
        switch = label('lang', lang, other, 'English' if zh else '中文',
                       *((82, 13, 44) if zh else (59, 12, 28)))
        research.write(lang, back+switch, all_projects)

    essay = story(lang)
    title = t('The matrix problem · Difficulty <b>100/100</b>', '最初那道矩阵题 · 难度 <b>100/100</b>',
              '最初に挑んだ行列の問題 · 難易度 <b>100/100</b>')
    summary = title.replace('<b>', '').replace('</b>', '')
    small = t('The 4×4 matrix problem', '矩阵题 · 难度 <b>100/100</b>', '行列の問題 · 難易度 <b>100/100</b>')
    fold = save('first', lang, 'first', 26, summary, words(title, small))
    lts = label('lts', lang, 'https://lefttosolve.com/p/aist-rank-4x4-matrix-multiplication-char0',
                'Left to Solve', 104, 5, 82)
    attempt = t('My attempt','我的尝试','取り組みの記録')
    log = label('attempt', lang, 'https://github.com/Myles-Math-Research/matmul-4x4-rank-41',
                attempt, *t((99, 5, 77), (80, 4, 60), (129, 5, 105)))
    question = t(f'Can you multiply two 4×4 matrices over the rationals with just 47 multiplications? For my first serious try at AI for Math, I picked a problem rated 100/100 for difficulty on {lts}. I didn’t solve it. {log}',
                 f'在有理数上，两个 4×4 矩阵相乘，只用 47 次乘法够吗？这是我第一次正式尝试 AI for Math 时从 {lts} 挑的题。我没解出来。{log}',
                 f'成分がすべて有理数の 4×4 行列を二つ掛け合わせるとき、乗算は47回で足りるでしょうか。'
                 f'AI for Math に初めて本格的に取り組んだとき、{lts} で選んだのが難易度 100/100 のこの問題です。'
                 f'解決には至りませんでした。{log}')
    suffix = t('','-zh','-ja')
    alt = t('Libra · Explore pinned projects, stars received, and eight weeks of daily contributions.',
            '天秤座 · 打开星图，查看置顶项目、收到的星标和近八周的每日贡献。',
            '天秤座の星図を開く。ピン留めしたプロジェクト、獲得したスター、過去8週間の日別のコントリビューション。')
    hero = t('Myles · Open the interactive white hole','Myles · 打开交互白洞','Myles · ホワイトホールを操作する')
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
    for language, (file, *_) in EDITIONS.items():
        (ROOT/file).write_bytes(profile(language).encode('utf8'))
