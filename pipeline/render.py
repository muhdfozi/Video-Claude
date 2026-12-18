"""Render car-tag overlay onto raw footage.
usage: render.py out.mp4 [--preview] [--stills t1,t2,...] [--start s --end e]
"""
import json, sys, subprocess, argparse
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tag import make_tag, COLORS
from cars import CARS

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--preview", action="store_true")
ap.add_argument("--stills", default=""); ap.add_argument("--start", type=float, default=0)
ap.add_argument("--end", type=float, default=99)
A = ap.parse_args()

W, H, FPS = 1080, 1920, 60
CUT = 2849                       # first frame of 2nd traffic shot
SCENE_A0 = int(18.05 * FPS)      # first frame of 1st traffic shot
TAG_SCALE = 0.92
LEAD_IN = 14                     # frames after track start before tag pops
T_IN, T_OUT = 16, 12             # anim lengths (frames)

tr = json.load(open("tracks_by_id.json"))

# ---------- trajectories ----------
tags = []
for k, info in CARS.items():
    v = sorted(tr[k]); f = np.array([d[0] for d in v]); b = np.array([d[3:] for d in v], float)
    f0, f1 = int(f[0]), int(f[-1])
    wmax = (b[:, 2] - b[:, 0]).max(); ipk = int(np.argmax(b[:, 2] - b[:, 0]))
    for j in range(ipk, len(f)):
        if b[j, 0] < 3 and (b[j, 2] - b[j, 0]) < 0.75 * wmax:
            f1 = int(f[j]); break
    fr = np.arange(f0, f1 + 1)
    bx = np.stack([np.interp(fr, f, b[:, j]) for j in range(4)], 1)
    x1, y1, x2, y2 = bx.T
    w = x2 - x1; h = y2 - y1
    cx = (x1 + x2) / 2
    # when box is clipped at left edge, keep anchor on the visible body
    dot_x = gaussian_filter1d(np.where(x1 < 3, x2 - np.minimum(w, h * 1.1) * 0.55, cx), 3)
    dot_y = gaussian_filter1d(y1 + 0.42 * h, 3)
    img = make_tag(*info[:4], info[4], scale=TAG_SCALE)
    tw_, th_ = img.size
    tx = gaussian_filter1d(np.clip(dot_x - tw_ * 0.42, 16, W - tw_ - 16), 6)
    tags.append(dict(k=k, info=info, f0=f0 + LEAD_IN, f1=f1, fr0=f0, dot_x=dot_x, dot_y=dot_y,
                     tx=tx, img=img, arr=np.asarray(img).astype(np.float32) / 255.0,
                     col=COLORS[info[4]], tw=tw_, th=th_, scene="A" if f0 < CUT else "B"))

PAL = ["lime", "cyan", "yellow", "salmon"]
for t in sorted(tags, key=lambda t: t["f0"]):
    used = [o["cname"] for o in tags if "cname" in o and o["f0"] - 20 < t["f1"] and t["f0"] < o["f1"] + 20]
    t["cname"] = min(PAL, key=lambda c: (used.count(c), (PAL.index(c) - len(used)) % 4))
    t["col"] = COLORS[t["cname"]]
    t["img"] = make_tag(*t["info"][:4], t["cname"], scale=TAG_SCALE)
    t["arr"] = np.asarray(t["img"]).astype(np.float32) / 255.0

