"""Komposit HIBRID: footage sebenar GR86 (build/foot1080) + syot 3D + overlay 3D lutsinar yang dijejak (tracked) atas footage.
Gaya Ricks: potong 1–2 s, tolak-masuk perlahan, whip blur, gegar, kapsyen satu perkataan.
  python3 hyb.py <2|3> <out_video.mp4>"""
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'build')
FPS = 24
W = int(os.environ.get('OUTW', 720)); H = W * 16 // 9; S = W / 720
FONT = ImageFont.truetype(os.path.join(B, 'fonts', 'montserrat-latin-800-normal.ttf'), round(54 * S))
CAP_Y = round(1420 / 1920 * H)
FOOTFPS = {3734: 60, 3698: 30, 3680: 60, 3681: 60, 3682: 60, 3670: 60, 3671: 60, 3689: 60, 3687: 30, 3691: 30, 3692: 60,
           3693: 30, 3695: 60, '3692blank': 60, 3699: 30, 3696: 60, 3668: 60, 3673: 60, 3690: 30, 3685: 60}


HD = os.environ.get('HD') == '1'


def R3(d, sid, skip=0): return dict(kind='3d', dir=os.path.join(B, 'r3d', d + ('_hd' if HD else ''), sid), skip=skip)
def FT(clip, st=0.0, sp=0.8, z=None, **kw): return dict(kind='foot', clip=clip, st=st, sp=sp, z=z, **kw)


# ------------------------------------------------------------------ garis masa (s global)
def R3x(d, sid, **kw): r = R3(d, sid); r.update(kw); return r


