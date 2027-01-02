"""HERO_1971_RED_PIG: rekonstruksi 3D sedan lumba W109 merah #35 (1971), dimodel ikut foto rujukan pengguna (raw/ref, tidak di-commit).
Ciri utama: badan panjang tegak berpanel rata, rumah kaca tinggi bertiang nipis + bingkai krom, gril krom menegak tinggi,
unit lampu depan menegak (lampu bulat atas + bawah + isyarat amber), 4 lampu bantu bulat di depan, lengkung roda dikembangkan,
rim 'deep-dish' perak lebar, lampu belakang mendatar, livery: merah, bulatan #35, panel AMG, sepanduk cermin.
Logo penaja pihak ketiga (minyak, rokok, jeans, dll.) SENGAJA tidak dibuat: cap dagangan. Tempat asal diganti pelekat kosong berwarna.
Paksi: +X depan, +Y kiri kereta, Z atas; asal = tengah tapak roda di tanah. Skala sebenar (meter)."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real')); sys.path.insert(0, HERE)
import realenv as R
import sedan as S

FA, RA = 1.425, -1.425         # gandar depan / belakang (jarak roda 2.85 m, SEL)
TR = 0.765                      # separuh trek (lebar, lumba)
RW = 0.325                      # jejari tayar
FRONT, REAR = 2.43, -2.57       # hujung badan (panjang 5.0 m)
BELT = 0.86                     # garis pinggang
ROOF = 1.365                    # bumbung (direndahkan)
GXF0, GXF1, GXR0, GXR1 = 1.02, 0.40, -1.55, -1.0   # rumah kaca: cermin depan bawah/atas, cermin belakang bawah/atas
FONT = os.path.join(HERE, '..', '..', 'gr86', 'build', 'fonts', 'montserrat-latin-900-normal.ttf')
SCR = '/tmp/claude-0/s/511474633434/scratchpad/assets'


def _i(tbl, x):
    if x <= tbl[0][0]: return tbl[0][1]
    for (x0, v0), (x1, v1) in zip(tbl, tbl[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t); return v0 + (v1 - v0) * t
    return tbl[-1][1]


# profil sisi: atas badan bawah (bonet / pinggang / but) dan bawah (ambang)
TOP = [(REAR - 0.01, 0.70), (REAR + 0.05, 0.80), (REAR + 0.3, 0.855), (-1.6, 0.875), (0.85, 0.865), (1.9, 0.845), (FRONT - 0.12, 0.835), (FRONT, 0.79)]
BOT = [(REAR - 0.01, 0.36), (REAR + 0.35, 0.27), (FRONT - 0.35, 0.25), (FRONT, 0.29)]
HWD = [(REAR - 0.01, 0.84), (REAR + 0.15, 0.885), (-1.9, 0.895), (1.9, 0.895), (FRONT - 0.15, 0.88), (FRONT, 0.845)]


def flare(x):
    """pengembangan lengkung roda (lumba): bonjol lebar sekitar setiap gandar"""
    return max(0.0, 1 - (abs(x - FA) / 0.62) ** 2) * 0.05 + max(0.0, 1 - (abs(x - RA) / 0.66) ** 2) * 0.06


def section(x, n=40):
    hw, zb, zt = _i(HWD, x), _i(BOT, x), _i(TOP, x)
    fl = flare(x); rt, rb = 0.05, 0.07
    half = []; K = n // 2
    for i in range(K + 1):
        u = i / K
        if u < 0.16:
            t = u / 0.16; half.append((hw * 0.88 * t, zb))
        elif u < 0.28:
            t = (u - 0.16) / 0.12; a = -math.pi / 2 + t * math.pi / 2
            half.append((hw - rb + rb * math.cos(a), zb + rb + rb * math.sin(a)))
        elif u < 0.72:
            t = (u - 0.28) / 0.44; z = zb + rb + (zt - rt - zb - rb) * t
            # sisi rata + garis lipat halus pada 0.62 tinggi; bonjol lengkung hanya di bawah pinggang
            fz = max(0.0, min(1.0, (zt - 0.14 - z) / 0.12))
            crease = 0.006 * math.exp(-((t - 0.62) / 0.05) ** 2)
            half.append((hw + fl * fz + crease - 0.008 * t, z))
        elif u < 0.84:
            t = (u - 0.72) / 0.12; a = t * math.pi / 2
            half.append((hw - 0.008 - rt + rt * math.cos(a), zt - rt + rt * math.sin(a)))
        else:
            t = (u - 0.84) / 0.16; y = (hw - 0.008 - rt) * (1 - t)
            half.append((y, zt + 0.008 * (1 - (y / hw) ** 2)))
    return half + [(-y, z) for y, z in reversed(half[1:-1])]


def decal_tex(name, w, h, draw):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), im); p = os.path.join(SCR, name + '.png'); im.save(p); return p


def decal_mat(name, path, rough=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(path); it.extension = 'CLIP'
    nt.links.new(it.outputs['Color'], b.inputs['Base Color']); nt.links.new(it.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.03
    return m


def decal(name, loc, size, path, side, parent, rough=0.35):
    """pelekat rata pada sisi (side=+1 kiri, -1 kanan) / 'front' / 'glass'"""
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1)
    if side in (1, -1): o.rotation_euler = (math.pi / 2, 0, 0 if side < 0 else math.pi)
    o.location = loc; R.assign(o, decal_mat(name + 'm', path, rough)); o.parent = parent
    o.visible_shadow = False
    return o


def livery_textures():
    from PIL import ImageFont
    F = lambda s: ImageFont.truetype(FONT, s)
    def roundel(d, im):
        d.ellipse((8, 8, 504, 504), fill=(244, 240, 228, 255), outline=(20, 20, 20, 255), width=10)
        d.text((256, 270), '35', font=F(250), fill=(15, 15, 15, 255), anchor='mm')
    def amg(d, im):
        d.rectangle((0, 0, 1023, 255), fill=(14, 14, 14, 255)); d.text((512, 128), 'AMG', font=F(190), fill=(245, 245, 245, 255), anchor='mm')
    def banner(d, im):
        d.rectangle((0, 0, 2047, 255), fill=(10, 10, 10, 235))
        for x in (560, 1490): d.text((x, 128), 'AMG', font=F(170), fill=(245, 245, 245, 255), anchor='mm')
    def sticker(col):
        def f(d, im): d.rounded_rectangle((4, 4, 508, 252), 18, fill=col + (255,))
        return f
    def stamp(d, im):   # panel berbingkai gaya setem (kosong: penaja asal tidak ditiru)
        d.rectangle((0, 0, 511, 511), fill=(246, 242, 232, 255))
        for k in range(0, 512, 24):
            for (x, y) in ((k, 0), (k, 511), (0, k), (511, k)): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(0, 0, 0, 0))
        d.rectangle((40, 40, 471, 471), fill=(236, 196, 40, 255))
    return {'roundel': decal_tex('lv_roundel', 512, 512, roundel), 'amg': decal_tex('lv_amg', 1024, 256, amg),
            'banner': decal_tex('lv_banner', 2048, 256, banner), 'stamp': decal_tex('lv_stamp', 512, 512, stamp),
            'yel': decal_tex('lv_yel', 512, 256, sticker((240, 200, 30))), 'blu': decal_tex('lv_blu', 512, 256, sticker((30, 60, 150))),
            'wht': decal_tex('lv_wht', 512, 256, sticker((238, 236, 230)))}


def bosch_lamp(name, loc, r, parent, chrome, lit=False):
    """lampu bantu bulat: badan krom + penutup putih beralur sepusat (tiada logo)"""
    body = S.lathe(name + 'b', [(0.0, -0.09), (r * 0.7, -0.09), (r, -0.05), (r * 1.02, 0.0), (r * 0.98, 0.012)], chrome, steps=48)
    body.rotation_euler = (0, 0, -math.pi / 2); body.location = loc; body.parent = parent
    cover = bpy.data.materials.new(name + 'cov'); cover.use_nodes = True; nt = cover.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.82, 0.82, 0.8, 1); b.inputs['Roughness'].default_value = 0.35
    if lit: b.inputs['Emission Color'].default_value = (1, 0.93, 0.8, 1); b.inputs['Emission Strength'].default_value = 8
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / r, 1 / r, 1 / r)
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
    mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 7.0; nt.links.new(gr.outputs[0], mt.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.5; nt.links.new(mt.outputs[0], fr.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; nt.links.new(fr.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.97, segments=48, ring_count=24); c = bpy.context.object
    c.scale = (0.25, 1, 1); c.location = (loc[0] + 0.005, loc[1], loc[2]); R.assign(c, cover); bpy.ops.object.shade_smooth(); c.parent = parent
    return body


def wheel(name, parent, loc, side, mats):
    """tayar lumba lebar + rim 'deep-dish' perak: bibir tergilap lebar, 5 jejari tebal, nat tengah"""
    rub, rim, dark = mats
    w = 0.135; r = RW
    prof = [(0.195, -w * 0.8), (0.205, -w), (0.26, -w * 1.03), (r - 0.025, -w * 0.99), (r - 0.005, -w * 0.82), (r, -w * 0.6),
            (r, w * 0.6), (r - 0.005, w * 0.82), (r - 0.025, w * 0.99), (0.26, w * 1.03), (0.205, w), (0.195, w * 0.8)]
    t = S.lathe(name + 'tyre', prof, rub, steps=96)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.parent = parent; root.location = loc
    spin = bpy.data.objects.new(name + 'spin', None); bpy.context.scene.collection.objects.link(spin); spin.parent = root
    t.parent = spin
    # bunga tayar: alur melintang (bump prosedur ikut sudut)
    s = side
    lip = S.lathe(name + 'lip', [(0.198, w * 0.78 * s), (0.2, w * 0.92 * s), (0.192, w * 0.97 * s), (0.178, w * 0.93 * s), (0.172, w * 0.6 * s)], rim, steps=96); lip.parent = spin
    dish = S.lathe(name + 'dish', [(0.172, w * 0.6 * s), (0.12, w * 0.35 * s), (0.06, w * 0.28 * s), (0.0, w * 0.28 * s)], dark, steps=64); dish.parent = spin
    for k in range(5):
        a = 2 * math.pi * k / 5
        bpy.ops.mesh.primitive_cube_add(size=1); sp = bpy.context.object; sp.name = name + 'spoke'
        sp.scale = (0.062, 0.05, 0.125); sp.location = (0.11 * math.cos(a), w * 0.45 * s, 0.11 * math.sin(a))
        sp.rotation_euler = (0, math.pi / 2 - a, 0); R.assign(sp, rim); sp.parent = spin
        bv = sp.modifiers.new('b', 'BEVEL'); bv.width = 0.02; bv.segments = 4; bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.009, depth=0.02); nt_ = bpy.context.object
        nt_.rotation_euler = (math.pi / 2, 0, 0); nt_.location = (0.05 * math.cos(a + 0.63), w * 0.5 * s, 0.05 * math.sin(a + 0.63)); R.assign(nt_, rim); nt_.parent = spin
    hub = R.cyl(name + 'hub', (0, w * 0.52 * s, 0), 0.04, 0.05, rim, verts=32, rot=(math.pi / 2, 0, 0)); hub.parent = spin
    disc = R.cyl(name + 'disc', (0, -0.02 * s, 0), 0.15, 0.02, R.mat('disc', (0.12, 0.11, 0.1), 0.45, metal=1.0, noise_bump=0.3), verts=48, rot=(math.pi / 2, 0, 0)); disc.parent = root
    return root, spin


def tyre_mat():
    m = R.mat('rubber', (0.028, 0.028, 0.028), 0.6, noise_bump=0.4, noise_scale=600)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    # alur bunga tayar pada permukaan jejak (ikut sudut sekitar paksi Y tempatan)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; nt.links.new(sep.outputs[2], at.inputs[0]); nt.links.new(sep.outputs[0], at.inputs[1])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 60.0; nt.links.new(at.outputs[0], mu.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mu.outputs[0], sn.inputs[0])
    lg = nt.nodes.new('ShaderNodeMath'); lg.operation = 'GREATER_THAN'; lg.inputs[1].default_value = 0.6; nt.links.new(sn.outputs[0], lg.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.004
    nt.links.new(lg.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def roundel_tex(num, bg=(244, 240, 228)):
    from PIL import ImageFont
    def f(d, im):
        d.ellipse((8, 8, 504, 504), fill=bg + (255,), outline=(20, 20, 20, 255), width=10)
        d.text((256, 270), str(num), font=ImageFont.truetype(FONT, 250 if len(str(num)) < 3 else 180), fill=(15, 15, 15, 255), anchor='mm')
    return decal_tex('lv_roundel_%s' % num, 512, 512, f)


def redpig(name='redpig', wet=0.0, lights_on=False, livery=True, col=(0.5, 0.008, 0.045), aux=True, number=None):
    """livery=False + number=N: varian ilustrasi lain (cth. kereta lumba 1965: warna lain, tanpa lampu bantu)"""
    paint = S.paint_mat(wet, col=col)
    # garis celah pintu/bonet/but untuk badan ini
    chrome = R.mat('chrome', (0.93, 0.93, 0.93), 0.04, metal=1.0)
    rimm = R.mat('rimsilver', (0.72, 0.72, 0.7), 0.18, metal=1.0, noise_bump=0.15)
    dark = R.mat('rimdish', (0.6, 0.6, 0.58), 0.3, metal=1.0)
    black = R.mat('trimblack', (0.012, 0.012, 0.012), 0.5)
    glass = S.glass_mat((0.62, 0.66, 0.64))
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)

    # ---- badan
    xs = [REAR - 0.01 + i * ((FRONT - REAR + 0.01) / 90) for i in range(91)]
    body = S._loft(name + 'body', [(x, section(x)) for x in xs])
    for sx in (RA, FA):
        bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=RW + 0.05, depth=2.6, location=(sx, 0, RW + 0.03), rotation=(math.pi / 2, 0, 0))
        cut = bpy.context.object
        bo = body.modifiers.new('arch', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier=bo.name); bpy.data.objects.remove(cut)
    body.data.materials.clear(); body.data.materials.append(paint); body.data.materials.append(black)
    for p in body.data.polygons:
        c = p.center
        if min(math.hypot(c.x - sx, c.z - (RW + 0.03)) for sx in (RA, FA)) < RW + 0.058 and abs(c.y) < 0.87: p.material_index = 1
    body.parent = root; S._smooth(body, 40)
    body.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True

    # ---- rumah kaca: tinggi, tiang nipis, bumbung rata
    gh = bpy.data.meshes.new(name + 'gh'); go = bpy.data.objects.new(name + 'gh', gh); bpy.context.scene.collection.objects.link(go)
    bm = bmesh.new(); rings = []; NZ = 16; NP = 160
    for k in range(NZ + 1):
        t = k / NZ
        z = BELT + (ROOF - BELT) * t
        xf = GXF0 + (GXF1 - GXF0) * t ** 0.95; xr = GXR0 + (GXR1 - GXR0) * t ** 0.85
        hw = 0.85 + (0.73 - 0.85) * t ** 1.2
        cx, hx = (xf + xr) / 2, (xf - xr) / 2; p = 5.0
        ring = []
        for i in range(NP):
            a = 2 * math.pi * i / NP; ca, sa = math.cos(a), math.sin(a)
            ring.append(bm.verts.new((cx + hx * math.copysign(abs(ca) ** (2 / p), ca), hw * math.copysign(abs(sa) ** (2 / p), sa), z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(NP): bm.faces.new((r0[j], r0[(j + 1) % NP], r1[(j + 1) % NP], r1[j]))
    ctr = bm.verts.new(sum((v.co for v in rings[-1]), Vector()) / NP)
    for j in range(NP): bm.faces.new((rings[-1][j], rings[-1][(j + 1) % NP], ctr))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(gh); bm.free()
    for m in (paint, glass, chrome): go.data.materials.append(m)
    for p in gh.polygons:
        c, n = p.center, p.normal; mi = 1
        if p.index >= NZ * NP or c.z > ROOF - 0.03: mi = 0                       # bumbung
        elif c.z < BELT + 0.025: mi = 2                                          # bingkai krom bawah kaca
        else:
            j = p.index % NP; a = math.degrees(2 * math.pi * (j + 0.5) / NP) % 360
            d = min(abs(a - 90), abs(a - 270))                                    # 0 = sisi tepat
            if 32 < d < 45: mi = 0                                                # tiang A (nipis)
            elif 45 <= d < 82: pass
            elif d >= 82 + 0 and d < 135: pass
            fromfront = a if a <= 180 else 360 - a                                # 0 = depan, 180 = belakang
            if 118 < fromfront < 150: mi = 0                                      # tiang C (tebal, gaya W109)
            if 50 < fromfront < 130:
                if abs(c.x + 0.15) < 0.04: mi = 0                                 # tiang B
                if c.z > ROOF - 0.05: mi = 2                                      # bingkai krom atas
            if mi == 1 and (30 < fromfront < 50 or 115 < fromfront < 118 or 150 < fromfront < 153): mi = 2   # bingkai krom
        p.material_index = mi
    go.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006
    go.parent = root; S._smooth(go, 30)

    # ---- dalaman (kerusi lumba, sangkar guling, stereng)
    inm = R.mat('interior', (0.02, 0.019, 0.018), 0.7, noise_bump=0.5)
    R.box(name + 'dash', (0.68, 0, 0.88), (0.24, 1.5, 0.14), inm).parent = root
    for sy in (-0.38, 0.38):
        R.box(name + 'seat', (-0.05, sy, 0.6), (0.5, 0.48, 0.2), inm, bevel=0.05).parent = root
        R.box(name + 'sback', (-0.32, sy, 0.92), (0.1, 0.46, 0.62), inm, bevel=0.05).parent = root
    cage = R.mat('cage', (0.75, 0.75, 0.74), 0.35, metal=1.0)
    for sy in (-0.62, 0.62):
        S.tube(name + 'cage', [(-0.85, sy, 0.45), (-0.85, sy * 0.95, 1.17), (0.3, sy * 0.95, 1.17), (0.75, sy, 0.92)], 0.018, cage).parent = root
    S.tube(name + 'hoop', [(-0.85, -0.6, 1.17), (-0.85, 0, 1.19), (-0.85, 0.6, 1.17)], 0.018, cage).parent = root
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.014, location=(0.6, 0.38, 0.98), rotation=(0, math.radians(68), 0))
    sw = bpy.context.object; R.assign(sw, inm); sw.parent = root
    R.box(name + 'floorin', (-0.3, 0, 0.42), (3.0, 1.6, 0.05), inm).parent = root

    # ---- muka depan: gril krom tinggi, unit lampu menegak, apron merah, 4 lampu bantu
    gx = FRONT
    gf = R.box(name + 'grille', (gx + 0.03, 0, 0.64), (0.1, 0.46, 0.42), chrome, bevel=0.035, seg=5); gf.parent = root
    R.box(name + 'grillin', (gx + 0.07, 0, 0.625), (0.04, 0.39, 0.34), black).parent = root
    for i in range(14): R.box(name + 'gbar', (gx + 0.088, -0.18 + i * 0.0277, 0.625), (0.01, 0.006, 0.33), chrome).parent = root
    for i in range(9): R.box(name + 'gbarh', (gx + 0.085, 0, 0.47 + i * 0.039), (0.008, 0.39, 0.005), chrome).parent = root
    R.box(name + 'gtop', (gx + 0.02, 0, 0.845), (0.12, 0.47, 0.025), chrome, bevel=0.01).parent = root
    R.cyl(name + 'badge', (gx + 0.095, 0, 0.64), 0.045, 0.012, chrome, verts=48, rot=(0, math.pi / 2, 0)).parent = root     # lencana bulat (tiada logo)
    hl_on = R.mat('hlemit', (1, 0.95, 0.85), 0.2, emit=(60.0 if lights_on else 0.0), emit_col=(1.0, 0.93, 0.8))
    refl = R.mat('refl', (0.9, 0.9, 0.88), 0.3, metal=1.0)
    lens = R.mat('lens', (0.95, 0.95, 0.92), 0.05, trans=1.0, ior=1.5, noise_bump=0.6, noise_scale=120)
    amber = R.mat('amber', (0.95, 0.42, 0.04), 0.15, trans=0.6)
    for sy in (-1, 1):
        y = sy * 0.66
        bz = R.box(name + 'hlbezel', (gx + 0.0, y, 0.62), (0.07, 0.25, 0.36), chrome, bevel=0.07, seg=6); bz.parent = root
        R.box(name + 'hlback', (gx + 0.03, y, 0.62), (0.02, 0.21, 0.32), black, bevel=0.06, seg=4).parent = root
        for dz, rr in ((0.075, 0.08), (-0.075, 0.066)):
            e = S.lathe(name + 'hlrefl', [(0.0, -0.05), (rr * 0.5, -0.045), (rr * 0.85, -0.025), (rr, 0.0)], refl, steps=40)
            e.rotation_euler = (0, 0, -math.pi / 2); e.location = (gx + 0.045, y, 0.62 + dz); e.parent = root
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=(gx + 0.02, y, 0.62 + dz)); bl = bpy.context.object; R.assign(bl, hl_on); bl.parent = root
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=40, ring_count=20); d = bpy.context.object
            d.scale = (0.22, 1, 1); d.location = (gx + 0.046, y, 0.62 + dz); R.assign(d, lens); bpy.ops.object.shade_smooth(); d.parent = root
        R.box(name + 'ind', (gx + 0.02, sy * 0.775, 0.48), (0.03, 0.06, 0.07), amber, bevel=0.01).parent = root
    # apron depan merah (pengganti bumper) + salur udara hitam
    ap = R.box(name + 'apron', (gx - 0.04, 0, 0.33), (0.16, 1.62, 0.16), paint, bevel=0.04, seg=4); ap.parent = root
    R.box(name + 'intake', (gx + 0.035, 0, 0.35), (0.02, 0.7, 0.09), black, bevel=0.01).parent = root
    for sy, r, z in (((-0.3, 0.1, 0.36), (0.3, 0.1, 0.36), (-0.74, 0.085, 0.31), (0.74, 0.085, 0.31)) if aux else ()):
        bosch_lamp(name + 'aux', (gx + 0.1, sy, z), r, root, chrome, lit=lights_on)
    # ---- belakang: lampu mendatar, jalur krom but, bumper krom nipis
    tail = R.mat('tail', (0.55, 0.03, 0.02), 0.12, emit=(5.0 if lights_on else 0.4), emit_col=(1.0, 0.06, 0.02), trans=0.3)
    tam = R.mat('tailamber', (0.9, 0.4, 0.05), 0.12, emit=(0.0), trans=0.4)
    for sy in (-1, 1):
        R.box(name + 'tailchrome', (REAR - 0.005, sy * 0.63, 0.7), (0.03, 0.34, 0.15), chrome, bevel=0.015).parent = root
        R.box(name + 'tail', (REAR - 0.02, sy * 0.66, 0.7), (0.02, 0.2, 0.12), tail, bevel=0.01).parent = root
        R.box(name + 'tailamb', (REAR - 0.02, sy * 0.515, 0.7), (0.02, 0.07, 0.12), tam, bevel=0.01).parent = root
    R.box(name + 'trunkchrome', (REAR - 0.01, 0, 0.775), (0.02, 1.0, 0.018), chrome).parent = root
    S.tube(name + 'rbumper', [(REAR + 0.3, -0.9, 0.43), (REAR - 0.03, -0.82, 0.43), (REAR - 0.05, 0, 0.43), (REAR - 0.03, 0.82, 0.43), (REAR + 0.3, 0.9, 0.43)],
           0.03, chrome).parent = root
    R.box(name + 'plate', (REAR - 0.03, 0, 0.55), (0.01, 0.48, 0.11), R.mat('plate', (0.86, 0.86, 0.84), 0.4)).parent = root
    R.cyl(name + 'exh', (REAR + 0.2, -0.55, 0.26), 0.04, 0.3, chrome, verts=24, rot=(0, math.pi / 2, 0)).parent = root
    # ---- krom sisi: pinggang, ambang, pemegang pintu, cermin
    for sy in (-1, 1):
        S.tube(name + 'belt', [(REAR + 0.25, sy * 0.88, BELT - 0.005), (0, sy * 0.895, BELT), (FRONT - 0.2, sy * 0.878, BELT - 0.03)], 0.006, chrome).parent = root
        S.tube(name + 'sill', [(RA + 0.42, sy * 0.9, 0.3), (0, sy * 0.905, 0.3), (FA - 0.42, sy * 0.9, 0.3)], 0.013, chrome).parent = root
        for hx in (0.42, -0.62): R.box(name + 'handle', (hx, sy * 0.905, 0.79), (0.12, 0.02, 0.025), chrome, bevel=0.008).parent = root
        R.box(name + 'mirror', (0.95, sy * 0.97, 0.94), (0.07, 0.09, 0.055), chrome, bevel=0.02).parent = root
    # ---- livery (tiada logo penaja pihak ketiga)
    if livery:
        T = livery_textures()
        for sy in (-1, 1):
            yy = sy * 0.897
            decal(name + 'r35', (-0.02, yy, 0.58), (0.36, 0.36), T['roundel'], sy, root)
            decal(name + 'amg', (0.5, yy, 0.63), (0.42, 0.1), T['amg'], sy, root)
            decal(name + 'stamp', (-0.72, yy, 0.6), (0.3, 0.3), T['stamp'], sy, root)
            decal(name + 'y1', (1.0, sy * 0.886, 0.79), (0.24, 0.07), T['yel'], sy, root)
            decal(name + 'b1', (1.26, sy * 0.884, 0.79), (0.18, 0.07), T['blu'], sy, root)
        d = Vector((GXF1 - GXF0, 0, ROOF - BELT)).normalized(); nrm = Vector((d.z, 0, -d.x))
        bn = decal(name + 'banner', (0, 0, 0), (1.25, 0.15), T['banner'], 'glass', root)
        M3 = Matrix((Vector((0, 1, 0)), d, nrm)).transposed()
        bn.matrix_world = Matrix.Translation(Vector((GXF0, 0, BELT)) + d * (0.84 * (Vector((GXF1 - GXF0, 0, ROOF - BELT)).length)) + nrm * 0.012) @ M3.to_4x4() @ Matrix.Diagonal((1.25, 0.15, 1, 1))
    elif number is not None:
        rp = roundel_tex(number)
        for sy in (-1, 1): decal(name + 'rn', (0.05, sy * 0.897, 0.58), (0.36, 0.36), rp, sy, root)
    # ---- roda
    mats = (tyre_mat(), rimm, dark); wheels = []
    for sx in (RA, FA):
        for sy in (-1, 1):
            rt, spin = wheel(name + 'wh', root, (sx, sy * TR, RW), sy, mats); wheels.append(spin)
    return root, wheels
