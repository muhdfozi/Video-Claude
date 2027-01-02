"""AMG Bahagian 1 (0–27.2 s) — komposit versi REALISTIK: footage sebenar (pembuka) + syot CG fotoreal (r3d/amg1.py) + pasca-filem,
label nama, kapsyen satu perkataan, campuran VO + muzik (ducking) + SFX.
  python3 comp1.py <out.mp4>   (OUTW=720 lalai)"""
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, 'build')
GFONT = os.path.join(HERE, '..', 'gr86', 'build', 'fonts')
FPS = 24
W = int(os.environ.get('OUTW', 720)); H = W * 16 // 9; S = W / 720
CAP = ImageFont.truetype(os.path.join(GFONT, 'montserrat-latin-800-normal.ttf'), round(54 * S))
CAP_Y = round(1420 / 1920 * H)
T0, T1 = 0.0, 27.2


def F(clip, st, sp, z, **kw): return dict(kind='foot', clip=clip, st=st, sp=sp, z=z, fps=60, **kw)
def C(sid, **kw): return dict(kind='cg', dir=os.path.join(B, 'anim', sid), **kw)


SEGS = [
    (0.00, 2.26, F(3785, 0.0, 0.55, [(0.0, 1.0, 0.55, 0.55), (2.26, 1.55, 0.57, 0.56)], title=True)),
    (2.26, 4.90, C('A02', whip=True)),
    (4.90, 6.06, C('A03', flash=True)),
    (6.06, 9.26, C('A04', whip=True)),
    (9.26, 12.22, C('A05', whip=True)),
    (12.22, 14.64, C('A06')),
    (14.64, 16.42, C('A07', label=('HANS WERNER', 'AUFRECHT'), whip=True)),
    (16.42, 17.86, C('A08', label=('ERHARD', 'MELCHER'), whip=True)),
    (17.86, 20.80, C('A09', whip=True)),
    (20.80, 24.56, C('A10', shake=23.28)),
    (24.56, 27.20, C('A11')),
]

# ------------------------------------------------------------------ kapsyen (whisper + pembetulan ejaan)
FIX = {'Alfred,': 'Aufrecht,', 'Alfred': 'Aufrecht', '60an': '60-an', 'ujung': 'hujung', 'lita': 'litar', 'Aspah': 'Aspach', 'diorang': 'diorang'}
WORDS, ENDS = [], []
for s in json.load(open(os.path.join(HERE, 'vo_whisper.json'))):
    for w in s['words']:
        WORDS.append((w['t'], FIX.get(w['w'], w['w']).strip(',.'))); ENDS.append(w['e'])


def word_at(t):
    cur = None
    for i, (t0, w) in enumerate(WORDS):
        if t >= t0 - 0.02 and (i + 1 == len(WORDS) or t < WORDS[i + 1][0] - 0.02) and t < ENDS[i] + 0.35: cur = w
    return cur


def caption(img, txt):
    sh = Image.new('L', img.size, 0); ds = ImageDraw.Draw(sh)
    ds.text((W / 2 + 2 * S, CAP_Y + 4 * S), txt, font=CAP, fill=200, anchor='mm', stroke_width=round(6 * S), stroke_fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(6 * S))
    img.paste((0, 0, 0), (0, 0), sh.point(lambda v: int(v * 0.75)))
    ImageDraw.Draw(img).text((W / 2, CAP_Y), txt, font=CAP, fill=(255, 255, 255), anchor='mm', stroke_width=round(2 * S), stroke_fill=(20, 20, 20))
    return img


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def title(img, t):
    k = ease(min(1, t / 0.18)); sc = 1.1 - 0.1 * k
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(os.path.join(GFONT, 'montserrat-latin-900-normal.ttf'), round(66 * S * sc))
    for i, (txt, col) in enumerate((('KERETA AMG', (255, 255, 255)), ('YANG HILANG', (235, 30, 30)))):
        d.text((W / 2, H * 0.2 + i * 80 * S * sc), txt, font=f, fill=col + (int(255 * k),), anchor='mm', stroke_width=round(3 * S), stroke_fill=(15, 15, 15, int(255 * k)))
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.6))
    img.paste((0, 0, 0), (0, 0), sh); img.paste(lay, (0, 0), lay)
    return img


