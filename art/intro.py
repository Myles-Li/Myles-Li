"""Set the profile's large-print introduction from the native text in each README.

Run with python art/intro.py and Pillow with WOFF2 support after changing the bio.
Each visitor receives one static SVG with its font embedded.
"""
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
import re

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'docs' / 'SourceSerif4.woff2'
# Once GitHub switches to two columns at 768px the profile loses the sidebar width.
PHONE = [350,383,431,494,597,700]
WIDE = [(767,665),(786,384),(876,454),(967,565),(1125,665),(1209,762),(None,846)]


@lru_cache(maxsize=1)
def metrics():
    return ImageFont.truetype(str(FONT), 1000)


@lru_cache(maxsize=None)
def advance(c):
    # Non-Latin letters and CJK punctuation use a full em in the fallback font.
    return metrics().getlength(c)/1000 if ord(c)<256 or c in '“”’' else 1


def wrap(text, size, width, phone=False):
    """Balance lines, preferring breaks at the end of phrases."""
    # Keep names and short phrases together when a small screen forces a break.
    groups = ('日本校区|计算机科学|数学题|讲明白|这个结果|查文献|写代码|做实验|'
              '怎么验|数学洞察|普通电脑|的方式|自己|验证答案|哪些部分|项目的说明')
    if phone:
        groups += '|相关|现在|真正|跟着学|写作|说明里|反过来|更常|实习|方式|天普大学'
    tokens = re.findall(rf'[「“]?(?:{groups}|[a-zA-Z0-9’\xa0]+|[^\s])[’”」。？！，、,.?]* *',text)
    assert ''.join(tokens)==text, text
    widths = [size*sum(advance(c) for c in t) for t in tokens]
    limit = width*.97 - 4  # Allow for differences in system font metrics.
    if phone:
        limit = width - (8 if any(ord(c)>0x3000 for c in text) else 4)
    best = {len(tokens): (0, [])}
    for i in reversed(range(len(tokens))):
        line_width = 0
        options = []
        for j in range(i,len(tokens)):
            line_width += widths[j]
            used = line_width
            if phone and tokens[j].endswith(' '):
                used -= size*advance(' ')
            if used > limit:
                break
            tail_cost,rest = best[j+1]
            line = ''.join(tokens[i:j+1]).rstrip(' ')
            gap = 1 - used/limit
            cost = 1 + gap**2 * (1 if rest else .5)
            if phone:
                # Let each line fill naturally. Penalize a lonely last word, not a short final line.
                cost = 1 + (gap**2 if rest else max(0, gap-.76))
                if rest and line.endswith(('. I', ', I',' “How')):
                    cost += .012
            elif rest and line.endswith(('.',',','?','。','，','、','？','」','”')):
                cost -= .105
            options.append((cost+tail_cost,[line]+rest))
        if not options:
            raise ValueError(f'Word too wide at {width}px: {tokens[i]}')
        best[i] = min(options)
    return best[0][1]


def typeset(copy, width, zh, phone, heading=None):
    size = 16 if phone else (19 if not zh and width >= 600 else 18)
    heading = heading or (22 if width < 454 else 27)
    body = []
    y = 0
    for block in copy.strip().split('\n\n'):
        main, question = block.startswith('## '),block.startswith('### ')
        words = block.lstrip('# ').replace('**','')
        pt = heading if main else size+3 if question else size
        y += (24 if main else 13) if y else 0
        lines = wrap(words,pt,width,phone)
        for line in lines:
            ink = ' class="question"' if question else ' class="head"' if main else ''
            body.append((y+pt+2,pt,ink,line))
            y += round(pt*(1.52 if zh else 1.44))
    return y+12, body


def rows(body):
    return '\n'.join(f'<text x="1" y="{y}" font-size="{pt}"{ink}>{escape(line)}</text>'
                     for y,pt,ink,line in body)


def layout(copy, width, zh, phone):
    css = ''
    if phone:
        size, body, css = phone_layout(copy, width, zh)
    else:
        height, lines = typeset(copy,width,zh,False)
        size = f'width="{width}" height="{height}" viewBox="0 0 {width} {height}"'
        body = rows(lines)
    data = b64encode(FONT.read_bytes()).decode()
    license = escape((ROOT/'docs/OFL-SourceSerif4.txt').read_text(encoding='utf8'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" {size} role="img">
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
{css}</style>
{body}
</svg>
'''


def phone_layout(copy, limit, zh):
    # A phone WebView can give the README its entire viewport. The mobile website
    # can spend 82px on gutters and borders. Choose rows by the *image's* width.
    first = PHONE.index(limit)
    minimum = PHONE[first-1]+1-82 if first else 238
    variants = []
    for width in range(minimum,limit+1,8):
        height, text = typeset(copy,width,zh,True,22 if limit<=494 else 24)
        if not variants or variants[-1][2]!=text:
            variants.append((width,height,text))

    # Without a viewBox, 16px stays 16px. Only vertical spacing varies between
    # reflows so that the same image height works with and without the gutters.
    height = max(round(max(v[1] for v in variants)*.86),min(v[1] for v in variants))
    sizes = f'width="100%" height="{height}"'
    css, body = [], []
    for i,(minimum,h,text) in enumerate(variants):
        if i:
            css.append(f'@media(min-width:{minimum}px){{#w{i-1}{{display:none}}#w{i}{{display:inline}}}}')
        hidden = ' display="none"' if i else ''
        # Keep the first baseline stable at all widths.
        scale = (height-30)/(h-30)
        fitted = [(round(18+(y-18)*scale),pt,ink,line) for y,pt,ink,line in text]
        body.append(f'<g id="w{i}"{hidden}>\n{rows(fitted)}\n</g>')
    return sizes, '\n'.join(body), '\n'.join(css)+'\n'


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
    for limit, width in [(w,w) for w in PHONE] + WIDE:
        phone = limit in PHONE
        prefix = name+'-phone' if phone else name
        src = f'./assets/intro/{prefix}-{width}.svg'
        if limit:
            attr = ' width="100%"' if phone else ''
            lines.append(f'  <source media="(max-width: {limit}px)"{attr} srcset="{src}">')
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
