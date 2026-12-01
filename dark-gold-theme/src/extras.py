#!/usr/bin/env python3
"""Live HTML clock, live wallpaper (HTML + MP4), .hwt package and preview sheet.
Run after build.py:  python3 dark-gold-theme/src/extras.py
"""
import base64, io, math, os, random, subprocess, zipfile
import cairosvg
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from fontTools import subset
from fontTools.ttLib import TTFont

import build as B

ROOT, W, H = B.ROOT, B.W, B.H
CX, CY = W / 2, B.CLOCK_CY

# ------------------------------------------------------------ embedded fonts
FONT_FACES = [  # (file, family, style)
    ("Cinzel-VF.ttf", "Cinzel", "normal"),
    ("PlayfairDisplay-VF.ttf", "Playfair Display", "normal"),
    ("PlayfairDisplay-Italic-VF.ttf", "Playfair Display", "italic"),
    ("CormorantGaramond-Italic-VF.ttf", "Cormorant Garamond", "italic"),
]
CHARS = "".join(chr(c) for c in range(32, 127)) + "—·✦"

def font_css():
    css = []
    for fn, fam, style in FONT_FACES:
        ft = TTFont(os.path.join(B.FONTS, fn))
        opts = subset.Options(); opts.layout_features = ["kern", "liga"]; opts.notdef_outline = True
        sub = subset.Subsetter(opts); sub.populate(text=CHARS); sub.subset(ft)
        buf = io.BytesIO(); ft.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:400;"
                   f"src:url(data:font/ttf;base64,{b64}) format('truetype');}}")
    return "\n".join(css)

JS = f"""
const CX={CX}, CY={CY};
const els=['hHour','hMin','hSec'].map(id=>document.getElementById(id));
function frame(){{
  const d=new Date();
  const s=d.getSeconds()+d.getMilliseconds()/1000, m=d.getMinutes()+s/60, h=(d.getHours()%12)+m/60;
  [h*30, m*6, s*6].forEach((a,i)=>els[i].setAttribute('transform',`rotate(${{a.toFixed(3)}} ${{CX}} ${{CY}})`));
  requestAnimationFrame(frame);
}}
frame();
"""

