"""Render the Hire Helper wiring-signs explainer: 1080x1920, 24 fps, Tamil captions.
Usage: python3 render_video.py WORKDIR  (WORKDIR holds s1.wav..s5.wav; output WORKDIR/video.mp4)
"""
import json, math, re, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 24
WORK = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
N = "/usr/share/fonts/truetype/noto/"
TB, TR = N + "NotoSansTamil-Bold.ttf", N + "NotoSansTamil-Regular.ttf"
LB, LR = N + "NotoSans-Bold.ttf", N + "NotoSans-Regular.ttf"
NAVY, NAVY2 = (18, 32, 56), (30, 51, 88)
YEL, WHT, RED, GRN = (255, 200, 0), (255, 255, 255), (214, 56, 56), (36, 168, 92)


class MF:
    def __init__(s, sz, bold=False):
        s.t = ImageFont.truetype(TB if bold else TR, sz, layout_engine=ImageFont.Layout.RAQM)
        s.l = ImageFont.truetype(LB if bold else LR, sz, layout_engine=ImageFont.Layout.RAQM)

    def runs(s, t):
        out = []
        for m in re.finditer(r'[஀-௿‌‍]+(?:[ —!?,.\-]+[஀-௿‌‍]+)*|[^஀-௿]+', t):
            seg = m.group(0)
            out.append((seg, s.t if re.search(r'[஀-௿]', seg) else s.l))
        return out


_probe = ImageDraw.Draw(Image.new("RGB", (4, 4)))
_fc = {}


def F(sz, bold=False):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = MF(sz, bold)
    return _fc[k]


def tw(t, f):
    return sum(_probe.textlength(seg, font=ft) for seg, ft in f.runs(t))


def dtext(d, xy, t, f, fill):
    x, y = xy
    for seg, ft in f.runs(t):
        d.text((x, y), seg, font=ft, fill=fill)
        x += d.textlength(seg, font=ft)


def ctext(d, cx, y, t, sz, fill=WHT, bold=True, maxw=960):
    while sz > 30 and tw(t, F(sz, bold)) > maxw:
        sz -= 2
    f = F(sz, bold)
    dtext(d, (cx - tw(t, f) / 2, y), t, f, fill)


def wrap(t, f, maxw):
    lines, cur = [], ""
    for w in t.split(" "):
        c = (cur + " " + w).strip()
        if tw(c, f) <= maxw:
            cur = c
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------- backgrounds / reusable pieces ----------
BG = Image.new("RGB", (W, H))
bd = ImageDraw.Draw(BG)
for y in range(H):
    t = y / H
    bd.line([(0, y), (W, y)], fill=tuple(int(lerp(NAVY[i], NAVY2[i], t)) for i in range(3)))


