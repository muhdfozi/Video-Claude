"""GR86 Bahagian 1 — versi REALISTIK (rupa footage sebenar). Syot CG sahaja; syot kereta guna footage sebenar (hyb.py).
  bl/bin/python real1.py <out_dir> <w> <h> <spp> <syot...> [--still f1,f2,...]
Bahan PBR tekstur scan + HDRI Poly Haven (CC0), manusia MPFB/MakeHuman (CC0), Cycles + AgX + motion blur."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import realenv as R

FPS = 24
FONT = '/home/user/Video-Claude/projects/gr86/build/fonts/montserrat-latin-900-normal.ttf'
# masa syot sama dengan versi kartun (dikunci pada VO)
SHOTS = {'R03': (3.30, 4.62), 'R04': (4.62, 5.75), 'R05': (5.75, 7.45), 'R06': (7.45, 8.80), 'R07': (8.80, 11.00),
         'R08': (11.00, 12.20), 'R09': (12.20, 15.30), 'R10': (15.30, 16.80), 'R11': (16.80, 18.30), 'R12': (18.30, 19.80),
         'R13': (19.80, 21.45), 'R14': (21.45, 24.35)}


def nframes(sid):
    a, b = SHOTS[sid]; return round(b * FPS) - round(a * FPS)


def K(o, path, f, v):
    setattr(o, path, v) if not isinstance(v, tuple) else setattr(o, path, v); o.keyframe_insert(path, frame=f)


# ------------------------------------------------------------------ bilik pameran
PODS = {'RZ': (-5.5, 12.0, 0.85), 'SZ': (-1.0, 5.0, 0.42), 'RC': (3.2, -2.0, 0.0)}   # x, y, tinggi podium (barisan menyerong ke belakang)


def cover_tune(objs):
    """Kain penutup: cerahkan sedikit + kilauan satin (sheen) supaya tak nampak hitam mati."""
    seen = set()
    for o in objs:
        for m in getattr(o.data, 'materials', []) or []:
            if m is None or m.name in seen: continue
            seen.add(m.name); nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
            if not b or not b.inputs['Base Color'].links: continue
            src = b.inputs['Base Color'].links[0].from_socket
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
            bc = nt.nodes.new('ShaderNodeMix'); bc.data_type = 'RGBA'; bc.blend_type = 'MULTIPLY'; bc.inputs['Factor'].default_value = 1.0
            bc.inputs[7].default_value = (2.6, 2.6, 2.7, 1); nt.links.new(src, bc.inputs[6]); nt.links.new(bc.outputs[2], b.inputs['Base Color'])
            b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Sheen Roughness'].default_value = 0.35


def showroom(cars=('RZ', 'SZ', 'RC'), spots_on=True):
    """Bilik pameran siang: dinding kaca di kiri (HDRI petang sebenar + matahari rendah masuk), lantai konkrit bergilap."""
    floor = R.pbr('floor', 'smooth_concrete_floor', scale=0.22, rough_mul=0.45, rough_add=0.02, coat=0.7, coat_rough=0.06, normal=0.3, box=True, bright=1.9, sat=0.12)
    R.box('floor', (0, 0, -0.05), (70, 70, 0.1), floor)
    wall = R.mat('wall', (0.66, 0.66, 0.65), 0.8, noise_bump=0.15, noise_scale=60)
    R.box('backwall', (0, 19, 4.5), (70, 0.3, 9), wall); R.box('rwall', (14, 0, 4.5), (0.3, 70, 9), wall)
    # dinding kaca kiri: tiang aluminium + rasuk (tanpa kaca supaya HDRI nampak jelas dan tiada hingar)
    frame = R.mat('frame', (0.12, 0.12, 0.13), 0.35, metal=0.9, noise_bump=0.05)
    for y in range(-24, 20, 3): R.box('mull', (-13, y, 4.5), (0.12, 0.18, 9), frame)
    for z in (0.15, 3.2, 6.4): R.box('tran', (-13, -2, z), (0.14, 44, 0.16), frame)
    ceil = R.mat('ceil', (0.78, 0.78, 0.77), 0.85, noise_bump=0.1)
    R.box('ceil', (0, 0, 6.6), (70, 70, 0.2), ceil)
    led = R.mat('led', (1, 1, 1), 0.5, emit=5, emit_col=(1.0, 0.97, 0.92))
    for x in (-7, -1, 5, 11):
        for y in (-10, -3, 4, 11, 17):
            R.box('panel', (x, y, 6.48), (1.2, 1.2, 0.03), led)
    alu = R.mat('alu', (0.08, 0.08, 0.09), 0.3, metal=0.6, noise_bump=0.05)
    R.text('GR GARAGE', (-2, 18.82, 4.4), 1.1, alu, extrude=0.04, font=FONT)
    podm = R.mat('pod', (0.78, 0.78, 0.77), 0.22, coat=1.0, coat_rough=0.05, noise_bump=0.08)
    rim = R.mat('podrim', (0.8, 0.8, 0.82), 0.22, metal=1.0, aniso=0.7)
    panel = R.mat('panel', (0.015, 0.015, 0.017), 0.35, noise_bump=0.1)
    white = R.mat('signw', (0.92, 0.92, 0.9), 0.4, emit=0.4)
    objs = {}
    for k in cars:
        x, y, h = PODS[k]
        if h > 0:
            R.cyl('pod' + k, (x, y, h / 2), 2.75, h, podm, bevel=0.02)
            R.cyl('podrim' + k, (x, y, h - 0.015), 2.77, 0.03, rim)
        root, new = R.import_model('covered_car', loc=(x, y, h), rotz=math.radians(-35))
        cover_tune(new)
        # papan tanda berdiri
        px, py = x + 2.3, y - 2.6
        for o_ in (R.cyl('post' + k, (px, py, 0.55), 0.025, 1.1, rim), R.box('plate' + k, (px, py - 0.02, 1.2), (0.7, 0.03, 0.42), panel, bevel=0.01),
                   R.text(k, (px, py - 0.045, 1.2), 0.26, white, extrude=0.004, font=FONT, bevel=0.0)):
            o_.rotation_euler.z += math.radians(35); o_.location = Vector(o_.location)
        sp = R.light('SPOT', (x, y - 1.2, 6.3), 3500 if spots_on else 0, (1.0, 0.9, 0.78), size=0.35, target=(x, y, h + 0.6), spot=40, blend=0.35, name='spot' + k)
        objs[k] = dict(root=root, spot=sp, x=x, y=y, h=h, plate=(px, py, 1.2))
    R.hdri('evening_road_01', strength=1.0, rotz=math.radians(200), visible=True)
    R.light('SUN', (0, 0, 10), 9.0, (1.0, 0.8, 0.6), size=1.2, rot=(66, 0, -100), name='sun')   # matahari petang rendah dari kiri
    R.light('AREA', (-11, -4, 6), 1500, (0.88, 0.92, 1.0), size=10, target=(0, 2, 0.5), name='skyfill')
    return objs


def spot_keys(sp, keys):
    """keys: [(frame, energy)] dengan kelipan lampu neon semasa hidup."""
    for f, e in keys:
        sp.data.energy = e; sp.data.keyframe_insert('energy', frame=f)


# ------------------------------------------------------------------ syot
def R03(N):
    """'yang paling kosong sekali' — kereta RC bertutup seorang diri di lantai luas, satu lampu sorot; kamera naik tinggi."""
    o = showroom(cars=('RC',)); x, y = o['RC']['x'], o['RC']['y']
    cam = R.camera(24, 4.0)
    R.cam_path(cam, [(0, (x + 2.0, y - 5.0, 0.5), (x, y, 0.6), 24), (1, (x + 3.5, y - 9.0, 6.0), (x - 0.5, y + 1, 0.0), 20)], N, shake=0.01, focus=(x, y, 0.6))


def R09(N):
    """'So GR86 ni ada 3 spek.' — tiga kereta bertutup dalam barisan menyerong; lampu sorot hidup satu-satu (RZ, SZ, RC)."""
    o = showroom(spots_on=False)
    for i, k in enumerate(('RZ', 'SZ', 'RC')):
        f0 = int(N * (0.12 + i * 0.22))
        spot_keys(o[k]['spot'], [(1, 0), (f0, 0), (f0 + 1, 3500), (f0 + 2, 300), (f0 + 3, 3500)])
    cam = R.camera(26, 5.6)
    R.cam_path(cam, [(0, (8.5, -9.5, 3.4), (-1.0, 5.0, 0.5), 30), (1, (7.8, -8.6, 3.1), (-1.0, 5.0, 0.5), 30)], N, shake=0.008, focus=(-1.0, 5.0, 0.8))


def R10(N):
    """'RZ yang paling penuh' — podium tertinggi, kamera dongak dari papan tanda ke kereta."""
    o = showroom(); k = o['RZ']; x, y, h = k['x'], k['y'], k['h']; pl = k['plate']
    cam = R.camera(28, 2.8)
    tA, tB = pl, (x, y, h + 0.9)
    R.cam_path(cam, [(0, (pl[0] + 1.6, pl[1] - 1.7, 1.0), tA, 32), (1, (x - 1.6, y - 6.6, 0.4), tB, 24)], N, shake=0.006,
               focus=lambda u, loc: (Vector(R._lerp(tA, tB, R._smooth(u))) - loc).length)


def R11(N):
    """'SZ yang tengah' — kamera meluncur sisi melepasi podium tengah."""
    o = showroom(); k = o['SZ']; x, y, h = k['x'], k['y'], k['h']
    cam = R.camera(32, 2.8)
    R.cam_path(cam, [(0, (x + 5.5, y - 4.0, 1.3), (x + 0.6, y, h + 0.6), 32), (1, (x + 1.5, y - 6.8, 1.3), (x - 0.3, y, h + 0.6), 32)], N, shake=0.005, focus=(x, y, h + 0.6))


def R12(N):
    """'RC yang paling bawah' — RC di lantai tanpa podium; kamera tunduk dari papan tanda, lampu berkelip lemah."""
    o = showroom(); k = o['RC']; x, y = k['x'], k['y']; pl = k['plate']
    m = int(N * 0.5)
    spot_keys(k['spot'], [(1, 3500), (m, 3500), (m + 1, 500), (m + 3, 1800), (m + 5, 400), (m + 7, 1500)])
    cam = R.camera(26, 2.8)
    tA, tB = pl, (x, y, 0.5)
    R.cam_path(cam, [(0, (pl[0] + 1.0, pl[1] - 1.6, 1.9), tA, 30), (1, (x + 3.0, y - 5.6, 0.3), tB, 24)], N, shake=0.006,
               focus=lambda u, loc: (Vector(R._lerp(tA, tB, R._smooth(u))) - loc).length)


def R14(N):
    """'memang orang akan skip RC ni.' — orang berjalan melepasi RC terus ke RZ; lampu RC padam."""
    o = showroom(); k = o['RC']; x, y = k['x'], k['y']
    f0 = int(N * 0.62)
    spot_keys(k['spot'], [(1, 3500), (f0, 3500), (f0 + 1, 600), (f0 + 2, 1400), (f0 + 4, 0)])
    cam = R.camera(24, 4.0)
    R.cam_path(cam, [(0, (x + 3.0, y - 6.5, 1.5), (x - 2.0, y + 4, 0.8), 24), (1, (x + 2.4, y - 6.0, 1.5), (x - 3.0, y + 5, 0.9), 24)], N, shake=0.007, focus=(x, y, 0.6))


# ------------------------------------------------------------------ roda besi (RC stok)
def lathe(name, prof, m, steps=96, axis='Y'):
    """Putar profil 2D [(r, y)] keliling paksi Y -> badan putaran (roda/tayar)."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for i in range(steps):
        a = 2 * math.pi * i / steps; ring = []
        for r, y in prof: ring.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
        rings.append(ring)
    for i in range(steps):
        A, B = rings[i], rings[(i + 1) % steps]
        for j in range(len(prof) - 1): bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    R.assign(o, m); return o