def page(title, svg, extra_css=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#030303">
<title>{title}</title>
<style>
{font_css()}
html,body{{margin:0;height:100%;background:#030303;overflow:hidden}}
body{{display:flex;align-items:center;justify-content:center}}
svg{{display:block}}
.tw{{animation:tw 6s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.08}}50%{{opacity:.75}}}}
{extra_css}
</style></head><body>
{svg}
<script>{JS}</script>
</body></html>"""

def live_clock_html():
    body = B.background() + B.dust(seed=5, n=60, glows=10, region=(92, 240, 1132, 1280), twinkle=True) + B.clock(CX, CY, ids=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="92 240 1040 1040" '
           f'style="width:min(96vw,96vh);height:min(96vw,96vh)">{B.defs()}{body}</svg>')
    return page("Dark Gold Teacher — Clock", svg)

def live_wallpaper_html():
    svg = B.home(ids=True, twinkle=True).replace(
        f'width="{W}" height="{H}"', 'preserveAspectRatio="xMidYMid slice" style="width:100vw;height:100vh"', 1)
    return page("Dark Gold Teacher — Live Wallpaper", svg)

# ------------------------------------------------------------ MP4 live wallpaper
def live_mp4(path, seconds=8, fps=30):
    """Seamless loop: clock-frame wallpaper + twinkling, softly drifting gold dust.
    The clock frame stays empty so a MagicOS analog clock widget shows the real time inside it."""
    base_png = cairosvg.svg2png(bytestring=B.home(empty=True, with_dust=False).encode())
    base = Image.open(io.BytesIO(base_png)).convert("RGB")
    rnd = random.Random(42)
    parts = []
    for _ in range(260):
        parts.append(dict(x=rnd.uniform(70, W - 70), y=rnd.uniform(70, H - 70), r=rnd.choice([1, 1.3, 1.7, 2.2, 2.8]),
                          ph=rnd.uniform(0, 1), k=rnd.choice([1, 1, 2]), amp=rnd.uniform(6, 22),
                          col=rnd.choice([(201, 162, 76), (245, 220, 142), (184, 145, 63)]), glow=False))
    for _ in range(28):
        parts.append(dict(x=rnd.uniform(90, W - 90), y=rnd.uniform(90, H - 90), r=rnd.uniform(7, 14), ph=rnd.uniform(0, 1),
                          k=1, amp=rnd.uniform(10, 30), col=(245, 220, 142), glow=True))
    # pre-render a soft glow sprite
    gs = 64
    glow = Image.new("L", (gs, gs), 0)
    ImageDraw.Draw(glow).ellipse((gs/2-6, gs/2-6, gs/2+6, gs/2+6), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(9))
    n = seconds * fps
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / n
        layer = Image.new("RGB", (W, H), 0)
        d = ImageDraw.Draw(layer)
        for p in parts:
            a = 0.5 - 0.5 * math.cos(2 * math.pi * (t * p["k"] + p["ph"]))
            y = p["y"] - p["amp"] * math.sin(2 * math.pi * (t + p["ph"]))
            x = p["x"] + p["amp"] * 0.3 * math.sin(4 * math.pi * (t + p["ph"]))
            if p["glow"]:
                s = int(p["r"] * 5)
                sprite = glow.resize((s, s))
                col = Image.new("RGB", (s, s), tuple(int(c * (0.25 + 0.75 * a)) for c in p["col"]))
                layer.paste(col, (int(x - s / 2), int(y - s / 2)), sprite)
            else:
                c = tuple(int(v * (0.1 + 0.8 * a)) for v in p["col"])
                d.ellipse((x - p["r"], y - p["r"], x + p["r"], y + p["r"]), fill=c)
        frame = ImageChops.add(base, layer)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()
    print("rendered", os.path.relpath(path, ROOT))

# ------------------------------------------------------------ .hwt package
PACKAGES = {
    "phone": ["com.android.contacts", "com.hihonor.contacts", "com.google.android.dialer"],
    "messages": ["com.android.mms", "com.hihonor.mms", "com.google.android.apps.messaging"],
    "camera": ["com.hihonor.camera", "com.huawei.camera", "com.android.camera"],
    "gallery": ["com.hihonor.photos", "com.huawei.photos", "com.android.gallery3d", "com.google.android.apps.photos"],
    "settings": ["com.android.settings"],
    "chrome": ["com.android.chrome"],
    "whatsapp": ["com.whatsapp", "com.whatsapp.w4b"],
    "instagram": ["com.instagram.android"],
    "youtube": ["com.google.android.youtube"],
    "gmail": ["com.google.android.gm"],
    "calendar": ["com.hihonor.calendar", "com.android.calendar", "com.google.android.calendar"],
    "clock": ["com.hihonor.deskclock", "com.android.deskclock", "com.google.android.deskclock"],
    "calculator": ["com.hihonor.calculator", "com.android.calculator2", "com.google.android.calculator"],
    "files": ["com.hihonor.filemanager", "com.huawei.hidisk", "com.google.android.apps.nbu.files"],
    "playstore": ["com.android.vending"],
    "contacts": ["com.android.contacts.activities.PeopleActivity", "com.hihonor.contacts.activities.PeopleActivity", "com.google.android.contacts"],
    "music": ["com.hihonor.cloudmusic", "com.android.mediacenter", "com.google.android.apps.youtube.music"],
    "notes": ["com.hihonor.notepad", "com.example.android.notepad", "com.google.android.keep"],
    "weather": ["com.hihonor.android.totemweather", "com.huawei.android.totemweather"],
    "maps": ["com.google.android.apps.maps"],
}

DESCRIPTION = """<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
    <title>Dark Gold Teacher</title>
    <title-cn>Dark Gold Teacher</title-cn>
    <author>Mr. Djalil</author>
    <designer>Abdeldjalil Cherbal</designer>
    <screen>FHD</screen>
    <version>1.0.0</version>
    <osversion>9.0</osversion>
    <font>Default</font>
    <font-cn>Default</font-cn>
    <briefinfo>Classic dark-gold theme for an English teacher: Roman-numeral watch dial, open book and quill, gold outline icons. Words open worlds.</briefinfo>
    <briefinfo-cn>Classic dark-gold theme for an English teacher.</briefinfo-cn>
</HwTheme>
"""

def jpg(path_png, size=None, q=94):
    im = Image.open(path_png).convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, subsampling=0); return buf.getvalue()

def zip_bytes(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in entries:
            z.writestr(name, data)
    return buf.getvalue()

def make_hwt(preview_icons_png):
    Wp, I = os.path.join(ROOT, "wallpapers"), os.path.join(ROOT, "icons")
    home, lock = jpg(f"{Wp}/home_wallpaper.png"), jpg(f"{Wp}/lock_wallpaper.png")
    # icons: a zip archive named "icons" (no extension) with <package>.png at its root
    icon_entries = []
    for key, pkgs in PACKAGES.items():
        data = open(f"{I}/{key}.png", "rb").read()
        icon_entries += [(f"{p}.png", data) for p in pkgs]
    bg = cairosvg.svg2png(bytestring=B.ICON_BG_SVG.encode())
    icon_entries += [("icon_background.png", bg), ("icon_border.png", bg),
                     ("icon_mask.png", cairosvg.svg2png(bytestring=B.ICON_MASK_SVG.encode()))]
    icons_zip = zip_bytes(icon_entries)
    unlock_zip = zip_bytes([("wallpaper/unlock_wallpaper_0.jpg", lock)])
    small = (612, 1350)
    entries = [
        ("description.xml", DESCRIPTION.encode()),
        ("preview/cover.jpg", jpg(f"{Wp}/home_wallpaper.png", small)),
        ("preview/preview_unlock_0.jpg", jpg(f"{Wp}/lock_wallpaper.png", small)),
        ("preview/preview_launcher_0.jpg", jpg(f"{Wp}/home_wallpaper.png", small)),
        ("preview/preview_launcher_1.jpg", jpg(f"{Wp}/home_wallpaper_clock_frame.png", small)),
        ("preview/preview_icons_0.jpg", jpg(preview_icons_png)),
        ("wallpaper/home_wallpaper_0.jpg", home),
        ("wallpaper/unlock_wallpaper_0.jpg", lock),
        ("unlock", unlock_zip),
        ("icons", icons_zip),
    ]
    out = os.path.join(ROOT, "hwt", "DarkGoldTeacher.hwt")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in entries:
            z.writestr(name, data)
    # unpacked copy for inspection / manual use
    print("packaged", os.path.relpath(out, ROOT))

# ------------------------------------------------------------ previews
def icon_grid(cols=4, cell=150, pad=30):
    names = list(PACKAGES)
    rows = math.ceil(len(names) / cols)
    sheet = Image.new("RGBA", (cols * cell + 2 * pad, rows * cell + 2 * pad), (6, 5, 4, 255))
    for i, n in enumerate(names):
        ic = Image.open(os.path.join(ROOT, "icons", f"{n}.png")).resize((cell - 20, cell - 20), Image.LANCZOS)
        sheet.alpha_composite(ic, (pad + i % cols * cell + 10, pad + i // cols * cell + 10))
    return sheet

def preview_sheet(path):
    pw, ph, gap, top, bottom = 408, 900, 44, 150, 110
    panels = [("Home", "wallpapers/home_wallpaper.png"), ("Home · widget frame", "wallpapers/home_wallpaper_clock_frame.png"),
              ("Lock screen", "wallpapers/lock_wallpaper.png"), ("Always-On Display", "aod/aod_clock.png"), ("Icons", None)]
    Wt = len(panels) * pw + (len(panels) + 1) * gap
    sheet = Image.new("RGB", (Wt, top + ph + bottom), (8, 7, 5))
    d = ImageDraw.Draw(sheet)
    title = ImageFont.truetype(os.path.join(B.FONTS, "Cinzel-VF.ttf"), 54)
    cap = ImageFont.truetype(os.path.join(B.FONTS, "CormorantGaramond-Italic-VF.ttf"), 34)
    d.text((Wt / 2, 78), "DARK GOLD TEACHER", font=title, fill=(232, 200, 120), anchor="mm")
    d.line((Wt / 2 - 300, 122, Wt / 2 + 300, 122), fill=(138, 106, 42), width=1)
    for i, (label, p) in enumerate(panels):
        x = gap + i * (pw + gap)
        if p:
            im = Image.open(os.path.join(ROOT, p)).convert("RGB").resize((pw, ph), Image.LANCZOS)
        else:
            g = icon_grid()
            im = Image.new("RGB", (pw, ph), (6, 5, 4))
            g = g.resize((pw, int(g.height * pw / g.width)), Image.LANCZOS)
            im.paste(g.convert("RGB"), (0, (ph - g.height) // 2))
        sheet.paste(im, (x, top))
        d.rectangle((x - 2, top - 2, x + pw + 1, top + ph + 1), outline=(122, 92, 34), width=2)
        d.text((x + pw / 2, top + ph + 52), label, font=cap, fill=(184, 145, 63), anchor="mm")
    sheet.save(path)
    print("rendered", os.path.relpath(path, ROOT))

def main():
    live = os.path.join(ROOT, "live")
    open(os.path.join(live, "live_clock.html"), "w").write(live_clock_html())
    open(os.path.join(live, "live_wallpaper.html"), "w").write(live_wallpaper_html())
    print("wrote live/*.html")
    grid = os.path.join(ROOT, "src", "_icons_grid.png")
    g = icon_grid(); bgc = Image.new("RGB", (1224, 2700), (6, 5, 4))
    g = g.resize((1224, int(g.height * 1224 / g.width)), Image.LANCZOS)
    bgc.paste(g.convert("RGB"), (0, (2700 - g.height) // 2)); bgc.resize((612, 1350)).save(grid)
    make_hwt(grid)
    preview_sheet(os.path.join(ROOT, "preview.png"))
    live_mp4(os.path.join(live, "live_wallpaper.mp4"))

if __name__ == "__main__":
    main()
