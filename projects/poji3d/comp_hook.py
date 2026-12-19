"""Composite the transparent 3D title render into the hook footage: track (background homography), occlude with
the BiRefNet car mask (the car stays in front), slight darkening of the sky band behind the title, contact glow.
usage: python3 comp_hook.py FRAMES_DIR RENDER_DIR H.json MASK_GLOB_PREFIX OUT_DIR"""
import sys, os, glob, json
import cv2, numpy as np
frames, rend, hpath, mpref, out = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
Hs = [np.array(h) for h in json.load(open(hpath))]
fs = sorted(glob.glob(os.path.join(frames, "*.png")))
for i, fp in enumerate(fs):
    bg = cv2.imread(fp).astype(np.float32) / 255
    h, w = bg.shape[:2]
    rp = os.path.join(rend, f"f_{i + 1:04d}.png")
    rgba = cv2.imread(rp, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    rgba = cv2.warpPerspective(rgba, Hs[i], (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    a = rgba[..., 3:4]
    # darken behind the title a little (like the 2D poji padu hook) so the gold reads on a bright sky
    band = cv2.GaussianBlur(a[..., 0], (0, 0), 25)[..., None]
    bgd = bg * (1 - 0.35 * np.clip(band * 1.6, 0, 1))
    comp = bgd * (1 - a) + rgba[..., :3] * a
    m = cv2.imread(f"{mpref}{int(round(i / 30 * 60)):06d}.png", 0)
    m = cv2.resize(m, (w, h)).astype(np.float32)[..., None] / 255
    comp = comp * (1 - m) + bg * m                 # the car is in front of the title
    cv2.imwrite(os.path.join(out, f"{i + 1:04d}.png"), np.clip(comp * 255, 0, 255).astype(np.uint8))
print("composited", len(fs))
