"""GR86 Bahagian 2 (24.35–46.53 s) — gaya kartun 3D. Enjin, boxer, Subaru, LSD, manual, 'kereta kosong', jadilah macam ni.
  bl/bin/python shots2.py <out_dir> <w> <h> <spp> <syot...|all> [--still frac,...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T
from shots import showroom, key_lights, spot, turntable, moth, face_to, FONT_E, FONT_M

FPS = G.FPS
TITLE = 'GR86 · BAHAGIAN 2 · PAPAN CERITA 3D'
SHOTS = [
    ('B2S01', 24.35, 25.85), ('B2S02', 25.85, 28.05), ('B2S03', 28.05, 29.85), ('B2S04', 29.85, 31.30),
    ('B2S05', 31.30, 33.10), ('B2S06', 33.10, 34.35), ('B2S07', 34.35, 35.95), ('B2S08', 35.95, 37.85),
    ('B2S09', 37.85, 39.20), ('B2S10', 39.20, 41.65), ('B2S11', 41.65, 43.95), ('B2S12', 43.95, 46.53)]
WHIP_IN = {'B2S02', 'B2S05', 'B2S07', 'B2S10', 'B2S12'}
SHAKE = {'B2S10': [40.0], 'B2S12': [45.2]}
DARK = {}
NOTES = {
    'B2S01': ('"Tapi yang peliknya,"', 'Abang garu kepala, tanda soal merah terapung atas kepala. Kamera tolak masuk.'),
    'B2S02': ('"enjin dia Toyota tak usik pun."', 'Whip. X-ray GR86 merah, enjin menyala jingga di depan. Kamera meluncur ke enjin.'),
    'B2S03': ('"Sama je dengan yang paling mahal,"', 'RC dan RZ X-ray sebelah-menyebelah, enjin sama. Tanda "=" terapung di tengah.'),
    'B2S04': ('"2.4 boxer,"', 'Makro enjin boxer atas pemegang, omboh kiri-kanan menumbuk. Label "2.4". Kamera orbit.'),
    'B2S05': ('"buat sekali dengan Subaru."', 'Whip. Kilang: enjin atas penghantar, papan "TOYOTA × SUBARU". Dua pekerja high-five.'),
    'B2S06': ('"LSD pun ada."', 'X-ray belakang: gandar dan LSD emas berpusing. Label "LSD".'),
    'B2S07': ('"Manual pula tu,"', 'Whip. Close-up tuil gear manual, tangan Abang tolak dari 1 ke 2.'),
    'B2S08': ('"sebab RC ni memang tak ada auto."', 'Ruang kaki: 3 pedal, kasut merah tekan klac. Papan "AUTO" dipangkah merah.'),
    'B2S09': ('"So memang manual sahaja."', 'Pandangan atas tombol gear (corak H), kamera berpusing turun.'),
    'B2S10': ('"So basically Toyota bagi korang kereta kosong."', 'Whip. Kotak hadiah gergasi, penutup terbang, dinding jatuh: GR86 kosong di dalam.'),
    'B2S11': ('"Yang lain tu, pandai-pandai korang lah."', 'Abang angkat bahu. Rim, sayap karbon dan spanar terapung berpusing di sekeliling.'),
    'B2S12': ('"And then, jadilah macam ni."', 'Whip. Dewan gelap; pada "jadilah" lampu sorot menyala: GR86 dah full mod (rim sport, GT wing, rendah).'),
}


def nframes(sid):
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def F(sid, t):
    """Masa global (s) -> frame tempatan syot."""
    for s, a, b in SHOTS:
        if s == sid: return max(1, round((t - a) * FPS) + 1)


# ------------------------------------------------------------------ prop bersama
def xray_mat(name="xray", col=(0.25, 0.65, 1.0), strength=3.0, facing=0.25):
    if name in bpy.data.materials: return bpy.data.materials[name]
    xr = bpy.data.materials.new(name); xr.use_nodes = True; nt = xr.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader"); fr = nt.nodes.new("ShaderNodeLayerWeight")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    fr.inputs[0].default_value = facing; em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = strength
    nt.links.new(fr.outputs["Facing"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    return xr


def xray_car(car, m):
    for o in car['root'].children_recursive:
        if o.type in ('MESH', 'CURVE') and o.data.materials:
            for i in range(len(o.data.materials)): o.data.materials[i] = m


def xray_env(bg=(0.01, 0.03, 0.08)):
    showroom(G.palette() if False else _P, dark=True, banner=False)
    w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
    for o in bpy.data.objects:
        if o.name.startswith(("strip", "win", "mull", "back", "side")): o.hide_render = True
    T.rbox("grid", (0, 0, 0.001), (40, 40, 0.002), G.M("gridm", (0.1, 0.35, 0.8), 0.4, emit=0.25), bev=0)


def boxer(P, loc=(0, 0, 0), s=1.0, parent=None, rotz=0.0, glow=None):
    """Enjin boxer (flat-4): blok tengah, 2 kepala silinder melintang (paksi Y), omboh bertentangan, plenum atas berlabel 2.4."""
    R = T.empty("boxer", loc, parent, rot=(0, 0, rotz)); R.scale = (s,) * 3
    alu = G.M("alu", (0.62, 0.64, 0.68), 0.35, metal=0.9) if not glow else glow
    red = G.M("camred", (0.75, 0.03, 0.03), 0.3, coat=0.8) if not glow else glow
    blk = P["trim"] if not glow else glow
    T.rbox("block", (0, 0, 0), (0.62, 0.36, 0.34), alu, R, bev=0.04)
    T.rbox("sump", (0, 0, -0.24), (0.5, 0.3, 0.14), blk, R, bev=0.03)
    pist = []
    for sy in (-1, 1):
        T.rbox("head", (0, sy * 0.42, 0), (0.58, 0.16, 0.3), alu, R, bev=0.04)
        T.rbox("camcover", (0, sy * 0.53, 0.02), (0.56, 0.06, 0.24), red, R, bev=0.03)
        for k, x in enumerate((-0.15, 0.15)):
            T.cyl("bore", (x, sy * 0.25, 0), 0.085, 0.12, alu, R, rot=(math.pi / 2, 0, 0), verts=20)
            p = T.cyl("piston", (x, sy * 0.25, 0), 0.07, 0.07, G.M("pist", (0.85, 0.86, 0.9), 0.2, metal=1.0) if not glow else glow, R, rot=(math.pi / 2, 0, 0), verts=20)
            pist.append((p, sy, k))
    T.rbox("plenum", (0, 0, 0.3), (0.5, 0.3, 0.16), blk, R, bev=0.05)
    for sy in (-1, 1):
        for x in (-0.15, 0.15): T.tube("runner", (x, sy * 0.12, 0.28), (x, sy * 0.36, 0.14), 0.035, blk, R, verts=10)
    T.cyl("pulley", (0.36, 0, -0.02), 0.11, 0.05, blk, R, rot=(0, math.pi / 2, 0))
    return dict(root=R, pistons=pist)


def pump(eng, f0, f1, period=6):
    for f in range(f0, f1 + 1, 2):
        for p, sy, k in eng['pistons']:
            ph = (f - f0) / period * 2 * math.pi + k * math.pi
            p.location.y = sy * (0.25 + 0.07 * math.sin(ph)); p.keyframe_insert("location", frame=f)


def sign_text(txt, loc, size, col=(1, 1, 1), emit=1.5, rot=(math.pi / 2, 0, 0), parent=None, font=None):
    return G.text3d(txt, loc, size, G.M("sg_" + txt[:6], col, 0.4, emit=emit), parent, rot=rot, font=font or FONT_E, extrude=0.02)


def floating_wheel(P, loc, kind="work"):
    W = T.empty("fw", loc)
    T.cyl("tyre", (0, 0, 0), 0.315, 0.22, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=40)
    if kind == "work": G.work_rim(P, W, -0.112)
    else:
        T.cyl("rim", (0, -0.1, 0), 0.205, 0.02, P["steel"], W, rot=(math.pi / 2, 0, 0), verts=40)
        for k in range(8):
            a = k * math.pi / 4
            T.cyl("hole", (math.cos(a) * 0.135, -0.109, math.sin(a) * 0.135), 0.03, 0.012, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=12)
        T.cyl("hub", (0, -0.112, 0), 0.07, 0.03, P["steel"], W, rot=(math.pi / 2, 0, 0))
    return W


def spin(o, f0, f1, axis=2, turns=1.0, base=(0, 0, 0)):
    for f in (f0, f1):
        r = list(base); r[axis] += turns * 2 * math.pi * (f - f0) / max(1, f1 - f0)
        o.rotation_euler = r; o.keyframe_insert("rotation_euler", frame=f)
    if o.animation_data and o.animation_data.action:
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def _fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:   # Blender 5: action berlapis
        out = []
        for ly in act.layers:
            for st in ly.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out


_P = None


# ------------------------------------------------------------------ syot
def B2S01(P, N):
    showroom(P, banner=False); turntable(P)
    G.gr86(P, (0.6, 1.4, 0.08), math.radians(-20), 'red', 'steel')
    a = G.abang(P, (-0.8, -2.4, 0), face_to((-0.8, -2.4), (-0.6, -5.2))); G.set_face(a, 1, 'flat')
    G.pose(a, 1, shR=(0, -14, 0)); G.pose(a, 8, shR=(-160, -40, 0))   # garu kepala
    for f in range(8, N + 1, 4):
        a['J']['shR'].rotation_euler = (math.radians(-160), math.radians(-40 + (10 if (f // 4) % 2 else -10)), 0); a['J']['shR'].keyframe_insert("rotation_euler", frame=f)
    q = sign_text("?", (-0.55, -2.45, 2.25), 0.6, (1.0, 0.08, 0.06), 2.0)
    for f in range(1, N + 1, 6):
        q.location.z = 2.25 + 0.06 * math.sin(f / 6 * math.pi); q.keyframe_insert("location", frame=f)
    q.scale = (0.01,) * 3; q.keyframe_insert("scale", frame=1); q.scale = (1.15,) * 3; q.keyframe_insert("scale", frame=5); q.scale = (1,) * 3; q.keyframe_insert("scale", frame=8)
    key_lights(600, 1800, (-0.8, -2.4, 1.4)); spot((-1.4, -5.5, 3.5), (-0.8, -2.4, 1.4), 900, 25)
    cam = G.camera((-0.6, -5.6, 1.5), (-0.7, -2.4, 1.6), 38, 2.0)
    G.cam_keys(cam, [(1, (-0.4, -6.0, 1.4), (-0.7, -2.4, 1.65), 36), (N, (-0.7, -5.0, 1.6), (-0.7, -2.4, 1.7), 42)])


def B2S02(P, N):
    xray_env()
    car = G.gr86(P, (0, 0, 0), 0, 'red', 'steel'); xray_car(car, xray_mat("xr_red", (1.0, 0.35, 0.3), 2.2))
    glow = G.M("engglow", (1.0, 0.45, 0.08), 0.4, emit=5.0)
    e = boxer(P, (1.45, 0, 0.5), 0.75, glow=glow); pump(e, 1, N, 8)
    cam = G.camera((3.0, -3.5, 2.2), (1.2, 0, 0.5), 30, 6)
    G.cam_keys(cam, [(1, (0.2, -4.2, 2.4), (0.6, 0, 0.6), 28), (N, (2.4, -2.4, 1.6), (1.45, 0, 0.5), 34)])


def B2S03(P, N):
    xray_env()
    rc = G.gr86(P, (0, -1.3, 0), 0, 'red', 'steel', name='rc'); xray_car(rc, xray_mat("xr_red", (1.0, 0.35, 0.3), 2.2))
    rz = G.gr86(P, (0, 1.3, 0), 0, 'white', 'alloy', name='rz'); xray_car(rz, xray_mat("xr_wht", (0.6, 0.8, 1.0), 2.2))
    glow = G.M("engglow", (1.0, 0.45, 0.08), 0.4, emit=5.0)
    for y in (-1.3, 1.3):
        e = boxer(P, (1.45, y, 0.5), 0.75, glow=glow); pump(e, 1, N, 8)
    eqm = G.M("eq", (1, 1, 1), 0.4, emit=4)
    E = T.empty("eq", (2.2, 0, 1.3))
    for dz in (-0.09, 0.09): T.rbox("eqbar", (0, 0, dz), (0.06, 0.45, 0.09), eqm, E, bev=0.02)
    E.scale = (0.01,) * 3; E.keyframe_insert("scale", frame=1); E.keyframe_insert("scale", frame=F('B2S03', 28.6))
    E.scale = (1.2,) * 3; E.keyframe_insert("scale", frame=F('B2S03', 28.6) + 4); E.scale = (1,) * 3; E.keyframe_insert("scale", frame=F('B2S03', 28.6) + 7)
    sign_text("RC", (2.25, -1.3, 1.55), 0.35, (1, 0.4, 0.35), 3, rot=(math.pi / 2, 0, math.pi / 2))
    sign_text("RZ", (2.25, 1.3, 1.55), 0.35, (0.7, 0.85, 1), 3, rot=(math.pi / 2, 0, math.pi / 2))
    cam = G.camera((7.0, 0, 3.2), (0.8, 0, 0.7), 26, 8)
    G.cam_keys(cam, [(1, (7.4, -0.7, 3.5), (0.8, 0, 0.8), 25), (N, (6.6, 0.6, 2.7), (0.9, 0, 0.8), 27)])


def B2S04(P, N):
    showroom(P, dark=True, banner=False)
    for o in bpy.data.objects:
        if o.name.startswith(("strip", "win")): o.hide_render = True
    e = boxer(P, (0, 0, 1.0), 1.0); pump(e, 1, N, 5)
    T.cyl("stand", (0, 0, 0.45), 0.06, 0.9, P["trim"]); T.cyl("standbase", (0, 0, 0.03), 0.5, 0.06, P["trim"])
    sign_text("2.4", (0, -0.16, 1.39), 0.13, (1, 1, 1), 2.5, rot=(0, 0, 0))
    sign_text("BOXER", (0, -0.75, 0.35), 0.16, (1, 0.25, 0.15), 3.0)
    key_lights(500, 2500, (0, 0, 1.0)); spot((1.5, -2.5, 3), (0, 0, 1.0), 900, 30, (1, 0.85, 0.7))
    r2 = spot((-2, 1.5, 2.5), (0, 0, 1.0), 1400, 35, (0.4, 0.6, 1.0))
    cam = G.camera((1.4, -1.9, 1.7), (0, 0, 1.05), 35, 2.8)
    G.cam_keys(cam, [(1, (2.2, -2.0, 1.9), (0, 0, 0.95), 30), (N // 2, (0.8, -2.8, 1.75), (0, -0.2, 0.9), 30), (N, (-0.8, -2.7, 1.65), (0, -0.2, 0.9), 32)])


def B2S05(P, N):
    floor = G.M("factfloor", (0.35, 0.37, 0.4), 0.4)
    T.rbox("floor", (0, 0, -0.05), (60, 60, 0.1), floor, bev=0)
    T.rbox("wall", (0, 9, 5), (60, 0.4, 10), G.M("factwall", (0.62, 0.66, 0.7), 0.7), bev=0)
    for i in range(-4, 5): T.rbox("lampbar", (i * 3.5, 2, 6), (0.3, 16, 0.1), G.M("flamp", (1, 0.97, 0.9), 0.3, emit=5), bev=0)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    # penghantar
    T.rbox("belt", (0, 0, 0.8), (16, 1.1, 0.08), G.M("belt", (0.06, 0.06, 0.07), 0.8), bev=0.02)
    for sy in (-1, 1): T.rbox("rail", (0, sy * 0.6, 0.85), (16, 0.06, 0.12), G.M("railm", (0.95, 0.7, 0.05), 0.5), bev=0.01)
    for i in range(-8, 9): T.rbox("leg", (i * 1.0, 0, 0.4), (0.08, 1.0, 0.8), P["trim"], bev=0.01)
    for i in range(5):
        e = boxer(P, (-6 + i * 2.6, 0, 1.15), 0.55)
        e['root'].keyframe_insert("location", frame=1); e['root'].location.x += 2.0; e['root'].keyframe_insert("location", frame=N)
        for fc in _fcurves(e['root'].animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    # papan tanda
    sg = T.empty("signroot", (0, 3.5, 3.6))
    T.rbox("signboard", (0, 0.05, 0), (6.6, 0.1, 1.2), G.M("signbg", (0.08, 0.1, 0.14), 0.5), sg, bev=0.05)
    sign_text("TOYOTA × SUBARU", (0, -0.03, -0.14), 0.4, (1, 1, 1), 2.5, parent=sg)
    hat = G.M("hardhat", (1.0, 0.78, 0.05), 0.4)
    for i, (x, shirt) in enumerate(((-0.75, G.M("shT", (0.8, 0.05, 0.05), 0.8)), (0.75, G.M("shS", (0.05, 0.2, 0.6), 0.8)))):
        ch = G.abang(P, (x, 1.25, 0), face_to((x, 1.25), (0, -4)), shirt=shirt, cap=False, name=f"wk{i}")
        G.set_face(ch, 1, 'happy')
        T.sphere("hat", (0, 0, 0.42), (0.33, 0.31, 0.2), hat, ch['head'], seg=20)
        side = 'shL' if x < 0 else 'shR'; sg_ = 1 if x < 0 else -1
        f5 = F('B2S05', 32.1)
        G.pose(ch, 1, **{side: (0, sg_ * 14, 0)}); G.pose(ch, f5 - 6, **{side: (-150, sg_ * -20, 0)})
        G.pose(ch, f5, **{side: (-150, sg_ * -45, 0)}); G.pose(ch, f5 + 4, **{side: (-150, sg_ * -30, 0)})
    star = T.sphere("clap", (0, 0.9, 2.15), (0.12,) * 3, G.M("clapm", (1, 0.9, 0.5), 0.3, emit=12), seg=12)
    f5 = F('B2S05', 32.1)
    star.scale = (0.001,) * 3; star.keyframe_insert("scale", frame=f5 - 1); star.scale = (1.6,) * 3; star.keyframe_insert("scale", frame=f5 + 1)
    star.scale = (0.001,) * 3; star.keyframe_insert("scale", frame=f5 + 6)
    key_lights(600, 1500, (0, 1, 1.4))
    cam = G.camera((0, -3.4, 1.8), (0, 1.2, 1.9), 26, 4)
    G.cam_keys(cam, [(1, (-1.2, -3.6, 1.5), (0, 1.2, 2.0), 24), (N, (0.6, -3.1, 1.9), (0, 1.4, 2.1), 28)])


def B2S06(P, N):
    xray_env()
    car = G.gr86(P, (0, 0, 0), 0, 'red', 'steel'); xray_car(car, xray_mat("xr_red", (1.0, 0.35, 0.3), 2.0))
    gold = G.M("goldglow", (1.0, 0.75, 0.15), 0.3, emit=6.0)
    x = -272 * G.S
    T.sphere("diff", (x, 0, 0.33), (0.17, 0.15, 0.15), gold, seg=24)
    for sy in (-1, 1): T.tube("axle", (x, sy * 0.12, 0.33), (x, sy * 0.66, 0.315), 0.03, gold)
    T.tube("prop", (x + 0.15, 0, 0.34), (1.1, 0, 0.42), 0.035, gold)
    rg = T.torus("ringgear", (x, -0.16, 0.33), 0.13, 0.02, G.M("rg", (1, 0.95, 0.6), 0.3, emit=8), rot=(math.pi / 2, 0, 0))
    spin(rg, 1, N, axis=1, turns=2.0, base=(math.pi / 2, 0, 0))
    for W in car['wheels']: spin(W, 1, N, axis=1, turns=1.0)
    lab = sign_text("LSD", (x, 0.0, 1.45), 0.32, (1.0, 0.85, 0.2), 4, rot=(math.pi / 2, 0, math.radians(-35)))
    lab.scale = (0.01,) * 3; lab.keyframe_insert("scale", frame=1); lab.keyframe_insert("scale", frame=F('B2S06', 33.25))
    lab.scale = (1.2,) * 3; lab.keyframe_insert("scale", frame=F('B2S06', 33.25) + 4); lab.scale = (1,) * 3; lab.keyframe_insert("scale", frame=F('B2S06', 33.25) + 7)
    cam = G.camera((-3.2, -2.6, 0.7), (x, 0, 0.5), 30, 6)
    G.cam_keys(cam, [(1, (-3.4, -2.2, 0.5), (x, 0, 0.55), 30), (N, (-2.6, -2.9, 0.95), (x, 0, 0.7), 32)])


def cabin_basic(P, bright=True):
    """Kabin ringkas: papan pemuka, konsol tengah, cermin depan bercahaya. Hadapan = +Y, pemandu (RHD) di +X."""
    dash = P["dash"]
    T.rbox("dashboard", (0, 0.5, 0.9), (2.6, 0.9, 0.35), dash, bev=0.12)
    T.rbox("console", (0, 0.1, 0.55), (0.42, 0.7, 0.6), dash, bev=0.06)
    T.rbox("floor", (0, -0.5, 0.0), (3, 4, 0.05), G.M("carpet", (0.05, 0.05, 0.055), 0.9), bev=0)
    T.rbox("windshieldin", (0, 1.4, 1.4), (3, 0.05, 1.2), G.M("sky_in", (0.6, 0.8, 1.0), 0.3, emit=1.6 if bright else 0.6), bev=0, rot=(math.radians(-30), 0, 0))
    for sx in (-1, 1): T.rbox("door", (sx * 1.0, -0.4, 0.7), (0.08, 2.4, 0.9), dash, bev=0.05)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.65, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    k = bpy.data.lights.new("sunin", 'SUN'); k.energy = 2.5; ko = bpy.data.objects.new("sunin", k); bpy.context.scene.collection.objects.link(ko); ko.rotation_euler = (math.radians(50), 0, math.radians(160))


def shifter(P, loc=(0, -0.05, 0.85)):
    gate = T.rbox("gateplate", (loc[0], loc[1], loc[2] + 0.005), (0.2, 0.24, 0.01), P["chrome"], bev=0.01)
    T.rbox("boot", (loc[0], loc[1], loc[2] + 0.03), (0.12, 0.12, 0.06), P["seat"], bev=0.04)
    pv = T.empty("pivot", (loc[0], loc[1], loc[2] + 0.02))
    T.tube("stick", (0, 0, 0), (0, 0, 0.22), 0.012, P["chrome"], pv)
    knob = T.sphere("knob", (0, 0, 0.25), (0.045, 0.045, 0.04), G.M("knobm", (0.03, 0.03, 0.035), 0.25, coat=1.0), pv, seg=24)
    gm = G.M("gearnum", (1, 1, 1), 0.4, emit=1.2)
    for txt, dx, dy in (("1", -0.024, 0.017), ("3", 0, 0.017), ("5", 0.024, 0.017), ("2", -0.024, -0.017), ("4", 0, -0.017), ("R", 0.024, -0.017)):
        G.text3d(txt, (dx, dy, 0.292), 0.02, gm, pv, rot=(0, 0, 0), extrude=0.001, font=FONT_M)
    return pv


def B2S07(P, N):
    cabin_basic(P)
    pv = shifter(P)
    hand = T.sphere("hand", (0, 0, 0.3), (0.06, 0.06, 0.055), P["black"], pv, seg=16)
    T.tube("forearm", (0.0, -0.04, 0.32), (0.25, -0.5, 0.45), 0.024, P["black"], pv)
    f2 = F('B2S07', 34.95)
    pv.rotation_euler = (math.radians(-14), math.radians(-12), 0); pv.keyframe_insert("rotation_euler", frame=1)   # gear 1
    pv.keyframe_insert("rotation_euler", frame=f2 - 3)
    pv.rotation_euler = (0, math.radians(-12), 0); pv.keyframe_insert("rotation_euler", frame=f2)
    pv.rotation_euler = (math.radians(14), math.radians(-12), 0); pv.keyframe_insert("rotation_euler", frame=f2 + 3)  # gear 2
    spot((0.5, -0.7, 1.6), (0, -0.05, 0.95), 120, 30, (1, 0.9, 0.75))
    cam = G.camera((0.35, -0.55, 1.15), (0, -0.05, 0.98), 35, 2.0)
    G.cam_keys(cam, [(1, (0.6, -0.85, 1.2), (0, -0.05, 0.98), 30), (N, (0.4, -0.75, 1.25), (0, -0.05, 1.0), 34)])


def B2S08(P, N):
    T.rbox("floor", (0, 0, 0), (2, 2, 0.04), G.M("carpet", (0.05, 0.05, 0.055), 0.9), bev=0)
    T.rbox("firewall", (0, 0.55, 0.35), (1.4, 0.05, 0.9), P["dash"], bev=0, rot=(math.radians(-25), 0, 0))
    T.rbox("dashunder", (0, 0.35, 0.82), (1.4, 0.5, 0.12), P["dash"], bev=0.04)
    pads = []
    for i, x in enumerate((-0.2, 0.0, 0.2)):   # klac, brek, minyak
        pv = T.empty("ped", (x, 0.35, 0.72))
        T.tube("parm", (0, 0, 0), (0, -0.08, -0.42), 0.012, P["steel"], pv)
        T.rbox("pad", (0, -0.1, -0.46), (0.09 if i < 2 else 0.06, 0.02, 0.1 if i < 2 else 0.18), P["steel"], pv, bev=0.01)
        pads.append(pv)
    shoe = T.empty("shoe", (-0.2, -0.05, 0.2))
    T.rbox("shoe", (0, -0.12, 0), (0.11, 0.28, 0.1), P["shoe"], shoe, bev=0.04, rot=(math.radians(-35), 0, 0))
    T.tube("leg", (0, -0.25, 0.08), (0, -0.7, 0.55), 0.03, P["black"], shoe)
    fp = [F('B2S08', t) for t in (36.2, 36.9, 37.5)]
    for f in fp:
        for o, d0, d1 in ((pads[0], 0, math.radians(18)),):
            o.rotation_euler = (d0, 0, 0); o.keyframe_insert("rotation_euler", frame=max(1, f - 4))
            o.rotation_euler = (d1, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
            o.rotation_euler = (d0, 0, 0); o.keyframe_insert("rotation_euler", frame=f + 5)
        shoe.location = (-0.2, -0.05, 0.2); shoe.keyframe_insert("location", frame=max(1, f - 4))
        shoe.location = (-0.2, 0.06, 0.17); shoe.keyframe_insert("location", frame=f)
        shoe.location = (-0.2, -0.05, 0.2); shoe.keyframe_insert("location", frame=f + 5)
    # papan 'AUTO' dipangkah
    sg = T.empty("autosign", (0.02, 0.12, 0.66), rot=(0, 0, 0))
    T.rbox("autobg", (0, 0.01, 0), (0.36, 0.01, 0.14), G.M("autobgm", (0.97, 0.96, 0.92), 0.6), sg, bev=0.01)
    G.text3d("AUTO", (0, -0.005, -0.035), 0.09, G.M("autoink", (0.05, 0.05, 0.06), 0.5), sg, font=FONT_E, extrude=0.002)
    xm = G.M("xred", (0.95, 0.05, 0.05), 0.4, emit=2.5)
    for r in (35, -35): T.rbox("x", (0, -0.015, 0), (0.42, 0.006, 0.03), xm, sg, bev=0.004, rot=(0, math.radians(r), 0))
    fa = F('B2S08', 37.03)
    sg.scale = (0.01,) * 3; sg.keyframe_insert("scale", frame=1); sg.keyframe_insert("scale", frame=fa - 2)
    sg.scale = (1.2,) * 3; sg.keyframe_insert("scale", frame=fa + 2); sg.scale = (1,) * 3; sg.keyframe_insert("scale", frame=fa + 5)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    spot((0.3, -0.9, 1.1), (0, 0.2, 0.35), 160, 40, (1, 0.9, 0.75)); spot((-0.6, -0.5, 0.9), (0, 0.3, 0.3), 60, 40, (0.5, 0.7, 1.0))
    cam = G.camera((0.05, -0.85, 0.55), (0, 0.25, 0.32), 24, 2.4)
    G.cam_keys(cam, [(1, (0.15, -0.9, 0.6), (-0.03, 0.25, 0.34), 22), (N, (0.0, -0.7, 0.5), (0.03, 0.25, 0.36), 26)])


def B2S09(P, N):
    cabin_basic(P)
    pv = shifter(P)
    pv.rotation_euler = (math.radians(-14), math.radians(-12), 0)
    spot((0.0, -0.3, 1.8), (0, -0.05, 1.1), 150, 25, (1, 0.9, 0.8))
    knob = (-0.05, 0.01, 1.13)
    cam = G.camera((0, -0.1, 1.6), knob, 40, 5.0)
    keys = []
    for i, f in enumerate(range(1, N + 1, max(1, N // 6))):
        a = math.radians(-90 + 70 * i / 6); r = 0.12 - 0.04 * i / 6
        keys.append((f, (knob[0] + r * math.cos(a), knob[1] + r * math.sin(a), 1.62 - 0.12 * i / 6), knob, 45 + 8 * i / 6))
    G.cam_keys(cam, keys)


def gift_box(P, size=(5.8, 3.4, 2.0)):
    sx, sy, sz = size
    paper = G.M("giftpaper", (0.95, 0.95, 0.93), 0.5); rib = G.M("ribbon", (0.8, 0.02, 0.04), 0.3, coat=0.6)
    walls = []
    for (hx, hy, rz, w) in ((0, -sy / 2, 0, sx), (0, sy / 2, math.pi, sx), (-sx / 2, 0, -math.pi / 2, sy), (sx / 2, 0, math.pi / 2, sy)):
        h = T.empty("hinge", (hx, hy, 0), rot=(0, 0, rz))
        T.rbox("wall", (0, 0, sz / 2), (w, 0.06, sz), paper, h, bev=0.02)
        T.rbox("ribv", (0, -0.04, sz / 2), (0.3, 0.02, sz), rib, h, bev=0.01)
        walls.append(h)
    lid = T.empty("lid", (0, 0, sz))
    T.rbox("lidtop", (0, 0, 0.06), (sx + 0.15, sy + 0.15, 0.14), paper, lid, bev=0.03)
    T.rbox("ribx", (0, 0, 0.14), (sx + 0.2, 0.3, 0.04), rib, lid, bev=0.01); T.rbox("riby", (0, 0, 0.14), (0.3, sy + 0.2, 0.04), rib, lid, bev=0.01)
    for r in (30, -30, 150, -150):
        T.sphere("bow", (0.28 * math.cos(math.radians(r)), 0.28 * math.sin(math.radians(r)), 0.3), (0.3, 0.1, 0.18), rib, lid, rot=(0, 0, math.radians(r)), seg=16)
    return walls, lid


def B2S10(P, N):
    showroom(P, banner=False)
    G.gr86(P, (0, 0, 0), 0, 'red', 'steel')
    walls, lid = gift_box(P)
    fo = F('B2S10', 40.0)
    lid.keyframe_insert("location", frame=fo - 1); lid.keyframe_insert("rotation_euler", frame=fo - 1)
    lid.location = (1.5, 3.5, 9.0); lid.rotation_euler = (math.radians(50), math.radians(30), math.radians(60)); lid.keyframe_insert("location", frame=fo + 12); lid.keyframe_insert("rotation_euler", frame=fo + 12)
    for i, h in enumerate(walls):
        h.keyframe_insert("rotation_euler", frame=fo + 1 + i)
        r = list(h.rotation_euler); r[0] = math.radians(-90); h.rotation_euler = r; h.keyframe_insert("rotation_euler", frame=fo + 9 + i)
        r[0] = math.radians(-84); h.rotation_euler = r; h.keyframe_insert("rotation_euler", frame=fo + 12 + i)
        r[0] = math.radians(-90); h.rotation_euler = r; h.keyframe_insert("rotation_euler", frame=fo + 15 + i)
    conf = [G.M(f"cf{i}", c, 0.4, emit=1.0) for i, c in enumerate(((1, 0.2, 0.2), (1, 0.85, 0.1), (0.2, 0.6, 1), (1, 1, 1)))]
    import random; rnd = random.Random(4)
    for k in range(40):
        p = T.rbox("conf", (rnd.uniform(-2.5, 2.5), rnd.uniform(-1.5, 1.5), 1.5), (0.08, 0.04, 0.005), conf[k % 4], bev=0)
        p.scale = (0.001,) * 3; p.keyframe_insert("scale", frame=fo); p.scale = (1,) * 3; p.keyframe_insert("scale", frame=fo + 1)
        p.keyframe_insert("location", frame=fo)
        p.location = (p.location.x * 1.8, p.location.y * 1.8, rnd.uniform(3, 6)); p.keyframe_insert("location", frame=fo + 10)
        p.location.z = 0.02; p.keyframe_insert("location", frame=N)
        p.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), 0); p.keyframe_insert("rotation_euler", frame=fo)
        p.rotation_euler = (rnd.uniform(6, 20), rnd.uniform(6, 20), 3); p.keyframe_insert("rotation_euler", frame=N)
    key_lights(900, 2200, (0, 0, 1)); spot((0, -2, 9), (0, 0, 0.5), 3000, 40)
    cam = G.camera((5.5, -7.5, 3.5), (0, 0, 1.0), 26, 5)
    G.cam_keys(cam, [(1, (4.0, -8.5, 2.6), (0, 0, 1.2), 26), (N, (6.5, -6.5, 3.4), (0, 0, 0.8), 24)])


def B2S11(P, N):
    showroom(P, banner=False); turntable(P)
    G.gr86(P, (0.8, 1.6, 0.08), math.radians(-20), 'red', 'steel')
    a = G.abang(P, (-0.6, -2.2, 0), face_to((-0.6, -2.2), (-0.6, -5.5))); G.set_face(a, 1, 'smug')
    G.pose(a, 1, shL=(0, 14, 0), shR=(0, -14, 0))
    fs = F('B2S11', 42.49)
    G.pose(a, fs, shL=(0, 100, 0), shR=(0, -100, 0)); G.pose(a, fs + 4, shL=(0, 115, 0), shR=(0, -115, 0))
    a['head'].rotation_euler = (0, 0, 0); a['head'].keyframe_insert("rotation_euler", frame=fs)
    a['head'].rotation_euler = (0, math.radians(14), 0); a['head'].keyframe_insert("rotation_euler", frame=fs + 5)
    # bahagian terapung berpusing
    items = []
    W = floating_wheel(P, (0, 0, 0), "work"); items.append(W)
    wg = T.empty("fwing", (0, 0, 0))
    T.rbox("fblade", (0, 0, 0), (0.36, 1.4, 0.035), G.carbon(), wg, bev=0.015)
    for sy in (-1, 1): T.rbox("fend", (0, sy * 0.7, -0.03), (0.44, 0.012, 0.2), G.carbon(), wg, bev=0.01)
    items.append(wg)
    sp = T.empty("spanner", (0, 0, 0))
    T.rbox("sp_h", (0, 0, 0), (0.06, 0.02, 0.45), P["chrome"], sp, bev=0.01); T.torus("sp_r", (0, 0, 0.26), 0.06, 0.018, P["chrome"], sp, rot=(math.pi / 2, 0, 0))
    items.append(sp)
    seat = T.empty("fseat", (0, 0, 0))
    T.rbox("fs_b", (0, 0, 0.25), (0.45, 0.12, 0.6), G.M("bridef", (0.75, 0.05, 0.06), 0.8), seat, bev=0.06)
    T.rbox("fs_c", (0, -0.2, 0), (0.45, 0.4, 0.12), G.M("bridef", (0.75, 0.05, 0.06), 0.8), seat, bev=0.05)
    items.append(seat)
    c = (-0.6, -2.2, 1.35)
    for i, it in enumerate(items):
        for f in range(1, N + 1, 3):
            a_ = i * math.pi / 2 + (f / N) * math.pi * 0.9
            it.location = (c[0] + 1.25 * math.cos(a_), c[1] + 0.6 * math.sin(a_), c[2] + 0.25 * math.sin(a_ * 2 + i))
            it.rotation_euler = (0.4 * math.sin(f / 7 + i), f / 10 + i, 0.3 * i); it.keyframe_insert("location", frame=f); it.keyframe_insert("rotation_euler", frame=f)
        it.scale = (0.75,) * 3
    key_lights(600, 1800, (-0.6, -2.2, 1.4)); spot((-1.2, -5.5, 3.5), (-0.6, -2.2, 1.4), 900, 30)
    cam = G.camera((-0.6, -6.3, 1.6), (-0.6, -2.2, 1.45), 32, 2.6)
    G.cam_keys(cam, [(1, (-0.2, -6.6, 1.5), (-0.6, -2.2, 1.45), 30), (N, (-0.8, -5.6, 1.6), (-0.6, -2.2, 1.5), 36)])


def B2S12(P, N):
    showroom(P, dark=True, banner=False)
    w = bpy.context.scene.world; w.node_tree.nodes["Background"].inputs[1].default_value = 0.05
    for o in bpy.data.objects:
        if o.name.startswith(("strip", "win")): o.hide_render = True
    car = G.gr86(P, (0, 0, 0), math.radians(-28), 'red', 'work', wing=True, low=0.06)
    fl = F('B2S12', 45.2)
    spots = [spot((0, -2.5, 8), (0, 0, 0.4), 3200, 34, blend=0.25), spot((-4, -3, 4), (0, 0, 0.8), 1200, 30, (0.5, 0.7, 1.0)),
             spot((4, 3, 5), (0, 0, 0.8), 1500, 30, (1, 0.6, 0.4))]
    for s in spots:
        e = s.data.energy
        s.data.energy = e * 0.08; s.data.keyframe_insert("energy", frame=1); s.data.keyframe_insert("energy", frame=fl - 1)
        s.data.energy = e * 1.6; s.data.keyframe_insert("energy", frame=fl + 1); s.data.energy = e; s.data.keyframe_insert("energy", frame=fl + 8)
    rimg = G.M("revealring", (1, 0.25, 0.15), 0.3, emit=0.0)
    ring = T.torus("floorring", (0, 0, 0.01), 3.4, 0.03, rimg)
    n = rimg.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    n.default_value = 0; n.keyframe_insert("default_value", frame=fl - 1); n.default_value = 8; n.keyframe_insert("default_value", frame=fl + 2)
    cam = G.camera((-3.0, -5.0, 0.5), (0, 0, 0.6), 24, 3.2)
    G.cam_keys(cam, [(1, (-1.5, -6.2, 0.45), (0, 0, 0.7), 26), (fl, (-3.2, -5.0, 0.45), (0, 0, 0.6), 24), (N, (-4.4, -1.9, 0.55), (-0.4, 0, 0.6), 26)])


def build(sid):
    global _P
    T.reset(); G.OUTLINED.clear()
    P = G.palette(); _P = P; N = nframes(sid)
    globals()[sid](P, N)
    return N


def main(mod):
    argv = sys.argv[1:]
    out, w, h, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    still = None
    if '--still' in argv:
        i = argv.index('--still'); still = [float(x) for x in argv[i + 1].split(',')]; argv = argv[:i]
    ids = [s for s, _, _ in mod.SHOTS] if argv[4] == 'all' else argv[4:]
    for sid in ids:
        N = mod.build(sid)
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


if __name__ == '__main__':
    main(sys.modules[__name__])
