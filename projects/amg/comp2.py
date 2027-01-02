"""AMG: Lagenda Merah Yang Hilang · BAHAGIAN 1 v2 (0–20.80 s): komposit CG (r3d/amg2.py) + teks + kapsyen + VO + SFX jana sendiri (TIADA muzik).
  python3 comp2.py <out.mp4>     (OUTW=720, FPS=30 lalai; akhir: OUTW=1080 FPS=60 dengan render 60 fps)"""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import comp1 as C

HERE = C.HERE; B = C.B; W, H, S = C.W, C.H, C.S
FPS = int(os.environ.get('FPS', 30)); SR = 48000
ANIM = os.path.join(B, 'v2')
PART = int(os.environ.get('PART', 1))
PARTS = {1: [('S01', 0.00, 4.48), ('S02A', 4.48, 4.94), ('S02B', 4.94, 6.06), ('S03', 6.06, 9.26), ('S04', 9.26, 14.64), ('S05', 14.64, 17.86), ('S06', 17.86, 20.80)],
         2: [('S07A', 20.80, 24.56), ('S07B', 24.56, 27.50), ('S08A', 27.50, 29.90), ('S08B', 29.90, 31.78), ('S09', 31.78, 35.28), ('S10', 35.28, 38.30), ('S11', 38.30, 40.88)]}
SEGS = PARTS[PART]; T0, T1 = SEGS[0][1], SEGS[-1][2]
F8 = lambda px: ImageFont.truetype(os.path.join(C.GFONT, 'montserrat-latin-800-normal.ttf'), round(px * S))
F9 = lambda px: ImageFont.truetype(os.path.join(C.GFONT, 'montserrat-latin-900-normal.ttf'), round(px * S))
BLUE = os.path.join('/tmp/claude-0/s/511474633434/scratchpad/assets', 'blueprint.png')


def ease(x): return C.ease(x)


def shadowed(img, lay, blur=10, k=0.6):
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: int(v * k))
    img.paste((0, 0, 0), (0, 0), sh); img.paste(lay, (0, 0), lay); return img


def tag(img, txt, k, y=70, col=(255, 255, 255)):
    """tag kecil penjuru kiri atas (jujur: REKONSTRUKSI 3D / tempat & masa)"""
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(255 * k); f = F8(22)
    x0 = 40 * S; tw = d.textlength(txt, font=f)
    d.rounded_rectangle((x0, y * S, x0 + tw + 32 * S, (y + 40) * S), 8 * S, fill=(0, 0, 0, int(140 * k)))
    d.rectangle((x0, y * S, x0 + 5 * S, (y + 40) * S), fill=(220, 30, 30, a))
    d.text((x0 + 18 * S, (y + 20) * S), txt, font=f, fill=col + (a,), anchor='lm')
    img.paste(lay, (0, 0), lay); return img


def big_title(img, dt):
    """'LAGENDA YANG HILANG' — masuk dengan jejak (tracking) mengecil, merah pada HILANG"""
    k = ease(dt / 0.25); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(255 * k)
    f1, f2 = F9(44), F9(92); sp = (1 - k) * 18 * S
    def spaced(y, txt, f, col):
        ws = [d.textlength(c, font=f) for c in txt]; tot = sum(ws) + sp * (len(txt) - 1); x = W / 2 - tot / 2
        for c, w in zip(txt, ws): d.text((x, y), c, font=f, fill=col + (a,), anchor='lm'); x += w + sp
    spaced(H * 0.3, 'LAGENDA YANG', f1, (240, 240, 240)); spaced(H * 0.3 + 78 * S, 'HILANG', f2, (230, 28, 28))
    return shadowed(img, lay, 12, 0.7)


def name_label(img, lines, dt, right=False):
    """label nama dokumentari; right=True untuk orang di sebelah kanan bingkai"""
    k = ease(dt / 0.35); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(255 * k)
    f1, f2 = F8(26), F9(50); wmax = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2)) + 22 * S
    x0 = (48 * S - (1 - k) * 300 * S) if not right else (W - 48 * S - wmax + (1 - k) * 300 * S); y0 = H * 0.6
    d.rectangle((x0, y0, x0 + 8 * S, y0 + 92 * S), fill=(225, 30, 30, a))
    d.text((x0 + 22 * S, y0 + 4 * S), lines[0], font=f1, fill=(235, 235, 235, a)); d.text((x0 + 22 * S, y0 + 34 * S), lines[1], font=f2, fill=(255, 255, 255, a))
    return shadowed(img, lay, 8, 0.55)


