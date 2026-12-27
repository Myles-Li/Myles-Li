"""Rebuild the small Chinese label subset with fonttools and brotli.

Pass the path to Noto Serif SC 2.02 (variable TTF). The scheduled
refresh uses the checked-in WOFF2 and needs neither Python dependency.
"""
from pathlib import Path
import sys
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib import TTFont

TARGET = Path(__file__).resolve().parents[1] / 'docs'
CHARS = ('词间矩阵乘法合并采样部署首符号记忆黑洞阴影猜想'
         '天秤座项目收到个星标查看置顶近周贡献次最长连续天月日'
         '最近八活跃共连续纪录记录公开收藏点亮中文名称星图探索项目集')

def build(path):
    font = TTFont(path, recalcTimestamp=False)
    if font['name'].getDebugName(1) != 'Noto Serif SC':
        raise ValueError('Expected Noto Serif SC')
    options = subset.Options()
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    options.hinting = False
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(text=CHARS)
    subsetter.subset(font)
    instantiateVariableFont(font, {'wght': 520}, inplace=True)
    assert set(map(ord, CHARS)) <= set(font.getBestCmap())
    for record in font['name'].names:
        if record.nameID in (1, 3, 4, 6):
            record.string = 'LibraCaption'.encode(record.getEncoding())
    font.flavor = 'woff2'
    font.save(TARGET/'LibraCaption.woff2')


if __name__ == '__main__':
    build(sys.argv[1])