SLOTS = {"A": [760, 575, 1480], "B": [700, 520, 1470]}
assigned = []
for t in sorted(tags, key=lambda t: t["f0"]):
    best = None
    for si, sy in enumerate(SLOTS[t["scene"]]):
        cost = si * 0.5
        for o in assigned:
            if o["y"] != sy: continue
            a0, a1 = max(t["f0"], o["f0"]) - 10, min(t["f1"], o["f1"]) + 10
            for fi in range(a0, a1 + 1, 3):
                if not (t["fr0"] <= fi <= t["f1"] + 1 and o["fr0"] <= fi <= o["f1"] + 1): continue
                ax = t["tx"][min(max(fi - t["fr0"], 0), len(t["tx"]) - 1)]
                bx_ = o["tx"][min(max(fi - o["fr0"], 0), len(o["tx"]) - 1)]
                if ax < bx_ + o["tw"] + 12 and bx_ < ax + t["tw"] + 12: cost += 1
        if best is None or cost < best[0]: best = (cost, sy)
    t["y"] = best[1]; assigned.append(t)
    print(f'{t["k"]:6s} {t["f0"]/60:6.2f}-{t["f1"]/60:6.2f}s slot y={t["y"]} conflicts={best[0]:.1f}', file=sys.stderr)

GAP = 14
for fi in range(0, 3600):
    for sy in set(t["y"] for t in tags):
        act = [t for t in tags if t["y"] == sy and t["f0"] - 4 <= fi <= t["f1"] + T_OUT]
        if len(act) < 2: continue
        act.sort(key=lambda t: t["tx"][min(fi - t["fr0"], len(t["tx"]) - 1)])
        xs = [float(t["tx"][min(fi - t["fr0"], len(t["tx"]) - 1)]) for t in act]
        for _ in range(4):
            for j in range(1, len(act)):
                ov = xs[j - 1] + act[j - 1]["tw"] + GAP - xs[j]
                if ov > 0: xs[j - 1] -= ov / 2; xs[j] += ov / 2
            # keep inside frame
            sh_ = max(0, 8 - xs[0]); xs = [x + sh_ for x in xs]
            sh_ = min(0, W - 8 - (xs[-1] + act[-1]["tw"])); xs = [x + sh_ for x in xs]
        for t, x in zip(act, xs):
            t.setdefault("adj", {})[fi] = x
for t in tags:
    tx = t["tx"].copy()
    for fi, x in t.get("adj", {}).items():
        i = fi - t["fr0"]
        if 0 <= i < len(tx): tx[i] = x
    t["tx"] = gaussian_filter1d(tx, 5)

