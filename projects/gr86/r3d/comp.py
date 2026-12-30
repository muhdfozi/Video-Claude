"""Gabung frame syot 3D -> preview 720x1280: kapsyen satu-perkataan, whip blur pada potongan terpilih, gred akhir, audio.
  python3 comp.py <frames_dir> <out.mp4> [audio_src.mp4]"""
import sys, os, json, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import types; sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.modules.setdefault('g3d', types.SimpleNamespace(FPS=24)); sys.modules.setdefault('toy3d', types.ModuleType('toy3d'))
import importlib
PM = importlib.import_module(os.environ.get('PART', 'shots'))
SHOTS, FPS = PM.SHOTS, PM.FPS

FR, OUT = sys.argv[1], sys.argv[2]
AUD = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 720, 1280
FONT = ImageFont.truetype('/home/user/Video-Claude/projects/gr86/build/fonts/montserrat-latin-800-normal.ttf', 54)
CAP_Y = round(1420 / 1920 * H)
WHIP_IN = getattr(PM, 'WHIP_IN', {'S03', 'S05', 'S09', 'S13'})          # potongan dengan whip-pan blur
SHAKE = getattr(PM, 'SHAKE', {'S09': [13.4, 13.95, 14.4]})              # gegar kamera (s global)
DARK = getattr(PM, 'DARK', {'S14': 23.0})                                # lampu padam (s global)
T0, END = SHOTS[0][1], SHOTS[-1][2]

L = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'vo_timing.json')))['lines']
words = [(max(0.0, w['t']), w['w']) for ln in L for w in ln['words']]
_m = []
for t_, w_ in words:   # gabung '2' + '.4' -> '2.4', 'pandai' + '-pandai' -> 'pandai-pandai'
    if _m and w_[:1] in '.-' and len(w_) > 1: _m[-1] = (_m[-1][0], _m[-1][1] + w_)
    else: _m.append((t_, w_))
words = _m
GAPS = [(L[i]['end'] + 0.15, L[i + 1]['words'][0]['t'] - 0.02) for i in range(len(L) - 1)]


def word_at(t):
    cur = None
    for i, (t0, w) in enumerate(words):
        if t >= t0: cur = (w, t0)
    if cur is None: return None
    # padam selepas akhir baris (jeda antara baris)
    if any(a < t < b for a, b in GAPS): return None
    return cur[0]


def caption(img, txt):
    d = ImageDraw.Draw(img)
    sh = Image.new('L', img.size, 0); ds = ImageDraw.Draw(sh)
    ds.text((W / 2 + 2, CAP_Y + 4), txt, font=FONT, fill=200, anchor='mm', stroke_width=6, stroke_fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * 0.75)))
    d.text((W / 2, CAP_Y), txt, font=FONT, fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 20, 20))
    return img


def hblur(a, r):
    if r < 2: return a
    k = int(r); c = np.cumsum(np.pad(a.astype(np.float32), ((0, 0), (k, k), (0, 0)), mode='edge'), axis=1)
    return ((c[:, 2 * k:] - c[:, :-2 * k]) / (2 * k)).astype(np.uint8)[:, :a.shape[1]]


yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).clip(0.55, 1)[..., None].astype(np.float32)

frames = []   # (path, shot, local_index, n)
for sid, a, b in SHOTS:
    fs = sorted(glob.glob(f'{FR}/{sid}/*.jpg')); n = round(b * FPS) - round(a * FPS)
    assert len(fs) >= n, (sid, len(fs), n)
    frames += [(fs[i], sid, i, n) for i in range(n)]

ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
                      + (['-ss', str(T0), '-t', str(END - T0), '-i', AUD, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k', '-af', f'afade=t=out:st={END-T0-0.4}:d=0.4'] if AUD else [])
                      + ['-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-shortest', OUT], stdin=subprocess.PIPE)
nxt = {SHOTS[i][0]: SHOTS[i + 1][0] for i in range(len(SHOTS) - 1)}
for gi, (p, sid, li, n) in enumerate(frames):
    t = T0 + gi / FPS
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    a = np.asarray(im)
    # whip: 2 frame akhir syot sebelum + 2 frame awal syot WHIP_IN
    r = 0
    if sid in WHIP_IN and li < 3: r = [70, 40, 15][li]
    if nxt.get(sid) in WHIP_IN and li >= n - 2: r = [30, 70][li - (n - 2)]
    if r:
        a = hblur(a, r); a = np.roll(a, int(r * 0.6) * (1 if li < 3 else -1), axis=1)
    # gegar
    for ts in SHAKE.get(sid, []):
        dt = t - (ts + 6 / FPS)
        if 0 <= dt < 0.35:
            amp = 14 * (1 - dt / 0.35); a = np.roll(a, int(amp * np.sin(dt * 90)), axis=0)
    k = 1.0
    if sid in DARK and t >= DARK[sid]:   # lampu padam (kelip dua kali lalu gelap)
        dt = t - DARK[sid]; k = 0.35 if dt > 0.25 else (0.5 if int(dt * 24) % 2 == 0 else 0.9)
    a = (a.astype(np.float32) * VIG * k).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    w = word_at(t)
    if w: im = caption(im, w)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
print('OK', OUT, len(frames), 'frames')
