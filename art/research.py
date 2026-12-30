"""Build the two GitHub-native research indexes from the atlas' public project list.

Edit docs/projects.json when adding a study. Run python -B art/profile.py.
The atlas can still list newer repositories before they have editorial metadata.
"""
import json
import math
import random
from html import escape
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
GIT = 'https://github.com/Myles-AI-Research'
TOPICS = {
    'memory': ('Model architecture and memory', '模型架构与记忆'),
    'training': ('Training and parameter updates', '训练与参数更新'),
    'inference': ('Inference and deployment', '推理与部署'),
    'verification': ('Verification and distillation', '核验与蒸馏'),
    'decisions': ('Information and decisions', '信息与决策'),
}
STUDIES = json.loads((ROOT/'docs/projects.json').read_text(encoding='utf8'))
GROUPS = {key: [n for n, item in STUDIES.items() if item['topic'] == key] for key in TOPICS}
COUNT = sum(map(len, GROUPS.values()))


def stream(banner=False):
    """Five paths. Each point on a path represents one study in that section."""
    # Keep the paths unlabelled so the image also works in narrow READMEs.
    w, h = (578, 145) if banner else (420, 78)
    color = ['#81b2ff', '#b3e0ff', '#d6e1ff', '#ffcfaa', '#ffa572']
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           'preserveAspectRatio="none" aria-hidden="true" fill="none">',
           '<defs><linearGradient id="thread">'
           '<stop stop-color="#72a1ed" stop-opacity="0"/>'
           '<stop offset=".25" stop-color="#87bfff"/>'
           '<stop offset=".52" stop-color="#ccdfff"/>'
           '<stop offset=".74" stop-color="#ffc394"/>'
           '<stop offset="1" stop-color="#e79b71" stop-opacity="0"/>'
           '</linearGradient>']
    for i, c in enumerate(color):
        out.append(f'<radialGradient id="glow{i}">'
                   f'<stop stop-color="{c}"/><stop offset=".28" stop-color="{c}" stop-opacity=".42"/>'
                   f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    out.append('</defs>')
    points = []
    for i, names in enumerate(GROUPS.values()):
        # Interpolate the light points directly on the paths.
        def point(t):
            a = math.sin(math.pi*(2.08*t - .34 + i*.121))
            b = math.sin(math.pi*(t*3.6 - .05 + i*.18))
            return (w*t, h*(.52 + .254*a + .080*b - .017*(i-2)))

        d = 'M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in (point(k/64) for k in range(65)))
        out.append(f'<path d="{d}" stroke="url(#thread)" stroke-width="{1.5 if banner else .9}" '
                   f'opacity="{.85 if i in (1,3) else .60}"/>')
        if banner:
            out.append(f'<path d="{d}" stroke="url(#thread)" stroke-width="14" opacity=".035"/>')
        for j in range(len(names)):
            t = .07 + .86*(j+.21+(.43*i) % .67)/len(names)
            x,y = point(t)
            bright = (i,j) in ((0,1), (3,2))
            r = (1.8 if bright else 1.12+.27*math.sin(j+i*4))*(1.46 if banner else 1)
            halo = r*(9 if bright else 5.6)
            points.append(f'<g transform="translate({x:.1f} {y:.1f})">'
                          f'<circle r="{halo:.1f}" fill="url(#glow{i})"/>'
                          f'<circle r="{r+.32:.2f}" fill="{color[i]}"/>'
                          f'<circle class="core" r="{r*.76:.2f}" fill="#fff"/>')
            if bright:
                points.append(f'<path class="core" transform="scale({r:.2f})" fill="#fff" opacity=".94" '
                              'd="M-8 0Q0 -.25 0 -5Q.25 0 8 0Q.21 .23 0 5Q-.25 0 -8 0"/>')
            points.append('</g>')
    return ''.join(out+points+['</svg>'])


def links(name, lang, *, example=False):
    item = STUDIES[name]
    repo = GIT+'/'+quote(name)
    files = [f'[{label}]({repo}/blob/main/{quote(item[key])})'
             for key, label in [('pdf','PDF'), ('lean','Lean')] if item.get(key)]
    if example:
        code = '查看测试代码' if lang == 'zh' else 'Try one row'
        repo += '#try-one-row'
    else:
        code = '仓库' if lang == 'zh' else 'Repo'
    return item[lang], f'[{code}]({repo}) · ' + ' · '.join(files)


def cover(lang, small):
    """Keep the wordmark legible on phones. Draw the same five paths in both sizes."""
    width, height = (720, 192) if small else (1200, 204)
    start, margin = (302, 35) if small else (450, 64)
    span = width - start + 12
    zh = lang == 'zh'
    title = 'AI 研究' if zh else 'AI Research'
    size = (51 if zh else 43) if small else (64 if zh else 58)
    rng = random.Random(43)
    # A fixed seed keeps the lights in place across the two language editions.
    sky = []
    for _ in range(135 if small else 220):
        x = rng.uniform(0,width)
        y = rng.uniform(0,height)
        alpha = rng.uniform(.12,.75) * min(1,x/start)
        sky.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.choice([.6,.7,.8,1,1.3])}" '
                   f'fill="#c8dfff" opacity="{alpha:.2f}"/>')
    ribbon = stream(True).replace('<svg ',f'<svg x="{start}" y="18" '
                                  f'width="{span}" height="{height-36}" ',1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" lang="{lang}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>Myles · {title}</title>
<defs>
  <radialGradient id="sky" cx=".65" cy=".56" r=".64">
    <stop stop-color="#142745"/><stop offset=".54" stop-color="#090f1d"/><stop offset="1" stop-color="#03050c"/>
  </radialGradient>
</defs>
<rect width="100%" height="100%" fill="url(#sky)"/>
{''.join(sky)}
{ribbon}
<g font-family="'Segoe UI Light','Helvetica Neue','PingFang SC','Microsoft YaHei UI',sans-serif" font-weight="300">
<text x="{margin+2}" y="67" font-size="{22 if small else 24}" letter-spacing="7" fill="#bacfe9">MYLES</text>
<text x="{margin}" y="{135 if small else 146}" font-size="{size}" letter-spacing="{4 if zh else 0}" fill="#f5f8ff">{title}</text>
</g>
</svg>
"""


def index(lang, nav, all_projects):
    zh = lang == 'zh'
    def t(en, cn):
        return cn if zh else en

    name = 'attention-visibility'
    _, demo = links(name, lang, example=True)
    lead = t('Which position did attention miss?', '注意力漏看了哪里？')
    text = t('A model should see a known interval of text. If one position is missing or added, '
             'can we find it among 65,536 positions from just 11 numbers?\n\n'
             'In this test, yes. We give each position a code and set the attention scores to zero. '
             'The output is then an average. If numerical error is small enough, the difference '
             'from the expected average identifies the position.',
             '在 65,536 个位置里，模型多看或漏看了一个。只读输出里的 11 个数，能找出是哪一个吗？\n\n'
             '在这个测试里可以。我们事先知道哪一段应该可见。给每个位置编上码，再把注意力分数设为零，'
             '输出就是可见位置的编码均值。只要数值误差足够小，比较实际均值和预期均值就能定位。')
    suffix = '-zh' if zh else ''
    rows = [
        f'<picture>\n  <source media="(max-width: 740px)" srcset="./assets/profile/research-sky-small{suffix}.svg">\n'
        f'  <img width="100%" src="./assets/profile/research-sky{suffix}.svg" alt="Myles · {t("AI Research", "AI 研究")}">\n</picture>',
        f'<p align="center">{nav}</p>',
        f'### {lead}', text,
        demo,
        t(f'## {COUNT} research questions', f'## {COUNT} 个研究问题')
    ]
    for key, names in GROUPS.items():
        label = escape(TOPICS[key][int(zh)])
        questions = []
        for name in names:
            question, files = links(name, lang)
            questions.append(f'- {question}<br>\n  {files}')
        rows += [f'<details>\n<summary><strong>{label}</strong> · {len(names)}</summary>',
                 '\n\n'.join(questions), '</details>']
    rows.append(t('I work with Codex and other AI assistants on the math, code and writing. '
                  'The Lean links go to individual proof files. Each repository explains what was verified.',
                  '推导、编程和写作都有 Codex 等 AI 助手参与。Lean 链接指向具体的证明文件，'
                  '核验范围见各项目的说明。'))
    rows.append(f'<p align="center">{all_projects}</p>')
    return '\n\n'.join(rows)+'\n'


def write(lang, nav, all_projects):
    for size in ('small', 'wide'):
        art = cover(lang, size == 'small')
        ElementTree.fromstring(art)
        suffix = ('-small' if size == 'small' else '') + ('-zh' if lang == 'zh' else '')
        (ROOT/f'assets/profile/research-sky{suffix}.svg').write_bytes(art.encode('utf8'))
    filename = 'AI-Research.zh.md' if lang == 'zh' else 'AI-Research.md'
    (ROOT/filename).write_bytes(index(lang, nav, all_projects).encode('utf8'))
