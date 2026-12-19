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
    f_on = 10 + i * 7
    key(ob, 1, location=(0, 0.6, -0.4)); key(ob, f_on, location=(0, 0.6, -0.4)); key(ob, f_on + 8, location=(0, 0.6, 0.0))
    back_out(ob)
    anim_emission(m, [(1, 0.0), (f_on, 0.0), (f_on + 4, 1.6), (f_on + 14, 0.35)])
    segs.append(ob)
glow = emissive_gold("nineglow", 0.0); anim_emission(glow, [(1, 0.0), (8, 0.0), (20, 0.9), (60, 0.45)])
nine = text3d("9", size=1.05, extrude=0.12, bevel=0.02, mat=glow, upright=False, loc=(0, 0.6, 0.02))
nine.data.align_y = 'CENTER'; nine.location = (0, 0.6, 0.02)
tahun = text3d("TAHUN", size=0.18, extrude=0.02, bevel=0.004, font=MONO, mat=glow, upright=False, loc=(0, 0.05, 0.02))
key(nine, 1, scale=(0.01, 0.01, 0.01)); key(nine, 6, scale=(0.01, 0.01, 0.01)); key(nine, 20, scale=(1, 1, 1)); back_out(nine)
key(tahun, 1, scale=(0.01, 0.01, 0.01)); key(tahun, 14, scale=(0.01, 0.01, 0.01)); key(tahun, 26, scale=(1, 1, 1)); back_out(tahun)
CUT = 141                                                   # shot A: ring from above | shot B: drums front-on
drums, W, R = drum_number("3,308", z=0.62, y=-2.4, digit_size=0.56, mat=g)
rise(drum_number.root, CUT, CUT + 12)
roll_drums(drums, CUT + 12, CUT + 12 + 48, spins=2, stagger=3)
hz = studio.horizon; hz.hide_render = True; hz.keyframe_insert("hide_render", frame=1)
hz.hide_render = False; hz.keyframe_insert("hide_render", frame=CUT)       # horizon line only in the front shot
camA, tgtA = camera((0, -5.5, 6.0), look_at=(0, 0.4, 0.0), lens=34, fstop=4.0)
key(camA, 1, location=(-1.6, -4.6, 6.2)); key(camA, CUT, location=(1.4, -5.0, 5.4)); ease_all(camA)
key(tgtA, 1, location=(0, 0.5, 0.0)); key(tgtA, CUT, location=(0, 0.4, 0.1)); ease_all(tgtA)
camB, tgtB = camera((0.9, -8.2, 1.55), look_at=(0, -2.4, 0.9), lens=36, fstop=3.2)
key(camB, CUT, location=(1.1, -8.4, 1.6)); key(camB, N, location=(-0.4, -7.6, 1.35)); ease_all(camB)
cut_to(camB, CUT, cam_a=camA)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