def cg(sid, k):
    d = os.path.join(ANIM, sid); fs = sorted(f for f in os.listdir(d) if f[0].isdigit())
    a = cv2.imread(os.path.join(d, fs[min(len(fs) - 1, k)]))[..., ::-1]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    bl = cv2.GaussianBlur(a, (0, 0), 1.2 * S); return np.clip(a + (a - bl) * 0.5, 0, 255)


def blueprint_frame():
    im = Image.open(BLUE).convert('RGB'); iw, ih = im.size; s = H / ih; im = im.resize((int(iw * s), H), Image.LANCZOS)
    x0 = (im.width - W) // 2; return np.asarray(im.crop((x0, 0, x0 + W, H))).astype(np.float32)


def frames():
    bp = blueprint_frame()
    for sid, a, b in SEGS:
        n = round(b * FPS) - round(a * FPS)
        for k in range(n):
            t = a + k / FPS; arr = cg(sid, k)
            if sid == 'S03' and k >= n - int(0.5 * FPS):                 # lap padan -> pelan biru
                u = ease((k - (n - int(0.5 * FPS))) / (0.5 * FPS)); arr = arr * (1 - u) + bp * u
            if sid == 'S04' and k < int(0.45 * FPS):                     # pelan biru -> bengkel
                u = 1 - ease(k / (0.45 * FPS)); arr = arr * (1 - u) + bp * u
            if sid == 'S02B' and k < 4: arr = arr + (255 - arr) * (1 - k / 4) * 0.5   # kilat potong pada 'hilang'
            if sid == 'S11' and k < 5: arr = arr * (k / 5)                 # keluar dari hitam pintu
            if sid in ('S05', 'S06') and k < 3:                           # whip ringkas
                r = [40, 22, 8][k] * S; arr = np.roll(C.hblur(arr, r), int(r * 0.6), axis=1)
            yield arr, t, sid, k, n


def main():
    out = sys.argv[1]; vid = out.replace('.mp4', '_v.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    g = 0
    for arr, t, sid, k, n in frames():
        arr = C.film_post(arr, True)
        if t - T0 < 0.35: arr = arr * ease((t - T0) / 0.35)               # masuk dari hitam
        im = Image.fromarray(arr.astype(np.uint8))
        if t >= 0.6: im = tag(im, 'REKONSTRUKSI 3D', min(1, (t - max(0.6, T0)) / 0.3), y=70, col=(255, 205, 90))
        if sid == 'S11' and t >= 38.56: im = tag(im, 'BASEMENT RUMAH AUFRECHT', min(1, (t - 38.56) / 0.3), y=122)
        if sid == 'S02B': im = big_title(im, k / FPS)
        if sid == 'S04' and 11.14 <= t: im = tag(im, 'JERMAN · 1960-AN', min(1, (t - 11.14) / 0.3), y=122)
        if sid == 'S05' and t >= 15.0: im = name_label(im, ('HANS WERNER', 'AUFRECHT'), t - 15.0) if t < 16.42 else name_label(im, ('ERHARD', 'MELCHER'), t - 16.42, right=True)
        w = C.word_at(t)
        if w: im = C.caption(im, w)
        ff.stdin.write(im.tobytes()); g += 1
    ff.stdin.close(); ff.wait()
    (mix if PART == 1 else mix2)(vid, out, g / FPS)
    print('OK', out, g, 'frames', g / FPS, 's')


# ------------------------------------------------------------------ bunyi (semua dijana: hingar + sintesis, tiada muzik)
rng = np.random.default_rng(21)


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))


def N(d): return int(d * SR)


def tt(d): return np.arange(N(d)) / SR


def room(d, lo=40, hi=300, g=0.006): return bp(rng.normal(0, 1, N(d)), lo, hi) * g


def sub_hit(d=2.0, f0=55, g=0.5):
    t = tt(d); f = f0 * (1 + 1.5 * np.exp(-t * 18)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 2.2) * g + bp(rng.normal(0, 1, N(d)), 30, 180) * np.exp(-t * 4) * g * 0.6


