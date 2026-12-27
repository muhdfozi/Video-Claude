"""Overlay motion-graphic atas frame Blender -> video.
  python3 projects/raysha-mg/overlay.py preview|final
Lapisan: kapsyen satu-perkataan (Bangers kuning), pill masa, kad info terbang keluar
dari objek, kotak pilihan menu, Zzz, hati, konfeti, kad penutup, vignette."""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "blender"))
FPS = 24
F = lambda n: os.path.join(ROOT, "assets", "fonts", n)
BANG, PB, PXB, PSB = F("Bangers-Regular.ttf"), F("Poppins-Bold.ttf"), F("Poppins-ExtraBold.ttf"), F("Poppins-SemiBold.ttf")

# ---- jadual shot (sama dengan blender/shots.py, tanpa import bpy)
src = open(os.path.join(HERE, "blender", "shots.py")).read()
SHOTS = eval(src[src.index("SHOTS = [") + 8: src.index("]\n", src.index("SHOTS = [")) + 1])
STARTS = {}; g = 0
for sid, a, b in SHOTS:
    n = round(b * FPS) - round(a * FPS); STARTS[sid] = (g, n, a); g += n
TOTAL = g

# ---- perkataan VO (masa dari vo_timing.json projek anim3d — VO yang sama)
vt = json.load(open(os.path.join(ROOT, "projects", "anim3d", "vo_timing.json")))
WORDS = []
for ln in vt["lines"]:
    for w in ln["words"]:
        txt = w["w"].strip(" ,.?!").upper().lstrip("-")
        WORDS.append((max(0.0, w["t"] + 0.04), txt))
WORDS.sort()


def word_at(t):
    cur = None; t0 = 0
    for (wt, txt) in WORDS:
        if wt <= t: cur, t0 = txt, wt
        else: break
    return cur, t0


def font(path, size, cache={}):
    k = (path, size)
    if k not in cache: cache[k] = ImageFont.truetype(path, size)
    return cache[k]


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x, s=1.7): x = max(0.0, min(1.0, x)); x -= 1; return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, t): return a + (b - a) * t


# ------------------------------------------------------------------ kad (dilukis pada skala 1080)
def rr(d, box, r, **kw): d.rounded_rectangle(box, r, **kw)


def card_base(w, h, title, tag=None, dot=(235, 70, 70)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w, h), 26, fill=(14, 38, 40, 255))
    rr(d, (10, 74, w - 10, h - 10), 18, fill=(248, 244, 232, 255))
    d.ellipse((26, 26, 48, 48), fill=dot)
    d.text((62, 37), title, font=font(PB, 30), fill=(255, 255, 255), anchor="lm")
    if tag: d.text((w - 26, 37), tag, font=font(PB, 22), fill=(242, 208, 75), anchor="rm")
    return im, d


def card_clock():
    im, d = card_base(560, 330, "Jam Loceng", "PAGI")
    d.text((280, 175), "7:00", font=font(PXB, 120), fill=(20, 40, 42), anchor="mm")
    rr(d, (120, 248, 440, 298), 14, fill=(242, 208, 75))
    d.text((280, 273), "BANGUN!  /  KE SEKOLAH", font=font(PB, 24), fill=(20, 40, 42), anchor="mm")
    return im


def card_student(portrait):
    w, h = 700, 430
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w, h), 30, fill=(56, 170, 196, 255))
    for i in range(6):  # gelombang hiasan
        y = 300 + i * 18
        d.arc((-200, y - 60, w + 200, y + 120), 200, 340, fill=(90, 195, 215, 255), width=4)
    rr(d, (0, 0, w, 78), 30, fill=(20, 52, 74, 255)); d.rectangle((0, 50, w, 78), fill=(20, 52, 74, 255))
    d.polygon([(26, 52), (44, 18), (40, 38), (54, 38), (36, 70), (40, 50)], fill=(242, 208, 75))
    d.text((70, 40), "KAD PELAJAR", font=font(PXB, 34), fill=(255, 255, 255), anchor="lm")
    d.text((w - 26, 40), "TADIKA CERIA", font=font(PB, 24), fill=(200, 230, 240), anchor="rm")
    d.text((34, 110), "NAMA", font=font(PB, 18), fill=(220, 245, 250))
    d.text((34, 128), "RAYSHA", font=font(PXB, 62), fill=(255, 255, 255))
    d.text((34, 210), "KELAS", font=font(PB, 18), fill=(220, 245, 250))
    d.text((34, 228), "MELUR", font=font(PXB, 40), fill=(255, 255, 255))
    d.text((34, 290), "KAWAN", font=font(PB, 18), fill=(220, 245, 250))
    d.text((34, 308), "PIKACHU", font=font(PXB, 40), fill=(255, 236, 120))
    px, py, pw, ph = 450, 110, 210, 270
    rr(d, (px - 8, py - 8, px + pw + 8, py + ph + 8), 14, fill=(255, 255, 255))
    if portrait is not None:
        p = portrait.convert("RGB").resize((pw, ph)); im.paste(p, (px, py))
    return im


