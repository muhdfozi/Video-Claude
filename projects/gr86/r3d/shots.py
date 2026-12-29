"""GR86 Bahagian 1 — gaya kartun 3D (Ricks-style): 14 syot, potong setiap ~1–2 s, kamera sentiasa bergerak.
  bl/bin/python shots.py <out_dir> <w> <h> <spp> <syot...|all> [--still frac]
Masa syot (s) dikunci pada VO (vo_timing.json baris 0–1)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T

FPS = G.FPS
FONT_E = '/home/user/Video-Claude/projects/gr86/build/fonts/Euro.ttf'
FONT_M = '/home/user/Video-Claude/projects/gr86/build/fonts/montserrat-latin-900-normal.ttf'
PAPER = '/home/user/Video-Claude/projects/gr86/build/r3d/paper.png'

SHOTS = [  # (id, t0, t1)
    ('S01', 0.00, 2.10), ('S02', 2.10, 3.30), ('S03', 3.30, 4.62), ('S04', 4.62, 5.75), ('S05', 5.75, 7.45),
    ('S06', 7.45, 8.80), ('S07', 8.80, 11.00), ('S08', 11.00, 12.20), ('S09', 12.20, 15.30), ('S10', 15.30, 16.80),
    ('S11', 16.80, 18.30), ('S12', 18.30, 19.80), ('S13', 19.80, 21.45), ('S14', 21.45, 24.35)]


def nframes(sid):
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def face_to(src, dst):
    """rotz supaya muka watak (paksi -Y tempatan) menghala ke dst."""
    return math.atan2(dst[0] - src[0], -(dst[1] - src[1]))


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ set bilik pameran
def showroom(P, dark=False, banner=True):
    G.M  # noqa
    floor = G.M("sr_floor", (0.55, 0.56, 0.6) if not dark else (0.08, 0.08, 0.09), 0.12, coat=1.0)
    wall = G.M("sr_wall", (0.06, 0.16, 0.24), 0.7)
    T.rbox("floor", (0, 0, -0.05), (80, 80, 0.1), floor, bev=0)
    T.rbox("backwall", (0, 14, 6), (60, 0.4, 12), wall, bev=0)
    T.rbox("sidewall", (-16, 0, 6), (0.4, 60, 12), wall, bev=0)
    T.rbox("sidewall2", (16, 0, 6), (0.4, 60, 12), wall, bev=0)
    strip = G.M("strip", (1.0, 0.93, 0.8), 0.3, emit=6.0)
    for i in range(-3, 4):
        T.rbox("strip", (i * 4.0, 2, 8), (0.25, 30, 0.08), strip, bev=0)
    # tingkap kaca besar di dinding belakang (cahaya biru luar)
    glow = G.M("window_glow", (0.55, 0.75, 1.0), 0.3, emit=2.2)
    for i in range(-3, 4):
        T.rbox("win", (i * 6.0, 13.75, 4.0), (5.2, 0.05, 5.5), glow, bev=0)
        T.rbox("mull", (i * 6.0 + 3, 13.7, 4.0), (0.3, 0.1, 6), G.M("mullion", (0.05, 0.05, 0.06), 0.5), bev=0)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.07, 0.1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    if banner:
        bn = T.empty("banner", (0, 6, 5.0))
        T.rbox("bannerboard", (0, 0, 0), (9.6, 0.12, 2.3), G.M("bannerred", (0.7, 0.02, 0.03), 0.5), bn, bev=0.05)
        ink = G.M("bannerink", (1, 1, 1), 0.4, emit=0.6)
        G.text3d("KENAPA BELI", (0, -0.08, 0.42), 0.72, ink, bn, font=FONT_E, extrude=0.03)
        G.text3d("YANG KOSONG?", (0, -0.08, -0.45), 0.86, ink, bn, font=FONT_E, extrude=0.03)
        for sx in (-3.2, 3.2): T.tube("cable", (sx, 0, 1.0), (sx, 0, 3.5), 0.012, G.M("cablem", (0.05, 0.05, 0.05), 0.4), bn)
    return floor


def key_lights(warm=900, rim=1200, at=(0, 0, 0.6)):
    k = bpy.data.lights.new("key", 'AREA'); k.energy = warm; k.size = 4; k.color = (1.0, 0.88, 0.72)
    ko = bpy.data.objects.new("key", k); bpy.context.scene.collection.objects.link(ko); ko.location = (5, -5, 6); T.look_at(ko, at)
    r = bpy.data.lights.new("rim", 'AREA'); r.energy = rim; r.size = 3; r.color = (0.55, 0.75, 1.0)
    ro = bpy.data.objects.new("rim", r); bpy.context.scene.collection.objects.link(ro); ro.location = (-5, 6, 4); T.look_at(ro, at)
    f = bpy.data.lights.new("fill", 'AREA'); f.energy = warm * 0.35; f.size = 6; f.color = (0.9, 0.92, 1.0)
    fo = bpy.data.objects.new("fill", f); bpy.context.scene.collection.objects.link(fo); fo.location = (-6, -6, 3); T.look_at(fo, at)
    return ko, ro, fo


def spot(loc, at, energy=1500, size=30, col=(1, 0.95, 0.85), blend=0.4):
    l = bpy.data.lights.new("spot", 'SPOT'); l.energy = energy; l.spot_size = math.radians(size); l.spot_blend = blend; l.color = col
    l.shadow_soft_size = 0.3
    o = bpy.data.objects.new("spot", l); bpy.context.scene.collection.objects.link(o); o.location = loc; T.look_at(o, at)
    return o


def turntable(P, loc=(0, 0, 0), r=3.0):
    T.cyl("tt", (loc[0], loc[1], 0.04), r, 0.08, G.M("ttm", (0.12, 0.12, 0.13), 0.25, metal=0.6), verts=64)
    T.torus("ttring", (loc[0], loc[1], 0.08), r, 0.025, G.M("ttglow", (1, 0.2, 0.15), 0.3, emit=4.0))


def moth(P, loc, f0, path, flap=6):
    """Rama-rama kecil: badan + 2 sayap mengepak, ikut laluan [(f, (x,y,z))]."""
    R = T.empty("moth", loc)
    T.sphere("mb", (0, 0, 0), (0.025, 0.06, 0.025), P["moth"], R, seg=10)
    wings = []
    for sx in (-1, 1):
        wp = T.empty("wp", (sx * 0.015, 0, 0.01), R)
        T.sphere("wing", (sx * 0.06, 0, 0), (0.06, 0.05, 0.006), P["moth"], wp, seg=10); wings.append((wp, sx))
    for f, p in path:
        R.location = p; R.keyframe_insert("location", frame=f)
    f1 = path[-1][0]
    for f in range(f0, f1 + 1):
        for wp, sx in wings:
            wp.rotation_euler = (0, sx * math.radians(50) * math.sin((f - f0) * 2 * math.pi / flap * 2.2), 0); wp.keyframe_insert("rotation_euler", frame=f)
    return R


# ------------------------------------------------------------------ syot
def S01(P, N):
    """Hook: bilik pameran, sepanduk 'KENAPA BELI YANG KOSONG?', GR86 merah atas meja putar; Abang masuk dengan kunci."""
    showroom(P); turntable(P)
    car = G.gr86(P, (0, 0, 0.08), math.radians(-25), 'red', 'steel')
    for f in (1, N): car['root'].rotation_euler = (0, 0, math.radians(-25 + 10 * (f - 1) / N)); car['root'].keyframe_insert("rotation_euler", frame=f)
    a = G.abang(P, (-4.5, -1.5, 0), math.radians(55)); G.set_face(a, 1, 'happy')
    G.walk(a, 1, N, 1.0)
    for f, x in ((1, -3.9), (N, -1.9)):
        a['root'].location = (x, -2.6, 0); a['root'].keyframe_insert("location", frame=f)
    key = T.rbox("key", (0, 0, 0), (0.05, 0.02, 0.12), P["trim"], a['J']['shL'], bev=0.01); key.location = (0, -0.03, -0.5)
    key_lights(700, 1500, (0, 0, 1)); spot((0, -1, 7), (0, 0, 0.5), 2500, 40)
    cam = G.camera((-1.0, -9.5, 1.6), (0, 0, 1.6), 24, 2.8)
    G.cam_keys(cam, [(1, (0.0, -7.5, 3.2), (0.0, 6, 4.9), 24), (14, (0.0, -8.0, 2.8), (0.0, 6, 4.6), 24), (N, (-1.2, -9.0, 1.6), (-0.6, 0, 1.3), 22)])
    return cam


def S02(P, N):
    """Close-up Abang senyum sinis; latar GR86 kabur (DOF)."""
    showroom(P, banner=False); turntable(P)
    G.gr86(P, (0, 0, 0.08), math.radians(-15), 'red', 'steel')
    a = G.abang(P, (-1.0, -3.2, 0), face_to((-1.0, -3.2), (-1.4, -5.5))); G.set_face(a, 1, 'smug')
    G.pose(a, 1, shR=(0, 0, 0)); G.pose(a, N, shR=(-70, -10, 0))   # angkat tangan tunjuk
    a['head'].rotation_euler = (0, math.radians(-6), math.radians(10)); a['head'].keyframe_insert("rotation_euler", frame=1)
    a['head'].rotation_euler = (0, math.radians(6), math.radians(-12)); a['head'].keyframe_insert("rotation_euler", frame=N)
    key_lights(500, 1800, (-1, -3.2, 1.4)); spot((-2, -6, 4), (-1, -3.2, 1.5), 900, 25)
    cam = G.camera((-1.6, -5.4, 1.5), (-1.0, -3.2, 1.45), 55, 1.4)
    G.cam_keys(cam, [(1, (-1.9, -5.6, 1.45), (-1.0, -3.2, 1.5), 55), (N, (-0.9, -5.4, 1.55), (-1.0, -3.2, 1.5), 60)])
    return cam


def S03(P, N):
    """'paling kosong sekali' — kamera tarik naik laju; kereta seorang diri di lantai luas, satu lampu sorot."""
    showroom(P, dark=True, banner=False)
    G.gr86(P, (0, 0, 0), math.radians(-30), 'red', 'steel')
    spot((0, 0, 9), (0, 0, 0), 4000, 22, blend=0.15)
    w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs[1].default_value = 0.08
    for o in bpy.data.objects:
        if o.name.startswith(("strip", "win")): o.hide_render = True
    spot((3, -3, 5), (0, 0, 0.5), 600, 40, (0.6, 0.75, 1.0))
    cam = G.camera((0, -3, 3), (0, 0, 0.4), 30, 5.6)
    G.cam_keys(cam, [(1, (0.6, -3.0, 2.6), (0, 0, 0.5), 26), (N, (0.2, -1.2, 14.0), (0, 0, 0), 30)])
    return cam


def S04(P, N):
    """Makro rim besi: kamera meluncur rendah, DOF cetek."""
    showroom(P, banner=False)
    car = G.gr86(P, (0, 0, 0), 0, 'red', 'steel')
    wx = 272 * G.S
    key_lights(900, 1500, (wx, -0.9, 0.3)); spot((wx - 0.5, -2.5, 1.5), (wx, -0.88, 0.32), 600, 30)
    cam = G.camera((wx - 0.6, -1.9, 0.35), (wx, -0.88, 0.32), 40, 1.6)
    G.cam_keys(cam, [(1, (wx - 1.1, -2.3, 0.25), (wx, -0.88, 0.34), 35), (N, (wx + 0.2, -1.9, 0.45), (wx, -0.88, 0.32), 42)])
    for W in car['wheels']:
        W.rotation_euler = (0, 0, 0); W.keyframe_insert("rotation_euler", frame=1)
        W.rotation_euler = (0, math.radians(25), 0); W.keyframe_insert("rotation_euler", frame=N)
    return cam


def S05(P, N):
    """'speaker ada 2 biji je' — keratan X-ray: badan kereta lutsinar biru, 2 speaker merah menyala dalam pintu."""
    showroom(P, dark=True, banner=False)
    w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.03, 0.08, 1)
    for o in bpy.data.objects:
        if o.name.startswith(("strip", "win", "mull", "back", "side")): o.hide_render = True
    car = G.gr86(P, (0, 0, 0), 0, 'red', 'steel')
    xr = bpy.data.materials.new("xray"); xr.use_nodes = True; nt = xr.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); fr = nt.nodes.new("ShaderNodeLayerWeight")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    fr.inputs[0].default_value = 0.25; em.inputs[0].default_value = (0.25, 0.65, 1.0, 1); em.inputs[1].default_value = 3.0
    nt.links.new(fr.outputs["Facing"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    for o in car['root'].children_recursive:
        if o.type in ('MESH', 'CURVE') and o.data.materials:
            for i in range(len(o.data.materials)): o.data.materials[i] = xr
    # speaker merah dalam pintu (2 sahaja) + gelang denyut
    red = G.M("spk", (1.0, 0.1, 0.08), 0.3, emit=6.0)
    rings = []
    for sy in (-1, 1):
        T.cyl("spk", (0.1, sy * 0.78, 0.55), 0.11, 0.05, red, rot=(math.pi / 2, 0, 0))
        r = T.torus("ring", (0.1, sy * 0.8, 0.55), 0.18, 0.012, red, rot=(math.pi / 2, 0, 0)); rings.append(r)
        for k, f in enumerate(range(1, N, 10)):
            r.scale = (1, 1, 1); r.keyframe_insert("scale", frame=f)
            r.scale = (2.4, 2.4, 2.4); r.keyframe_insert("scale", frame=min(N, f + 9))
    # grid lantai biru
    T.rbox("grid", (0, 0, 0.001), (30, 30, 0.002), G.M("gridm", (0.1, 0.35, 0.8), 0.4, emit=0.25), bev=0)
    cam = G.camera((3.5, -4.0, 3.2), (0, 0, 0.5), 30, 8)
    G.cam_keys(cam, [(1, (3.8, -3.6, 3.6), (0.1, 0, 0.5), 30), (N, (1.2, -4.8, 2.6), (0.1, 0, 0.5), 32)])
    return cam


def S06(P, N):
    """'radio pun tak ada' — dalam kabin: konsol tengah dengan lubang radio kosong, sarang labah, rama-rama terbang keluar."""
    dash = P["dash"]
    T.rbox("dashboard", (0, 0.4, 0.9), (2.4, 0.9, 0.35), dash, bev=0.12)
    T.rbox("console", (0, 0.05, 0.55), (0.42, 0.6, 0.6), dash, bev=0.06)
    T.rbox("slot", (0, -0.27, 0.62), (0.3, 0.05, 0.12), G.M("hole", (0.0, 0.0, 0.0), 1.0), bev=0.01)
    T.rbox("bezel", (0, -0.255, 0.62), (0.36, 0.04, 0.17), P["steel"], bev=0.02)
    for sx in (-0.12, 0, 0.12): T.cyl("knob", (sx, -0.27, 0.45), 0.03, 0.04, P["steel"], rot=(math.pi / 2, 0, 0))
    T.rbox("vent", (0, -0.2, 0.86), (0.45, 0.05, 0.08), P["trim"], bev=0.02)
    web = G.M("web", (0.9, 0.9, 0.9), 0.5)
    for k in range(6):
        a = k * math.pi / 6
        T.tube("web", (0.15 * math.cos(a) - 0.0, -0.3, 0.62 + 0.06 * math.sin(a)), (-0.15 * math.cos(a), -0.3, 0.62 - 0.06 * math.sin(a)), 0.0015, web)
    T.rbox("wheelcol", (-0.65, -0.1, 0.8), (0.12, 0.6, 0.12), dash, bev=0.04)
    st = T.torus("steer", (-0.65, -0.45, 0.85), 0.19, 0.025, dash, rot=(math.radians(70), 0, 0))
    T.rbox("windshieldin", (0, 1.4, 1.4), (3, 0.05, 1.2), G.M("sky_in", (0.6, 0.8, 1.0), 0.3, emit=1.5), bev=0, rot=(math.radians(-30), 0, 0))
    for sx in (-1, 1): T.rbox("seat", (sx * 0.5, -1.1, 0.5), (0.5, 0.5, 0.9), P["seat"], bev=0.12)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.65, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    spot((0.3, -1.2, 1.6), (0, -0.27, 0.62), 120, 35, (1, 0.9, 0.75))
    k = bpy.data.lights.new("sunin", 'SUN'); k.energy = 2.5; ko = bpy.data.objects.new("sunin", k); bpy.context.scene.collection.objects.link(ko); ko.rotation_euler = (math.radians(50), 0, math.radians(160))
    moth(P, (0, -0.3, 0.62), int(N * 0.35), [(int(N * 0.35), (0, -0.25, 0.62)), (int(N * 0.6), (0.08, -0.45, 0.72)), (N, (0.25, -0.75, 0.9))])
    cam = G.camera((0.05, -1.2, 0.8), (0, -0.27, 0.62), 35, 2.0)
    G.cam_keys(cam, [(1, (0.25, -1.35, 0.85), (0, -0.27, 0.64), 30), (N, (0.08, -0.85, 0.7), (0, -0.27, 0.64), 36)])
    return cam


def S07(P, N):
    """'Mesti korang ingat dia tak ada bajet kan?' — Abang buka dompet, rama-rama terbang keluar, muka terkejut."""
    showroom(P, banner=False); turntable(P)
    G.gr86(P, (0.5, 1.0, 0.08), math.radians(-20), 'red', 'steel')
    a = G.abang(P, (-1.2, -2.6, 0), face_to((-1.2, -2.6), (-1.2, -4.6)))
    G.set_face(a, 1, 'flat'); G.set_face(a, int(N * 0.5), 'wide')
    G.pose(a, 1, shL=(-60, 30, 0), shR=(-60, -30, 0)); G.pose(a, N, shL=(-75, 30, 0), shR=(-75, -30, 0))
    # dompet di depan dada
    wal = T.empty("wallet", (-1.2, -2.95, 1.0))
    L = T.rbox("wl", (-0.09, 0, 0), (0.18, 0.02, 0.12), P["wallet"], wal, bev=0.01)
    Rr = T.empty("wrh", (0, 0, 0), wal); T.rbox("wr", (0.09, 0, 0), (0.18, 0.02, 0.12), P["wallet"], Rr, bev=0.01)
    Rr.rotation_euler = (0, 0, math.radians(-80)); Rr.keyframe_insert("rotation_euler", frame=1)
    Rr.rotation_euler = (0, 0, math.radians(-10)); Rr.keyframe_insert("rotation_euler", frame=int(N * 0.3))
    for k in range(3):
        f0 = int(N * 0.35) + k * 5
        moth(P, (-1.2, -2.95, 1.05), f0, [(f0, (-1.2 + k * 0.02, -2.97, 1.02)), (f0 + 18, (-1.0 - k * 0.2, -3.3, 1.5 + k * 0.1)), (N, (-0.6 - k * 0.5, -3.6, 2.2 + k * 0.2))])
    key_lights(600, 1500, (-1.2, -2.6, 1.2)); spot((-2, -5, 3.5), (-1.2, -2.7, 1.2), 900, 25)
    cam = G.camera((-1.2, -4.6, 1.3), (-1.2, -2.8, 1.25), 40, 2.2)
    G.cam_keys(cam, [(1, (-1.5, -4.7, 1.2), (-1.2, -2.8, 1.25), 38), (N, (-0.9, -4.3, 1.35), (-1.2, -2.8, 1.3), 44)])
    cam.rotation_mode = 'XYZ'
    return cam


def S08(P, N):
    """'Kau tunggu dulu.' — Abang pusing ke kamera, angkat jari; snap zoom."""
    showroom(P, banner=False); turntable(P)
    G.gr86(P, (0.5, 1.5, 0.08), math.radians(-20), 'red', 'steel')
    a = G.abang(P, (-0.6, -2.4, 0), math.radians(70)); G.set_face(a, 1, 'smug')
    a['root'].rotation_euler = (0, 0, math.radians(70)); a['root'].keyframe_insert("rotation_euler", frame=1)
    a['root'].rotation_euler = (0, 0, math.radians(0)); a['root'].keyframe_insert("rotation_euler", frame=6)
    G.pose(a, 1, shL=(0, 14, 0)); G.pose(a, 6, shL=(-150, 10, 0))
    key_lights(600, 1800, (-0.6, -2.4, 1.4)); spot((-0.6, -5, 3.5), (-0.6, -2.4, 1.4), 900, 25)
    cam = G.camera((-0.6, -6.0, 1.4), (-0.6, -2.4, 1.3), 35, 2.0)
    G.cam_keys(cam, [(1, (-0.6, -6.0, 1.4), (-0.6, -2.4, 1.3), 35), (7, (-0.6, -4.2, 1.5), (-0.6, -2.4, 1.45), 45), (N, (-0.6, -4.0, 1.5), (-0.6, -2.4, 1.45), 47)])
    return cam


PODS = [('RZ', 'white', 'alloy', 1.6, -6.0), ('SZ', 'silver', 'alloyblk', 0.9, 0.0), ('RC', 'red', 'steel', 0.12, 6.0)]


def podiums(P, drop=None, N=1):
    cars = []
    for i, (lab, paint, wh, h, x) in enumerate(PODS):
        T.cyl("pod", (x, 2, h / 2), 2.7, h, P["podium"], verts=64)
        T.torus("podring", (x, 2, h), 2.7, 0.03, G.M("podglow" + lab, (1, 0.2, 0.15) if lab == 'RC' else (1, 0.85, 0.5), 0.3, emit=4.0))
        ink = G.M("podink" + lab, (1, 1, 1), 0.4, emit=1.5)
        G.text3d(lab, (x, 2 - 2.72, max(0.25, h * 0.5)), min(0.9, max(0.22, h * 0.55)), ink, None, font=FONT_E, extrude=0.02)
        c = G.gr86(P, (x, 2, h), math.radians(-28), paint, wh, name="car" + lab); cars.append(c)
        if drop:
            f0 = drop[i]
            c['root'].location = (x, 2, h + 9); c['root'].keyframe_insert("location", frame=1); c['root'].keyframe_insert("location", frame=f0)
            c['root'].location = (x, 2, h); c['root'].keyframe_insert("location", frame=f0 + 6)
            c['root'].location = (x, 2, h + 0.25); c['root'].keyframe_insert("location", frame=f0 + 9)
            c['root'].location = (x, 2, h); c['root'].keyframe_insert("location", frame=f0 + 12)
    return cars


def S09(P, N):
    """'So GR86 ni ada 3 spek.' — tiga kereta jatuh ke podium satu-satu (putih RZ, perak SZ, merah RC)."""
    showroom(P, banner=False)
    t0 = 12.20
    def fr(t): return max(2, round((t - t0) * FPS))
    podiums(P, drop=[fr(13.4), fr(13.95), fr(14.4)], N=N)
    key_lights(900, 2200, (0, 2, 1)); spot((-6, -3, 9), (-6, 2, 1.6), 2500, 30); spot((0, -3, 9), (0, 2, 1), 2000, 30); spot((6, -3, 9), (6, 2, 0.2), 1600, 30)
    cam = G.camera((0, -16, 4), (0, 2, 1.5), 26, 6)
    G.cam_keys(cam, [(1, (2.5, -12.5, 5.5), (0, 2, 1.8), 22), (N, (-1.0, -13.0, 2.6), (0, 2, 1.4), 24)])
    return cam


def _pod_shot(P, N, idx, cam_from, cam_to, flicker=False):
    showroom(P, banner=False)
    cars = podiums(P)
    lab, paint, wh, h, x = PODS[idx]
    key_lights(700, 2000, (x, 2, h + 0.7))
    s = spot((x - 1.5, -3, h + 7), (x, 2, h + 0.5), 2600, 28)
    if flicker:
        for f in range(1, N + 1):
            on = not (int(N * 0.55) < f < int(N * 0.62) or int(N * 0.7) < f < int(N * 0.74))
            s.data.energy = 2600 if on else 60; s.data.keyframe_insert("energy", frame=f)
    cam = G.camera(cam_from[0], cam_from[1], cam_from[2], 3.2)
    G.cam_keys(cam, [(1,) + cam_from, (N,) + cam_to])
    return cam


def S10(P, N):
    """'RZ yang paling penuh' — RZ putih atas podium paling tinggi, kamera dongak naik."""
    x, h = -6.0, 1.6
    return _pod_shot(P, N, 0, ((x + 3.2, -4.0, 0.6), (x, 2, h + 0.4), 30), ((x + 2.2, -4.6, 1.6), (x, 2, h + 0.7), 34))


def S11(P, N):
    """'SZ yang tengah' — SZ perak, kamera meluncur sisi."""
    x, h = 0.0, 0.9
    return _pod_shot(P, N, 1, ((x - 3.6, -4.2, 1.3), (x, 2, h + 0.5), 32), ((x - 1.6, -5.0, 1.5), (x, 2, h + 0.5), 34))


def S12(P, N):
    """'RC yang paling bawah' — RC merah di lantai; kamera tunduk dari papan tanda ke bawah, lampu berkelip."""
    x, h = 6.0, 0.12
    return _pod_shot(P, N, 2, ((x + 2.6, -4.0, 2.6), (x, 2, 1.6), 30), ((x + 2.0, -4.2, 0.9), (x, 2, 0.4), 32), flicker=True)


def S13(P, N):
    """'Kalau kau tengok atas kertas' — POV atas bahu Abang memegang kertas spek."""
    showroom(P, banner=False)
    a = G.abang(P, (0, 0, 0), 0.0); G.set_face(a, 1, 'flat')
    G.pose(a, 1, shL=(-70, 25, 0), shR=(-70, -25, 0))
    pm = T.mat("paperm", (1, 1, 1), 0.6)
    nt = pm.node_tree; b = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(PAPER)
    nt.links.new(ti.outputs[0], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.5, 1.12), rotation=(math.radians(-55), 0, 0))
    pl = bpy.context.object; pl.scale = (-0.42, -0.56, 1); pl.data.materials.append(pm)
    key_lights(600, 1200, (0, -0.4, 1.1)); spot((0.6, 0.2, 2.6), (0, -0.5, 1.1), 260, 40)
    cam = G.camera((0.25, 0.55, 2.05), (0, -0.42, 1.1), 30, 2.2)
    G.cam_keys(cam, [(1, (0.0, -0.3, 1.66), (0.0, -0.5, 1.13), 21), (N, (-0.04, -0.33, 1.6), (-0.1, -0.52, 1.1), 30)])
    a['head'].hide_render = True
    for o in a['root'].children_recursive: o.hide_render = True
    for sx in (-1, 1):
        T.sphere("hold", (sx * 0.215, -0.56, 1.06), (0.05, 0.035, 0.06), P["black"], seg=12)
    return cam


def S14(P, N):
    """'memang orang akan skip RC ni.' — orang ramai jalan lalu RC (merah) terus ke RZ; lampu RC padam."""
    showroom(P, banner=False)
    podiums(P)
    shirts = [G.M("sh1", (0.1, 0.35, 0.75), 0.8), G.M("sh2", (0.9, 0.65, 0.1), 0.8), G.M("sh3", (0.2, 0.6, 0.3), 0.8), G.M("sh4", (0.75, 0.75, 0.78), 0.8)]
    for i, m in enumerate(shirts):
        ch = G.abang(P, (9.5 + i * 1.1, -2.2 - (i % 2) * 0.7, 0), math.radians(-60), shirt=m, cap=False, name=f"ppl{i}")
        G.set_face(ch, 1, 'happy' if i % 2 else 'open'); G.walk(ch, 1, N, 1.1)
        ch['root'].location = (9.5 + i * 1.1, -2.2 - (i % 2) * 0.7, 0); ch['root'].keyframe_insert("location", frame=1)
        ch['root'].location = (1.0 + i * 1.1, -2.2 - (i % 2) * 0.7, 0); ch['root'].keyframe_insert("location", frame=N)
        ch['head'].rotation_euler = (0, 0, math.radians(35)); ch['head'].keyframe_insert("rotation_euler", frame=1)
    key_lights(700, 2000, (3, 0, 1))
    s = spot((6.0 - 1.5, -3, 7.1), (6.0, 2, 0.6), 2600, 28)
    fo = round((23.0 - 21.45) * FPS)
    s.data.energy = 2600; s.data.keyframe_insert("energy", frame=fo)
    s.data.energy = 30; s.data.keyframe_insert("energy", frame=fo + 3)
    spot((-6, -3, 9), (-6, 2, 1.6), 2800, 30)
    cam = G.camera((8.5, -6.5, 0.9), (5.0, 1.0, 0.8), 24, 4)
    G.cam_keys(cam, [(1, (9.0, -7.0, 0.8), (5.2, 0.5, 0.9), 24), (N, (8.0, -5.6, 1.0), (5.6, 1.5, 0.6), 28)])
    return cam


def build(sid):
    T.reset(); G.OUTLINED.clear()
    P = G.palette(); N = nframes(sid)
    cam = globals()[sid](P, N)
    return N


if __name__ == '__main__':
    argv = sys.argv[1:]
    out, w, h, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    still = None
    if '--still' in argv:
        i = argv.index('--still'); still = [float(x) for x in argv[i + 1].split(',')]; argv = argv[:i]
    ids = [s for s, _, _ in SHOTS] if argv[4] == 'all' else argv[4:]
    for sid in ids:
        N = build(sid)
        if still:
            for fr in still:
                f = max(1, min(N, round(1 + fr * (N - 1))))
                G.render_setup(w, h, spp, f"{out}/{sid}_{int(fr*100):03d}.jpg", f, f, mb=False)
                bpy.context.scene.frame_set(f); bpy.ops.render.render(write_still=True)
        else:
            os.makedirs(f"{out}/{sid}", exist_ok=True)
            G.render_setup(w, h, spp, f"{out}/{sid}/####", 1, N)
            bpy.ops.render.render(animation=True)
        print('DONE', sid, N, flush=True)
