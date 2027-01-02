"""Sedan mewah merah lewat 60-an (prosedur, bpy) — untuk syot Spa 1971 / kabus / cangkuk.
Bukan replika tepat: siluet sedan besar 4 pintu, gril menegak krom, lampu depan tegak, bumper krom, rim lumba lebar, nombor 35.
Paksi: +X = depan, +Y = kiri kereta, Z = atas. Asal = tengah kereta di atas tanah."""
import bpy, bmesh, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real'))
import realenv as R

L2 = 2.50          # separuh panjang
WB = 1.42          # separuh jarak roda
TR = 0.76          # separuh trek
RW = 0.335         # jejari tayar


def _lerp(a, b, t): return a + (b - a) * t


def _interp(tbl, x):
    if x <= tbl[0][0]: return tbl[0][1]
    for (x0, v0), (x1, v1) in zip(tbl, tbl[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t); return _lerp(v0, v1, t)
    return tbl[-1][1]


# profil sisi badan bawah (x -> z atas) dan separuh lebar
TOP = [(-2.52, 0.80), (-2.42, 0.88), (-2.0, 0.905), (-1.3, 0.915), (1.0, 0.905), (2.2, 0.86), (2.42, 0.82), (2.53, 0.74)]
BOT = [(-2.52, 0.36), (-2.3, 0.30), (2.3, 0.30), (2.53, 0.33)]
HWD = [(-2.52, 0.83), (-2.35, 0.88), (-1.9, 0.895), (1.9, 0.895), (2.35, 0.875), (2.53, 0.82)]


def _section(hw, zb, zt, n=36):
    """keratan rentas (y,z) badan: segi empat bucu bulat + lengkung sisi halus (tumblehome di atas garis pinggang)."""
    pts = []
    rt, rb = 0.07, 0.09
    # dari tengah bawah, ikut lawan jam (sebelah +y dahulu), kemudian cermin
    half = []
    K = n // 2
    for i in range(K + 1):
        u = i / K                      # 0 = bawah tengah, 1 = atas tengah
        if u < 0.18:                   # lantai
            t = u / 0.18; half.append((hw * 0.9 * t, zb))
        elif u < 0.3:                  # bucu bawah
            t = (u - 0.18) / 0.12; a = -math.pi / 2 + t * math.pi / 2
            half.append((hw - rb + rb * math.cos(a) - 0.01, zb + rb + rb * math.sin(a)))
        elif u < 0.7:                  # sisi (sedikit cembung)
            t = (u - 0.3) / 0.4; z = _lerp(zb + rb, zt - rt, t)
            half.append((hw + 0.012 * math.sin(t * math.pi) - 0.01 * t, z))
        elif u < 0.82:                 # bucu atas
            t = (u - 0.7) / 0.12; a = t * math.pi / 2
            half.append((hw - 0.01 - rt + rt * math.cos(a), zt - rt + rt * math.sin(a)))
        else:                          # bumbung bonet (sedikit melengkung)
            t = (u - 0.82) / 0.18; y = (hw - 0.01 - rt) * (1 - t)
            half.append((y, zt + 0.012 * (1 - (y / hw) ** 2)))
    right = [(-y, z) for y, z in reversed(half[1:-1])]
    return half + right


def _loft(name, stations, cap=True):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); rings = []
    for x, sec in stations: rings.append([bm.verts.new((x, y, z)) for y, z in sec])
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(n): bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
    if cap:
        for r, flip in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in r), Vector()) / n)
            for j in range(n):
                f = (r[j], r[(j + 1) % n], c) if not flip else (r[(j + 1) % n], r[j], c)
                bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return o


def _smooth(o, ang=35):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    except Exception: bpy.ops.object.shade_smooth()
    o.select_set(False)


