"""24 shot untuk video Raysha & kawan kuning (gaya motion-graphic sinematik).
Jalankan:  bl/bin/python shots.py <out_dir> <w> <h> <spp> S01 S02 ...   (atau 'all')
Setiap shot dirender ke <out_dir>/<SID>/####.jpg + <SID>.json (anchor overlay)."""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools", "blender"))
import bpy
import toy3d as T
import kit as K
from kit import kf, ease, lerp, vlerp, FPS

PI = math.pi

# (id, mula, tamat) dalam saat video akhir — potongan jatuh pada perkataan VO
SHOTS = [
    ("S01", 0.00, 1.30), ("S02", 1.30, 2.55), ("S03", 2.55, 4.25), ("S04", 4.25, 5.75),
    ("S05", 5.75, 7.60), ("S06", 7.60, 9.55), ("S07", 9.55, 11.10), ("S08", 11.10, 13.05),
    ("S09", 13.05, 14.60), ("S10", 14.60, 16.60), ("S11", 16.60, 18.40), ("S12", 18.40, 19.90),
    ("S13", 19.90, 22.10), ("S14", 22.10, 24.40), ("S15", 24.40, 27.50), ("S16", 27.50, 33.45),
    ("S17", 33.45, 35.15), ("S18", 35.15, 37.60), ("S19", 37.60, 40.05), ("S20", 40.05, 42.65),
    ("S21", 42.65, 45.50), ("S22", 45.50, 47.95), ("S23", 47.95, 50.40), ("S24", 50.40, 55.10),
]


def nframes(sid):
    if sid == "PORTRAIT": return 1
    for s, a, b in SHOTS:
        if s == sid: return round(b * FPS) - round(a * FPS)


def frames(N):
    for f in range(1, N + 1): yield f, (f - 1) / FPS


def chars(P, kid=True, bud=True, bscale=0.6):
    k = T.kid(P) if kid else None
    b = T.buddy(P, scale=bscale) if bud else None
    return k, b


def switches(k, b):
    objs = []
    if k: objs += list(k["eyes"].values()) + list(k["shut"].values()) + list(k["mouths"].values())
    if b: objs += list(b["eyes"].values()) + list(b["shut"].values()) + list(b["mouths"].values())
    K.finalize_switches(objs)


# ------------------------------------------------------------------ shot
def S01(P, N):  # hook: kawan kuning muncul depan menara
    K.street(P, towers=True)
    _, b = chars(P, kid=False, bscale=1.0)
    for f, t in frames(N):
        u = ease(t / 0.45)
        z = lerp(-1.6, 0.13, u) + (0.25 * math.sin(min(1, (t - 0.45) / 0.35) * PI) if t > 0.45 else 0)
        K.buddy_pose(b, f, t, "surprise" if t < 0.8 else "wave", base=(0, 2.6, z))
    K.camera_rig([(1, (0.25, -0.6, 1.0), (0, 2.6, 0.95), 38), (N, (0.1, 0.3, 1.05), (0, 2.6, 1.0), 40)], fstop=1.6)
    return {"bud": b["root"]}


def S02(P, N):
    K.street(P, towers=True)
    k, b = chars(P, bscale=0.7)
    for f, t in frames(N):
        K.buddy_pose(b, f, t, "hop", base=(0.9, 2.5, 0.13))
        K.kid_pose(k, f, t, "wave", base=(-0.8, 2.7, 0.13), rotz=0.15)
    K.camera_rig([(1, (-2.4, -3.4, 1.4), (0, 2.6, 2.0), 30), (N, (1.2, -3.6, 1.6), (0, 2.6, 2.1), 32)], fstop=2.8)
    return {"bud": b["root"], "kid": k["head"]}


def bed_kids(P, N, night, mode):
    room = K.bedroom(P, night=night)
    k, b = chars(P, bscale=0.6)
    blanket = bpy.data.objects["blanket"]
    if mode in ("lie", "sleep"):
        blanket.location = (0, 1.4, 1.72); blanket.scale = (1, 0.9, 1)
    return room, k, b


def S03(P, N):  # duduk atas katil, senyum
    room, k, b = bed_kids(P, N, True, "sit")
    for f, t in frames(N):
        K.kid_pose(k, f, t, "sitplay", base=(-0.8, 2.6, 0.78), rotz=0.1)
        K.buddy_pose(b, f, t, "hop", base=(0.9, 2.3, 1.25), amp=0.6)
    K.camera_rig([(1, (1.0, -4.6, 3.9), (0, 2.5, 2.1), 32), (N, (0.4, -3.4, 3.4), (0, 2.5, 2.1), 34)], fstop=2.4)
    return {"kid": k["head"], "bud": b["root"]}


