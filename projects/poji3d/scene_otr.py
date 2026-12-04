"""Scene: JUMLAH ON THE ROAD — four black-glass blocks (body, insurans, road tax, fee) drop one by one and stack
with a weighty settle, then the gold drums roll to 303,740 in front. usage: python scene_otr.py OUTDIR [still_frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib3d import *

out = sys.argv[1]
still = int(sys.argv[2]) if len(sys.argv) > 2 else None
FPS, DUR = 30, 4.4
N = int(FPS * DUR)

sc = reset(samples=16)
world(); floor(); studio(key=320, rim=200)
g = gold(rough=0.22); glass = black_gloss()
edge = mat_principled("edge", CHAMPAGNE, 1, 0.2, emission=CHAMPAGNE, estr=2.5)
items = [("HARGA BODY", "296,000"), ("INSURANS", "4,100"), ("ROAD TAX", "840"), ("PROCESSING", "2,800")]
BW, BH, BD = 2.6, 0.34, 0.9
blocks = []
for i, (lab, val) in enumerate(items):
    root = bpy.data.objects.new(f"blk{i}", None); bpy.context.collection.objects.link(root)
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.scale = (BW, BD, BH); c.parent = root
    c.data.materials.append(glass); bev = c.modifiers.new("b", 'BEVEL'); bev.width = 0.03; bev.segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -BD / 2 - 0.005, BH / 2 - 0.01)); e = bpy.context.object
    e.scale = (BW * 0.98, 0.01, 0.012); e.data.materials.append(edge); e.parent = root
    t1 = text3d(lab, size=0.12, extrude=0.01, bevel=0.002, font=MONO, mat=mat_principled("lab", (0.55, 0.52, 0.48, 1), 0.5, 0.4),
                align='LEFT', loc=(-BW / 2 + 0.12, -BD / 2 - 0.012, -0.05)); t1.parent = root
    t2 = text3d(val, size=0.22, extrude=0.02, bevel=0.004, mat=g, align='RIGHT', loc=(BW / 2 - 0.12, -BD / 2 - 0.02, -0.08)); t2.parent = root
    blocks.append(root)
    z_final = BH / 2 + i * (BH + 0.015) + 1.55
    f_in = 4 + i * 11
    key(root, 1, location=(0, 0, z_final + 4.0), rotation_euler=(0, 0, math.radians(8 * (-1) ** i)))
    key(root, f_in, location=(0, 0, z_final + 4.0), rotation_euler=(0, 0, math.radians(8 * (-1) ** i)))
    key(root, f_in + 9, location=(0, 0, z_final), rotation_euler=(0, 0, 0))
    for fc in root.animation_data.action.fcurves:
        kps = fc.keyframe_points
        kps[-1].interpolation = 'BOUNCE'; kps[-1].easing = 'EASE_OUT'
        kps[-2].interpolation = 'BOUNCE'; kps[-2].easing = 'EASE_OUT'
# base plinth under the stack
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.775)); pl = bpy.context.object
pl.scale = (BW + 0.2, BD + 0.2, 1.55); pl.data.materials.append(glass)
drums, W, R = drum_number("303,740", z=0.62, y=-1.6, digit_size=0.56, mat=g)
rise(drum_number.root, 40, 52)
roll_drums(drums, 50, 50 + int(FPS * 1.7), spins=2, stagger=3)
cam, tgt = camera((1.6, -9.4, 2.4), look_at=(0, -0.6, 1.55), lens=36, fstop=3.2)
key(cam, 1, location=(2.2, -9.8, 2.9)); key(cam, N, location=(0.6, -8.9, 2.1)); ease_all(cam)

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
