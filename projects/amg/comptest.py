"""AMG — komposit JUJUKAN UJIAN (kelulusan visual): 1080×1920 @ 60 fps.
CG dirender 540×960 (r3d/amgtest.py) -> dinaikkan Lanczos 2× -> pasca-filem. T3 bersambung ke footage 3777 dengan lap kabus.
Bunyi: VO + foley/ambien disintesis (ratchet, hujan, kereta lalu, angin). TIADA muzik.
  python3 comptest.py <out.mp4>"""
import os, sys, subprocess
os.environ['OUTW'] = '1080'
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import comp1 as C

HERE = C.HERE; B = C.B; W, H, S = C.W, C.H, C.S
FPS = 60; SR = 48000
ANIM = os.path.join(B, 'test', 'anim')
GAP = 0.5
TESTS = [   # (id, VO dari, VO hingga, label, ekor footage (s))
    ('T1', 39.54, 40.88, 'UJIAN 1  ·  BASEMENT, MALAM', 0.0),
    ('T2', 67.40, 68.90, 'UJIAN 2  ·  SPA 1971, HUJAN', 0.0),
    ('T3', 99.78, 101.28, 'UJIAN 3  ·  CG → FOOTAGE SEBENAR', 1.9),
]
FOG = np.array([196, 200, 206], np.float32)
LF = ImageFont.truetype(os.path.join(C.GFONT, 'montserrat-latin-800-normal.ttf'), round(26 * S))


def tag(img, txt, k):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(255 * k)
    d.rounded_rectangle((40 * S, 60 * S, 40 * S + d.textlength(txt, font=LF) + 36 * S, 106 * S), 10 * S, fill=(0, 0, 0, int(150 * k)))
    d.text((58 * S, 83 * S), txt, font=LF, fill=(255, 200, 80, a), anchor='lm')
    img.paste(lay, (0, 0), lay); return img


def cg(sid, i):
    a = cv2.imread(os.path.join(ANIM, sid, f'{i:04d}.jpg'))[..., ::-1]
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)


def foot(i):
    d = os.path.join(B, 'foot', '3777'); n = len(os.listdir(d)); i = min(max(i, 1), n)
    im = cv2.imread(os.path.join(d, f'{i:04d}.jpg'))[..., ::-1].astype(np.float32)
    return im


def ensure_foot():
    d = os.path.join(B, 'foot', '3777')
    if os.path.isdir(d) and len(os.listdir(d)) > 100: return
    os.makedirs(d, exist_ok=True)
    src = os.path.join(HERE, 'raw', 'Raw video', 'IMG_3777.MOV')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=1080:1920:flags=lanczos', '-q:v', '2', os.path.join(d, '%04d.jpg')], check=True)


def frames():
    """jana (imej, masa VO) untuk setiap bingkai; None = jurang hitam"""
    for sid, a, b, lab, tail in TESTS:
        n = len([f for f in os.listdir(os.path.join(ANIM, sid)) if f[0].isdigit()])
        for k in range(n):
            arr = cg(sid, k + 1); t = a + k / FPS
            if sid == 'T3':   # kabus menebal -> putih sebelum footage
                u = C.ease((k - (n - 24)) / 24); arr = arr * (1 - u) + FOG * u
            yield arr, t, sid, k, lab, True
        for k in range(int(tail * FPS)):
            arr = foot(k + 1); t = b + k / FPS
            # lap kabus keluar: putih -> footage, dengan kabur yang hilang
            u = 1 - C.ease(k / 30)
            if u > 0:
                bl = cv2.GaussianBlur(arr, (0, 0), 1 + 14 * u); arr = bl * (1 - u) + FOG * u
            # tolak masuk perlahan
            z = 1.0 + 0.05 * k / (tail * FPS); h0, w0 = arr.shape[:2]
            M = np.float32([[z, 0, w0 / 2 * (1 - z)], [0, z, h0 / 2 * (1 - z)]]); arr = cv2.warpAffine(arr, M, (w0, h0), borderMode=cv2.BORDER_REFLECT)
            yield arr, t, sid, n + k, lab, False
        for _ in range(int(GAP * FPS)): yield None, None, None, None, None, None


