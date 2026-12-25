"""Animated Tamil explainer: 1080x1920, 24fps. Pixabay photos (slow zoom) + animated captions + ElevenLabs voice.
usage: python3 render.py   (reads work/p1..p5.jpg, work/s1..s5.mp3; writes video002-low-pressure.mp4)"""
import re, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H, FPS = 1080, 1920, 24
HERE = os.path.dirname(os.path.abspath(__file__))
WK = os.path.join(HERE, "work")
N = "/usr/share/fonts/truetype/noto/"
TB, TR, LB, LR = N+"NotoSansTamil-Bold.ttf", N+"NotoSansTamil-Regular.ttf", N+"NotoSans-Bold.ttf", N+"NotoSans-Regular.ttf"
YEL, WHT, NAVY = (255, 200, 0), (255, 255, 255), (14, 24, 44)

SCENES = [
    ("1", "தண்ணீர் மெதுவாக வருகிறதா?", "எளிய சோதனைகளைச் செய்து பாருங்கள்"),
    ("சோதனை 1", "ஒரே குழாயிலா? வீடு முழுவதுமா?", "முதலில் இதைக் கவனியுங்கள்"),
    ("சோதனை 2", "ஒரே குழாயில் என்றால்", "குழாய் முனை / ஷவர் தலையில் அழுக்கு அடைத்திருக்கலாம். தண்ணீரை நிறுத்தி, கழற்றிச் சுத்தம் செய்யுங்கள்"),
    ("சோதனை 3", "வீடு முழுவதும் என்றால்", "மெயின் வால்வு முழுமையாகத் திறந்திருக்கிறதா? தொட்டியில் தண்ணீர் இருக்கிறதா?"),
    ("முடிவு", "சரியாகவில்லையா?", "அனுபவமுள்ள பிளம்பரை அழைத்துச் சோதிக்கச் சொல்லுங்கள்"),
]


def runs(t):
    for m in re.finditer(r'[\u0B80-\u0BFF\u200c\u200d]+(?:[ \u2014!?,.\-/]+[\u0B80-\u0BFF\u200c\u200d]+)*|[^\u0B80-\u0BFF]+', t):
        s = m.group(0)
        yield s, bool(re.search(r'[\u0B80-\u0BFF]', s))


_fc = {}
def font(sz, bold, tamil):
    k = (sz, bold, tamil)
    if k not in _fc:
        _fc[k] = ImageFont.truetype((TB if bold else TR) if tamil else (LB if bold else LR), sz, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]

_p = ImageDraw.Draw(Image.new("RGB", (4, 4)))
def tw(t, sz, bold):
    return sum(_p.textlength(s, font=font(sz, bold, ta)) for s, ta in runs(t))

def wrap(t, sz, bold, maxw):
    lines, cur = [], ""
    for w in t.split(" "):
        c = (cur + " " + w).strip()
        if tw(c, sz, bold) <= maxw: cur = c
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def draw_line(d, cx, y, t, sz, fill, bold):
    x = cx - tw(t, sz, bold) / 2
    for s, ta in runs(t):
        f = font(sz, bold, ta); d.text((x, y), s, font=f, fill=fill); x += d.textlength(s, font=f)

def ease(x):
    x = max(0., min(1., x)); return x*x*(3-2*x)

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())


def cover(img):
    w, h = img.size; s = max(W/w, H/h) * 1.15
    return img.resize((int(w*s), int(h*s)), Image.LANCZOS)


