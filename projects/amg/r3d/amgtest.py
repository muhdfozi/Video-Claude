"""AMG — JUJUKAN UJIAN (kelulusan visual), 60 fps.
  bl/bin/python amgtest.py <out_dir> <w> <h> <spp> <T1|T2|T3...> [--still f1,f2]
T1 = B06 basement: tangan + sepana ratchet (IK), mentol berayun, habuk.
T2 = B18 Spa 1971 malam hujan: sedan merah meluru, pantulan asfalt basah, hujan, semburan.
T3 = B27 sedan merah dalam kabus (lampu belakang) -> peralihan ke footage A35 (dibuat di komposit)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real')); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Euler
import realenv as R
R.FPS = 60
import amg1, sedan
FPS = 60
SHOTS = {'T1': (39.54, 40.88), 'T2': (67.40, 68.90), 'T3': (99.78, 101.28)}


def nframes(sid):
    a, b = SHOTS[sid]; return round(b * FPS) - round(a * FPS)


def driver(sock, expr):
    d = sock.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr


# ------------------------------------------------------------------ hujan (geometry nodes, gelung masa)
def rain(bmin, bmax, n, speed=9.5, L=0.075, r=0.0011, seed=1, wind=0.12):
    import bmesh
    rnd = random.Random(seed); H = bmax[2] - bmin[2]
    me = bpy.data.meshes.new('rain'); o = bpy.data.objects.new('rain', me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); ph = []
    for _ in range(n):
        x = rnd.uniform(bmin[0], bmax[0]); y = rnd.uniform(bmin[1], bmax[1]); p = rnd.random() * H
        vs = []
        for z in (0.0, L):
            for k in range(3):
                a = 2 * math.pi * k / 3; vs.append(bm.verts.new((x + r * math.cos(a) - wind * z, y + r * math.sin(a), z)))
        for k in range(3):
            bm.faces.new((vs[k], vs[(k + 1) % 3], vs[3 + (k + 1) % 3], vs[3 + k]))
        ph += [p] * 6
    bm.to_mesh(me); bm.free()
    at = me.attributes.new('ph', 'FLOAT', 'POINT'); at.data.foreach_set('value', ph)
    ng = bpy.data.node_groups.new('rainGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'ph'
    st = N.new('GeometryNodeInputSceneTime')
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = speed; Lk.new(st.outputs['Seconds'], mul.inputs[0])
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lk.new(na.outputs['Attribute'], sub.inputs[0]); Lk.new(mul.outputs[0], sub.inputs[1])
    md = N.new('ShaderNodeMath'); md.operation = 'FLOORED_MODULO'; md.inputs[1].default_value = H; Lk.new(sub.outputs[0], md.inputs[0])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = bmin[2]; Lk.new(md.outputs[0], ad.inputs[0])
    wx = N.new('ShaderNodeMath'); wx.operation = 'MULTIPLY'; wx.inputs[1].default_value = -wind; Lk.new(ad.outputs[0], wx.inputs[0])
    cx = N.new('ShaderNodeCombineXYZ'); Lk.new(wx.outputs[0], cx.inputs['X']); Lk.new(ad.outputs[0], cx.inputs['Z'])
    sp = N.new('GeometryNodeSetPosition'); Lk.new(gi.outputs[0], sp.inputs['Geometry']); Lk.new(cx.outputs[0], sp.inputs['Offset'])
    Lk.new(sp.outputs[0], go.inputs[0])
    mo = o.modifiers.new('rain', 'NODES'); mo.node_group = ng
    m = bpy.data.materials.new('water'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 0.05
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.33
    o.data.materials.append(m)
    o.visible_shadow = False
    try: o.cycles.use_motion_blur = False
    except Exception: pass
    return o


def wet_asphalt(name, tex='asphalt_track', scale=0.25, puddle=0.5):
    """asfalt basah: warna digelapkan, kekasaran rendah + lopak (hingar) + riak titisan hujan (Voronoi 4D bergerak)."""
    m = R.pbr(name, tex, scale=scale, rough_mul=0.35, normal=0.6, bright=0.55)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; Lk = nt.links
    rough_src = b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else None
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 6
    Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.5 - 0.02 * puddle; cr.inputs['From Max'].default_value = 0.56
    Lk.new(nz.outputs['Fac'], cr.inputs['Value'])     # 1 = lopak
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; Lk.new(cr.outputs[0], mx.inputs['Factor'])
    if rough_src: Lk.new(rough_src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = 0.2
    mx.inputs['B'].default_value = 0.015; Lk.new(mx.outputs[0], b.inputs['Roughness'])
    # riak: Voronoi 4D, W ikut masa
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '4D'; vo.feature = 'F1'; vo.inputs['Scale'].default_value = 9.0
    Lk.new(tc.outputs['Object'], vo.inputs['Vector']); driver(vo.inputs['W'], 'frame/9')
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'MULTIPLY'; sn.inputs[1].default_value = 60.0; Lk.new(vo.outputs['Distance'], sn.inputs[0])
    si = nt.nodes.new('ShaderNodeMath'); si.operation = 'SINE'; Lk.new(sn.outputs[0], si.inputs[0])
    fd = nt.nodes.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = 0.12; fd.inputs['From Max'].default_value = 0.0
    Lk.new(vo.outputs['Distance'], fd.inputs['Value'])
    rp = nt.nodes.new('ShaderNodeMath'); rp.operation = 'MULTIPLY'; Lk.new(si.outputs[0], rp.inputs[0]); Lk.new(fd.outputs[0], rp.inputs[1])
    rb = nt.nodes.new('ShaderNodeBump'); rb.inputs['Strength'].default_value = 0.25; rb.inputs['Distance'].default_value = 0.002
    Lk.new(rp.outputs[0], rb.inputs['Height'])
    if b.inputs['Normal'].links: Lk.new(b.inputs['Normal'].links[0].from_socket, rb.inputs['Normal'])
    Lk.new(rb.outputs[0], b.inputs['Normal'])
    return m


def spray(parent, loc, size, density=0.5):
    """semburan air di belakang roda: volume hingar beranimasi (ikut kereta)."""
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object; o.name = 'spray'
    o.scale = [s / 2 for s in size]; o.parent = parent; o.location = loc
    m = bpy.data.materials.new('spray'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (0.9, 0.92, 0.95, 1); v.inputs['Anisotropy'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.65
    driver(nz.inputs['W'], 'frame/14')
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    # pudar: kuat dekat roda (x tempatan +1) & tanah (z -1), hilang ke belakang/atas
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    fx = nt.nodes.new('ShaderNodeMapRange'); fx.inputs['From Min'].default_value = -1.0; fx.inputs['From Max'].default_value = 1.0
    fx.inputs['To Min'].default_value = 0.0; fx.inputs['To Max'].default_value = 1.0; nt.links.new(sep.outputs[0], fx.inputs['Value'])
    fz = nt.nodes.new('ShaderNodeMapRange'); fz.inputs['From Min'].default_value = 1.0; fz.inputs['From Max'].default_value = -1.0
    fz.inputs['To Min'].default_value = 0.0; fz.inputs['To Max'].default_value = 1.0; nt.links.new(sep.outputs[2], fz.inputs['Value'])
    fy = nt.nodes.new('ShaderNodeMath'); fy.operation = 'ABSOLUTE'; nt.links.new(sep.outputs[1], fy.inputs[0])
    fy2 = nt.nodes.new('ShaderNodeMapRange'); fy2.inputs['From Min'].default_value = 1.0; fy2.inputs['From Max'].default_value = 0.3
    nt.links.new(fy.outputs[0], fy2.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.45; cr.inputs['From Max'].default_value = 0.75
    nt.links.new(nz.outputs['Fac'], cr.inputs['Value'])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; nt.links.new(cr.outputs[0], a.inputs[0]); nt.links.new(fx.outputs[0], a.inputs[1])
    b2 = nt.nodes.new('ShaderNodeMath'); b2.operation = 'MULTIPLY'; nt.links.new(a.outputs[0], b2.inputs[0]); nt.links.new(fz.outputs[0], b2.inputs[1])
    c2 = nt.nodes.new('ShaderNodeMath'); c2.operation = 'MULTIPLY'; nt.links.new(b2.outputs[0], c2.inputs[0]); nt.links.new(fy2.outputs[0], c2.inputs[1])
    d2 = nt.nodes.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; d2.inputs[1].default_value = density; nt.links.new(c2.outputs[0], d2.inputs[0])
    nt.links.new(d2.outputs[0], v.inputs['Density'])
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); o.data.materials.append(m)
    o.visible_shadow = False
    return o


def car_lights(root, headlights=True, tails=True, hl_energy=900):
    L = []
    if headlights:
        for sy in (-0.58, 0.58):
            l = R.light('SPOT', (0, 0, 0), hl_energy, (1.0, 0.88, 0.68), size=0.06, spot=55, blend=0.5, name='hl')
            l.parent = root; l.location = (2.6, sy, 0.6); l.rotation_euler = (0, math.radians(-90 - 4), 0); L.append(l)
    if tails:
        for sy in (-0.66, 0.66):
            l = R.light('POINT', (0, 0, 0), 6, (1.0, 0.05, 0.02), size=0.08, name='tl'); l.parent = root; l.location = (-2.6, sy, 0.66); L.append(l)
    return L


def pil_board(path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (1024, 512), (6, 6, 6)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(amg1.FONT, 64); fs = ImageFont.truetype(amg1.FONTM, 40)
    rows = [('1', '12'), ('2', '35'), ('3', '4'), ('4', '22'), ('5', '17')]
    for i, (p, n) in enumerate(rows):
        y = 40 + i * 88
        d.rectangle([40, y, 150, y + 72], fill=(20, 20, 18)); d.text((70, y + 2), p, font=f, fill=(255, 230, 160))
        d.rectangle([180, y, 420, y + 72], fill=(20, 20, 18)); d.text((210, y + 2), n, font=f, fill=(255, 240, 200))
    d.rectangle([520, 40, 980, 200], fill=(20, 20, 18)); d.text((560, 60), '02:14', font=ImageFont.truetype(amg1.FONT, 110), fill=(255, 200, 90))
    d.text((560, 240), 'PUSINGAN', font=fs, fill=(200, 190, 170)); d.text((560, 290), '118', font=f, fill=(255, 240, 200))
    im.save(path); return path



# ------------------------------------------------------------------ T1: basement rumah Aufrecht, malam
def bulb(anchor, drop=0.55, energy=380, col=(1.0, 0.68, 0.38), swing=4.0, period=2.3, N=80):
    """mentol tergantung pada kord: pivot berayun (bandul), kord + soket + kaca + filamen + lampu titik."""
    piv = bpy.data.objects.new('bulbpivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = anchor
    cord = R.cyl('cord', (0, 0, -drop / 2), 0.0035, drop, R.mat('cordm', (0.02, 0.018, 0.015), 0.6), verts=12); cord.parent = piv
    sock = R.cyl('socket', (0, 0, -drop - 0.03), 0.018, 0.06, R.mat('brass', (0.55, 0.4, 0.18), 0.35, metal=1.0, noise_bump=0.4), verts=32); sock.parent = piv
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.034, location=(0, 0, -drop - 0.085), segments=48, ring_count=24); g = bpy.context.object
    g.scale = (1, 1, 1.25); R.assign(g, sedan.glass_mat((0.98, 0.97, 0.95))); bpy.ops.object.shade_smooth(); g.parent = piv
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(0, 0, -drop - 0.085)); fil = bpy.context.object
    R.assign(fil, R.mat('fil', col, 0.5, emit=400.0, emit_col=col)); fil.parent = piv; fil.visible_shadow = False
    L = R.light('POINT', (0, 0, 0), energy, col, size=0.02, name='bulbL'); L.parent = piv; L.location = (0, 0, -drop - 0.085)
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        piv.rotation_euler = (math.radians(swing * math.sin(2 * math.pi * t / period)), math.radians(swing * 0.35 * math.sin(2 * math.pi * t / period * 0.7 + 1)), 0)
        piv.keyframe_insert('rotation_euler', frame=f)
    return piv


def basement():
    brick = R.pbr('brick', 'brick_wall_02', scale=0.6, rough_mul=1.0, normal=1.2, box=True, tint=(0.8, 0.72, 0.66))
    R.box('wb', (0, 2.0, 1.2), (5, 0.2, 2.6), brick); R.box('wl', (-2.5, 0, 1.2), (0.2, 4.4, 2.6), brick); R.box('wr', (2.5, 0, 1.2), (0.2, 4.4, 2.6), brick)
    R.box('wf', (0, -2.2, 1.2), (5, 0.2, 2.6), brick)
    R.box('floor', (0, 0, -0.05), (5, 4.4, 0.1), R.pbr('bfloor', 'concrete_floor', scale=0.5, tint=(0.55, 0.53, 0.5), rough_mul=1.0))
    planks = R.pbr('planks', 'wood_planks_dirt', scale=0.7, tint=(0.55, 0.5, 0.45), box=True)
    R.box('ceil', (0, 0, 2.42), (5, 4.4, 0.04), planks)
    beam = R.pbr('beam', 'wood_planks_dirt', scale=1.5, tint=(0.4, 0.34, 0.28), box=True, rot=1.5708)
    for y in (-1.3, 0.0, 1.3): R.box('beam', (0, y, 2.3), (5, 0.16, 0.2), beam, bevel=0.01)
    # tingkap kecil paras tanah (malam, cahaya bulan biru)
    win = R.mat('winglow', (0.3, 0.42, 0.7), 0.3, emit=0.8, emit_col=(0.35, 0.5, 0.85))
    R.box('window', (-0.9, -2.1, 2.0), (0.8, 0.02, 0.35), win)
    fr = R.mat('winframe', (0.06, 0.05, 0.04), 0.7, noise_bump=0.4)
    for dx in (-0.4, 0, 0.4): R.box('wbar', (-0.9 + dx, -2.08, 2.0), (0.04, 0.04, 0.37), fr)
    for dz in (-0.175, 0.175): R.box('wbar2', (-0.9, -2.08, 2.0 + dz), (0.84, 0.04, 0.04), fr)
    R.light('AREA', (-0.9, -1.8, 1.95), 30, (0.45, 0.6, 1.0), size=0.8, target=(0.1, 0.0, 1.0), name='moon')
    # perabot
    R.import_model('wooden_bookshelf_worn', loc=(1.5, 1.72, 0), rotz=math.radians(180))
    R.import_model('wooden_crate_02', loc=(-1.4, -1.6, 0), rotz=math.radians(12))
    R.import_model('metal_jerrycan', loc=(-0.9, -1.85, 0), rotz=math.radians(-25))
    R.import_model('old_tyre', loc=(1.2, -1.7, 0))
    R.import_model('metal_tool_chest', loc=(-1.9, -0.2, 0), rotz=math.radians(80))


def ratchet_rig(bolt, theta):
    """soket + sepana ratchet (model Poly Haven) pada pivot menegak di atas bolt; pulang pivot & titik pegangan (kosong)."""
    chrome = R.mat('chr2', (0.85, 0.85, 0.85), 0.12, metal=1.0, noise_bump=0.2)
    piv = bpy.data.objects.new('wrpivot', None); bpy.context.scene.collection.objects.link(piv); piv.location = bolt
    s = R.cyl('socket', (0, 0, 0.018), 0.0125, 0.036, chrome, verts=32); s.parent = piv
    root, new = R.import_model('ratchet_wrench')
    # model: paksi panjang = Z tempatan, kepala di -Z (semak still); baringkan sepanjang -X pivot
    root.parent = piv; root.rotation_euler = (math.radians(-90), 0, 0); root.location = (0, 0.118, 0.05)
    grip = bpy.data.objects.new('grip', None); bpy.context.scene.collection.objects.link(grip); grip.parent = piv; grip.location = (0, 0.2, 0.05)
    return piv, grip, root


def T1(N):
    basement()
    ez = 0.45
    amg1.engine((0, 0, ez))
    bolt = (0.055, 0.1, ez + 0.547)
    piv, grip, wr = ratchet_rig(bolt, 0)
    # lejang ratchet: tarik (0.36 s) -> balik (0.26 s), 2 kitaran; sudut pegangan sekitar 180°
    def ang(t):
        cyc = 0.62; u = (t % cyc) / cyc
        a = (u / 0.58) if u < 0.58 else (1 - (u - 0.58) / 0.42)
        a = a * a * (3 - 2 * a)
        return math.radians(-16 + 30 * a)          # pivot berpusing; hujung pemegang (arah +Y) bergerak ke sisi
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        piv.rotation_euler = (0, 0, -ang(t)); piv.keyframe_insert('rotation_euler', frame=f)
    import human
    e = amg1.ENG['melcher']
    rig, bm, objs = human.person(e['macro'], e['skin'], e['assets'], loc=(0.22, 0.62, 0), rotz=0.0)
    bpy.context.view_layer.update()
    human.arms_down(rig); bpy.context.view_layer.update()
    # IK lengan kanan ke titik pegangan
    pole = bpy.data.objects.new('pole', None); bpy.context.scene.collection.objects.link(pole); pole.location = (-0.75, 0.9, 0.7)
    tgt = bpy.data.objects.new('handT', None); bpy.context.scene.collection.objects.link(tgt); tgt.parent = grip; tgt.location = (-0.065, 0.0, 0.03)
    ik = rig.pose.bones['lowerarm02.R'].constraints.new('IK'); ik.target = tgt; ik.chain_count = 4; ik.pole_target = pole
    ik.pole_angle = math.radians(float(os.environ.get('POLEANG', '-90')))
    # orientasi tangan: genggam dari atas, jari ke -Y, tapak ke bawah (ikut pusingan pivot)
    hq = bpy.data.objects.new('handQ', None); bpy.context.scene.collection.objects.link(hq); hq.parent = grip
    from mathutils import Matrix
    hq.rotation_euler = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler()
    cr = rig.pose.bones['wrist.R'].constraints.new('COPY_ROTATION'); cr.target = hq
    # jari menggenggam
    ck = float(os.environ.get('CURL', '65'))
    for i in (2, 3, 4, 5):
        for j, k in ((1, 1.0), (2, 1.2), (3, 0.8)):
            pb = rig.pose.bones[f'finger{i}-{j}.R']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(ck * k), 0, 0)
    for j, k in ((2, 0.6), (3, 0.6)):
        pb = rig.pose.bones[f'finger1-{j}.R']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(ck * k * 0.5), 0, 0)
    # tangan kiri rehat atas penutup kam (IK juga)
    tl = bpy.data.objects.new('handL', None); bpy.context.scene.collection.objects.link(tl); tl.location = (0.36, 0.12, ez + 0.66)
    pl = bpy.data.objects.new('poleL', None); bpy.context.scene.collection.objects.link(pl); pl.location = (0.9, 0.9, 0.7)
    ik2 = rig.pose.bones['lowerarm02.L'].constraints.new('IK'); ik2.target = tl; ik2.chain_count = 4; ik2.pole_target = pl; ik2.pole_angle = math.radians(-90)
    for i in (2, 3, 4, 5):
        for j in (1, 2, 3):
            pb = rig.pose.bones[f'finger{i}-{j}.L']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(12), 0, 0)
    # badan ikut usaha: condong ke depan + goyang kecil ikut lejang
    for f in range(1, N + 1):
        t = (f - 1) / FPS; a = ang(t)
        for bn, base, amp in (('spine03', 14, 2.0), ('spine02', 8, 1.0), ('neck01', 10, 1.5), ('head', 14, 1.5)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(base + amp * math.sin(a * 4)), math.radians(-3 * math.sin(a * 3)), math.radians(2 * math.sin(t * 2.0)))
            pb.keyframe_insert('rotation_euler', frame=f)
    bulb((0.15, 0.05, 2.2), drop=0.62, N=N)
    amg1.haze((0, 0, 1.2), (4.8, 4.2, 2.4), density=0.035, col=(1.0, 0.92, 0.85))
    w = bpy.data.worlds.new('dark'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.0, 0.0, 0.0, 1)
    cam = R.camera(50, 3.2)
    def gp(u):
        a = ang(u * (N - 1) / FPS); return Vector((bolt[0] + 0.2 * math.sin(a), bolt[1] + 0.2 * math.cos(a), bolt[2] + 0.06))
    R.cam_path(cam, [(0, (-0.62, -0.2, 1.17), (0.02, 0.2, 1.08), 46), (1, (-0.55, -0.12, 1.15), (0.02, 0.2, 1.08), 50)], N, shake=0.0025, shake_rot=0.18,
               focus=lambda u, loc: (gp(u) - loc).length)
    R.light('AREA', (-1.2, -0.8, 1.2), 18, (1.0, 0.8, 0.6), size=1.2, target=(0, 0.2, 1.2), name='bounce')


# ------------------------------------------------------------------ T2: Spa 1971, malam, hujan
def T2(N):
    t0 = SHOTS['T2'][0]
    road = wet_asphalt('track')
    R.box('track', (0, 0, -0.05), (240, 12, 0.1), road)
    grass = R.mat('grass', (0.02, 0.035, 0.015), 0.6, noise_bump=1.0, noise_scale=80)
    for sy in (-1, 1): R.box('verge', (0, sy * 16, -0.06), (240, 20, 0.1), grass)
    line = R.mat('line', (0.22, 0.22, 0.21), 0.12, noise_bump=0.4)
    R.box('edgeline', (0, -5.2, 0.001), (240, 0.15, 0.004), line); R.box('edgeline2', (0, 5.6, 0.001), (240, 0.15, 0.004), line)
    # dinding pit (kamera di belakangnya) + armco seberang
    wall = R.mat('pitwall', (0.16, 0.16, 0.15), 0.5, noise_bump=1.2, noise_scale=60)
    R.box('pitwall', (0, -6.6, 0.5), (240, 0.3, 1.0), wall, bevel=0.02)
    steel = R.mat('armco', (0.5, 0.52, 0.52), 0.3, metal=1.0, noise_bump=0.5)
    for z in (0.5, 0.8): R.box('armco', (0, 6.6, z), (240, 0.08, 0.22), steel, bevel=0.02)
    for x in range(-120, 121, 4): R.box('post', (x, 6.75, 0.45), (0.1, 0.1, 0.9), steel)
    # tiang lampu limpah + tempat duduk penonton
    sod = (1.0, 0.62, 0.3)
    for x in (-60, -30, 0, 30, 60):
        R.box('pole', (x, 10.5, 5), (0.3, 0.3, 10), R.mat('polem', (0.08, 0.08, 0.08), 0.5, metal=0.5))
        R.box('lampbox', (x, 10.1, 10), (1.6, 0.5, 0.5), R.mat('lampface', sod, 0.3, emit=18.0, emit_col=sod))
        R.light('SPOT', (x, 9.8, 9.8), 14000, sod, size=0.6, target=(x, 0, 0), spot=75, blend=0.6, name='flood')
    gs = R.mat('stand', (0.05, 0.05, 0.05), 0.7, noise_bump=0.6)
    R.box('grandstand', (10, 24, 3), (120, 8, 6), gs)
    R.box('standroof', (10, 22, 7.5), (122, 10, 0.3), gs)
    for x in range(-40, 61, 10):
        R.box('standlamp', (x, 18.2, 7.2), (0.5, 0.2, 0.1), R.mat('sl', (1, 0.85, 0.6), 0.3, emit=25.0))
    # papan masa bercahaya
    bp = pil_board(os.path.join(amg1.SCR, 'board.png'))
    bm_ = bpy.data.materials.new('board'); bm_.use_nodes = True; nt = bm_.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(bp)
    nt.links.new(it.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.0
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1)
    brd = R.plane('board', (38, 14, 6.5), (10, 5), bm_, rot=(math.pi / 2, 0, math.pi))
    R.box('boardframe', (38, 14.15, 6.5), (10.4, 0.2, 5.4), R.mat('bf', (0.05, 0.05, 0.05), 0.6))
    R.box('boardleg', (38, 14.2, 2), (0.4, 0.4, 4), R.mat('bf2', (0.05, 0.05, 0.05), 0.6))
    w = bpy.data.worlds.new('night'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.006, 0.007, 0.01, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    # kereta
    car, wheels = sedan.sedan(wet=1.0, lights_on=True)
    car_lights(car)
    spray(car, (-3.6, 0, 0.35), (3.2, 2.6, 0.9), density=1.6)
    v = 36.0; tp = 0.78; y0 = -2.2
    X = lambda f: v * ((f - 1) / FPS - tp)
    rnd = random.Random(3)
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        car.location = (X(f), y0, 0.012 * math.sin(t * 23) + 0.006 * math.sin(t * 41))
        car.rotation_euler = (math.radians(0.35 * math.sin(t * 17)), math.radians(-0.6 + 0.25 * math.sin(t * 13)), 0)
        car.keyframe_insert('location', frame=f); car.keyframe_insert('rotation_euler', frame=f)
    sedan.roll_wheels(wheels, lambda f: X(f), N)
    # hujan: isipadu luas + lapisan padat dekat kamera
    rain((-45, -7, 0), (40, 9, 7), 26000, seed=1)
    rain((-6, -5.5, 0), (6, -2.6, 2.6), 9000, seed=2)
    amg1.haze((0, 1, 4), (200, 30, 8.5), density=0.0012, col=(0.85, 0.88, 0.95))
    # kamera: rendah di belakang dinding pit, pan ikut kereta (lag sedikit)
    cam = R.camera(32, 2.0)
    c = Vector((1.0, -5.9, 0.42))
    rnd = random.Random(5)
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        lag = 0.07
        tx = v * (t - tp - lag); tx = max(-38.0, min(26.0, tx))
        tgt = Vector((tx, y0, 0.75))
        n1 = math.sin(t * 7.1) * 0.004 + math.sin(t * 12.3) * 0.002
        cam.location = c + Vector((0, 0, n1))
        q = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); q.y += math.radians(1.5 * math.sin(t * 5))
        cam.rotation_euler = q; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.dof.focus_distance = max(2.0, (Vector((X(f), y0, 0.7)) - cam.location).length)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)


# ------------------------------------------------------------------ T3: landasan berkabus, sedan merah menjauh (-> footage A35)
def T3(N):
    conc = R.pbr('runway', 'brushed_concrete', scale=0.3, rough_mul=0.6, bright=1.3)
    R.box('runway', (0, 0, -0.05), (400, 60, 0.1), conc)
    line = R.mat('rline', (0.32, 0.32, 0.3), 0.5, noise_bump=0.6)
    for x in range(-20, 200, 12): R.box('cl', (x, 0, 0.001), (6, 0.35, 0.004), line)
    for x in range(-20, 200, 30):   # lampu tepi landasan (kecil, menyala)
        for sy in (-1, 1):
            R.cyl('edgel', (x, sy * 9, 0.15), 0.06, 0.3, R.mat('elb', (0.05, 0.05, 0.05), 0.5), verts=16)
            R.cyl('edgelg', (x, sy * 9, 0.32), 0.05, 0.05, R.mat('elg', (1, 0.8, 0.5), 0.2, emit=30.0, emit_col=(1, 0.78, 0.45)), verts=16)
    w = bpy.data.worlds.new('dawn'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.32, 0.35, 0.4, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.1
    R.light('SUN', (0, 0, 50), 1.2, (0.85, 0.9, 1.0), size=40, rot=(20, 0, 30), name='skyfill')
    car, wheels = sedan.sedan(wet=0.4, lights_on=True)
    car_lights(car, headlights=False)
    for l in [o for o in bpy.data.objects if o.name.startswith('tl')]: l.data.energy = 25
    v0 = 3.5; a0 = 2.2
    X = lambda f: 6.0 + v0 * ((f - 1) / FPS) + 0.5 * a0 * ((f - 1) / FPS) ** 2
    for f in range(1, N + 1):
        car.location = (X(f), 0.6, 0.0); car.keyframe_insert('location', frame=f)
    sedan.roll_wheels(wheels, lambda f: X(f), N)
    # kabus: tebal dan makin tebal ke hujung (ketumpatan dikunci)
    fog = amg1.haze((60, 0, 6), (160, 60, 12), density=0.05, col=(0.97, 0.98, 1.0))
    dn = fog.active_material.node_tree.nodes['Principled Volume'].inputs['Density']
    for f, d in ((1, 0.05), (N, 0.085)):
        dn.default_value = d; dn.keyframe_insert('default_value', frame=f)
    fog.visible_shadow = True
    cam = R.camera(40, 2.8)
    R.cam_path(cam, [(0, (-1.5, -0.6, 0.95), (8, 0.6, 0.7), 40), (1, (0.6, -0.4, 0.9), (12, 0.6, 0.7), 42)], N, shake=0.004, shake_rot=0.2,
               focus=lambda u, loc: (Vector((X(1 + u * (N - 1)), 0.6, 0.7)) - loc).length)


def build(sid):
    R.reset(); bpy.context.scene.render.fps = FPS
    N = nframes(sid); globals()[sid](N); return N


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
        sc.cycles.volume_step_rate = 4.0; sc.cycles.volume_max_steps = 256
        if still:
            for f_ in still:
                f = max(1, min(N, round(f_ * (N - 1)) + 1)); sc.frame_set(f)
                sc.render.filepath = os.path.join(d, 'still_%04d' % f); bpy.ops.render.render(write_still=True)
        else:
            sc.frame_start = int(os.environ.get('FSTART', sc.frame_start))
            bpy.ops.render.render(animation=True)
        print('DONE', sid, N, flush=True)
