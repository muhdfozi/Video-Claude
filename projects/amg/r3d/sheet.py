"""Helaian aset 3 pandangan (Director's Correction V2): pengasas A & M (depan / sisi / belakang) + enjin (3/4, sisi, atas).
  bl/bin/python sheet.py <out_dir> <w> <h> <spp> <A|M|ENGINE>
Studio neutral: latar kelabu, cahaya kunci lembut + isi + rim. Render Cycles sebenar (bukan konsep)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real')); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import realenv as R
import amg1, amg2, pilot


def studio():
    R.box('cyc', (0, 0, -0.05), (20, 20, 0.1), R.mat('cycm', (0.32, 0.32, 0.32), 0.7))
    R.box('cycb', (0, 6, 5), (20, 0.1, 10), R.mat('cycm2', (0.3, 0.3, 0.3), 0.8))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    R.light('AREA', (-2.2, -3.0, 3.0), 700, (1.0, 0.96, 0.9), size=2.5, target=(0, 0, 1.0), name='key')
    R.light('AREA', (3.0, -2.5, 1.6), 250, (0.9, 0.95, 1.0), size=3.0, target=(0, 0, 1.0), name='fill')
    R.light('AREA', (0.5, 3.5, 2.8), 500, (1.0, 1.0, 1.0), size=2.0, target=(0, 0, 1.3), name='rim')


def views(which):
    studio()
    if which in ('A', 'M'):
        key = 'aufrecht' if which == 'A' else 'melcher'
        rig = amg2.man(key, (0, 0, 0), 0, 10, seed=1)        # menghadap -Y (kamera depan)
        if which == 'M': pilot.apron_rig(rig)
        pilot.L.body(rig, 10, 30, seed=1, lean=0, sway=0.0, breathe=0.0, energy=0.0)
        tgt = (0, 0, 0.9); d = 4.2; lens = 50
        return [('DEPAN', (0, -d, 1.0), tgt, lens), ('SISI', (d, 0, 1.0), tgt, lens), ('BELAKANG', (0, d, 1.0), tgt, lens)]
    amg1.engine((0, 0, pilot.EZ))
    return [('ENJIN 3/4', (1.6, -1.7, 1.7), (0, 0, 0.95), 50), ('ENJIN SISI MASUK', (0, -2.3, 1.0), (0, 0, 0.9), 50), ('ENJIN ATAS', (0.01, -0.3, 3.0), (0, 0, 1.0), 50)]


if __name__ == '__main__':
    out, w, h, spp, which = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    R.reset(); vs = views(which)
    cam = pilot.ffcam(50, 11); R.render_setup(w, h, spp, out, 10)
    os.makedirs(out, exist_ok=True); sc = bpy.context.scene; sc.frame_set(5)
    for i, (name, loc, tgt, lens) in enumerate(vs):
        pilot.place(cam, loc, tgt, lens=lens); sc.render.filepath = os.path.join(out, f'{which}_{i}')
        bpy.ops.render.render(write_still=True)
    print('DONE', which, flush=True)