def S04(P, N):  # baring bawah selimut, mata buka (atas)
    room, k, b = bed_kids(P, N, True, "lie")
    for f, t in frames(N):
        K.kid_pose(k, f, t, "lie", base=(-0.7, 1.55, 1.45), rotx=-PI / 2, look=(0.15 * math.sin(t * 2), 0))
        K.buddy_pose(b, f, t, "idle", base=(0.75, 3.2, 1.55), rotx=-PI / 2)
    K.camera_rig([(1, (0.1, 2.2, 7.4), (0.0, 3.6, 1.5), 34), (N, (0.0, 2.8, 6.2), (0.0, 3.7, 1.5), 36)], fstop=2.0)
    return {"kid": k["head"], "bud": b["root"]}


def S05(P, N):  # malam: lompat atas katil
    room, k, b = bed_kids(P, N, True, "jump")
    for f, t in frames(N):
        K.kid_pose(k, f, t, "jump", base=(-0.6, 2.5, 1.25), rotz=0.2, mouth="laugh")
        K.buddy_pose(b, f, t + 0.2, "hop", base=(1.0, 2.1, 1.25), amp=1.2)
    K.camera_rig([(1, (3.0, -4.8, 1.5), (0, 2.4, 2.6), 26), (N, (1.6, -4.2, 2.0), (0, 2.4, 2.6), 28)], fstop=2.4)
    K.shake(bpy.context.scene.camera, 1, N, 0.015)
    return {"kid": k["head"], "bud": b["root"]}


def S06(P, N):  # tidur nyenyak, dekat
    room, k, b = bed_kids(P, N, True, "sleep")
    for f, t in frames(N):
        K.kid_pose(k, f, t, "lie", base=(-0.7, 1.55, 1.45), rotx=-PI / 2, eyes="sleep", mouth="o")
        K.buddy_pose(b, f, t, "sleep", base=(0.75, 3.2, 1.55), rotx=-PI / 2)
    K.camera_rig([(1, (0.9, 2.2, 5.2), (0.0, 3.8, 1.5), 40), (N, (0.5, 2.9, 4.2), (-0.1, 3.9, 1.5), 45)], fstop=1.8)
    return {"kid": k["head"], "bud": b["root"]}


def S07(P, N):  # pagi: jam loceng berbunyi
    room = K.bedroom(P, night=False)
    k, b = chars(P, bscale=0.6)
    clock = room["clock"]
    for f, t in frames(N):
        kf(clock, "rotation_euler", f, (0, 0.12 * math.sin(t * 45), 0.05 * math.sin(t * 30)))
        kf(clock, "location", f, (2.85, 4.1, 1.75 + 0.03 * abs(math.sin(t * 40))))
        K.kid_pose(k, f, t, "yawn" if t < 1.0 else "stand", base=(-0.6, 2.6, 1.25), rotz=0.25)
        K.buddy_pose(b, f, t, "surprise", base=(0.9, 2.6, 1.25))
    K.camera_rig([(1, (4.6, 1.6, 2.0), (2.85, 4.1, 1.8), 45), (N, (4.0, 2.5, 1.95), (2.85, 4.1, 1.8), 52)], fstop=2.0)
    return {"clock": clock}


def ride(P, N, sunset=False, cam="side"):
    K.street(P, sunset=sunset)
    bike = T.bicycle(P, (0, -0.8, 0)); B = bike["root"]; B.scale = (1.3,) * 3
    k, b = chars(P, bscale=0.45)
    v = 2.2
    for f, t in frames(N):
        x = -3 + v * t
        kf(B, "location", f, (x, -0.8, 0.0))
        for w in bike["wheels"]: kf(w, "rotation_euler", f, (0, v * t / (0.42 * 1.3), 0))
        K.kid_pose(k, f, t, "ride", base=(x - 0.45, -0.8, 0.9), rotz=PI / 2)
        K.buddy_pose(b, f, t, "wave" if int(t * 2) % 3 == 0 else "idle", base=(x + 0.86, -0.8, 1.42), rotz=PI / 2 - 0.5)
    return bike, k, b, v


