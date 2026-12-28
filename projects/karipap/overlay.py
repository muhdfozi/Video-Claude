"""Overlay motion-graphic video karipap.
  python3 projects/karipap/overlay.py preview|final        -> build/preview_video.mp4 | build/video.mp4
  python3 projects/karipap/overlay.py test <saat> ...       -> build/test/ov_*.jpg"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FPS = 24
F = lambda n: os.path.join(ROOT, "assets", "fonts", n)
BANG, PB, PXB = F("Bangers-Regular.ttf"), F("Poppins-Bold.ttf"), F("Poppins-ExtraBold.ttf")
DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CAPS = json.load(open(os.path.join(HERE, "captions.json")))
VT = json.load(open(os.path.join(HERE, "vo_timing.json")))
LS = [l["start"] for l in VT["lines"]]
src = open(os.path.join(HERE, "blender", "shots.py")).read()
END = VT["lines"][-1]["end"] + 1.6
_s = src[src.index("SHOTS = ["): src.index("\n\n\ndef span")]
SHOTS = eval(_s[8:].replace("LS[", "LS[").replace("END", str(END)))
STARTS = {}; g = 0
for sid, a, b in SHOTS:
    n = round(b * FPS) - round(a * FPS); STARTS[sid] = (g, n, a); g += n
TOTAL = g


def W(word, line=None, nth=0, off=0.0):
    hits = [c for c in CAPS if word.lower() in c["w"].lower() and (line is None or c["line"] == line)]
    return (hits[min(nth, len(hits) - 1)]["t"] if hits else 0) + off


def font(path, size, cache={}):
    size = max(6, int(size)); k = (path, size)
    if k not in cache: cache[k] = ImageFont.truetype(path, size)
    return cache[k]


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x, s=1.7): x = max(0.0, min(1.0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))


TEAL = (14, 38, 40); CREAM = (248, 244, 232); YEL = (255, 222, 40); RED = (225, 60, 55); GREEN = (40, 170, 90); GOLD = (242, 190, 60)


# ------------------------------------------------------------------ primitif (dilukis pada skala 1080 kemudian diskala)
def rr(d, box, r, **kw): d.rounded_rectangle(box, r, **kw)


def card(w, h, title, tag=None, dot=RED):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w, h), 26, fill=TEAL + (255,))
    rr(d, (10, 74, w - 10, h - 10), 18, fill=CREAM + (255,))
    d.ellipse((26, 26, 48, 48), fill=dot)
    d.text((62, 37), title, font=font(PB, 30), fill=(255, 255, 255), anchor="lm")
    if tag: d.text((w - 26, 37), tag, font=font(PB, 24), fill=GOLD, anchor="rm")
    return im, d


def place(base, im, cx, cy, sc, alpha=1.0, rot=0.0, shadow=True):
    if sc <= 0.02 or alpha <= 0.01: return
    w, h = int(im.width * sc), int(im.height * sc)
    if w < 3 or h < 3: return
    c = im.resize((w, h), Image.LANCZOS)
    if rot: c = c.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: c.putalpha(c.getchannel("A").point(lambda a: int(a * alpha)))
    if shadow:
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.getchannel("A").point(lambda a: int(a * 0.4)))
        sh = sh.filter(ImageFilter.GaussianBlur(max(2, 12 * sc)))
        base.alpha_composite(sh, (int(cx - c.width / 2 + 8 * sc), int(cy - c.height / 2 + 18 * sc)))
    base.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))


def appear(t, t0, dur=0.35):
    """skala pop (back-ease) dari t0."""
    if t < t0: return 0.0
    return back((t - t0) / dur, 1.6)


def fly(base, im, t, t0, src, dst, S, W_, H_, scale=1.0, rot0=-20):
    if t < t0: return
    u = ease((t - t0) / 0.38); b = back((t - t0) / 0.45, 1.4)
    x = lerp(src[0], dst[0], u) * W_; y = lerp(src[1], dst[1], u) * H_
    s = lerp(0.15, 1.0, b) * S * scale
    place(base, im, x, y, s, rot=lerp(rot0, -2, u) + 0.8 * math.sin((t - t0) * 2))


def big_text(txt, size, col=(255, 255, 255), stroke=(15, 15, 15), fnt=None, sw=None):
    f = font(fnt or PXB, size); sw = sw if sw is not None else max(3, size // 14)
    w = int(f.getlength(txt)) + sw * 4 + 10; h = int(size * 1.45) + sw * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), txt, font=f, fill=col, anchor="mm", stroke_width=sw, stroke_fill=stroke)
    return im


def pill(text, sub=None):
    f = font(PXB, 34); tw = int(f.getlength(text)); w = tw + 80; h = 70 if not sub else 100
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w, h), 22, fill=(16, 36, 44, 235), outline=(255, 255, 255, 60), width=2)
    d.text((w / 2, 35), text, font=f, fill=(255, 255, 255), anchor="mm")
    if sub is not None:
        n, k = sub; dw = (w - 80) / n
        for i in range(n):
            d.rounded_rectangle((40 + i * dw + 4, 76, 40 + (i + 1) * dw - 4, 84), 3, fill=GOLD if i <= k else (80, 100, 108))
    return im


def stamp(text, col=GREEN):
    tick = text.endswith("✓"); text = text.rstrip(" ✓")
    f = font(PXB, 64); w = int(f.getlength(text)) + 80 + (70 if tick else 0); h = 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (4, 4, w - 4, h - 4), 22, outline=col, width=10, fill=(255, 255, 255, 230))
    d.text((40, h / 2), text, font=f, fill=col, anchor="lm")
    if tick:
        x = w - 80; d.line((x, 62, x + 18, 82, x + 50, 40), fill=col, width=12, joint="curve")
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)


# ------------------------------------------------------------------ kad khusus
RECEIPT = [("tepung", "Tepung gandum 1.5kg", "4.50"), ("marjerin", "Marjerin 250g", "3.00"), ("kentang", "Kentang 3kg", "13.00"),
           ("bawang", "Bawang & cili", "3.00"), ("rempah", "Rempah kari, garam", "3.50"), ("minyak", "Minyak goreng", "7.00"),
           ("gas", "Gas", "3.00"), ("plastik", "Plastik", "3.00")]


def receipt(t, show_total=False):
    w, h = 560, 150 + 52 * len(RECEIPT) + 90
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # kertas resit bergerigi
    d.rectangle((0, 0, w, h - 14), fill=(252, 250, 244, 255))
    for x in range(0, w, 28): d.polygon([(x, h - 14), (x + 14, h), (x + 28, h - 14)], fill=(252, 250, 244, 255))
    d.text((w / 2, 50), "RESIT BAHAN", font=font(PXB, 36), fill=(30, 30, 30), anchor="mm")
    d.text((w / 2, 92), "untuk 100 biji karipap", font=font(PB, 24), fill=(120, 120, 120), anchor="mm")
    d.line((30, 120, w - 30, 120), fill=(180, 180, 180), width=2)
    y = 150
    for key, label, rm in RECEIPT:
        tt = W(key, 2)
        if t >= tt:
            a = int(255 * clamp((t - tt) / 0.2))
            d.text((34, y), label, font=font(PB, 27), fill=(40, 40, 40, a), anchor="lm")
            d.text((w - 34, y), "RM" + rm, font=font(PXB, 27), fill=(40, 40, 40, a), anchor="rm")
        y += 52
    d.line((30, y - 10, w - 30, y - 10), fill=(120, 120, 120), width=3)
    if show_total:
        d.text((34, y + 32), "JUMLAH", font=font(PXB, 34), fill=(30, 30, 30), anchor="lm")
        d.text((w - 34, y + 32), "RM40.00", font=font(PXB, 40), fill=RED, anchor="rm")
    return im


def split_bar(parts, t, t_list):
    """parts: [(label, sen, colour)] bar seringgit dibelah."""
    w, h = 900, 300
    im, d = card(w, h, "Seringgit dibelah", "RM1")
    x = 40; tot = sum(p[1] for p in parts)
    for (lab, sen, col), tt in zip(parts, t_list):
        pw = (w - 80) * sen / tot
        k = clamp((t - tt) / 0.3) if tt is not None else 1.0
        if k > 0:
            rr(d, (x + 4, 110, x + 4 + (pw - 8) * k, 200), 14, fill=col)
            if k > 0.6:
                d.text((x + pw / 2, 155), f"{sen} sen", font=font(PXB, 44), fill=(255, 255, 255), anchor="mm")
                d.text((x + pw / 2, 240), lab, font=font(PB, 28), fill=(40, 40, 40), anchor="mm")
        x += pw
    return im


BILLS = [("sewa", "Sewa tapak", "RM500"), ("pembantu", "Gaji pembantu", "RM1,500"), ("minyak", "Minyak kereta", "RM300"),
         ("bil", "Bil api & air", "RM200"), ("lesen", "Lesen & alat", "RM300")]


def bills(t):
    w, h = 640, 140 + 70 * len(BILLS) + 110
    im, d = card(w, h, "Kos bulanan", "TETAP")
    y = 120
    for key, lab, rm in BILLS:
        tt = W(key, 5)
        k = clamp((t - tt) / 0.25)
        if k > 0:
            xo = int((1 - ease(k)) * 80)
            d.text((40 + xo, y + 20), lab, font=font(PB, 32), fill=(40, 40, 40), anchor="lm")
            d.text((w - 40 + xo, y + 20), rm, font=font(PXB, 34), fill=RED, anchor="rm")
        y += 70
    d.line((30, y + 6, w - 30, y + 6), fill=(120, 120, 120), width=3)
    tt = W("RM2,800", 5)
    if t >= tt:
        d.text((40, y + 56), "JUMLAH", font=font(PXB, 36), fill=(30, 30, 30), anchor="lm")
        d.text((w - 40, y + 56), "RM2,800", font=font(PXB, 46), fill=RED, anchor="rm")
    return im


def equation(t):
    w, h = 900, 380
    im, d = card(w, h, "Untung kasar diperlukan", "SEBULAN", dot=GOLD)
    steps = [("RM8,000", W("8,000", 6), (40, 40, 40)), ("+", W("tambah", 6), (120, 120, 120)), ("RM2,800", W("2,800", 6), RED)]
    x = 60
    for txt, tt, col in steps:
        if t >= tt:
            d.text((x, 165), txt, font=font(PXB, 64), fill=col, anchor="lm")
        x += font(PXB, 64).getlength(txt) + 36
    tt = W("RM10,800", 6)
    if t >= tt:
        k = back((t - tt) / 0.35)
        f = font(PXB, int(96 * max(0.2, k)))
        d.text((w / 2, 290), "= RM10,800", font=f, fill=GREEN, anchor="mm")
    return im


def counter(val, label, sub=None, col=YEL):
    txt = f"{int(val):,}"
    im = Image.new("RGBA", (900, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((450, 140), txt, font=font(PXB, 170), fill=col, anchor="mm", stroke_width=10, stroke_fill=(15, 15, 15))
    d.text((450, 260), label, font=font(PXB, 46), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(15, 15, 15))
    if sub: d.text((450, 30), sub, font=font(PB, 36), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(15, 15, 15))
    return im


def calendar(t, t0, t1):
    w, h = 700, 620
    im, d = card(w, h, "Hari berniaga", "26 HARI")
    k = clamp((t - t0) / max(0.1, t1 - t0))
    for i in range(30):
        x = 50 + (i % 7) * 87; y = 120 + (i // 7) * 92
        off = i in (6, 13, 20, 27)  # cuti
        rr(d, (x, y, x + 76, y + 80), 12, fill=(230, 226, 214) if off else (255, 255, 255), outline=(200, 196, 186), width=2)
        d.text((x + 38, y + 24), str(i + 1), font=font(PB, 24), fill=(120, 120, 120), anchor="mm")
        idx = sum(1 for j in range(i + 1) if j not in (6, 13, 20, 27))
        if not off and idx <= 26 * k:
            d.line((x + 24, y + 56, x + 34, y + 66, x + 54, y + 44), fill=GREEN, width=6)
    return im


def triple(t):
    im = Image.new("RGBA", (1000, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    data = [("BUAT", "750", W("750", 9), (255, 255, 255)), ("JUAL", "720", W("720", 9), YEL), ("LEBIH", "30", W("720", 9, off=0.6), (255, 120, 110))]
    for i, (lab, val, tt, col) in enumerate(data):
        if t < tt: continue
        k = back((t - tt) / 0.3)
        cx = 170 + i * 330
        rr(d, (cx - 150, 20, cx + 150, 280), 26, fill=(16, 36, 44, 230))
        d.text((cx, 80), lab, font=font(PXB, 40), fill=(220, 230, 230), anchor="mm")
        d.text((cx, 185), val, font=font(PXB, int(110 * min(1.1, k))), fill=col, anchor="mm")
    return im


def waterfall(t):
    w, h = 900, 760
    im, d = card(w, h, "Semakan sebulan", "26 HARI", dot=GREEN)
    rows = [("Jualan", 18720, GREEN, W("RM18,720", 10)), ("Kos bahan", -7800, RED, W("bahan", 10)),
            ("Kos bulanan", -2800, RED, W("bulanan", 10)), ("Untung bersih", 8120, GOLD, W("RM8,120", 10))]
    scale = (w - 120) / 18720; run = 0; y = 120
    for lab, v, col, tt in rows:
        k = clamp((t - tt) / 0.35)
        if k > 0:
            if lab == "Untung bersih": x0, x1 = 60, 60 + 8120 * scale
            elif v > 0: x0, x1 = 60, 60 + v * scale
            else: x1 = 60 + run * scale; x0 = x1 + v * scale
            xe = x0 + (x1 - x0) * ease(k)
            rr(d, (x0, y + 50, max(x0 + 8, xe), y + 120), 12, fill=col)
            d.text((60, y + 22), lab, font=font(PB, 30), fill=(60, 60, 60), anchor="lm")
            d.text((w - 60, y + 22), ("−" if v < 0 else "") + f"RM{abs(v):,}", font=font(PXB, 34), fill=col if col != GOLD else (190, 130, 20), anchor="rm")
        if lab != "Untung bersih": run += v
        y += 150
    return im


def map_card(t):
    w, h = 820, 620
    im, d = card(w, h, "Letak kat kedai orang", "CARA 1", dot=GOLD)
    d.rectangle((20, 84, w - 20, h - 20), fill=(222, 236, 222))
    for (x0, y0, x1, y1) in ((20, 300, w - 20, 340), (380, 84, 420, h - 20), (20, 500, w - 20, 530)):
        d.rectangle((x0, y0, x1, y1), fill=(250, 250, 250))
    pins = [("Kedai runcit", 0.22, 0.42, W("runcit", 13)), ("Kantin kilang", 0.72, 0.3, W("kantin", 13)), ("Stesen minyak", 0.55, 0.78, W("stesen", 13))]
    for lab, px, py, tt in pins:
        if t < tt: continue
        k = back((t - tt) / 0.3); x = px * w; y = py * h
        r = 26 * k
        d.ellipse((x - r, y - 2 * r, x + r, y), fill=RED); d.polygon([(x - r * 0.7, y - r * 0.6), (x + r * 0.7, y - r * 0.6), (x, y + r * 0.6)], fill=RED)
        d.ellipse((x - r * 0.4, y - r * 1.4, x + r * 0.4, y - r * 0.6), fill=(255, 255, 255))
        if k > 0.7:
            tw = font(PB, 28).getlength(lab)
            rr(d, (x - tw / 2 - 14, y + 20, x + tw / 2 + 14, y + 66), 12, fill=(16, 36, 44))
            d.text((x, y + 43), lab, font=font(PB, 28), fill=(255, 255, 255), anchor="mm")
    return im


def compare(t):
    w, h = 900, 520
    im, d = card(w, h, "Potongan kedai vs sewa", "SEBULAN", dot=RED)
    t1 = W("RM4,680", 15); t2 = W("sewa", 15)
    if t >= t1:
        k = ease((t - t1) / 0.5)
        d.text((60, 150), "Potongan 25 sen × 720 × 26", font=font(PB, 28), fill=(80, 80, 80), anchor="lm")
        rr(d, (60, 190, 60 + 780 * k, 290), 14, fill=RED)
        d.text((80, 240), f"RM{int(4680 * k):,}", font=font(PXB, 56), fill=(255, 255, 255), anchor="lm")
    if t >= t2:
        k = ease((t - t2) / 0.4)
        d.text((60, 350), "Sewa tapak", font=font(PB, 28), fill=(80, 80, 80), anchor="lm")
        rr(d, (60, 390, 60 + max(10, 780 * 500 / 4680 * k), 470), 14, fill=(120, 130, 140))
        d.text((60 + 780 * 500 / 4680 + 24, 430), "RM500", font=font(PXB, 48), fill=(60, 60, 60), anchor="lm")
    return im


def channels(t):
    rows = [("Tempahan awal", "420 / hari", "RM6,552", W("420", 20), (40, 140, 220)), ("Letak kat kedai", "200 / hari", "RM1,430", W("200", 20), (240, 150, 40)),
            ("Sejuk beku", "12 pek / hari", "RM1,872", W("12", 20), (90, 190, 230)), ("Majlis", "5 / bulan", "RM1,000", W("majlis", 20), (200, 80, 160))]
    w, h = 900, 140 + 120 * len(rows) + 40
    im, d = card(w, h, "Gabung 4 cara", "UNTUNG SEBULAN", dot=GREEN)
    y = 120
    for lab, qty, rm, tt, col in rows:
        k = clamp((t - tt) / 0.3)
        if k > 0:
            rr(d, (40, y + 8, 40 + 18, y + 100), 6, fill=col)
            d.text((80, y + 34), lab, font=font(PXB, 34), fill=(40, 40, 40), anchor="lm")
            d.text((80, y + 78), qty, font=font(PB, 28), fill=(110, 110, 110), anchor="lm")
            d.text((w - 40, y + 55), rm, font=font(PXB, 44), fill=col, anchor="rm")
        y += 120
    return im


def recap(t):
    rows = [("KEDAI ORANG", "supaya orang kenal", W("kedai", 24), (240, 150, 40)), ("TEMPAHAN AWAL", "untuk untung", W("Tempahan", 24), (40, 140, 220)),
            ("SEJUK BEKU", "untuk pendapatan stabil", W("Sejuk", 24), (90, 190, 230))]
    im = Image.new("RGBA", (900, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (a, b, tt, col) in enumerate(rows):
        if t < tt: continue
        k = back((t - tt) / 0.3); y = 20 + i * 195; xo = int((1 - min(1, k)) * 200)
        rr(d, (20 + xo, y, 880 + xo, y + 170), 26, fill=(16, 36, 44, 235))
        rr(d, (20 + xo, y, 60 + xo, y + 170), 14, fill=col)
        d.text((100 + xo, y + 62), a, font=font(PXB, 52), fill=(255, 255, 255), anchor="lm")
        d.text((100 + xo, y + 124), b, font=font(PB, 34), fill=(210, 220, 220), anchor="lm")
    return im


def tag(text, sub=None, col=RED):
    f = font(PXB, 70); w = int(f.getlength(text)) + 110; h = 130 if not sub else 170
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, h / 2), (50, 0), (w, 0), (w, h), (50, h)], fill=col)
    d.ellipse((24, h / 2 - 12, 48, h / 2 + 12), fill=(255, 255, 255))
    d.text((w / 2 + 25, 62), text, font=f, fill=(255, 255, 255), anchor="mm")
    if sub: d.text((w / 2 + 25, 135), sub, font=font(PB, 30), fill=(255, 235, 230), anchor="mm")
    return im


def comment_card():
    im = Image.new("RGBA", (860, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, 860, 240), 40, fill=(255, 255, 255, 245)); d.polygon([(120, 230), (200, 230), (110, 300)], fill=(255, 255, 255, 245))
    d.ellipse((40, 60, 160, 180), fill=(240, 180, 80)); d.text((100, 120), "?", font=font(PXB, 80), fill=(255, 255, 255), anchor="mm")
    d.text((190, 90), "Kau pilih cara mana?", font=font(PXB, 46), fill=(30, 30, 30), anchor="lm")
    d.text((190, 160), "Komen kat bawah!", font=font(PB, 38), fill=(90, 90, 90), anchor="lm")
    return im


TOPIC = {"K01": "RM8,000 SEBULAN?", "K02": "RM8,000 SEBULAN?", "K03": ("KOS SEBIJI", (4, 0)), "K04": ("KOS SEBIJI", (4, 0)), "K05": ("KOS SEBIJI", (4, 0)),
         "K06": ("KOS BULANAN", (4, 1)), "K07": ("KOS BULANAN", (4, 1)), "K08": ("BERAPA BIJI?", (4, 2)), "K09": ("BERAPA BIJI?", (4, 2)),
         "K10": ("BERAPA BIJI?", (4, 2)), "K11": ("BERAPA BIJI?", (4, 2)), "K12": ("SEMAKAN", (4, 3)), "K13": ("UNTUNG SEBENAR", (4, 3)),
         "K14": "TANPA TAPAK?", "K15": ("CARA 1 · KEDAI ORANG", (4, 0)), "K16": ("CARA 1 · KEDAI ORANG", (4, 0)), "K17": ("CARA 1 · KEDAI ORANG", (4, 0)),
         "K18": ("CARA 1 · KEDAI ORANG", (4, 0)), "K19": ("CARA 2 · TEMPAHAN AWAL", (4, 1)), "K20": ("CARA 2 · TEMPAHAN AWAL", (4, 1)),
         "K21": ("CARA 3 · SEJUK BEKU", (4, 2)), "K22": ("CARA 4 · MAJLIS", (4, 3)), "K23": "GABUNG SEMUA", "K24": "GABUNG SEMUA",
         "K25": "ADA TAPAK vs TANPA TAPAK", "K26": "RAHSIA SEBENAR", "K27": "RUMUSAN", "K28": None}


# ------------------------------------------------------------------ kesan
def steam(base, x, y, t, S, n=4, seed=0):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(n):
        ph = (t * 0.35 + k / n + seed * 0.13) % 1.0
        for j in range(14):
            yy = y - (ph * 260 + j * 9) * S
            xx = x + (math.sin(ph * 6 + j * 0.45 + k * 2) * 26 + (k - n / 2) * 30) * S
            a = int(70 * math.sin(math.pi * ph) * (1 - j / 14))
            r = (10 + j * 1.6) * S
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, max(0, a)))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)))


def confetti(base, t, t0, S, seed=4):
    if t < t0 or t > t0 + 2.5: return
    rnd = random.Random(seed); d = ImageDraw.Draw(base); W_, H_ = base.size; tl = t - t0
    for _ in range(80):
        x0 = rnd.random(); vy = rnd.uniform(0.25, 0.55); vx = rnd.uniform(-0.1, 0.1); ph = rnd.uniform(0, 6.28)
        col = rnd.choice([(255, 90, 110), (255, 210, 60), (90, 200, 255), (120, 220, 120), (200, 120, 255)])
        xx = (x0 + vx * tl + 0.02 * math.sin(tl * 5 + ph)) * W_; yy = (-0.1 + vy * tl * 1.4 + rnd.uniform(0, 0.3)) * H_
        w2, h2 = 14 * S, 7 * S * abs(math.cos(tl * 7 + ph))
        d.rectangle((xx - w2, yy - h2, xx + w2, yy + h2), fill=col)


def heart(d, x, y, r, col):
    d.ellipse((x - r, y - r, x, y), fill=col); d.ellipse((x, y - r, x + r, y), fill=col)
    d.polygon([(x - r * 0.98, y - r * 0.35), (x + r * 0.98, y - r * 0.35), (x, y + r * 1.05)], fill=col)


def caption(base, t, S):
    cur = None
    for c in CAPS:
        if c["t"] <= t: cur = c
        else: break
    if cur is None or t > cur["e"] + 0.6: return
    nxt = [c for c in CAPS if c["t"] > cur["t"]]
    if nxt and t >= nxt[0]["t"]: return
    word = cur["w"].strip(",.?!:;…").upper()
    age = t - cur["t"]
    size = 118 if not cur["emph"] else 132
    pop = 1.0 + 0.12 * max(0.0, 1 - age / 0.09)
    f = font(BANG, size * S * pop); d = ImageDraw.Draw(base)
    W_, H_ = base.size; x, y = W_ / 2, H_ * 0.76
    col = (255, 232, 26) if not cur["emph"] else (255, 255, 255)
    d.text((x + 5 * S, y + 7 * S), word, font=f, fill=(0, 0, 0, 120), anchor="mm", stroke_width=int(11 * S), stroke_fill=(0, 0, 0, 120))
    d.text((x, y), word, font=f, fill=col, anchor="mm", stroke_width=int(11 * S), stroke_fill=(12, 12, 12))


def vignette(W_, H_):
    yy, xx = np.mgrid[0:H_, 0:W_]; r = np.sqrt(((xx - W_ / 2) / (W_ * 0.62)) ** 2 + ((yy - H_ / 2) / (H_ * 0.62)) ** 2)
    a = np.clip((r - 0.75) / 0.55, 0, 1) ** 1.6 * 110
    out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); out.putalpha(Image.fromarray(a.astype("uint8"))); return out


# ------------------------------------------------------------------ susunan setiap shot
def draw_shot(base, sid, t, tl, A, S):
    W_, H_ = base.size
    X = lambda u: u * W_; Y = lambda v: v * H_
    def anc(k, d=(0.5, 0.5)): return A.get(k, list(d))[:2]
    if sid == "K01":
        h = anc("hero", (0.5, 0.6)); steam(base, X(h[0]), Y(h[1]) - 60 * S, t, S)
        fly(base, big_text("RM8,000", 150, YEL), t, W("RM8,000", 0), h, (0.5, 0.2), S, W_, H_)
        if t >= W("sebulan", 0): place(base, big_text("UNTUNG BERSIH / BULAN", 44), X(0.5), Y(0.29), S * appear(t, W("sebulan", 0)), shadow=False)
        if t >= W("sehari", 0): place(base, big_text("?", 260, (255, 255, 255)), X(0.78), Y(0.42), S * appear(t, W("sehari", 0)), rot=-12)
    elif sid == "K03":
        if t >= W("100", 2): place(base, big_text("100 BIJI", 70, YEL), X(0.5), Y(0.62), S * appear(t, W("100", 2)), shadow=False)
    elif sid == "K04":
        place(base, receipt(1e9, True), X(0.5), Y(0.29), S * 1.0 * appear(t, LS[3]), rot=-2)
        if t >= W("RM40", 3): place(base, stamp("RM40"), X(0.7), Y(0.53), S * appear(t, W("RM40", 3)))
        if t >= W("40", 3, 1):
            im = big_text("RM40 ÷ 100 = 40 SEN", 66, YEL)
            place(base, im, X(0.5), Y(0.6), S * appear(t, W("40", 3, 1)), shadow=False)
    elif sid in ("K05", "K16"):
        if sid == "K05":
            parts = [("kos", 40, RED), ("untung kasar", 60, GREEN)]; tt = [W("seringgit", 4), W("60", 4)]
        else:
            parts = [("kos", 40, RED), ("kedai", 25, (120, 130, 140)), ("untung kau", 35, GREEN)]; tt = [LS[14], W("25", 14), W("35", 14)]
        place(base, split_bar(parts, t, tt), X(0.5), Y(0.22), S * 1.15 * appear(t, tt[0] - 0.1))
    elif sid in ("K06", "K07"):
        st = anc("stall", (0.5, 0.6)) if sid == "K06" else anc("wok", (0.6, 0.5))
        t0 = W("bulanan", 5)
        if t >= t0: place(base, bills(t), X(0.5), Y(0.3), S * 1.15 * (appear(t, t0) if sid == "K06" else 1.0), rot=-2)
        if t >= W("RM2,800", 5): place(base, stamp("RM2,800", RED), X(0.68), Y(0.57), S * appear(t, W("RM2,800", 5)))
    elif sid == "K08":
        place(base, equation(t), X(0.5), Y(0.27), S * 1.15 * appear(t, LS[6]))
    elif sid == "K09":
        t0 = W("18,000", 7)
        v = 18000 * ease((t - t0) / 0.9) if t >= t0 else 0
        if t >= W("60", 7): place(base, big_text("RM10,800 ÷ 60 sen", 52), X(0.5), Y(0.12), S * appear(t, W("60", 7)), shadow=False)
        if t >= t0: place(base, counter(v, "KARIPAP SEBULAN"), X(0.5), Y(0.26), S * appear(t, t0, 0.25), shadow=False)
    elif sid == "K10":
        t0 = W("26", 8); t1 = W("hampir", 8)
        if t >= t0: place(base, calendar(t, t0, t1), X(0.5), Y(0.28), S * 1.1 * appear(t, t0))
        if t >= W("700", 8): place(base, big_text("≈ 700 BIJI / HARI", 78, YEL), X(0.5), Y(0.56), S * appear(t, W("700", 8)), shadow=False)
    elif sid == "K11":
        place(base, triple(t), X(0.5), Y(0.22), S * 1.15)
    elif sid == "K12":
        t0 = W("RM18,720", 10)
        if t >= t0 - 0.3: place(base, waterfall(t), X(0.5), Y(0.33), S * 1.08 * appear(t, t0 - 0.3))
        if t >= W("Lepas", 10): place(base, stamp("LEPAS TARGET ✓"), X(0.5), Y(0.62), S * appear(t, W("Lepas", 10))); confetti(base, t, W("Lepas", 10), S)
    elif sid == "K13":
        h = anc("hero", (0.5, 0.6)); steam(base, X(h[0]), Y(h[1]) - 50 * S, t, S, 3, 1)
        if t >= W("43", 11): fly(base, tag("43 SEN", "untung bersih sebiji", GREEN), t, W("43", 11), h, (0.5, 0.25), S, W_, H_)
    elif sid == "K14":
        t0 = W("bayar", 12)
        if t >= W("tapak", 12):
            im = card(560, 230, "Sewa tapak", "BULANAN")[0]; d = ImageDraw.Draw(im)
            d.text((280, 160), "RM500", font=font(PXB, 90), fill=(40, 40, 40), anchor="mm")
            if t >= t0:
                k = ease((t - t0) / 0.3); d.line((40, 210, 40 + 480 * k, 90), fill=RED, width=16)
            place(base, im, X(0.5), Y(0.24), S * appear(t, W("tapak", 12)), rot=-3)
        if t >= W("tanpa", 12): place(base, big_text("TANPA TAPAK?", 90, YEL), X(0.5), Y(0.42), S * appear(t, W("tanpa", 12)), shadow=False)
    elif sid == "K15":
        place(base, map_card(t), X(0.5), Y(0.3), S * 1.1 * appear(t, LS[13] + 0.2))
    elif sid == "K17":
        place(base, compare(t), X(0.5), Y(0.26), S * 1.15 * appear(t, LS[15]))
        if t >= W("mahal", 15): place(base, stamp("LAGI MAHAL!", RED), X(0.5), Y(0.5), S * appear(t, W("mahal", 15)))
    elif sid == "K18":
        q = anc("qr", (0.6, 0.55)); t0 = W("sticker", 16)
        if t >= t0:
            d = ImageDraw.Draw(base); k = (t - t0) % 1.0
            for j in range(2):
                r = (60 + 120 * ((k + j * 0.5) % 1)) * S; a = int(220 * (1 - ((k + j * 0.5) % 1)))
                d.ellipse((X(q[0]) - r, Y(q[1]) - r, X(q[0]) + r, Y(q[1]) + r), outline=(40, 200, 110, a), width=int(8 * S))
            place(base, pill("SCAN > TEMPAH WHATSAPP"), X(0.5), Y(0.2), S * appear(t, t0))
        if t >= W("kenal", 16): place(base, big_text("SUPAYA ORANG KENAL", 64, YEL), X(0.5), Y(0.12), S * appear(t, W("kenal", 16)), shadow=False)
    elif sid == "K19":
        if t >= W("malam", 17): place(base, pill("9:00 MALAM · AMBIL ORDER"), X(0.5), Y(0.17), S * appear(t, W("malam", 17)))
    elif sid == "K20":
        if t >= W("pagi", 17): place(base, pill("7:00 PAGI · HANTAR"), X(0.5), Y(0.17), S * appear(t, W("pagi", 17)))
        if t >= W("60", 17): place(base, tag("60 SEN", "untung penuh", GREEN), X(0.5), Y(0.3), S * appear(t, W("60", 17)))
        if t >= W("terbuang", 17): place(base, stamp("0 TERBUANG ✓"), X(0.5), Y(0.47), S * appear(t, W("terbuang", 17)))
    elif sid == "K21":
        p = anc("pack", (0.5, 0.5))
        if t >= W("RM15", 18): fly(base, tag("RM15", "1 pek = 20 biji", (30, 110, 200)), t, W("RM15", 18), p, (0.5, 0.22), S, W_, H_)
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for k in range(6):  # wap sejuk
            ph = (t * 0.25 + k / 6) % 1
            r = (80 + 60 * ph) * S; xx = X(0.2 + 0.12 * k); yy = Y(0.55 - 0.2 * ph)
            d.ellipse((xx - r, yy - r * 0.5, xx + r, yy + r * 0.5), fill=(230, 245, 255, int(35 * math.sin(math.pi * ph))))
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(25 * S)))
    elif sid == "K22":
        t0 = W("400", 19)
        if t >= t0: place(base, counter(400 * ease((t - t0) / 0.6), "BIJI SEKALI ORDER"), X(0.5), Y(0.2), S * appear(t, t0, 0.25), shadow=False)
    elif sid == "K23":
        place(base, channels(t), X(0.5), Y(0.3), S * 1.08 * appear(t, LS[20]))
    elif sid == "K24":
        h = anc("hero", (0.5, 0.6)); steam(base, X(h[0]), Y(h[1]) - 60 * S, t, S)
        if t >= W("RM2,600", 21): place(base, big_text("− RM2,600 kos tanpa tapak", 50), X(0.5), Y(0.14), S * appear(t, W("RM2,600", 21)), shadow=False)
        if t >= W("RM8,254", 21):
            place(base, stamp("RM8,254 ✓"), X(0.5), Y(0.3), S * 1.3 * appear(t, W("RM8,254", 21))); confetti(base, t, W("RM8,254", 21), S, 7)
    elif sid == "K25":
        a1, a2 = anc("t1", (0.33, 0.3)), anc("t2", (0.66, 0.25))
        if t >= W("940", 22):
            place(base, pill("TANPA TAPAK: 940/hari"), X(a2[0]), Y(a2[1]) - 60 * S, S * 1.1 * appear(t, W("940", 22)))
            place(base, pill("ADA TAPAK: 750/hari"), X(a1[0]), Y(a1[1]) - 60 * S, S * 1.1 * appear(t, W("940", 22) + 0.3))
        if t >= W("Lebih", 22): place(base, big_text("LEBIH BANYAK!", 80, YEL), X(0.5), Y(0.14), S * appear(t, W("Lebih", 22)), shadow=False)
    elif sid == "K26":
        t0 = W("pelanggan", 23)
        if t >= t0:
            place(base, big_text("PELANGGAN TETAP", 92, YEL), X(0.5), Y(0.3), S * appear(t, t0), shadow=False)
            d = ImageDraw.Draw(base)
            for k in range(8):
                ph = ((t - t0) * 0.5 + k / 8) % 1.0
                heart(d, X(0.15 + 0.7 * ((k * 0.37) % 1)), Y(0.62 - ph * 0.4), (16 + 14 * math.sin(ph * math.pi)) * S, (255, 80 + k * 15, 130, int(230 * math.sin(ph * math.pi))))
        if t >= W("bukan", 23): place(base, big_text("TAPAK BUKAN MASALAH UTAMA", 50), X(0.5), Y(0.19), S * appear(t, W("bukan", 23)), shadow=False)
    elif sid == "K27":
        place(base, recap(t), X(0.5), Y(0.3), S * 1.1)
    elif sid == "K28":
        h = anc("hero", (0.5, 0.6)); steam(base, X(h[0]), Y(h[1]) - 40 * S, t, S)
        place(base, comment_card(), X(0.5), Y(0.25), S * 1.15 * appear(t, LS[25]))
    # pill topik
    tp = TOPIC.get(sid)
    if tp:
        txt, sub = (tp, None) if isinstance(tp, str) else tp
        place(base, pill(txt, sub), X(0.5), Y(0.045) + 30 * S, S * 1.15, shadow=False)


def frame_path(fdir, sid, f):
    return os.path.join(fdir, sid, f"{f:04d}.jpg")


def main(mode, only=None):
    W_, H_ = (540, 960) if mode in ("preview", "test") else (1080, 1920)
    S = W_ / 1080
    fdir = os.path.join(HERE, "build", "frames24")
    VIG = vignette(W_, H_)
    out = os.path.join(HERE, "build", "preview_video.mp4" if mode != "final" else "video.mp4")
    if os.environ.get("PART"): out = os.path.join(HERE, "build", "part_video.mp4")
    ff = None
    if not only:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast" if mode != "final" else "slow", "-crf", "20" if mode != "final" else "16",
                               "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    part = os.environ.get("PART")
    for sid, a, b in SHOTS:
        if part and sid not in part.split(","): continue
        g0, n, ta = STARTS[sid]
        jp = os.path.join(HERE, "build", "frames12", f"{sid}.json")
        anc = json.load(open(jp)) if os.path.exists(jp) else {}
        for f in range(1, n + 1):
            gi = g0 + f - 1
            if only and gi not in only: continue
            t = gi / FPS; tl = (f - 1) / FPS
            p = frame_path(fdir, sid, f)
            if not os.path.exists(p):  # jatuh balik ke frame 12fps terdekat
                p = frame_path(os.path.join(HERE, "build", "frames12"), sid, f if f % 2 else f - 1)
            base = Image.open(p).convert("RGBA").resize((W_, H_), Image.LANCZOS) if os.path.exists(p) else Image.new("RGBA", (W_, H_), (40, 30, 25, 255))
            A = anc.get(str(f), {})
            draw_shot(base, sid, t, tl, A, S)
            base.alpha_composite(VIG)
            caption(base, t, S)
            if only:
                os.makedirs(os.path.join(HERE, "build", "test"), exist_ok=True)
                base.convert("RGB").save(os.path.join(HERE, "build", "test", f"ov_{gi:05d}.jpg"), quality=88); continue
            ff.stdin.write(base.convert("RGB").tobytes())
        if not only: print(sid, "ok", flush=True)
    if only: return
    ff.stdin.close(); ff.wait(); print("video ->", out)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "test":
        main("test", only={round(float(x) * FPS) for x in sys.argv[2:]})
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "preview")