PARTS = {
    1: [(a, b, R3x('fr', sid, whip=sid in {'S03', 'S05', 'S09', 'S13'}, shakes={'S09': [13.4, 13.95, 14.4]}.get(sid, []), dark={'S14': 23.0}.get(sid)))
        for sid, a, b in [('S01', 0.00, 2.10), ('S02', 2.10, 3.30), ('S03', 3.30, 4.62), ('S04', 4.62, 5.75), ('S05', 5.75, 7.45),
                          ('S06', 7.45, 8.80), ('S07', 8.80, 11.00), ('S08', 11.00, 12.20), ('S09', 12.20, 15.30), ('S10', 15.30, 16.80),
                          ('S11', 16.80, 18.30), ('S12', 18.30, 19.80), ('S13', 19.80, 21.45), ('S14', 21.45, 24.35)]],
    # Bahagian 1 versi REALISTIK: footage sebenar + syot CG fotoreal (real/real1.py, Cycles) + pasca-filem
    11: [(0.00, 2.10, FT(3668, 0.0, 0.55, z=[(0.0, 1.0, 0.5, 0.52), (2.10, 1.12, 0.5, 0.5)], title=True, grain=True)),
         (2.10, 3.30, FT(3734, 0.2, 0.7, z=[(2.10, 1.05, 0.5, 0.55), (3.30, 1.15, 0.5, 0.6)], grain=True))] +
        [(a, b, dict(kind='3d', dir=os.path.join(B, 'real_anim', sid), skip=0, real=True, grain=True, whip=sid in {'R03', 'R05', 'R09', 'R13'}))
         for sid, a, b in [('R03', 3.30, 4.62), ('R04', 4.62, 5.75), ('R05', 5.75, 7.45)]] +
        [(7.45, 8.80, FT('3692blank', 0.0, 0.8, z=[(7.45, 1.2, 0.48, 0.44), (8.80, 1.38, 0.48, 0.44)], grain=True))] +
        [(a, b, dict(kind='3d', dir=os.path.join(B, 'real_anim', sid), skip=0, real=True, grain=True, whip=sid in {'R03', 'R05', 'R09', 'R13'}))
         for sid, a, b in [('R07', 8.80, 11.00), ('R08', 11.00, 12.20), ('R09', 12.20, 15.30), ('R10', 15.30, 16.80),
                           ('R11', 16.80, 18.30), ('R12', 18.30, 19.80), ('R13', 19.80, 21.45), ('R14', 21.45, 24.35)]],
    2: [
        (24.35, 25.85, R3('fr2', 'B2S01')),
        (25.85, 28.05, FT('3697hi', z=[(25.85, 1.05, 0.5, 0.6), (28.05, 1.3, 0.5, 0.52)], whip=True)),
        (28.05, 29.85, R3('fr2', 'B2S03')),
        (29.85, 31.30, R3('fr2', 'B2S04')),
        (31.30, 33.10, R3('fr2', 'B2S05', ), ),
        (33.10, 34.35, R3('fr2', 'B2S06')),
        (34.35, 35.95, FT(3691, 0.0, 0.9, z=[(34.35, 1.45, 0.3, 0.76), (35.95, 1.65, 0.3, 0.78)], whip=True)),
        (35.95, 37.85, R3('fr2', 'B2S08')),
        (37.85, 39.20, FT(3692, 0.3, 0.8, z=[(37.85, 1.7, 0.2, 0.8), (39.20, 1.95, 0.22, 0.82)])),
        (39.20, 41.65, R3('fr2', 'B2S10')),
        (41.65, 43.95, R3('fr2', 'B2S11')),
        (43.95, 45.20, R3('fr2', 'B2S12')),
        (45.20, 46.53, FT(3668, 0.6, 0.7, z=[(45.20, 1.35, 0.5, 0.55), (45.7, 1.08, 0.5, 0.55), (46.53, 1.02, 0.5, 0.55)], flash=True, shake=True)),
    ],
    3: [
        (46.53, 47.95, R3('fr3', 'B3S01')),
        (47.95, 49.30, FT(3680, 0.2, 0.7, z=[(47.95, 1.05, 0.45, 0.62), (49.30, 1.18, 0.42, 0.66)], whip=True)),
        (49.30, 50.40, FT(3681, 0.0, 0.6, z=[(49.30, 1.0, 0.5, 0.5), (50.40, 1.1, 0.5, 0.5)])),
        (50.40, 51.85, FT(3681, 0.7, 0.45, z=[(50.40, 1.12, 0.5, 0.48), (50.60, 1.12, 0.5, 0.48), (50.78, 1.95, 0.47, 0.47, 'snap'), (51.85, 2.1, 0.47, 0.47)])),
        (51.85, 52.95, R3('fr3', 'B3S04')),
        (52.95, 54.20, FT(3734, 1.6, 0.8, z=[(52.95, 1.05, 0.5, 0.45), (54.20, 1.15, 0.5, 0.4)], whip=True)),
        (54.20, 55.10, FT(3671, 0.0, 0.8, z=[(54.20, 1.3, 0.5, 0.35), (54.45, 1.05, 0.5, 0.4), (55.10, 1.1, 0.5, 0.38)], shake=True)),
        (55.10, 57.30, FT(3682, 0.0, 0.7, z=[(55.10, 1.05, 0.5, 0.4), (57.30, 1.25, 0.45, 0.3)])),
        (57.30, 58.85, FT(3671, 1.1, 0.5, z=[(57.30, 1.0, 0.5, 0.5), (58.85, 1.06, 0.5, 0.5)],
                          ov=dict(kind='abang', at=(0.80, 0.93), h=360, t0=57.30))),
        (58.85, 61.20, FT(3670, 0.0, 0.55, z=[(58.85, 1.0, 0.5, 0.45), (61.20, 1.08, 0.5, 0.42)],
                          ov=dict(kind='shirts', pts=[(0.20, 0.478), (0.45, 0.426), (0.70, 0.376)], sc=[1.3, 1.2, 1.1], t0=59.3))),
        (61.20, 63.05, FT(3687, 0.0, 0.9, z=[(61.20, 1.0, 0.5, 0.5), (63.05, 1.18, 0.55, 0.45)], whip=True)),
        (63.05, 64.80, FT(3689, 0.0, 0.8, z=[(63.05, 1.0, 0.5, 0.5), (64.07, 1.02, 0.5, 0.5), (64.23, 1.35, 0.3, 0.22, 'snap'), (64.80, 1.4, 0.3, 0.22)])),
        (64.80, 66.10, FT(3689, 1.0, 0.5, z=[(64.80, 1.05, 0.5, 0.55), (66.10, 1.12, 0.45, 0.55)], ov=dict(kind='tick', at=(0.5, 0.36), t0=65.37))),
        (66.10, 68.30, R3('fr3', 'B3S12')),
        (68.30, 69.30, FT(3687, 1.0, 0.6, z=[(68.30, 1.55, 0.57, 0.3), (69.30, 1.8, 0.57, 0.3)], whip=True)),
        (69.30, 71.25, R3('fr3', 'B3S14')),
        (71.25, 74.10, FT(3692, 0.0, 0.6, z=[(71.25, 1.25, 0.42, 0.44), (74.10, 1.5, 0.42, 0.44)], flash=True,
                          ov=dict(kind='ripple', at=(0.42, 0.42), t0=72.73))),
    ],
    4: [
        (74.10, 75.45, FT(3693, 0.0, 0.9, z=[(74.10, 1.05, 0.6, 0.4), (75.45, 1.3, 0.68, 0.36)], whip=True)),
        (75.45, 76.15, R3('fr4', 'B4S02')),
        (76.15, 77.20, FT(3695, 0.2, 0.9, z=[(76.15, 1.25, 0.5, 0.42), (76.40, 1.05, 0.5, 0.45), (77.20, 1.12, 0.5, 0.42)], shake=True)),
        (77.20, 78.35, R3('fr4', 'B4S04')),
        (78.35, 80.60, R3('fr4', 'B4S05')),
        (80.60, 82.70, FT(3693, 0.4, 0.4, z=[(80.60, 1.35, 0.7, 0.36), (82.70, 1.6, 0.7, 0.35)],
                          ov=dict(kind='sprite', dir='B4O_Q', at=(0.55, 0.225), anchor=(0.5, 0.55), h=820, t0=80.68))),
        (82.70, 84.55, FT('3697hi', z=[(82.70, 1.05, 0.5, 0.62), (84.55, 1.35, 0.5, 0.56)], whip=True)),
        (84.55, 86.35, FT(3698, 0.0, 1.0, z=[(84.55, 1.0, 0.5, 0.55), (86.35, 1.1, 0.45, 0.58)],
                          ov=dict(kind='abang', dir='B4O_POINT', at=(0.24, 0.72), h=330, t0=84.62))),
        (86.35, 87.50, FT(3699, 0.0, 0.8, z=[(86.35, 1.0, 0.5, 0.55), (86.40, 1.0, 0.5, 0.55), (86.56, 1.65, 0.55, 0.67, 'snap'), (87.50, 1.75, 0.55, 0.67)])),
        (87.50, 90.80, R3('fr4', 'B4S10')),
        (90.80, 92.87, R3('fr4', 'B4S11')),
    ],
    5: [
        (92.87, 94.30, R3('fr5', 'B5S01')),
        (94.30, 96.25, R3('fr5', 'B5S02')),
        (96.25, 97.40, FT(3734, 2.4, 0.8, z=[(96.25, 1.05, 0.5, 0.55), (97.40, 1.2, 0.5, 0.62)], whip=True)),
        (97.40, 98.30, FT(3696, 0.0, 0.8, z=[(97.40, 1.0, 0.5, 0.5), (98.30, 1.15, 0.5, 0.52)])),
        (98.30, 99.30, FT(3696, 0.6, 0.6, z=[(98.30, 1.15, 0.5, 0.52), (98.33, 1.15, 0.5, 0.52), (98.49, 2.2, 0.5, 0.545, 'snap'), (99.30, 2.35, 0.5, 0.545)],
                          ov=dict(kind='sprite', dir='B5O_HEART', at=(0.53, 0.475), anchor=(0.5, 0.62), h=480, t0=98.55))),
        (99.30, 100.80, FT(3668, 0.0, 0.8, z=[(99.30, 1.05, 0.5, 0.5), (100.80, 1.2, 0.5, 0.5)], storm=[99.40, 100.43])),
        (100.80, 102.85, FT(3685, 0.5, 0.7, z=[(100.80, 1.05, 0.5, 0.4), (102.85, 1.22, 0.5, 0.32)], whip=True)),
        (102.85, 104.10, FT(3696, 0.2, 0.3, z=[(102.85, 1.3, 0.5, 0.53), (104.10, 1.6, 0.5, 0.54)])),
        (104.10, 105.95, FT(3696, 0.6, 0.3, z=[(104.10, 2.4, 0.5, 0.545), (105.95, 2.7, 0.5, 0.545)],
                          ov=dict(kind='sprite', dir='B5O_CATFACE', at=(0.5, 0.508), anchor=(0.5, 0.5), h=310, t0=104.2))),
    ],
    6: [
        (105.95, 108.05, FT(3668, 0.5, 0.7, z=[(105.95, 1.3, 0.5, 0.5), (106.6, 1.05, 0.5, 0.5), (108.05, 1.0, 0.5, 0.5)], flash=True)),
        (108.05, 109.45, FT(3673, 0.0, 0.8, z=[(108.05, 1.0, 0.5, 0.55), (109.45, 1.12, 0.5, 0.55)], whip=True)),
        (109.45, 111.15, FT(3734, 0.0, 0.6, z=[(109.45, 1.1, 0.5, 0.45), (111.15, 1.25, 0.55, 0.42)])),
        (111.15, 113.65, FT(3690, 0.3, 0.6, z=[(111.15, 1.0, 0.5, 0.55), (111.75, 1.05, 0.45, 0.6), (111.91, 2.4, 0.42, 0.67, 'snap'), (113.65, 2.5, 0.42, 0.67)], whip=True)),
        (113.65, 117.95, FT(3673, 1.0, 0.5, z=[(113.65, 1.05, 0.5, 0.6), (117.95, 1.15, 0.5, 0.62)],
                            ov=dict(kind='screen', dir='B6O_TAG', xy=(360, -300), w=900, t0=113.65))),
        (117.95, 120.00, R3('fr5', 'B6S07')),
        (120.00, 122.50, R3('fr5', 'B6S08')),
        (122.50, 124.55, R3('fr5', 'B6S09')),
        (124.55, 125.85, FT(3668, 2.0, 0.7, z=[(124.55, 1.05, 0.55, 0.52), (125.85, 1.12, 0.55, 0.52)], whip=True,
                            ov=dict(kind='abang', dir='B4O_POINT', at=(0.2, 0.74), h=300, t0=124.6))),
        (125.85, 129.90, FT(3668, 1.2, 0.6, z=[(125.85, 1.12, 0.5, 0.5), (129.90, 1.3, 0.5, 0.48)],
                            ov=dict(kind='screen', dir='B6O_BTN', xy=(360, 300), w=560, t0=125.88))),
    ],
}

