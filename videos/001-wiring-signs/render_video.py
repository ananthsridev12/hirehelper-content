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


# ---------- scenes ----------
def scene1(img, d, t, dur):
    cx, cy = W / 2, 760
    paste_glow(img, GLOW_Y, cx, cy, 0.55 + 0.25 * math.sin(t * 4))
    d = ImageDraw.Draw(img)
    s = 230 * (1 + 0.04 * math.sin(t * 5)) * ease(t / 0.5)
    d.ellipse([cx - 280, cy - 280, cx + 280, cy + 280], outline=YEL, width=10)
    bolt(d, cx, cy, s)
    ctext(d, cx, 1090, "வயரிங்கில்", 96, YEL)
    ctext(d, cx, 1210, "3 எச்சரிக்கை அறிகுறிகள்", 76, WHT)
    for i in range(3):
        k = ease((t - 1.0 - i * 0.5) / 0.35)
        if k > 0:
            x = cx + (i - 1) * 190
            r = int(54 * k)
            d.ellipse([x - r, 1370 - r, x + r, 1370 + r], fill=YEL)
            if k > 0.8:
                ctext(d, x, 1338, str(i + 1), 62, NAVY)
    return d


def switch_plate(d, cx, cy):
    d.rounded_rectangle([cx - 200, cy - 200, cx + 200, cy + 200], 36, fill=(236, 236, 238), outline=(150, 154, 162), width=6)
    d.rounded_rectangle([cx - 70, cy - 110, cx + 70, cy + 110], 18, fill=(70, 76, 86))
    d.rounded_rectangle([cx - 56, cy - 100, cx + 56, cy - 4], 12, fill=(244, 244, 246))
    for sx in (cx - 165, cx + 165):
        d.ellipse([sx - 12, cy - 12, sx + 12, cy + 12], fill=(160, 164, 170))


def mcb(d, cx, cy, off_k):
    d.rounded_rectangle([cx - 140, cy - 230, cx + 140, cy + 230], 28, fill=(244, 245, 247), outline=(130, 136, 146), width=6)
    d.rounded_rectangle([cx - 80, cy - 130, cx + 80, cy + 130], 14, fill=(48, 52, 60))
    ty = lerp(cy - 120, cy + 4, off_k)
    d.rounded_rectangle([cx - 66, ty, cx + 66, ty + 112], 10, fill=(RED if off_k > 0.5 else (240, 240, 242)))
    ctext(d, cx, cy + 250, "OFF" if off_k > 0.5 else "ON", 60, GRN if off_k > 0.5 else RED, True)


def scene2(img, d, t, dur):
    cx, cy = W / 2, 820
    split = dur * 0.5
    if t < split:
        k = 0.7 + 0.3 * math.sin(t * 6)
        paste_glow(img, GLOW_O, cx, cy, k)
        d = ImageDraw.Draw(img)
        switch_plate(d, cx, cy)
        d.polygon([(cx + 90, cy - 200), (cx + 200, cy - 200), (cx + 200, cy - 80), (cx + 150, cy - 120), (cx + 120, cy - 90)], fill=(60, 36, 24))
        for i in range(4):
            ph = (t * 0.9 + i * 0.25) % 1
            pts = [(cx + 20 + i * 36 - 50 + math.sin(ph * 9 + i) * 16, cy - 210 - ph * 320) for _ in range(1)]
            x, y = pts[0]
            r = 14 + ph * 26
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ov).ellipse([x - r, y - r, x + r, y + r], fill=(190, 190, 195, int(150 * (1 - ph))))
            img.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(img)
        pill(img, d, W / 2, 420, "சூடான ஸ்விட்ச்", RED, "x", t)
    else:
        tt = t - split
        mcb(d, cx, cy, ease((tt - 0.6) / 0.6))
        pill(img, d, W / 2, 420, "என்ன செய்வது?", GRN, "v", tt)
        k = ease((tt - 1.8) / 0.4)
        if k > 0:
            ctext(d, cx, 1170, "எலக்ட்ரீஷியனை அழையுங்கள்", 56, YEL)
    return d


def scene3(img, d, t, dur):
    cx = W / 2
    flick = [1, 1, 0.2, 1, 0.35, 0.9, 0.15, 1, 0.5, 1, 0.1, 0.8]
    idx = int(t * 7) % len(flick)
    b = flick[idx] if t > 1.2 else 1
    on = b > 0.5
    paste_glow(img, GLOW_Y, cx, 760, b * 0.95)
    d = ImageDraw.Draw(img)
    d.line([(cx, 330), (cx, 600)], fill=(150, 154, 162), width=8)
    d.rounded_rectangle([cx - 46, 590, cx + 46, 660], 10, fill=(120, 124, 132))
    col = (255, int(190 + 50 * b), int(60 + 120 * b))
    d.ellipse([cx - 130, 640, cx + 130, 900], fill=col, outline=(240, 240, 240), width=6)
    # appliance
    d.rounded_rectangle([cx - 230, 1040, cx + 230, 1290], 30, fill=(70, 78, 96), outline=(150, 160, 180), width=6)
    d.ellipse([cx + 120, 1100, cx + 190, 1170], fill=(GRN if on else (90, 90, 90)))
    d.rounded_rectangle([cx - 190, 1100, cx - 20, 1230], 16, fill=(40, 46, 62))
    ctext(d, cx - 105, 1135, "ON", 56, YEL if on else (110, 110, 110), True)
    d.line([(cx - 230, 1160), (cx - 330, 1160), (cx - 330, 1330)], fill=(120, 126, 140), width=10)
    pill(img, d, W / 2, 420, "விளக்கு மினுங்குகிறது", RED, "x", t)
    return d


def scene4(img, d, t, dur):
    cx = W / 2
    d.rounded_rectangle([cx - 190, 560, cx + 190, 1230], 34, fill=(196, 202, 212), outline=(120, 128, 142), width=6)
    d.line([(cx - 190, 880), (cx + 190, 880)], fill=(130, 136, 150), width=6)
    d.rounded_rectangle([cx + 120, 700, cx + 146, 820], 10, fill=(100, 106, 120))
    # tingle sparks
    for i in range(7):
        ph = (t * 2.4 + i * 0.37) % 1
        side = -1 if i % 2 else 1
        x0 = cx + side * (200 + 30 * math.sin(i))
        y0 = 620 + i * 90
        a = ease(1 - abs(ph - 0.5) * 2)
        if a > 0.2:
            pts = [(x0, y0)]
            for j in range(1, 5):
                pts.append((x0 + side * (j * 22) + (14 if j % 2 else -14), y0 + j * 18 * (1 if j % 2 else 0.6)))
            d.line(pts, fill=YEL, width=8, joint="curve")
    # warning triangle
    k = ease((t - 0.6) / 0.4)
    if k > 0:
        s = 110 * k
        tx, ty = cx + 330, 1130
        d.polygon([(tx, ty - s), (tx - s, ty + s * 0.8), (tx + s, ty + s * 0.8)], fill=YEL)
        ctext(d, tx, ty - s * 0.35, "!", int(120 * k), NAVY)
    pill(img, d, W / 2, 420, "லேசான மின் அதிர்வு", RED, "x", t)
    return d


def scene5(img, d, t, dur):
    cx, cy = W / 2, 760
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
    k2 = ease((t - 1.5) / 0.5)
    if k2 > 0:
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
