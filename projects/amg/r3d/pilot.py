"""PILOT Bahagian 2 (Director's Correction V2): bengkel Jerman Barat 1960-an, dibina semula untuk kejelasan, kedalaman & sentuhan.
  bl/bin/python pilot.py <out_dir> <w> <h> <spp> <STILL_A|STILL_B|STILL_C> [--frame f]
Set: lantai konkrit usang, dinding plaster + dado cat hijau, tingkap rangka keluli (kunci cahaya tingkap luas dari kiri),
lampu sangkar tergantung (praktikal), bangku kerja kayu, rak, kabinet laci, mesin gerudi lama, prop CC0 Poly Haven.
Kamera: setara full-frame pada sisi panjang (sensor menegak 36 mm) — 85 mm = lensa 85 mm kamera FF dipegang menegak.
Semua aset: Poly Haven CC0, MPFB/MakeHuman CC0, geometri prosedur sendiri. Tiada gambar internet."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real')); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import realenv as R
FPS = 30
R.FPS = FPS
import amg1, amg2, life as L, sedan as SD
SCR = amg1.SCR
PALM_DOWN_R = amg2.PALM_DOWN_R


# ------------------------------------------------------------------ utiliti
def ffcam(lens, fstop=2.8):
    cam = R.camera(lens, fstop); cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36.0; return cam


def place(cam, loc, tgt, focus=None, lens=None):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if lens: cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length


def model(name, loc, rotz=0.0, scale=1.0, tilt=None):
    root, new = R.import_model(name, loc=loc, rotz=math.radians(rotz), scale=scale)
    if tilt: root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rotz))
    return root


def empty(name, loc=(0, 0, 0), parent=None, rot=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    if rot is not None: e.rotation_euler = rot
    return e


# ------------------------------------------------------------------ bahan khas
def rag_mesh(name, loc, size=(0.34, 0.3), rotz=0.0, drape=0.0, seed=1, col=(0.42, 0.36, 0.3)):
    """kain buruk berminyak: grid berkedut (hingar + lipatan), sedikit terjuntai di tepi (drape: jatuh selepas x>0)"""
    rnd = random.Random(seed); from mathutils import noise
    bm = bmesh.new(); nx, ny = 44, 40; vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx - 0.5, j / ny - 0.5; x, y = u * size[0], v * size[1]
            z = 0.012 * noise.noise(Vector((x * 14 + seed, y * 14, 0.3))) + 0.006 * noise.noise(Vector((x * 40, y * 40 + seed, 1.7)))
            z += 0.008 * max(0, math.sin(x * 38 + seed)) * (0.5 + 0.5 * noise.noise(Vector((y * 9, seed, 0))))
            if drape and x > drape: d = x - drape; z -= d * d * 9 + d * 0.6; x = drape + d * 0.55
            row.append(bm.verts.new((x, y, max(z, -0.4) + 0.004)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(rotz))
    for p in me.polygons: p.use_smooth = True
    so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.002
    m = R.pbr(name + 'm', 'fabric_pattern_05', scale=6, tint=col, rough_mul=1.0, normal=1.2) if False else None
    m = bpy.data.materials.new(name + 'm'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 6
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
    cr.color_ramp.elements[0].color = (col[0] * 0.25, col[1] * 0.22, col[2] * 0.2, 1); cr.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.45; rr.inputs['To Max'].default_value = 0.95   # kesan minyak = lebih licin
    nt.links.new(nz.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
    b.inputs['Sheen Weight'].default_value = 0.4
    o.data.materials.append(m); return o


def hex_nut(name, loc, r=0.0085, h=0.008, m=None, rotz=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=loc, rotation=(0, 0, math.radians(rotz))); o = bpy.context.object; o.name = name
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.0009; bv.segments = 2
    if m: R.assign(o, m)
    return o


# ------------------------------------------------------------------ set bengkel
def window(x, y, z, w, h, rotz, frame_m, glass_m, grime_m, panes=(4, 5)):
    """tingkap rangka keluli berpetak (kilang 1950/60-an) + ambang konkrit"""
    root = empty('win', (x, y, z), rot=(0, 0, math.radians(rotz)))
    nx, ny = panes; t = 0.035
    for i in range(nx + 1): R.box('wm', (-w / 2 + i * w / nx, 0, h / 2), (t, 0.06, h + t), frame_m).parent = root
    for j in range(ny + 1): R.box('wt', (0, 0, j * h / ny), (w + t, 0.06, t * 0.8), frame_m).parent = root
    g = R.box('glass', (0, 0.0, h / 2), (w, 0.006, h), glass_m); g.parent = root
    g.visible_shadow = True
    R.box('sill', (0, -0.08, -0.04), (w + 0.12, 0.22, 0.06), grime_m).parent = root
    return root


def caged_lamp(loc, energy=120, temp=(1.0, 0.72, 0.42), drop=0.9):
    """lampu sangkar tergantung (model CC0) + mentol filamen + lampu titik (praktikal)"""
    root = model('caged_hanging_light', (loc[0], loc[1], loc[2]), 0)
    bulb_m = R.mat('bulbm', (1, 0.9, 0.75), 0.2, emit=24.0, emit_col=temp)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(loc[0], loc[1], loc[2] - 0.62)); b = bpy.context.object; R.assign(b, bulb_m); b.visible_shadow = False
    Lp = R.light('POINT', (loc[0], loc[1], loc[2] - 0.66), energy, temp, size=0.03, name='cage')
    return root, Lp


EZ = 0.62                                              # dudukan enjin: atas penutup kam ~1.23 m (paras kerja)


def workshop(evening=0.0, engine=True):
    """bengkel pembangunan enjin, Jerman Barat lewat 1960-an. Paksi: enjin di asal (paksi panjang X); dinding tingkap x=-5;
    dinding pintu/jam y=-3.2 (belakang jurutera); bangku kerja di dinding y=+4.6 (di belakang kamera utama)."""
    floor = R.pbr('floor', 'concrete_floor_worn_001', scale=0.45, tint=(0.66, 0.64, 0.6), rough_mul=1.0)
    R.box('floor', (0, 0.5, -0.05), (10.6, 8.6, 0.1), floor)
    # tompok minyak di lantai sekitar dudukan enjin
    oil = R.mat('oilstain', (0.02, 0.018, 0.015), 0.18)
    for k, (px, py, s) in enumerate(((0.2, 0.15, 0.5), (-0.5, -0.3, 0.32), (0.7, 0.5, 0.26), (-1.6, -1.9, 0.4), (1.9, -2.2, 0.3))):
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=s, fill_type='NGON', location=(px, py, 0.0015)); c = bpy.context.object
        for v in c.data.vertices: v.co *= 0.65 + 0.35 * random.Random(k * 7 + v.index).random()
        c.scale = (1, 0.6 + 0.3 * (k % 2), 1); R.assign(c, oil)
        mm = oil.copy(); mm.name = 'oil%d' % k; c.data.materials[0] = mm; mm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.55
    plaster = R.pbr('plaster', 'painted_plaster_wall', scale=1.6, tint=(0.78, 0.76, 0.7), box=True)
    dado = R.pbr('dado', 'painted_plaster_wall', scale=1.6, tint=(0.28, 0.38, 0.33), rough_mul=0.7, box=True)
    brick = R.pbr('brick', 'brick_wall_02', scale=0.55, tint=(0.75, 0.68, 0.62))
    H = 4.3
    def wall(name, loc, dims, lower=dado, upper=plaster, dado_h=1.45, axis='x'):
        x, y = loc; w = dims
        if axis == 'x':
            R.box(name + 'D', (x, y, dado_h / 2), (w, 0.2, dado_h), lower); R.box(name + 'U', (x, y, dado_h + (H - dado_h) / 2), (w, 0.2, H - dado_h), upper)
        else:
            R.box(name + 'D', (x, y, dado_h / 2), (0.2, w, dado_h), lower); R.box(name + 'U', (x, y, dado_h + (H - dado_h) / 2), (0.2, w, H - dado_h), upper)
    # dinding pintu (y=-3.2): pintu kayu berkembar terbuka di kanan (x 1.9..3.5), jam di atas
    wall('wS1', (-1.7, -3.2), 7.2); wall('wS2', (4.4, -3.2), 1.8); R.box('wS3', (2.7, -3.2, 3.55), (1.6, 0.2, 1.5), plaster)
    R.box('wS3d', (2.7, -3.2, 2.86), (1.66, 0.24, 0.1), R.mat('lintel', (0.24, 0.2, 0.16), 0.7, noise_bump=0.6))
    # dinding bangku (y=+4.6): bata terdedah
    R.box('wN', (0, 4.7, H / 2), (10.6, 0.2, H), brick)
    # dinding kanan x=+5.2 (papan alat) ; dinding tingkap x=-5.2
    wall('wE', (5.2, 0.5), 8.6, axis='y')
    R.box('wWlow', (-5.2, 0.5, 0.55), (0.2, 8.6, 1.1), dado); R.box('wWtop', (-5.2, 0.5, 3.75), (0.2, 8.6, 1.1), plaster)
    for yy in (-2.9, -0.3, 2.3, 4.5): R.box('wWpier', (-5.2, yy, 2.15), (0.2, 0.5, 2.1), plaster)
    frame_m = R.mat('winframe', (0.09, 0.1, 0.1), 0.45, metal=0.7, noise_bump=0.5)
    glass_m = R.mat('winglass', (0.9, 0.93, 0.92), 0.08, trans=1.0, ior=1.45)
    for yc in (-1.6, 1.0, 3.4):
        window(-5.18, yc, 1.1, 2.05, 2.1, -90, frame_m, glass_m, R.mat('sillm', (0.4, 0.39, 0.37), 0.8, noise_bump=0.6))
    # siling: rasuk keluli + papan
    beam = R.mat('beam', (0.08, 0.08, 0.08), 0.55, metal=0.6, noise_bump=0.6)
    R.box('ceil', (0, 0.5, H + 0.05), (10.6, 8.6, 0.1), R.pbr('ceilm', 'worn_planks', scale=0.5, tint=(0.35, 0.33, 0.3)))
    for xx in (-3.2, -0.8, 1.6, 4.0): R.box('beam', (xx, 0.5, H - 0.15), (0.16, 8.6, 0.3), beam)
    # luar: HDRI + matahari (siang -> petang lewat)
    w = R.hdri('autumn_field', strength=1.0 - 0.5 * evening, rotz=math.radians(200))
    if evening:                                          # langit petang: darab tona jingga
        nt = w.node_tree; bg = nt.nodes['Background']; env = [n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'][0]
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = evening
        mx.inputs[7].default_value = (1.0, 0.62, 0.38, 1); nt.links.new(env.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs['Color'])
    sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(1.2)
    sun.energy = 4.2 - 1.2 * evening; sun.color = (1.0, 0.93 - 0.3 * evening, 0.85 - 0.45 * evening)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so)
    el = 38 - 33 * evening
    so.rotation_euler = (math.radians(90 - el), 0, math.radians(-62 - 56 * evening))    # cahaya masuk dari tingkap kiri (x-)
    # langit bocor lembut dari tingkap (bantu GI di sampel rendah)
    for yc in (-1.6, 1.0, 3.4):
        Lw = R.light('AREA', (-5.0, yc, 2.15), 260 - 120 * evening, (0.85, 0.9, 1.0), size=2.0, target=(0, yc, 1.2), name='winsky'); Lw.data.shape = 'RECTANGLE'; Lw.data.size_y = 2.0
    # lampu sangkar (praktikal, tungsten)
    for (lx, ly) in ((0.1, 0.3), (-2.6, 2.6), (2.6, 2.8), (2.4, -1.6)):
        caged_lamp((lx, ly, H - 0.3), energy=70 + 60 * evening)
    # ---- perabot & prop
    wood = R.pbr('benchtop', 'wood_table_worn', scale=0.9, box=True, tint=(0.62, 0.52, 0.42))
    steel = R.mat('benchsteel', (0.12, 0.13, 0.13), 0.5, metal=0.7, noise_bump=0.6)
    # bangku kerja panjang di dinding bata
    R.box('bench', (-1.2, 4.25, 0.88), (4.2, 0.75, 0.07), wood, bevel=0.01)
    for bx in (-3.2, -1.2, 0.8):
        for by in (3.95, 4.55): R.box('bleg', (bx, by, 0.44), (0.06, 0.06, 0.88), steel)
    R.box('bshelf', (-1.2, 4.25, 0.18), (4.1, 0.7, 0.03), wood)
    model('bench_vice_01', (-2.6, 4.02, 0.915), 90, scale=1.0)
    # papan alat (hardboard berlubang) + alat tergantung
    peg = R.mat('pegboard', (0.36, 0.3, 0.22), 0.8, noise_bump=0.5)
    R.box('pegb', (-1.0, 4.58, 1.75), (2.4, 0.02, 1.0), peg)
    for k, (nm, dx, dz, rz, tl) in enumerate((('combination_wrench', -0.9, 0.05, 0, (90, 0)), ('combination_wrench', -0.8, 0.02, 0, (90, 0)), ('pipe_wrench', -0.45, 0.0, 0, (0, 0)),
                                              ('cross_pein_hammer', -0.1, 0.0, 0, (0, 0)), ('pliers', 0.2, 0.08, 0, (0, 0)), ('tongue_groove_pliers', 0.45, 0.02, 0, (90, 0)),
                                              ('screwdrivers_02', 0.8, 0.05, 0, (90, 0)))):
        r_ = model(nm, (-1.0 + dx, 4.54, 1.75 + dz), 0, tilt=(tl[0], tl[1]))
    model('metal_toolbox', (0.2, 4.3, 0.915), 190)
    model('oil_tin', (-0.5, 4.35, 0.915), 20); model('small_oil_can_01', (-0.25, 4.1, 0.915), 160)
    model('old_drill_press', (1.9, 4.2, 0.0), 180)
    model('drawer_cabinet', (3.5, 4.35, 0.0), 180)
    model('worn_metal_rack', (-4.6, 3.6, 0.0), 90)
    model('metal_jerrycan', (-4.55, 2.5, 0.0), 80); model('oil_tin', (-4.4, 2.9, 0.0), 0)
    model('old_tyre', (4.75, 1.8, 0.3), 90, tilt=(0, 0)); model('old_tyre', (4.72, 2.35, 0.3), 90)
    model('wooden_crate_02', (4.5, -1.9, 0.0), 0)
    model('tool_cart', (1.35, -0.2, 0.0), 75)
    model('metal_tool_chest', (-3.6, -2.75, 0.0), 0)
    # meja kecil mandur dekat pintu (sampul gaji) + penyangkut kot
    tbl = R.pbr('smalltbl', 'wood_table_worn', scale=1.1, box=True, tint=(0.55, 0.45, 0.36))
    R.box('ptable', (1.2, -2.85, 0.78), (0.9, 0.5, 0.04), tbl, bevel=0.005)
    for tx in (0.8, 1.6):
        for ty in (-3.05, -2.65): R.box('ptleg', (tx, ty, 0.39), (0.04, 0.04, 0.78), tbl)
    hook = R.mat('hook', (0.2, 0.19, 0.18), 0.4, metal=1.0)
    R.box('hookrail', (0.2, -3.08, 1.72), (0.9, 0.03, 0.08), tbl)
    for hx in (-0.15, 0.1, 0.35, 0.55): R.cyl('hook', (hx, -3.02, 1.72), 0.006, 0.08, hook, verts=12, rot=(math.pi / 2, 0, 0))
    # rangka pintu kayu (jenang + ambang atas)
    jamb = R.pbr('jamb', 'worn_planks', scale=1.2, box=True, tint=(0.3, 0.27, 0.22))
    for jx in (1.86, 3.54): R.box('jamb', (jx, -3.2, 1.4), (0.09, 0.26, 2.8), jamb, bevel=0.006)
    R.box('jambtop', (2.7, -3.2, 2.84), (1.77, 0.26, 0.09), jamb, bevel=0.006)
    # pintu kayu berkembar terbuka ke luar + luar (halaman)
    door = R.pbr('door', 'worn_planks', scale=0.9, box=True, tint=(0.38, 0.42, 0.36))
    for sx, a in ((1.9, -115), (3.5, 115)):
        d = empty('doorhinge', (sx, -3.3, 0)); d.rotation_euler = (0, 0, math.radians(a))
        R.box('doorleaf', (0.4 if sx < 2.7 else -0.4, 0, 1.4), (0.8, 0.05, 2.8), door).parent = d
    R.box('yard', (2.7, -8.5, -0.06), (14, 10, 0.1), R.pbr('yard', 'dirty_concrete', scale=0.3, tint=(0.7, 0.68, 0.64)))
    R.box('yardwall', (2.7, -12.5, 1.6), (14, 0.3, 3.2), brick)
    # butiran dinding: konduit elektrik terdedah, kotak fius, suis, soket
    cond = R.mat('conduit', (0.3, 0.31, 0.3), 0.45, metal=0.8, noise_bump=0.4)
    R.cyl('cond1', (-1.6, -3.08, 2.55), 0.014, 6.6, cond, verts=12, rot=(0, math.pi / 2, 0))
    R.cyl('cond2', (-2.3, -3.08, 1.85), 0.014, 1.4, cond, verts=12)
    for cx in (-4.5, -3.0, -1.5, 0.0): R.box('clip', (cx, -3.08, 2.55), (0.03, 0.04, 0.05), cond)
    model('power_box_01', (-2.3, -3.1, 1.3), 180)
    model('utility_box_01', (-2.9, -2.86, 0.0), 180)
    # lukisan teknikal (cetakan sendiri) dipin di dinding + lampu dinding
    bpw = amg2.blueprint_png(os.path.join(SCR, 'blueprint.png'))
    for k, (px, pz, rz) in enumerate(((-0.35, 2.02, 2), (0.22, 1.98, -3))):
        sh = amg1.paper('wallplan%d' % k, (0, 0, 0), (0.5, 0.36), bpw, curl=0.004); sh.rotation_euler = (math.radians(90), math.radians(rz), math.pi); sh.location = (px, -3.085, pz)
        for dx in (-0.23, 0.23): R.cyl('pin', (px + dx, -3.08, pz + 0.16), 0.006, 0.01, R.mat('pinm', (0.6, 0.05, 0.04), 0.4), verts=12, rot=(math.pi / 2, 0, 0))
    model('industrial_wall_lamp', (-1.4, -3.09, 2.35), 180)
    R.light('POINT', (-1.4, -2.95, 2.2), 25, (1.0, 0.72, 0.45), size=0.04, name='walllamp')
    # jam dinding di atas meja (cermin jam: hanya pantulan)
    clock(( 1.2, -3.08, 2.25), 16 * 60 + 59 + 40 / 60)
    # enjin di atas dudukan
    if engine:                                          # sisi masuk (corong krom) ke jurutera (-Y); pengepala ekzos keluli gelap ke +Y
        amg1.engine((0, 0, EZ))
        hm = bpy.data.materials.get('header')
        if hm: hm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.07, 0.06, 0.055, 1); hm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.55
    amg1.haze((0, 0.5, 2.1), (10.2, 8.2, 4.2), density=0.006, col=(1.0, 0.95, 0.88))
    return so


def clock(loc, minutes):
    clk = empty('clock', loc)
    rim = R.cyl('rim', (0, 0.0, 0), 0.19, 0.05, R.mat('clkrim', (0.06, 0.06, 0.06), 0.35, metal=0.6, noise_bump=0.3), verts=64, bevel=0.01, rot=(math.pi / 2, 0, 0)); rim.parent = clk
    face = R.cyl('face', (0, 0.026, 0), 0.172, 0.002, None, verts=64, rot=(math.pi / 2, 0, 0)); face.parent = clk
    fm = bpy.data.materials.new('clkface'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(amg2.clock_png(os.path.join(SCR, 'clock.png')))
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.344, 1 / 0.344, 1)
    mp.inputs['Location'].default_value = (0.5, 0.5, 0); mp.inputs['Scale'].default_value = (-1 / 0.344, 1 / 0.344, 1)   # dilihat dari +Y: cermin paksi x
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0]); nt.links.new(it.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.5
    R.assign(face, fm)
    blk = R.mat('hands', (0.02, 0.02, 0.02), 0.4); redm = R.mat('sechand', (0.6, 0.02, 0.02), 0.4)
    def hand(name, length, width, m, dy, ang):
        piv = empty(name, (0, dy, 0), parent=clk); piv.rotation_euler = (0, -math.radians(ang), 0)
        R.box(name + 'm', (0, 0, length / 2 - 0.02), (width, 0.002, length), m).parent = piv; return piv
    h = minutes / 60.0
    hand('hh', 0.1, 0.012, blk, 0.03, (h % 12) * 30); hand('mh', 0.145, 0.008, blk, 0.033, (minutes % 60) * 6); hand('sh', 0.155, 0.003, redm, 0.036, ((minutes * 60) % 60) * 6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.175, depth=0.004, location=(0, 0.045, 0), rotation=(math.pi / 2, 0, 0)); gl = bpy.context.object
    R.assign(gl, R.mat('clkglass', (1, 1, 1), 0.02, trans=1.0, ior=1.45)); gl.parent = clk
    gl.visible_shadow = False; gl.visible_diffuse = False; gl.visible_transmission = False
    return clk


# ------------------------------------------------------------------ watak
def founders(N, pose='work'):
    """M (pakaian kerja pudar + apron kanvas) di sisi -Y enjin menghadap +Y, tangan kanan pada sepana di nat penutup kam;
    A (kemeja kerja cerah + seluar gelap) di kiri M memegang lukisan. Kedua-dua menghadap enjin (dan kamera utama di +Y)."""
    M = amg2.man('melcher', (0.28, -0.66, 0), 180, N, seed=2)
    A = amg2.man('aufrecht', (-0.5, -0.82, 0), 172, N, seed=1)
    bpy.context.view_layer.update()
    return A, M


def eyes(rig, target):
    """mata (tulang eye.L/R, paksi Y ke depan) sentiasa memandang sasaran — garis pandang jelas"""
    for bn in ('eye.L', 'eye.R'):
        c = rig.pose.bones[bn].constraints.new('DAMPED_TRACK'); c.target = target; c.track_axis = 'TRACK_Y'


def apron_rig(rig):
    """apron kanvas M: dibina dalam ruang rig (pose REHAT), dibalut ke luar pakaian kerja (shrinkwrap), berat tulang dipindah
    dari pakaian kerja (data transfer) -> ikut badan bila membongkok/melangkah."""
    suit = next(c for c in rig.children if c.type == 'MESH' and 'worksuit' in c.name)
    bm = bmesh.new(); nx, nz = 20, 30; vs = []
    for j in range(nz + 1):
        row = []; v = j / nz; z = 0.56 + v * 0.8; half = 0.17 if v > 0.74 else 0.25 + 0.02 * (0.74 - v)
        for i in range(nx + 1):
            u = i / nx - 0.5; x = u * 2 * half; y = -0.115 - 0.035 * (1 - (2 * u) ** 2) - (0.015 if v < 0.5 else 0)
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(nz):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new('apron'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('apron', me); bpy.context.scene.collection.objects.link(o); o.parent = rig
    for p in me.polygons: p.use_smooth = True
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    sw = o.modifiers.new('sw', 'SHRINKWRAP'); sw.target = suit; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'OUTSIDE'; sw.offset = 0.008
    dt = o.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = suit; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    for vg in suit.vertex_groups: o.vertex_groups.new(name=vg.name)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier='sw'); bpy.ops.object.modifier_apply(modifier='dt')
    rig.data.pose_position = 'POSE'
    am = o.modifiers.new('arm', 'ARMATURE'); am.object = rig
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.003
    R.assign(o, R.mat('apronm', (0.16, 0.14, 0.1), 0.85, noise_bump=0.7, noise_scale=1200))
    # tali leher + ikatan pinggang
    return o


def apron(rig):
    """apron kanvas M: panel melengkung di depan badan, diikat pada tulang spine03 (atas) — untuk still."""
    bm = bmesh.new(); nx, nz = 16, 24; vs = []
    for j in range(nz + 1):
        row = []; v = j / nz; z = -0.62 + v * 0.78; half = 0.2 if v > 0.72 else 0.27
        for i in range(nx + 1):
            u = i / nx - 0.5; x = u * 2 * half; y = -0.13 - 0.05 * (1 - (2 * u) ** 2) - (0.02 if v < 0.5 else 0)
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(nz):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new('apron'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('apron', me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.004
    m = R.pbr('apronm', 'fabric_pattern_05', scale=3, tint=(0.33, 0.29, 0.22), normal=1.0) if False else R.mat('apronm', (0.2, 0.17, 0.12), 0.85, noise_bump=0.6, noise_scale=900)
    R.assign(o, m)
    return o


# ------------------------------------------------------------------ STILL
def pay_table():
    """meja mandur: dulang kayu + sampul gaji kraft generik (tiada nama/angka), papan klip, pensel"""
    z = 0.80; tray = R.pbr('tray', 'wood_table_worn', scale=2.0, box=True, tint=(0.5, 0.4, 0.3))
    R.box('traybase', (1.12, -2.86, z + 0.006), (0.38, 0.26, 0.012), tray)
    for dx, dy, sx, sy in ((0, -0.125, 0.38, 0.012), (0, 0.125, 0.38, 0.012), (-0.184, 0, 0.012, 0.26), (0.184, 0, 0.012, 0.26)):
        R.box('trayrim', (1.12 + dx, -2.86 + dy, z + 0.025), (sx, sy, 0.04), tray)
    kraft = [R.mat('kraft%d' % i, c, 0.75, noise_bump=0.4, noise_scale=220) for i, c in enumerate(((0.44, 0.29, 0.15), (0.4, 0.27, 0.14), (0.47, 0.32, 0.17)))]
    rnd = random.Random(5)
    for k in range(9):
        e = R.box('env', (1.12 + rnd.uniform(-0.03, 0.03), -2.86 + rnd.uniform(-0.02, 0.02), z + 0.014 + k * 0.0032), (0.23, 0.12, 0.0025), kraft[k % 3], bevel=0.0008)
        e.rotation_euler = (0, 0, math.radians(rnd.uniform(-6, 6)))
    # satu sampul di luar dulang, sedikit terbuka, slip generik (tiada angka) terkeluar
    e = R.box('env1', (1.44, -2.78, z + 0.004), (0.23, 0.12, 0.0025), kraft[0], bevel=0.0008); e.rotation_euler = (0, 0, math.radians(-14))
    sl = amg1.paper('slip', (1.47, -2.745, z + 0.0068), (0.12, 0.06), amg2.slip_png(os.path.join(SCR, 'slip.png')), rotz=math.radians(-10))
    model('clipboard', (0.86, -2.88, z), 8)
    R.cyl('pencil', (0.98, -2.72, z + 0.004), 0.0035, 0.17, R.mat('pencilm', (0.75, 0.55, 0.1), 0.5), verts=6, rot=(0, math.pi / 2, math.radians(30)))
    model('round_spectacles', (1.52, -2.95, z), -30)


def STILL(which, N=40, fr=20):
    so = workshop(evening=0.75 if which == 'STILL_C' else 0.0)
    if which == 'STILL_C':     # sisipan hujung syif: meja mandur + jam + pintu ke halaman, cahaya petang
        pay_table()
        model('industrial_wall_lamp', (1.78, -3.09, 1.72), 180)          # lampu kerja dinding (dinyalakan petang)
        R.light('SPOT', (1.78, -2.98, 1.6), 60, (1.0, 0.68, 0.38), size=0.05, target=(1.2, -2.8, 0.8), spot=95, blend=0.6, name='tasklamp')
        R.light('SPOT', (3.6, -7.0, 1.9), 3000, (1.0, 0.55, 0.28), size=0.3, target=(2.2, -1.5, 0.0), spot=25, blend=0.5, name='doorsun')
        c = [float(v) for v in os.environ.get('CCAM', '-0.2,-1.0,1.45,1.7,-3.1,1.35,28,5.6').split(',')]
        cam = ffcam(c[6], c[7])
        place(cam, tuple(c[0:3]), tuple(c[3:6]), focus=(1.15, -2.86, 0.86))
        return cam, fr
    ez = EZ
    chrome = R.mat('nutm', (0.55, 0.54, 0.52), 0.35, metal=1.0, noise_bump=0.5, noise_scale=1500)
    # nat sasaran: stud penutup kam ke-2 dari kanan, sisi -Y (dekat M)
    nut = (0.22, -0.1, ez + 0.542)
    A, M = founders(N)
    # ---- sepana pada nat (model CC0: hujung cincin di -Y tempatan, y=-0.147)
    piv = empty('wrpiv', nut)
    wr_root, _ = R.import_model('combination_wrench'); wr_root.parent = piv; wr_root.location = (0, 0.147, 0.004)
    piv.rotation_euler = (0, 0, math.radians(225))   # pemegang menghala ke tangan kanan M (ke -Y, +X)
    grip = empty('grip', (0, 0.235, 0.008), parent=piv)
    bpy.context.view_layer.update()
    tgt = empty('handT', (-0.065, 0.0, 0.03), parent=grip)
    ik = M.pose.bones['lowerarm02.R'].constraints.new('IK'); ik.target = tgt; ik.chain_count = 4
    pole = empty('pole', (0.9, -1.2, 0.8)); ik.pole_target = pole; ik.pole_angle = math.radians(-90)
    hq = empty('handQ', parent=grip, rot=PALM_DOWN_R.to_euler())
    cr = M.pose.bones['wrist.R'].constraints.new('COPY_ROTATION'); cr.target = hq
    L.fingers(M, 'R', N, FPS, curl=70, seed=4, amp=2)
    # tangan kiri M menahan penutup kam
    if which != 'STILL_B': tl = amg2.ik_hand(M, 'L', (0.02, -0.06, ez + 0.625), (0.0, -1.6, 0.8), curl=18)
    lookA = L.aim((0.28, -0.66), 180, (-0.5, -0.82, 1.6))
    L.body(M, N, FPS, seed=2, lean=18 if which != 'STILL_B' else 11, head_pitch=22 if which != 'STILL_B' else 0,
           looks=[(0, (-10, 24) if which != 'STILL_B' else (lookA[0] * 0.8, -6))], sway=0.004)
    # A memegang lukisan kertas dengan dua tangan
    bp = amg2.blueprint_png(os.path.join(SCR, 'blueprint.png'))
    sheet = amg1.paper('plan', (0, 0, 0), (0.42, 0.3), bp, curl=0.01)
    sheet.location = (-0.45, -0.56, 1.06); sheet.rotation_euler = (math.radians(52), 0, math.radians(-4))   # muka lukisan menghadap A
    back = amg1.paper('planback', (0, 0, 0), (0.42, 0.3), amg2.slip_png(os.path.join(SCR, 'slip.png')), curl=0.01)
    back.data.materials[0] = R.mat('paperback', (0.78, 0.8, 0.84), 0.8, noise_bump=0.2); back.parent = sheet; back.location = (0, 0, -0.0015)
    bpy.context.view_layer.update()
    mw = sheet.matrix_world
    amg2.ik_hand(A, 'R', tuple(mw @ Vector((0.19, -0.1, 0.0))), (-0.12, -1.35, 0.8), curl=35)
    amg2.ik_hand(A, 'L', tuple(mw @ Vector((-0.19, -0.1, 0.0))), (-1.12, -1.35, 0.8), curl=35)
    look_M = L.aim((-0.5, -0.82), 172, (0.22, -0.2, 1.45))
    L.body(A, N, FPS, seed=1, lean=6, head_pitch=4, looks=[(0, look_M)], sway=0.006)
    rag_mesh('rag1', (-0.18, 0.04, ez + 0.612), size=(0.26, 0.22), rotz=18, drape=0.06, seed=2, col=(0.5, 0.44, 0.36))
    apron_rig(M)
    eA = empty('eyeA', (0.22, -0.12, ez + 0.55)) if which == 'STILL_A' else empty('eyeA', (-0.48, -0.76, 1.62))   # M: pandang nat / pandang A
    eyes(M, eA); eyes(A, empty('eyeM', (0.3, -0.6, 1.6)))
    if which == 'DBG':
        cam = ffcam(24, 16); place(cam, (1.5, -1.7, 1.5), (0.0, -0.6, 1.0)); return cam, fr
    if which == 'STILL_A':     # makro: tangan + sepana pada nat, cahaya tingkap sisi
        c = [float(v) for v in os.environ.get('ACAM', '0.72,0.0,1.6,0.33,-0.21,1.16,40,5.6').split(',')]
        cam = ffcam(c[6], c[7])
        place(cam, tuple(c[0:3]), tuple(c[3:6]), focus=(0.34, -0.22, 1.18))
    elif which == 'STILL_B':   # dua jurutera, sederhana 50 mm, enjin di latar depan
        c = [float(v) for v in os.environ.get('BCAM', '-0.05,1.55,1.66,-0.1,-0.75,1.46,40,4').split(',')]
        cam = ffcam(c[6], c[7])
        place(cam, tuple(c[0:3]), tuple(c[3:6]), focus=(-0.15, -0.72, 1.5))
    else:                      # sisipan: meja mandur + jam + pintu, petang
        cam = ffcam(40, 2.8)
        place(cam, (0.55, -0.6, 1.45), (1.45, -3.0, 1.55), focus=(1.2, -2.85, 0.85))
    return cam, fr


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    out, w, h, spp, which = args[0], int(args[1]), int(args[2]), int(args[3]), args[4]
    R.reset(); bpy.context.scene.render.fps = FPS
    cam, fr = STILL(which)
    os.makedirs(out, exist_ok=True)
    R.render_setup(w, h, spp, os.path.join(out, which), 40)
    sc = bpy.context.scene; sc.frame_set(fr); sc.render.filepath = os.path.join(out, which)
    bpy.ops.render.render(write_still=True)
    print('DONE', which, flush=True)