def S08(P, N):  # kayuh ke sekolah (tracking sisi)
    bike, k, b, v = ride(P, N)
    x0, x1 = -3, -3 + v * (N - 1) / FPS
    K.camera_rig([(1, (x0 + 0.8, -4.3, 2.0), (x0 + 0.2, -0.8, 1.55), 20), (N, (x1 + 0.4, -4.2, 1.9), (x1 + 0.1, -0.8, 1.55), 21)], fstop=2.2)
    return {"kid": k["head"], "bud": b["root"]}


def S09(P, N):  # rendah, dekat roda & bakul
    bike, k, b, v = ride(P, N)
    x0, x1 = -3, -3 + v * (N - 1) / FPS
    K.camera_rig([(1, (x0 + 2.4, -3.2, 0.55), (x0 + 0.9, -0.8, 1.6), 24), (N, (x1 + 2.0, -2.9, 0.7), (x1 + 0.9, -0.8, 1.7), 26)], fstop=1.8)
    return {"bud": b["root"]}


def S10(P, N):  # depan sekolah, crane naik ke papan tanda
    K.school_front(P)
    k, b = chars(P, bscale=0.6)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "wave", base=(-0.6, 2.0, 0.03), rotz=0.1)
        K.buddy_pose(b, f, t, "hop", base=(0.8, 1.7, 0.03))
    K.camera_rig([(1, (0.4, -5.6, 0.9), (0, 2.0, 1.9), 28), (N, (0.0, -6.6, 2.4), (0, 4.5, 3.0), 26)], fstop=2.6)
    return {"kid": k["head"]}


def S11(P, N):  # kelas: main blok
    K.classroom(P)
    k, b = chars(P, bscale=0.55)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "sitplay", base=(-1.0, 1.75, -0.02))
        K.buddy_pose(b, f, t, "hop", base=(0.55, 0.55, 1.12), amp=0.6)
    K.camera_rig([(1, (1.6, -4.4, 3.7), (-0.3, 1.2, 1.7), 33), (N, (0.5, -3.8, 3.4), (-0.3, 1.2, 1.7), 35)], fstop=2.2)
    return {"kid": k["head"], "bud": b["root"]}


def S12(P, N):  # belajar: angkat tangan, papan ABC
    K.classroom(P)
    k, b = chars(P, bscale=0.55)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "wave" if t > 0.4 else "stand", base=(-1.0, 1.0, 0.0), rotz=PI - 0.35)
        K.buddy_pose(b, f, t, "cheer", base=(0.4, 0.55, 1.12), rotz=PI - 0.2)
    K.camera_rig([(1, (3.4, -3.6, 3.0), (-0.4, 2.4, 2.3), 28), (N, (2.8, -3.0, 3.2), (-0.5, 3.0, 2.6), 30)], fstop=2.8)
    return {"kid": k["head"]}


def S13(P, N):  # peluk — kawan baik
    K.bedroom(P, night=False)
    k, b = chars(P, bscale=0.7)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "hug", base=(0, -1.6, 0.0), mouth="smile", eyes="shut" if t > 0.8 else "open")
        K.buddy_pose(b, f, t, "idle", base=(0, -2.15, 0.85 + 0.03 * math.sin(t * 3)), mouth="laugh", eyes="shut" if t > 0.6 else "open")
    K.camera_rig([(1, (-2.2, -6.2, 2.3), (0, -1.7, 1.75), 45), (N, (1.6, -6.0, 2.1), (0, -1.7, 1.75), 50)], fstop=1.8)
    return {"kid": k["head"], "bud": b["root"]}


def dine(P, N):
    items = K.dining(P)
    k, b = chars(P, bscale=0.55)
    return items, k, b


def S14(P, N):  # meja makan (luas)
    items, k, b = dine(P, N)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "eat", base=(-0.95, 2.3, 0.24))
        K.buddy_pose(b, f, t, "eat", base=(0.7, 1.75, 1.47), rotz=0.2)
    K.camera_rig([(1, (0.8, -5.2, 3.4), (0, 1.3, 1.9), 30), (N, (0.1, -4.2, 3.0), (0, 1.3, 1.9), 32)], fstop=2.4)
    return {"kid": k["head"], "bud": b["root"]}


def S15(P, N):  # dekat: makan banyak-banyak, rack focus
    items, k, b = dine(P, N)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "eat", base=(-0.95, 2.3, 0.24))
        K.buddy_pose(b, f, t, "eat", base=(0.7, 1.75, 1.47), rotz=0.2)
    m = N // 2
    K.camera_rig([(1, (1.2, -1.6, 2.5), (0.7, 1.75, 1.95), 55), (m, (0.9, -1.7, 2.6), (0.7, 1.75, 1.95), 55),
                  (N, (0.6, -2.0, 2.6), (-0.95, 2.3, 2.6), 50)], fstop=1.6)
    return {"bud": b["root"], "kid": k["head"]}


