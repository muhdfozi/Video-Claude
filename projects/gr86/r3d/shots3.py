"""GR86 Bahagian 3 (46.53–74.10 s) — gaya kartun 3D. Rim sport, nat merah, GT wing karbon, jemur baju, dalaman (bucket seat, steering, skrin).
  bl/bin/python shots3.py <out_dir> <w> <h> <spp> <syot...|all> [--still frac,...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T
from shots import showroom, key_lights, spot, turntable, moth, face_to, FONT_E, FONT_M
import shots2 as B2
from shots2 import sign_text, floating_wheel, spin, cabin_basic, _fcurves

FPS = G.FPS
TITLE = 'GR86 · BAHAGIAN 3 · PAPAN CERITA 3D'
SHOTS = [
    ('B3S01', 46.53, 47.95), ('B3S02', 47.95, 50.40), ('B3S03', 50.40, 51.85), ('B3S04', 51.85, 52.95),
    ('B3S05', 52.95, 54.20), ('B3S06', 54.20, 57.30), ('B3S07', 57.30, 58.85), ('B3S08', 58.85, 61.20),
    ('B3S09', 61.20, 63.05), ('B3S10', 63.05, 64.80), ('B3S11', 64.80, 66.10), ('B3S12', 66.10, 68.30),
    ('B3S13', 68.30, 69.30), ('B3S14', 69.30, 71.25), ('B3S15', 71.25, 74.10)]
WHIP_IN = {'B3S02', 'B3S05', 'B3S09', 'B3S13'}
SHAKE = {'B3S06': [54.45]}
DARK = {}
NOTES = {
    'B3S01': ('"Rim besi tu dah tak ada dah."', 'Rim besi lama bergolek pergi sendirian, terhuyung lalu tumbang.'),
    'B3S02': ('"Dah gantikan dengan sport rim Work."', 'Whip. Makro rim sport gangsa (deep dish) berpusing perlahan. Label "WORK".'),
    'B3S03': ('"Nut dia pun dah warna merah."', 'Makro ekstrem nat merah, fokus beralih dari hab ke nat.'),
    'B3S04': ('"Memang lain macam."', 'CU Abang mata terbeliak lalu senyum, kilauan bintang di sekeliling kepala.'),
    'B3S05': ('"Belakang tu dah letak dengan"', 'Whip. Belakang kereta (dek kosong), kamera dongak dari ekzos ke bonet belakang.'),
    'B3S06': ('"GT wing carbon Japan."', 'GT wing jatuh dari atas, hentakan + gegar. Kamera naik ke makro tenunan karbon.'),
    'B3S07': ('"Besar dia, memang ya ampun."', 'Sudut rendah lebar: Abang kecil mendongak pada wing gergasi.'),
    'B3S08': ('"Memang boleh jemur baju rasanya."', 'Lawak visual: 3 helai baju dijemur atas wing dengan penyepit, berbuai.'),
    'B3S09': ('"Masuk pulak bahagian dalaman,"', 'Whip. Kamera dari tempat duduk belakang meluncur ke depan antara dua seat.'),
    'B3S10': ('"seat dia dah tukar kepada Bride."', 'Bucket seat merah-hitam pemandu (lubang harness), label "BRIDE". Kamera orbit.'),
    'B3S11': ('"Tapi bahagian driver sahaja,"', 'Bucket seat pemandu, tanda ✓ hijau muncul.'),
    'B3S12': ('"bahagian passenger masih lagi seat yang asal."', 'Kamera meluncur ke seat penumpang kelabu biasa, tag "ASAL" tergantung.'),
    'B3S13': ('"Steering Momo,"', 'Whip. CU stereng 3 jejari kulit hitam, penanda merah, label "MOMO".'),
    'B3S14': ('"dan radio yang takde tu,"', 'Callback: lubang radio kosong bersarang labah-labah, rama-rama keluar.'),
    'B3S15': ('"sekarang dah ada screen, boleh touch."', 'Skrin sentuh menyala dalam lubang tu. Pada "touch" jari Abang tekan, riak cahaya.'),
}


def nframes(sid):
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def F(sid, t):
    for s, a, b in SHOTS:
        if s == sid: return max(1, round((t - a) * FPS) + 1)


def modded(P, loc=(0, 0, 0), rotz=0.0, wing=True):
    return G.gr86(P, loc, rotz, 'red', 'work', wing=wing, low=0.06)


def pop(o, f, s=1.0):
    o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=max(1, f - 1))
    o.scale = (s * 1.2,) * 3; o.keyframe_insert("scale", frame=f + 3); o.scale = (s,) * 3; o.keyframe_insert("scale", frame=f + 6)


def sparkle(loc, f0, col=(1, 0.95, 0.6)):
    E = T.empty("spark", loc)
    m = G.M("sparkm", col, 0.3, emit=10)
    for r in (0, 90):
        T.rbox("sp", (0, 0, 0), (0.12, 0.01, 0.018), m, E, bev=0.005, rot=(0, math.radians(r), 0))
    E.scale = (0.001,) * 3; E.keyframe_insert("scale", frame=f0)
    E.scale = (1,) * 3; E.keyframe_insert("scale", frame=f0 + 3); E.scale = (0.001,) * 3; E.keyframe_insert("scale", frame=f0 + 9)
    return E


# ------------------------------------------------------------------ luaran
def B3S01(P, N):
    showroom(P, banner=False)
    modded(P, (2.5, 3.5, 0), math.radians(-25))
    W = floating_wheel(P, (0, 0, 0.315), "steel")
    fall = N - 12
    for f in range(1, N + 1, 2):
        x = -1.6 + 2.6 * min(f, fall) / fall
        rot = (x + 1.6) / 0.315
        tilt = 0 if f < fall else math.radians(-82) * min(1, (f - fall) / 10)
        wob = math.radians(6) * math.sin(f * 0.9) * (f / fall) if f < fall else 0
        W.location = (x, 0, 0.315 if f < fall else 0.315 - 0.2 * min(1, (f - fall) / 10))
        W.rotation_euler = (tilt + wob, rot, 0); W.keyframe_insert("location", frame=f); W.keyframe_insert("rotation_euler", frame=f)
    key_lights(700, 1800, (0, 0, 0.4)); spot((0, -3, 4), (0, 0, 0.3), 900, 40)
    cam = G.camera((-1.2, -2.6, 0.45), (-1.2, 0, 0.35), 32, 2.4)
    G.cam_keys(cam, [(1, (-1.6, -2.4, 0.4), (-1.4, 0, 0.35), 30), (N, (0.4, -2.5, 0.5), (0.9, 0, 0.3), 32)])


def B3S02(P, N):
    showroom(P, banner=False)
    car = modded(P)
    wx = 272 * G.S
    for W in car['wheels']: spin(W, 1, N, axis=1, turns=0.35)
    lab = sign_text("WORK", (wx + 0.05, -1.25, 0.8), 0.15, (1, 1, 1), 2.5)
    pop(lab, F('B3S02', 49.66))
    key_lights(900, 1800, (wx, -0.9, 0.3)); spot((wx - 0.6, -2.5, 1.6), (wx, -0.88, 0.32), 700, 30)
    cam = G.camera((wx - 0.8, -2.0, 0.3), (wx, -0.88, 0.32), 36, 1.8)
    G.cam_keys(cam, [(1, (wx - 1.0, -2.1, 0.22), (wx, -0.88, 0.32), 34), (N, (wx + 0.5, -1.9, 0.5), (wx, -0.88, 0.36), 40)])


def B3S03(P, N):
    showroom(P, banner=False)
    modded(P)
    wx = 272 * G.S; fy = -0.76 - 0.112
    key_lights(900, 1800, (wx, -0.9, 0.3)); spot((wx + 0.3, -1.8, 0.9), (wx, fy, 0.315), 260, 25)
    cam = G.camera((wx + 0.18, fy - 0.32, 0.42), (wx, fy, 0.315), 60, 1.2)
    tgt = G.cam_keys(cam, [(1, (wx + 0.22, fy - 0.34, 0.44), (wx + 0.12, fy + 0.02, 0.36), 58), (N, (wx + 0.12, fy - 0.27, 0.40), (wx + 0.03, fy - 0.03, 0.335), 70)])


def B3S04(P, N):
    showroom(P, banner=False); turntable(P)
    modded(P, (0.8, 1.6, 0.0), math.radians(-25))
    a = G.abang(P, (-0.7, -2.4, 0), face_to((-0.7, -2.4), (-0.6, -4.6))); G.set_face(a, 1, 'wide'); G.set_face(a, F('B3S04', 52.25), 'happy')
    G.pose(a, 1, shL=(0, 14, 0), shR=(0, -14, 0)); G.pose(a, F('B3S04', 52.25), shL=(-40, 40, 0), shR=(-40, -40, 0))
    rnd = random.Random(2)
    for k in range(7):
        sparkle((-0.7 + (1 if k % 2 else -1) * rnd.uniform(0.38, 0.6), -2.75, 1.3 + rnd.uniform(0.0, 0.7)), 1 + k * 3)
    key_lights(600, 1800, (-0.7, -2.4, 1.5)); spot((-1.0, -5, 3.5), (-0.7, -2.4, 1.5), 900, 25)
    cam = G.camera((-0.7, -4.4, 1.55), (-0.7, -2.4, 1.5), 45, 2.0)
    G.cam_keys(cam, [(1, (-0.6, -4.6, 1.5), (-0.7, -2.4, 1.55), 44), (N, (-0.7, -4.1, 1.55), (-0.7, -2.4, 1.6), 50)])


def B3S05(P, N):
    showroom(P, banner=False)
    car = modded(P)
    for o in [car['wing']] + list(car['wing'].children_recursive): o.hide_render = True
    key_lights(900, 2000, (-2, 0, 0.8)); spot((-3.5, -2, 4), (-1.9, 0, 0.8), 1200, 35)
    cam = G.camera((-4.0, -1.4, 0.4), (-2.1, 0, 0.35), 30, 3.0)
    G.cam_keys(cam, [(1, (-3.9, -1.5, 0.35), (-2.1, 0, 0.3), 30), (N, (-4.0, -1.2, 0.85), (-1.9, 0, 1.0), 30)])


def B3S06(P, N):
    showroom(P, banner=False)
    car = modded(P); wg = car['wing']
    z = wg.location.z; fd = F('B3S06', 54.45)
    wg.location.z = z + 3.5; wg.keyframe_insert("location", frame=1); wg.keyframe_insert("location", frame=fd - 5)
    wg.location.z = z; wg.keyframe_insert("location", frame=fd)
    wg.location.z = z + 0.08; wg.keyframe_insert("location", frame=fd + 3); wg.location.z = z; wg.keyframe_insert("location", frame=fd + 6)
    key_lights(900, 2200, (-1.8, 0, 1.0)); spot((-3.5, -2, 4.5), (-1.85, 0, 1.2), 1400, 35); spot((-1.6, 1.5, 3.5), (-1.85, 0, 1.3), 800, 30, (0.5, 0.7, 1.0))
    fc = F('B3S06', 55.1)
    cam = G.camera((-4.6, -2.6, 1.5), (-1.8, 0, 1.0), 26, 3.5)
    G.cam_keys(cam, [(1, (-4.6, -2.6, 1.4), (-1.8, 0, 1.1), 26), (fc, (-4.2, -2.2, 1.9), (-1.85, 0, 1.25), 28),
                     (N, (-2.45, -0.75, 1.62), (-1.85, -0.35, 1.36), 40)])


def B3S07(P, N):
    showroom(P, banner=False)
    modded(P)
    a = G.abang(P, (-3.4, 0.6, 0), face_to((-3.4, 0.6), (-2.2, -1.2))); G.set_face(a, 1, 'wide')
    a['head'].rotation_euler = (math.radians(-10), 0, math.radians(15)); a['head'].keyframe_insert("rotation_euler", frame=1)
    a['head'].rotation_euler = (math.radians(-20), 0, math.radians(25)); a['head'].keyframe_insert("rotation_euler", frame=N)
    G.pose(a, 1, shL=(0, 14, 0), shR=(0, -14, 0)); G.pose(a, 8, shL=(-20, 60, 0), shR=(-20, -60, 0))
    key_lights(900, 2200, (-2.2, -0.5, 1.0)); spot((-4, -3, 4), (-2.0, -0.5, 1.0), 1400, 40)
    cam = G.camera((-2.6, -3.4, 0.25), (-2.5, 0.0, 1.2), 18, 5)
    G.cam_keys(cam, [(1, (-2.3, -3.5, 0.22), (-2.4, 0.0, 1.15), 18), (N, (-2.9, -3.2, 0.2), (-2.5, 0.1, 1.3), 17)])


def shirt(P, col, parent, loc):
    E = T.empty("shirt", loc, parent)
    m = G.M("shirt_%d%d%d" % tuple(int(c * 9) for c in col), col, 0.85)
    T.rbox("sbody", (0, 0, -0.17), (0.02, 0.26, 0.3), m, E, bev=0.01)
    for sy in (-1, 1): T.rbox("sleeve", (0, sy * 0.16, -0.06), (0.02, 0.12, 0.1), m, E, bev=0.01, rot=(math.radians(-35 * sy), 0, 0))
    T.rbox("peg", (0.0, 0.0, 0.02), (0.04, 0.02, 0.07), P["wood"], E, bev=0.005)
    return E


def B3S08(P, N):
    showroom(P, banner=False)
    car = modded(P); wg = car['wing']
    cols = [(0.95, 0.95, 0.95), (0.98, 0.78, 0.08), (0.15, 0.4, 0.85)]
    for i, sy in enumerate((-0.55, 0.0, 0.55)):
        s = shirt(P, cols[i], wg, (-0.26, sy, 0.44))
        for f in range(1, N + 1, 3):
            s.rotation_euler = (0, math.radians(8 * math.sin(f / 6 + i)), 0); s.keyframe_insert("rotation_euler", frame=f)
    key_lights(900, 2200, (-1.8, 0, 1.0)); spot((-3.8, -1.8, 3.8), (-1.85, 0, 1.2), 1500, 35)
    cam = G.camera((-4.0, -1.6, 1.5), (-1.95, 0, 1.15), 30, 4)
    G.cam_keys(cam, [(1, (-4.0, -2.0, 1.35), (-1.95, 0, 1.15), 28), (N, (-3.7, -0.4, 1.6), (-1.95, 0, 1.2), 32)])


# ------------------------------------------------------------------ dalaman
def bucket_seat(P, loc):
    E = T.empty("bucket", loc)
    red = G.M("bridered", (0.72, 0.04, 0.05), 0.85); blk = G.M("brideblk", (0.03, 0.03, 0.035), 0.8)
    T.rbox("cush", (0, 0, 0.32), (0.46, 0.5, 0.14), red, E, bev=0.05)
    bk = T.empty("bk", (0, -0.25, 0.36), E, rot=(math.radians(-10), 0, 0))
    T.rbox("back", (0, 0, 0.42), (0.42, 0.12, 0.84), red, bk, bev=0.06)
    for sx in (-1, 1):
        T.rbox("bolster", (sx * 0.24, 0.05, 0.38), (0.1, 0.2, 0.78), blk, bk, bev=0.05)
        T.rbox("hole", (sx * 0.09, 0.07, 0.74), (0.07, 0.02, 0.12), G.M("holem", (0, 0, 0), 1.0), bk, bev=0.02)
    for sx in (-1, 1): T.rbox("cbol", (sx * 0.24, 0.02, 0.38), (0.1, 0.48, 0.14), blk, E, bev=0.04)
    T.rbox("base", (0, 0, 0.12), (0.4, 0.45, 0.24), P["trim"], E, bev=0.02)
    G.text3d("BRIDE", (0, 0.07, 0.56), 0.07, G.M("brideink", (1, 1, 1), 0.4, emit=0.6), bk, rot=(math.pi / 2, 0, math.pi), font=FONT_E, extrude=0.004)
    return E


def stock_seat(P, loc):
    E = T.empty("stock", loc)
    g = G.M("stockgrey", (0.22, 0.22, 0.24), 0.9)
    T.rbox("cush", (0, 0, 0.32), (0.46, 0.5, 0.14), g, E, bev=0.06)
    bk = T.empty("bk", (0, -0.25, 0.36), E, rot=(math.radians(-12), 0, 0))
    T.rbox("back", (0, 0, 0.32), (0.46, 0.12, 0.64), g, bk, bev=0.07)
    for sx in (-0.08, 0.08): T.tube("post", (sx, 0, 0.62), (sx, 0, 0.72), 0.008, P["chrome"], bk)
    T.rbox("headrest", (0, 0, 0.8), (0.26, 0.1, 0.16), g, bk, bev=0.05)
    T.rbox("base", (0, 0, 0.12), (0.4, 0.45, 0.24), P["trim"], E, bev=0.02)
    return E, bk


def steering(P, loc, momo=True):
    E = T.empty("steer", loc, rot=(math.radians(-20), 0, 0))
    lea = G.M("leather", (0.03, 0.03, 0.035), 0.6)
    T.torus("rim", (0, 0, 0), 0.19, 0.022, lea, E, rot=(math.pi / 2, 0, 0))
    T.rbox("mark", (0, 0, 0.19), (0.03, 0.05, 0.05), G.M("markred", (0.9, 0.05, 0.05), 0.5), E, bev=0.01)
    sp = P["chrome"] if momo else lea
    for a in (0, 180, 270):
        r = math.radians(a)
        T.tube("spoke", (0, 0, 0), (0.18 * math.cos(r), 0, 0.18 * math.sin(r)), 0.016, sp, E, verts=8)
    T.cyl("hub", (0, -0.01, 0), 0.06, 0.03, lea, E, rot=(math.pi / 2, 0, 0))
    if momo: G.text3d("MOMO", (0, -0.03, -0.01), 0.035, G.M("momoink", (1, 0.85, 0.1), 0.4, emit=0.8), E, font=FONT_E, extrude=0.002)
    return E


def interior(P, bride=True):
    cabin_basic(P)
    drv = bucket_seat(P, (0.45, -0.9, 0)) if bride else stock_seat(P, (0.45, -0.9, 0))[0]
    pas, pbk = stock_seat(P, (-0.45, -0.9, 0))
    st = steering(P, (0.45, -0.25, 0.95))
    T.tube("column", (0.45, -0.2, 0.92), (0.45, 0.2, 1.0), 0.04, P["dash"])
    return drv, pas, pbk, st


def radio_slot(P, web=True):
    T.rbox("slot", (0, -0.27, 0.62), (0.3, 0.05, 0.12), G.M("hole", (0.0, 0.0, 0.0), 1.0), bev=0.01)
    T.rbox("bezel", (0, -0.255, 0.62), (0.36, 0.04, 0.17), P["steel"], bev=0.02)
    for sx in (-0.12, 0, 0.12): T.cyl("knob", (sx, -0.27, 0.45), 0.03, 0.04, P["steel"], rot=(math.pi / 2, 0, 0))
    if web:
        wm = G.M("web", (0.9, 0.9, 0.9), 0.5)
        for k in range(6):
            a = k * math.pi / 6
            T.tube("web", (0.15 * math.cos(a), -0.3, 0.62 + 0.06 * math.sin(a)), (-0.15 * math.cos(a), -0.3, 0.62 - 0.06 * math.sin(a)), 0.0015, wm)


def B3S09(P, N):
    interior(P)
    spot((0, -1.6, 1.8), (0, 0.3, 0.8), 150, 50, (1, 0.9, 0.8))
    cam = G.camera((0, -2.3, 1.25), (0, 0.6, 0.85), 22, 4)
    G.cam_keys(cam, [(1, (0, -2.5, 1.3), (0, 0.6, 0.9), 20), (N, (0.0, -1.05, 1.05), (0, 0.6, 0.8), 22)])


def B3S10(P, N):
    interior(P)
    spot((0.0, 0.3, 1.8), (0.45, -0.95, 0.7), 220, 40, (1, 0.92, 0.85)); spot((1.2, 0.0, 1.2), (0.45, -0.95, 0.7), 90, 40, (0.5, 0.7, 1.0))
    c = (0.45, -0.95, 0.72)
    cam = G.camera((0.1, 0.0, 1.1), c, 30, 2.4)
    G.cam_keys(cam, [(1, (-0.15, -0.05, 1.05), c, 28), (N, (0.75, 0.0, 1.15), c, 32)])
    for o in bpy.data.objects:
        if o.name.startswith("steer"):
            for ch in [o] + list(o.children_recursive): ch.hide_render = True


def B3S11(P, N):
    drv, pas, pbk, st = interior(P)
    for ch in [st] + list(st.children_recursive): ch.hide_render = True
    ok = T.empty("tick", (0.45, -0.75, 1.3))
    gm = G.M("tickg", (0.1, 0.85, 0.25), 0.4, emit=4)
    T.rbox("t1", (-0.05, 0, -0.03), (0.1, 0.02, 0.035), gm, ok, bev=0.01, rot=(0, math.radians(45), 0))
    T.rbox("t2", (0.05, 0, 0.02), (0.2, 0.02, 0.035), gm, ok, bev=0.01, rot=(0, math.radians(-50), 0))
    pop(ok, F('B3S11', 65.37))
    spot((0.0, 0.3, 1.8), (0.45, -0.95, 0.7), 220, 40, (1, 0.92, 0.85))
    cam = G.camera((0.45, 0.25, 1.15), (0.45, -0.9, 0.9), 28, 2.6)
    G.cam_keys(cam, [(1, (0.6, 0.2, 1.1), (0.45, -0.9, 0.9), 26), (N, (0.4, 0.05, 1.2), (0.45, -0.9, 1.0), 30)])


def B3S12(P, N):
    drv, pas, pbk, st = interior(P)
    for ch in [st] + list(st.children_recursive): ch.hide_render = True
    tag = T.empty("tag", (0, 0.06, 0.73), pbk)
    T.tube("str", (0, 0, 0.06), (0, 0, -0.04), 0.002, P["paper"], tag)
    T.rbox("tagcard", (0, 0, -0.1), (0.14, 0.006, 0.09), G.M("tagm", (0.95, 0.88, 0.6), 0.7), tag, bev=0.005)
    G.text3d("ASAL", (0, 0.006, -0.115), 0.04, G.M("taginkm", (0.15, 0.1, 0.05), 0.6), tag, rot=(math.pi / 2, 0, math.pi), font=FONT_E, extrude=0.001)
    for f in range(1, N + 1, 3):
        tag.rotation_euler = (math.radians(6 * math.sin(f / 5)), 0, 0); tag.keyframe_insert("rotation_euler", frame=f)
    spot((-0.2, 0.3, 1.8), (-0.45, -0.95, 0.7), 200, 45, (1, 0.92, 0.85))
    cam = G.camera((0.2, 0.15, 1.1), (0.45, -0.95, 0.8), 28, 2.6)
    G.cam_keys(cam, [(1, (0.25, 0.15, 1.1), (0.4, -0.95, 0.8), 28), (F('B3S12', 66.4), (0.25, 0.15, 1.1), (0.25, -0.95, 0.8), 28),
                     (N, (-0.3, 0.05, 1.05), (-0.45, -0.95, 0.85), 32)])


def B3S13(P, N):
    drv, pas, pbk, st = interior(P)
    spin(st, 1, N, axis=1, turns=-0.08, base=(math.radians(-20), 0, 0))
    spot((0.45, -1.0, 1.5), (0.45, -0.25, 0.95), 120, 35, (1, 0.9, 0.8)); spot((1.0, 0.3, 1.4), (0.45, -0.25, 0.95), 60, 40, (0.5, 0.7, 1.0))
    c = (0.45, -0.27, 0.95)
    cam = G.camera((0.45, -0.85, 1.12), c, 35, 2.2)
    G.cam_keys(cam, [(1, (0.6, -0.9, 1.1), c, 34), (N, (0.38, -0.75, 1.08), c, 40)])


def B3S14(P, N):
    cabin_basic(P); radio_slot(P)
    T.rbox("vent", (0, -0.2, 0.86), (0.45, 0.05, 0.08), P["trim"], bev=0.02)
    spot((0.3, -1.2, 1.6), (0, -0.27, 0.62), 120, 35, (1, 0.9, 0.75))
    moth(P, (0, -0.3, 0.62), int(N * 0.3), [(int(N * 0.3), (0, -0.25, 0.62)), (int(N * 0.6), (-0.08, -0.45, 0.72)), (N, (-0.25, -0.75, 0.9))])
    cam = G.camera((0.05, -1.2, 0.8), (0, -0.27, 0.62), 35, 2.0)
    G.cam_keys(cam, [(1, (-0.25, -1.3, 0.85), (0, -0.27, 0.64), 30), (N, (-0.05, -0.85, 0.7), (0, -0.27, 0.64), 36)])


def B3S15(P, N):
    cabin_basic(P)
    T.rbox("bezel", (0, -0.255, 0.64), (0.4, 0.04, 0.28), P["trim"], bev=0.02)
    for sx in (-0.12, 0, 0.12): T.cyl("knob", (sx, -0.27, 0.45), 0.03, 0.04, P["steel"], rot=(math.pi / 2, 0, 0))
    T.rbox("vent", (0, -0.2, 0.86), (0.45, 0.05, 0.08), P["trim"], bev=0.02)
    on = F('B3S15', 71.4)
    scr = G.M("screen", (0.08, 0.18, 0.4), 0.2, emit=0.0)
    T.rbox("screen", (0, -0.278, 0.64), (0.34, 0.01, 0.22), scr, bev=0.005)
    es = scr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    es.default_value = 0; es.keyframe_insert("default_value", frame=on - 1); es.default_value = 4; es.keyframe_insert("default_value", frame=on + 2); es.default_value = 2.2; es.keyframe_insert("default_value", frame=on + 6)
    rnd = random.Random(7)
    cols = [(1, 0.3, 0.25), (0.25, 0.8, 0.45), (1, 0.8, 0.2), (0.3, 0.6, 1), (0.9, 0.9, 0.95), (0.8, 0.4, 1)]
    for i in range(6):
        x = -0.11 + (i % 3) * 0.11; z = 0.68 - (i // 3) * 0.085
        tm = G.M(f"tile{i}", cols[i], 0.3, emit=3.0)
        t = T.rbox("tile", (x, -0.285, z), (0.085, 0.004, 0.06), tm, bev=0.006)
        pop(t, on + 3 + i * 2)
    ft = F('B3S15', 72.73)
    hand = T.empty("finger", (0.25, -0.75, 0.5))
    T.sphere("tip", (0, 0, 0), (0.025, 0.04, 0.025), P["black"], hand, seg=12)
    T.tube("farm", (0, -0.03, 0), (0.15, -0.45, -0.18), 0.022, P["black"], hand)
    hand.keyframe_insert("location", frame=1); hand.keyframe_insert("location", frame=ft - 10)
    hand.location = (0.0, -0.32, 0.6); hand.keyframe_insert("location", frame=ft)
    hand.location = (0.02, -0.4, 0.58); hand.keyframe_insert("location", frame=ft + 8)
    rip = T.torus("ripple", (0.0, -0.29, 0.6), 0.03, 0.004, G.M("ripm", (0.8, 0.95, 1), 0.3, emit=8), rot=(math.pi / 2, 0, 0))
    rip.scale = (0.001,) * 3; rip.keyframe_insert("scale", frame=ft); rip.scale = (4,) * 3; rip.keyframe_insert("scale", frame=min(N, ft + 10))
    spot((0.3, -1.2, 1.6), (0, -0.27, 0.62), 80, 35, (1, 0.9, 0.75))
    cam = G.camera((0.05, -1.0, 0.75), (0, -0.27, 0.63), 35, 2.4)
    G.cam_keys(cam, [(1, (-0.05, -0.85, 0.7), (0, -0.27, 0.63), 36), (N, (0.25, -1.05, 0.8), (0, -0.27, 0.63), 32)])


# ------------------------------------------------------------------ overlay lutsinar (ditampal atas footage sebenar)
OVERLAYS = {'B3O_ABANG': 38, 'B3O_SHIRTS': 58}


def _overlay_env():
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.88, 0.92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
    k = bpy.data.lights.new("soft", 'AREA'); k.energy = 500; k.size = 6; ko = bpy.data.objects.new("soft", k)
    bpy.context.scene.collection.objects.link(ko); ko.location = (-3, -4, 6); T.look_at(ko, (0, 0, 0.8))


def B3O_ABANG(P, N):
    """Abang kecil mendongak (mulut ternganga) — tampal atas footage wing sebenar. Bayang atas penangkap bayang."""
    _overlay_env()
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); pl = bpy.context.object; pl.is_shadow_catcher = True
    a = G.abang(P, (0, 0, 0), math.radians(-35)); G.set_face(a, 1, 'wide')
    a['head'].rotation_euler = (math.radians(-28), 0, math.radians(20)); a['head'].keyframe_insert("rotation_euler", frame=1)
    a['head'].rotation_euler = (math.radians(-34), 0, math.radians(26)); a['head'].keyframe_insert("rotation_euler", frame=N)
    G.pose(a, 1, shL=(0, 14, 0), shR=(0, -14, 0)); G.pose(a, 6, shL=(-30, 70, 0), shR=(-30, -70, 0)); G.pose(a, N, shL=(-35, 75, 0), shR=(-35, -75, 0))
    a['body'].location.z = 0; a['body'].keyframe_insert("location", frame=1)
    a['body'].location.z = 0.12; a['body'].keyframe_insert("location", frame=4); a['body'].location.z = 0; a['body'].keyframe_insert("location", frame=8)
    cam = G.camera((0.9, -4.2, 0.5), (0, 0, 0.95), 50, 11)
    cam.data.dof.use_dof = False


def B3O_SHIRTS(P, N):
    """3 helai baju tergantung (bergoyang) atas garis — dipotong jadi 3 sprite dan digantung pada bilah wing sebenar."""
    _overlay_env()
    cols = [(0.95, 0.95, 0.95), (0.98, 0.78, 0.08), (0.15, 0.4, 0.85)]
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        E = T.empty("hang", (x, 0, 1.0))
        sh = shirt(P, cols[i], E, (0, 0, 0)); sh.rotation_euler = (0, 0, math.pi / 2)
        sh.scale = (2.2,) * 3
        for f in range(1, N + 1, 2):
            E.rotation_euler = (math.radians(9 * math.sin(f / 6 + i * 1.7)), 0, 0); E.keyframe_insert("rotation_euler", frame=f)
    cam = G.camera((0, -6, 0.55), (0, 0, 0.55), 50, 11)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 7.0; cam.data.dof.use_dof = False


def build(sid):
    T.reset(); G.OUTLINED.clear()
    P = G.palette(); B2._P = P; N = OVERLAYS.get(sid) or nframes(sid)
    globals()[sid](P, N)
    return N


if __name__ == '__main__':
    if sys.argv[5].startswith('B3O_'):     # overlay lutsinar PNG
        out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        for sid in sys.argv[5:]:
            N = build(sid); os.makedirs(f"{out}/{sid}", exist_ok=True)
            G.render_setup(w, h, spp, f"{out}/{sid}/####", 1, N)
            sc = bpy.context.scene; sc.render.film_transparent = True
            sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
            bpy.ops.render.render(animation=True); print('DONE', sid, N, flush=True)
    else:
        B2.main(sys.modules[__name__])