def car_paint(name='paint', col=(0.5, 0.012, 0.01)):
    """Cat merah metalik + clearcoat + serpihan flake (Voronoi) + kulit oren halus."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = 0.55; b.inputs['Roughness'].default_value = 0.32
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.025
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2500
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cb = nt.nodes.new('ShaderNodeBump'); cb.inputs['Strength'].default_value = 0.025; L.new(nz.outputs['Fac'], cb.inputs['Height']); L.new(cb.outputs[0], b.inputs['Coat Normal'])
    return m


def wet_asphalt(name='asph', scale=0.5, puddle=0.5):
    """Asfalt scan + lopak air: topeng hingar -> kekasaran 0.02 & warna lebih gelap di lopak."""
    m = R.pbr(name, 'worn_asphalt', scale=scale, rough_mul=0.9, normal=1.0, box=True, bright=0.8)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = puddle; cr.inputs['From Max'].default_value = puddle + 0.04
    L.new(nz.outputs['Fac'], cr.inputs['Value'])
    rl = b.inputs['Roughness'].links[0].from_socket
    mr = nt.nodes.new('ShaderNodeMix'); mr.data_type = 'FLOAT'; L.new(cr.outputs[0], mr.inputs['Factor']); L.new(rl, mr.inputs[2]); mr.inputs[3].default_value = 0.02
    L.new(mr.outputs[0], b.inputs['Roughness'])
    cl = b.inputs['Base Color'].links[0].from_socket
    mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.blend_type = 'MULTIPLY'; L.new(cr.outputs[0], mc.inputs['Factor']); L.new(cl, mc.inputs[6]); mc.inputs[7].default_value = (0.45, 0.45, 0.47, 1)
    L.new(mc.outputs[2], b.inputs['Base Color'])
    nl = b.inputs['Normal'].links[0].from_socket
    mn = nt.nodes.new('ShaderNodeMix'); mn.data_type = 'VECTOR'; L.new(cr.outputs[0], mn.inputs['Factor']); L.new(nl, mn.inputs[4])
    geo = nt.nodes.new('ShaderNodeNewGeometry'); L.new(geo.outputs['Normal'], mn.inputs[5]); L.new(mn.outputs[1], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.0
    return m


def steel_wheel(loc=(0, 0, 0.32)):
    """Roda besi 16\" stok (cat perak kelabu, lubang udara, 5 nat) + tayar 205/55 R16 dengan tulisan timbul."""
    E = bpy.data.objects.new('wheel', None); bpy.context.scene.collection.objects.link(E); E.location = loc
    rub = R.mat('rubber', (0.018, 0.018, 0.02), 0.62, noise_bump=0.4, noise_scale=900)
    tire = lathe('tire', [(0.215, 0.1), (0.24, 0.108), (0.27, 0.11), (0.3, 0.104), (0.318, 0.09), (0.322, 0.06), (0.323, 0.0), (0.322, -0.06), (0.318, -0.09), (0.3, -0.104), (0.27, -0.11), (0.24, -0.108), (0.215, -0.1)], rub)
    tire.parent = E
    # bunga tayar: alur melintang (array kotak nipis ditolak ke dalam)
    for i in range(72):
        a = 2 * math.pi * i / 72
        g = R.box('groove', (0.3228 * math.cos(a), 0, 0.3228 * math.sin(a)), (0.01, 0.17, 0.003), R.mat('grv', (0.01, 0.01, 0.012), 0.8), rot=(0, -a, 0))
        g.parent = E
    for yy in (-0.045, 0.045):
        t = lathe('circ', [(0.3205, yy - 0.006), (0.3235, yy - 0.006), (0.3235, yy + 0.006), (0.3205, yy + 0.006)], R.mat('grv2', (0.008, 0.008, 0.01), 0.8)); t.parent = E
    steel = R.mat('steelpaint', (0.2, 0.205, 0.21), 0.38, metal=0.8, noise_bump=0.25, noise_scale=300)
    dish = lathe('rim', [(0.225, -0.1), (0.205, -0.098), (0.2, -0.085), (0.2, 0.06), (0.205, 0.09), (0.22, 0.1), (0.205, 0.102), (0.19, 0.095),
                         (0.165, 0.07), (0.14, 0.066), (0.12, 0.07), (0.085, 0.076), (0.06, 0.08), (0.045, 0.075), (0.0, 0.074)], steel)
    dish.parent = E
    # lubang udara bujur (boolean dengan silinder leper)
    holes = []
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        h = R.cyl('vh', (0.135 * math.cos(a), 0.07, 0.135 * math.sin(a)), 0.024, 0.2, None, verts=24)
        h.scale = (1.45, 1.0, 1.0); h.rotation_euler = (math.pi / 2, -a, 0); h.parent = E
        bm = dish.modifiers.new('hole%d' % i, 'BOOLEAN'); bm.object = h; bm.operation = 'DIFFERENCE'; bm.solver = 'EXACT'; h.hide_render = True; h.hide_viewport = True
    sol = dish.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.004
    nut = R.mat('nut', (0.85, 0.85, 0.86), 0.18, metal=1.0, noise_bump=0.1)
    for i in range(5):
        a = 2 * math.pi * i / 5
        n = R.cyl('nut', (0.052 * math.cos(a), 0.09, 0.052 * math.sin(a)), 0.0105, 0.026, nut, verts=6, rot=(math.pi / 2, 0, 0)); n.parent = E
        s_ = R.cyl('stud', (0.052 * math.cos(a), 0.106, 0.052 * math.sin(a)), 0.006, 0.01, nut, verts=16, rot=(math.pi / 2, 0, 0)); s_.parent = E
    disc = R.cyl('disc', (0, -0.02, 0), 0.15, 0.022, R.mat('discm', (0.3, 0.29, 0.28), 0.5, metal=0.9, noise_bump=0.4), rot=(math.pi / 2, 0, 0)); disc.parent = E
    hub = R.cyl('hub', (0, 0.082, 0), 0.03, 0.02, R.mat('hubm', (0.1, 0.1, 0.1), 0.5, metal=0.6), rot=(math.pi / 2, 0, 0)); hub.parent = E
    # tulisan timbul pada dinding tayar
    tm = R.mat('lett', (0.03, 0.03, 0.033), 0.55)
    for txt, ang in (('205/55 R16  91V', 100), ('TUBELESS', 260)):
        for k, ch in enumerate(txt):
            a = math.radians(ang - k * 4.2)
            t = R.text(ch, (0.272 * math.cos(a), 0.1105, 0.272 * math.sin(a)), 0.024, tm, rot=(math.pi / 2, 0, 0), extrude=0.0015, font=FONT, bevel=0.0003)
            t.rotation_euler = (math.pi / 2, 0, 0); t.rotation_euler.rotate_axis('Y', -(a - math.pi / 2)); t.parent = E
    return E