def label(img, lines, dt):
    """Label nama gaya dokumentari: bar merah + nama, masuk dari kiri."""
    k = ease(dt / 0.35); x0 = 48 * S - (1 - k) * 300 * S; y0 = H * 0.6
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f1 = ImageFont.truetype(os.path.join(GFONT, 'montserrat-latin-800-normal.ttf'), round(26 * S))
    f2 = ImageFont.truetype(os.path.join(GFONT, 'montserrat-latin-900-normal.ttf'), round(50 * S))
    a = int(255 * k)
    d.rectangle((x0, y0, x0 + 8 * S, y0 + 92 * S), fill=(225, 30, 30, a))
    d.text((x0 + 22 * S, y0 + 4 * S), lines[0], font=f1, fill=(235, 235, 235, a))
    d.text((x0 + 22 * S, y0 + 34 * S), lines[1], font=f2, fill=(255, 255, 255, a))
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(8 * S)).point(lambda v: int(v * 0.55))
    img.paste((0, 0, 0), (0, 0), sh); img.paste(lay, (0, 0), lay)
    return img


# ------------------------------------------------------------------ pasca-filem
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.3 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).clip(0.55, 1)[..., None].astype(np.float32)
rng = np.random.default_rng(7)


def film_post(a, real):
    a = a.astype(np.float32)
    if real:
        hi = np.clip(a - 185, 0, None)
        bl = cv2.GaussianBlur(hi, (0, 0), 9 * S) * 0.55 + cv2.GaussianBlur(hi, (0, 0), 28 * S) * 0.45
        a = a + bl * 0.9; a[..., 0] += bl[..., 0] * 0.15
        h, w = a.shape[:2]; c = 1.0015
        for ch, sc in ((0, c), (2, 1 / c)):
            M = np.float32([[sc, 0, w / 2 * (1 - sc)], [0, sc, h / 2 * (1 - sc)]])
            a[..., ch] = cv2.warpAffine(a[..., ch], M, (w, h), borderMode=cv2.BORDER_REFLECT)
    g = cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 0.6 * S) * (5.0 if real else 3.0)
    return np.clip((a + g[..., None]) * VIG, 0, 255)


def hblur(a, r):
    k = int(r)
    if k < 2: return a
    c = np.cumsum(np.pad(a.astype(np.float32), ((0, 0), (k, k), (0, 0)), mode='edge'), axis=1)
    return ((c[:, 2 * k:] - c[:, :-2 * k]) / (2 * k))[:, :a.shape[1]]


def zoom_at(z, t):
    if t <= z[0][0]: return z[0][1:4]
    for k0, k1 in zip(z, z[1:]):
        if k0[0] <= t <= k1[0]:
            a = ease((t - k0[0]) / (k1[0] - k0[0])); return tuple(k0[i] + (k1[i] - k0[i]) * a for i in (1, 2, 3))
    return z[-1][1:4]


def foot_frame(seg, tl, t):
    d = os.path.join(B, 'foot', str(seg['clip'])); n = len(os.listdir(d))
    i = int(np.clip(int((seg['st'] + tl * seg['sp']) * seg['fps']) + 1, 1, n))
    im = Image.open(os.path.join(d, f'{i:04d}.jpg')).convert('RGB')
    s, cx, cy = zoom_at(seg['z'], t); iw, ih = im.size; ww, wh = iw / s, ih / s
    x0 = min(max(cx * iw - ww / 2, 0), iw - ww); y0 = min(max(cy * ih - wh / 2, 0), ih - wh)
    return im.crop((int(x0), int(y0), int(x0 + ww), int(y0 + wh))).resize((W, H), Image.BICUBIC)