def S16(P, N):  # rak menu: grid 2x3
    anchors = K.menu_shelf(P)
    K.camera_rig([(1, (0.4, -7.4, 2.7), (0, 0.4, 2.55), 32), (N, (-0.3, -6.6, 2.6), (0, 0.4, 2.55), 33)], fstop=4.0)
    return {k: v for k, v in anchors.items()}


def S17(P, N):  # mi disedut
    items, k, b = dine(P, N)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "laugh" if t > 0.8 else "eat", base=(-0.95, 2.3, 0.24))
        K.buddy_pose(b, f, t, "eat", base=(0.65, 0.55, 1.47), rotz=0.5)
    K.camera_rig([(1, (2.2, -1.6, 2.1), (0.9, 0.3, 1.75), 50), (N, (1.8, -1.2, 2.0), (0.9, 0.3, 1.75), 58)], fstop=1.6)
    return {"bud": b["root"]}


def S18(P, N):  # rak menu lagi -> tolak ke aiskrim
    anchors = K.menu_shelf(P)
    K.camera_rig([(1, (1.6, -7.2, 3.1), (0.1, 0.4, 2.4), 31), (round(N * 0.45), (1.2, -6.6, 2.6), (0.2, 0.4, 2.0), 32),
                  (N, (1.0, -2.6, 1.75), (1.0, 0.4, 1.55), 34)], fstop=3.0)
    return {k: v for k, v in anchors.items()}


def S19(P, N):  # balik rumah, senja
    bike, k, b, v = ride(P, N, sunset=True)
    x0, x1 = -3, -3 + v * (N - 1) / FPS
    K.camera_rig([(1, (x0 + 5.5, -5.0, 1.6), (x0 + 0.3, -0.8, 1.6), 32), (N, (x1 + 4.0, -4.4, 1.9), (x1 + 0.3, -0.8, 1.6), 34)], fstop=2.2)
    return {"kid": k["head"]}


def S20(P, N):  # gelongsor
    pg = K.playground(P)
    k, b = chars(P, bscale=0.6)
    sl = pg["slide"].location
    for f, t in frames(N):
        u = ease(min(1, max(0, (t - 0.3) / 1.4)))
        y = lerp(1.6, -2.3, u); z = lerp(3.42, 0.32, u)
        K.buddy_pose(b, f, t, "cheer" if 0 < u < 1 else "hop", base=(sl.x, sl.y + y, z), rotx=-0.72 * (0 < u < 1))
        K.kid_pose(k, f, t, "jump" if t > 1.6 else "stand", base=(sl.x + 2.6, sl.y - 2.2, 0.03), rotz=0.9, mouth="laugh")
    K.camera_rig([(1, (-0.6, -7.4, 1.8), (-1.2, 0.4, 1.9), 28), (N, (-1.4, -6.4, 1.3), (-1.0, -0.8, 1.1), 28)], fstop=2.2)
    return {"bud": b["root"], "kid": k["head"]}


def S21(P, N):  # buaian
    pg = K.playground(P)
    k, b = chars(P, bscale=0.45)
    seat = pg["seat"]; pv = seat.matrix_world.translation.copy() if False else (2.6, 1.0, 4.2)
    for f, t in frames(N):
        th = 0.5 * math.sin(t * 2.6)
        kf(seat, "rotation_euler", f, (th, 0, 0))
        sx = (pv[0], pv[1] + 3.3 * math.sin(th), pv[2] - 3.3 * math.cos(th))
        K.kid_pose(k, f, t, "swing", base=(sx[0], sx[1], sx[2] - 0.6), rotx=th, mouth="laugh" if th < 0 else "smile")
        K.buddy_pose(b, f, t, "cheer", base=(sx[0] + 0.05, sx[1] - 0.55, sx[2] + 0.02), rotx=th)
    K.camera_rig([(1, (2.6, -6.8, 1.0), (2.6, 1.0, 1.9), 30), (N, (3.6, -6.2, 0.8), (2.6, 1.0, 2.0), 32)], fstop=2.2)
    return {"kid": k["head"]}


