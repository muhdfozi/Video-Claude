"""Scene: KIRA LOAN — a 3D ring of 9 gold segments (one per year) rises and lights up one by one while the camera
orbits; centre '9 TAHUN'; then drums roll to RM3,308 a month. usage: python scene_loan.py OUTDIR [still_frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib3d import *

out = sys.argv[1]
still = int(sys.argv[2]) if len(sys.argv) > 2 else None
FPS, DUR = 30, 9.1
N = int(FPS * DUR)

sc = reset(samples=16)
world(); floor(); studio(key=300, rim=200)
g = gold(rough=0.22)
segs = []
for i in range(9):
    a0 = 90 - i * 40 + 2.5; a1 = 90 - (i + 1) * 40 + 2.5 + 5      # clockwise from 12 o'clock, 5 deg gaps
    m = emissive_gold(f"seg{i}", 0.0)
    ob = arc_prism(1.15, 1.55, a1, a0, 0.22, name=f"seg{i}"); ob.data.materials.append(m)
    ob.location = (0, 0.6, 0)
    f_on = 30 + i * 7
    key(ob, 1, location=(0, 0.6, -0.4)); key(ob, f_on, location=(0, 0.6, -0.4)); key(ob, f_on + 8, location=(0, 0.6, 0.0))
    back_out(ob)
    anim_emission(m, [(1, 0.0), (f_on, 0.0), (f_on + 4, 1.6), (f_on + 14, 0.35)])
    segs.append(ob)
nine = text3d("9", size=1.05, extrude=0.12, bevel=0.02, mat=g, upright=False, loc=(0, 0.6, 0.02))
nine.data.align_y = 'CENTER'; nine.location = (0, 0.6, 0.02)
tahun = text3d("TAHUN", size=0.18, extrude=0.02, bevel=0.004, font=MONO, mat=g, upright=False, loc=(0, 0.05, 0.02))
key(nine, 1, scale=(0.01, 0.01, 0.01)); key(nine, 26, scale=(0.01, 0.01, 0.01)); key(nine, 40, scale=(1, 1, 1)); back_out(nine)
key(tahun, 1, scale=(0.01, 0.01, 0.01)); key(tahun, 34, scale=(0.01, 0.01, 0.01)); key(tahun, 46, scale=(1, 1, 1)); back_out(tahun)
drums, W, R = drum_number("3,308", z=0.62, y=-2.4, digit_size=0.56, mat=g)
rise(drum_number.root, 136, 150)
roll_drums(drums, 150, 150 + int(FPS * 1.6), spins=2, stagger=3)
# camera: high orbit over the ring, then settles low in front of the monthly drums
cam, tgt = camera((0, -5.5, 6.0), look_at=(0, 0.4, 0.0), lens=34, fstop=4.0)
key(cam, 1, location=(-2.5, -5.0, 6.4)); key(cam, 130, location=(1.8, -5.6, 5.2))
key(cam, N, location=(0.4, -8.2, 2.6)); ease_all(cam)
key(tgt, 1, location=(0, 0.4, 0.0)); key(tgt, 130, location=(0, 0.2, 0.1)); key(tgt, N, location=(0, -1.2, 0.7)); ease_all(tgt)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