# ------------------------------------------------------------------ kapsyen
L = json.load(open(os.path.join(HERE, '..', 'vo_timing.json')))['lines']
words = []
for ln in L:
    for w in ln['words']:
        if words and w['w'][:1] in '.-,' and len(w['w']) > 1: words[-1] = (words[-1][0], words[-1][1] + w['w'])
        else: words.append((max(0.0, w['t']), w['w']))
GAPS = [(L[i]['end'] + 0.15, L[i + 1]['words'][0]['t'] - 0.02) for i in range(len(L) - 1)]


def word_at(t):
    cur = None
    for t0, w in words:
        if t >= t0: cur = w
    if any(a < t < b for a, b in GAPS): return None
    return cur


def caption(img, txt):
    sh = Image.new('L', img.size, 0); ds = ImageDraw.Draw(sh)
    ds.text((W / 2 + 2 * S, CAP_Y + 4 * S), txt, font=FONT, fill=200, anchor='mm', stroke_width=round(6 * S), stroke_fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(6 * S))
    img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * 0.75)))
    ImageDraw.Draw(img).text((W / 2, CAP_Y), txt, font=FONT, fill=(255, 255, 255), anchor='mm', stroke_width=round(2 * S), stroke_fill=(20, 20, 20))
    return img


def hblur(a, r):
    k = int(r)
    if k < 2: return a
    c = np.cumsum(np.pad(a.astype(np.float32), ((0, 0), (k, k), (0, 0)), mode='edge'), axis=1)
    return ((c[:, 2 * k:] - c[:, :-2 * k]) / (2 * k)).astype(np.uint8)[:, :a.shape[1]]


yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).clip(0.55, 1)[..., None].astype(np.float32)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def zoom_at(z, t):
    if t <= z[0][0]: return z[0][1:4]
    for k0, k1 in zip(z, z[1:]):
        if k0[0] <= t <= k1[0]:
            if len(k1) > 4 and k1[4] == 'snap' and t < k1[0] - 0.16: return k0[1:4]
            a = (t - k0[0]) / (k1[0] - k0[0]) if len(k1) <= 4 else min(1, (t - (k1[0] - 0.16)) / 0.16)
            a = ease(a); return tuple(k0[i] + (k1[i] - k0[i]) * a for i in (1, 2, 3))
    return z[-1][1:4]


# ------------------------------------------------------------------ footage
_cache = {}


def src_frame(seg, tl):
    c = seg['clip']
    if c == '3697hi':
        if c not in _cache: _cache[c] = Image.open(os.path.join(B, 'foot', '3697hi.jpg')).convert('RGB')
        return _cache[c], 0
    d = os.path.join(B, 'foot1080', str(c)); n = len(os.listdir(d))
    i = int(np.clip(int((seg['st'] + tl * seg['sp']) * FOOTFPS[c]) + 1, 1, n))
    return Image.open(os.path.join(d, f'{i:04d}.jpg')).convert('RGB'), i


