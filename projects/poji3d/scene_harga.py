"""Scene: HARGA BODY — gold odometer drums roll to RM296,000 on the glossy showroom floor, slow camera dolly.
usage: python scene_harga.py OUTDIR [still_frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib3d import *

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]
still = int(sys.argv[-1]) if len(sys.argv) > 2 and sys.argv[-1].isdigit() else None
FPS, DUR = 30, 4.6
N = int(FPS * DUR)

sc = reset(samples=16)
world()
floor()
studio(key=320, rim=180)
g = gold(rough=0.22)
drums, W, R = drum_number("296,000", z=1.0, digit_size=0.62, mat=g)
cam, tgt = camera((0.6, -7.6, 1.6), look_at=(0, 0, 1.0), lens=36, fstop=2.8)
key(cam, 1, location=(1.3, -8.4, 1.95)); key(cam, N, location=(-0.4, -7.3, 1.4)); ease_all(cam)
roll_drums(drums, 1, int(FPS * 2.2), spins=2, stagger=3)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
