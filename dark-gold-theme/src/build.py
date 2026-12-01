#!/usr/bin/env python3
"""Dark Gold Teacher — MagicOS theme generator.

Builds every graphic as SVG first, then renders PNG with cairosvg.
Run from anywhere:  python3 dark-gold-theme/src/build.py
"""
import math, os, random, shutil, zipfile, io, json
import cairosvg
from PIL import Image, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts")
OUT = {k: os.path.join(ROOT, k) for k in ("svg", "wallpapers", "icons", "aod", "live", "hwt", "src")}
for d in OUT.values():
    os.makedirs(d, exist_ok=True)

W, H = 1224, 2700
GOLD_DARK, GOLD_LIGHT, GOLD, GOLD_DEEP, GOLD_TEXT = "#7a5c22", "#f5dc8e", "#c9a24c", "#8a6a2a", "#b8913f"

SERIF_D = "'Playfair Display', serif"
SERIF_C = "'Cinzel', serif"
SERIF_G = "'Cormorant Garamond', serif"

# --------------------------------------------------------------- helpers
_font_cache = {}
def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(os.path.join(FONTS, path), size)
    return _font_cache[key]

def adv(ch, fnt):
    return fnt.getlength(ch)

def pol(cx, cy, r, deg):
    """deg measured clockwise from 12 o'clock."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)

def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")

def defs():
    return f"""
<defs>
  <radialGradient id="bg" cx="50%" cy="34%" r="80%">
    <stop offset="0" stop-color="#1f1a12"/>
    <stop offset="0.45" stop-color="#0e0c08"/>
    <stop offset="1" stop-color="#030303"/>
  </radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{GOLD_DARK}"/>
    <stop offset="0.38" stop-color="{GOLD_LIGHT}"/>
    <stop offset="0.68" stop-color="{GOLD}"/>
    <stop offset="1" stop-color="{GOLD_DEEP}"/>
  </linearGradient>
  <linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{GOLD_DEEP}"/>
    <stop offset="0.5" stop-color="{GOLD_LIGHT}"/>
    <stop offset="1" stop-color="{GOLD_DEEP}"/>
  </linearGradient>
  <linearGradient id="goldT" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="{GOLD_LIGHT}"/>
    <stop offset="0.55" stop-color="{GOLD}"/>
    <stop offset="1" stop-color="{GOLD_DEEP}"/>
  </linearGradient>
  <radialGradient id="face" cx="50%" cy="42%" r="60%">
    <stop offset="0" stop-color="#1b160e"/>
    <stop offset="0.7" stop-color="#0c0a07"/>
    <stop offset="1" stop-color="#060504"/>
  </radialGradient>
  <radialGradient id="glow">
    <stop offset="0" stop-color="{GOLD_LIGHT}" stop-opacity="0.9"/>
    <stop offset="0.25" stop-color="{GOLD}" stop-opacity="0.35"/>
    <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="halo">
    <stop offset="0" stop-color="{GOLD}" stop-opacity="0.10"/>
    <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
  </radialGradient>
