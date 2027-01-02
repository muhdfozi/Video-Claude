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
import amg1, redpig
SCR = amg1.SCR
SHOTS = {'S01': (0.00, 4.48), 'S02A': (4.48, 4.94), 'S02B': (4.94, 6.06), 'S03': (6.06, 9.26), 'S04': (9.26, 14.64),
         'S05': (14.64, 17.86), 'S06': (17.86, 20.80)}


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
    """'so ceritanya… dekat Mercedes' — luas: dua lelaki bertentangan di dudukan enjin; juruteknik latar; dolly 28mm."""
    shop_base()
    amg1.engine((0, 0, 0.72))
    amg1.bench((0.6, 1.9, 0))
    a = man('aufrecht', (-0.92, 0.3, 0), 90 - 25, N, seed=1)
    m = man('melcher', (0.98, 0.15, 0), -90 + 20, N, seed=2)
    bpy.context.view_layer.update()
    ik_hand(m, 'R', (0.42, -0.02, 1.32), (1.3, -0.6, 0.8), curl=25)          # tangan M atas penutup kam
    lean(a, N, spine=6, head=14, seed=1); lean(m, N, spine=14, head=16, seed=2)
    bg = man('melcher', (1.2, 2.45, 0), 10, N, seed=5)                  # juruteknik latar (kabur)
    lean(bg, N, spine=20, head=25, seed=5)
    amg1.hang_lamp((0.0, 0.1, 2.5), energy=650, cone=85)
    R.light('AREA', (-2.4, -2.2, 2.4), 160, (1.0, 0.9, 0.78), size=1.6, target=(0, 0, 1.2), name='key')
    R.light('AREA', (2.6, 2.0, 2.6), 110, (0.78, 0.86, 1.0), size=1.2, target=(0, 0, 1.4), name='rim')
    amg1.haze((0, 0, 1.6), (9, 9, 3.4), density=0.012)
    cam = R.camera(28, 3.2)
    R.cam_path(cam, [(0, (0.35, -3.5, 1.5), (0.0, 0.2, 1.05), 28), (1, (0.12, -2.95, 1.44), (0.0, 0.2, 1.08), 28)], N, shake=0.004, shake_rot=0.2,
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
    a = man('aufrecht', (-0.55, 1.12, 0), 0, N, seed=1)
    m = man('melcher', (0.78, 0.98, 0), 10, N, seed=2)
    bpy.context.view_layer.update()
    ik_hand(a, 'R', (-0.72, 0.62, 0.99), (-1.2, 1.3, 0.8), palm_rot=Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), curl=18)
    ik_hand(a, 'L', (-0.36, 0.62, 0.99), (0.1, 1.3, 0.8), curl=18)
    ik_hand(m, 'R', (0.56, 0.26, 1.27), (0.2, 1.2, 0.9), curl=45)
    ik_hand(m, 'L', (0.98, 0.34, 1.2), (1.5, 1.2, 0.9), curl=20)
    lean(a, N, spine=22, head=28, seed=1); lean(m, N, spine=18, head=26, seed=2)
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
    lean(m, N, spine=24, head=30, seed=2)
    R.light('SPOT', (-0.4, -0.5, 1.6), 60, (1.0, 0.84, 0.62), size=0.2, target=(0, 0.1, 1.0), spot=50, blend=0.7, name='benchlamp')
    R.light('AREA', (0.8, 1.2, 1.6), 30, (0.75, 0.85, 1.0), size=1.0, target=(0, 0.1, 1.0), name='window')
    cam = R.camera(85, 2.8)
    R.cam_path(cam, [(0, (0.17, -0.5, 1.17), (0.2, 0.1, 1.05), 38), (1, (0.23, -0.48, 1.16), (0.23, 0.1, 1.05), 38)], N, shake=0.0012, shake_rot=0.06,
               focus=lambda u, loc: (Vector(R._lerp((gx, 0.08, z + 0.09), (0.33, 0.12, z + 0.04), R._smooth((u - 0.45) / 0.4))) - loc).length)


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