def main():
    out = sys.argv[1]; vid = out.replace('.mp4', '_v.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    g = 0
    for si, (a, b, seg) in enumerate(SEGS):
        n = round(b * FPS) - round(a * FPS); nxt = SEGS[si + 1][2] if si + 1 < len(SEGS) else {}
        for k in range(n):
            t = (g + k) / FPS
            if seg['kind'] == 'cg':
                fs = sorted(f for f in os.listdir(seg['dir']) if f[0].isdigit())
                im = Image.open(os.path.join(seg['dir'], fs[min(len(fs) - 1, k)])).convert('RGB').resize((W, H), Image.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(1.2 * S, 40, 2))
            else:
                im = foot_frame(seg, k / FPS, t)
            arr = np.asarray(im).astype(np.float32)
            r = 0
            if seg.get('whip') and k < 3: r = [70, 40, 15][k]
            if nxt.get('whip') and k >= n - 2: r = [30, 70][k - (n - 2)]
            r *= S
            if r: arr = np.roll(hblur(arr, r), int(r * 0.6) * (1 if k < 3 else -1), axis=1)
            if seg.get('shake') is not None:
                dt = t - seg['shake']
                if 0 <= dt < 0.35: arr = np.roll(arr, int(14 * S * (1 - dt / 0.35) * np.sin(dt * 90)), axis=0)
            if seg.get('flash') and k < 5: arr = arr + (255 - arr) * (1 - k / 5) * 0.6
            arr = film_post(arr, seg['kind'] == 'cg')
            im = Image.fromarray(arr.astype(np.uint8))
            if seg.get('title'): im = title(im, t)
            if seg.get('label') and k >= 6: im = label(im, seg['label'], (k - 6) / FPS)
            w = word_at(t)
            if w: im = caption(im, w)
            ff.stdin.write(im.tobytes())
        g += n
    ff.stdin.close(); ff.wait()
    mix(vid, out)
    print('OK', out, g, 'frames')


# ------------------------------------------------------------------ audio
SR = 48000
SFXD = os.path.join(HERE, 'raw', 'sfx')
SFX = {'hit': '03_Editverse_SFX_Breakdown/03 - MA Original Sound (Hit).wav', 'whoosh': '03_Editverse_SFX_Breakdown/05 - Short Whoosh.wav',
       'swish': '03_Editverse_SFX_Breakdown/09 - Mixkit Swish.wav', 'click': '05_JayBendon_SFX_Breakdown/07 - Click.wav',
       'flicker': '05_JayBendon_SFX_Breakdown/03 - Flicker v3.wav', 'lowrise': '02_AuraFX_Sound_Effects_For_Motion/07 - Low Rise.wav',
       'shutter': '05_JayBendon_SFX_Breakdown/09 - Shutter.wav', 'riser': '02_AuraFX_Sound_Effects_For_Motion/06 - Riser.wav'}
CUES = [(0.02, 'hit', 0.5), (2.16, 'whoosh', 0.45), (4.9, 'flicker', 0.5), (4.92, 'hit', 0.45), (5.96, 'whoosh', 0.4), (9.16, 'whoosh', 0.4),
        (12.0, 'lowrise', 0.25), (14.54, 'whoosh', 0.4), (16.32, 'whoosh', 0.4), (17.76, 'whoosh', 0.45), (23.28, 'hit', 0.9), (25.7, 'click', 0.8), (25.74, 'flicker', 0.35)]


def dec(path, ss=0.0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def mix(vid, out):
    n = int((T1 - T0) * SR)
    vo = dec(next(os.path.join(HERE, 'raw', 'Voiceover', f) for f in os.listdir(os.path.join(HERE, 'raw', 'Voiceover'))), T0, T1 - T0)[:n]
    vo = np.pad(vo, ((0, n - len(vo)), (0, 0)))
    mus = dec(os.path.join(HERE, 'raw', 'Music', os.listdir(os.path.join(HERE, 'raw', 'Music'))[0]), 1.0, T1 - T0)[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    env = np.abs(vo).mean(1); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')
    duck = 0.32 - 0.2 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    sfx = np.zeros((n, 2), np.float32)
    for t, key, gain in CUES:
        a = dec(os.path.join(SFXD, SFX[key])) * gain; i = int((t - T0) * SR); m = min(len(a), n - i)
        if m > 0: sfx[i:i + m] += a[:m]
    y = vo * 1.0 + mus * duck[:, None] + sfx
    fo = int(0.6 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 0.5
    y = y / max(1.0, np.abs(y).max() / 0.95)
    wav = out.replace('.mp4', '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', wav], input=y.astype(np.float32).tobytes(), check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-shortest', out], check=True)


if __name__ == '__main__':
    main()