def card_friend():
    im, d = card_base(600, 300, "Status", "♥ 100%", dot=(240, 90, 130))
    d.text((300, 165), "KAWAN BAIK", font=font(PXB, 76), fill=(20, 40, 42), anchor="mm")
    rr(d, (150, 222, 450, 270), 14, fill=(255, 214, 226))
    d.text((300, 246), "RAYSHA  +  PIKACHU", font=font(PB, 24), fill=(200, 50, 100), anchor="mm")
    return im


def card_end():
    im, d = card_base(760, 360, "Hari Raysha", "TAMAT", dot=(120, 200, 120))
    d.text((380, 170), "Kawan baik", font=font(PXB, 78), fill=(20, 40, 42), anchor="mm")
    d.text((380, 250), "selamanya!", font=font(PXB, 78), fill=(220, 70, 120), anchor="mm")
    rr(d, (300, 296, 460, 336), 12, fill=(242, 208, 75))
    d.text((380, 316), "♥  ♥  ♥", font=font(PB, 22), fill=(20, 40, 42), anchor="mm")
    return im


def pill(text, step=None, steps=5, icon=None):
    f = font(PXB, 34); tw = int(f.getlength(text)); w = tw + 80 + (40 if icon else 0); h = 96 if step is not None else 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w, h), 20, fill=(16, 36, 44, 235), outline=(255, 255, 255, 60), width=2)
    x0 = 40
    if icon == "pin":
        d.ellipse((30, 18, 58, 46), fill=(235, 70, 70)); d.polygon([(32, 38), (56, 38), (44, 58)], fill=(235, 70, 70))
        d.ellipse((39, 26, 49, 36), fill=(255, 255, 255)); x0 = 76
    elif icon == "moon":
        d.ellipse((30, 18, 60, 48), fill=(255, 226, 120)); d.ellipse((40, 12, 68, 42), fill=(16, 36, 44)); x0 = 76
    elif icon == "sun":
        d.ellipse((32, 20, 56, 44), fill=(255, 196, 60))
        for k in range(8):
            a = k * math.pi / 4; d.line((44 + 16 * math.cos(a), 32 + 16 * math.sin(a), 44 + 22 * math.cos(a), 32 + 22 * math.sin(a)), fill=(255, 196, 60), width=4)
        x0 = 76
    d.text((x0, 35), text, font=f, fill=(255, 255, 255), anchor="lm")
    if step is not None:
        dw = (w - 80) / steps
        for i in range(steps):
            d.rounded_rectangle((40 + i * dw + 4, 74, 40 + (i + 1) * dw - 4, 82), 3, fill=(242, 208, 75) if i <= step else (80, 100, 108))
    return im


# ------------------------------------------------------------------ jadual overlay
def time_pill(sid):
    m = {"S03": ("MALAM", 0, "moon"), "S04": ("MALAM", 0, "moon"), "S05": ("MALAM", 0, "moon"), "S06": ("MALAM", 0, "moon"),
         "S07": ("PAGI", 1, "sun"), "S08": ("PAGI", 1, "sun"), "S09": ("PAGI", 1, "sun"), "S11": ("PAGI", 1, "sun"), "S12": ("PAGI", 1, "sun"),
         "S14": ("TENGAH HARI", 2, "sun"), "S15": ("TENGAH HARI", 2, "sun"), "S17": ("TENGAH HARI", 2, "sun"),
         "S19": ("PETANG", 3, "sun"), "S20": ("PETANG", 3, "sun"), "S21": ("PETANG", 3, "sun"),
         "S23": ("MALAM", 4, "moon")}
    return m.get(sid)


MENU_HITS = {"S16": [(0.0, "chicken"), (28.33, "chicken"), (30.03, "vegetable"), (32.23, "nasi")],
             "S18": [(0.0, "noodle"), (35.77, "egg"), (37.03, "icecream")]}
CARDS = {"S07": ("clock", 0.45, "clock", (0.5, 0.30)), "S10": ("student", 0.25, "kid", (0.5, 0.27)),
         "S13": ("friend", 0.85, "kid", (0.5, 0.19))}