def window(im, s, cx, cy):
    iw, ih = im.size; ww, wh = iw / s, ih / s
    x0 = min(max(cx * iw - ww / 2, 0), iw - ww); y0 = min(max(cy * ih - wh / 2, 0), ih - wh)
    return x0, y0, ww, wh


def track(seg, a, b):
    """Anjakan kumulatif (px sumber) setiap frame output, dari phase-correlation frame footage."""
    shifts, prev, acc = [], None, np.zeros(2)
    n = round(b * FPS) - round(a * FPS)
    for k in range(n):
        im, _ = src_frame(seg, k / FPS)
        g = np.asarray(im.convert('L').resize((im.width // 4, im.height // 4)), np.float32)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g); acc = acc + np.array([dx, dy]) * 4
        prev = g; shifts.append(acc.copy())
    return shifts


def grade_foot(im):
    im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(1.12)
    return im


# ------------------------------------------------------------------ overlay
def sprite_abang(k, name='B3O_ABANG'):
    d = os.path.join(B, 'r3d', 'ov_hd' if HD else 'ov', name); fs = sorted(os.listdir(d))
    im = Image.open(os.path.join(d, fs[min(k, len(fs) - 1)])).convert('RGBA')
    return im, (175 / 360 * im.width, 518 / 640 * im.height), 350 / 640 * im.height   # titik kaki, tinggi watak (px png)


PEG_Y = 536


def sprite_shirt(k, i):
    d = os.path.join(B, 'r3d', 'ov', 'B3O_SHIRTS'); fs = sorted(os.listdir(d))
    im = Image.open(os.path.join(d, fs[min(k, len(fs) - 1)])).convert('RGBA')
    cx = 360 + (i - 1) * 238
    return im.crop((cx - 115, 530, cx + 115, 780)), (115, PEG_Y - 530)


def draw_tick(img, x, y, k):
    if k <= 0: return
    s = (1.25 * k if k < 0.6 else 1.25 - 0.25 * min(1, (k - 0.6) / 0.4)) * S
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x - 70 * s, y), (x - 20 * s, y + 50 * s), (x + 80 * s, y - 60 * s)]
    d.line(pts, fill=(0, 0, 0, 120), width=int(44 * s), joint='curve')
    lay = lay.filter(ImageFilter.GaussianBlur(8)); d = ImageDraw.Draw(lay)
    d.line(pts, fill=(255, 255, 255, 255), width=int(40 * s), joint='curve')
    d.line(pts, fill=(40, 200, 90, 255), width=int(26 * s), joint='curve')
    img.paste(lay, (0, 0), lay)


def draw_ripple(img, x, y, dt):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(3):
        u = dt - j * 0.12
        if 0 <= u < 0.6:
            r = (20 + 260 * u) * S; a = int(255 * (1 - u / 0.6))
            d.ellipse((x - r, y - r, x + r, y + r), outline=(220, 240, 255, a), width=round(6 * S))
    if 0 <= dt < 0.25:
        d.ellipse((x - 26 * S, y - 26 * S, x + 26 * S, y + 26 * S), fill=(255, 255, 255, int(220 * (1 - dt / 0.25))))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2)); img.paste(lay, (0, 0), lay)