def main():
    out = sys.argv[1]; vid = out.replace('.mp4', '_v.mp4')
    ensure_foot()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    timeline = []; g = 0
    for arr, t, sid, k, lab, is_cg in frames():
        if arr is None:
            ff.stdin.write(np.zeros((H, W, 3), np.uint8).tobytes()); g += 1; continue
        if k == 0: timeline.append((g / FPS, sid, t))
        arr = C.film_post(arr, True) if is_cg else np.clip(arr * C.VIG, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8))
        im = tag(im, lab, min(1, k / 10))
        w = C.word_at(t)
        if w: im = C.caption(im, w)
        ff.stdin.write(im.tobytes()); g += 1
    ff.stdin.close(); ff.wait()
    mix(vid, out, timeline, g / FPS)
    print('OK', out, g, 'frames', g / FPS, 's')


# ------------------------------------------------------------------ bunyi
rng = np.random.default_rng(11)


def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))


def s_ratchet(dur):
    """T1: dengung bilik + klik ratchet semasa lejang balik (ikut amgtest.T1.ang)."""
    n = int(dur * SR); y = bp(rng.normal(0, 1, n), 60, 400) * 0.004 + np.sin(2 * np.pi * 100 * np.arange(n) / SR) * 0.0015
    cyc = 0.62; t = 0.0
    while t < dur:
        for c in np.arange(0.58 * cyc, cyc, 0.028):
            i = int((t + c) * SR)
            if i + 400 < n:
                env = np.exp(-np.arange(400) / 35.0); y[i:i + 400] += bp(rng.normal(0, 1, 400), 2500, 9000) * env * 0.25
        i = int((t + 0.58 * cyc) * SR)       # hentak hujung lejang (logam)
        if i + 2400 < n: y[i:i + 2400] += np.sin(2 * np.pi * 1900 * np.arange(2400) / SR) * np.exp(-np.arange(2400) / 300) * 0.06
        t += cyc
    return y


def s_spa(dur, tp=0.78, v=36.0, d0=3.7):
    """T2: hujan lebat + kereta lalu (harmonik enjin dengan Doppler, desis tayar basah)."""
    n = int(dur * SR); tt = np.arange(n) / SR
    rain = bp(rng.normal(0, 1, n), 900, 12000) * 0.05 + bp(rng.normal(0, 1, n), 80, 600) * 0.03
    x = v * (tt - tp); d = np.sqrt(x ** 2 + d0 ** 2); vr = v * x / d
    f0 = 235.0 * 343 / (343 + vr)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    eng = sum(np.sin(ph * h) / h ** 0.8 for h in range(1, 9)) + bp(rng.normal(0, 1, n), 80, 1500) * 0.6
    amp = 1.0 / (d / d0) ** 1.6
    hiss = bp(rng.normal(0, 1, n), 1500, 9000) * amp * 0.5
    return rain + (eng * 0.12 + hiss) * amp


def s_fog(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    wind = bp(rng.normal(0, 1, n), 60, 900) * (0.03 + 0.01 * np.sin(tt * 1.3))
    ph = 2 * np.pi * np.cumsum(np.full(n, 150.0)) / SR
    hum = sum(np.sin(ph * h) / h for h in range(1, 5)) * 0.03 * np.exp(-tt / 1.2)
    return wind + hum


def mix(vid, out, timeline, total):
    n = int(total * SR) + SR; y = np.zeros((n, 2), np.float32)
    vo_path = next(os.path.join(HERE, 'raw', 'Voiceover', f) for f in os.listdir(os.path.join(HERE, 'raw', 'Voiceover')))
    for g0, sid, t0 in timeline:
        a, b, tail = [(x[1], x[2], x[4]) for x in TESTS if x[0] == sid][0]
        dur = b - a + tail; i = int(g0 * SR)
        vo = C.dec(vo_path, a, dur)[:int(dur * SR)]
        m = min(len(vo), n - i); y[i:i + m] += vo[:m]
        amb = {'T1': s_ratchet, 'T2': s_spa, 'T3': s_fog}[sid](b - a)
        m = min(len(amb), n - i); y[i:i + m] += amb[:m, None].astype(np.float32)
        if sid == 'T3':
            wh = C.dec(os.path.join(C.SFXD, C.SFX['whoosh'])) * 0.3; j = int((g0 + b - a - 0.25) * SR); m = min(len(wh), n - j); y[j:j + m] += wh[:m]
    y = y[:int(total * SR)]
    fo = int(0.3 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    y = y / max(1.0, np.abs(y).max() / 0.95)
    wav = out.replace('.mp4', '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', wav], input=y.astype(np.float32).tobytes(), check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-shortest', out], check=True)


if __name__ == '__main__':
    main()