def paste_card(base, card, t, src, dst, W, H, sc):
    """Kad terbang keluar dari src (anchor) ke dst dengan flip 3D palsu."""
    u = ease(t / 0.38); b = back(t / 0.45, 1.4)
    x = lerp(src[0], dst[0], u) * W; y = lerp(src[1], dst[1], u) * H
    s = lerp(0.12, 1.0, b) * sc * 1.3 * (1 + 0.025 * max(0, t - 0.45))
    flip = math.cos(lerp(1.25, 0.0, u))  # putar dari tepi ke hadapan
    rot = lerp(-28, -4, u) + 1.2 * math.sin(t * 2.0)
    cw, ch = int(card.width * s * max(0.05, flip)), int(card.height * s)
    if cw < 4 or ch < 4: return
    c = card.resize((cw, ch), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); sh.putalpha(c.getchannel("A").point(lambda a: int(a * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(14 * sc))
    base.alpha_composite(sh, (int(x - c.width / 2 + 10 * sc), int(y - c.height / 2 + 22 * sc)))
    base.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))


def heart(d, x, y, r, col):
    d.ellipse((x - r, y - r, x, y), fill=col); d.ellipse((x, y - r, x + r, y), fill=col)
    d.polygon([(x - r * 0.98, y - r * 0.35), (x + r * 0.98, y - r * 0.35), (x, y + r * 1.05)], fill=col)


def draw_caption(base, word, age, W, H, sc):
    if not word: return
    f = font(BANG, int(122 * sc))
    pop = 1.0 + 0.12 * max(0.0, 1 - age / 0.09)
    if pop != 1.0: f = font(BANG, int(122 * sc * pop))
    d = ImageDraw.Draw(base)
    x, y = W / 2, H * 0.735
    d.text((x + 5 * sc, y + 7 * sc), word, font=f, fill=(0, 0, 0, 120), anchor="mm", stroke_width=int(11 * sc), stroke_fill=(0, 0, 0, 120))
    d.text((x, y), word, font=f, fill=(255, 232, 26), anchor="mm", stroke_width=int(11 * sc), stroke_fill=(12, 12, 12))


def vignette(W, H):
    # radial gelap di tepi
    import numpy as np
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((r - 0.75) / 0.55, 0, 1) ** 1.6 * 110
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.putalpha(Image.fromarray(a.astype("uint8")))
    return out