def glow(radius, color, alpha_max=200):
    g = Image.new("RGBA", (radius * 2, radius * 2), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for r in range(radius, 0, -4):
        a = int(alpha_max * (1 - r / radius) ** 2)
        gd.ellipse([radius - r, radius - r, radius + r, radius + r], fill=color + (a,))
    return g


GLOW_O = glow(380, (255, 140, 30))
GLOW_Y = glow(360, (255, 230, 120))


def paste_glow(img, g, cx, cy, k):
    if k <= 0.02:
        return
    gg = g.copy()
    a = gg.getchannel("A").point(lambda v: int(v * min(1, k)))
    gg.putalpha(a)
    img.paste(gg, (int(cx - gg.width / 2), int(cy - gg.height / 2)), gg)


def bolt(d, cx, cy, s, fill=YEL):
    pts = [(0, -1), (-0.55, 0.1), (-0.05, 0.1), (-0.3, 1), (0.6, -0.25), (0.05, -0.25), (0.35, -1)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=fill)


def pill(img, d, cx, cy, text, color, icon, t):
    """pop-up label pill with tick/cross badge; t = seconds since appearance"""
    k = ease(t / 0.35)
    if k <= 0:
        return
    f = F(54, True)
    w = int(tw(text, f) + 190)
    h = 112
    sc = 0.6 + 0.4 * k
    layer = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([10, 10, w + 10, h + 10], 56, fill=(10, 18, 34, 235), outline=color + (255,), width=5)
    bx, by = 10 + 62, 10 + h // 2
    ld.ellipse([bx - 36, by - 36, bx + 36, by + 36], fill=color)
    if icon == "x":
        ld.line([(bx - 15, by - 15), (bx + 15, by + 15)], fill=WHT, width=9)
        ld.line([(bx - 15, by + 15), (bx + 15, by - 15)], fill=WHT, width=9)
    else:
        ld.line([(bx - 17, by + 1), (bx - 5, by + 14), (bx + 18, by - 14)], fill=WHT, width=9, joint="curve")
    dtext(ld, (10 + 120, 10 + (h - 66) // 2 - 4), text, f, WHT)
    layer = layer.resize((max(1, int(layer.width * sc)), max(1, int(layer.height * sc))), Image.LANCZOS)
    a = layer.getchannel("A").point(lambda v: int(v * k))
    layer.putalpha(a)
    img.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


def header(d, scene_i):
    bolt(d, 80, 100, 34)
    dtext(d, (130, 62), "Hire Helper", F(54, True), WHT)
    for i in range(5):
        x = W - 70 - (4 - i) * 46
        d.ellipse([x - 12, 88, x + 12, 112], fill=YEL if i == scene_i else (70, 86, 120))


def caption_box(d, text):
    sz = 54
    while True:
        f = F(sz, True)
        lines = wrap(text, f, 900)
        if len(lines) <= 3 or sz <= 40:
            break
        sz -= 2
    lh = int(sz * 1.5)
    bh = len(lines) * lh + 60
    y0 = 1440
    d.rounded_rectangle([60, y0, W - 60, y0 + bh], 40, fill=(8, 14, 28))
    for i, ln in enumerate(lines):
        ctext(d, W / 2, y0 + 30 + i * lh, ln, sz, WHT, True, 920)


# ---------- richer scenes (shaded 2.5D, room settings, glow, camera moves) ----------
import random
import numpy as np
from PIL import ImageFilter

RW, RH, RY = 1080, 1230, 190
_rng = np.random.default_rng(5)


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB")


def vgrad(w, h, c0, c1):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c0, float)[None, None, :] * (1 - t) + np.array(c1, float)[None, None, :] * t
    return np.repeat(a, w, axis=1)


def wall(w, h, c0, c1, tex=7):
    a = vgrad(w, h, c0, c1)
    lo = _rng.normal(0, 1, (h // 40 + 2, w // 40 + 2))
    lo = (lo - lo.min()) / (lo.max() - lo.min())
    lo = np.array(Image.fromarray((lo * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255 - 0.5
    a += lo[..., None] * tex * 2
    a += _rng.normal(0, tex * 0.35, (h, w, 1))
    return to_img(a)


def shadow(base, box, rad, off=(10, 16), blur=18, alpha=140):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle([x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]], rad, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.paste(sh, (0, 0), sh)


def hgrad_rect(base, box, rad, stops):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    n = len(stops) - 1
    cols = np.zeros((w, 3))
    for i in range(w):
        p = i / max(1, w - 1) * n
        k = min(int(p), n - 1)
        f = p - k
        cols[i] = np.array(stops[k], float) * (1 - f) + np.array(stops[k + 1], float) * f
    im = to_img(np.repeat(cols[None, :, :], h, axis=0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rad, fill=255)
    base.paste(im, (x0, y0), m)


def vgrad_rect(base, box, c0, c1):
    x0, y0, x1, y1 = box
    base.paste(to_img(vgrad(x1 - x0, y1 - y0, c0, c1)), (x0, y0))


_sp = {}


def soft(r, color, amax=255, power=2.0):
    key = (r, color, amax, power)
    if key not in _sp:
        yy, xx = np.mgrid[-r:r, -r:r]
        d = np.sqrt(xx ** 2 + yy ** 2) / r
        a = np.clip(1 - d, 0, 1) ** power * amax
        arr = np.zeros((2 * r, 2 * r, 4), dtype=np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = color
        arr[..., 3] = a.astype("uint8")
        _sp[key] = Image.fromarray(arr, "RGBA")
    return _sp[key]


def put(layer, sprite, cx, cy, k=1.0):
    if k <= 0.02:
        return
    s = sprite
    if k < 0.98:
        s = sprite.copy()
        s.putalpha(sprite.getchannel("A").point(lambda v: int(v * k)))
    layer.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)


VMASK = None


def vignette_mask():
    global VMASK
    if VMASK is None:
        yy, xx = np.mgrid[0:RH, 0:RW]
        d = np.sqrt(((xx - RW / 2) / (RW / 2)) ** 2 + ((yy - RH / 2) / (RH / 2)) ** 2)
        a = np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6 * 150
        VMASK = Image.fromarray(a.astype("uint8"), "L")
    return VMASK


_BLACK = Image.new("RGB", (RW, RH), (0, 0, 0))


def finish(img, layer, t, dur, zoom=0.06):
    z = 1 + zoom * min(1.0, t / max(0.1, dur - 0.9))
    w, h = int(RW / z), int(RH / z)
    x0, y0 = (RW - w) // 2, (RH - h) // 2
    layer = layer.crop((x0, y0, x0 + w, y0 + h)).resize((RW, RH), Image.BILINEAR)
    layer = Image.composite(_BLACK, layer, vignette_mask())
    img.paste(layer, (0, RY))


_cache = {}


def cached(name, fn):
    if name not in _cache:
        _cache[name] = fn()
    return _cache[name]


# ---- scene 1: title ----
def scene1(img, d, t, dur):
    cx, cy = W / 2, 780
    g = soft(420, (255, 210, 60), 200, 2.2)
    put(img, g, cx, cy, 0.5 + 0.2 * math.sin(t * 4))
    rr = random.Random(3)
    for i in range(26):
        x = rr.randint(60, W - 60)
        sp = rr.uniform(70, 190)
        y = 1350 - ((t * sp + rr.randint(0, 1200)) % 1250)
        put(img, soft(14, (255, 220, 90), 255, 1.2), x + math.sin(t * 2 + i) * 12, y, 0.8)
    d = ImageDraw.Draw(img)
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        r = 230 + ph * 240
        a = int(255 * (1 - ph))
        ring = Image.new("RGBA", (W, 600), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([W / 2 - r, 300 - r, W / 2 + r, 300 + r], outline=(255, 200, 0, a), width=6)
        img.paste(ring, (0, int(cy - 300)), ring)
    d = ImageDraw.Draw(img)
    s = 240 * (1 + 0.04 * math.sin(t * 5)) * ease(t / 0.5)
    d.ellipse([cx - 280, cy - 280, cx + 280, cy + 280], outline=YEL, width=10)
    bolt(d, cx, cy, s)
    ctext(d, cx, 1130, "வயரிங்கில்", 96, YEL)
    ctext(d, cx, 1250, "3 எச்சரிக்கை அறிகுறிகள்", 76, WHT)
    for i in range(3):
        k = ease((t - 1.0 - i * 0.5) / 0.35)
        if k > 0:
            x = cx + (i - 1) * 190
            r = int(54 * k)
            d.ellipse([x - r, 1390 - r, x + r, 1390 + r], fill=YEL)
            if k > 0.8:
                ctext(d, x, 1358, str(i + 1), 62, NAVY)
    return d


# ---- scene 2: hot switch, then MCB off ----
def build_s2a():
    b = wall(RW, RH, (224, 214, 200), (194, 184, 170))
    cx, cy, s = 540, 600, 330
    box = (cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)
    shadow(b, box, 34, (12, 18), 20, 150)
    hgrad_rect(b, box, 34, [(250, 250, 252), (234, 234, 238), (212, 212, 218)])
    d = ImageDraw.Draw(b)
    d.rounded_rectangle(box, 34, outline=(168, 170, 178), width=4)
    d.rounded_rectangle((cx - 75, cy - 120, cx + 75, cy + 120), 16, fill=(58, 62, 70), outline=(30, 32, 38), width=3)
    hgrad_rect(b, (cx - 62, cy - 108, cx + 62, cy - 4), 10, [(252, 252, 254), (238, 238, 242), (212, 212, 218)])
    d = ImageDraw.Draw(b)
    d.line([(cx - 56, cy - 100), (cx + 56, cy - 100)], fill=(255, 255, 255), width=3)
    for yy in (cy - s // 2 + 24, cy + s // 2 - 24):
        d.ellipse([cx - 10, yy - 10, cx + 10, yy + 10], fill=(172, 174, 182), outline=(120, 122, 130), width=2)
        d.line([(cx - 7, yy), (cx + 7, yy)], fill=(110, 112, 120), width=2)
    return b


MCB_N, MCB_W, MCB_GAP = 5, 140, 16


def build_s2b():
    b = wall(RW, RH, (74, 80, 92), (46, 50, 60), tex=4)
    box = (80, 250, 1000, 930)
    shadow(b, box, 28, (0, 24), 28, 170)
    hgrad_rect(b, box, 28, [(146, 152, 162), (178, 184, 194), (140, 146, 156)])
    d = ImageDraw.Draw(b)
    d.rounded_rectangle(box, 28, outline=(96, 100, 110), width=5)
    d.rectangle([110, 520, 970, 600], fill=(120, 126, 134))
    d.rectangle([110, 532, 970, 544], fill=(192, 198, 206))
    d.rectangle([110, 576, 970, 588], fill=(88, 92, 100))
    total = MCB_N * MCB_W + (MCB_N - 1) * MCB_GAP
    x0 = (RW - total) // 2
    cols = [(200, 40, 30), (236, 186, 30), (40, 90, 200), (30, 140, 70), (200, 40, 30)]
    for i in range(MCB_N):
        bx = x0 + i * (MCB_W + MCB_GAP)
        cxm = bx + MCB_W // 2
        d.line([(cxm, 300), (cxm, 440)], fill=cols[i], width=14)
        d.line([(cxm - 3, 300), (cxm - 3, 440)], fill=tuple(min(255, c + 70) for c in cols[i]), width=4)
        d.line([(cxm, 800), (cxm, 880)], fill=cols[i], width=14)
    for i in range(MCB_N):
        bx = x0 + i * (MCB_W + MCB_GAP)
        y0b, y1b = 420, 800
        shadow(b, (bx, y0b, bx + MCB_W, y1b), 12, (6, 10), 9, 130)
        hgrad_rect(b, (bx, y0b, bx + MCB_W, y1b), 12, [(232, 234, 238), (252, 252, 254), (208, 210, 216)])
        d = ImageDraw.Draw(b)
        d.rounded_rectangle((bx, y0b, bx + MCB_W, y1b), 12, outline=(118, 124, 134), width=3)
        d.rectangle([bx + 18, y0b + 26, bx + MCB_W - 18, y0b + 48], fill=(212, 216, 222))
        for yy in (y0b + 76, y1b - 22):
            cxm = bx + MCB_W // 2
            d.ellipse([cxm - 11, yy - 11, cxm + 11, yy + 11], fill=(150, 155, 162), outline=(80, 84, 90), width=2)
            d.line([(cxm - 7, yy), (cxm + 7, yy)], fill=(70, 74, 80), width=3)
        hx0, hy0, hx1, hy1 = bx + 26, y0b + 112, bx + MCB_W - 26, y1b - 60
        d.rounded_rectangle((hx0, hy0, hx1, hy1), 8, fill=(40, 44, 52), outline=(20, 22, 28), width=3)
        if i != 2:
            hgrad_rect(b, (hx0 + 6, hy0 + 6, hx1 - 6, (hy0 + hy1) // 2 - 3), 6, [(250, 250, 252), (232, 234, 238), (210, 212, 218)])
    hx0 = x0 + 2 * (MCB_W + MCB_GAP) + 26
    return b, (hx0, 420 + 112, hx0 + MCB_W - 52, 800 - 60)


def dyn_s2a(layer, t):
    cx, cy = 540, 600
    put(layer, soft(150, (66, 36, 22), 235, 1.2), cx + 105, cy - 105, min(1, 0.25 + t / 2.5))
    put(layer, soft(380, (255, 128, 28), 215, 2.2), cx, cy, 0.55 + 0.2 * math.sin(t * 5))
    for i in range(8):
        ph = (t * 0.3 + i / 8) % 1
        x = cx + 100 + math.sin(ph * 7 + i * 1.7) * 36
        y = cy - 150 - ph * 430
        put(layer, soft(int(28 + ph * 70), (178, 178, 186), 170, 1.6), x, y, (1 - ph) * 0.9 * min(1, t / 0.8))


def scene2(img, d, t, dur):
    split = dur * 0.5
    if t < split:
        layer = cached("s2a", build_s2a).copy()
        dyn_s2a(layer, t)
        finish(img, layer, t, split + 0.9)
        pill(img, d, W / 2, 270, "சூடான ஸ்விட்ச்", RED, "x", t)
    else:
        tt = t - split
        base, (lx0, ly0, lx1, ly1) = cached("s2b", build_s2b)
        layer = base.copy()
        k = ease((tt - 0.7) / 0.6)
        ld = ImageDraw.Draw(layer)
        top, bot = ly0 + 6, ly1 - 6 - 68
        yy = lerp(top, bot, k)
        col = [(250, 250, 252), (232, 234, 238)] if k < 0.5 else [(236, 70, 60), (200, 40, 34)]
        hgrad_rect(layer, (int(lx0 + 6), int(yy), int(lx1 - 6), int(yy + 68)), 6, [col[0], col[1], col[1]])
        layer = Image.blend(layer, _BLACK, 0.5 * k)
        ld = ImageDraw.Draw(layer)
        if k > 0.5:
            cxm = (lx0 + lx1) // 2
            f = F(60, True)
            dtext(ld, (cxm - tw("OFF", f) / 2, ly1 + 108), "OFF", f, (60, 220, 120))
        finish(img, layer, tt, dur - split)
        d = ImageDraw.Draw(img)
        pill(img, d, W / 2, 270, "என்ன செய்வது?", GRN, "v", tt)
        if ease((tt - 1.8) / 0.4) > 0:
            ctext(d, W / 2, 1345, "எலக்ட்ரீஷியனை அழையுங்கள்", 54, YEL)
    return ImageDraw.Draw(img)


# ---- scene 3: flickering light in a kitchen ----
def build_s3():
    b = wall(RW, RH, (190, 204, 222), (162, 178, 200))
    vgrad_rect(b, (0, 930, RW, RH), (110, 74, 46), (74, 50, 32))
    vgrad_rect(b, (0, 860, RW, 940), (168, 118, 76), (128, 88, 56))
    d = ImageDraw.Draw(b)
    d.line([(0, 860), (RW, 860)], fill=(190, 140, 96), width=4)
    sx, sy = 230, 700
    shadow(b, (sx - 60, sy - 60, sx + 60, sy + 60), 14, (6, 10), 10, 120)
    hgrad_rect(b, (sx - 60, sy - 60, sx + 60, sy + 60), 14, [(250, 250, 252), (232, 234, 238)])
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((sx - 60, sy - 60, sx + 60, sy + 60), 14, outline=(168, 170, 178), width=3)
    for dx in (-20, 20):
        d.rounded_rectangle((sx + dx - 5, sy - 22, sx + dx + 5, sy + 2), 3, fill=(60, 62, 70))
    d.ellipse((sx - 6, sy + 16, sx + 6, sy + 28), fill=(60, 62, 70))
    shadow(b, (650, 650, 870, 870), 70, (14, 18), 20, 150)
    hgrad_rect(b, (650, 650, 870, 860), 70, [(150, 156, 166), (222, 226, 234), (248, 250, 252), (186, 192, 202), (130, 136, 146)])
    hgrad_rect(b, (690, 618, 830, 660), 20, [(120, 126, 136), (200, 204, 212), (120, 126, 136)])
    d = ImageDraw.Draw(b)
    d.polygon([(660, 700), (590, 664), (600, 720), (664, 760)], fill=(196, 202, 212), outline=(120, 126, 136))
    d.arc((820, 670, 950, 810), -90, 90, fill=(40, 44, 54), width=22)
    d.rectangle((640, 858, 880, 884), fill=(36, 38, 46))
    pts = [(700, 884), (640, 940), (420, 960), (300, 900), (240, 790), (230, 760)]
    d.line(pts, fill=(30, 30, 34), width=9, joint="curve")
    return b


def scene3(img, d, t, dur):
    flick = [1, 1, 0.2, 1, 0.35, 0.9, 0.15, 1, 0.5, 1, 0.1, 0.8]
    b = flick[int(t * 7) % len(flick)] if t > 1.2 else 1.0
    on = b > 0.5
    layer = cached("s3", build_s3).copy()
    bx = 540 + 6 * math.sin(t * 2.2)
    by = 380
    ld = ImageDraw.Draw(layer)
    ld.line([(540, 0), (bx, by - 80)], fill=(40, 40, 44), width=7)
    put(layer, soft(440, (255, 236, 150), 235, 2.3), bx, by, b * 0.95)
    ld.rounded_rectangle((bx - 26, by - 84, bx + 26, by - 44), 8, fill=(120, 124, 132), outline=(60, 62, 70), width=2)
    ld.ellipse((bx - 68, by - 56, bx + 68, by + 80), fill=(255, int(190 + 50 * b), int(70 + 130 * b)), outline=(235, 235, 235), width=4)
    ld.ellipse((bx - 40, by - 36, bx - 8, by - 8), fill=(255, 255, 255))
    put(layer, soft(220, (255, 120, 30), 200, 2.0), 760, 780, 0.6 if on else 0.0)
    ld = ImageDraw.Draw(layer)
    ld.ellipse((748, 828, 772, 852), fill=(60, 230, 110) if on else (70, 90, 80))
    layer = Image.blend(layer, _BLACK, 0.38 * (1 - b))
    finish(img, layer, t, dur)
    d = ImageDraw.Draw(img)
    pill(img, d, W / 2, 270, "விளக்கு மினுங்குகிறது", RED, "x", t)
    return d


# ---- scene 4: tingle from a metal fridge ----
def build_s4():
    b = wall(RW, RH, (236, 232, 222), (214, 208, 196))
    d = ImageDraw.Draw(b)
    for x in range(0, RW, 90):
        d.line([(x, 380), (x, 940)], fill=(204, 200, 190), width=2)
    for y in range(380, 941, 90):
        d.line([(0, y), (RW, y)], fill=(204, 200, 190), width=2)
    vgrad_rect(b, (0, 940, RW, RH), (156, 122, 94), (96, 70, 50))
    d = ImageDraw.Draw(b)
    for x in range(-200, RW + 200, 170):
        d.line([(x, 940), (x - (x - RW / 2) * 0.35, RH)], fill=(120, 90, 66), width=3)
    sh = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((300, 940, 800, 1030), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    b.paste(sh, (0, 0), sh)
    shadow(b, (330, 150, 750, 990), 36, (20, 10), 22, 120)
    hgrad_rect(b, (330, 150, 750, 990), 36, [(160, 166, 178), (214, 220, 230), (246, 248, 252), (206, 212, 222), (146, 152, 164)])
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((330, 150, 750, 990), 36, outline=(120, 126, 138), width=4)
    d.line([(334, 440), (746, 440)], fill=(104, 110, 122), width=6)
    hgrad_rect(b, (706, 240, 724, 400), 8, [(90, 96, 108), (200, 206, 216), (90, 96, 108)])
    hgrad_rect(b, (706, 500, 724, 720), 8, [(90, 96, 108), (200, 206, 216), (90, 96, 108)])
    return b


def arcs_layer(seed):
    rr = random.Random(seed)
    S = 520
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    paths = []
    for _ in range(3):
        ang = rr.uniform(-1.2, 1.2)
        L = rr.uniform(130, 230)
        pts = [(S / 2, S / 2)]
        for j in range(1, 8):
            f = j / 7
            pts.append((S / 2 + math.cos(ang) * L * f + rr.uniform(-22, 22), S / 2 + math.sin(ang) * L * f + rr.uniform(-22, 22)))
        paths.append(pts)
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for p in paths:
        gd.line(p, fill=(255, 200, 40, 210), width=11, joint="curve")
    g = g.filter(ImageFilter.GaussianBlur(6))
    lay.alpha_composite(g)
    cd = ImageDraw.Draw(lay)
    for p in paths:
        cd.line(p, fill=(255, 255, 235, 255), width=3, joint="curve")
    return lay


def scene4(img, d, t, dur):
    layer = cached("s4", build_s4).copy()
    if t > 0.5 and int(t * 12) % 4 != 3:
        a = arcs_layer(int(t * 12))
        layer.paste(a, (715 - 260, 610 - 260), a)
    k = ease((t - 0.6) / 0.4)
    if k > 0:
        ld = ImageDraw.Draw(layer)
        s = 105 * k
        tx, ty = 180, 640
        ld.polygon([(tx, ty - s), (tx - s, ty + s * 0.8), (tx + s, ty + s * 0.8)], fill=YEL, outline=(150, 110, 0))
        f = F(int(110 * k) + 2, True)
        dtext(ld, (tx - tw("!", f) / 2, ty - s * 0.42), "!", f, NAVY)
    finish(img, layer, t, dur)
    d = ImageDraw.Draw(img)
    pill(img, d, W / 2, 270, "லேசான மின் அதிர்வு", RED, "x", t)
    return d


# ---- scene 5: safe ----
def scene5(img, d, t, dur):
    cx, cy = W / 2, 780
    put(img, soft(420, (40, 200, 110), 200, 2.0), cx, cy, 0.6)
    for k in range(2):
        ph = (t * 0.7 + k / 2) % 1
        r = 260 + ph * 200
        ring = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([W / 2 - r, 350 - r, W / 2 + r, 350 + r], outline=(60, 220, 130, int(220 * (1 - ph))), width=7)
        img.paste(ring, (0, int(cy - 350)), ring)
    rr = random.Random(9)
    for i in range(40):
        x0 = rr.randint(40, W - 40)
        v = rr.uniform(120, 300)
        y = -40 + ((t - 0.4) * v + rr.randint(0, 600)) % 1500 if t > 0.4 else -50
        col = rr.choice([YEL, (60, 220, 130), WHT, (255, 120, 90)])
        if y > 0 and y < 1420:
            put(img, soft(11, col, 255, 0.6), x0 + math.sin(t * 3 + i) * 20, y, 0.95)
    d = ImageDraw.Draw(img)
    k = ease(t / 0.5)
    r = int(250 * k)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GRN)
    p = ease((t - 0.4) / 0.6)
    pts = [(cx - 110, cy + 5), (cx - 30, cy + 90), (cx + 130, cy - 90)]
    if p > 0:
        seg1 = min(1, p * 2)
        e1 = (lerp(pts[0][0], pts[1][0], seg1), lerp(pts[0][1], pts[1][1], seg1))
        d.line([pts[0], e1], fill=WHT, width=40, joint="curve")
        if p > 0.5:
            s2 = (p - 0.5) * 2
            e2 = (lerp(pts[1][0], pts[2][0], s2), lerp(pts[1][1], pts[2][1], s2))
            d.line([pts[1], e2], fill=WHT, width=40, joint="curve")
    ctext(d, cx, 1110, "பாதுகாப்பாக இருங்கள்!", 84, YEL)
    if ease((t - 1.5) / 0.5) > 0:
        ctext(d, cx, 1260, "Hire Helper", 76, WHT)
    return d


SCENES = [scene1, scene2, scene3, scene4, scene5]


def main():
    script = json.load(open(os.path.join(HERE, "script.json")))["scenes"]
    durs = []
    for s in script:
        a = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/s{s['id']}.wav"]))
        durs.append(a + 0.9)
    # padded audio per scene
    lst = []
    for s, d_ in zip(script, durs):
        out = f"{WORK}/p{s['id']}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WORK}/s{s['id']}.wav", "-af", f"apad=whole_dur={d_}", "-ar", "44100", "-ac", "1", out], check=True)
        lst.append(f"file '{out}'")
    open(f"{WORK}/list.txt", "w").write("\n".join(lst))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt", "-c", "copy", f"{WORK}/audio.wav"], check=True)

    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", f"{WORK}/audio.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", f"{WORK}/video.mp4"], stdin=subprocess.PIPE)
    frames = 0
    for si, (s, fn, dur) in enumerate(zip(script, SCENES, durs)):
        n = int(dur * FPS)
        caps = s["caption"]
        lens = [len(c) for c in caps]
        for fi in range(n):
            t = fi / FPS
            img = BG.copy()
            d = ImageDraw.Draw(img)
            header(d, si)
            d = fn(img, d, t, dur) or ImageDraw.Draw(img)
            d = ImageDraw.Draw(img)
            # caption chunk by voiced portion (voice = dur-0.9)
            vt = min(1.0, t / max(0.1, dur - 0.9))
            acc, ci = 0, 0
            for i, l in enumerate(lens):
                acc += l / sum(lens)
                if vt <= acc:
                    ci = i
                    break
                ci = i
            caption_box(d, caps[ci])
            ff.stdin.write(img.tobytes())
            frames += 1
    ff.stdin.close()
    ff.wait()
    print("frames", frames, "duration", round(frames / FPS, 1))


main()