# ---------- caption ----------
CAP = ["Aku suruh AI teka model, tahun", "& harga pasaran setiap kereta lalu."]
def make_caption():
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 50 * 2)
    im = Image.new("RGBA", (W * 2, 340 * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, line in enumerate(CAP):
        d.text((56 * 2, (120 + i * 70) * 2), line, font=f, fill=(255, 255, 255, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda a: a * 0.7))
    out = Image.alpha_composite(sh, im).resize((W, 340), Image.LANCZOS)
    grad = np.zeros((420, W, 4), np.float32); grad[..., 3] = np.linspace(0.55, 0, 420)[:, None]
    return np.asarray(out).astype(np.float32) / 255.0, grad
CAP_ARR, GRAD = make_caption()
SHOW_CAPTION = False

# ---------- drawing helpers ----------
def blend(frame, arr, x, y, op):
    h, w = arr.shape[:2]; x = int(round(x)); y = int(round(y))
    X0, Y0 = max(x, 0), max(y, 0); X1, Y1 = min(x + w, W), min(y + h, H)
    if X1 <= X0 or Y1 <= Y0: return
    s = arr[Y0 - y:Y1 - y, X0 - x:X1 - x]; a = s[..., 3:4] * op
    roi = frame[Y0:Y1, X0:X1]
    roi[:] = roi * (1 - a) + s[..., :3] * 255 * a

def draw_mask(frame, pts_fn, color, op):
    """pts_fn draws onto a 4x supersampled-free mask with AA; then tint."""
    m = np.zeros((H, W), np.uint8); pts_fn(m)
    ys, xs = np.nonzero(m)
    if not len(ys): return
    y0, y1_, x0, x1_ = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a = m[y0:y1_, x0:x1_, None].astype(np.float32) / 255 * op
    roi = frame[y0:y1_, x0:x1_]
    roi[:] = roi * (1 - a) + np.array(color, np.float32) * a

def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

def draw_tag(frame, t, fi):
    if fi < t["f0"] or fi > t["f1"] + T_OUT: return
    i = min(fi, t["f1"]) - t["fr0"]
    pin = ease((fi - t["f0"]) / T_IN)
    pout = 1 - ease((fi - t["f1"]) / T_OUT) if fi > t["f1"] else 1
    op = pin * pout
    dx, dy = float(t["dot_x"][i]), float(t["dot_y"][i])
    tx, ty = float(t["tx"][i]), t["y"] + (1 - pin) * 14
    below = ty > dy
    lx = float(np.clip(dx, tx + 26, tx + t["tw"] - 30))
    ly = ty if below else ty + t["th"]
    ey = dy + (40 if below else -40)
    if abs(ey - ly) < 10: ey = ly
    # line grows from dot to tag
    g = ease((fi - t["f0"]) / (T_IN * 1.3))
    P = [(dx, dy), (lx, ey), (lx, ly)]
    seg1 = np.hypot(lx - dx, ey - dy); seg2 = abs(ly - ey); L = (seg1 + seg2) * g
    pts = [P[0]]
    if L <= seg1:
        r = L / max(seg1, 1e-3); pts.append((dx + (lx - dx) * r, dy + (ey - dy) * r))
    else:
        r = (L - seg1) / max(seg2, 1e-3); pts += [P[1], (lx, ey + (ly - ey) * r)]
    c = t["col"]
    S = 4  # sub-pixel shift bits
    ip = lambda p: (int(round(p[0] * 16)), int(round(p[1] * 16)))
    def lines(m):
        for a_, b_ in zip(pts[:-1], pts[1:]):
            cv2.line(m, ip(a_), ip(b_), 255, 3, cv2.LINE_AA, S)
    draw_mask(frame, lines, c, op * 0.95)
    # dot: colored ring, dark gap, colored core
    draw_mask(frame, lambda m: cv2.circle(m, ip((dx, dy)), 14 * 16, 255, 3, cv2.LINE_AA, S), c, op)
    draw_mask(frame, lambda m: cv2.circle(m, ip((dx, dy)), 10 * 16, 255, -1, cv2.LINE_AA, S), (15, 16, 20), op * 0.85)
    draw_mask(frame, lambda m: cv2.circle(m, ip((dx, dy)), 6 * 16, 255, -1, cv2.LINE_AA, S), c, op)
    blend(frame, t["arr"], tx, ty, op)

def compose(frame, fi):
    frame = frame.astype(np.float32)
    if SHOW_CAPTION and fi >= SCENE_A0:
        k = min(1.0, (fi - SCENE_A0) / 12)
        blend(frame, GRAD, 0, 0, k); blend(frame, CAP_ARR, 0, 0, k)
    for t in tags:
        draw_tag(frame, t, fi)
    return np.clip(frame, 0, 255).astype(np.uint8)

# ---------- I/O ----------
SRC = "raw.mov"
if A.stills:
    for ts in A.stills.split(","):
        fi = int(float(ts) * FPS)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{fi/FPS:.4f}", "-i", SRC, "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        Image.fromarray(compose(fr, fi)).save(f"{A.out}_{ts}.jpg", quality=92)
    sys.exit()

step = 2 if A.preview else 1
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(A.start), "-to", str(A.end), "-i", SRC,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
venc = (["-vf", "scale=540:960:flags=lanczos", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24"]
        if A.preview else
        ["-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-tune", "film"])
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS // step), "-i", "-", "-ss", str(A.start), "-to", str(A.end), "-i", SRC,
                        "-map", "0:v", "-map", "1:a", *venc, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", A.out], stdin=subprocess.PIPE)
fi = int(round(A.start * FPS)) - 1; n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fi += 1
    if (fi - int(round(A.start * FPS))) % step: continue
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    enc.stdin.write(compose(fr, fi).tobytes()); n += 1
    if n % 300 == 0: print("frames", n, file=sys.stderr, flush=True)
enc.stdin.close(); enc.wait(); dec.wait()
print("done", n, file=sys.stderr)
