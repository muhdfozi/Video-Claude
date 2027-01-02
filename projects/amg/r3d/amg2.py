"""AMG: Lagenda Merah Yang Hilang · BAHAGIAN 1 (syot 01–06, 0–20.80 s) ikut pelan gabungan v2 (brief Prof Poji).
  bl/bin/python amg2.py <out_dir> <w> <h> <spp> <S01 S02A ...> [--still f1,f2] [--fps 30]
Preview: 30 fps (brief: preview boleh 540×960 @ 30). Akhir: 60 fps sebenar (--fps 60).
S01 hidung Red Pig dalam gelap, lampu jalur menyala (0.00–4.48)
S02A foto arkib atas meja (4.48–4.94)   S02B petak kosong (4.94–6.06)
S03 lantai kosong, kesan tayar, cahaya sejuk (6.06–9.26)
S04 bengkel 1960-an: dua jurutera di sisi dudukan enjin (9.26–14.64)
S05 syot berdua: A lihat pelan, M mengukur dengan angkup (14.64–17.86)
S06 makro: tolok dail pada aci sesondol, tangan memusing (17.86–20.80)"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real')); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix, Euler
import realenv as R
FPS = 30
if '--fps' in sys.argv: FPS = int(sys.argv[sys.argv.index('--fps') + 1])
R.FPS = FPS
import amg1, redpig, life
L = life
SCR = amg1.SCR
SHOTS = {'S01': (0.00, 4.48), 'S02A': (4.48, 4.94), 'S02B': (4.94, 6.06), 'S03': (6.06, 9.26), 'S04': (9.26, 14.64),
         'S05': (14.64, 17.86), 'S06': (17.86, 20.80),
         # BAHAGIAN 2 (syot 07–11)
         'S07A': (20.80, 24.56), 'S07B': (24.56, 27.50), 'S08A': (27.50, 29.90), 'S08B': (29.90, 31.78), 'S09': (31.78, 35.28),
         'S10': (35.28, 38.30), 'S11': (38.30, 40.88)}


def lt(sid, t): return t - SHOTS[sid][0]          # masa VO -> masa tempatan syot


def nframes(sid):
    a, b = SHOTS[sid]; return round(b * FPS) - round(a * FPS)


def fr(sid, t): return max(1, round((t - SHOTS[sid][0]) * FPS) + 1)


def dark_world(c=(0.0, 0.0, 0.0), s=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*c, 1); bg.inputs['Strength'].default_value = s


# ------------------------------------------------------------------ set gelap: stor industri (S01, S02B, S03)
def strip_fixture(loc, length=1.5, rotz=0.0, col=(0.82, 0.9, 1.0), energy=260, on_at=None, N=1):
    """lampu jalur (tiub pendarfluor) tergantung: badan logam + tiub bercahaya + lampu kawasan sempit. on_at: bingkai menyala (berkelip)."""
    root = bpy.data.objects.new('strip', None); bpy.context.scene.collection.objects.link(root); root.location = loc; root.rotation_euler = (0, 0, rotz)
    body = R.box('stripbody', (0, 0, 0.03), (length + 0.06, 0.12, 0.05), R.mat('stripm', (0.35, 0.36, 0.36), 0.4, metal=0.8, noise_bump=0.4), bevel=0.01)
    body.parent = root
    tm = R.mat('tube', col, 0.2, emit=12.0, emit_col=col)
    tube = R.cyl('tube', (0, 0, 0.0), 0.016, length, tm, verts=16, rot=(0, math.pi / 2, 0)); tube.parent = root; tube.visible_shadow = False
    for sx in (-1, 1): R.box('chain', (sx * length * 0.4, 0, 0.6), (0.006, 0.006, 1.1), R.mat('chainm', (0.2, 0.2, 0.2), 0.5, metal=1)).parent = root
    L = bpy.data.lights.new('stripL', 'AREA'); L.shape = 'RECTANGLE'; L.size = length; L.size_y = 0.04; L.energy = energy; L.color = col
    lo = bpy.data.objects.new('stripL', L); bpy.context.scene.collection.objects.link(lo); lo.parent = root; lo.location = (0, 0, -0.03)
    if on_at is not None:
        em = tm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        seq = [(1, 0), (on_at - 1, 0), (on_at, 1), (on_at + 1, 0.1), (on_at + 3, 0.9), (on_at + 4, 0.0), (on_at + 6, 0.0), (on_at + 7, 1.0), (N, 1.0)]
        seq = [(max(1, f), k) for f, k in seq]
        for f, k in seq:
            L.energy = energy * k; L.keyframe_insert('energy', frame=f); em.default_value = 12.0 * k; em.keyframe_insert('default_value', frame=f)
    return root


def tyre_mark_mat():
    """kesan getah tayar: gelap, pudar tak sekata (alfa hingar), jalur bunga tayar"""
    m = bpy.data.materials.new('tyremark'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.012, 0.011, 0.01, 1); b.inputs['Roughness'].default_value = 0.55
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    edge = nt.nodes.new('ShaderNodeMath'); edge.operation = 'PINGPONG'; edge.inputs[1].default_value = 0.5; nt.links.new(sep.outputs[0], edge.inputs[0])
    ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.0; ramp.inputs['From Max'].default_value = 0.2; nt.links.new(edge.outputs[0], ramp.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.2; cr.inputs['From Max'].default_value = 0.6; cr.inputs['To Min'].default_value = 0.35; cr.inputs['To Max'].default_value = 0.92
    nt.links.new(nz.outputs['Fac'], cr.inputs['Value'])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(cr.outputs[0], mu.inputs[0]); nt.links.new(ramp.outputs[0], mu.inputs[1])
    nt.links.new(mu.outputs[0], b.inputs['Alpha'])
    return m


def storage(car=True, N=1, on_at=None):
    floor = R.pbr('floor', 'garage_floor', scale=0.35, rough_mul=1.0, normal=1.0, tint=(0.32, 0.31, 0.3))
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), floor)
    wall = R.pbr('wall', 'concrete_block_wall', scale=0.35, tint=(0.5, 0.5, 0.5))
    R.box('wallb', (0, 5, 3), (14, 0.2, 6), wall); R.box('walll', (-6, 0, 3), (0.2, 14, 6), wall)
    R.box('ceil', (0, 0, 4.2), (14, 14, 0.1), R.mat('ceil', (0.03, 0.03, 0.03), 0.9))
    dark_world((0.002, 0.002, 0.003))
    strip = strip_fixture((2.1, 0.25, 2.0), length=1.5, rotz=math.radians(90), energy=120, on_at=on_at, N=N)
    R.light('AREA', (5.5, 2.5, 1.3), 25, (0.75, 0.82, 1.0), size=2.5, target=(2.3, 0, 0.6), name='chromecard')
    R.light('AREA', (-3.5, 3.5, 3.0), 18, (0.55, 0.65, 0.9), size=4, target=(0, 0, 0.5), name='coolbounce')
    amg1.haze((0, 0, 2.0), (12, 12, 4.2), density=0.007, col=(0.9, 0.93, 1.0))
    if car:
        root, wheels = redpig.redpig()
        root.rotation_euler = (0, 0, math.radians(-12))
        return root
    # kesan tinggalan: jalur tayar (kurang habuk), tompok minyak berkilat
    stain = R.mat('stain', (0.015, 0.013, 0.01), 0.1)
    for x, y, r in ((1.4, 0.2, 0.25), (0.2, -0.3, 0.16), (-1.2, 0.35, 0.2)):
        R.cyl('stain', (x, y, 0.001), r, 0.001, stain, verts=48).scale = (1.0, 0.65, 1)
    rub = tyre_mark_mat()
    for sx in (redpig.RA, redpig.FA):
        for sy in (-redpig.TR, redpig.TR):
            o = R.plane('tyremark', (0, 0, 0), (0.7, 0.27), rub)
            o.location = Matrix.Rotation(math.radians(-12), 3, 'Z') @ Vector((sx, sy, 0.0008))
            o.rotation_euler = (0, 0, math.radians(-12))
    return None


def S01(N):
    """'korang tahu tak… jadi terkenal' — hidung W109 merah di bawah lampu jalur sempit; dolly masuk rendah 50mm; lampu menyala."""
    storage(car=True, N=N, on_at=fr('S01', 0.55))
    cam = R.camera(50, 2.2)
    R.cam_path(cam, [(0, (5.35, 0.75, 0.92), (2.2, -0.5, 0.62), 50), (1, (4.75, 0.45, 0.86), (2.25, -0.5, 0.62), 50)], N, shake=0.002, shake_rot=0.12,
               focus=lambda u, loc: (Vector((2.45, -0.3, 0.65)) - loc).length)


def S02B(N):
    """'…dah HILANG tau' — petak kosong, lampu jalur sama, cuma kesan tayar tinggal."""
    storage(car=False)
    cam = R.camera(32, 2.8)
    R.cam_path(cam, [(0, (4.6, -3.3, 1.25), (0.0, 0.0, 0.2), 30), (1, (4.45, -3.15, 1.22), (0.0, 0.0, 0.2), 30)], N, shake=0.003, shake_rot=0.15,
               focus=lambda u, loc: (Vector((0.5, 0, 0)) - loc).length)


def S03(N):
    """'sampai sekarang, orang tak tahu dia dekat mana' — dekat lantai: jalur tayar & minyak; gerak perlahan kemudian pegun; sejuk."""
    storage(car=False)
    for o in bpy.data.objects:
        if o.name.startswith('stripL'): o.data.color = (0.7, 0.82, 1.0)
    cam = R.camera(35, 2.0)
    R.cam_path(cam, [(0, (2.75, -0.55, 0.42), (1.5, 0.45, 0.0), 35), (0.6, (2.55, -0.4, 0.38), (1.5, 0.45, 0.0), 35), (1, (2.54, -0.39, 0.38), (1.5, 0.45, 0.0), 35)],
               N, shake=0.002, shake_rot=0.1, focus=lambda u, loc: (Vector((1.55, 0.42, 0.0)) - loc).length)


# ------------------------------------------------------------------ S02A: foto arkib atas meja
def S02A(N):
    top = R.pbr('table', 'wood_table_worn', scale=1.2, rough_mul=0.9, box=True, tint=(0.75, 0.68, 0.6))
    R.box('table', (0, 0, 0.74), (2.0, 1.2, 0.05), top)
    dark_world((0.004, 0.0035, 0.003))
    prints = [os.path.join(SCR, f'print_{i}.png') for i in range(4)]
    spots = [((-0.18, 0.02), 8, (0.15, 0.2)), ((0.05, 0.06), -6, (0.15, 0.2)), ((0.24, -0.02), 12, (0.2, 0.15)), ((0.43, 0.05), -4, (0.15, 0.2))]
    for i, ((x, y), rz, sz) in enumerate(spots):
        if os.path.exists(prints[i]):
            amg1.paper(f'print{i}', (x, y, 0.7655 + i * 0.0006), sz, prints[i], rotz=math.radians(rz), curl=0.001)
    R.light('SPOT', (0.6, -0.5, 1.5), 90, (1.0, 0.8, 0.58), size=0.15, target=(0.1, 0.03, 0.76), spot=60, blend=0.8, name='desk')
    R.light('AREA', (-1.0, 1.0, 1.6), 8, (0.6, 0.7, 0.9), size=1.5, target=(0, 0, 0.76), name='fill')
    cam = R.camera(35, 2.4)
    R.cam_path(cam, [(0, (-0.22, -0.42, 1.12), (-0.08, 0.04, 0.76), 35), (1, (0.22, -0.4, 1.1), (0.3, 0.04, 0.76), 35)], N, shake=0.001, shake_rot=0.08,
               focus=lambda u, loc: (Vector((-0.08 + 0.38 * u, 0.04, 0.765)) - loc).length)


# ------------------------------------------------------------------ bengkel 1960-an
ENG = amg1.ENG
ENG['aufrecht']['assets'] = [a for a in ENG['aufrecht']['assets'] if 'elegantsuit' not in a[1]] + [('Clothes', 'clothes/male_casualsuit01/male_casualsuit01.mhclo')]
ENG['melcher']['assets'] = ENG['melcher']['assets']


def retint_clothes(objs, key):
    """A: kemeja kerja cerah + seluar gelap (tanda ikut tinggi asal). M: pakaian kerja pudar."""
    for o in objs:
        nm = o.name.lower()
        if 'casualsuit01' in nm or 'worksuit' in nm:
            for m in o.data.materials:
                nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if not b or not b.inputs['Base Color'].links: continue
                src = b.inputs['Base Color'].links[0].from_socket
                hsv = nt.nodes.new('ShaderNodeHueSaturation'); nt.links.new(src, hsv.inputs['Color'])
                if 'casualsuit01' in nm:
                    hsv.inputs['Saturation'].default_value = 0.15
                    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
                    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.6; mr.inputs['From Max'].default_value = 0.63
                    nt.links.new(sep.outputs[2], mr.inputs['Value'])
                    light = nt.nodes.new('ShaderNodeMix'); light.data_type = 'RGBA'; light.blend_type = 'SCREEN'; light.inputs['Factor'].default_value = 0.75
                    nt.links.new(hsv.outputs[0], light.inputs[6]); light.inputs[7].default_value = (0.86, 0.84, 0.78, 1)
                    darkm = nt.nodes.new('ShaderNodeMix'); darkm.data_type = 'RGBA'; darkm.blend_type = 'MULTIPLY'; darkm.inputs['Factor'].default_value = 1
                    nt.links.new(hsv.outputs[0], darkm.inputs[6]); darkm.inputs[7].default_value = (0.22, 0.22, 0.24, 1)
                    sel = nt.nodes.new('ShaderNodeMix'); sel.data_type = 'RGBA'; nt.links.new(mr.outputs[0], sel.inputs['Factor'])
                    nt.links.new(darkm.outputs[2], sel.inputs[6]); nt.links.new(light.outputs[2], sel.inputs[7]); nt.links.new(sel.outputs[2], b.inputs['Base Color'])
                else:
                    hsv.inputs['Saturation'].default_value = 0.2; hsv.inputs['Value'].default_value = 1.0
                    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
                    nt.links.new(hsv.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (0.2, 0.24, 0.3, 1)
                    nt.links.new(mul.outputs[2], b.inputs['Base Color'])


def man(key, loc, rotz, N, seed=0, breathe=True):
    before = set(bpy.data.objects)
    rig = amg1.engineer(key, loc, rotz, N, seed=seed)
    retint_clothes([o for o in bpy.data.objects if o.type == 'MESH' and o not in before], key)
    return rig


def ik_hand(rig, side, target, pole, palm_rot=None, curl=30):
    t = bpy.data.objects.new('ikT' + side, None); bpy.context.scene.collection.objects.link(t); t.location = target
    p = bpy.data.objects.new('ikP' + side, None); bpy.context.scene.collection.objects.link(p); p.location = pole
    ik = rig.pose.bones[f'lowerarm02.{side}'].constraints.new('IK'); ik.target = t; ik.chain_count = 4; ik.pole_target = p; ik.pole_angle = math.radians(-90)
    if palm_rot is not None:
        q = bpy.data.objects.new('ikQ' + side, None); bpy.context.scene.collection.objects.link(q); q.rotation_euler = palm_rot.to_euler()
        cr = rig.pose.bones[f'wrist.{side}'].constraints.new('COPY_ROTATION'); cr.target = q
    for i in (2, 3, 4, 5):
        for j, k in ((1, 1.0), (2, 1.2), (3, 0.8)):
            pb = rig.pose.bones[f'finger{i}-{j}.{side}']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(curl * k), 0, 0); pb.keyframe_insert('rotation_euler', frame=1)
    return t


def lean(rig, N, spine=12, head=18, seed=0):
    for f in range(1, N + 1, 6):
        for bn in ('spine03', 'neck01', 'head'):
            try: rig.pose.bones[bn].keyframe_delete('rotation_euler', frame=f)
            except RuntimeError: pass
    for f in range(1, N + 1, 2):
        t = f / FPS
        for bn, base, amp in (('spine03', spine, 1.2), ('spine02', spine * 0.5, 0.6), ('neck01', head * 0.4, 1.0), ('head', head, 1.5)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(base + amp * math.sin(t * 1.3 + seed)), math.radians(1.5 * math.sin(t * 0.7 + seed)), math.radians(2 * math.sin(t * 0.5 + seed * 2)))
            pb.keyframe_insert('rotation_euler', frame=f)


def shop_base(hdri_s=0.7):
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35))
    R.hdri('machine_shop_02', strength=hdri_s, rotz=math.radians(30), visible=True)


PALM_DOWN_R = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))          # jari ke +X, tapak ke bawah (tangan kanan)


def S04(N):
    """'so ceritanya… dekat Mercedes' — luas: dua lelaki bertentangan di dudukan enjin; juruteknik latar; dolly 28mm.
    Hidup: M meraba/menggosok penutup kam lalu dongak pandang A & angguk; A alih berat, pandang enjin -> M -> enjin, isyarat tangan."""
    shop_base()
    amg1.engine((0, 0, 0.72))
    amg1.bench((0.6, 1.9, 0))
    A, M_ = ((-0.92, 0.3), 65), ((0.98, 0.15), -70)
    a = man('aufrecht', (*A[0], 0), A[1], N, seed=1)
    m = man('melcher', (*M_[0], 0), M_[1], N, seed=2)
    bpy.context.view_layer.update()
    eng = (0.0, 0.0, 1.25); sid = 'S04'
    tR = ik_hand(m, 'R', (0.42, -0.02, 1.32), (1.3, -0.6, 0.8), curl=25)          # tangan M atas penutup kam
    L.move(tR, [(0, (0.42, -0.02, 1.32)), (1.0, (0.22, 0.02, 1.325)), (1.9, (0.34, -0.03, 1.33)), (2.2, (0.36, -0.03, 1.36)), (3.6, (0.3, 0.0, 1.33)), (4.6, (0.18, 0.02, 1.325))],
           N, FPS, jitter=0.004, seed=3)
    L.fingers(m, 'R', N, FPS, curl=22, seed=4)
    ya, ym = L.aim(*A, eng), L.aim(*M_, eng)
    toM, toA = L.aim(*A, (M_[0][0], M_[0][1], 1.6)), L.aim(*M_, (A[0][0], A[0][1], 1.6))
    L.body(a, N, FPS, seed=1, lean=4, looks=[(0, ya), (lt(sid, 10.9), ya), (lt(sid, 11.3), toM), (lt(sid, 13.0), toM), (lt(sid, 13.4), ya)],
           nods=[(lt(sid, 12.6), 5)], shifts=[(lt(sid, 10.4), 1), (lt(sid, 13.3), -1)])
    L.arm_idle(a, 'R', N, FPS, seed=5, keys=[(0, (0, 0, 0)), (lt(sid, 11.6), (0, 0, 0)), (lt(sid, 12.0), (-28, 0, 12)), (lt(sid, 12.9), (-22, 0, 10)), (lt(sid, 13.3), (0, 0, 0))])
    L.arm_idle(a, 'L', N, FPS, seed=6); L.fingers(a, 'R', N, FPS, curl=15, seed=7); L.fingers(a, 'L', N, FPS, curl=15, seed=8)
    L.body(m, N, FPS, seed=2, lean=[(0, (14,)), (lt(sid, 11.5), (14,)), (lt(sid, 11.9), (6,)), (lt(sid, 13.2), (6,)), (lt(sid, 13.6), (14,))],
           looks=[(0, ym), (lt(sid, 11.5), ym), (lt(sid, 11.9), toA), (lt(sid, 13.2), toA), (lt(sid, 13.6), ym)], nods=[(lt(sid, 12.3), 6)], shifts=[(lt(sid, 12.0), -1)])
    L.arm_idle(m, 'L', N, FPS, seed=9)
    bg = man('melcher', (1.2, 2.45, 0), 10, N, seed=5)                  # juruteknik latar (kabur)
    L.body(bg, N, FPS, seed=5, lean=20, head_pitch=22, looks=[(0, (-10, 0)), (2.0, (15, 0)), (3.5, (-5, 0))], shifts=[(1.5, 1), (4.0, -1)])
    L.arm_idle(bg, 'R', N, FPS, seed=10, amp=7, keys=[(0, (-30, 0, 5)), (5, (-35, 0, 5))]); L.arm_idle(bg, 'L', N, FPS, seed=11, amp=7, keys=[(0, (-25, 0, -5))])
    amg1.hang_lamp((0.0, 0.1, 2.5), energy=650, cone=85)
    R.light('AREA', (-2.4, -2.2, 2.4), 160, (1.0, 0.9, 0.78), size=1.6, target=(0, 0, 1.2), name='key')
    R.light('AREA', (2.6, 2.0, 2.6), 110, (0.78, 0.86, 1.0), size=1.2, target=(0, 0, 1.4), name='rim')
    amg1.haze((0, 0, 1.6), (9, 9, 3.4), density=0.012)
    cam = R.camera(28, 3.2)
    R.cam_path(cam, [(0, (0.35, -3.2, 1.4), (0.0, 0.2, 1.15), 30), (1, (0.12, -2.7, 1.36), (0.0, 0.2, 1.18), 30)], N, shake=0.004, shake_rot=0.2,
               focus=lambda u, loc: (Vector((0, 0.2, 1.1)) - loc).length)


def blueprint_png(path):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1400, 1000; im = Image.new('RGB', (W, H), (28, 58, 110)); d = ImageDraw.Draw(im); c = (205, 220, 240)
    for x in range(0, W, 50): d.line((x, 0, x, H), fill=(40, 72, 125), width=1)
    for y in range(0, H, 50): d.line((0, y, W, y), fill=(40, 72, 125), width=1)
    d.rectangle((30, 30, W - 30, H - 30), outline=c, width=4)
    # pandangan sisi enjin 6 silinder (garis teknikal)
    d.rectangle((200, 420, 1100, 760), outline=c, width=5); d.rectangle((220, 330, 1080, 420), outline=c, width=4); d.rectangle((260, 250, 1040, 330), outline=c, width=4)
    for i in range(6):
        x = 280 + i * 140; d.ellipse((x, 470, x + 90, 560), outline=c, width=3); d.line((x + 45, 560, x + 45, 700), fill=c, width=3)
        d.rectangle((x + 20, 180, x + 70, 250), outline=c, width=3)
    d.ellipse((1120, 560, 1300, 740), outline=c, width=5); d.ellipse((1180, 620, 1240, 680), outline=c, width=3)
    for y in (800, 830): d.line((200, y, 1100, y), fill=c, width=2)
    d.line((200, 790, 200, 845), fill=c, width=2); d.line((1100, 790, 1100, 845), fill=c, width=2)
    f = ImageFont.truetype(amg1.FONTM, 34); d.text((620, 815), '1 265', font=f, fill=c, anchor='mm')
    d.rectangle((W - 470, H - 190, W - 30, H - 30), outline=c, width=3)
    d.text((W - 450, H - 170), 'ENJIN 6 SIL. · PANDANGAN SISI', font=ImageFont.truetype(amg1.FONTM, 26), fill=c)
    d.text((W - 450, H - 120), 'SKALA 1:5   LUKISAN 07', font=ImageFont.truetype(amg1.FONTM, 26), fill=c)
    im.save(path); return path


def caliper(loc, rotz=0.0):
    st = R.mat('steel', (0.75, 0.75, 0.74), 0.2, metal=1.0, noise_bump=0.2, aniso=0.5)
    root = bpy.data.objects.new('caliper', None); bpy.context.scene.collection.objects.link(root); root.location = loc; root.rotation_euler = (0, 0, rotz)
    R.box('cbeam', (0.0, 0, 0), (0.22, 0.016, 0.0035), st).parent = root
    R.box('cjaw1', (-0.105, -0.022, 0), (0.008, 0.045, 0.0035), st).parent = root
    R.box('cjaw2', (-0.07, -0.022, 0), (0.008, 0.045, 0.0035), st).parent = root
    R.box('cslide', (-0.06, 0, 0.0), (0.04, 0.024, 0.008), st, bevel=0.002).parent = root
    return root


def S05(N):
    """'seorang nama Aufrecht, seorang lagi Melcher' — dua lelaki: A tunduk melihat pelan atas meja, M mengukur enjin dengan angkup."""
    shop_base(0.6)
    top = R.pbr('benchtop', 'wood_table_worn', scale=1.0, rough_mul=0.9, box=True)
    R.box('btop', (-0.55, 0.55, 0.9), (1.0, 0.7, 0.05), top)
    for sx in (-1.0, -0.1):
        for sy in (0.25, 0.85): R.box('bleg', (sx, sy, 0.45), (0.05, 0.05, 0.9), R.mat('bl', (0.06, 0.06, 0.06), 0.5, metal=0.7))
    bp = blueprint_png(os.path.join(SCR, 'blueprint.png'))
    amg1.paper('plan', (-0.55, 0.5, 0.926), (0.56, 0.4), bp, rotz=math.radians(4), curl=0.002)
    amg1.engine((0.75, 0.35, 0.62))
    cal = caliper((0.58, 0.18, 1.25), rotz=math.radians(-15))
    sid = 'S05'
    a = man('aufrecht', (-0.55, 1.12, 0), 0, N, seed=1)
    m = man('melcher', (0.78, 0.98, 0), 10, N, seed=2)
    bpy.context.view_layer.update()
    tAR = ik_hand(a, 'R', (-0.72, 0.62, 0.99), (-1.2, 1.3, 0.8), palm_rot=Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), curl=18)
    tAL = ik_hand(a, 'L', (-0.36, 0.62, 0.99), (0.1, 1.3, 0.8), curl=18)
    # A: jari kanan menyusur pelan, angkat, ketuk satu titik; tangan kiri tahan kertas
    L.move(tAR, [(0, (-0.74, 0.62, 0.99)), (0.7, (-0.64, 0.57, 0.985)), (1.1, (-0.6, 0.56, 1.04)), (1.35, (-0.56, 0.55, 0.985)), (1.5, (-0.56, 0.55, 1.0)),
                 (1.65, (-0.56, 0.55, 0.985)), (2.6, (-0.66, 0.6, 0.99))], N, FPS, jitter=0.003, seed=12)
    L.move(tAL, [(0, (-0.36, 0.62, 0.99)), (3.2, (-0.38, 0.6, 0.99))], N, FPS, jitter=0.002, seed=13)
    L.fingers(a, 'R', N, FPS, curl=18, seed=14, keys=[(0, (18,)), (1.0, (40,)), (1.7, (40,)), (2.1, (18,))]); L.fingers(a, 'L', N, FPS, curl=12, seed=15)
    plan = (-0.6, 0.56, 0.93); toM = L.aim((-0.55, 1.12), 0, (0.78, 0.98, 1.55))
    L.body(a, N, FPS, seed=1, lean=22, looks=[(0, L.aim((-0.55, 1.12), 0, plan)), (lt(sid, 16.4), L.aim((-0.55, 1.12), 0, plan)),
                                              (lt(sid, 16.75), (toM[0] * 0.8, 20)), (lt(sid, 17.4), (toM[0] * 0.8, 20)), (lt(sid, 17.7), L.aim((-0.55, 1.12), 0, plan))],
           nods=[(lt(sid, 15.5), 4)], shifts=[(0.6, 1), (2.4, -1)], sway=0.01)
    # M: angkup bergerak sepanjang kepala enjin (cal ikut tangan), tangan kiri menahan
    tMR = ik_hand(m, 'R', (0.56, 0.26, 1.27), (0.2, 1.2, 0.9), curl=45)
    tML = ik_hand(m, 'L', (0.98, 0.34, 1.2), (1.5, 1.2, 0.9), curl=20)
    keys = [(0, (0.56, 0.26, 1.27)), (0.8, (0.6, 0.25, 1.27)), (1.2, (0.6, 0.25, 1.285)), (1.6, (0.66, 0.24, 1.27)), (2.5, (0.7, 0.24, 1.27)), (3.2, (0.66, 0.25, 1.275))]
    L.move(tMR, keys, N, FPS, jitter=0.003, seed=16)
    off = Vector((0.58, 0.18, 1.25)) - Vector((0.56, 0.26, 1.27))
    L.move(cal, [(t, tuple(Vector(p) + off)) for t, p in keys], N, FPS, jitter=0.003, seed=16)
    L.move(tML, [(0, (0.98, 0.34, 1.2)), (1.8, (0.95, 0.33, 1.21)), (3.2, (0.97, 0.34, 1.2))], N, FPS, jitter=0.002, seed=17)
    L.fingers(m, 'R', N, FPS, curl=45, seed=18, amp=5); L.fingers(m, 'L', N, FPS, curl=20, seed=19)
    L.body(m, N, FPS, seed=2, lean=18, looks=[(t, L.aim((0.78, 0.98), 10, (p[0] - 0.02, p[1], p[2] - 0.02))) for t, p in keys], shifts=[(1.2, -1), (2.8, 1)], sway=0.01)
    amg1.hang_lamp((0.1, 0.6, 2.4), energy=600, cone=90)
    R.light('AREA', (-1.8, -1.6, 2.2), 140, (1.0, 0.9, 0.78), size=1.5, target=(0.1, 0.6, 1.3), name='key')
    R.light('AREA', (2.0, 2.4, 2.4), 90, (0.78, 0.86, 1.0), size=1.2, target=(0.1, 0.8, 1.5), name='rim')
    cam = R.camera(50, 2.8)
    R.cam_path(cam, [(0, (-0.25, -2.25, 1.5), (0.1, 0.7, 1.25), 50), (1, (0.25, -2.2, 1.48), (0.12, 0.7, 1.25), 50)], N, shake=0.003, shake_rot=0.15,
               focus=lambda u, loc: (Vector((0.1, 0.9, 1.35)) - loc).length)


# ------------------------------------------------------------------ S06: makro tolok dail + aci sesondol
def dial_png(path):
    from PIL import Image, ImageDraw, ImageFont
    S_ = 1024; im = Image.new('RGB', (S_, S_), (235, 232, 222)); d = ImageDraw.Draw(im); c = S_ / 2
    d.ellipse((10, 10, S_ - 10, S_ - 10), outline=(30, 30, 30), width=12)
    f = ImageFont.truetype(amg1.FONTM, 52)
    for i in range(100):
        a = math.radians(i * 3.6 - 90); r0 = 0.44 * S_ if i % 10 == 0 else (0.455 * S_ if i % 5 == 0 else 0.465 * S_)
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + 0.485 * S_ * math.cos(a), c + 0.485 * S_ * math.sin(a)), fill=(20, 20, 20), width=6 if i % 10 == 0 else 3)
        if i % 10 == 0: d.text((c + 0.37 * S_ * math.cos(a), c + 0.37 * S_ * math.sin(a)), str(i if i <= 50 else 100 - i), font=f, fill=(20, 20, 20), anchor='mm')
    d.text((c, c + 0.2 * S_), '0.01 mm', font=ImageFont.truetype(amg1.FONTM, 40), fill=(60, 60, 60), anchor='mm')
    im.save(path); return path


def S06(N):
    """'kerja diorang… buat engine kereta lumba lah' — makro: aci sesondol atas blok-V, tolok dail menyentuh sesondol; tangan memusing aci, jarum bergerak."""
    shop_base(0.5)
    top = R.pbr('benchtop', 'wood_table_worn', scale=1.0, rough_mul=0.9, box=True)
    R.box('btop', (0, 0.2, 0.88), (1.6, 0.8, 0.05), top)
    plate = R.mat('plate', (0.06, 0.06, 0.065), 0.35, noise_bump=0.3)
    R.box('surfplate', (0, 0.12, 0.93), (0.7, 0.36, 0.05), plate, bevel=0.004)
    steel = R.mat('camsteel', (0.6, 0.6, 0.58), 0.22, metal=1.0, noise_bump=0.3, aniso=0.4)
    z = 1.02
    for x in (-0.22, 0.22):   # blok-V
        R.box('vblock', (x, 0.12, 0.98), (0.05, 0.08, 0.05), R.mat('vb', (0.3, 0.3, 0.3), 0.3, metal=1.0), bevel=0.003)
    cam_root = bpy.data.objects.new('camshaft', None); bpy.context.scene.collection.objects.link(cam_root); cam_root.location = (0, 0.12, z)
    R.cyl('shaft', (0, 0, 0), 0.012, 0.62, steel, verts=32, rot=(0, math.pi / 2, 0)).parent = cam_root
    lobes = []
    for i in range(6):
        x = -0.2 + i * 0.08; ph = i * math.pi / 3
        o = R.cyl('lobe', (x, 0.007 * math.cos(ph), 0.007 * math.sin(ph)), 0.019, 0.014, steel, verts=48, rot=(0, math.pi / 2, 0)); o.parent = cam_root; lobes.append(ph)
        R.cyl('journal', (x + 0.04, 0, 0), 0.016, 0.018, steel, verts=32, rot=(0, math.pi / 2, 0)).parent = cam_root
    R.cyl('gear', (0.33, 0, 0), 0.045, 0.015, R.mat('gearm', (0.5, 0.45, 0.38), 0.35, metal=1.0, noise_bump=0.5), verts=48, rot=(0, math.pi / 2, 0)).parent = cam_root
    # tolok dail di atas sesondol ke-3 (x=-0.04)
    gx = 0.12
    gm = R.mat('gaugebody', (0.8, 0.8, 0.79), 0.15, metal=1.0)
    gauge = bpy.data.objects.new('gauge', None); bpy.context.scene.collection.objects.link(gauge); gauge.location = (gx, 0.08, z + 0.085)
    gauge.rotation_euler = (math.radians(70), 0, 0)
    R.cyl('gbody', (0, 0, 0), 0.03, 0.016, gm, verts=48).parent = gauge
    face = R.cyl('gface', (0, 0, 0.0085), 0.027, 0.001, None, verts=48); face.parent = gauge
    fm = bpy.data.materials.new('dial'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(dial_png(os.path.join(SCR, 'dial.png')))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.054, 1 / 0.054, 1); mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0]); nt.links.new(it.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.3; b.inputs['Coat Weight'].default_value = 1.0
    R.assign(face, fm)
    needle_piv = bpy.data.objects.new('needle', None); bpy.context.scene.collection.objects.link(needle_piv); needle_piv.parent = gauge; needle_piv.location = (0, 0, 0.0105)
    R.box('needle', (0, 0.01, 0), (0.0012, 0.022, 0.0006), R.mat('needlem', (0.7, 0.03, 0.02), 0.3)).parent = needle_piv
    R.cyl('ncap', (0, 0, 0.0108), 0.0025, 0.002, gm, verts=16).parent = gauge
    R.cyl('stem', (gx, 0.12, z + 0.045), 0.0025, 0.05, gm, verts=16)
    # lengan + tapak magnet
    R.box('magbase', (gx - 0.16, -0.02, 0.985), (0.06, 0.05, 0.06), R.mat('mag', (0.03, 0.03, 0.03), 0.4), bevel=0.004)
    arm = R.mat('arm', (0.7, 0.7, 0.7), 0.2, metal=1.0)
    R.cyl('rod1', (gx - 0.16, -0.02, 1.06), 0.005, 0.1, arm, verts=16)
    amg1.tube('rod2', [(gx - 0.16, -0.02, 1.1), (gx - 0.08, 0.03, 1.115), (gx - 0.02, 0.07, z + 0.09)], 0.004, arm)
    # tangan memusing aci: pusingan perlahan -> jarum ikut angkat sesondol
    rot = lambda t: math.radians(-20 + 75 * (1 - math.cos(min(1.0, t / 2.6) * math.pi)) / 2)
    for f in range(1, N + 1):
        t = (f - 1) / FPS; a = rot(t)
        cam_root.rotation_euler = (a, 0, 0); cam_root.keyframe_insert('rotation_euler', frame=f)
        lift = 0.007 * math.cos(lobes[4] - a + math.pi / 2)                        # angkat sesondol ke-5 (ikut fasa)
        needle_piv.rotation_euler = (0, 0, math.radians(-150 * lift / 0.007)); needle_piv.keyframe_insert('rotation_euler', frame=f)
    m = man('melcher', (0.55, 0.66, 0), 25, N, seed=2)
    bpy.context.view_layer.update()
    grip = bpy.data.objects.new('gripT', None); bpy.context.scene.collection.objects.link(grip); grip.parent = cam_root; grip.location = (0.33, 0.0, 0.045)
    ik = m.pose.bones['lowerarm02.R'].constraints.new('IK'); ik.target = grip; ik.chain_count = 4
    pole = bpy.data.objects.new('pole', None); bpy.context.scene.collection.objects.link(pole); pole.location = (0.9, 0.5, 0.7); ik.pole_target = pole; ik.pole_angle = math.radians(-90)
    for i in (2, 3, 4, 5):
        for j, k in ((1, 1.0), (2, 1.2), (3, 0.8)):
            pb = m.pose.bones[f'finger{i}-{j}.R']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(55 * k), 0, 0); pb.keyframe_insert('rotation_euler', frame=1)
    L.fingers(m, 'R', N, FPS, curl=55, seed=20, amp=4)
    tML = ik_hand(m, 'L', (0.48, 0.3, 0.93), (1.2, 0.9, 0.7), curl=20)
    L.move(tML, [(0, (0.48, 0.3, 0.925)), (2.9, (0.46, 0.29, 0.925))], N, FPS, jitter=0.002, seed=21)
    g0 = L.aim((0.55, 0.66), 25, (gx, 0.08, z + 0.09)); h0 = L.aim((0.55, 0.66), 25, (0.33, 0.12, z + 0.04))
    L.body(m, N, FPS, seed=2, lean=24, looks=[(0, g0), (1.2, g0), (1.5, h0), (1.9, h0), (2.2, g0)], nods=[(2.4, 3)], sway=0.008)
    R.light('SPOT', (-0.4, -0.5, 1.6), 60, (1.0, 0.84, 0.62), size=0.2, target=(0, 0.1, 1.0), spot=50, blend=0.7, name='benchlamp')
    R.light('AREA', (0.8, 1.2, 1.6), 30, (0.75, 0.85, 1.0), size=1.0, target=(0, 0.1, 1.0), name='window')
    cam = R.camera(85, 2.8)
    R.cam_path(cam, [(0, (0.17, -0.5, 1.17), (0.2, 0.1, 1.05), 38), (1, (0.23, -0.48, 1.16), (0.23, 0.1, 1.05), 38)], N, shake=0.0012, shake_rot=0.06,
               focus=lambda u, loc: (Vector(R._lerp((gx, 0.08, z + 0.09), (0.33, 0.12, z + 0.04), R._smooth((u - 0.45) / 0.4))) - loc).length)


# ================================================================== BAHAGIAN 2 (syot 07–11, 20.80–40.88 s)
def shop_evening(hdri_s=0.4):
    shop_base(hdri_s)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.2; sun.color = (1.0, 0.62, 0.35); sun.angle = math.radians(1.5)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(74), 0, math.radians(-128))
    return so


def S07A(N):
    """'tapi satu masa tu, Mercedes decide tak nak masuk lumba dah' — M berhenti, turunkan sepana, pandang A; A geleng perlahan, tunduk kecewa."""
    sid = 'S07A'; shop_evening(0.25)
    amg1.engine((0, 0, 0.72)); amg1.bench((0.6, 1.9, 0))
    A, M_ = ((-0.78, 0.22), 62), ((0.82, 0.12), -66)
    a = man('aufrecht', (*A[0], 0), A[1], N, seed=1); m = man('melcher', (*M_[0], 0), M_[1], N, seed=2)
    bpy.context.view_layer.update()
    rest = L.wrist_pos(m, 'R')
    tR = ik_hand(m, 'R', (0.36, -0.03, 1.33), (1.2, -0.6, 0.8), curl=60)
    wr_root, _ = R.import_model('combination_wrench', loc=(0, 0, 0)); wr_root.parent = tR; wr_root.location = (0.0, 0.0, -0.01); wr_root.rotation_euler = (0, 0, math.radians(-30))
    L.move(tR, [(0, (0.36, -0.03, 1.33)), (0.35, (0.38, -0.03, 1.34)), (0.75, (0.45, -0.1, 1.2)), (1.4, (rest.x - 0.05, rest.y - 0.08, rest.z + 0.12)), (3.8, (rest.x - 0.04, rest.y - 0.08, rest.z + 0.1))],
           N, FPS, jitter=0.003, seed=3)
    L.fingers(m, 'R', N, FPS, curl=60, seed=4, amp=4)
    eng = (0, 0, 1.25); ya, ym = L.aim(*A, eng), L.aim(*M_, eng)
    toM, toA = L.aim(*A, (M_[0][0], M_[0][1], 1.6)), L.aim(*M_, (A[0][0], A[0][1], 1.6))
    shake = [(0, ya), (0.5, toM), (1.5, toM), (1.7, (toM[0] - 7, toM[1] + 3)), (1.95, (toM[0] + 6, toM[1] + 3)), (2.2, (toM[0] - 5, toM[1] + 4)), (2.45, (toM[0] + 2, toM[1] + 5)),
             (3.0, (ya[0] - 15, ya[1] + 12))]
    L.body(a, N, FPS, seed=1, lean=[(0, (5,)), (2.6, (5,)), (3.3, (12,))], looks=shake, shifts=[(0.4, -1), (2.8, 1)])
    L.arm_idle(a, 'R', N, FPS, seed=5, keys=[(0, (0, 0, 0)), (2.6, (0, 0, 0)), (3.2, (-12, 0, 18))]); L.arm_idle(a, 'L', N, FPS, seed=6, keys=[(0, (0, 0, 0)), (2.7, (0, 0, 0)), (3.3, (-12, 0, -18))])
    L.fingers(a, 'R', N, FPS, curl=15, seed=7); L.fingers(a, 'L', N, FPS, curl=15, seed=8)
    L.body(m, N, FPS, seed=2, lean=[(0, (14,)), (0.6, (14,)), (1.2, (4,))], looks=[(0, ym), (0.6, ym), (1.0, toA), (3.8, toA)], shifts=[(1.3, 1)])
    L.arm_idle(m, 'L', N, FPS, seed=9)
    amg1.hang_lamp((0.0, 0.1, 2.5), energy=420, cone=85)
    R.light('AREA', (-2.4, -2.2, 2.4), 80, (1.0, 0.85, 0.7), size=1.6, target=(0, 0, 1.2), name='key')
    R.light('AREA', (2.6, 2.0, 2.6), 70, (0.78, 0.86, 1.0), size=1.2, target=(0, 0, 1.4), name='rim')
    amg1.haze((0, 0, 1.6), (9, 9, 3.4), density=0.016, col=(1.0, 0.85, 0.7))
    cam = R.camera(35, 2.8)
    R.cam_path(cam, [(0, (0.05, -2.7, 1.38), (0.0, 0.15, 1.3), 35), (1, (0.0, -2.35, 1.36), (0.0, 0.15, 1.32), 35)], N, shake=0.003, shake_rot=0.15,
               focus=lambda u, loc: (Vector((0, 0.15, 1.4)) - loc).length)


def tool_chest(loc, rotz, open_keys, N):
    """kabinet alat merah 5 laci; laci atas beranimasi (open_keys [(t,(buka_m,))]); pulang (root, laci, titik pemegang dunia)"""
    red = R.mat('chestred', (0.32, 0.018, 0.016), 0.38, metal=0.2, coat=0.6, coat_rough=0.15, noise_bump=0.4)
    chrome = R.mat('chestchr', (0.85, 0.85, 0.85), 0.15, metal=1.0); dark = R.mat('chestin', (0.03, 0.03, 0.03), 0.6)
    root = bpy.data.objects.new('chest', None); bpy.context.scene.collection.objects.link(root); root.location = loc; root.rotation_euler = (0, 0, math.radians(rotz))
    R.box('chestbody', (0, 0, 0.47), (0.72, 0.46, 0.9), red, bevel=0.01).parent = root
    R.box('chesttop', (0, 0, 0.935), (0.74, 0.48, 0.03), R.mat('rubbermat', (0.02, 0.02, 0.02), 0.8, noise_bump=0.5), bevel=0.005).parent = root
    for i in range(4):
        z = 0.12 + i * 0.17
        R.box('dfront', (0, -0.232, z), (0.68, 0.01, 0.15), red, bevel=0.004).parent = root
        R.box('dhandle', (0, -0.245, z + 0.05), (0.5, 0.015, 0.018), chrome, bevel=0.004).parent = root
    dr = bpy.data.objects.new('drawer', None); bpy.context.scene.collection.objects.link(dr); dr.parent = root
    R.box('dtfront', (0, -0.232, 0.81), (0.68, 0.01, 0.11), red, bevel=0.004).parent = dr
    R.box('dthandle', (0, -0.245, 0.845), (0.5, 0.015, 0.018), chrome, bevel=0.004).parent = dr
    R.box('dtray', (0, -0.0, 0.79), (0.66, 0.44, 0.005), dark).parent = dr
    for sx in (-0.33, 0.33): R.box('dside', (sx, 0, 0.82), (0.005, 0.44, 0.06), red).parent = dr
    w, _ = R.import_model('combination_wrench', loc=(0, 0, 0)); w.parent = dr; w.location = (-0.1, -0.12, 0.795); w.rotation_euler = (0, 0, math.radians(8))
    w2, _ = R.import_model('screwdriver', loc=(0, 0, 0)); w2.parent = dr; w2.location = (0.12, -0.1, 0.795); w2.rotation_euler = (0, 0, math.radians(-80))
    for k in range(5): R.cyl('sock', (-0.2 + k * 0.045, 0.05, 0.81), 0.012 + k * 0.002, 0.03, chrome, verts=20).parent = dr
    for f in range(1, N + 1, 1):
        dr.location = (0, -track_val(open_keys, (f - 1) / FPS), 0); dr.keyframe_insert('location', frame=f)
    return root, dr


def track_val(keys, t): return L.track(keys, t)[0]


def S07B(N):
    """'so projek tu kena STOP, macam tu je' — tangan menolak laci alat tertutup; lampu atas dipadam pada 'stop'."""
    sid = 'S07B'
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35, tint=(0.6, 0.58, 0.55)))
    R.hdri('machine_shop_02', strength=0.05, rotz=math.radians(120), visible=True)
    root, dr = tool_chest((0, 0, 0), 0, [(0, (0.26,)), (0.25, (0.26,)), (0.75, (0.0,))], N)
    m = man('melcher', (0.42, -0.75, 0), 210, N, seed=2)
    bpy.context.view_layer.update()
    h = bpy.data.objects.new('hT', None); bpy.context.scene.collection.objects.link(h); h.parent = dr; h.location = (0.05, -0.27, 0.86)
    ik = m.pose.bones['lowerarm02.R'].constraints.new('IK'); ik.target = h; ik.chain_count = 4
    pole = bpy.data.objects.new('pole', None); bpy.context.scene.collection.objects.link(pole); pole.location = (0.9, -1.2, 0.8); ik.pole_target = pole; ik.pole_angle = math.radians(-90)
    L.fingers(m, 'R', N, FPS, curl=35, seed=4, amp=4)
    L.body(m, N, FPS, seed=2, lean=[(0, (16,)), (0.8, (16,)), (1.4, (8,))], looks=[(0, (5, 28)), (0.9, (5, 26)), (1.25, (0, -5)), (2.9, (-4, -3))], shifts=[(0.5, 1)])
    L.arm_idle(m, 'L', N, FPS, seed=9)
    lamp, sp, bulb = amg1.hang_lamp((0.05, -0.3, 2.05), energy=1100, cone=75)
    sp2 = R.light('SPOT', (0.05, -0.3, 1.9), 900, (1.0, 0.78, 0.5), size=0.1, spot=80, blend=0.6, name='lamp2', rot=(0, 0, 0))
    amg1.lamp_off(sp, bulb, fr(sid, 25.66))
    e2 = sp2.data.energy; f0 = fr(sid, 25.66)
    for ff, k in ((1, 1), (f0 - 1, 1), (f0, 0.15), (f0 + 1, 0.8), (f0 + 2, 0.0)): sp2.data.energy = e2 * k; sp2.data.keyframe_insert('energy', frame=ff)
    R.light('AREA', (-1.8, 1.5, 2.2), 14, (0.45, 0.58, 1.0), size=2.0, target=(0, 0, 0.9), name='window')
    amg1.haze((0, 0, 1.2), (5, 5, 2.6), density=0.03)
    cam = R.camera(40, 2.4)
    R.cam_path(cam, [(0, (-0.9, -1.1, 1.18), (0.08, -0.35, 0.92), 35), (1, (-0.82, -1.02, 1.17), (0.08, -0.35, 0.94), 35)], N, shake=0.003, shake_rot=0.15,
               focus=lambda u, loc: (Vector((0.05, -0.3, 0.85)) - loc).length)


def clock_png(path):
    from PIL import Image, ImageDraw, ImageFont
    S_ = 1024; im = Image.new('RGB', (S_, S_), (236, 232, 220)); d = ImageDraw.Draw(im); c = S_ / 2
    f = ImageFont.truetype(amg1.FONTM, 96)
    for i in range(60):
        a = math.radians(i * 6 - 90); r0 = 0.40 * S_ if i % 5 == 0 else 0.445 * S_
        d.line((c + r0 * math.cos(a), c + r0 * math.sin(a), c + 0.47 * S_ * math.cos(a), c + 0.47 * S_ * math.sin(a)), fill=(25, 25, 25), width=16 if i % 5 == 0 else 5)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90); d.text((c + 0.32 * S_ * math.cos(a), c + 0.32 * S_ * math.sin(a)), str(h), font=f, fill=(25, 25, 25), anchor='mm')
    im.save(path); return path


def S08A(N):
    """'kalau saya lah kan, saya okey je' — jam dinding bengkel, cahaya petang senget; jarum saat sampai 5:00, jarum minit melompat."""
    wall = R.pbr('wall', 'painted_plaster_wall', scale=0.5, tint=(0.72, 0.7, 0.62))
    R.box('wall', (0, 0.05, 1.5), (6, 0.1, 4), wall)
    dark_world((0.02, 0.018, 0.015))
    clk = bpy.data.objects.new('clock', None); bpy.context.scene.collection.objects.link(clk); clk.location = (0, -0.02, 2.0)
    rim = R.cyl('rim', (0, -0.02, 0), 0.19, 0.05, R.mat('clkrim', (0.05, 0.05, 0.05), 0.35, metal=0.6), verts=64, bevel=0.01, rot=(math.pi / 2, 0, 0)); rim.parent = clk
    face = R.cyl('face', (0, -0.046, 0), 0.172, 0.002, None, verts=64, rot=(math.pi / 2, 0, 0)); face.parent = clk
    fm = bpy.data.materials.new('clkface'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(clock_png(os.path.join(SCR, 'clock.png')))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.344, 1 / 0.344, 1); mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    mp.inputs['Rotation'].default_value = (0, 0, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0]); nt.links.new(it.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.5
    R.assign(face, fm)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.175, depth=0.004, location=(0, -0.068, 0), rotation=(math.pi / 2, 0, 0)); gl = bpy.context.object
    R.assign(gl, R.mat('clkglass', (1, 1, 1), 0.02, trans=1.0, ior=1.45)); gl.parent = clk
    gl.visible_shadow = False; gl.visible_diffuse = False; gl.visible_transmission = False   # kaca hanya pantulan, tak gelapkan muka jam
    blk = R.mat('hands', (0.02, 0.02, 0.02), 0.4); redm = R.mat('sechand', (0.6, 0.02, 0.02), 0.4)
    def hand(name, length, width, m, dy):
        piv = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(piv); piv.parent = clk; piv.location = (0, dy, 0)
        R.box(name + 'm', (0, 0, length / 2 - 0.02), (width, 0.002, length), m).parent = piv; return piv
    hh, mh, sh = hand('hh', 0.1, 0.012, blk, -0.05), hand('mh', 0.145, 0.008, blk, -0.053), hand('sh', 0.155, 0.003, redm, -0.056)
    R.cyl('cap', (0, -0.058, 0), 0.008, 0.004, redm, verts=16, rot=(math.pi / 2, 0, 0)).parent = clk
    # masa: 16:59:58.5 pada t=0; detik setiap saat (lompat + lantun kecil)
    for f in range(1, N + 1):
        t = (f - 1) / FPS; s_ = 58.5 + t; whole = math.floor(s_); frac = s_ - whole
        tick = whole + min(1.0, frac / 0.06) + (0.04 * math.sin(min(1, frac / 0.15) * math.pi) if frac < 0.15 else 0)
        sec = tick % 60; mins = 59 + (1 if s_ >= 60 else 0) - (0.0); mins = mins % 60
        hours = 4 + (mins + sec / 60) / 60 if s_ < 60 else 5
        sh.rotation_euler = (0, math.radians(sec * 6), 0); mh.rotation_euler = (0, math.radians((mins if s_ < 60 else 0) * 6), 0); hh.rotation_euler = (0, math.radians(hours * 30), 0)
        for o in (sh, mh, hh): o.keyframe_insert('rotation_euler', frame=f)
    # cahaya matahari petang lalu tingkap (bayang bingkai pada dinding)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.0; sun.color = (1.0, 0.6, 0.32); sun.angle = math.radians(0.8)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (Vector((0.15, 0.05, 1.95)) - Vector((-2.4, -2.6, 3.35))).to_track_quat('-Z', 'Y').to_euler()
    frm = R.mat('winfr', (0.05, 0.04, 0.03), 0.7)
    wx, wy, wz = -1.9, -2.3, 3.1                  # tingkap: bayangnya jatuh sekitar jam
    for dx in (-0.6, 0.0, 0.6): R.box('wbar', (wx + dx, wy, wz), (0.06, 0.06, 1.6), frm)
    for dz in (-0.6, 0.0, 0.6): R.box('wbar2', (wx, wy, wz + dz), (1.3, 0.06, 0.06), frm)
    R.box('wallT', (wx, wy, wz + 1.8), (4, 0.1, 2.0), frm); R.box('wallB', (wx, wy, wz - 1.8), (4, 0.1, 2.0), frm)
    R.box('wallW', (wx - 1.65, wy, wz), (2, 0.1, 1.6), frm); R.box('wallE', (wx + 1.65, wy, wz), (2, 0.1, 1.6), frm)
    R.light('SPOT', (-1.4, -1.6, 2.9), 160, (1.0, 0.62, 0.35), size=0.02, target=(0, 0, 2.0), spot=16, blend=0.35, name='beam')
    R.light('AREA', (0.6, -2.0, 1.4), 14, (0.6, 0.7, 0.9), size=2.0, target=(0, 0, 2.0), name='fill')
    amg1.haze((0, -1, 2.0), (6, 3, 4), density=0.02, col=(1.0, 0.85, 0.7))
    cam = R.camera(50, 2.8)
    R.cam_path(cam, [(0, (0.28, -1.55, 1.78), (0.0, 0, 1.97), 50), (1, (0.22, -1.25, 1.82), (0.0, 0, 1.98), 50)], N, shake=0.0015, shake_rot=0.08,
               focus=lambda u, loc: (Vector((0, -0.06, 2.0)) - loc).length)


def slip_png(path):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (600, 300), (238, 235, 225)); d = ImageDraw.Draw(im)
    for y in range(40, 280, 34):
        d.rectangle((30, y, 30 + (200 if y % 68 else 330), y + 10), fill=(150, 148, 140)); d.rectangle((400, y, 560, y + 10), fill=(185, 182, 175))
    d.line((20, 20, 580, 20), fill=(90, 90, 90), width=3); im.save(path); return path


def S08B(N):
    """'gaji masuk juga hujung bulan' — sampul gaji coklat + syiling atas meja kerja (tiada angka), cahaya petang, kamera meluncur."""
    top = R.pbr('table', 'wood_table_worn', scale=1.2, rough_mul=0.9, box=True, tint=(0.7, 0.62, 0.55))
    R.box('table', (0, 0, 0.74), (2.0, 1.2, 0.05), top)
    dark_world((0.01, 0.008, 0.006))
    kraft = R.mat('kraft', (0.42, 0.28, 0.15), 0.75, noise_bump=0.4, noise_scale=200)
    env = R.box('env', (0.0, 0.02, 0.7665), (0.23, 0.12, 0.003), kraft, bevel=0.001); env.rotation_euler = (0, 0, math.radians(-8))
    flap = R.box('flap', (0.0, 0.065, 0.769), (0.225, 0.04, 0.001), R.mat('kraft2', (0.36, 0.23, 0.12), 0.75, noise_bump=0.4)); flap.rotation_euler = (math.radians(2), 0, math.radians(-8))
    sl = amg1.paper('slip', (0.025, 0.0, 0.7690), (0.1, 0.05), slip_png(os.path.join(SCR, 'slip.png')), rotz=math.radians(-8))
    silver = R.mat('coin', (0.75, 0.74, 0.72), 0.25, metal=1.0, noise_bump=0.4); bronze = R.mat('coinb', (0.6, 0.36, 0.2), 0.3, metal=1.0, noise_bump=0.4)
    rnd = random.Random(3)
    for k in range(7):
        R.cyl('coin', (0.16 + rnd.uniform(-0.04, 0.05), -0.06 + rnd.uniform(-0.04, 0.04), 0.7665 + 0.002 * (k % 3)), rnd.choice((0.012, 0.0125, 0.0105)), 0.002, rnd.choice((silver, bronze)), verts=32)
    R.import_model('pocket_watch', loc=(-0.2, -0.05, 0.765), rotz=math.radians(40))
    R.import_model('round_spectacles', loc=(-0.12, 0.12, 0.765), rotz=math.radians(-20))
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 6.5; sun.color = (1.0, 0.6, 0.33); sun.angle = math.radians(1.0)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(72), 0, math.radians(-60))
    R.light('AREA', (-0.8, 0.8, 1.5), 14, (0.6, 0.7, 0.9), size=1.5, target=(0, 0, 0.76), name='fill')
    cam = R.camera(50, 2.2)
    R.cam_path(cam, [(0, (-0.18, -0.42, 1.0), (0.0, 0.0, 0.77), 50), (1, (0.12, -0.42, 0.98), (0.06, 0.0, 0.77), 50)], N, shake=0.001, shake_rot=0.06,
               focus=lambda u, loc: (Vector((0.02, 0.01, 0.77)) - loc).length)


def toolbox(loc):
    red = R.mat('tbred', (0.3, 0.02, 0.015), 0.4, metal=0.3, coat=0.5, noise_bump=0.4); chrome = R.mat('tbchr', (0.8, 0.8, 0.8), 0.2, metal=1.0)
    root = bpy.data.objects.new('toolbox', None); bpy.context.scene.collection.objects.link(root); root.location = loc
    R.box('tbbody', (0, 0, -0.2), (0.46, 0.2, 0.2), red, bevel=0.01).parent = root
    R.box('tblid', (0, 0, -0.09), (0.47, 0.21, 0.025), red, bevel=0.008).parent = root
    amg1.tube('tbhandle', [(-0.1, 0, -0.08), (-0.09, 0, -0.01), (0.09, 0, -0.01), (0.1, 0, -0.08)], 0.008, chrome).parent = root
    return root                                  # asal = pemegang (atas)


def S09(N):
    """'tapi dia orang berdua ni, sayang gila dengan engine tu' — selepas waktu kerja: dua lelaki menuju pintu, toleh ke enjin di bawah satu lampu;
    M angkat peti alat. Enjin kabur di latar depan; fokus beralih ke mereka."""
    sid = 'S09'
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35, tint=(0.5, 0.48, 0.45)))
    R.hdri('machine_shop_02', strength=0.08, rotz=math.radians(200), visible=True)
    amg1.engine((-1.0, -0.35, 0.72))
    lamp, sp, bulb = amg1.hang_lamp((-1.0, -0.25, 2.2), energy=600, cone=70)
    door = R.mat('doorglow', (0.5, 0.6, 0.85), 0.5, emit=2.5, emit_col=(0.5, 0.62, 0.9))
    R.box('doorway', (3.3, 2.2, 1.2), (0.05, 1.4, 2.4), door)
    R.light('AREA', (3.1, 2.2, 1.3), 160, (0.55, 0.68, 1.0), size=1.6, target=(1.5, 1.2, 1.2), name='doorL')
    wallm = R.pbr('wallm', 'concrete_block_wall', scale=0.35, tint=(0.35, 0.35, 0.35))
    R.box('wallR1', (3.35, 0.3, 1.5), (0.1, 2.4, 3.0), wallm); R.box('wallR2', (3.35, 4.1, 1.5), (0.1, 2.4, 3.0), wallm); R.box('wallR3', (3.35, 2.2, 2.75), (0.1, 1.4, 0.5), wallm)
    A, M_ = ((1.25, 1.55), 75), ((1.85, 1.05), 80)
    a = man('aufrecht', (*A[0], 0), A[1], N, seed=1); m = man('melcher', (*M_[0], 0), M_[1], N, seed=2)
    bpy.context.view_layer.update()
    eng = (-1.0, -0.35, 1.2); ea, em = L.aim(*A, eng), L.aim(*M_, eng)
    clamp = lambda v: (max(-115, min(115, v[0])), v[1] * 0.5)
    ea, em = clamp(ea), clamp(em)
    L.body(a, N, FPS, seed=1, lean=3, looks=[(0, (0, -2)), (0.25, (0, -2)), (0.95, ea), (3.5, (ea[0] * 0.95, ea[1]))], shifts=[(0.2, 1), (2.2, -1)], sway=0.016)
    L.arm_idle(a, 'R', N, FPS, seed=5); L.arm_idle(a, 'L', N, FPS, seed=6); L.fingers(a, 'R', N, FPS, curl=20, seed=7); L.fingers(a, 'L', N, FPS, curl=20, seed=8)
    # M: toleh, kemudian tunduk angkat peti alat dari peti kayu di sisinya
    R.import_model('wooden_crate_02', loc=(2.05, 0.55, 0), rotz=math.radians(10))
    bpy.context.view_layer.update()
    crate_top = max((o.matrix_world @ Vector(c)).z for o in bpy.data.objects if o.name.startswith('wooden_crate') and o.type == 'MESH' for c in o.bound_box)
    handle = Vector((2.0, 0.62, crate_top + 0.22))
    tb = toolbox(tuple(handle))
    rest = L.wrist_pos(m, 'R')
    tR = ik_hand(m, 'R', tuple(rest), (2.4, -0.3, 0.6), curl=25)
    hk = [(0, tuple(rest)), (2.05, tuple(rest)), (2.55, tuple(handle + Vector((0, 0, 0.02)))), (2.75, tuple(handle + Vector((0, 0, 0.02)))),
          (3.3, tuple(Vector(rest) + Vector((0.02, -0.02, 0.06))))]
    L.move(tR, hk, N, FPS, jitter=0.003, seed=3, step=1)
    L.move(tb, [(0, tuple(handle)), (2.75, tuple(handle)), (3.3, tuple(Vector(rest) + Vector((0.02, -0.02, 0.04))))], N, FPS, jitter=0.002, seed=3, step=1)
    L.fingers(m, 'R', N, FPS, seed=4, keys=[(0, (20,)), (2.5, (20,)), (2.7, (70,))])
    L.body(m, N, FPS, seed=2, lean=[(0, (2,)), (2.0, (2,)), (2.5, (28,)), (2.8, (28,)), (3.3, (6,))],
           looks=[(0, (0, 0)), (0.45, (0, 0)), (1.15, em), (1.95, em), (2.35, (-20, 35)), (2.8, (-20, 35)), (3.3, (em[0] * 0.5, 5))], shifts=[(0.5, -1), (2.9, 1)], sway=0.016)
    L.arm_idle(m, 'L', N, FPS, seed=9); L.fingers(m, 'L', N, FPS, curl=20, seed=10)
    amg1.haze((0.5, 0.5, 1.4), (7, 7, 2.8), density=0.022, col=(1.0, 0.9, 0.8))
    cam = R.camera(40, 2.0)
    R.cam_path(cam, [(0, (-1.55, -2.25, 1.12), (1.4, 1.2, 1.35), 40), (1, (-1.4, -2.1, 1.12), (1.45, 1.15, 1.32), 40)], N, shake=0.002, shake_rot=0.12,
               focus=lambda u, loc: (Vector(R._lerp((-1.0, -0.35, 1.2), (1.5, 1.3, 1.5), R._smooth((u - 0.05) / 0.25))) - loc).length)


def S10(N):
    """'so siang kerja macam biasa, balik kerja' — selang masa: pintu besar bengkel, cahaya siang -> senja -> malam; pintu gelangsar ditutup (lap ke hitam)."""
    sid = 'S10'
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35, tint=(0.55, 0.52, 0.5)))
    R.box('yard', (0, 12, -0.04), (30, 18, 0.1), R.pbr('yard', 'asphalt_02', scale=0.3))
    w = R.hdri('autumn_field', strength=1.0, rotz=math.radians(40), visible=True); nt = w.node_tree
    bg = nt.nodes['Background']; env = [n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'][0]
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
    nt.links.new(env.outputs[0], mix.inputs[6]); nt.links.new(mix.outputs[2], bg.inputs['Color'])
    wallm = R.pbr('wallm', 'concrete_block_wall', scale=0.35, tint=(0.45, 0.45, 0.45))
    R.box('wL', (-2.4, 3.0, 1.9), (2.4, 0.2, 3.8), wallm); R.box('wR', (2.4, 3.0, 1.9), (2.4, 0.2, 3.8), wallm); R.box('wT', (0, 3.0, 3.4), (2.4, 0.2, 0.8), wallm)
    R.box('ceil', (0, 0, 3.85), (8, 8, 0.1), R.mat('ceil', (0.05, 0.05, 0.05), 0.9))
    R.box('wSideL', (-3.6, 0, 1.9), (0.2, 6, 3.8), wallm)
    amg1.engine((-1.5, 0.6, 0.72)); amg1.bench((1.6, 2.4, 0))
    # pintu gelangsar besi beralur: tertutup dari kiri
    corr = R.pbr('corr', 'metal_plate', scale=1.0, tint=(0.35, 0.37, 0.38), box=True)
    door = R.box('door', (0, 0, 0), (2.5, 0.06, 3.0), corr, bevel=0.01)
    t0, t1 = lt(sid, 37.25), lt(sid, 38.05)
    for f in range(1, N + 1):
        t = (f - 1) / FPS; u = L.ease((t - t0) / (t1 - t0))
        door.location = (-2.6 + 2.6 * u, 2.82, 1.5); door.keyframe_insert('location', frame=f)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(1.0)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so)
    # lengkung hari: siang (0) -> petang (1.0) -> senja (1.7) -> malam (2.2)
    kk = [(0, (1.0, 1.0, 0.98, 6.0, 48, 1.0)), (1.0, (1.0, 0.8, 0.55, 5.0, 22, 0.75)), (1.7, (1.0, 0.45, 0.2, 2.5, 6, 0.35)), (2.2, (0.3, 0.4, 0.8, 0.0, -4, 0.05)), (3.1, (0.3, 0.4, 0.8, 0.0, -6, 0.03))]
    for f in range(1, N + 1):
        t = (f - 1) / FPS; r, g, b, e, el, ws = L.track(kk, t)
        sun.color = (r, g, b); sun.energy = max(0.0, e); sun.keyframe_insert('color', frame=f); sun.keyframe_insert('energy', frame=f)
        so.rotation_euler = (math.radians(90 - el), 0, math.radians(180 + 25 - 30 * t)); so.keyframe_insert('rotation_euler', frame=f)
        bg.inputs['Strength'].default_value = ws; bg.inputs['Strength'].keyframe_insert('default_value', frame=f)
        tint = (r * 0.5 + 0.5, g * 0.5 + 0.5, b * 0.5 + 0.5, 1) if t < 1.9 else (0.35, 0.45, 0.85, 1)
        mix.inputs[7].default_value = tint; mix.inputs[7].keyframe_insert('default_value', frame=f)
    # lampu dalam menyala bila gelap
    lamp, sp, bulb = amg1.hang_lamp((-1.5, 0.7, 2.6), energy=900, cone=85)
    e0 = sp.data.energy; em = bulb.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; m0 = em.default_value
    for ff, k in ((1, 0), (fr(sid, 37.0) - 1, 0), (fr(sid, 37.0), 0.6), (fr(sid, 37.0) + 1, 0.1), (fr(sid, 37.0) + 3, 1.0)):
        sp.data.energy = e0 * k; sp.data.keyframe_insert('energy', frame=ff); em.default_value = m0 * k; em.keyframe_insert('default_value', frame=ff)
    amg1.haze((0, 1, 1.8), (8, 6, 3.6), density=0.01)
    cam = R.camera(28, 4.0)
    R.cam_path(cam, [(0, (0.4, -3.3, 1.55), (0.0, 3.0, 1.6), 28), (1, (0.3, -2.8, 1.5), (0.0, 3.0, 1.6), 28)], N, shake=0.001, shake_rot=0.05,
               focus=lambda u, loc: (Vector((0, 2.9, 1.5)) - loc).length)


def S11(N):
    """'turun basement rumah si Aufrecht, sambung buat sendiri' — kamera turun tangga; M dengan ratchet di enjin (dari ujian T1), A di meja dengan lampu meja."""
    import amgtest as AT
    AT.FPS = FPS; R.FPS = FPS
    sid = 'S11'
    AT.basement()
    ez = 0.45; amg1.engine((0, 0, ez))
    bolt = (0.055, 0.1, ez + 0.547); piv, grip, wr = AT.ratchet_rig(bolt, 0)
    def ang(t):
        cyc = 0.62; u = ((t + 0.2) % cyc) / cyc
        a = (u / 0.58) if u < 0.58 else (1 - (u - 0.58) / 0.42); a = a * a * (3 - 2 * a); return math.radians(-16 + 30 * a)
    for f in range(1, N + 1):
        piv.rotation_euler = (0, 0, -ang((f - 1) / FPS)); piv.keyframe_insert('rotation_euler', frame=f)
    m = man('melcher', (0.22, 0.62, 0), 0, N, seed=2)
    bpy.context.view_layer.update()
    tgt = bpy.data.objects.new('handT', None); bpy.context.scene.collection.objects.link(tgt); tgt.parent = grip; tgt.location = (-0.065, 0.0, 0.03)
    ik = m.pose.bones['lowerarm02.R'].constraints.new('IK'); ik.target = tgt; ik.chain_count = 4
    pole = bpy.data.objects.new('pole', None); bpy.context.scene.collection.objects.link(pole); pole.location = (-0.75, 0.9, 0.7); ik.pole_target = pole; ik.pole_angle = math.radians(-90)
    hq = bpy.data.objects.new('handQ', None); bpy.context.scene.collection.objects.link(hq); hq.parent = grip; hq.rotation_euler = PALM_DOWN_R.to_euler()
    cr = m.pose.bones['wrist.R'].constraints.new('COPY_ROTATION'); cr.target = hq
    L.fingers(m, 'R', N, FPS, curl=65, seed=4, amp=3)
    tl = ik_hand(m, 'L', (0.36, 0.12, ez + 0.66), (0.9, 0.9, 0.7), curl=12)
    L.move(tl, [(0, (0.36, 0.12, ez + 0.66)), (2.6, (0.34, 0.13, ez + 0.66))], N, FPS, jitter=0.003, seed=5)
    L.body(m, N, FPS, seed=2, lean=[(t / FPS, (14 + 2.5 * math.sin(ang(t / FPS) * 4),)) for t in range(0, N + 1, 3)], head_pitch=12, looks=[(0, (-6, 18)), (2.6, (-4, 18))], sway=0.008)
    # A: meja + lampu meja, membaca lukisan
    top = R.pbr('desk', 'wood_table_worn', scale=1.0, box=True, tint=(0.6, 0.5, 0.42))
    R.box('desk', (1.45, 0.75, 0.76), (0.6, 1.2, 0.04), top)
    for sy in (0.2, 1.3):
        for sx in (1.2, 1.7): R.box('dleg', (sx, sy, 0.38), (0.04, 0.04, 0.76), top)
    R.import_model('desk_lamp_arm_01', loc=(1.6, 1.2, 0.78), rotz=math.radians(200))
    bp = blueprint_png(os.path.join(SCR, 'blueprint.png'))
    amg1.paper('plan2', (1.45, 0.72, 0.784), (0.42, 0.3), bp, rotz=math.radians(84), curl=0.002)
    a = man('aufrecht', (0.95, 0.7, 0), 90, N, seed=1)
    bpy.context.view_layer.update()
    tAR = ik_hand(a, 'R', (1.36, 0.6, 0.8), (0.9, 0.0, 0.7), curl=20); tAL = ik_hand(a, 'L', (1.36, 0.92, 0.8), (0.9, 1.4, 0.7), curl=20)
    L.move(tAR, [(0, (1.36, 0.58, 0.8)), (1.2, (1.42, 0.62, 0.8)), (1.5, (1.42, 0.62, 0.84)), (1.8, (1.46, 0.66, 0.8)), (2.6, (1.44, 0.64, 0.8))], N, FPS, jitter=0.003, seed=6)
    L.move(tAL, [(0, (1.36, 0.92, 0.8)), (2.6, (1.37, 0.9, 0.8))], N, FPS, jitter=0.002, seed=7)
    L.fingers(a, 'R', N, FPS, curl=20, seed=8); L.fingers(a, 'L', N, FPS, curl=15, seed=9)
    L.body(a, N, FPS, seed=1, lean=24, looks=[(0, L.aim((0.95, 0.7), 90, (1.45, 0.72, 0.78))), (1.6, L.aim((0.95, 0.7), 90, (1.45, 0.64, 0.78)))], sway=0.01, shifts=[(1.0, 1)])
    R.light('SPOT', (1.62, 1.08, 1.15), 45, (1.0, 0.75, 0.45), size=0.05, target=(1.45, 0.72, 0.78), spot=70, blend=0.5, name='desklamp')
    AT.bulb((0.15, 0.05, 2.2), drop=0.62, N=N)
    amg1.haze((0, 0, 1.2), (4.8, 4.2, 2.4), density=0.03, col=(1.0, 0.92, 0.85))
    dark_world((0, 0, 0))
    R.light('AREA', (-1.2, -0.8, 1.2), 14, (1.0, 0.8, 0.6), size=1.2, target=(0, 0.2, 1.2), name='bounce')
    # tangga kayu di kiri, kamera turun
    stp = R.pbr('steps', 'wood_planks_dirt', scale=1.5, tint=(0.4, 0.33, 0.27), box=True)
    for i in range(10):                            # kamera sentiasa di atas anak tangga
        R.box('step', (-2.0, 2.75 - i * 0.24, 2.2 - i * 0.235), (0.8, 0.26, 0.04), stp)
    R.box('stringer', (-2.42, 1.67, 1.12), (0.05, 3.1, 0.2), stp).rotation_euler = (math.radians(44.4), 0, 0)   # di belakang kamera, bukan di depan
    cam = R.camera(28, 2.8)
    R.cam_path(cam, [(0, (-1.95, 1.75, 2.05), (0.3, 0.2, 0.9), 26), (0.55, (-1.85, 0.6, 1.62), (0.4, 0.3, 0.95), 27), (1, (-1.75, 0.0, 1.42), (0.45, 0.35, 0.95), 28)], N,
               shake=0.006, shake_rot=0.35, focus=lambda u, loc: (Vector((0.3, 0.4, 1.0)) - loc).length)


def build(sid):
    R.reset(); bpy.context.scene.render.fps = FPS
    N = nframes(sid); globals()[sid](N); return N


if __name__ == '__main__':
    argv = [a for a in sys.argv if a != '--fps' and not (sys.argv.index(a) > 0 and sys.argv[sys.argv.index(a) - 1] == '--fps')]
    out, w, h, spp = argv[1], int(argv[2]), int(argv[3]), int(argv[4])
    args = argv[5:]; still = None
    if '--still' in args:
        i = args.index('--still'); still = [float(x) for x in args[i + 1].split(',')]; args = args[:i]
    for sid in args:
        N = build(sid)
        d = os.path.join(out, sid); os.makedirs(d, exist_ok=True)
        R.render_setup(w, h, spp, os.path.join(d, '####'), N)
        sc = bpy.context.scene
        if still:
            for f_ in still:
                f = max(1, min(N, round(f_ * (N - 1)) + 1)); sc.frame_set(f)
                sc.render.filepath = os.path.join(d, 'still_%04d' % f); bpy.ops.render.render(write_still=True)
        else:
            sc.frame_start = int(os.environ.get('FSTART', sc.frame_start))
            bpy.ops.render.render(animation=True)
        print('DONE', sid, N, flush=True)