def tube_on(d, ticks=(0.0, 0.06, 0.13, 0.24)):
    """pendarfluor menyala: klik pemula + dengung 100 Hz + desis"""
    t = tt(d); y = np.zeros(N(d))
    for c in ticks:
        i = N(c); m = min(600, len(y) - i); y[i:i + m] += bp(rng.normal(0, 1, 600), 1500, 7000)[:m] * np.exp(-np.arange(m) / 60) * 0.35
    on = np.clip((t - ticks[-1]) / 0.05, 0, 1)
    hum = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t) + 0.25 * np.sin(2 * np.pi * 300 * t)) * 0.012
    return y + hum * on + bp(rng.normal(0, 1, N(d)), 3000, 9000) * 0.003 * on


def whoosh(d=0.45, g=0.25, up=True):
    t = tt(d); x = rng.normal(0, 1, N(d)); out = np.zeros(N(d)); seg = 1024
    for i in range(0, N(d), seg):
        u = i / N(d); fc = 300 + 3500 * (u if up else 1 - u)
        out[i:i + seg] = bp(x[i:i + seg], fc * 0.6, fc * 1.6)[:len(out[i:i + seg])]
    return out * np.sin(np.pi * t / d) ** 2 * g


def paper(d=0.35, g=0.18):
    t = tt(d); return bp(rng.normal(0, 1, N(d)), 1200, 8000) * (np.abs(np.sin(t * 40)) ** 3) * np.exp(-t * 5) * g


def clank(f=(820, 1370, 2210), d=0.8, g=0.08):
    t = tt(d); return sum(np.sin(2 * np.pi * fi * t) * np.exp(-t * (6 + i * 3)) for i, fi in enumerate(f)) * g


def click(g=0.2):
    return bp(rng.normal(0, 1, 500), 2000, 9000) * np.exp(-np.arange(500) / 40) * g


def workshop(d):
    """bengkel 60-an: dengung mesin jauh + kipas + dentingan jarang"""
    t = tt(d); y = room(d, 50, 500, 0.01) + np.sin(2 * np.pi * 50 * t) * 0.004 + bp(rng.normal(0, 1, N(d)), 400, 2500) * 0.002
    for c in (0.7, 2.3, 3.9, 4.6):
        if c < d: i = N(c); a = clank(g=0.035)[:len(y) - i]; y[i:i + len(a)] += a
    return y


def add(y, t0, a, T0=0.0):
    i = N(t0 - T0)
    if i < 0: a = a[-i:]; i = 0
    m = min(len(a), len(y) - i)
    if m > 0: y[i:i + m] += a[:m]


def mix(vid, out, total):
    y = np.zeros(N(total))
    # S01 gelap + lampu menyala
    add(y, 0.0, room(4.6, 30, 200, 0.012)); add(y, 0.02, sub_hit(2.5, 48, 0.35)); add(y, 0.55, tube_on(4.0))
    add(y, 4.40, whoosh(0.35, 0.18))
    add(y, 4.50, paper(0.4))                                                    # S02A foto
    add(y, 4.94, sub_hit(2.2, 42, 0.55)); add(y, 4.94, tube_on(1.2, ticks=(0.0,)) * 0.6)   # S02B 'hilang'
    add(y, 6.06, room(3.3, 30, 250, 0.014) + bp(rng.normal(0, 1, N(3.3)), 2000, 6000) * 0.0015)   # S03 sejuk, kosong
    add(y, 8.9, whoosh(0.6, 0.15, up=False))                                   # lap ke pelan biru
    add(y, 9.26, workshop(5.4))                                                 # S04
    add(y, 14.55, whoosh(0.3, 0.14)); add(y, 14.64, workshop(3.3) * 0.7)
    add(y, 15.2, paper(0.5, 0.12)); add(y, 16.1, click(0.18)); add(y, 16.5, click(0.14))   # S05 pelan + angkup
    add(y, 17.78, whoosh(0.3, 0.14)); add(y, 17.86, workshop(3.0) * 0.5)
    for i, c in enumerate(np.arange(18.3, 20.7, 0.19)): add(y, c, click(0.05 + 0.02 * (i % 2)))   # S06 aci berputar: tik halus
    add(y, 18.2, clank((1900, 3100), 0.5, 0.03))
    y = np.stack([y, y], 1).astype(np.float32)
    vo_path = next(os.path.join(HERE, 'raw', 'Voiceover', f) for f in os.listdir(os.path.join(HERE, 'raw', 'Voiceover')))
    vo = C.dec(vo_path, 0.0, total)[:len(y)]; y[:len(vo)] += vo
    fo = N(0.25); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    y = y / max(1.0, np.abs(y).max() / 0.95)
    wav = out.replace('.mp4', '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', wav], input=y.tobytes(), check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-shortest', out], check=True)