def overlay(img, seg, ov, t, k, win, shift, im_src):
    x0, y0, ww, wh = win; sc = W / ww
    def to_out(nx, ny):
        return ((nx * im_src.width + shift[0] - x0) * sc, (ny * im_src.height + shift[1] - y0) * sc)
    if ov['kind'] == 'abang':
        f = max(0, int((t - ov['t0']) * FPS)); sp, foot, hpx = sprite_abang(f, ov.get('dir', 'B3O_ABANG'))
        s = ov['h'] * S / hpx * (sc / (W / im_src.width))
        sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.LANCZOS)
        fx, fy = to_out(*ov['at'])
        img.paste(sp, (int(fx - foot[0] * s), int(fy - foot[1] * s)), sp)
    elif ov['kind'] == 'sprite':     # PNG lutsinar umum, berlabuh pada titik 'anchor' (pecahan png)
        if t >= ov['t0']:
            d = os.path.join(B, 'r3d', 'ov', ov['dir']); fs = sorted(os.listdir(d))
            sp = Image.open(os.path.join(d, fs[min(int((t - ov['t0']) * FPS), len(fs) - 1)])).convert('RGBA')
            s = ov['h'] * S / sp.height * (sc / (W / im_src.width))
            sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.LANCZOS)
            fx, fy = to_out(*ov['at'])
            img.paste(sp, (int(fx - ov['anchor'][0] * sp.width), int(fy - ov['anchor'][1] * sp.height)), sp)
    elif ov['kind'] == 'shirts':
        if t > ov['t0'] - 0.1:
            pts = [to_out(*p) for p in ov['pts']]
            a, b = pts[0], pts[-1]; ext = 0.35
            p0 = (a[0] - (b[0] - a[0]) * ext, a[1] - (b[1] - a[1]) * ext); p1 = (b[0] + (b[0] - a[0]) * ext, b[1] + (b[1] - a[1]) * ext)
            ImageDraw.Draw(img).line([p0] + pts + [p1], fill=(235, 235, 230), width=round(3 * S))
        for i, (p, s0) in enumerate(zip(ov['pts'], ov['sc'])):
            td = t - (ov['t0'] + i * 0.18)
            if td < 0: continue
            drop = ((1 - ease(min(1, td / 0.22))) * -420 + (14 * np.sin(td * 25) * np.exp(-td * 6) if td > 0.22 else 0)) * S
            f = int((t - ov['t0']) * FPS); sp, (ax, ay) = sprite_shirt(f, i)
            s = s0 * 0.9 * S * (sc / (W / im_src.width))
            sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.LANCZOS)
            px, py = to_out(*p)
            img.paste(sp, (int(px - ax * s), int(py - ay * s + drop)), sp)
    elif ov['kind'] == 'screen':     # PNG tetap pada skrin (tidak dijejak); xy = titik atas-tengah
        if t >= ov['t0']:
            d = os.path.join(B, 'r3d', 'ov', ov['dir']); fs = sorted(os.listdir(d))
            sp = Image.open(os.path.join(d, fs[min(int((t - ov['t0']) * FPS), len(fs) - 1)])).convert('RGBA')
            ww_ = round(ov['w'] * S); sp = sp.resize((ww_, int(sp.height * ww_ / sp.width)), Image.LANCZOS)
            img.paste(sp, (int(ov['xy'][0] * S - sp.width / 2), int(ov['xy'][1] * S)), sp)
    elif ov['kind'] == 'tick':
        x, y = to_out(*ov['at']); draw_tick(img, x, y, min(1, max(0, (t - ov['t0']) / 0.25)))
    elif ov['kind'] == 'ripple':
        x, y = to_out(*ov['at']); draw_ripple(img, x, y, t - ov['t0'])
        if t > ov['t0'] - 0.35:   # hujung jari 3D (kartun) masuk dari kanan bawah
            u = ease(min(1, (t - (ov['t0'] - 0.35)) / 0.35)) - 0.6 * ease(max(0, (t - ov['t0'] - 0.25) / 0.4))
            fx, fy = x + (1 - u) * 420 * S, y + (1 - u) * 520 * S
            d = ImageDraw.Draw(img)
            d.line((fx + 10 * S, fy + 10 * S, fx + 260 * S, fy + 420 * S), fill=(12, 12, 14), width=round(34 * S))
            d.ellipse((fx - 30 * S, fy - 30 * S, fx + 30 * S, fy + 30 * S), fill=(12, 12, 14))
            d.ellipse((fx - 16 * S, fy - 22 * S, fx - 4 * S, fy - 10 * S), fill=(90, 90, 96))


