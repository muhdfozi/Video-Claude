"""Scene: AR HOOK title — 'TOYOTA / ALPHARD Z' in real 3D gold, rendered on a transparent background to be tracked
into the footage behind the car (see comp_hook.py). Each letter swings in on its own vertical axis and drops into
place with a settle, a light sweeps across the bevels, then the title floats gently.
usage: python scene_hook.py OUTDIR NFRAMES [still_frame]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib3d import *

out = sys.argv[1]; N = int(sys.argv[2])
still = int(sys.argv[3]) if len(sys.argv) > 3 else None

sc = reset(samples=16)
sc.render.film_transparent = True
world(color=(0.20, 0.21, 0.23), strength=1.0)          # overcast daylight under the flyover: what the gold reflects
g = gold(rough=0.2)
accent = mat_principled("zgold", (0.98, 0.78, 0.45, 1), metallic=1.0, rough=0.15)
area((-3, -6, 5), (math.radians(50), 0, math.radians(-25)), energy=900, size=4)
sweep = area((-4, -3, 1.0), (math.radians(90), 0, 0), energy=2500, size=0.6, color=(1, 0.95, 0.85))
sweep.visible_glossy = True                           # the moving glint must show in the metal
key(sweep, 1, location=(-4, -3, 1.0)); key(sweep, 22, location=(-4, -3, 1.0)); key(sweep, 52, location=(4, -3, 1.0)); ease_all(sweep)

grp = bpy.data.objects.new("title", None); bpy.context.collection.objects.link(grp)
def word(txt, size, z, mat, spacing=0.0, start_frame=4, step=2):
    objs = []
    for ch in txt:
        if ch == " ":
            objs.append(None); continue
        t = text3d(ch, size=size, extrude=size * 0.22, bevel=size * 0.035, mat=mat, align='CENTER')
        t.data.align_y = 'BOTTOM'
        objs.append(t)
    bpy.context.view_layer.update()
    widths = [(o.dimensions.x if o else size * 0.32) for o in objs]
    total = sum(widths) + spacing * (len(objs) - 1)
    x = -total / 2
    k = 0
    for o, w in zip(objs, widths):
        if o is not None:
            o.parent = grp
            cx = x + w / 2
            f_in = start_frame + k * step
            key(o, 1, location=(cx, 0, z + size * 0.9), rotation_euler=(math.radians(90), 0, math.radians(95)), scale=(0.7, 0.7, 0.7))
            key(o, f_in, location=(cx, 0, z + size * 0.9), rotation_euler=(math.radians(90), 0, math.radians(95)), scale=(0.7, 0.7, 0.7))
            key(o, f_in + 11, location=(cx, 0, z), rotation_euler=(math.radians(90), 0, 0), scale=(1, 1, 1))
            back_out(o)
            k += 1
        x += w + spacing
    return objs

line = word("ALPHARD Z", 0.38, 0.663, g, spacing=0.010, start_frame=4, step=2)
line[-1].data.materials.clear(); line[-1].data.materials.append(accent)
word("TOYOTA", 0.12, 1.00, g, spacing=0.05, start_frame=2, step=1)
# gentle float of the whole title after it lands
key(grp, 1, location=(0, 0, 0)); key(grp, 30, location=(0, 0, 0)); key(grp, N, location=(0, 0, 0.035)); ease_all(grp)

bpy.ops.object.camera_add(location=(0, -10, 0)); cam = bpy.context.object; sc.camera = cam
cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = 85; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36

if still:
    sc.frame_set(still); sc.render.filepath = os.path.join(out, f"still_{still:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    render_anim(os.path.join(out, "f_"), 1, N)