def ratchet(d, phase=0.2):
    y = np.zeros(N(d)); cyc = 0.62; t = -phase
    while t < d:
        for c in np.arange(0.58 * cyc, cyc, 0.028):
            if t + c >= 0: add(y, t + c, bp(rng.normal(0, 1, 400), 2500, 9000) * np.exp(-np.arange(400) / 35.0) * 0.12)
        if t + 0.58 * cyc >= 0: add(y, t + 0.58 * cyc, np.sin(2 * np.pi * 1900 * np.arange(2400) / SR) * np.exp(-np.arange(2400) / 300) * 0.03)
        t += cyc
    return y


def slide(d, g=0.1):
    t = tt(d); return bp(rng.normal(0, 1, N(d)), 300, 3000) * (0.5 + 0.5 * np.sin(t * 90) ** 2) * np.sin(np.pi * t / d) * g


def rumble(d, g=0.12):
    t = tt(d); return (bp(rng.normal(0, 1, N(d)), 40, 400) * 1.0 + bp(rng.normal(0, 1, N(d)), 800, 2500) * 0.25 * (np.sin(t * 37) > 0.6)) * np.sin(np.pi * t / d) ** 0.5 * g


def bell(d=1.6, g=0.05):
    t = tt(d); y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((660, 1.5), (1584, 2.5), (2340, 4))); trem = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 22 * t))
    return y * trem * np.clip(1.1 - t / d, 0, 1) * g


def mix2(vid, out, total):
    y = np.zeros(N(total)); A = lambda t, a: add(y, t, a, T0)
    A(20.80, workshop(3.8) * 0.6 + room(3.8, 40, 300, 0.006))
    A(21.95, clank((700, 1250, 2050), 0.7, 0.07))                                   # sepana diletak
    A(24.56, room(3.0, 40, 300, 0.008)); A(24.82, slide(0.45, 0.12)); A(25.28, clank((320, 610, 1180), 0.9, 0.12)); A(25.28, sub_hit(0.8, 70, 0.18))
    A(25.62, click(0.35)); A(25.63, clank((5200,), 0.15, 0.02))                      # suis lampu
    A(27.50, room(2.4, 40, 250, 0.006))
    A(28.0, click(0.16)); A(29.0, click(0.2)); A(29.0, clank((1100, 2600), 0.25, 0.03)); A(29.02, bell(1.6, 0.03))   # detik + jarum minit + loceng syif
    A(30.02, clank((4100, 6800, 9100), 0.4, 0.03)); A(30.2, clank((3900, 7200), 0.35, 0.02)); A(29.95, paper(0.35, 0.08))   # syiling
    A(31.78, room(3.5, 30, 220, 0.01))
    A(34.53, clank((480, 930, 1700), 0.6, 0.06)); A(34.4, slide(0.3, 0.05))          # peti alat diangkat
    A(35.28, whoosh(1.9, 0.07) + room(1.9, 100, 2000, 0.01)); A(37.25, rumble(0.8, 0.2)); A(38.03, sub_hit(1.2, 55, 0.45)); A(38.03, clank((180, 410, 760), 1.0, 0.1))
    A(38.30, room(2.6, 30, 200, 0.012) + np.sin(2 * np.pi * 100 * tt(2.6)) * 0.004 + ratchet(2.6))
    yy = np.stack([y, y], 1).astype(np.float32)
    vo_path = next(os.path.join(HERE, 'raw', 'Voiceover', f) for f in os.listdir(os.path.join(HERE, 'raw', 'Voiceover')))
    vo = C.dec(vo_path, T0, total)[:len(yy)]; yy[:len(vo)] += vo
    fo = N(0.25); yy[-fo:] *= np.linspace(1, 0, fo)[:, None]; fi = N(0.08); yy[:fi] *= np.linspace(0, 1, fi)[:, None]
    yy = yy / max(1.0, np.abs(yy).max() / 0.95)
    wav = out.replace('.mp4', '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', wav], input=yy.tobytes(), check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-shortest', out], check=True)


if __name__ == '__main__':
    main()