# ------------------------------------------------------------------ pasca-filem (versi realistik)
_rng = np.random.default_rng(7)


def film_post(arr, real):
    a = arr.astype(np.float32)
    if real:
        # bloom: kawasan terang dikaburkan & ditambah lembut
        hi = np.clip(a - 185, 0, None)
        bl = cv2.GaussianBlur(hi, (0, 0), 9 * S) * 0.55 + cv2.GaussianBlur(hi, (0, 0), 28 * S) * 0.45
        a = a + bl * 0.9
        # aberasi kromatik kecil di tepi (R besar sedikit, B kecil sedikit)
        h, w = a.shape[:2]; c = 1.0015
        for ch, sc in ((0, c), (2, 1 / c)):
            M = np.float32([[sc, 0, w / 2 * (1 - sc)], [0, sc, h / 2 * (1 - sc)]])
            a[..., ch] = cv2.warpAffine(a[..., ch], M, (w, h), borderMode=cv2.BORDER_REFLECT)
        # halasi hangat nipis
        a[..., 0] += bl[..., 0] * 0.15
    # butiran filem (luma), berubah tiap bingkai
    g = _rng.normal(0, 1, a.shape[:2]).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6 * S) * (5.0 if real else 3.0)
    return np.clip(a + g[..., None], 0, 255)


TFONT = ImageFont.truetype(os.path.join(B, 'fonts', 'montserrat-latin-900-normal.ttf'), round(78 * S))


def title(img, t):
    """'KENAPA BELI YANG KOSONG?' dalam saat pertama: muncul pantas (skala), bayang lembut."""
    k = ease(min(1, t / 0.18)); sc = 1.1 - 0.1 * k
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(TFONT.path, round(68 * S * sc))
    for i, (txt, col) in enumerate((('KENAPA BELI', (255, 255, 255)), ('YANG KOSONG?', (235, 30, 30)))):
        y = H * 0.2 + i * 82 * S * sc
        d.text((W / 2, y), txt, font=f, fill=col + (int(255 * k),), anchor='mm', stroke_width=round(3 * S), stroke_fill=(15, 15, 15, int(255 * k)))
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.6))
    img.paste((0, 0, 0), (0, 0), sh); img.paste(lay, (0, 0), lay)
    return img