</defs>"""

def background():
    return f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'

def dust(seed=7, n=230, glows=26, region=(0, 0, W, H), twinkle=False):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    out = []
    for i in range(n):
        x, y = rnd.uniform(x0 + 60, x1 - 60), rnd.uniform(y0 + 60, y1 - 60)
        r = rnd.choice([0.7, 0.9, 1.1, 1.4, 1.8, 2.3])
        op = rnd.uniform(0.12, 0.55)
        col = rnd.choice([GOLD, GOLD_LIGHT, GOLD_TEXT])
        cls = f' class="tw" style="animation-delay:-{rnd.uniform(0, 6):.2f}s"' if twinkle and i % 3 == 0 else ""
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{col}" opacity="{op:.2f}"{cls}/>')
    for i in range(glows):
        x, y = rnd.uniform(x0 + 80, x1 - 80), rnd.uniform(y0 + 80, y1 - 80)
        r = rnd.uniform(6, 14)
        cls = f' class="tw" style="animation-delay:-{rnd.uniform(0, 6):.2f}s"' if twinkle else ""
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#glow)" opacity="{rnd.uniform(0.35, 0.8):.2f}"{cls}/>')
    return '<g id="dust">' + "".join(out) + "</g>"

def diamond(cx, cy, s, fill="url(#gold)", stroke=None):
    pts = f"{f(cx)},{f(cy-s)} {f(cx+s*0.62)},{f(cy)} {f(cx)},{f(cy+s)} {f(cx-s*0.62)},{f(cy)}"
    st = f' stroke="{stroke}" stroke-width="1.2"' if stroke else ""
    return f'<polygon points="{pts}" fill="{fill}"{st}/>'

def flourish(cx, cy, half=300, gap=26):
    """Diamond-centred line flourish. Lines are tapered polygons (no zero-height bbox)."""
    out = []
    for sgn in (-1, 1):
        a = cx + sgn * gap
        b = cx + sgn * half
        # tapered blade
        out.append(f'<polygon points="{f(a)},{f(cy-2.2)} {f(b)},{f(cy-0.3)} {f(b)},{f(cy+0.3)} {f(a)},{f(cy+2.2)}" fill="url(#goldH)"/>')
        # thin companion hairline (solid colour: horizontal gradient strokes vanish)
        out.append(f'<line x1="{f(a+sgn*14)}" y1="{f(cy+9)}" x2="{f(cx+sgn*half*0.62)}" y2="{f(cy+9)}" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.7"/>')
        out.append(f'<line x1="{f(a+sgn*14)}" y1="{f(cy-9)}" x2="{f(cx+sgn*half*0.62)}" y2="{f(cy-9)}" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.7"/>')
        out.append(diamond(b + sgn * 10, cy, 4.5))
        out.append(f'<circle cx="{f(cx+sgn*half*0.62+sgn*8)}" cy="{f(cy)}" r="2.6" fill="{GOLD}"/>')
    out.append(diamond(cx, cy, 13))
    out.append(diamond(cx, cy, 6, fill="#0b0906"))
    return "".join(out)

def border():
    o, i = 26, 40
    out = [
        f'<rect x="{o}" y="{o}" width="{W-2*o}" height="{H-2*o}" rx="58" fill="none" stroke="url(#gold)" stroke-width="3"/>',
        f'<rect x="{i}" y="{i}" width="{W-2*i}" height="{H-2*i}" rx="46" fill="none" stroke="url(#gold)" stroke-width="1.2" opacity="0.8"/>',
    ]
    # small diamond flourishes mid-edges
    for cx, cy in ((W/2, o), (W/2, H-o)):
        out.append(f'<rect x="{f(cx-40)}" y="{f(cy-8)}" width="80" height="16" fill="#050403"/>')
        out.append(diamond(cx, cy, 9))
        out.append(diamond(cx - 24, cy, 4))
        out.append(diamond(cx + 24, cy, 4))
    for cx, cy in ((o, H/2), (W-o, H/2)):
        out.append(f'<rect x="{f(cx-8)}" y="{f(cy-40)}" width="16" height="80" fill="#050403"/>')
        out.append(diamond(cx, cy, 9))
        out.append(diamond(cx, cy - 24, 4))
        out.append(diamond(cx, cy + 24, 4))
    return "".join(out)

def ring_words(cx, cy, r, size=34, words=("SPEAK", "READ", "WRITE", "LISTEN"), tracking=7, fill="url(#gold)"):
    """Words set on a ring: SPEAK top, READ right, WRITE bottom, LISTEN left, ✦ diamonds between."""
    fnt = font("Cinzel-VF.ttf", size)
    cap = size * 0.70
    out = []
    centres = [0, 90, 180, 270]
    for word, c in zip(words, centres):
        widths = [adv(ch, fnt) + tracking for ch in word]
        total = sum(widths) - tracking
        span = math.degrees(total / r)
        bottom = 120 < c < 240
        if not bottom:
            ang = c - span / 2
            for ch, w in zip(word, widths):
                a = ang + math.degrees((w - tracking) / 2 / r)
                x, y = pol(cx, cy, r - cap / 2, a)
                out.append(f'<text x="{f(x)}" y="{f(y)}" transform="rotate({f(a)} {f(x)} {f(y)})" text-anchor="middle" font-family="{SERIF_C}" font-size="{size}" fill="{fill}">{ch}</text>')
                ang += math.degrees(w / r)
        else:
            ang = c + span / 2
            for ch, w in zip(word, widths):
                a = ang - math.degrees((w - tracking) / 2 / r)
                x, y = pol(cx, cy, r + cap / 2, a)
                out.append(f'<text x="{f(x)}" y="{f(y)}" transform="rotate({f(a+180)} {f(x)} {f(y)})" text-anchor="middle" font-family="{SERIF_C}" font-size="{size}" fill="{fill}">{ch}</text>')
                ang -= math.degrees(w / r)
    for c in (45, 135, 225, 315):
        x, y = pol(cx, cy, r, c)
        out.append(f'<g transform="rotate({c} {f(x)} {f(y)})">{diamond(x, y, 9)}{diamond(x, y-17, 3)}{diamond(x, y+17, 3)}</g>')
    return "".join(out)

# --------------------------------------------------------------- clock
ROMAN = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]

def leaf_hand(L, Wd, s, tail):
    return (f"M {-s},{tail} L {-s},{f(-0.28*L)} C {f(-Wd)},{f(-0.42*L)} {f(-Wd*0.85)},{f(-0.74*L)} 0,{-L} "
            f"C {f(Wd*0.85)},{f(-0.74*L)} {f(Wd)},{f(-0.42*L)} {s},{f(-0.28*L)} L {s},{tail} Z")

def hands(cx, cy, scale=1.0, h=10, m=8, s=48, ids=False):
    ha = (h % 12 + m / 60) * 30
    ma = (m + s / 60) * 6
    sa = s * 6
    k = scale
    def g(name, ang, body):
        idattr = f' id="{name}"' if ids else ""
        return f'<g{idattr} transform="rotate({f(ang)} {f(cx)} {f(cy)})"><g transform="translate({f(cx)} {f(cy)}) scale({k})">{body}</g></g>'
    hour = (f'<path d="{leaf_hand(230, 25, 4.5, 34)}" fill="url(#gold)" stroke="#3a2c12" stroke-width="1"/>'
            f'<polygon points="-1.2,-80 0,-205 1.2,-80" fill="#2a200e"/>'
            '')
    minute = (f'<path d="{leaf_hand(335, 19, 3.6, 44)}" fill="url(#gold)" stroke="#3a2c12" stroke-width="1"/>'
              f'<polygon points="-1,-110 0,-305 1,-110" fill="#2a200e"/>'
              '')
    second = (f'<polygon points="-1.6,80 1.6,80 0.7,-372 -0.7,-372" fill="{GOLD_LIGHT}"/>'
              f'<circle cx="0" cy="62" r="9" fill="none" stroke="{GOLD_LIGHT}" stroke-width="2.4"/>')
    cap = (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(17*k)}" fill="url(#gold)"/>'
           f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(9*k)}" fill="#120e08"/>'
           f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(4*k)}" fill="{GOLD_LIGHT}"/>')
    return g("hHour", ha, hour) + g("hMin", ma, minute) + g("hSec", sa, second) + cap

def clock(cx, cy, empty=False, ids=False, name=True):
    out = [f'<circle cx="{cx}" cy="{cy}" r="560" fill="url(#halo)"/>']
    # word ring band
    out.append(f'<circle cx="{cx}" cy="{cy}" r="497" fill="none" stroke="url(#gold)" stroke-width="1.6"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="446" fill="none" stroke="url(#gold)" stroke-width="1.2" opacity="0.8"/>')
    out.append(ring_words(cx, cy, 471, size=34, fill="url(#goldT)"))
    # bezel
    out.append(f'<circle cx="{cx}" cy="{cy}" r="430" fill="#0a0806" stroke="url(#gold)" stroke-width="16"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="438" fill="none" stroke="{GOLD_LIGHT}" stroke-width="1" opacity="0.55"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="418" fill="url(#face)" stroke="{GOLD_DEEP}" stroke-width="2"/>')
    # bezel knurl dots
    for i in range(120):
        x, y = pol(cx, cy, 430, i * 3)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="1.4" fill="#4a3815"/>')
    if empty:
        # empty dial: only a fine inner track so a widget can sit inside
        out.append(f'<circle cx="{cx}" cy="{cy}" r="404" fill="none" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.6"/>')
        for i in range(60):
            a = i * 6
            r1, r2, sw = (404, 392, 3) if i % 5 == 0 else (404, 398, 1.2)
            x1, y1 = pol(cx, cy, r1, a); x2, y2 = pol(cx, cy, r2, a)
            out.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{GOLD}" stroke-width="{sw}" stroke-linecap="round"/>')
        return "".join(out)
    # minute track
    out.append(f'<circle cx="{cx}" cy="{cy}" r="398" fill="none" stroke="{GOLD_DEEP}" stroke-width="1"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="372" fill="none" stroke="{GOLD_DEEP}" stroke-width="1"/>')
    for i in range(60):
        a = i * 6
        if i % 5 == 0:
            x1, y1 = pol(cx, cy, 398, a); x2, y2 = pol(cx, cy, 358, a)
            out.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{GOLD_LIGHT}" stroke-width="5" stroke-linecap="round"/>')
        else:
            x1, y1 = pol(cx, cy, 398, a); x2, y2 = pol(cx, cy, 376, a)
            out.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{GOLD}" stroke-width="1.6"/>')
    # numerals (upright)
    for i, num in enumerate(ROMAN):
        x, y = pol(cx, cy, 300, i * 30)
        size = 66 if i in (0, 3, 6, 9) else 56
        out.append(f'<text x="{f(x)}" y="{f(y + size*0.35)}" text-anchor="middle" font-family="{SERIF_C}" font-size="{size}" fill="url(#goldT)" letter-spacing="-2">{num}</text>')
    # inner decorative ring + flourish under XII
    out.append(f'<circle cx="{cx}" cy="{cy}" r="232" fill="none" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.55" stroke-dasharray="2 7"/>')
    out.append(diamond(cx, cy - 190, 7))
    if name:
        out.append(f'<text x="{cx}" y="{cy+128}" text-anchor="middle" font-family="{SERIF_D}" font-style="italic" font-size="40" fill="{GOLD_TEXT}">Mr. Djalil</text>')
        out.append(diamond(cx, cy + 150, 4, fill=GOLD))
        out.append(f'<text x="{cx}" y="{cy+184}" text-anchor="middle" font-family="{SERIF_C}" font-size="22" letter-spacing="5" fill="{GOLD_TEXT}">ENGLISH TEACHER</text>')
    out.append(hands(cx, cy, ids=ids))
    return "".join(out)

# --------------------------------------------------------------- book & quill
def book_quill(cx, cy):
    """Open book centred at (cx, cy) ~ 640 wide, quill rising from the right page."""
    o = []
    w, top, bot = 300, -95, 95
    # cover edge (slightly larger silhouette)
    for sgn in (-1, 1):
        o.append(f'<path d="M {cx},{cy+bot+16} C {cx+sgn*110},{cy+bot-14} {cx+sgn*220},{cy+bot-12} {cx+sgn*(w+16)},{cy+bot+12} '
                 f'L {cx+sgn*(w+16)},{cy+top+10} L {cx+sgn*w},{cy+top+20} L {cx+sgn*w},{cy+bot} '
                 f'C {cx+sgn*210},{cy+bot-26} {cx+sgn*100},{cy+bot-28} {cx},{cy+bot} Z" fill="#100c07" stroke="url(#gold)" stroke-width="2.4" stroke-linejoin="round"/>')
    # page stack edges
    for k in range(3):
        for sgn in (-1, 1):
            off = 6 + k * 4
            o.append(f'<path d="M {cx},{cy+bot+off-2} C {cx+sgn*110},{cy+bot-30+off} {cx+sgn*220},{cy+bot-28+off} {cx+sgn*(w+2)},{cy+bot-2+off}" fill="none" stroke="{GOLD_DEEP}" stroke-width="1" opacity="{0.8-k*0.2:.1f}"/>')
    # pages
    for sgn in (-1, 1):
        o.append(f'<path d="M {cx},{cy+top+18} C {cx+sgn*100},{cy+top-22} {cx+sgn*210},{cy+top-24} {cx+sgn*w},{cy+top+6} '
                 f'L {cx+sgn*w},{cy+bot-6} C {cx+sgn*210},{cy+bot-34} {cx+sgn*100},{cy+bot-32} {cx},{cy+bot} Z" '
                 f'fill="#16110a" stroke="url(#gold)" stroke-width="2.8" stroke-linejoin="round"/>')
        # text lines on pages (curved -> no zero-height bbox, but use solid colour anyway)
        for j in range(7):
            yy = cy + top + 28 + j * 22
            x1, x2 = cx + sgn * 40, cx + sgn * (w - 36)
            if sgn > 0 and j < 3:
                x2 = cx + sgn * (w - 150)  # leave room under quill tip
            o.append(f'<path d="M {x1},{yy} Q {(x1+x2)/2},{yy-12} {x2},{yy-4}" fill="none" stroke="{GOLD_TEXT}" stroke-width="1.3" opacity="0.55"/>')
    # spine
    o.append(f'<path d="M {cx},{cy+top+18} L {cx},{cy+bot}" stroke="{GOLD}" stroke-width="2"/>')
    o.append(f'<path d="M {cx},{cy+bot} q -6,18 0,40 q 6,-18 0,-40" fill="url(#gold)"/>')  # ribbon bookmark hint
    # quill: shaft from nib (on right page) up and to the right
    nx, ny = cx + 150, cy - 40
    tx, ty = cx + 420, cy - 430
    ang = math.degrees(math.atan2(ty - ny, tx - nx))
    L = math.hypot(tx - nx, ty - ny)
    q = []
    # vane outline (local coords, x along shaft): upper bulge larger than lower
    up = ((70, 0), (120, -36), (260, -60), (L, -6))
    lo = ((L, -6), (300, 20), (180, 30), (70, 0))
    q.append(f'<path d="M 70,0 C 120,-36 260,-60 {f(L)},-6 C 300,20 180,30 70,0 Z" fill="#1a140b" stroke="url(#gold)" stroke-width="2.4" stroke-linejoin="round"/>')
    def bez(P, t):
        u = 1 - t
        return tuple(u**3*P[0][i] + 3*u*u*t*P[1][i] + 3*u*t*t*P[2][i] + t**3*P[3][i] for i in (0, 1))
    for i in range(1, 16):
        x, y = bez(up, i / 16)
        q.append(f'<line x1="{f(x-30)}" y1="-2" x2="{f(x-4)}" y2="{f(y*0.9)}" stroke="{GOLD_DEEP}" stroke-width="1.1"/>')
    for i in range(2, 13):
        x, y = bez(lo, i / 14)
        q.append(f'<line x1="{f(x+22)}" y1="1" x2="{f(x+4)}" y2="{f(y*0.85)}" stroke="{GOLD_DEEP}" stroke-width="1.1"/>')
    # shaft and nib
    q.append(f'<path d="M 18,0 C 120,-2 260,-6 {L+10},-4" fill="none" stroke="{GOLD_LIGHT}" stroke-width="2.4" stroke-linecap="round"/>')
    q.append(f'<polygon points="0,0 26,-5 34,0 26,5" fill="url(#gold)"/>')
    o.append(f'<g transform="translate({nx} {ny}) rotate({f(ang)})">{"".join(q)}</g>')
    # ink flourish under nib
    o.append(f'<path d="M {nx-2},{ny+4} c -20,10 -46,6 -70,16" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>')
    return "".join(o)

# --------------------------------------------------------------- screens
def svg_doc(body, w=W, h=H, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"{extra}>{defs()}{body}</svg>'

CLOCK_CY = 760

def home(empty=False, ids=False, twinkle=False, with_dust=True):
    b = [background(), dust(seed=11, twinkle=twinkle) if with_dust else "", border()]
    b.append(clock(W/2, CLOCK_CY, empty=empty, ids=ids))
    b.append(flourish(W/2, 1352, half=330))
    b.append(book_quill(W/2, 1800))
    b.append(f'<text x="{W/2}" y="2088" text-anchor="middle" font-family="{SERIF_D}" font-style="italic" font-size="74" fill="url(#goldT)">Words open worlds.</text>')
    b.append(flourish(W/2, 2168, half=250, gap=22))
    return svg_doc("".join(b))

def lock():
    cx, cy = W/2, 1480
    b = [background(), dust(seed=23), border()]
    b.append(f'<circle cx="{cx}" cy="{cy}" r="470" fill="url(#halo)"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="352" fill="none" stroke="url(#gold)" stroke-width="1.4"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="300" fill="none" stroke="url(#gold)" stroke-width="1.2" opacity="0.8"/>')
    b.append(ring_words(cx, cy, 326, size=31, tracking=6, fill="url(#goldT)"))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="262" fill="url(#face)" stroke="url(#gold)" stroke-width="10"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="246" fill="none" stroke="{GOLD_DEEP}" stroke-width="1.2"/>')
    for i in range(60):
        a = i * 6
        r1, r2, sw, col = (244, 214, 4, GOLD_LIGHT) if i % 5 == 0 else (244, 230, 1.4, GOLD)
        x1, y1 = pol(cx, cy, r1, a); x2, y2 = pol(cx, cy, r2, a)
        b.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="200" fill="none" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.7"/>')
    b.append(f'<text x="{cx}" y="{cy+94}" text-anchor="middle" font-family="{SERIF_D}" font-size="270" fill="url(#goldT)" stroke="{GOLD_LIGHT}" stroke-width="1.2" stroke-opacity="0.5">D</text>')
    b.append(flourish(cx, 1930, half=320))
    b.append(f'<text x="{cx}" y="2060" text-anchor="middle" font-family="{SERIF_D}" font-style="italic" font-size="66" fill="url(#goldT)">Teach. Inspire. Speak.</text>')
    b.append(f'<text x="{cx}" y="2140" text-anchor="middle" font-family="{SERIF_G}" font-style="italic" font-size="50" fill="{GOLD_TEXT}">— One word at a time.</text>')
    b.append(flourish(cx, 2215, half=200, gap=20))
    return svg_doc("".join(b))

def aod():
    cx, cy = W/2, 1000
    b = [f'<rect width="{W}" height="{H}" fill="#000"/>']
    b.append(f'<circle cx="{cx}" cy="{cy}" r="250" fill="none" stroke="url(#gold)" stroke-width="3"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="240" fill="none" stroke="{GOLD_DEEP}" stroke-width="1" opacity="0.6"/>')
    for i in range(12):
        a = i * 30
        if i == 0:
            x, y = pol(cx, cy, 214, a); b.append(diamond(x, y, 12))
        elif i % 3 == 0:
            x1, y1 = pol(cx, cy, 228, a); x2, y2 = pol(cx, cy, 198, a)
            b.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>')
        else:
            x, y = pol(cx, cy, 218, a); b.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" fill="{GOLD}"/>')
    k = 0.6
    def hand(ang, L, Wd, s, tail):
        return (f'<g transform="rotate({ang} {cx} {cy})"><g transform="translate({cx} {cy}) scale({k})">'
                f'<path d="{leaf_hand(L, Wd, s, tail)}" fill="#120e08" stroke="url(#gold)" stroke-width="5"/></g></g>')
    b.append(hand(304, 230, 25, 4.5, 30))
    b.append(hand(48, 320, 19, 3.6, 40))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="url(#gold)"/><circle cx="{cx}" cy="{cy}" r="3.5" fill="#000"/>')
    b.append(f'<text x="{cx}" y="{cy+340}" text-anchor="middle" font-family="{SERIF_G}" font-style="italic" font-size="46" fill="{GOLD_TEXT}" opacity="0.8">Mr. Djalil</text>')
    return svg_doc("".join(b))

# --------------------------------------------------------------- icons
def gear(cx, cy, r_out, r_in, n=8):
    pts = []
    for i in range(n * 4):
        a = math.radians(i * 360 / (n * 4) - 90 + 360 / (n * 8))
        r = r_out if (i % 4) in (1, 2) else r_in
        pts.append(f"{f(cx + r*math.cos(a))},{f(cy + r*math.sin(a))}")
    return f'<polygon points="{" ".join(pts)}"/>'

def chrome_glyph():
    s = ['<circle cx="96" cy="96" r="42"/>', '<circle cx="96" cy="96" r="16"/>']
    for a in (-90, 30, 150):
        ar, pr = math.radians(a + 90), math.radians(a)
        px, py = 96 + 16 * math.cos(pr), 96 + 16 * math.sin(pr)
        t = math.sqrt(42 ** 2 - 16 ** 2)
        s.append(f'<line x1="{f(px)}" y1="{f(py)}" x2="{f(px + t*math.cos(ar))}" y2="{f(py + t*math.sin(ar))}"/>')
    return "".join(s)

PHONE_24 = ("M20.01 15.38c-1.23 0-2.42-.2-3.53-.56-.35-.12-.74-.03-1.01.24l-1.57 1.97c-2.83-1.35-5.48-3.9-6.89-6.83"
            "l1.95-1.66c.27-.28.35-.67.24-1.02-.37-1.11-.56-2.3-.56-3.53 0-.54-.45-.99-.99-.99H4.19C3.65 3 3 3.24 3 3.99"
            " 3 13.28 10.73 21 20.01 21c.71 0 .99-.63.99-1.18v-3.45c0-.54-.45-.99-.99-.99z")

G = 'fill="url(#gi)"'
ICONS = {
    "phone": f'<path d="{PHONE_24}" transform="translate(48 48) scale(4)" stroke="url(#gi24)" stroke-width="1.4"/>',
    "messages": ('<path d="M58,58 h76 a12,12 0 0 1 12,12 v46 a12,12 0 0 1 -12,12 h-44 l-24,20 v-20 h-8 a12,12 0 0 1 -12,-12 v-46 a12,12 0 0 1 12,-12 z"/>'
                 f'<circle cx="74" cy="93" r="5" {G} stroke="none"/><circle cx="96" cy="93" r="5" {G} stroke="none"/><circle cx="118" cy="93" r="5" {G} stroke="none"/>'),
    "camera": ('<rect x="44" y="68" width="104" height="72" rx="14"/><path d="M72,68 l9,-14 h30 l9,14"/>'
               f'<circle cx="96" cy="104" r="23"/><circle cx="96" cy="104" r="10"/><circle cx="130" cy="84" r="4" {G} stroke="none"/>'),
    "gallery": ('<rect x="46" y="54" width="100" height="84" rx="12"/><polyline points="54,128 84,94 104,114 118,100 140,124"/>'
                '<circle cx="122" cy="78" r="9"/>'),
    "settings": gear(96, 96, 46, 36, 8) + '<circle cx="96" cy="96" r="15"/>',
    "chrome": chrome_glyph(),
    "whatsapp": ('<path d="M62,138 l7,-22 A40,40 0 1 1 84,132 Z" stroke-linejoin="round"/>'
                 f'<path d="{PHONE_24}" transform="translate(76 73) scale(1.75)" stroke="url(#gi24)" stroke-width="2.6"/>'),
    "instagram": f'<rect x="52" y="52" width="88" height="88" rx="26"/><circle cx="96" cy="96" r="21"/><circle cx="123" cy="69" r="5" {G} stroke="none"/>',
    "youtube": '<rect x="42" y="62" width="108" height="68" rx="20"/><polygon points="86,80 116,96 86,112" stroke-linejoin="round"/>',
    "gmail": '<rect x="48" y="62" width="96" height="70" rx="9"/><polyline points="52,68 96,104 140,68" stroke-linejoin="round"/>',
    "calendar": ('<rect x="50" y="58" width="92" height="86" rx="12"/><line x1="50" y1="84" x2="142" y2="84"/>'
                 '<line x1="74" y1="46" x2="74" y2="68"/><line x1="118" y1="46" x2="118" y2="68"/>'
                 f'<text x="96" y="132" text-anchor="middle" font-family="{SERIF_C}" font-size="38" stroke="none" {G}>XII</text>'),
    "clock": ('<circle cx="96" cy="96" r="44"/><line x1="96" y1="96" x2="96" y2="66"/><line x1="96" y1="96" x2="118" y2="108"/>'
              f'<circle cx="96" cy="60" r="3" {G} stroke="none"/><circle cx="132" cy="96" r="3" {G} stroke="none"/>'
              f'<circle cx="96" cy="132" r="3" {G} stroke="none"/><circle cx="60" cy="96" r="3" {G} stroke="none"/>'),
    "calculator": ('<rect x="60" y="46" width="72" height="100" rx="12"/><rect x="72" y="58" width="48" height="22" rx="4"/>'
                   + "".join(f'<circle cx="{x}" cy="{y}" r="4.5" {G} stroke="none"/>' for x in (78, 96, 114) for y in (98, 116, 134))),
    "files": '<path d="M48,62 h30 l10,12 h50 a8,8 0 0 1 8,8 v50 a8,8 0 0 1 -8,8 h-82 a8,8 0 0 1 -8,-8 z" stroke-linejoin="round"/><line x1="48" y1="90" x2="146" y2="90"/>',
    "playstore": ('<path d="M64,48 L144,96 L64,144 Z" stroke-linejoin="round"/>'
                  '<line x1="64" y1="48" x2="114" y2="114"/><line x1="64" y1="144" x2="114" y2="78"/>'),
    "contacts": ('<rect x="54" y="46" width="84" height="100" rx="12"/><circle cx="96" cy="84" r="15"/>'
                 '<path d="M70,128 C72,106 120,106 122,128"/><line x1="138" y1="66" x2="146" y2="66"/><line x1="138" y1="96" x2="146" y2="96"/><line x1="138" y1="126" x2="146" y2="126"/>'),
    "music": (f'<ellipse cx="72" cy="130" rx="14" ry="11"/><ellipse cx="124" cy="120" rx="14" ry="11"/>'
              '<line x1="86" y1="130" x2="86" y2="62"/><line x1="138" y1="120" x2="138" y2="52"/>'
              f'<polygon points="86,62 138,52 138,66 86,76" {G} stroke="none"/>'),
    "notes": ('<rect x="46" y="52" width="74" height="94" rx="8"/><line x1="58" y1="78" x2="104" y2="78"/><line x1="58" y1="96" x2="100" y2="96"/><line x1="58" y1="114" x2="90" y2="114"/>'
              '<path d="M150,44 C128,52 108,80 96,124 C114,96 138,76 150,44 Z" stroke-width="4" stroke-linejoin="round"/><line x1="96" y1="124" x2="90" y2="140"/>'),
    "weather": ('<circle cx="80" cy="76" r="17"/>'
                + "".join(f'<line x1="{f(80+26*math.cos(math.radians(a)))}" y1="{f(76+26*math.sin(math.radians(a)))}" x2="{f(80+34*math.cos(math.radians(a)))}" y2="{f(76+34*math.sin(math.radians(a)))}"/>' for a in range(180, 361, 45))
                + '<path d="M64,140 h66 a22,22 0 0 0 2,-44 a30,30 0 0 0 -56,4 a20,20 0 0 0 -12,40 z" fill="#0b0906" stroke-linejoin="round"/>'),
    "maps": '<path d="M96,150 C96,150 56,110 56,82 A40,40 0 0 1 136,82 C136,110 96,150 96,150 Z" stroke-linejoin="round"/><circle cx="96" cy="82" r="14"/>',
}

def icon_svg(name):
    glyph = ICONS[name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" viewBox="0 0 192 192">
<defs>
  <radialGradient id="ib" cx="50%" cy="35%" r="75%"><stop offset="0" stop-color="#1c160d"/><stop offset="1" stop-color="#040303"/></radialGradient>
  <linearGradient id="gi" gradientUnits="userSpaceOnUse" x1="40" y1="40" x2="152" y2="152">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.38" stop-color="{GOLD_LIGHT}"/><stop offset="0.68" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_DEEP}"/></linearGradient>
  <linearGradient id="gi24" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="24">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.38" stop-color="{GOLD_LIGHT}"/><stop offset="0.68" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_DEEP}"/></linearGradient>
  <linearGradient id="ig" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="192" y2="192">
    <stop offset="0" stop-color="{GOLD_DARK}"/><stop offset="0.38" stop-color="{GOLD_LIGHT}"/><stop offset="0.68" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_DEEP}"/></linearGradient>
</defs>
<rect x="6" y="6" width="180" height="180" rx="42" fill="url(#ib)" stroke="url(#ig)" stroke-width="2.6"/>
<rect x="13" y="13" width="166" height="166" rx="35" fill="none" stroke="url(#ig)" stroke-width="1" opacity="0.6"/>
<g fill="none" stroke="url(#gi)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
</svg>'''

ICON_BG_SVG = icon_svg("phone").split('<g fill="none"')[0] + "</svg>"
ICON_MASK_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192"><rect x="6" y="6" width="180" height="180" rx="42" fill="#fff"/></svg>'

# --------------------------------------------------------------- render
def render(svg, path_png, path_svg=None, w=None, h=None):
    if path_svg:
        with open(path_svg, "w") as fh:
            fh.write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path_png, output_width=w, output_height=h)
    print("rendered", os.path.relpath(path_png, ROOT))

def main():
    S, Wp = OUT["svg"], OUT["wallpapers"]
    render(home(), f"{Wp}/home_wallpaper.png", f"{S}/home_wallpaper.svg")
    render(lock(), f"{Wp}/lock_wallpaper.png", f"{S}/lock_wallpaper.svg")
    render(home(empty=True), f"{Wp}/home_wallpaper_clock_frame.png", f"{S}/home_wallpaper_clock_frame.svg")
    render(aod(), f"{OUT['aod']}/aod_clock.png", f"{S}/aod_clock.svg")
    for n in ICONS:
        render(icon_svg(n), f"{OUT['icons']}/{n}.png", f"{S}/icon_{n}.svg")
    with open(f"{OUT['src']}/_home_live.svg", "w") as fh:
        fh.write(home(ids=True, twinkle=True))

if __name__ == "__main__":
    main()
