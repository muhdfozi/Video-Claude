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
key(slice_, 24, location=(cx, cy, ZD), rotation_euler=(0, 0, 0))
key(slice_, 44, location=(cx + dx, cy - 0.9, ZD + 0.9), rotation_euler=(math.radians(55), math.radians(-12), math.radians(-8)))
back_out(slice_)
anim_emission(hot, [(1, 0.0), (24, 0.0), (40, 1.2), (60, 0.3)])
third = text3d("1/3", size=0.42, extrude=0.05, bevel=0.01, mat=g, loc=(cx - 1.25, cy - 1.0, ZD + 0.85))
key(third, 1, scale=(0.01, 0.01, 0.01)); key(third, 40, scale=(0.01, 0.01, 0.01)); key(third, 54, scale=(1, 1, 1)); back_out(third)
drums, W, R = drum_number("9,924", z=0.62, y=-2.3, digit_size=0.62, mat=g)
rise(drum_number.root, 30, 42)
roll_drums(drums, 42, 42 + int(FPS * 1.9), spins=2, stagger=3)
cam, tgt = camera((1.4, -8.6, 4.2), look_at=(0, -0.3, 1.25), lens=34, fstop=3.5)
key(cam, 1, location=(2.4, -8.2, 5.0)); key(cam, N, location=(0.3, -9.0, 3.6)); ease_all(cam)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