def R04(N):
    """'Rim besi' — makro roda besi stok di asfalt basah, kamera meluncur rendah; lengkung fender merah di atas, DOF cetek."""
    R.box('road', (0, 0, -0.01), (40, 40, 0.02), wet_asphalt(puddle=0.56))
    W = steel_wheel((0, 0, 0.323)); W.rotation_euler = (0, 0, math.pi)
    # panel sisi badan merah dengan lubang roda (boolean) + bibir fender
    paint = car_paint()
    side = R.box('side', (0, -0.13, 0.8), (2.6, 0.08, 1.2), paint, bevel=0.03, seg=4)
    cut = R.cyl('cut', (0, -0.13, 0.323), 0.375, 0.6, None, verts=96, rot=(math.pi / 2, 0, 0))
    bmod = side.modifiers.new('arch', 'BOOLEAN'); bmod.object = cut; bmod.operation = 'DIFFERENCE'; bmod.solver = 'EXACT'
    side.modifiers.move(1, 0); cut.hide_render = True; cut.hide_viewport = True
    lip = lathe('lip', [(0.375, -0.02), (0.385, -0.015), (0.39, 0.0), (0.385, 0.015), (0.375, 0.02)], paint, steps=128)
    lip.location = (0, -0.17, 0.323)
    lcut = R.box('lcut', (0, -0.17, 0.323 - 0.5 + 0.06), (2, 2, 1.0)); lb = lip.modifiers.new('c', 'BOOLEAN'); lb.object = lcut; lb.operation = 'DIFFERENCE'
    lcut.hide_render = True; lcut.hide_viewport = True
    R.box('inner', (0, 0.25, 0.6), (1.4, 0.05, 0.8), R.mat('liner', (0.01, 0.01, 0.012), 0.9, noise_bump=0.5))
    R.hdri('evening_road_01', strength=1.2, rotz=math.radians(120))
    R.light('SUN', (0, 0, 5), 4.0, (1.0, 0.82, 0.62), size=1.0, rot=(72, 0, 60), name='sun')
    cam = R.camera(50, 2.0)
    R.cam_path(cam, [(0, (0.55, -0.95, 0.09), (0.02, -0.1, 0.27), 35), (1, (-0.3, -0.9, 0.12), (0.0, -0.1, 0.27), 35)], N, shake=0.002, shake_rot=0.15,
               focus=lambda u, loc: (Vector((0, -0.1, 0.32)) - loc).length)