# ------------------------------------------------------------------ utama
def main():
    part, out = int(sys.argv[1]), sys.argv[2]
    segs = PARTS[part]; T0, T1 = segs[0][0], segs[-1][1]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    g = round(T0 * FPS)
    for si, (a, b, seg) in enumerate(segs):
        n = round(b * FPS) - round(a * FPS)
        nxt = segs[si + 1][2] if si + 1 < len(segs) else {}
        shifts = track(seg, a, b) if seg['kind'] == 'foot' and seg.get('ov') else None
        for k in range(n):
            t = (g + k) / FPS
            if seg['kind'] == '3d':
                fs = sorted(os.listdir(seg['dir']))
                im = Image.open(os.path.join(seg['dir'], fs[min(len(fs) - 1, k + seg['skip'])])).convert('RGB').resize((W, H), Image.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(1.2 * S, 40 if seg.get('real') else 70, 2))
            else:
                src, _ = src_frame(seg, k / FPS)
                s, cx, cy = zoom_at(seg['z'], t) if seg['z'] else (1.0 + 0.1 * k / n, 0.5, 0.5)
                sh = shifts[k] if shifts else (0, 0)
                win = window(src, s, cx, cy)
                x0, y0, ww, wh = win
                im = grade_foot(src.crop((int(x0), int(y0), int(x0 + ww), int(y0 + wh))).resize((W, H), Image.BICUBIC))
                if seg.get('ov'): overlay(im, seg, seg['ov'], t, k, win, sh, src)
            arr = np.asarray(im)
            r = 0
            if seg.get('whip') and k < 3: r = [70, 40, 15][k]
            if nxt.get('whip') and k >= n - 2: r = [30, 70][k - (n - 2)]
            r = r * S
            if r: arr = np.roll(hblur(arr, r), int(r * 0.6) * (1 if k < 3 else -1), axis=1)
            if seg.get('shake') and k < 9:
                arr = np.roll(arr, int(16 * S * (1 - k / 9) * np.sin(k * 3.1)), axis=0)
            for ts in seg.get('shakes', []):
                dt = t - (ts + 6 / FPS)
                if 0 <= dt < 0.35: arr = np.roll(arr, int(14 * S * (1 - dt / 0.35) * np.sin(dt * 90)), axis=0)
            arr = (arr.astype(np.float32) * VIG)
            for ts in seg.get('storm', []):     # gelap + kilat petir
                arr = arr * 0.55
                u = t - ts
                if 0 <= u < 0.25: arr = arr + (255 - arr) * (0.9 if u < 0.05 or 0.1 < u < 0.14 else 0.3)
                if 0 <= u < 0.35: arr = np.roll(arr, int(14 * S * np.sin(u * 90)), axis=0)
                break
            if seg.get('storm'):
                for ts in seg['storm'][1:]:
                    u = t - ts
                    if 0 <= u < 0.25: arr = arr + (255 - arr) * (0.9 if u < 0.05 or 0.1 < u < 0.14 else 0.3)
                    if 0 <= u < 0.35: arr = np.roll(arr, int(14 * S * np.sin(u * 90)), axis=0)
            if seg.get('dark') is not None and t >= seg['dark']:
                dt = t - seg['dark']; arr = arr * (0.35 if dt > 0.25 else (0.5 if int(dt * 24) % 2 == 0 else 0.9))
            if seg.get('flash') and k < 6: arr = arr + (255 - arr) * (1 - k / 6) * 0.85
            if seg.get('grain'): arr = film_post(arr, seg.get('real', False))
            im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
            if seg.get('title'): im = title(im, t)
            w = word_at(t)
            if w: im = caption(im, w)
            ff.stdin.write(im.tobytes())
        g += n
    ff.stdin.close(); ff.wait(); print('OK', out, g - round(T0 * FPS), 'frames')


if __name__ == '__main__':
    main()
