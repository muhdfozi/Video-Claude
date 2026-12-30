"""GR86 Bahagian 5 (92.87–105.95, tow hook kucing) & Bahagian 6 (105.95–129.9, spek/harga/CTA) — sisipan 3D + overlay HIBRID.
  bl/bin/python shots5.py <out_dir> <w> <h> <spp> <syot...|all> [--still frac,...]
  bl/bin/python shots5.py <out_dir> <w> <h> <spp> B5O_.../B6O_...    (PNG RGBA lutsinar)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T
from shots import showroom, key_lights, spot, face_to, turntable, FONT_E, FONT_M
import shots2 as B2
from shots2 import sign_text, floating_wheel, spin
from shots3 import steering, bucket_seat, sparkle, pop, _overlay_env
from shots4 import strut_prop, key

FPS = G.FPS
TITLE = 'GR86 · BAHAGIAN 5–6 · SISIPAN 3D'
SHOTS = [('B5S01', 92.87, 94.30), ('B5S02', 94.30, 96.25),
         ('B6S07', 117.95, 120.00), ('B6S08', 120.00, 122.50), ('B6S09', 122.50, 124.55)]
OVERLAYS = {'B5O_HEART': 40, 'B5O_CATFACE': 46, 'B6O_TAG': 103, 'B6O_BTN': 60}
NOTES = {}


def nframes(sid):
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def F(sid, t):
    for s, a, b in SHOTS:
        if s == sid: return max(1, round((t - a) * FPS) + 1)


# ------------------------------------------------------------------ "dalam banyak-banyak tu… yang mana paling saya suka"
def items_orbit(P, c=(0, 0, 1.25), r=1.05, N=60, turns=0.35):
    O = T.empty("orbit", c)
    things = []
    w = floating_wheel(P, (0, 0, 0), "work"); w.scale = (1.0,) * 3; things.append(w)
    s = steering(P, (0, 0, 0)); s.scale = (2.2,) * 3; things.append(s)
    b = bucket_seat(P, (0, 0, 0)); b.scale = (0.6,) * 3; things.append(b)
    sp = strut_prop(P, (0, 0, 0)); sp.scale = (1.0,) * 3; things.append(sp)
    for i, o in enumerate(things):
        a = i * 2 * math.pi / len(things)
        o.parent = O; o.location = (r * math.cos(a), r * math.sin(a), 0.15 * math.sin(i * 1.7) - (0.25 if o is b else 0))
        for f in range(1, N + 1, 3):
            o.rotation_euler = (0.25 * math.sin(f / 9 + i), 0, f * 0.05 + i); o.keyframe_insert("rotation_euler", frame=f)
    spin(O, 1, N, axis=2, turns=turns)
    return O


def B5S01(P, N):
    showroom(P, banner=False); turntable(P)
    a = G.abang(P, (0, 0, 0), face_to((0, 0), (0.3, -4))); G.set_face(a, 1, 'open')
    G.pose(a, 1, shL=(-20, -60, 0), shR=(-20, 60, 0))
    items_orbit(P, N=N)
    key_lights(800, 2000, (0, 0, 1.1)); spot((0.5, -3.5, 4), (0, 0, 1.1), 1100, 35)
    cam = G.camera((0.3, -4.2, 1.5), (0, 0, 1.1), 28, 4)
    G.cam_keys(cam, [(1, (0.8, -4.6, 1.7), (0, 0, 1.1), 26), (N, (0.2, -3.8, 1.45), (0, 0, 1.15), 29)])


def B5S02(P, N):
    showroom(P, banner=False); turntable(P)
    a = G.abang(P, (0, 0, 0), face_to((0, 0), (0.3, -4))); G.set_face(a, 1, 'smug')
    G.pose(a, 1, shL=(0, 14, 0))
    for f in range(1, N + 1, 4):   # jari goyang "korang tahu tak?"
        G.pose(a, f, shR=(-150, 20 if (f // 4) % 2 else -5, 0))
    fs = F('B5S02', 95.57)
    G.set_face(a, fs, 'happy')
    items_orbit(P, N=N, turns=0.25)
    q = sign_text("?", (0.55, -0.3, 2.05), 0.45, (1.0, 0.82, 0.1), 3.0, font=FONT_M); pop(q, 6)
    for f in range(8, N + 1, 3): key(q, f, rotation_euler=(math.pi / 2, 0, math.radians(15 * math.sin(f / 4))))
    key_lights(800, 2000, (0, 0, 1.4)); spot((0.5, -3.5, 4), (0, 0, 1.5), 1100, 30)
    cam = G.camera((0.15, -2.2, 1.6), (0, 0, 1.55), 40, 2.2)
    G.cam_keys(cam, [(1, (0.25, -2.6, 1.6), (0, 0, 1.5), 38), (N, (0.05, -1.9, 1.6), (0, 0, 1.6), 44)])


# ------------------------------------------------------------------ "RC kosong" → "pasang satu-satu"
def B6S07(P, N):
    showroom(P, banner=False); turntable(P)
    car = G.gr86(P, (0, 0, 0), math.radians(-30), 'red', 'steel')
    spin(car['root'], 1, N, axis=2, turns=0.08, base=(0, 0, math.radians(-30)))
    lab = sign_text("RC KOSONG", (0, 0.8, 2.6), 0.5, (1, 1, 1), 2.0); pop(lab, F('B6S07', 118.94))
    pb = T.rbox("panel", (0, 0.9, 2.75), (3.6, 0.05, 0.9), G.M("panelm", (0.7, 0.03, 0.04), 0.5), bev=0.05); pop(pb, F('B6S07', 118.94))
    key_lights(800, 2000, (0, 0, 0.6)); spot((0, -4, 5), (0, 0, 0.6), 1300, 35)
    cam = G.camera((3.0, -9.5, 2.2), (0, 0, 1.2), 30, 6)
    G.cam_keys(cam, [(1, (4.2, -10.0, 2.4), (0, 0, 1.2), 28), (N, (3.0, -9.5, 2.2), (0, 0, 1.5), 30)])


def B6S08(P, N):
    showroom(P, banner=False); turntable(P)
    rz = math.radians(-30) + math.radians(0.08 * 360)
    A = G.gr86(P, (0, 0, 0), rz, 'red', 'steel', name="plain")
    Bc = G.gr86(P, (0, 0, 0), rz, 'red', 'work', name="mod", wing=True, low=0.06)
    keep = set()
    for wobj in Bc['wheels']: keep |= {wobj} | set(wobj.children_recursive)
    keep |= {Bc['wing']} | set(Bc['wing'].children_recursive)
    for o in Bc['root'].children_recursive:
        if o not in keep: o.hide_render = True
    fw, fg, fl = F('B6S08', 120.28), F('B6S08', 120.76), F('B6S08', 121.44)
    for o in A['wheels'] + Bc['wheels']:
        objs = [o] + list(o.children_recursive)
        vis_from = fw if o in Bc['wheels'] else None
        for ob in objs:
            if vis_from: ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1); ob.hide_render = False; ob.keyframe_insert("hide_render", frame=fw)
            else: ob.hide_render = False; ob.keyframe_insert("hide_render", frame=1); ob.hide_render = True; ob.keyframe_insert("hide_render", frame=fw)
    wg = Bc['wing']; z = wg.location.z
    wg.location.z = z + 3.0; wg.keyframe_insert("location", frame=1); wg.keyframe_insert("location", frame=fg - 4)
    wg.location.z = z; wg.keyframe_insert("location", frame=fg); wg.location.z = z + 0.06; wg.keyframe_insert("location", frame=fg + 3); wg.location.z = z; wg.keyframe_insert("location", frame=fg + 6)
    # badan turun (lowered) pada "macam"
    A['root'].location.z = 0; A['root'].keyframe_insert("location", frame=fl - 2); A['root'].location.z = -0.06; A['root'].keyframe_insert("location", frame=fl + 2)
    pb = T.rbox("panel", (0, 0.9, 2.55), (2.6, 0.05, 2.1), G.M("panelk", (0.03, 0.03, 0.04), 0.5), bev=0.06); pop(pb, F('B6S08', 120.2))
    for k, (t, lab) in enumerate(((120.28, "WORK"), (120.76, "GT WING"), (121.06, "BRIDE"), (121.44, "MOMO"), (121.80, "STRUT BAR"))):
        s = sign_text(lab, (0, 0.8, 3.25 - k * 0.36), 0.28, (1.0, 0.85, 0.2) if k % 2 else (1, 1, 1), 2.5)
        pop(s, F('B6S08', t), 1.0)
    for k in range(6): sparkle((math.cos(k) * 1.6, math.sin(k) * 0.9 - 0.4, 0.6 + 0.2 * k), fw + k * 3)
    key_lights(800, 2000, (0, 0, 0.6)); spot((0, -4, 5), (0, 0, 0.6), 1300, 35)
    cam = G.camera((3.0, -9.5, 2.2), (0, 0, 1.5), 30, 6)
    G.cam_keys(cam, [(1, (3.0, -9.5, 2.2), (0, 0, 1.5), 30), (N, (1.8, -9.0, 2.0), (0, 0, 1.5), 31)])


def B6S09(P, N):
    """Abang tekan kalkulator, resit panjang berjela keluar — muka terkejut."""
    showroom(P, banner=False)
    a = G.abang(P, (0, 0, 0), face_to((0, 0), (0.2, -4))); G.set_face(a, 1, 'flat'); G.set_face(a, F('B6S09', 123.44), 'wide')
    G.pose(a, 1, shL=(-70, -10, 0), shR=(-70, 10, 0))
    for f in range(1, F('B6S09', 123.4), 3): G.pose(a, f, shR=(-70 - (8 if (f // 3) % 2 else 0), 10, 0))
    calc = T.empty("calc", (0, -0.42, 0.98), rot=(math.radians(55), 0, 0))
    T.rbox("cbody", (0, 0, 0), (0.24, 0.32, 0.03), G.M("calcm", (0.12, 0.12, 0.14), 0.5), calc, bev=0.01)
    T.rbox("cscr", (0, 0.1, 0.017), (0.19, 0.07, 0.005), G.M("calcscr", (0.6, 0.85, 0.6), 0.4, emit=1.2), calc, bev=0.002)
    for i in range(4):
        for j in range(4): T.rbox("key", (-0.075 + j * 0.05, 0.03 - i * 0.045, 0.017), (0.035, 0.03, 0.01), P["steel"], calc, bev=0.004)
    G.text3d("RM ???", (0.0, 0.08, 0.021), 0.045, G.M("calcink", (0.05, 0.1, 0.05), 0.5), calc, rot=(0, 0, 0), font=FONT_M, extrude=0.001)
    # resit
    R = T.empty("receipt", (0, -0.5, 0.86))
    paper = G.M("rcpt", (0.97, 0.96, 0.92), 0.8)
    strip = T.rbox("rstrip", (0, 0, -0.5), (0.2, 0.005, 1.0), paper, R, bev=0.0)
    R.scale = (1, 1, 0.05); R.keyframe_insert("scale", frame=1)
    R.scale = (1, 1, 0.86); R.keyframe_insert("scale", frame=N - 6)
    ink = G.M("rink", (0.05, 0.05, 0.06), 0.6)
    items = ["RIM WORK", "NAT MERAH", "GT WING", "BRIDE", "MOMO", "QUICK REL.", "SKRIN", "STRUT BAR", "CAMBER", "TOW HOOK"]
    for i, it in enumerate(items):
        t = G.text3d(it, (-0.08, -0.006, -0.06 - i * 0.085), 0.03, ink, R, rot=(math.pi / 2, 0, 0), font=FONT_M, extrude=0.0005)
        t.location.x = -0.03
        G.text3d("RM ?", (0.07, -0.006, -0.06 - i * 0.085), 0.03, ink, R, rot=(math.pi / 2, 0, 0), font=FONT_M, extrude=0.0005)
    drop = T.sphere("sweat", (0.24, -0.2, 1.75), (0.04, 0.03, 0.06), G.M("sweatm", (0.5, 0.8, 1.0), 0.1, emit=0.5), seg=12)
    fsw = F('B6S09', 123.5)
    drop.scale = (0.001,) * 3; drop.keyframe_insert("scale", frame=fsw - 1); drop.scale = (0.04, 0.03, 0.06); drop.keyframe_insert("scale", frame=fsw + 2)
    drop.location.z = 1.75; drop.keyframe_insert("location", frame=fsw + 2); drop.location.z = 1.55; drop.keyframe_insert("location", frame=N)
    key_lights(800, 2000, (0, 0, 1.2)); spot((0.5, -3, 4), (0, -0.3, 1.0), 1100, 35)
    cam = G.camera((0.35, -2.6, 1.45), (0, -0.2, 1.0), 34, 2.8)
    G.cam_keys(cam, [(1, (0.4, -2.4, 1.5), (0, -0.3, 1.1), 36), (N, (0.25, -3.0, 1.2), (0, -0.3, 0.8), 32)])


# ------------------------------------------------------------------ overlay lutsinar
def B5O_HEART(P, N):
    _overlay_env()
    pink = G.M("heart", (1.0, 0.25, 0.45), 0.3, emit=0.8)
    for i, (x, z, s) in enumerate(((-0.8, 0.5, 0.8), (0.0, 1.0, 1.0), (0.8, 0.45, 0.7))):
        E = T.empty("h", (x, 0, z))
        for sx in (-1, 1): T.sphere("lobe", (sx * 0.17, 0, 0.1), (0.22, 0.12, 0.22), pink, E, seg=20)
        T.sphere("tip", (0, 0, -0.12), (0.2, 0.11, 0.25), pink, E, seg=20, rot=(0, math.radians(45), 0))
        f0 = 1 + i * 4
        E.scale = (0.001,) * 3; E.keyframe_insert("scale", frame=f0); E.scale = (s * 1.25,) * 3; E.keyframe_insert("scale", frame=f0 + 4); E.scale = (s,) * 3; E.keyframe_insert("scale", frame=f0 + 7)
        for f in range(f0, N + 1, 2):
            key(E, f, location=(x + 0.05 * math.sin(f / 3 + i), 0, z + 0.02 * (f - f0)), rotation_euler=(0, math.radians(10 * math.sin(f / 4 + i)), 0))
    cam = G.camera((0, -6, 0.9), (0, 0, 0.9), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 5.0; cam.data.dof.use_dof = False


def B5O_CATFACE(P, N):
    """Mata comel berkelip + pipi merah jambu + misai — ditampal atas muka kucing tow hook sebenar."""
    _overlay_env()
    white = G.M("eyew", (1, 1, 1), 0.3); blk = G.M("eyeb", (0.02, 0.02, 0.025), 0.2, coat=1.0)
    blush = G.M("blush", (1.0, 0.45, 0.6), 0.6, alpha=0.75)
    eyes = []
    for sx in (-1, 1):
        E = T.empty("eye", (sx * 0.42, 0, 0.15))
        T.sphere("ew", (0, 0, 0), (0.26, 0.1, 0.3), white, E, seg=24)
        T.sphere("ep", (sx * 0.03, -0.08, -0.03), (0.16, 0.06, 0.2), blk, E, seg=20)
        T.sphere("eh", (sx * 0.03 - 0.06, -0.13, 0.07), (0.05, 0.02, 0.06), white, E, seg=10)
        T.sphere("bl", (sx * 0.25, 0, -0.38), (0.15, 0.03, 0.08), blush, E, seg=14)
        eyes.append(E)
        for k in range(3):
            T.tube("whisk", (sx * 0.45, -0.05, -0.32 + k * 0.08), (sx * 1.05, -0.05, -0.38 + k * 0.14), 0.012, blk)
    T.sphere("nose", (0, -0.05, -0.28), (0.07, 0.04, 0.05), G.M("nosem", (1.0, 0.4, 0.55), 0.3), seg=14)
    for E in eyes:
        E.scale = (0.001,) * 3; E.keyframe_insert("scale", frame=1); E.scale = (1.1,) * 3; E.keyframe_insert("scale", frame=5); E.scale = (1,) * 3; E.keyframe_insert("scale", frame=8)
        for fb in (24, 40):
            E.scale = (1, 1, 1); E.keyframe_insert("scale", frame=fb - 2); E.scale = (1, 1, 0.08); E.keyframe_insert("scale", frame=fb); E.scale = (1, 1, 1); E.keyframe_insert("scale", frame=fb + 2)
    cam = G.camera((0, -6, 0.0), (0, 0, 0.0), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 4.0; cam.data.dof.use_dof = False


def B6O_TAG(P, N):
    """Tag harga merah tergantung tali, jatuh dari atas lalu berbuai."""
    _overlay_env()
    piv = T.empty("pivot", (0, 0, 2.2))
    T.tube("string", (0, 0, 3.5), (0, 0, -0.55), 0.012, G.M("strg", (0.95, 0.95, 0.9), 0.8), piv)
    tag = T.empty("tag", (0, 0, -1.25), piv)
    T.rbox("tagbody", (0, 0, 0), (2.3, 0.05, 1.25), G.M("tagred", (0.8, 0.04, 0.05), 0.5), tag, bev=0.12)
    T.rbox("tagedge", (0, 0.005, 0), (2.4, 0.04, 1.35), G.M("tagwhite", (1, 1, 1), 0.5), tag, bev=0.14)
    T.cyl("hole", (0, -0.03, 0.5), 0.07, 0.08, G.M("holew", (1, 1, 1), 0.5), tag, rot=(math.pi / 2, 0, 0))
    ink = G.M("tagink", (1, 1, 1), 0.4, emit=0.6)
    G.text3d("HARGA JUAL", (0, -0.04, 0.22), 0.17, ink, tag, font=FONT_M, extrude=0.01)
    G.text3d("RM150,000", (0, -0.04, -0.17), 0.3, ink, tag, font=FONT_E, extrude=0.02)
    bel = G.text3d("BELUM ON THE ROAD", (0, -0.04, -0.47), 0.12, G.M("belink", (1, 0.8, 0.8), 0.4, emit=0.6), tag, font=FONT_M, extrude=0.008)
    fb = round((117.06 - 113.65) * FPS)
    pop(bel, fb, 1.0)
    for f in range(1, N + 1, 2):
        drop = max(0.0, 1 - f / 7)
        piv.location = (0, 0, 2.2 + 4.0 * drop * drop); piv.keyframe_insert("location", frame=f)
        piv.rotation_euler = (0, math.radians(9 * math.exp(-f / 30) * math.sin(f / 4)), 0); piv.keyframe_insert("rotation_euler", frame=f)
    cam = G.camera((0, -8, 0.6), (0, 0, 0.6), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 7.0; cam.data.dof.use_dof = False


def B6O_BTN(P, N):
    """Butang merah besar "TEKAN LINK" — jari Abang (hitam) tekan pada frame ~18."""
    _overlay_env()
    base = T.cyl("bbase", (0, 0, 0.1), 1.0, 0.2, G.M("bbasem", (0.1, 0.1, 0.12), 0.4), verts=48)
    btn = T.empty("btn", (0, 0, 0.2))
    T.cyl("btop", (0, 0, 0.15), 0.8, 0.3, G.M("btnred", (0.85, 0.03, 0.04), 0.25, coat=1.0), btn, verts=48)
    G.text3d("LINK", (0, 0, 0.31), 0.34, G.M("btnink", (1, 1, 1), 0.4, emit=1.0), btn, rot=(0, 0, 0), font=FONT_E, extrude=0.01)
    fp = 18
    btn.location.z = 0.2; btn.keyframe_insert("location", frame=fp - 2); btn.location.z = 0.04; btn.keyframe_insert("location", frame=fp + 1)
    btn.location.z = 0.2; btn.keyframe_insert("location", frame=fp + 6)
    arm = T.empty("arm", (0.9, -0.9, 2.2))
    T.tube("forearm", (0, 0, 0), (0.9, -1.2, 1.4), 0.09, P["black"], arm)
    T.sphere("fist", (0, 0, 0), (0.16, 0.16, 0.16), P["black"], arm, seg=16)
    for f, z, x in ((1, 3.2, 1.6), (fp - 6, 1.6, 0.5), (fp, 0.55, 0.1), (fp + 2, 0.5, 0.1), (fp + 9, 1.8, 0.8), (N, 3.4, 1.8)):
        arm.location = (x, -0.5 - x * 0.3, z); arm.keyframe_insert("location", frame=f)
    ring = T.torus("ripple", (0, 0, 0.21), 1.0, 0.03, G.M("ripplem", (1, 0.9, 0.5), 0.3, emit=5.0))
    ring.scale = (0.001,) * 3; ring.keyframe_insert("scale", frame=fp); ring.scale = (1.6, 1.6, 1); ring.keyframe_insert("scale", frame=fp + 8)
    ring.scale = (0.001,) * 3; ring.keyframe_insert("scale", frame=fp + 9)
    cam = G.camera((0, -5.2, 4.2), (0, 0, 0.3), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 5.5; cam.data.dof.use_dof = False


def build(sid):
    T.reset(); G.OUTLINED.clear()
    P = G.palette(); B2._P = P; N = OVERLAYS.get(sid) or nframes(sid)
    globals()[sid](P, N)
    return N


if __name__ == '__main__':
    if sys.argv[5][2:4] == 'O_' and '--still' not in sys.argv:
        out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        for sid in sys.argv[5:]:
            N = build(sid); os.makedirs(f"{out}/{sid}", exist_ok=True)
            G.render_setup(w, h, spp, f"{out}/{sid}/####", 1, N)
            sc = bpy.context.scene; sc.render.film_transparent = True
            sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
            bpy.ops.render.render(animation=True); print('DONE', sid, N, flush=True)
    else:
        B2.main(sys.modules[__name__])