def caption_layer(title, sub, idx):
    """RGBA overlay with static elements (no animation): top chip, caption card."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # top gradient
    g = Image.new("L", (1, 340)); g.putdata([int(200*(1-i/340)**1.5) for i in range(340)])
    L.paste(Image.new("RGBA", (W, 340), NAVY+(255,)), (0, 0), g.resize((W, 340)))
    draw_line(d, W/2, 70, "Hire Helper  •  வீட்டுப் பாதுகாப்பு", 44, WHT, True)
    # card
    tl = wrap(title, 72, True, 900); sl = wrap(sub, 44, False, 900)
    hh = 60 + len(tl)*100 + 20 + len(sl)*66 + 50
    y0 = H - 200 - hh
    card = Image.new("RGBA", (W-100, hh), NAVY+(225,))
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, card.size[0]-1, hh-1], 44, fill=255)
    L.paste(card, (50, y0), m)
    y = y0 + 50
    for t in tl: draw_line(d, W/2, y, t, 72, YEL, True); y += 100
    y += 20
    for t in sl: draw_line(d, W/2, y, t, 44, WHT, False); y += 66
    return L, y0, hh


def bg_gradient():
    g = Image.new("L", (1, 900)); g.putdata([int(150*(i/900)**1.6) for i in range(900)])
    return Image.new("RGBA", (W, 900), NAVY+(255,)), g.resize((W, 900))


def main():
    # build voice track with 0.6s lead-in and 1.0s gaps per scene
    clips = [os.path.join(WK, f"s{i+1}.mp3") for i in range(5)]
    durs = [dur(c) for c in clips]
    LEAD, TAIL = 0.5, 1.2
    seg = [LEAD + d + TAIL for d in durs]
    seg[-1] += 1.8  # end card
    inputs, flt = [], []
    for i, c in enumerate(clips):
        inputs += ["-i", c]
        flt.append(f"[{i}:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad=whole_dur={seg[i]}[a{i}]")
    flt.append("".join(f"[a{i}]" for i in range(5)) + "concat=n=5:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(flt), "-map", "[out]", os.path.join(WK, "voice.wav")], check=True)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", os.path.join(WK, "voice.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                            "-c:a", "aac", "-b:a", "160k", "-shortest", os.path.join(HERE, "video002-low-pressure.mp4")], stdin=subprocess.PIPE)
    gb, gm = bg_gradient()
    total = 0
    for i, (badge, title, sub) in enumerate(SCENES):
        photo = cover(Image.open(os.path.join(WK, f"p{i+1}.jpg")).convert("RGB"))
        layer, y0, hh = caption_layer(title, sub, i)
        nf = int(round(seg[i]*FPS)); pw, ph = photo.size
        for f in range(nf):
            t = f / FPS; k = f / nf
            zoom = 1.0 + 0.10*k
            cw, ch = W/zoom/ (pw/ (W*1.15) if False else 1), H/zoom
            # crop window of size (pw/1.15/zoom, ph/1.15/zoom)->resize; pan slowly
            cw, ch = pw/1.15/zoom, ph/1.15/zoom
            cx = pw/2 + (k-0.5)*pw*0.04*(1 if i % 2 == 0 else -1); cy = ph/2
            box = (cx-cw/2, cy-ch/2, cx+cw/2, cy+ch/2)
            fr = photo.crop(tuple(int(v) for v in box)).resize((W, H), Image.BILINEAR).convert("RGBA")
            fr.paste(gb, (0, H-900), gm)
            # animated caption: slide up + fade (0.3..0.9s)
            a = ease((t-0.3)/0.6); off = int((1-a)*120)
            ly = layer.copy() if False else layer
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ov.paste(layer.crop((0, 0, W, 340)), (0, 0))
            ov.paste(layer.crop((0, y0, W, y0+hh)), (0, y0+off))
            if a < 1:
                al = ov.split()[3].point(lambda v: int(v*a if True else v)); 
                top = layer.crop((0, 0, W, 340))
                ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ov2.paste(top, (0, 0))
                body = layer.crop((0, y0, W, y0+hh)); b = body.split()[3].point(lambda v: int(v*a)); body.putalpha(b)
                ov2.paste(body, (0, y0+off), body); ov = ov2
            fr = Image.alpha_composite(fr, ov)
            d = ImageDraw.Draw(fr)
            # badge pop-in
            p = ease((t-0.15)/0.35); r = int(54*p)
            if r > 4:
                bx, by = 140, 330
                d.ellipse([bx-r*1.9 if False else bx-r, by-r, bx+r, by+r], fill=YEL)
            if p > 0.5:
                s = badge if len(badge) < 3 else None
            # badge text pill
            bw = int((tw(badge, 40, True)+70)*p)
            if bw > 20:
                d.rounded_rectangle([60, 290, 60+bw, 370], 40, fill=YEL)
                if p > 0.9: draw_line(d, 60+bw/2, 298, badge, 40, NAVY, True)
            # progress bar
            gt = (total + f) / (sum(int(round(s*FPS)) for s in seg))
            d.rectangle([0, H-14, W, H], fill=(255, 255, 255, 60)); d.rectangle([0, H-14, int(W*gt), H], fill=YEL)
            if i == 4 and t > seg[i]-1.8:
                draw_line(d, W/2, H-110, "இந்த வீடியோவில் AI குரல் பயன்படுத்தப்பட்டுள்ளது", 34, WHT, False)
            enc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
        total += nf
    enc.stdin.close(); enc.wait()


main()
