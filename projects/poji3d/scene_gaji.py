"""Scene: GAJI LAYAK — a heavy gold disc split in three; the 1/3 slice (the instalment) lifts and tilts out
toward the camera, then drums roll to RM9,924. usage: python scene_gaji.py OUTDIR [still_frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib3d import *

out = sys.argv[1]
still = int(sys.argv[2]) if len(sys.argv) > 2 else None
FPS, DUR = 30, 5.2
N = int(FPS * DUR)

sc = reset(samples=16)
world(); floor(); studio(key=320, rim=220)
g = gold(rough=0.25)
dark = mat_principled("darkgold", (0.36, 0.29, 0.19, 1), metallic=1.0, rough=0.35)
hot = emissive_gold("hot", 0.0)
cx, cy = 0, 0.9
ZD = 1.45
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.62, depth=ZD, location=(cx, cy, ZD / 2)); ped = bpy.context.object
ped.data.materials.append(black_gloss())
wedges = []
for i, (a0, a1) in enumerate([(-30, 90), (90, 210), (210, 330)]):
    ob = arc_prism(0.0, 1.5, a0 + 1, a1 - 1, 0.28, steps=40, name=f"w{i}")
    ob.data.materials.append(hot if i == 0 else dark)
    ob.location = (cx, cy, ZD); wedges.append(ob)
slice_ = wedges[0]
mid = math.radians(30)
dx, dy = 0.75 * math.cos(mid), 0.75 * math.sin(mid)
key(slice_, 1, location=(cx, cy, ZD), rotation_euler=(0, 0, 0))
key(slice_, 12, location=(cx, cy, ZD), rotation_euler=(0, 0, 0))
key(slice_, 32, location=(cx + dx * 0.5, cy - 0.55, ZD + 0.45), rotation_euler=(math.radians(32), math.radians(-8), math.radians(-6)))
back_out(slice_)
anim_emission(hot, [(1, 0.0), (12, 0.0), (28, 1.2), (50, 0.35)])
tglow = emissive_gold("thirdglow", 0.6)
third = text3d("1/3", size=0.62, extrude=0.07, bevel=0.012, mat=tglow, loc=(cx - 0.75, cy - 0.35, ZD + 0.72))
key(third, 1, scale=(0.01, 0.01, 0.01)); key(third, 24, scale=(0.01, 0.01, 0.01)); key(third, 38, scale=(1, 1, 1)); back_out(third)
CUT = 70                                                    # shot A: disc + slice from above | shot B: drums front-on
drums, W, R = drum_number("9,924", z=0.62, y=-2.3, digit_size=0.62, mat=g)
rise(drum_number.root, CUT, CUT + 10)
roll_drums(drums, CUT + 10, CUT + 10 + 42, spins=2, stagger=3)
hz = studio.horizon; hz.hide_render = True; hz.keyframe_insert("hide_render", frame=1)
hz.hide_render = False; hz.keyframe_insert("hide_render", frame=CUT)
camA, tgtA = camera((1.0, -6.2, 5.2), look_at=(0.1, 0.4, 1.55), lens=32, fstop=4.0)
key(camA, 1, location=(1.7, -5.9, 5.5)); key(camA, CUT, location=(0.3, -6.4, 4.9)); ease_all(camA)
camB, tgtB = camera((0.9, -8.4, 1.6), look_at=(0, -2.3, 0.95), lens=36, fstop=3.2)
key(camB, CUT, location=(1.1, -8.6, 1.65)); key(camB, N, location=(-0.3, -7.8, 1.4)); ease_all(camB)
cut_to(camB, CUT, cam_a=camA)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
