"""Set the profile's large-print introduction from the native text in each README.

Run with python art/intro.py and Pillow with WOFF2 support after changing the bio.
Each visitor receives one static SVG with its font embedded.
"""
from base64 import b64encode
from html import escape
from pathlib import Path
import re

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'docs' / 'SourceSerif4.woff2'
# Once GitHub switches to two columns at 768px the profile loses the sidebar width.
PHONE = [(383,290),(431,334),(494,384),(597,454),(700,565)]
WIDE = [(767,665),(786,384),(876,454),(967,565),(1125,665),(1209,762),(None,846)]


def wrap(text, size, width):
    """Balance lines, preferring breaks at the end of phrases."""
    font = ImageFont.truetype(str(FONT), 1000)
    # Non-Latin letters and CJK punctuation use a full em in the fallback font.
    glyph = {c: (font.getlength(c)/1000 if ord(c)<256 or c in '“”’' else 1) for c in text}
    # Keep names and short phrases together when a small screen forces a break.
    groups = ('日本校区|计算机科学|数学题|讲明白|这个结果|查文献|写代码|做实验|'
              '怎么验|数学洞察|普通电脑|的方式|自己|验证答案|哪些部分|项目的说明')
    tokens = re.findall(rf'[「“]?(?:{groups}|[a-zA-Z0-9’\xa0]+|[^\s])[’”」。？！，、,.?]* *',text)
    assert ''.join(tokens)==text, text
    widths = [size*sum(glyph[c] for c in t) for t in tokens]
    limit = width*.97 - 4  # Allow for differences in system font metrics.
    best = {len(tokens): (0, [])}
    for i in reversed(range(len(tokens))):
        line_width = 0
        options = []
        for j in range(i,len(tokens)):
            line_width += widths[j]
            if line_width > limit:
                break
            tail_cost,rest = best[j+1]
            line = ''.join(tokens[i:j+1]).rstrip(' ')
            gap = 1 - line_width/limit
            cost = 1 + gap**2 * (1 if rest else .5)
            if rest and line.endswith(('.',',','?','。','，','、','？','」','”')):
                cost -= .105
            options.append((cost+tail_cost,[line]+rest))
        if not options:
            raise ValueError(f'Word too wide at {width}px: {tokens[i]}')
        best[i] = min(options)
    return best[0][1]


def layout(copy, width, zh, phone):
    size = 16 if phone else (19 if not zh and width >= 600 else 18)
    heading = 22 if width < 454 else (24 if phone else 27)
    body = []
    y = 0
    for block in copy.strip().split('\n\n'):
        main, question = block.startswith('## '),block.startswith('### ')
        words = block.lstrip('# ').replace('**','')
        pt = heading if main else size+3 if question else size
        y += (24 if main else 13) if y else 0
        lines = wrap(words,pt,width)
        for line in lines:
            ink = ' class="question"' if question else ' class="head"' if main else ''
            body.append(f'<text x="1" y="{y+pt+2}" font-size="{pt}"{ink}>{escape(line)}</text>')
            y += round(pt*(1.52 if zh else 1.44))
    y += 12
    data = b64encode(FONT.read_bytes()).decode()
    license = escape((ROOT/'docs/OFL-SourceSerif4.txt').read_text(encoding='utf8'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y}" viewBox="0 0 {width} {y}" role="img">
<title>Myles · AI for Math ↔ Math for AI</title>
<metadata>{license}</metadata>
<style>
@font-face{{font-family:SourceSerif;src:url(data:font/woff2;base64,{data}) format('woff2')}}
text{{font-family:SourceSerif,Georgia,'Songti SC','Noto Serif CJK SC',SimSun,serif;fill:#222933}}
.head{{fill:#111920;stroke:#111920;stroke-width:.25}}
.question{{fill:#194c78}}
@media(prefers-color-scheme:dark){{
text{{fill:#e3e8ef}}.head{{fill:#f3f6fa;stroke:#f3f6fa}}.question{{fill:#bcd9f6}}
}}
</style>
'''+'\n'.join(body)+'\n</svg>\n'


def build(zh):
    page = ROOT / ('README.zh.md' if zh else 'README.md')
    source = page.read_text(encoding='utf8')
    start, end = '<!-- large print -->','<!-- /large print -->'
    opening, closing = '<!-- introduction -->','<!-- /introduction -->'
    markers = (start, end, opening, closing)
    if any(source.count(tag)!=1 for tag in markers) or sorted(markers,key=source.index)!=list(markers):
        raise ValueError(f'Check the introduction markers in {page}')
    copy = source.split(opening)[1].split(closing)[0].strip()
    name = 'zh' if zh else 'en'
    alt = 'Myles · 自我介绍和研究兴趣，纯文字版见下方' if zh else 'Myles · About me and my research interests. Text version below.'
    lines = ['<picture>']
    rendered = set()
    # Some desktop sidebars leave as little room as a phone. Keep their sizes independent.
    for limit, width in PHONE + WIDE:
        phone = (limit, width) in PHONE
        prefix = name+'-phone' if phone else name
        src = f'./assets/intro/{prefix}-{width}.svg'
        if limit:
            lines.append(f'  <source media="(max-width: {limit}px)" srcset="{src}">')
        else:
            lines.append(f'  <img src="{src}" alt="{alt}">')
        if src in rendered:
            continue
        rendered.add(src)
        target = ROOT / src
        target.parent.mkdir(exist_ok=True)
        target.write_text(layout(copy,width,zh,phone),encoding='utf8')
    lines.append('</picture>')
    article = '\n'.join(lines)
    page.write_text(source.split(start)[0]+start+'\n'+article+'\n'+end+source.split(end)[1],encoding='utf8')


if __name__ == '__main__':
    build(False)
    build(True)
