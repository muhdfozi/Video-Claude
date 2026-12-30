"""GR86 Bahagian 4 (74.10–92.87 s) — sisipan 3D + overlay lutsinar untuk versi HIBRID.
Steering boleh cabut, bawa balik rumah, pencuri pening, strut bar + camber plate.
  bl/bin/python shots4.py <out_dir> <w> <h> <spp> <syot...|all> [--still frac,...]
  bl/bin/python shots4.py <out_dir> <w> <h> <spp> B4O_...        (PNG RGBA lutsinar)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T
from shots import showroom, key_lights, spot, face_to, FONT_E, FONT_M
import shots2 as B2
from shots2 import xray_env, xray_car, xray_mat, sign_text, spin
from shots3 import interior, sparkle, pop, _overlay_env

FPS = G.FPS
TITLE = 'GR86 · BAHAGIAN 4 · SISIPAN 3D'
SHOTS = [('B4S02', 75.45, 76.15), ('B4S04', 77.20, 78.35), ('B4S05', 78.35, 80.60), ('B4S10', 87.50, 90.80), ('B4S11', 90.80, 92.87)]
OVERLAYS = {'B4O_Q': 48, 'B4O_POINT': 44}
NOTES = {}


def nframes(sid):
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def F(sid, t):
    for s, a, b in SHOTS:
        if s == sid: return max(1, round((t - a) * FPS) + 1)


def green_hub(P, loc=(0.45, -0.21, 0.94)):
    """Hab quick-release hijau (macam kereta sebenar)."""
    g = G.M("qrgreen", (0.05, 0.55, 0.15), 0.25, metal=0.9)
    E = T.empty("qr", loc, rot=(math.radians(-20), 0, 0))
    T.cyl("qr1", (0, 0, 0), 0.06, 0.08, g, E, rot=(math.pi / 2, 0, 0))
    T.cyl("qr2", (0, -0.05, 0), 0.075, 0.025, g, E, rot=(math.pi / 2, 0, 0))
    T.cyl("qr3", (0, -0.075, 0), 0.03, 0.03, P["chrome"], E, rot=(math.pi / 2, 0, 0))
    return E


def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


# ------------------------------------------------------------------ "cabut."
def B4S02(P, N):
    drv, pas, pbk, st = interior(P)
    for ch in [drv] + list(drv.children_recursive): ch.hide_render = True
    green_hub(P)
    # dua tangan hitam memegang rim
    for sx in (-1, 1):
        T.sphere("hand", (sx * 0.19, -0.02, 0.0), (0.05, 0.05, 0.055), P["black"], st, seg=14)
        T.tube("forearm", (sx * 0.19, -0.02, 0.0), (sx * 0.32, -0.45, -0.25), 0.024, P["black"], st)
    p0 = tuple(st.location); r0 = tuple(st.rotation_euler); fp = 5
    key(st, 1, location=p0, rotation_euler=r0); key(st, fp - 1, location=(p0[0], p0[1] + 0.03, p0[2]))
    key(st, fp + 3, location=(p0[0] + 0.05, p0[1] - 0.55, p0[2] + 0.18), rotation_euler=(r0[0] + math.radians(25), math.radians(-12), 0))
    key(st, N, location=(p0[0] + 0.07, p0[1] - 0.62, p0[2] + 0.2), rotation_euler=(r0[0] + math.radians(30), math.radians(-16), 0))
    for k in range(4): sparkle((0.45 + 0.13 * math.cos(k * 1.6), -0.3, 0.95 + 0.13 * math.sin(k * 1.6)), fp + k)
    spot((0.0, -1.4, 1.8), (0.45, -0.3, 0.95), 160, 40, (1, 0.92, 0.82)); spot((1.4, -0.6, 1.4), (0.45, -0.3, 0.95), 70, 40, (0.5, 0.7, 1.0))
    cam = G.camera((0.2, -1.45, 1.12), (0.45, -0.3, 0.98), 32, 2.4)
    G.cam_keys(cam, [(1, (0.22, -1.35, 1.1), (0.45, -0.25, 0.96), 34), (N, (0.18, -1.55, 1.14), (0.47, -0.4, 1.0), 30)])


# ------------------------------------------------------------------ "Bawa balik rumah."
def house(P, loc):
    E = T.empty("house", loc)
    wallm = G.M("housewall", (0.95, 0.9, 0.78), 0.8); roofm = G.M("roof", (0.75, 0.12, 0.08), 0.6)
    T.rbox("hwall", (0, 0, 0.9), (2.2, 2.0, 1.8), wallm, E, bev=0.04)
    for s in (-1, 1):
        T.rbox("roof", (0, s * 0.55, 2.15), (2.5, 1.45, 0.12), roofm, E, bev=0.03, rot=(math.radians(-s * 38), 0, 0))
    T.rbox("door", (-1.105, 0, 0.6), (0.04, 0.6, 1.2), G.M("doorm", (0.45, 0.25, 0.12), 0.6), E, bev=0.02)
    T.sphere("knob", (-1.14, 0.18, 0.6), (0.03, 0.03, 0.03), P["chrome"], E, seg=10)
    T.rbox("win", (0, -1.005, 1.1), (0.7, 0.03, 0.55), G.M("hwin", (1.0, 0.85, 0.5), 0.3, emit=2.0), E, bev=0.01)
    return E


def B4S04(P, N):
    G.sky(1.0); G.sun(3.5, (55, 0, -60))
    T.rbox("grass", (0, 0, -0.05), (60, 60, 0.1), P["grass"], bev=0)
    T.rbox("path", (0, 0, 0.0), (30, 1.2, 0.04), P["walk"], bev=0.01)
    house(P, (2.6, 0.2, 0))
    for x, y, s in ((-3.5, 3.5, 1.0), (5.5, 3.2, 1.2), (-6, -4.5, 0.9)): G.tree(P, (x, y, 0), s)
    a = G.abang(P, (-1.6, 0, 0.02), math.radians(90)); G.set_face(a, 1, 'happy')
    st = T.empty("carry", (0, 0, 0)); st.parent = a['body']; st.location = (-0.33, 0.02, 0.55); st.rotation_euler = (0, 0, math.pi / 2)
    from shots3 import steering
    sw = steering(P, (0, 0, 0)); sw.parent = st; sw.location = (0, 0, 0); sw.rotation_euler = (0, 0, 0); sw.scale = (1.5,) * 3
    J = a['J']
    for f in range(1, N + 1, 2):
        ph = (f - 1) / FPS * 2 * math.pi * 1.8
        key(J['hipL'], f, rotation_euler=(math.sin(ph) * 0.55, 0, 0)); key(J['hipR'], f, rotation_euler=(-math.sin(ph) * 0.55, 0, 0))
        key(J['shL'], f, rotation_euler=(-math.sin(ph) * 0.45, math.radians(14), 0))
        key(J['shR'], f, rotation_euler=(math.radians(-8), math.radians(-28), 0))
        key(a['body'], f, location=(0, 0, abs(math.sin(ph)) * 0.05))
        key(a['root'], f, location=(-1.6 + 1.9 * (f - 1) / (N - 1), 0, 0.02))
    cam = G.camera((-0.4, -4.4, 1.0), (0.2, 0, 0.9), 30, 5)
    G.cam_keys(cam, [(1, (-0.9, -4.3, 0.95), (-0.5, 0, 0.95), 30), (N, (0.4, -4.4, 1.05), (0.9, 0, 1.0), 30)])


# ------------------------------------------------------------------ "pencuri pun pening kepala"
def thief(P, loc, rotz):
    shirt = G.M("thiefshirt", (0.12, 0.12, 0.14), 0.8)
    a = G.abang(P, loc, rotz, shirt=shirt, cap=False, name="thief")
    wm = G.M("stripe", (0.95, 0.95, 0.95), 0.8)
    for dz in (-0.1, 0.0, 0.1):
        k = math.sqrt(max(0.0, 1 - (dz / 0.27) ** 2))
        tr = T.torus("stripe", (0, 0, 0.95 + dz), 1.0, 0.012, wm, a['body'])
        tr.scale = (0.202 * k, 0.152 * k, 1.0)
    bm = G.M("beanie", (0.05, 0.05, 0.06), 0.9)
    T.sphere("beanie", (0, 0.0, 0.43), (0.315, 0.3, 0.22), bm, a['head'], seg=28)
    T.torus("beanieroll", (0, 0, 0.42), 1.0, 0.05, bm, a['head']).scale = (0.31, 0.295, 1.0)
    return a


def B4S05(P, N):
    drv, pas, pbk, st = interior(P)
    for ch in [st] + list(st.children_recursive): ch.hide_render = True
    green_hub(P)
    a = thief(P, (0.45, -0.88, -0.3), math.pi); G.set_face(a, 1, 'wide')
    fd = F('B4S05', 79.84)
    G.pose(a, 1, hipL=(-85, 0, 0), hipR=(-85, 0, 0))
    for f in range(1, fd, 4):   # tangan meraba-raba cari steering
        w = math.sin(f * 0.7) * 18
        G.pose(a, f, shL=(-80 + w, 10, 0), shR=(-80 - w, -10, 0))
    G.set_face(a, fd, 'squint')
    G.pose(a, fd, shL=(-160, 30, 0), shR=(-160, -30, 0))
    for f in range(fd, N + 1, 3):
        key(a['head'], f, rotation_euler=(0, math.radians(10 * math.sin(f * 0.5)), math.radians(8 * math.cos(f * 0.5))))
    orb = T.empty("orbit", (0.45, -0.88, 1.62))
    ym = G.M("qmark", (1.0, 0.82, 0.1), 0.4, emit=3.0)
    for k in range(3):
        ang = k * 2 * math.pi / 3
        q = G.text3d("?", (0.33 * math.cos(ang), 0.33 * math.sin(ang), 0), 0.2, ym, orb, rot=(math.pi / 2, 0, -ang + math.pi / 2), font=FONT_M, extrude=0.02)
    orb.scale = (0.001,) * 3; orb.keyframe_insert("scale", frame=fd - 1)
    orb.scale = (1.15,) * 3; orb.keyframe_insert("scale", frame=fd + 3); orb.scale = (1,) * 3; orb.keyframe_insert("scale", frame=fd + 6)
    for f in range(1, N + 1, 2): key(orb, f, rotation_euler=(0, 0, f * 0.22))
    spot((-0.3, 0.2, 2.0), (0.45, -0.8, 1.1), 200, 45, (1, 0.92, 0.82)); spot((1.2, -1.8, 1.6), (0.45, -0.8, 1.2), 90, 40, (0.5, 0.7, 1.0))
    cam = G.camera((-0.45, 0.25, 1.35), (0.42, -0.7, 1.12), 24, 3)
    G.cam_keys(cam, [(1, (-0.5, 0.25, 1.3), (0.42, -0.6, 1.0), 24), (fd, (-0.4, 0.22, 1.38), (0.45, -0.8, 1.2), 26), (N, (-0.3, 0.2, 1.42), (0.45, -0.85, 1.3), 28)])


# ------------------------------------------------------------------ "bukannya pasang saja-saja untuk bergambar"
def strut_prop(P, loc):
    E = T.empty("strutprop", loc)
    blue = G.M("strutblue", (0.05, 0.2, 0.85), 0.3, metal=0.8); purp = G.M("camberp", (0.5, 0.1, 0.7), 0.3, metal=0.8)
    for sx in (-1, 1):
        T.cyl("tower", (sx * 0.5, 0, 0.06), 0.16, 0.12, blue, E, verts=6)
        T.cyl("plate", (sx * 0.5, 0, 0.13), 0.1, 0.03, purp, E, verts=24)
        T.cyl("nut", (sx * 0.5, 0, 0.18), 0.025, 0.08, P["chrome"], E, verts=6)
    T.tube("bar", (-0.45, 0, 0.16), (0.45, 0, 0.16), 0.03, P["chrome"], E)
    G.text3d("STRUT BAR", (0, -0.04, 0.24), 0.07, G.M("sbink", (1, 1, 1), 0.4, emit=1.0), E, font=FONT_E, extrude=0.005)
    return E


def B4S10(P, N):
    """Pentas AUTO SHOW: strut bar atas pentas berpusing, orang ramai angkat telefon, kilat bertalu — kemudian pangkah merah."""
    showroom(P, banner=False)
    bn = T.empty("asbanner", (0, 4.0, 3.3))
    T.rbox("asboard", (0, 0, 0), (5.2, 0.12, 1.2), G.M("asboardm", (0.06, 0.06, 0.08), 0.5), bn, bev=0.04)
    G.text3d("AUTO SHOW", (0, -0.08, -0.25), 0.62, G.M("asink", (1.0, 0.82, 0.15), 0.4, emit=2.0), bn, font=FONT_E, extrude=0.03)
    ped = T.empty("pedrot", (0, 1.2, 0))
    T.cyl("pedestal", (0, 0, 0.35), 1.0, 0.7, G.M("ped", (0.92, 0.92, 0.94), 0.3), ped, verts=48)
    T.torus("pedglow", (0, 0, 0.7), 1.0, 0.02, G.M("pedglowm", (1, 0.2, 0.15), 0.3, emit=5.0), ped)
    sp_ = strut_prop(P, (0, 0, 0.7)); sp_.parent = ped; sp_.location = (0, 0, 0.7); sp_.scale = (1.5,) * 3
    spin(ped, 1, N, axis=2, turns=0.25)
    rope = G.M("rope", (0.7, 0.03, 0.05), 0.6)
    posts = [(-1.6, 0.0), (-0.55, -0.25), (0.55, -0.25), (1.6, 0.0)]
    for x, y in posts:
        T.cyl("post", (x, y, 0.45), 0.035, 0.9, P["chrome"], verts=12); T.sphere("pball", (x, y, 0.92), (0.06, 0.06, 0.06), P["chrome"], seg=12)
    for (x0, y0), (x1, y1) in zip(posts, posts[1:]): T.tube("ropeseg", (x0, y0, 0.82), (x1, y1, 0.82), 0.025, rope)
    # orang ramai (membelakangi kamera) angkat telefon
    scr = G.M("phonescr", (0.8, 0.9, 1.0), 0.3, emit=2.0)
    flashes = []
    for i, (x, y) in enumerate(((-1.05, -1.2), (1.1, -1.35), (-1.9, -0.5))):
        c = G.abang(P, (x, y, 0), face_to((x, y), (0, 1.2)), name=f"crowd{i}", shirt=G.M(f"cshirt{i}", [(0.1, 0.3, 0.7), (0.15, 0.15, 0.17), (0.7, 0.55, 0.1)][i], 0.8))
        G.pose(c, 1, shR=(-30, 130, 0), shL=(0, 14, 0))
        ph = T.rbox("phone", (0, -0.02, -0.5), (0.09, 0.015, 0.17), P["black"], c['J']['shR'], bev=0.01)
        T.rbox("scr", (0, -0.01, -0.5), (0.075, 0.01, 0.15), scr, c['J']['shR'], bev=0.005)
        fl = bpy.data.lights.new(f"fl{i}", 'POINT'); fl.shadow_soft_size = 0.1; flo = bpy.data.objects.new(f"fl{i}", fl)
        bpy.context.scene.collection.objects.link(flo); flo.location = (x, y + 0.25, 1.85); flashes.append(fl)
    fx = F('B4S10', 90.3)
    times = [88.2, 88.6, 88.95, 89.3, 89.7, 90.11]
    for fl in flashes: fl.energy = 0; fl.keyframe_insert("energy", frame=1)
    for j, t in enumerate(times):
        fl = flashes[j % 3]; f = F('B4S10', t)
        fl.energy = 0; fl.keyframe_insert("energy", frame=f - 1); fl.energy = 900; fl.keyframe_insert("energy", frame=f); fl.energy = 0; fl.keyframe_insert("energy", frame=f + 2)
    X = T.empty("bigx", (0, -1.9, 1.3))
    red = G.M("xred2", (0.85, 0.02, 0.02), 0.5, emit=0.25)
    for r in (45, -45): T.rbox("xbar", (0, 0, 0), (1.6, 0.06, 0.22), red, X, bev=0.03, rot=(0, math.radians(r), 0))
    pop(X, fx, 1.0)
    key_lights(600, 1600, (0, 1.2, 1.0)); spot((0, -1, 4.5), (0, 1.2, 0.9), 1300, 30); spot((2.5, 0, 3), (0, 1.2, 1.0), 600, 30, (1, 0.6, 0.4))
    cam = G.camera((0, -3.4, 2.3), (0, 1.2, 1.0), 30, 3)
    G.cam_keys(cam, [(1, (0.2, -3.9, 2.35), (0, 1.2, 0.95), 27), (fx, (0, -3.3, 2.25), (0, 1.2, 1.0), 31), (N, (0, -3.2, 2.25), (0, 1.2, 1.0), 32)])


def B4S11(P, N):
    """X-ray: GR86 membelok — strut bar ikat dua menara, badan tak melentur. Pada "fungsi" bar menyala hijau."""
    xray_env()
    car = G.gr86(P, (0, 0, 0), 0.0, 'red', 'work', wing=True, low=0.06)
    xray_car(car, xray_mat())
    fx = 272 * G.S; R = car['root']
    blue = G.M("towerglow", (0.2, 0.45, 1.0), 0.3, emit=4.0)
    for sy in (-1, 1):
        T.cyl("tower", (fx, sy * 0.52, 0.72), 0.11, 0.22, blue, R, verts=20)
        T.tube("strutleg", (fx, sy * 0.6, 0.62), (fx, sy * 0.72, 0.32), 0.035, blue, R)
    barm = xray_mat("barglow", (0.9, 0.9, 0.95), 4.0, 0.1)
    bar = T.tube("bar", (fx, -0.5, 0.82), (fx, 0.5, 0.82), 0.04, G.M("barm", (0.85, 0.85, 0.9), 0.3, emit=1.0), R)
    fg = F('B4S11', 91.23)
    em = bar.data.materials[0].node_tree.nodes.get("Emission") if bar.data.materials[0].use_nodes else None
    m = bar.data.materials[0]
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        ec = bsdf.inputs["Emission Color"]; es = bsdf.inputs["Emission Strength"]
        ec.default_value = (0.9, 0.9, 0.95, 1); ec.keyframe_insert("default_value", frame=fg - 1); es.default_value = 1.0; es.keyframe_insert("default_value", frame=fg - 1)
        ec.default_value = (0.1, 1.0, 0.3, 1); ec.keyframe_insert("default_value", frame=fg + 2); es.default_value = 12.0; es.keyframe_insert("default_value", frame=fg + 2)
    # badan condong sedikit (membelok) — menara kekal sebaris
    for f in range(1, N + 1, 2):
        R.rotation_euler = (math.radians(5 * math.sin(f / 6)), 0, 0); R.keyframe_insert("rotation_euler", frame=f)
    # anak panah daya
    redm = G.M("forcearrow", (1.0, 0.15, 0.1), 0.3, emit=5.0)
    for sy in (-1, 1):
        A = T.empty("arrow", (fx, sy * 1.0, 0.75), rot=(math.radians(-90 * sy), 0, 0))
        T.cyl("shaft", (0, 0, 0.18), 0.03, 0.36, redm, A, verts=12)
        bpy.ops.mesh.primitive_cone_add(radius1=0.08, depth=0.16, location=(0, 0, 0.0)); cn = bpy.context.object; cn.data.materials.append(redm); cn.parent = A
        cn.rotation_euler = (math.pi, 0, 0)
        for f in range(1, N + 1, 3):
            A.location = (fx, sy * (1.0 + 0.06 * math.sin(f / 2.5)), 0.75); A.keyframe_insert("location", frame=f)
    lab = sign_text("LEBIH STABIL", (fx + 0.3, 0, 1.4), 0.11, (0.3, 1.0, 0.45), 3.0, rot=(math.pi / 2, 0, math.pi / 2))
    pop(lab, fg + 4)
    cam = G.camera((fx + 3.6, 0, 1.6), (fx, 0, 0.75), 35, 4)
    G.cam_keys(cam, [(1, (fx + 3.8, -0.6, 1.8), (fx, 0, 0.75), 33), (N, (fx + 2.9, 0.3, 1.45), (fx, 0, 0.8), 37)])


# ------------------------------------------------------------------ overlay lutsinar
def B4O_Q(P, N):
    """Tiga '?' 3D melantun & berpusing — ditampal atas hab steering sebenar."""
    _overlay_env()
    ym = G.M("qmark", (1.0, 0.78, 0.08), 0.35, emit=1.2); ow = G.M("qback", (0.05, 0.05, 0.06), 0.5)
    for i, x in enumerate((-0.9, 0.0, 0.9)):
        E = T.empty("q", (x, 0, 0.55 + (0.35 if i == 1 else 0)))
        G.text3d("?", (0, 0, -0.35), 0.9, ym, E, font=FONT_M, extrude=0.08)
        G.text3d("?", (0.03, 0.06, -0.38), 0.9, ow, E, font=FONT_M, extrude=0.05)
        f0 = 1 + i * 4
        E.scale = (0.001,) * 3; E.keyframe_insert("scale", frame=f0); E.scale = (1.2,) * 3; E.keyframe_insert("scale", frame=f0 + 4)
        E.scale = (1,) * 3; E.keyframe_insert("scale", frame=f0 + 7)
        for f in range(1, N + 1, 2):
            key(E, f, rotation_euler=(0, math.radians(12 * math.sin(f / 5 + i)), math.radians(35 * math.sin(f / 7 + i * 2))))
            key(E, f, location=(x, 0, 0.55 + (0.35 if i == 1 else 0) + 0.08 * math.sin(f / 4 + i)))
    cam = G.camera((0, -6, 0.75), (0, 0, 0.75), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 5.0; cam.data.dof.use_dof = False


def B4O_POINT(P, N):
    """Abang kecil berdiri, tangan tunjuk ke bawah sisi (strut bar), muka gembira. Untuk ditampal atas footage enjin."""
    _overlay_env()
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); bpy.context.object.is_shadow_catcher = True
    a = G.abang(P, (0, 0, 0), face_to((0, 0), (0.9, -4.2)) + math.radians(15)); G.set_face(a, 1, 'happy')
    G.pose(a, 1, shL=(0, 14, 0), shR=(0, -14, 0))
    G.pose(a, 5, shL=(-15, -55, 0), shR=(0, -14, 0))
    for f in range(5, N + 1, 6):
        G.pose(a, f, shL=(-15, -55, 0)); G.pose(a, f + 3, shL=(-15, -40, 0))
    key(a['body'], 1, location=(0, 0, 0)); key(a['body'], 4, location=(0, 0, 0.12)); key(a['body'], 8, location=(0, 0, 0))
    cam = G.camera((0.9, -4.2, 0.5), (0, 0, 0.95), 50, 11)
    cam.data.dof.use_dof = False


def build(sid):
    T.reset(); G.OUTLINED.clear()
    P = G.palette(); B2._P = P; N = OVERLAYS.get(sid) or nframes(sid)
    globals()[sid](P, N)
    return N


if __name__ == '__main__':
    if sys.argv[5].startswith('B4O_') and '--still' not in sys.argv:
        out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        for sid in sys.argv[5:]:
            N = build(sid); os.makedirs(f"{out}/{sid}", exist_ok=True)
            G.render_setup(w, h, spp, f"{out}/{sid}/####", 1, N)
            sc = bpy.context.scene; sc.render.film_transparent = True
            sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
            bpy.ops.render.render(animation=True); print('DONE', sid, N, flush=True)
    else:
        B2.main(sys.modules[__name__])