def main(mode, only=None):
    W, H = (540, 960) if mode == "preview" else (1080, 1920)
    sc = W / 1080
    fdir = os.path.join(HERE, "build", "frames")
    portrait = None
    pp = os.path.join(fdir, "PORTRAIT_still.jpg")
    if os.path.exists(pp): portrait = Image.open(pp)
    CARD_IMG = {"clock": card_clock(), "student": card_student(portrait), "friend": card_friend()}
    END = card_end()
    VIG = vignette(W, H)
    title = None
    out = os.path.join(HERE, "build", "preview_video.mp4" if mode == "preview" else "video.mp4")
    ff = None if only else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast" if mode == "preview" else "slow", "-crf", "20" if mode == "preview" else "16",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    rnd = random.Random(4)
    confetti = [(rnd.random(), rnd.uniform(-0.3, 0), rnd.uniform(0.25, 0.5), rnd.uniform(0, 6.28), rnd.choice([(255, 90, 110), (255, 210, 60), (90, 200, 255), (120, 220, 120), (200, 120, 255)])) for _ in range(70)]
    last_pill = None; pill_t0 = 0
    for sid, a, b in SHOTS:
        g0, n, ta = STARTS[sid]
        anc = json.load(open(os.path.join(fdir, f"{sid}.json"))) if os.path.exists(os.path.join(fdir, f"{sid}.json")) else {}
        for f in range(1, n + 1):
            if only and (g0 + f - 1) not in only: continue
            t = (g0 + f - 1) / FPS; tl = (f - 1) / FPS
            p = os.path.join(fdir, sid, f"{f:04d}.jpg")
            base = (Image.open(p).convert("RGBA").resize((W, H), Image.LANCZOS) if os.path.exists(p) else Image.new("RGBA", (W, H), (30, 30, 30, 255)))
            A = anc.get(str(f), {})
            d = ImageDraw.Draw(base)
            # --- Zzz
            if sid in ("S06", "S24"):
                for key, off in (("kid", 0.0), ("bud", 0.5)):
                    if key not in A: continue
                    ax, ay = A[key][0], A[key][1]
                    for k in range(3):
                        ph = (tl * 0.7 + k / 3 + off) % 1.0
                        zx = (ax + 0.04 + ph * 0.12) * W; zy = (ay - 0.03 - ph * 0.16) * H
                        d.text((zx, zy), "Z", font=font(BANG, int((40 + 50 * ph) * sc)), fill=(255, 255, 255, int(255 * (1 - ph))), anchor="mm", stroke_width=int(4 * sc), stroke_fill=(40, 60, 140))
            # --- hati
            if sid == "S13":
                for k in range(9):
                    ph = (tl * 0.45 + k / 9) % 1.0
                    hx = (0.2 + 0.6 * ((k * 0.37) % 1)) * W + math.sin(tl * 3 + k) * 14 * sc
                    hy = (0.75 - ph * 0.55) * H
                    heart(d, hx, hy, (16 + 16 * math.sin(ph * math.pi)) * sc, (255, 90 + k * 12, 140, int(240 * math.sin(ph * math.pi))))
            # --- konfeti
            if sid == "S22":
                for (cx, cy, sp, rot, col) in confetti:
                    yy = (cy + tl * sp) % 1.1; xx = cx + 0.03 * math.sin(tl * 4 + rot)
                    w2, h2 = 14 * sc, 7 * sc * abs(math.cos(tl * 6 + rot))
                    d.rectangle((xx * W - w2, yy * H - h2, xx * W + w2, yy * H + h2), fill=col)
            # --- grid menu
            if sid in MENU_HITS:
                d.text((W / 2, H * 0.075), "6 MENU HARI INI", font=font(PXB, int(70 * sc)), fill=(255, 255, 255), anchor="mm", stroke_width=int(3 * sc), stroke_fill=(10, 30, 30))
                hits = MENU_HITS[sid]; cur = hits[0]; prev = hits[0]; tc = 0
                for h in hits:
                    if h[0] <= t: prev, cur, tc = cur, h, h[0]
                kc = cur[1]; kp = prev[1]
                if kc in A:
                    u = ease((t - tc) / 0.2) if tc else 1.0
                    px_, py_ = A.get(kp, A[kc])[:2]; cx_, cy_ = A[kc][:2]
                    bx, by = lerp(px_, cx_, u) * W, (lerp(py_, cy_, u) + 0.055) * H
                    bw, bh = 0.40 * W * (1 + 0.06 * (1 - u)), 0.155 * H * (1 + 0.06 * (1 - u))
                    for gl in range(3):
                        d.rounded_rectangle((bx - bw / 2 - gl * 3 * sc, by - bh / 2 - gl * 3 * sc, bx + bw / 2 + gl * 3 * sc, by + bh / 2 + gl * 3 * sc), int(18 * sc), outline=(242, 208, 75, 200 - gl * 70), width=int(5 * sc))
                    # tanda ✓ untuk yang sudah disebut
                    for h in hits:
                        if h[0] and h[0] < tc and h[1] in A and h[1] != kc:
                            qx, qy = A[h[1]][0] * W + 0.15 * W, A[h[1]][1] * H - 0.01 * H
                            d.ellipse((qx - 18 * sc, qy - 18 * sc, qx + 18 * sc, qy + 18 * sc), fill=(60, 190, 110))
                            d.line((qx - 9 * sc, qy, qx - 2 * sc, qy + 8 * sc, qx + 10 * sc, qy - 8 * sc), fill=(255, 255, 255), width=int(5 * sc))
            # --- pill
            pdef = time_pill(sid)
            if sid in ("S01", "S02"): pdef = ("MALAYSIA", None, "pin") if sid == "S02" else None
            if pdef:
                key = pdef[:2]
                if key != last_pill: last_pill, pill_t0 = key, t
                pim = pill(pdef[0], pdef[1], icon=pdef[2])
                k = back((t - pill_t0) / 0.3) if t - pill_t0 < 0.3 else 1.0
                pw = int(pim.width * sc * 1.3 * max(0.05, k)); ph_ = int(pim.height * sc * 1.3 * max(0.05, k))
                pim = pim.resize((pw, ph_), Image.LANCZOS)
                base.alpha_composite(pim, (int(W / 2 - pw / 2), int(H * 0.05)))
            else:
                last_pill = None
            # --- kad terbang
            if sid in CARDS:
                kind, t_in, akey, dst = CARDS[sid]
                if tl >= t_in:
                    srcp = A.get(akey, [0.5, 0.5])[:2]
                    paste_card(base, CARD_IMG[kind], tl - t_in, srcp, dst, W, H, sc)
            if sid == "S24" and t >= 53.25:
                paste_card(base, END, t - 53.25, (0.5, 0.45), (0.5, 0.33), W, H, sc)
            base.alpha_composite(VIG)
            # --- kapsyen
            word, wt = word_at(t)
            if t < 54.0: draw_caption(base, word, t - wt, W, H, sc)
            if only:
                base.convert("RGB").save(os.path.join(HERE, "build", "test", f"ov_{g0 + f - 1:05d}.jpg"), quality=88); continue
            ff.stdin.write(base.convert("RGB").tobytes())
        if not only: print(sid, "ok", flush=True)
    if only: return
    ff.stdin.close(); ff.wait()
    print("video ->", out)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "test":  # test <masa saat> ...
        main("preview", only={round(float(x) * FPS) for x in sys.argv[2:]})
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "preview")
