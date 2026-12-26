"""cutout.py out_dir clip:t:name ...  -> name_rgba.png (car cutout, cropped) + name_depth.png (16-bit, 0=far 65535=near)."""
import sys, os, subprocess, numpy as np, cv2, torch
from PIL import Image
from rembg import new_session, remove
from transformers import pipeline
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
seg = new_session("birefnet-general")
dep = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
for a in sys.argv[2:]:
    p, t, name = a.split(":")
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-ss", t, "-i", p, "-frames:v", "1", "-vf",
                          "colorspace=all=bt709:iall=bt2020:itrc=bt709:fast=0:format=yuv420p,scale=1080:1920:in_color_matrix=bt709",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    rgb = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).copy()
    im = Image.fromarray(rgb)
    m = np.array(remove(im, session=seg, only_mask=True)).astype(np.float32) / 255
    # keep the largest blob (the car)
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((9, 9)))
    m *= keep
    d = np.array(dep(im)["depth"].resize((1080, 1920), Image.BICUBIC)).astype(np.float32)
    ys, xs = np.where(m > 0.5); x0, x1, y0, y1 = xs.min() - 8, xs.max() + 8, ys.min() - 8, ys.max() + 8
    x0, y0 = max(x0, 0), max(y0, 0)
    dm = d[m > 0.5]; lo, hi = np.percentile(dm, 2), np.percentile(dm, 98)
    dn = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    # extend depth outward past the mask edge so displaced edges do not tear
    inv = (m < 0.5).astype(np.uint8)
    dn = cv2.inpaint((dn * 65535).astype(np.uint16), inv, 5, cv2.INPAINT_TELEA) if False else dn
    rgba = np.dstack([rgb, (m * 255).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(rgba).save(f"{out}/{name}_rgba.png")
    cv2.imwrite(f"{out}/{name}_depth.png", (dn[y0:y1, x0:x1] * 65535).astype(np.uint16))
    print(name, rgba.shape, flush=True)