# ------------------------------------------------------------------ kabin
def grain_plastic(name, col=(0.018, 0.018, 0.02), rough=0.55):
    """Plastik bertekstur kabin: bintik halus (grain) + variasi kekasaran; bukan licin."""
    return R.mat(name, col, rough, noise_bump=0.35, noise_scale=1800)


def grille_mat(name='grille'):
    """Gril speaker berlubang: Voronoi F1 -> lubang gelap + bump ke dalam."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.022, 1); b.inputs['Roughness'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 160; vo.voronoi_dimensions = '2D'
    L.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.28; cr.inputs['From Max'].default_value = 0.34
    L.new(vo.outputs['Distance'], cr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (0.0, 0.0, 0.0, 1); mx.inputs[7].default_value = (0.025, 0.025, 0.027, 1); L.new(mx.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.003
    L.new(cr.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m


def dust_motes(center, size, n=140, seed=3, N=48, drift=(0.02, 0.0, 0.03)):
    """Habuk terapung dalam sinar matahari (sfera kecil lut cahaya yang bergerak perlahan)."""
    rnd = random.Random(seed); m = R.mat('dust', (1, 0.95, 0.85), 0.5, emit=0.25, trans=0.0)
    for i in range(n):
        p = Vector(center) + Vector([(rnd.random() - 0.5) * s_ for s_ in size])
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.00015, 0.0004), location=p)
        o = bpy.context.object; R.assign(o, m)
        v = Vector([d * rnd.uniform(0.5, 1.5) for d in drift]); ph_ = rnd.random() * 6
        for f in (1, N):
            o.location = p + v * (f / FPS) + Vector((math.sin(f / 9 + ph_) * 0.004, 0, math.cos(f / 11 + ph_) * 0.003)); o.keyframe_insert('location', frame=f)


def R05(N):
    """'speaker ada 2 biji je' — panel pintu plastik bertekstur, speaker asas dengan gril; kamera tolak masuk perlahan."""
    door = grain_plastic('door'); trim = grain_plastic('trim', (0.05, 0.05, 0.055), 0.45)
    R.box('card', (0, 0.02, 0.45), (2.2, 0.04, 0.95), door, bevel=0.01)
    R.box('sill', (0, -0.02, 0.93), (2.2, 0.12, 0.05), trim, bevel=0.015)
    R.box('floorc', (0, -0.6, -0.05), (2.5, 1.5, 0.1), R.mat('carpet', (0.02, 0.02, 0.022), 0.95, noise_bump=0.8, noise_scale=900))
    R.box('arm', (0.1, -0.06, 0.62), (0.9, 0.16, 0.07), trim, bevel=0.025)
    R.box('pocket', (0.0, -0.05, 0.2), (1.0, 0.1, 0.18), door, bevel=0.02)
    R.box('pocketin', (0.0, -0.04, 0.24), (0.96, 0.06, 0.12), R.mat('pin', (0.003, 0.003, 0.004), 0.9))
    R.box('handlerec', (-0.35, -0.0, 0.72), (0.18, 0.04, 0.06), R.mat('rec', (0.005, 0.005, 0.006), 0.6), bevel=0.01)
    R.box('handle', (-0.35, -0.03, 0.72), (0.14, 0.02, 0.018), R.mat('chr', (0.8, 0.8, 0.82), 0.12, metal=1.0), bevel=0.006)
    # speaker asas: bezel + gril
    R.cyl('bezel', (-0.33, -0.035, 0.38), 0.095, 0.03, trim, bevel=0.008, rot=(math.pi / 2, 0, 0))
    R.cyl('grille', (-0.33, -0.052, 0.38), 0.082, 0.004, grille_mat(), verts=64, rot=(math.pi / 2, 0, 0))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        R.cyl('screw', (-0.33 + 0.088 * math.cos(a), -0.052, 0.38 + 0.088 * math.sin(a)), 0.005, 0.004, R.mat('scr', (0.05, 0.05, 0.05), 0.4, metal=0.8), verts=12, rot=(math.pi / 2, 0, 0))
    R.box('seal', (0, -0.02, 0.97), (2.2, 0.06, 0.03), R.mat('seal', (0.01, 0.01, 0.01), 0.8))
    ins = R.pbr('insert', 'fabric_leather_01', scale=6.0, tint=(0.12, 0.12, 0.13), rough_mul=0.9, normal=1.0, box=True)
    R.box('insertp', (0.15, -0.002, 0.52), (1.2, 0.01, 0.16), ins, bevel=0.01)
    for x in (-0.44, 0.74):
        R.box('stitch', (x, -0.009, 0.52), (0.004, 0.004, 0.15), R.mat('st', (0.5, 0.02, 0.02), 0.6))
    R.hdri('evening_road_01', strength=0.18, rotz=math.radians(40), visible=False)
    R.light('SUN', (0, 0, 3), 9.0, (1.0, 0.8, 0.6), size=0.6, rot=(62, 0, 25), name='sun')
    R.light('AREA', (0.6, -1.0, 1.2), 6, (0.9, 0.94, 1.0), size=1.0, target=(-0.3, 0, 0.4), name='win')
    # bingkai tingkap menghasilkan jalur cahaya tajam merentasi pintu
    R.box('winframe', (0.4, -0.5, 1.6), (3, 0.6, 0.6), R.mat('wf', (0.01, 0.01, 0.01), 0.8))
    R.box('roof', (0, -0.6, 1.95), (3, 2, 0.05), R.mat('rf', (0.02, 0.02, 0.02), 0.9))
    dust_motes((-0.3, -0.2, 0.5), (0.5, 0.3, 0.4), n=60, N=N)
    cam = R.camera(35, 2.0)
    R.cam_path(cam, [(0, (0.15, -0.75, 0.55), (-0.3, 0, 0.4), 32), (1, (-0.12, -0.42, 0.44), (-0.33, 0, 0.38), 35)], N, shake=0.0015, shake_rot=0.2,
               focus=lambda u, loc: (Vector((-0.33, -0.05, 0.38)) - loc).length)


def R06(N):
    """'radio pun tak ada' — konsol tengah: penutup DIN kosong berhabuk, wayar tergantung; sinar matahari dari cermin depan."""
    dash = grain_plastic('dash'); piano = R.mat('piano', (0.004, 0.004, 0.005), 0.08, coat=1.0)
    R.box('fascia', (0, 0, 0.5), (1.6, 0.06, 0.6), dash, bevel=0.015, rot=(math.radians(-12), 0, 0))
    R.box('dashtop', (0, 0.3, 0.86), (1.9, 0.7, 0.06), dash, bevel=0.02, rot=(math.radians(8), 0, 0))
    R.box('vent', (0, -0.055, 0.79), (0.3, 0.03, 0.05), R.mat('ventm', (0.005, 0.005, 0.006), 0.6), bevel=0.005, rot=(math.radians(-12), 0, 0))
    R.box('hole', (0, -0.028, 0.56), (0.19, 0.04, 0.11), R.mat('holein', (0.002, 0.002, 0.002), 0.9), bevel=0.004, rot=(math.radians(-12), 0, 0))
    bl = R.box('blank', (0, -0.04, 0.56), (0.18, 0.006, 0.1), R.mat('blankm', (0.03, 0.03, 0.032), 0.6, noise_bump=0.6, noise_scale=600), bevel=0.003, rot=(math.radians(-12), 0, 0))
    for sx in (-1, 1):
        R.cyl('bscrew', (sx * 0.075, -0.045, 0.56), 0.004, 0.003, R.mat('bs', (0.2, 0.2, 0.2), 0.4, metal=0.8), verts=12, rot=(math.pi / 2 - math.radians(12), 0, 0))
    # wayar + penyambung plastik putih tergantung di bawah lubang
    conn = R.box('conn', (0.03, -0.08, 0.455), (0.03, 0.02, 0.018), R.mat('connm', (0.85, 0.84, 0.8), 0.45), bevel=0.002)
    for i, c in enumerate(((0.8, 0.05, 0.05), (0.9, 0.75, 0.1), (0.05, 0.05, 0.05), (0.1, 0.3, 0.8))):
        x = 0.02 + i * 0.007
        pts = [(x, -0.05, 0.51), (x + 0.004, -0.075, 0.49), (x + 0.008, -0.08, 0.465)]
        for j in range(2): R.cyl('w', tuple((Vector(pts[j]) + Vector(pts[j + 1])) / 2), 0.0018, (Vector(pts[j + 1]) - Vector(pts[j])).length, R.mat('wire%d' % i, c, 0.35), verts=8,
                                 rot=(Vector(pts[j + 1]) - Vector(pts[j])).to_track_quat('Z', 'Y').to_euler())
    R.box('hazard', (0, -0.04, 0.7), (0.06, 0.01, 0.035), piano, bevel=0.004, rot=(math.radians(-12), 0, 0))
    R.text('\u25b2', (0, -0.047, 0.7), 0.018, R.mat('hz', (0.8, 0.05, 0.05), 0.4, emit=0.5), rot=(math.pi / 2 - math.radians(12), 0, 0), extrude=0.001, font=FONT, bevel=0)
    for k, x in enumerate((-0.16, 0.0, 0.16)):
        R.cyl('knob', (x, -0.06, 0.32), 0.035, 0.04, R.mat('knobm', (0.02, 0.02, 0.02), 0.35, noise_bump=0.3), bevel=0.004, rot=(math.pi / 2 - math.radians(12), 0, 0))
        R.cyl('knobring', (x, -0.045, 0.32), 0.041, 0.006, R.mat('ring', (0.55, 0.02, 0.02), 0.3, metal=0.6), rot=(math.pi / 2 - math.radians(12), 0, 0))
    R.box('tunnel', (0, -0.2, 0.15), (0.35, 0.4, 0.2), dash, bevel=0.02)
    R.hdri('evening_road_01', strength=0.35, rotz=math.radians(90))
    R.light('SUN', (0, 0, 3), 9.0, (1.0, 0.8, 0.6), size=0.6, rot=(60, 0, 150), name='sun')
    R.light('AREA', (0.0, -1.2, 1.4), 6, (0.9, 0.94, 1.0), size=1.5, target=(0, 0, 0.5), name='win')
    R.box('apillar', (-0.55, 0.1, 1.2), (0.12, 0.12, 0.9), R.mat('ap', (0.02, 0.02, 0.02), 0.8), rot=(math.radians(-30), math.radians(-20), 0))
    R.box('mirror', (0.0, 0.25, 1.25), (0.25, 0.04, 0.07), R.mat('mir', (0.02, 0.02, 0.02), 0.5), bevel=0.01)
    dust_motes((0, -0.2, 0.6), (0.4, 0.25, 0.3), n=60, N=N)
    cam = R.camera(40, 2.0)
    R.cam_path(cam, [(0, (0.22, -0.78, 0.72), (0, -0.03, 0.55), 35), (1, (0.08, -0.5, 0.63), (0, -0.04, 0.55), 40)], N, shake=0.0015, shake_rot=0.2,
               focus=lambda u, loc: (Vector((0, -0.04, 0.56)) - loc).length)


# ------------------------------------------------------------------ dompet & rama-rama
def moth(loc, N, path):
    """Rama-rama: badan + 4 sayap corak coklat (hingar) yang mengibas; ikut laluan path(u)->(x,y,z)."""
    body = bpy.data.objects.new('moth', None); bpy.context.scene.collection.objects.link(body)
    wm = bpy.data.materials.new('wing'); wm.use_nodes = True; nt = wm.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.12, 0.08, 0.05, 1); cr.color_ramp.elements[1].color = (0.45, 0.36, 0.25, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.8
    b.inputs['Sheen Weight'].default_value = 0.5; b.inputs['Subsurface Weight'].default_value = 0.2
    bm = R.mat('mothb', (0.15, 0.11, 0.07), 0.9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 0)); bo = bpy.context.object; bo.scale = (0.0045, 0.014, 0.0045); R.assign(bo, bm); bo.parent = body
    wings = []
    for sx in (-1, 1):
        for fy, sz in ((0.003, (0.02, 0.013)), (-0.008, (0.014, 0.009))):
            piv = bpy.data.objects.new('wp', None); bpy.context.scene.collection.objects.link(piv); piv.parent = body; piv.location = (0, fy, 0)
            bpy.ops.mesh.primitive_circle_add(vertices=16, radius=1, fill_type='NGON', location=(0, 0, 0)); w = bpy.context.object
            w.scale = (sz[0], sz[1], 1); w.location = (sx * sz[0], 0, 0); R.assign(w, wm); w.parent = piv
            wings.append((piv, sx))
    for f in range(1, N + 1):
        u = (f - 1) / max(1, N - 1); p = path(u)
        body.location = p; body.keyframe_insert('location', frame=f)
        body.rotation_euler = (math.radians(-20), 0, math.radians(10 * math.sin(f / 3))); body.keyframe_insert('rotation_euler', frame=f)
        flap = math.sin(f * 2.6) * 1.1 if p[2] > loc[2] + 0.005 else 0.0
        for piv, sx in wings:
            piv.rotation_euler = (0, sx * flap, 0); piv.keyframe_insert('rotation_euler', frame=f)
    return body


def R07(N):
    """'Mesti korang ingat dia tak ada bajet kan?' — dompet kulit atas meja kayu terbuka sendiri, rama-rama terbang keluar."""
    R.box('table', (0, 0, -0.02), (2.5, 1.6, 0.04), R.pbr('tablewood', 'wood_table_worn', scale=1.2, rough_mul=0.9, box=True))
    leather = R.pbr('wallet', 'brown_leather', scale=22.0, rough_mul=0.75, normal=1.0, box=True, bright=0.9)
    inner = R.pbr('walletin', 'brown_leather', scale=30.0, rough_mul=0.85, normal=0.8, box=True, bright=0.55)
    thread = R.mat('thread', (0.75, 0.62, 0.42), 0.7)
    def half(nm, parent=None):
        o = R.box(nm, (0.0, 0, 0), (0.11, 0.092, 0.007), leather, bevel=0.0032, seg=4)
        sub = o.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
        for k in range(22):   # jahitan keliling
            t = k / 21
            for (x0, y0, x1, y1) in ((-0.05, -0.042, 0.05, -0.042), (-0.05, 0.042, 0.05, 0.042)):
                st = R.box('st', (x0 + (x1 - x0) * t, y0, 0.0036), (0.0026, 0.0009, 0.0006), thread); st.parent = o
        return o
    hinge = bpy.data.objects.new('hinge', None); bpy.context.scene.collection.objects.link(hinge); hinge.location = (0.0, 0, 0.0075)
    base = half('wbase'); base.location = (0.055, 0, 0.0035)
    lid = half('wlid'); lid.parent = hinge; lid.location = (0.055, 0, 0.0035)
    for k, (c, dz) in enumerate((((0.1, 0.3, 0.75), 0.0), ((0.9, 0.9, 0.88), 0.0015), ((0.7, 0.1, 0.1), 0.003))):
        R.box('card', (0.05 + k * 0.004, 0.0, 0.0072 + dz), (0.085, 0.054, 0.0008), R.mat('cardm%d' % k, c, 0.3, coat=0.5))
        R.box('slotl', (0.055 + k * 0.005, -0.012, 0.0078 + dz), (0.095, 0.06, 0.0012), inner, bevel=0.0004)
    f0 = int(N * 0.2); f1 = int(N * 0.45)
    hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert('rotation_euler', frame=1); hinge.keyframe_insert('rotation_euler', frame=f0)
    hinge.rotation_euler = (0, math.radians(-125), 0); hinge.keyframe_insert('rotation_euler', frame=f1)
    R.cyl('coin', (0.18, 0.08, 0.002), 0.012, 0.003, R.mat('coinm', (0.75, 0.6, 0.35), 0.3, metal=1.0), verts=32)
    R.box('receipt', (-0.14, -0.06, 0.0006), (0.06, 0.12, 0.001), R.mat('rcpt', (0.9, 0.89, 0.85), 0.8), rot=(0, 0, 0.4))
    start = Vector((0.055, 0, 0.02))
    path = lambda u: tuple(start if u < 0.42 else start + Vector((-(u - 0.42) * 0.25, -(u - 0.42) * 0.35, (u - 0.42) ** 0.8 * 0.35 + 0.01 * math.sin(u * 40))))
    moth((0.055, 0, 0.02), N, path)
    R.hdri('evening_road_01', strength=0.25, rotz=math.radians(60))
    R.light('SUN', (0, 0, 3), 7.0, (1.0, 0.78, 0.55), size=1.5, rot=(68, 0, -70), name='sun')
    R.light('AREA', (0.5, -0.8, 0.9), 12, (0.95, 0.95, 1.0), size=1.2, target=(0.05, 0, 0), name='key')
    cam = R.camera(50, 2.2)
    R.cam_path(cam, [(0, (0.16, -0.26, 0.16), (0.06, 0, 0.02), 50), (0.6, (0.14, -0.24, 0.15), (0.05, -0.01, 0.04), 50), (1, (0.12, -0.24, 0.17), (0.0, -0.06, 0.09), 50)],
               N, shake=0.0015, shake_rot=0.2, focus=lambda u, loc: (Vector(path(u)) - loc).length)


# ------------------------------------------------------------------ kertas spek
def spec_paper(path):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1240, 1754; im = Image.new('RGB', (W, H), (246, 244, 238)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONT, 64); fm = ImageFont.truetype(FONT, 40); fs = ImageFont.truetype(FONT, 34)
    d.text((90, 110), "TOYOTA GR86 — SPESIFIKASI", font=fb, fill=(25, 25, 28))
    d.line((90, 210, W - 90, 210), fill=(200, 20, 20), width=6)
    cols = [430, 690, 950]; y = 280
    for i, g in enumerate(("RZ", "SZ", "RC")): d.text((cols[i], y), g, font=fm, fill=(25, 25, 28), anchor='mt')
    rows = [("Rim aloi 18\"", "Y", "Y", "N"), ("Sistem audio", "8", "6", "2"), ("Skrin radio", "Y", "Y", "N"), ("Kusyen kulit", "Y", "N", "N"),
            ("Lampu LED", "Y", "Y", "N"), ("Cruise control", "Y", "Y", "N"), ("Paddle shift", "Y", "N", "N")]
    y = 370
    for name, *v in rows:
        d.line((90, y - 24, W - 90, y - 24), fill=(215, 212, 205), width=2)
        d.text((100, y), name, font=fs, fill=(40, 40, 44))
        for i, c in enumerate(v):
            x = cols[i]
            if c == "Y": d.line((x - 20, y + 20, x - 5, y + 36), fill=(20, 130, 50), width=7); d.line((x - 5, y + 36, x + 24, y), fill=(20, 130, 50), width=7)
            elif c == "N": d.line((x - 18, y + 2, x + 18, y + 38), fill=(200, 20, 20), width=7); d.line((x + 18, y + 2, x - 18, y + 38), fill=(200, 20, 20), width=7)
            else: d.text((x, y), c, font=fs, fill=(40, 40, 44), anchor='mt')
        y += 110
    d.rectangle((cols[2] - 80, 262, cols[2] + 80, y - 20), outline=(200, 20, 20), width=5)
    d.text((100, H - 160), "* Harga & pakej tertakluk kepada pengedar.", font=fs, fill=(120, 118, 112))
    im.save(path)
    return path


def R13(N):
    """'Kalau kau tengok atas kertas' — kertas spek atas papan klip di meja; kamera meluncur ke lajur RC (pangkah merah)."""
    R.box('table', (0, 0, -0.02), (2.5, 1.6, 0.04), R.pbr('tablewood', 'wood_table_worn', scale=1.2, rough_mul=0.9, box=True))
    root, new = R.import_model('clipboard', loc=(0, 0, 0), rotz=math.radians(8))
    bpy.context.view_layer.update()
    p = spec_paper('/tmp/claude-0/s/511474633434/scratchpad/assets/spec_paper.png')
    pm = bpy.data.materials.new('paper'); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(p); nt.links.new(it.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.75; b.inputs['Subsurface Weight'].default_value = 0.05
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    # cari saiz papan klip dan letak kertas A4 di atasnya
    mesh = [o for o in new if o.type == 'MESH']
    zs = [(o.matrix_world @ Vector(c)).z for o in mesh for c in o.bound_box]; top = max(zs)
    paper = R.plane('paper', (0, -0.01, 0), (0.21, 0.297), pm, rot=(0, 0, math.radians(8)))
    # UV ikut plane: (0,0)-(1,1) sudah betul
    paper.location.z = 0.012
    R.cyl('pen', (0.17, -0.08, 0.006), 0.0045, 0.14, R.mat('penm', (0.02, 0.05, 0.2), 0.25, coat=1.0), rot=(0, math.pi / 2, math.radians(20)))
    R.hdri('evening_road_01', strength=0.6, rotz=math.radians(140))
    R.light('SUN', (0, 0, 3), 4.5, (1.0, 0.82, 0.64), size=1.5, rot=(55, 0, -50), name='sun')
    R.light('AREA', (0.3, -0.6, 0.8), 40, (0.95, 0.96, 1.0), size=1.0, target=(0, 0, 0), name='key')
    cam = R.camera(50, 2.4)
    rc = Vector((0.045, -0.02, 0.013))
    R.cam_path(cam, [(0, (-0.08, -0.33, 0.33), (-0.03, 0.06, 0.013), 45), (1, (0.08, -0.28, 0.22), (0.05, -0.0, 0.013), 55)], N, shake=0.0012, shake_rot=0.2,
               focus=lambda u, loc: (Vector(R._lerp((-0.03, 0.06, 0.013), (0.05, 0.0, 0.013), R._smooth(u))) - loc).length)


# ------------------------------------------------------------------ Abang (manusia realistik)
def R08(N):
    """'Kau tunggu dulu.' — Abang (MPFB) di bilik pameran, angkat jari telunjuk ke kamera; latar kabur (DOF)."""
    import human
    showroom()
    rig, bm = human.abang(loc=(4.3, -5.6, 0.0))
    rig.rotation_euler = (0, 0, math.radians(17))
    suit = [o for o in bpy.data.objects if 'casualsuit06' in o.name][0]; human.tint_shirt_black(suit); human.tint_hair_black(rig)
    bpy.context.view_layer.update()
    def rest():
        for sd, x in (('R', -0.2), ('L', 0.2)):
            for bn in ('upperarm01', 'upperarm02'): human.aim(rig, f'{bn}.{sd}', rig.matrix_world.to_3x3() @ Vector((x, 0.06, -0.98)))
            for bn in ('lowerarm01', 'lowerarm02'): human.aim(rig, f'{bn}.{sd}', rig.matrix_world.to_3x3() @ Vector((x * 0.6, -0.12, -0.99)))
    def raised(k):
        M = rig.matrix_world.to_3x3()
        for bn in ('upperarm01.R', 'upperarm02.R'): human.aim(rig, bn, M @ Vector((-0.25, -0.35 * k, -0.9)))
        for bn in ('lowerarm01.R', 'lowerarm02.R'): human.aim(rig, bn, M @ Vector((0.05, -0.5, 0.86)))
        human.aim(rig, 'wrist.R', M @ Vector((0.0, -0.25, 0.97)))
        for f in ('3', '4', '5'): human.curl(rig, ['finger%s-1.R' % f, 'finger%s-2.R' % f, 'finger%s-3.R' % f], 80)
        human.curl(rig, ['finger1-2.R', 'finger1-3.R'], 40)
    rest(); human.key_pose(rig, 1)
    rest(); raised(1.0); human.key_pose(rig, 7)
    for bn, f, a in (('head', 10, 4), ('head', N, -2), ('spine03', 7, 3), ('spine03', N, 1)):
        pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, math.radians(a * 0.5)); pb.keyframe_insert('rotation_euler', frame=f)
        if f == 10: pb.rotation_euler = (0, 0, 0); pb.keyframe_insert('rotation_euler', frame=1)
    human.red_cap(rig, R)
    hd = rig.matrix_world @ rig.pose.bones['head'].head
    cam = R.camera(50, 2.0)
    fwd = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    c0 = hd + fwd * 1.55 + Vector((0.12, 0, -0.18)); c1 = hd + fwd * 1.3 + Vector((0.1, 0, -0.16))
    R.cam_path(cam, [(0, tuple(c0), tuple(hd + Vector((0, 0, -0.2))), 45), (1, tuple(c1), tuple(hd + Vector((0, 0, -0.18))), 50)], N, shake=0.004, shake_rot=0.35,
               focus=lambda u, loc: (hd - loc).length)
    R.light('AREA', tuple(hd + fwd * 1.2 + Vector((-1.0, 0, 0.6))), 120, (1.0, 0.94, 0.86), size=1.2, target=tuple(hd), name='key')


def build(sid):
    R.reset(); N = nframes(sid); globals()[sid](N); return N


if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    args = sys.argv[5:]; still = None
    if '--still' in args:
        i = args.index('--still'); still = [float(x) for x in args[i + 1].split(',')]; args = args[:i]
    for sid in args:
        N = build(sid)
        d = os.path.join(out, sid); os.makedirs(d, exist_ok=True)
        R.render_setup(w, h, spp, os.path.join(d, '####'), N)
        sc = bpy.context.scene
        if still:
            for fr in still:
                f = max(1, min(N, round(fr * (N - 1)) + 1)); sc.frame_set(f)
                sc.render.filepath = os.path.join(d, 'still_%04d' % f); bpy.ops.render.render(write_still=True)
        else:
            bpy.ops.render.render(animation=True)
        print('DONE', sid, N, flush=True)