def S22(P, N):  # happy!
    K.playground(P)
    k, b = chars(P, bscale=0.7)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "laugh", base=(-0.5, -1.0, 0.03), rotz=0.15)
        K.buddy_pose(b, f, t + 0.15, "hop", base=(0.9, -1.3, 0.03), amp=1.1, mouth="laugh")
    K.camera_rig([(1, (-1.6, -5.4, 0.8), (0, -1.0, 1.9), 30), (N, (1.4, -5.0, 0.9), (0, -1.0, 2.0), 30)], fstop=2.2)
    return {"kid": k["head"], "bud": b["root"]}


def S23(P, N):  # ruang tamu malam: main blok, menguap
    K.livingroom(P)
    k, b = chars(P, bscale=0.55)
    for f, t in frames(N):
        K.kid_pose(k, f, t, "yawn" if t > 1.6 else "sitplay", base=(-0.4, 0.4, -0.65))
        K.buddy_pose(b, f, t, "sleep" if t > 1.8 else "idle", base=(0.9, 0.1, 0.03))
    K.camera_rig([(1, (1.6, -5.6, 2.4), (0, 0.4, 1.2), 32), (N, (0.8, -4.6, 2.1), (0, 0.4, 1.2), 35)], fstop=2.0)
    return {"kid": k["head"]}


def S24(P, N):  # tidur sampai pagi — kamera naik & jauh
    room, k, b = bed_kids(P, N, True, "sleep")
    for f, t in frames(N):
        K.kid_pose(k, f, t, "lie", base=(-0.7, 1.55, 1.45), rotx=-PI / 2, eyes="sleep", mouth="smile")
        K.buddy_pose(b, f, t, "sleep", base=(0.75, 3.2, 1.55), rotx=-PI / 2)
    K.camera_rig([(1, (0.3, 3.0, 4.2), (0.0, 3.8, 1.5), 45), (N, (-0.8, 0.2, 7.8), (0.0, 3.4, 1.4), 32)], fstop=2.4)
    return {"kid": k["head"], "bud": b["root"]}


def PORTRAIT(P, N):  # gambar kad pelajar
    T.rbox("backdrop", (0, 3, 2), (10, 0.2, 8), K.M("pbg", (0.86, 0.92, 0.97), 0.9), bev=0.01)
    k = T.kid(P)
    K.kid_pose(k, 1, 0.0, "stand", base=(0, 0, 0), mouth="smile")
    K.light_day(1.0); K.area((-2, -5, 3.5), (0, 0, 2.0), 300, 3); K.area((3, -4, 3), (0, 0, 2.0), 150, 3, (0.9, 0.95, 1))
    K.camera_rig([(1, (0, -5.5, 2.0), (0, 0, 1.85), 85)], fstop=8)
    return {}


# ------------------------------------------------------------------ main
def run(sid, out, w, h, spp):
    d = os.path.join(out, sid)
    if os.environ.get("SKIP_DONE") and os.path.isdir(d) and len(os.listdir(d)) >= nframes(sid) and os.path.exists(os.path.join(out, f"{sid}.json")):
        print(f"[{sid}] sudah ada, langkau", flush=True); return
    T.reset(); K._M.clear(); P = T.palette(os.path.join(HERE, "..", "..", "..", "tools", "blender", "tex"))
    N = nframes(sid)
    anchors = globals()[sid](P, N)
    for o in bpy.data.objects:  # tukar mulut/mata serta-merta
        if o.name.split(".")[0] in ("eye-1", "eye1", "shut-1", "shut1", "mouth_o", "mouth_smile", "mouth_laugh",
                                     "beye-1", "beye1", "bshut-1", "bshut1", "bmouth_smile", "bmouth_laugh"):
            K.constant_interp(o)
    d = os.path.join(out, sid); os.makedirs(d, exist_ok=True)
    K.render_setup(w, h, spp, os.path.join(d, "####"), 1, N)
    if os.environ.get("REAL", "1") != "0":
        import realism; realism.apply(bpy.context.scene, sid)
    if anchors: K.export_anchors(os.path.join(out, f"{sid}.json"), anchors, 1, N)
    t0 = time.time()
    if os.environ.get("STILL"):
        fr = N // 2 if os.environ["STILL"] == "mid" else int(os.environ["STILL"]); bpy.context.scene.frame_set(fr)
        bpy.context.scene.render.filepath = os.path.join(out, f"{sid}_still.jpg"); bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    print(f"[{sid}] {N} frames {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out, w, h, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    ids = [s for s, _, _ in SHOTS] if a[4:] == ["all"] else a[4:]
    for sid in ids: run(sid, out, w, h, spp)