def paint_mat(wet=0.0, col=(0.42, 0.012, 0.012)):
    """Cat merah padu + lapisan jernih. wet>0: manik air (Voronoi) pada lapisan jernih."""
    m = bpy.data.materials.new('redpaint'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.32
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.025
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # garis celah pintu/bonet (gelap nipis) ikut koordinat objek
    gaps = [(-0.02, 'x'), (1.02, 'x'), (-1.05, 'x')]
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    acc = None
    for g, ax in gaps:
        sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = g
        nt.links.new(sep.outputs[0], sub.inputs[0])
        ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(sub.outputs[0], ab.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0035; nt.links.new(ab.outputs[0], lt.inputs[0])
        if acc is None: acc = lt
        else:
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(acc.outputs[0], mx.inputs[0]); nt.links.new(lt.outputs[0], mx.inputs[1]); acc = mx
    # hanya pada sisi (z 0.32..0.9)
    zr = nt.nodes.new('ShaderNodeMapRange'); zr.inputs['From Min'].default_value = 0.88; zr.inputs['From Max'].default_value = 0.9
    zr.inputs['To Min'].default_value = 1; zr.inputs['To Max'].default_value = 0; nt.links.new(sep.outputs[2], zr.inputs['Value'])
    gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; nt.links.new(acc.outputs[0], gm.inputs[0]); nt.links.new(zr.outputs[0], gm.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt.links.new(gm.outputs[0], mix.inputs['Factor'])
    mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (0.01, 0.0, 0.0, 1); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    # 'orange peel' halus
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 180; nz.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.03; nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if wet:
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = 90; vo.inputs['Randomness'].default_value = 1
        nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.32
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; mr.interpolation_type = 'SMOOTHSTEP'
        nt.links.new(vo.outputs['Distance'], mr.inputs['Value'])
        cb = nt.nodes.new('ShaderNodeBump'); cb.inputs['Strength'].default_value = 0.35 * wet; cb.inputs['Distance'].default_value = 0.003
        nt.links.new(mr.outputs[0], cb.inputs['Height']); nt.links.new(cb.outputs[0], b.inputs['Coat Normal'])
    return m


def glass_mat(tint=(0.5, 0.56, 0.54)):
    m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = 0.0
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.52
    return m


def tube(name, pts, r, m, res=6, flat=1.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    if flat != 1.0: o.scale = (1, 1, flat)
    return o


def lathe(name, prof, m, steps=64, axis='Y'):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); rings = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        rings.append([bm.verts.new((r * math.cos(a), z, r * math.sin(a))) for r, z in prof])   # paksi putaran = Y
    for i in range(steps):
        r0, r1 = rings[i], rings[(i + 1) % steps]
        for j in range(len(prof) - 1): bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(m); return o


def wheel(name, parent, loc, side, mats):
    """tayar (bahu bulat, dinding sisi bertulisan kasar tiada) + rim lumba 'fuchs-like' berjejari 5 + nat."""
    rub, rim, dark = mats
    w = 0.13; r = RW
    prof = [(0.205, -w * 0.78), (0.215, -w), (0.27, -w * 1.02), (r - 0.03, -w * 0.98), (r - 0.006, -w * 0.8), (r, -w * 0.55),
            (r, w * 0.55), (r - 0.006, w * 0.8), (r - 0.03, w * 0.98), (0.27, w * 1.02), (0.215, w), (0.205, w * 0.78)]
    t = lathe(name + 'tyre', prof, rub, steps=96)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.parent = parent; root.location = loc
    spin = bpy.data.objects.new(name + 'spin', None); bpy.context.scene.collection.objects.link(spin); spin.parent = root
    t.parent = spin
    # rim: bibir, piring, 5 jejari, hab
    s = side
    rp = [(0.205, -w * 0.78 * s), (0.2, -w * 0.5 * s), (0.196, w * 0.3 * s), (0.2, w * 0.82 * s), (0.212, w * 0.9 * s), (0.2, w * 0.95 * s)]
    if s < 0: rp = rp[::-1]
    lip = lathe(name + 'rim', [(a, b) for a, b in rp], rim, steps=96); lip.parent = spin
    face = lathe(name + 'face', [(0.19, w * 0.55 * s), (0.15, w * 0.6 * s), (0.07, w * 0.78 * s), (0.045, w * 0.9 * s), (0.0, w * 0.92 * s)], dark, steps=64)
    face.parent = spin
    for k in range(5):
        a = 2 * math.pi * k / 5
        bpy.ops.mesh.primitive_cube_add(size=1); sp_ = bpy.context.object; sp_.name = name + 'spoke'
        sp_.scale = (0.045, 0.03, 0.15); sp_.location = (0.095 * math.cos(a), w * 0.72 * s, 0.095 * math.sin(a))
        sp_.rotation_euler = (0, -a + math.pi / 2, 0); R.assign(sp_, rim); sp_.parent = spin
        bv = sp_.modifiers.new('b', 'BEVEL'); bv.width = 0.01; bv.segments = 3
        bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.011, depth=0.03); nt_ = bpy.context.object
        nt_.rotation_euler = (math.pi / 2, 0, 0); nt_.location = (0.055 * math.cos(a + 0.6), w * 0.9 * s, 0.055 * math.sin(a + 0.6))
        R.assign(nt_, rim); nt_.parent = spin
    hub = R.cyl(name + 'hub', (0, w * 0.93 * s, 0), 0.04, 0.03, rim, verts=32, rot=(math.pi / 2, 0, 0)); hub.parent = spin
    # cakera brek gelap di dalam
    disc = R.cyl(name + 'disc', (0, -0.02 * s, 0), 0.15, 0.02, R.mat('disc', (0.12, 0.11, 0.1), 0.45, metal=1.0, noise_bump=0.3), verts=48, rot=(math.pi / 2, 0, 0))
    disc.parent = root
    return root, spin


def sedan(name='redcar', wet=0.0, lights_on=False, number='35'):
    paint = paint_mat(wet)
    chrome = R.mat('chrome', (0.92, 0.92, 0.92), 0.05, metal=1.0)
    rub = R.mat('rubber', (0.025, 0.025, 0.025), 0.55, noise_bump=0.4, noise_scale=600)
    rimm = R.mat('rimalu', (0.62, 0.62, 0.6), 0.28, metal=1.0, noise_bump=0.2)
    dark = R.mat('rimdark', (0.03, 0.03, 0.03), 0.45, metal=0.5)
    black = R.mat('trimblack', (0.015, 0.015, 0.015), 0.5)
    glass = glass_mat()
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)

    # ---- badan bawah
    xs = [-2.52 + i * (5.05 / 70) for i in range(71)]
    st = [(x, _section(_interp(HWD, x), _interp(BOT, x), _interp(TOP, x))) for x in xs]
    body = _loft(name + 'body', st)
    # lengkung roda (boolean)
    for sx in (-WB, WB):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=RW + 0.055, depth=2.4, location=(sx, 0, RW + 0.02), rotation=(math.pi / 2, 0, 0))
        cut = bpy.context.object
        bo = body.modifiers.new('arch', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier=bo.name)
        bpy.data.objects.remove(cut)
    body.data.materials.clear(); body.data.materials.append(paint); body.data.materials.append(black)
    for p in body.data.polygons:      # permukaan terowong lengkung roda = hitam
        c = p.center
        if min(math.hypot(c.x - sx, c.z - (RW + 0.02)) for sx in (-WB, WB)) < RW + 0.065 and abs(c.y) < 0.87: p.material_index = 1
    body.parent = root; _smooth(body, 40)
    wn = body.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True

    # ---- rumah kaca (greenhouse): hirisan mendatar segi empat bucu bulat
    gh = bpy.data.meshes.new(name + 'gh'); go = bpy.data.objects.new(name + 'gh', gh); bpy.context.scene.collection.objects.link(go)
    bm = bmesh.new(); rings = []; NZ = 14; NP = 72
    for k in range(NZ + 1):
        t = k / NZ; tc = 1 - (1 - t) ** 1.6
        z = _lerp(0.905, 1.405, t)
        xf = _lerp(1.0, 0.30, tc ** 0.9); xr = _lerp(-1.32, -0.72, tc ** 0.8); hw = _lerp(0.80, 0.66, t ** 1.3)
        rc = _lerp(0.22, 0.3, t); cx = (xf + xr) / 2; hx = (xf - xr) / 2
        ring = []
        for i in range(NP):
            a = 2 * math.pi * i / NP; ca, sa = math.cos(a), math.sin(a)
            # superelips (bucu bulat)
            p = 4.0
            x = cx + hx * math.copysign(abs(ca) ** (2 / p), ca); y = hw * math.copysign(abs(sa) ** (2 / p), sa)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(NP): bm.faces.new((r0[j], r0[(j + 1) % NP], r1[(j + 1) % NP], r1[j]))
    ctr = bm.verts.new(sum((v.co for v in rings[-1]), Vector()) / NP)
    for j in range(NP): bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NP], ctr))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(gh); bm.free()
    go.data.materials.append(paint); go.data.materials.append(glass); go.data.materials.append(black)
    for p in gh.polygons:
        c = p.center; n = p.normal
        mi = 1  # kaca
        if n.z > 0.75 or c.z > 1.37 or c.z < 0.93: mi = 0
        else:
            front = n.x > 0.55; rear = n.x < -0.55
            if (front or rear) and abs(c.y) > 0.56: mi = 0                    # tiang A / C
            if not (front or rear):
                if abs(c.x + 0.05) < 0.055: mi = 2                          # tiang B (hitam)
                if c.x < -0.98 and c.z > 0.95: mi = 0                       # tiang C lebar
        p.material_index = mi
    # ketebalan sedikit supaya kaca berbias betul
    so = go.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.006; so.offset = -1
    go.parent = root; _smooth(go, 30)

    # ---- dalaman gelap (tempat duduk, papan pemuka)
    inm = R.mat('interior', (0.008, 0.007, 0.006), 0.75, noise_bump=0.5)
    R.box(name + 'dash', (0.78, 0, 0.98), (0.3, 1.5, 0.16), inm).parent = root
    for sx in (0.05, -0.85):
        for sy in ((-0.38, 0.38) if sx > 0 else (0,)):
            s = R.box(name + 'seat', (sx, sy, 0.75), (0.5, 0.5 if sx > 0 else 1.45, 0.25), inm, bevel=0.06); s.parent = root
            b = R.box(name + 'back', (sx - 0.25, sy, 1.05), (0.12, 0.5 if sx > 0 else 1.45, 0.55), inm, bevel=0.05); b.parent = root
    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.014, location=(0.55, 0.38, 1.08), rotation=(0, math.radians(65), 0))
    sw = bpy.context.object; R.assign(sw, inm); sw.parent = root
    R.box(name + 'floorin', (0, 0, 0.45), (3.0, 1.6, 0.05), inm).parent = root

    # ---- muka depan: gril krom menegak + lampu tegak
    gx = 2.53
    R.box(name + 'grillframe', (gx + 0.01, 0, 0.6), (0.05, 0.44, 0.3), chrome, bevel=0.012).parent = root
    R.box(name + 'grillin', (gx + 0.02, 0, 0.6), (0.04, 0.38, 0.25), black).parent = root
    for i in range(11):
        R.box(name + 'gbar', (gx + 0.04, -0.17 + i * 0.034, 0.6), (0.012, 0.008, 0.24), chrome).parent = root
    R.box(name + 'gcap', (gx - 0.02, 0, 0.765), (0.1, 0.45, 0.025), chrome, bevel=0.008).parent = root
    lens_m = R.mat('lens', (0.9, 0.9, 0.85), 0.05, trans=0.9, ior=1.5)
    lamp_emit = R.mat('lampemit', (1, 0.92, 0.75), 0.2, emit=(40.0 if lights_on else 0.0), emit_col=(1.0, 0.9, 0.72))
    for sy in (-1, 1):
        y = sy * 0.58
        R.box(name + 'hlbezel', (gx - 0.05, y, 0.6), (0.05, 0.3, 0.3), chrome, bevel=0.02).parent = root
        R.box(name + 'hlback', (gx - 0.04, y, 0.6), (0.04, 0.26, 0.26), R.mat('refl', (0.8, 0.8, 0.8), 0.15, metal=1.0)).parent = root
        for dz in (0.07, -0.07):   # dua lampu bulat bertindan di belakang kanta
            e = R.cyl(name + 'hl', (gx - 0.015, y, 0.6 + dz), 0.055, 0.01, lamp_emit, verts=32, rot=(0, math.pi / 2, 0)); e.parent = root
        k = R.box(name + 'hllens', (gx - 0.005, y, 0.6), (0.012, 0.26, 0.26), lens_m, bevel=0.01); k.parent = root
        # lampu isyarat bawah
        R.box(name + 'ind', (gx - 0.0, sy * 0.58, 0.41), (0.02, 0.16, 0.05), R.mat('amber', (0.9, 0.4, 0.05), 0.2, emit=(3.0 if lights_on else 0.0))).parent = root
    # ---- bumper krom depan & belakang (bar melengkung)
    for xe, sgn in ((2.56, 1), (-2.55, -1)):
        pts = [(xe - sgn * 0.32, -0.9, 0.42), (xe - sgn * 0.05, -0.8, 0.42), (xe + sgn * 0.02, 0, 0.42), (xe - sgn * 0.05, 0.8, 0.42), (xe - sgn * 0.32, 0.9, 0.42)]
        bb = tube(name + 'bumper', pts, 0.055, chrome, flat=0.6); bb.parent = root
        bb.location.z = 0.42 * (1 - 0.6)
        for sy in (-0.35, 0.35):   # pengawal bumper menegak
            R.box(name + 'guard', (xe + sgn * 0.02, sy, 0.44), (0.06, 0.05, 0.16), chrome, bevel=0.02).parent = root
    # ---- belakang: lampu merah, plat
    tail = R.mat('tail', (0.5, 0.02, 0.01), 0.15, emit=(6.0 if lights_on else 0.3), emit_col=(1.0, 0.05, 0.02))
    for sy in (-1, 1):
        R.box(name + 'tail', (-2.535, sy * 0.66, 0.66), (0.03, 0.26, 0.14), tail, bevel=0.01).parent = root
        R.box(name + 'tailchrome', (-2.53, sy * 0.66, 0.66), (0.025, 0.29, 0.17), chrome, bevel=0.01).parent = root
    R.box(name + 'plate', (-2.535, 0, 0.55), (0.01, 0.5, 0.11), R.mat('plate', (0.8, 0.8, 0.78), 0.4)).parent = root
    # ---- jalur krom sisi, pemegang pintu, cermin
    for sy in (-1, 1):
        tube(name + 'belt', [(-2.3, sy * 0.886, 0.89), (0, sy * 0.897, 0.897), (2.2, sy * 0.872, 0.86)], 0.006, chrome).parent = root
        tube(name + 'sill', [(-1.0, sy * 0.88, 0.33), (0, sy * 0.885, 0.33), (1.0, sy * 0.88, 0.33)], 0.012, chrome).parent = root
        for hx in (0.62, -0.42):
            R.box(name + 'handle', (hx, sy * 0.905, 0.82), (0.13, 0.02, 0.025), chrome, bevel=0.008).parent = root
        m_ = R.box(name + 'mirror', (0.92, sy * 0.98, 0.98), (0.08, 0.1, 0.06), chrome, bevel=0.02); m_.parent = root
        R.box(name + 'mirrorarm', (0.93, sy * 0.92, 0.93), (0.03, 0.08, 0.02), chrome).parent = root
        # bulatan nombor pada pintu
        if number:
            disc = R.cyl(name + 'numdisc', (0.3, sy * 0.907, 0.62), 0.2, 0.004, R.mat('numwhite', (0.85, 0.84, 0.8), 0.35, coat=1.0, coat_rough=0.03),
                         verts=64, rot=(math.pi / 2, 0, 0)); disc.parent = root
            tx = R.text(number, (0.3, sy * 0.912, 0.62), 0.24, R.mat('numblack', (0.01, 0.01, 0.01), 0.4), rot=(math.pi / 2, 0, 0 if sy < 0 else math.pi),
                        extrude=0.0008, bevel=0.0)
            tx.parent = root
    # ---- roda
    wheels = []
    for sx in (-WB, WB):
        for sy in (-1, 1):
            rt, spin = wheel(name + 'wh', root, (sx, sy * TR, RW), sy, (rub, rimm, dark))
            wheels.append(spin)
    return root, wheels


def roll_wheels(wheels, dist_fn, N):
    """putaran roda ikut jarak (tiada gelincir): sudut = jarak / jejari."""
    for f in range(1, N + 1):
        a = dist_fn(f) / RW
        for s in wheels:
            s.rotation_euler = (0, a, 0); s.keyframe_insert('rotation_euler', frame=f)
