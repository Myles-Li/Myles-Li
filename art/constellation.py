"""Featured organizations share a sky. The field browser can grow independently."""
from math import cos, pi, sin
from random import Random


def path(points, color, width=1, opacity=1):
    d = 'M' + ' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}" opacity="{opacity}" fill="none" stroke-linecap="round"/>'


def emblem(index):
    blue, gold, white = '#99d4ff', '#ffc181', '#f9fdff'
    def star(x, y, c, r=1):
        return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>'
    out = []
    if index == 0:
        # A tapered matrix. Its warm diagonal resolves into two paths.
        for col in range(-3, 4):
            for row in range(-3, 4):
                x = col*(5.45+.08*row*row)
                y = row*(5.1+.11*col*col)
                hot = row == col
                color = white if not row and not col else (gold if col > 0 else blue)
                size = 4.6 if hot else 4.05
                alpha = max(.26, 1 - .075*(4-abs(col))**2 + .09*abs(row))
                out.append(f'<rect x="{x-size/2:.2f}" y="{y-size/2:.2f}" width="{size}" height="{size}" rx=".55" fill="{color}" opacity="{1 if hot else alpha:.2f}"/>')
    if index == 1:
        # Crossed butterfly links with shared endpoints.
        for side, color in ((-1,blue),(1,gold)):
            for j in range(7):
                u = .54+.078*j
                out.append(f'<path fill="none" stroke="{color}" stroke-width="{.65 if j!=6 else 1.2}" opacity="{.38+.09*j:.2f}" d="M0 0 C{side*24*u:.2f} -45 {side*38*u:.2f} -9 0 0 C{side*28*u:.2f} 31 {side*30*u:.2f} 3 0 0"/>')
            for j in range(-2,3):
                out.append(path([(side*15, j*5),(0, 0)], color, .56, .76))
                out.append(star(side*15, j*5, white, .94))
            for x,y in ((18,-16),(14,13),(8,-9),(8,6)):
                out.append(star(side*x,y,white,.86))
        out.append(star(0,0,white,2))
        return '<g transform="rotate(-12)">'+''.join(out)+'</g>'
    if index == 2:
        # Project a (2,3) trefoil. Continuous paths prevent pinholes at joins.
        def knot(t):
            r = 13.25+8.1*cos(3*t)
            return r*cos(2*t),r*sin(2*t)
        for i in (1,3,5,0,2,4):
            arc = [knot((i+j/48)*pi/3) for j in range(49)]
            out.append(path(arc[3:-3], '#020916', 6.4))
            out.append(path(arc, [blue,white,gold][i//2], 3.35))
            out.append(path([(x*.948,y*.948) for x,y in arc], '#131b3f', .8, .76))
        return '<g transform="rotate(-78)">'+''.join(out)+'</g>'
    if index == 3:
        out.append('<circle r="16" fill="#03060b" stroke="url(#wave)" stroke-width="1.6"/>')
        for i in range(4):
            out.append(f'<ellipse rx="{22+i}" ry="{4.1+i*.97}" fill="none" stroke="url(#wave)" opacity="{.95-.2*i:.2f}" stroke-width="1.2"/>')
        out.append('<path fill="#03060b" stroke="url(#wave)" d="M-13 0a13 13 0 0 1 26 0" stroke-width="1.5"/>')
        out.append('<path fill="none" stroke="#fff5e6" stroke-width=".9" d="M-21-2 Q-20 6 0 6 T21-2"/>')
        out.append(star(15,4,white,1.3))
        return '<g transform="rotate(-24)">'+''.join(out)+'</g>'
    return ''.join(out)

def icon(index):
    """Share the emblems with the field browser. No fonts or raster assets."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-28 -28 56 56">
<defs><linearGradient id="wave"><stop stop-color="#77bbff"/><stop offset=".5" stop-color="#eef6ff"/><stop offset="1" stop-color="#ffae72"/></linearGradient></defs>
{emblem(index)}
</svg>
"""


def more(title, lang):
    """Finish the strip with a separate, full-width link to every field."""
    shift = 45 if lang == 'zh' else 55
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="42" role="img" lang="{lang}">
<title>{title}</title>
<defs><linearGradient id="ray"><stop stop-color="#4887bf" stop-opacity=".06"/><stop offset=".5" stop-color="#b8cbe0" stop-opacity=".55"/><stop offset="1" stop-color="#d69c69" stop-opacity=".06"/></linearGradient></defs>
<rect width="100%" height="42" fill="#040916"/>
<rect x="4%" width="92%" y="17" height="1" fill="url(#ray)"/>
<svg x="50%" width="1" height="42" overflow="visible">
<rect x="{-shift-26}" width="{2*shift+52}" height="42" fill="#040916"/>
<circle cx="{-shift-26}" cy="17.5" r="1.7" fill="#92ceff"/><circle cx="{shift+26}" cy="17.5" r="1.7" fill="#ffc48d"/>
<text x="-9" y="22" text-anchor="middle" fill="#dce5f5" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei UI, sans-serif" font-size="14">{title}</text>
<path d="M{shift-4} 21l8 -8m-6 0h6v6" stroke="#ffc48d" stroke-width="1.3" fill="none"/>
</svg></svg>
"""


def band(index, label, lang, title):
    # Use a shared horizon and scale only the background. Each symbol and
    # label keep their shape, even inside the 56-pixel columns on GitHub mobile.
    start = index * 200
    sky, rng = [], Random(5700+index)
    for j in range(54):
        x, y = rng.randrange(1,199), rng.randrange(2,92)
        if abs(x-100)<29 and y>54:
            continue
        r = rng.choice([.32,.4,.5,.75])
        sky.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#deefff" opacity="{rng.uniform(.25,.73):.2f}"/>')
    for j in range(6):
        def point(x):
            u = (x+start)/200*pi
            return x, 36+10*sin(u-.31+j*.31)+j-2
        sky.append(path([point(x) for x in range(0,201,5)], 'url(#thread)', .74 if j != 2 else 1.3, .18 if j!=2 else .59))
    font = 15
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="94" role="img" lang="{lang}">
<title>{title}</title>
<style>@media(max-width:67px){{text{{font-size:13px}}}}@media(min-width:145px){{text{{font-size:16px}}}}</style>
<defs>
<linearGradient id="wave"><stop stop-color="#77bbff"/><stop offset=".5" stop-color="#eef6ff"/><stop offset="1" stop-color="#ffae72"/></linearGradient>
<linearGradient id="thread" gradientUnits="userSpaceOnUse" x1="{-start}" x2="{800-start}"><stop stop-color="#609fff"/><stop offset=".46" stop-color="#a8d5ff"/><stop offset=".7" stop-color="#ffdaad"/><stop offset="1" stop-color="#ffa36d"/></linearGradient>
<radialGradient id="mist"><stop offset="0" stop-color="#223754"/><stop offset=".52" stop-color="#0a162a"/><stop offset="1" stop-color="#040916" stop-opacity="0"/></radialGradient>
</defs>
<rect width="100%" height="100%" fill="#040916"/>
<svg width="100%" height="94" viewBox="0 0 200 94" preserveAspectRatio="none">{''.join(sky)}</svg>
<svg x="50%" width="1" height="94" overflow="visible"><g transform="translate(0 35)">
<circle r="39" fill="url(#mist)"/>{emblem(index)}
</g></svg>
<text x="50%" y="81" text-anchor="middle" fill="#edf5ff" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei UI, sans-serif" font-weight="500" font-size="{font}">{label}</text>
</svg>
"""
