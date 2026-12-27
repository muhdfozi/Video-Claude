"""Kit untuk projek raysha-mg: set (bilik, jalan, sekolah, kelas, meja makan, rak menu,
taman permainan), pose watak, kamera, dan eksport titik sauh (anchor) untuk overlay 2D."""
import bpy, math, json, os, random
from mathutils import Vector
import toy3d as T

FPS = 24


# ------------------------------------------------------------------ util animasi
def kf(obj, path, f, val, idx=None):
    setattr_path(obj, path, val)
    obj.keyframe_insert(data_path=path, frame=f, index=-1 if idx is None else idx)


def setattr_path(obj, path, val):
    cur = getattr(obj, path)
    try:
        for i, v in enumerate(val): cur[i] = v
    except TypeError:
        setattr(obj, path, val)


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, t): return a + (b - a) * t


def vlerp(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))


def show(e, on, f):
    kf(e, "scale", f, (1, 1, 1) if on else (0, 0, 0))
    for fc in (e.animation_data.action.fcurves if e.animation_data and hasattr(e.animation_data.action, "fcurves") else []):
        pass


def constant_interp(obj):
    """Jadikan semua keyframe skala (tukar mulut/mata) bertukar serta-merta."""
    ad = obj.animation_data
    if not ad or not ad.action: return
    try:
        curves = ad.action.fcurves
    except AttributeError:  # Blender 5 'layered actions'
        curves = [c for l in ad.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in curves:
        for p in c.keyframe_points: p.interpolation = 'CONSTANT'


# ------------------------------------------------------------------ pose watak
def kid_pose(k, f, t, pose="stand", base=(0, 0, 0), rotz=0.0, rotx=0.0, mouth="smile", eyes="open", look=(0, 0), amp=1.0):
    R, body, head = k["root"], k["body"], k["head"]
    L, A = k["legs"], k["arms"]
    z = 0.0; bodyz = 0.62; bx = 0.0
    legs = {-1: 0.0, 1: 0.0}; arms = {-1: (0.0, 0.15), 1: (0.0, 0.15)}  # (forward θ, outward a)
    hx, hy, hz = 0.0, 0.0, 0.0
    br = 0.03 * math.sin(t * 2.2)  # nafas
    if pose == "stand":
        hz = 0.08 * math.sin(t * 1.3) + look[0]; hx = look[1]
    elif pose == "wave":
        arms[-1] = (-0.2, 2.35 + 0.35 * math.sin(t * 9)); hy = 0.1 * math.sin(t * 2)
    elif pose == "jump":
        ph = (t * 2.4) % 1.0; z = 0.55 * amp * math.sin(ph * math.pi)
        a = 2.5 if z > 0.15 else 1.2
        arms[-1] = (0, a); arms[1] = (0, a); legs = {-1: -0.4 * (z > 0.15), 1: -0.6 * (z > 0.15)}
        hx = -0.1
    elif pose in ("sit", "ride", "eat", "swing", "sitplay"):
        legs = {-1: -1.45, 1: -1.45}; bodyz = 0.62
        if pose == "ride":
            p = t * 7.0; legs = {-1: -1.2 + 0.35 * math.sin(p), 1: -1.2 - 0.35 * math.sin(p)}
            arms[-1] = (-1.15, 0.05); arms[1] = (-1.15, 0.05); hx = -0.08; bx = 0.06
        elif pose == "eat":
            c = 0.5 - 0.5 * math.cos(t * 5.0)
            arms[1] = (lerp(-0.7, -2.1, c), lerp(0.1, -0.25, c)); arms[-1] = (-0.6, 0.1)
            mouth = "o" if c > 0.6 else "smile"; hx = 0.08 * c
        elif pose == "swing":
            arms[-1] = (-2.7, 0.1); arms[1] = (-2.7, 0.1)
            legs = {-1: -1.45 - 0.35 * math.sin(t * 3.2), 1: -1.45 - 0.35 * math.sin(t * 3.2)}
        elif pose == "sitplay":
            arms[-1] = (-0.9 + 0.25 * math.sin(t * 6), 0.2); arms[1] = (-0.9 - 0.25 * math.sin(t * 6), 0.2)
            hx = 0.15; hz = 0.1 * math.sin(t * 1.5)
    elif pose == "lie":
        legs = {-1: 0.0, 1: 0.0}; arms[-1] = (0, 0.5); arms[1] = (0, 0.5)
        hz = look[0]
    elif pose == "hug":
        arms[-1] = (-1.25, -0.35); arms[1] = (-1.25, -0.35); hy = 0.18; hz = 0.1
    elif pose == "laugh":
        arms[-1] = (0, 2.6 + 0.2 * math.sin(t * 10)); arms[1] = (0, 2.6 + 0.2 * math.cos(t * 10))
        z = 0.35 * abs(math.sin(t * 6.0)); hx = -0.15; hy = 0.12 * math.sin(t * 8)
        mouth = "laugh"; eyes = "shut"
    elif pose == "yawn":
        arms[-1] = (0, 2.9); arms[1] = (0, 2.9); mouth = "laugh"; eyes = "shut"; hx = -0.25
    kf(R, "location", f, (base[0], base[1], base[2] + z))
    kf(R, "rotation_euler", f, (rotx, 0, rotz))
    kf(body, "location", f, (bx, 0, bodyz + br * 0.3))
    for s in (-1, 1):
        kf(L[s], "rotation_euler", f, (legs[s], 0, 0))
        th, a = arms[s]
        kf(A[s], "rotation_euler", f, (th, -s * a if s == 1 else a, 0))
    kf(head, "rotation_euler", f, (hx, hy, hz))
    face(k, f, t, mouth, eyes)


def face(k, f, t, mouth="smile", eyes="open"):
    blink = ((t + 1.3) % 2.7) < 0.1
    closed = eyes == "shut" or eyes == "sleep"
    for s in (-1, 1):
        e = k["eyes"][s]
        kf(e, "scale", f, (1, 1, 0.12 if (blink and not closed) else (0 if closed else 1)))
        kf(k["shut"][s], "scale", f, (1, 1, 1) if closed else (0, 0, 0))
    for name, m in k["mouths"].items():
        kf(m, "scale", f, (1, 1, 1) if name == mouth else (0, 0, 0))


def buddy_pose(b, f, t, pose="idle", base=(0, 0, 0), rotz=0.0, rotx=0.0, mouth="smile", eyes="open", amp=1.0):
    R, B = b["root"], b["body"]
    z = 0.0; sq = 1.0; arms = {-1: 0.6, 1: 0.6}; ry = 0.0
    if pose == "idle":
        sq = 1 + 0.03 * math.sin(t * 3); ry = 0.06 * math.sin(t * 1.7)
    elif pose == "hop":
        ph = (t * 2.6) % 1.0; z = 0.45 * amp * math.sin(ph * math.pi)
        sq = 1.12 if z > 0.1 else 0.88 if ph < 0.08 or ph > 0.92 else 1.0
        arms = {-1: 2.2 if z > 0.1 else 1.0, 1: 2.2 if z > 0.1 else 1.0}
    elif pose == "wave":
        arms[1] = 2.4 + 0.4 * math.sin(t * 10); ry = 0.08 * math.sin(t * 2)
    elif pose == "cheer":
        arms = {-1: 2.6 + 0.3 * math.sin(t * 10), 1: 2.6 + 0.3 * math.cos(t * 10)}
        z = 0.2 * abs(math.sin(t * 6)); mouth = "laugh"
    elif pose == "eat":
        c = 0.5 - 0.5 * math.cos(t * 6.0); arms = {-1: 1.4 * c + 0.4, 1: 1.4 * c + 0.4}
        mouth = "laugh" if c > 0.5 else "smile"; sq = 1 + 0.05 * c
    elif pose == "sleep":
        sq = 1 + 0.04 * math.sin(t * 2); eyes = "shut"
    elif pose == "surprise":
        arms = {-1: 2.0, 1: 2.0}; mouth = "laugh"; sq = 1.05
    kf(R, "location", f, (base[0], base[1], base[2] + z))
    kf(R, "rotation_euler", f, (rotx, ry, rotz))
    kf(B, "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
    for s in (-1, 1):
        kf(b["arms"][s], "rotation_euler", f, (0.4, -s * arms[s] if s == 1 else arms[s], 0))
    blink = ((t + 0.7) % 3.1) < 0.1
    closed = eyes in ("shut", "sleep")
    for s in (-1, 1):
        kf(b["eyes"][s], "scale", f, (1, 1, 0.12 if (blink and not closed) else (0 if closed else 1)))
        kf(b["shut"][s], "scale", f, (1, 1, 1) if closed else (0, 0, 0))
    for name, m in b["mouths"].items():
        kf(m, "scale", f, (1, 1, 1) if name == mouth else (0, 0, 0))


def finalize_switches(objs):
    for o in objs: constant_interp(o)


# ------------------------------------------------------------------ kamera
def camera_rig(keys, fstop=2.2):
    """keys: [(frame, loc, target, lens)] — interpolasi licin (ease in/out)."""
    sc = bpy.context.scene
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    tgt = T.empty("camtarget")
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = fstop
    cam.data.sensor_width = 36
    for (f, loc, target, lens) in keys:
        kf(cam, "location", f, loc); kf(tgt, "location", f, target)
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    return cam, tgt


def shake(cam, f0, f1, amp=0.02, seed=1):
    rnd = random.Random(seed)
    for f in range(f0, f1 + 1, 2):
        cam.delta_location = (rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        cam.keyframe_insert("delta_location", frame=f)


# ------------------------------------------------------------------ anchors untuk overlay 2D
def export_anchors(path, objs, f0, f1):
    """objs: {alias: object}. Simpan kedudukan skrin (0..1, y dari atas) setiap frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; cam = sc.camera; out = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); row = {}
        for a, o in objs.items():
            v = world_to_camera_view(sc, cam, o.matrix_world.translation)
            row[a] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
        out[f] = row
    json.dump(out, open(path, "w"))


# ------------------------------------------------------------------ bahan tambahan
_M = {}
def M(name, col, rough=0.5, **kw):
    if name not in _M: _M[name] = T.mat(name, col, rough, **kw)
    return _M[name]


def text3d(body, loc, size, m, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.02, font=None, align='CENTER'):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_B = os.path.join(ROOT, "assets", "fonts", "Bangers-Regular.ttf")
FONT_S = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ------------------------------------------------------------------ cahaya
def light_day(sun=2.0, warm=(1, 0.95, 0.88)):
    T.world_sky(top=(0.3, 0.6, 1.0), bottom=(0.88, 0.94, 1.0), strength=0.9)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), math.radians(10), math.radians(-30)))
    s = bpy.context.object; s.data.energy = sun; s.data.angle = math.radians(6); s.data.color = warm
    return s


def light_sunset():
    T.world_sky(top=(0.45, 0.4, 0.8), bottom=(1.0, 0.7, 0.45), strength=0.8)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(78), 0, math.radians(-60)))
    s = bpy.context.object; s.data.energy = 2.6; s.data.color = (1.0, 0.6, 0.35); s.data.angle = math.radians(4)


def light_night():
    T.world_sky(top=(0.03, 0.05, 0.16), bottom=(0.08, 0.1, 0.25), strength=0.6)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30)))
    s = bpy.context.object; s.data.energy = 0.35; s.data.color = (0.6, 0.7, 1.0)


def area(loc, target, energy, size=2.0, color=(1, 0.92, 0.85)):
    bpy.ops.object.light_add(type='AREA', location=loc); a = bpy.context.object
    a.data.energy = energy; a.data.size = size; a.data.color = color; T.look_at(a, target)
    return a


def point(loc, energy, color=(1, 0.75, 0.45), r=0.2):
    bpy.ops.object.light_add(type='POINT', location=loc); p = bpy.context.object
    p.data.energy = energy; p.data.color = color; p.data.shadow_soft_size = r
    return p


# ------------------------------------------------------------------ set: bilik tidur
def bedroom(P, night=False):
    wall = M("wallpink", (0.98, 0.84, 0.86), 0.9)
    floor = M("floorwood", (0.78, 0.58, 0.4), 0.55)
    T.rbox("floor", (0, 0, -0.1), (16, 16, 0.2), floor, bev=0.02)
    T.rbox("wallB", (0, 6, 3.5), (16, 0.3, 7.2), wall, bev=0.02)
    T.rbox("wallL", (-6.5, 0, 3.5), (0.3, 16, 7.2), wall, bev=0.02)
    T.rbox("skirting", (0, 5.82, 0.15), (16, 0.08, 0.3), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.02)
    # rug
    T.cyl("rug", (0, -2.2, 0.01), 2.6, 0.04, M("rug", (0.6, 0.82, 0.95), 0.9, sheen=0.6), verts=64)
    # katil
    wood = M("bedwood", (0.95, 0.95, 0.97), 0.35, coat=0.3)
    T.rbox("bedframe", (0, 2.6, 0.45), (4.2, 5.6, 0.7), wood, bev=0.12)
    T.rbox("headboard", (0, 5.35, 1.8), (4.4, 0.35, 3.0), M("headbd", (1.0, 0.72, 0.8), 0.6, sheen=0.5), bev=0.35)
    T.rbox("mattress", (0, 2.5, 1.0), (4.0, 5.2, 0.5), M("sheet", (1, 0.98, 0.96), 0.85, sheen=0.4), bev=0.18)
    for x in (-0.95, 0.95):
        T.subsurf(T.rbox("pillow", (x, 4.45, 1.38), (1.6, 0.95, 0.35), M("pillow", (1, 1, 1), 0.8, sheen=0.5), bev=0.15), 2)
    # selimut (corak bintang = warna kuning lembut)
    blanket = T.rbox("blanket", (0, 1.6, 1.3), (4.15, 3.4, 0.16), M("blanket", (1.0, 0.62, 0.72), 0.85, sheen=0.6), bev=0.07)
    T.subsurf(blanket, 2)
    # meja sisi + lampu + jam loceng
    T.rbox("nightstand", (3.2, 4.4, 0.7), (1.4, 1.2, 1.4), wood, bev=0.08)
    T.cyl("lampbase", (3.4, 4.5, 1.5), 0.15, 0.2, M("gold", (0.9, 0.7, 0.3), 0.25))
    T.tube("lamppole", (3.4, 4.5, 1.5), (3.4, 4.5, 2.3), 0.03, M("gold", (0.9, 0.7, 0.3), 0.25))
    shade = T.cyl("lampshade", (3.4, 4.5, 2.45), 0.35, 0.45, M("shade", (1, 0.95, 0.85), 0.6, emit=1.5 if night else 0.0))
    clock = T.empty("clock", (2.85, 4.1, 1.75))
    T.cyl("clockbody", (0, 0, 0), 0.32, 0.18, M("clockred", (0.95, 0.25, 0.25), 0.3, coat=0.6), clock, rot=(math.pi / 2, 0, 0))
    T.cyl("clockface", (0, -0.1, 0), 0.26, 0.02, M("white", (0.97, 0.97, 0.97), 0.4), clock, rot=(math.pi / 2, 0, 0))
    T.tube("hand1", (0, -0.12, 0), (0, -0.12, 0.18), 0.015, P["tyre"], clock)
    T.tube("hand2", (0, -0.12, 0), (0.12, -0.12, 0), 0.015, P["tyre"], clock)
    for s in (-1, 1):
        T.sphere("bell", (s * 0.22, 0, 0.32), (0.13, 0.13, 0.1), M("gold", (0.9, 0.7, 0.3), 0.25), clock)
        T.tube("clockleg", (s * 0.15, 0, -0.25), (s * 0.22, 0, -0.38), 0.02, P["tyre"], clock)
    # tingkap di dinding belakang (siang: langit, malam: bulan)
    win = M("winsky", (0.08, 0.12, 0.35) if night else (0.6, 0.85, 1.0), 0.5, emit=1.2 if night else 2.0)
    T.rbox("windowframe", (-3.6, 5.84, 4.2), (2.6, 0.2, 2.6), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.06)
    T.rbox("windowglass", (-3.6, 5.78, 4.2), (2.2, 0.1, 2.2), win, bev=0.01)
    T.rbox("winbar1", (-3.6, 5.72, 4.2), (0.08, 0.06, 2.2), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.01)
    T.rbox("winbar2", (-3.6, 5.72, 4.2), (2.2, 0.06, 0.08), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.01)
    if night:
        T.sphere("moon", (-3.1, 5.7, 4.7), (0.3, 0.05, 0.3), M("moon", (1, 0.95, 0.7), 0.5, emit=6.0))
    # rak & mainan di dinding
    T.rbox("shelf", (2.8, 5.7, 4.5), (2.4, 0.5, 0.12), wood, bev=0.03)
    for i, c in enumerate([(0.95, 0.4, 0.5), (0.4, 0.7, 0.95), (0.6, 0.85, 0.4)]):
        T.rbox("book", (2.1 + i * 0.35, 5.7, 4.9), (0.25, 0.4, 0.7), M(f"book{i}", c, 0.5), bev=0.03)
    T.sphere("toyball", (3.4, 5.6, 4.8), (0.28, 0.28, 0.28), M("ballblue", (0.3, 0.55, 1.0), 0.3, coat=0.5))
    # bintang di dinding
    for (x, z) in [(1.2, 5.6), (-1.6, 6.2), (0.2, 6.5)]:
        T.sphere("wallstar", (x, 5.83, z), (0.18, 0.02, 0.18), M("starY", (1, 0.85, 0.3), 0.4, emit=0.4 if night else 0))
    if night:
        light_night()
        point((3.4, 4.5, 2.45), 260, r=0.3)
        area((0, -6, 6), (0, 2.5, 1.2), 260, 4, (0.7, 0.76, 1.0))
        area((-2.5, -1, 7), (0, 3.4, 1.6), 260, 3, (1.0, 0.8, 0.62))  # cahaya lampu hangat ke muka
    else:
        light_day(1.2)
        area((-3.6, 4.5, 4.4), (0, 2, 1), 500, 3, (1, 0.97, 0.9))
        area((2, -7, 6), (0, 2, 1), 350, 5)
    return {"mattress_top": 1.25, "clock": clock, "shade": shade}


# ------------------------------------------------------------------ set: jalan kampung/taman
def street(P, sunset=False, towers=False, length=60):
    T.cyl("ground", (0, 0, -0.5), 90, 1, P["grass"], verts=96)
    T.rbox("road", (0, 0, 0.01), (length * 2, 4.2, 0.04), M("asphalt", (0.25, 0.26, 0.29), 0.7), bev=0.01)
    T.rbox("sidewalk", (0, 2.9, 0.06), (length * 2, 1.6, 0.14), M("pave", (0.82, 0.8, 0.76), 0.8), bev=0.02)
    for x in range(-length, length, 4):
        T.rbox("lane", (x, 0, 0.035), (1.8, 0.12, 0.01), M("lanepaint", (0.98, 0.95, 0.85), 0.5), bev=0.002)
    rnd = random.Random(5)
    cols = [(0.98, 0.85, 0.55), (0.65, 0.85, 0.95), (0.95, 0.7, 0.75), (0.75, 0.9, 0.7), (1.0, 0.95, 0.85)]
    roofc = [(0.85, 0.3, 0.25), (0.25, 0.45, 0.7), (0.4, 0.6, 0.35)]
    for i, x in enumerate(range(-length + 6, length, 9)):
        h = T.empty("house", (x + rnd.uniform(-1, 1), 8.5 + rnd.uniform(0, 1.5), 0))
        c = cols[i % len(cols)]
        T.rbox("hwall", (0, 0, 1.9), (5.2, 4.5, 3.8), M(f"hw{i%5}", c, 0.8), h, bev=0.1)
        T.rbox("hdoor", (0.9, -2.26, 1.2), (1.1, 0.1, 2.2), M("door", (0.55, 0.35, 0.2), 0.6), h, bev=0.05)
        T.rbox("hwin", (-1.2, -2.26, 2.2), (1.3, 0.1, 1.1), M("hwin", (0.7, 0.88, 1.0), 0.1, coat=1.0), h, bev=0.03)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.3, depth=2.2, location=(0, 0, 4.9), rotation=(0, 0, math.pi / 4))
        r = bpy.context.object; r.scale = (1.0, 0.85, 1); r.parent = h; r.data.materials.append(M(f"roof{i%3}", roofc[i % 3], 0.6))
        T.rbox("fence", (0, -3.3, 0.45), (5.6, 0.12, 0.9), M("white", (0.97, 0.97, 0.97), 0.4), h, bev=0.03)
    for x in range(-length + 2, length, 7):
        y = -4.5 - rnd.uniform(0, 2)
        T.cyl("trunk", (x, y, 1.2), 0.2, 2.4, P["wood"])
        for (dx, dz, r) in [(0, 3.0, 1.2), (-0.7, 2.5, 0.85), (0.7, 2.6, 0.9)]:
            T.sphere("leaf", (x + dx, y, dz), (r, r, r * 0.95), P["leaf"], seg=20)
    for x in range(-length + 5, length, 11):
        T.cyl("trunk", (x, 6.4, 1.4), 0.2, 2.8, P["wood"])
        T.sphere("leaf", (x, 6.4, 3.4), (1.3, 1.3, 1.2), P["leaf"], seg=20)
    if towers:  # menara berkembar generik + bendera (latar)
        for sx in (-2.2, 2.2):
            t = T.empty("tower", (sx, 40, 0))
            for k, (r, h) in enumerate([(2.2, 22), (1.8, 30), (1.3, 36), (0.6, 42)]):
                T.cyl("tw", (0, 0, h / 2), r, h, M("towerglass", (0.75, 0.82, 0.9), 0.15, coat=0.8), t, verts=16)
            T.tube("spire", (0, 0, 42), (0, 0, 50), 0.12, M("towerglass", (0.75, 0.82, 0.9), 0.15), t)
        T.rbox("bridge", (0, 40, 17), (2.6, 1.0, 0.8), M("towerglass", (0.75, 0.82, 0.9), 0.15), bev=0.1)
        flag_pole((3.2, 4.2, 0))
    if sunset: light_sunset()
    else: light_day(2.0)
    area((0, -12, 8), (0, 0, 1), 900, 8)


def flag_pole(loc):
    x, y, z = loc
    T.tube("pole", (x, y, z), (x, y, z + 6), 0.06, M("chrome", (0.9, 0.9, 0.92), 0.15))
    f = T.empty("flag", (x + 1.3, y, z + 5.2))
    for i in range(14):  # jalur merah putih
        T.rbox("stripe", (0, 0, 0.8 - i * 0.115 - 0.06), (2.6, 0.04, 0.115), M("fred", (0.85, 0.1, 0.15), 0.6) if i % 2 == 0 else M("fwhite", (0.97, 0.97, 0.97), 0.6), f, bev=0.0)
    T.rbox("canton", (-0.65, -0.03, 0.35), (1.3, 0.04, 0.92), M("fblue", (0.05, 0.12, 0.5), 0.6), f, bev=0.0)
    T.sphere("fsun", (-0.5, -0.06, 0.35), (0.22, 0.02, 0.22), M("fyellow", (1, 0.82, 0.1), 0.5), f)
    return f


# ------------------------------------------------------------------ set: sekolah (luar)
def school_front(P):
    T.cyl("ground", (0, 0, -0.5), 80, 1, P["grass"], verts=96)
    T.rbox("yard", (0, 2, 0.01), (16, 10, 0.04), M("pave", (0.82, 0.8, 0.76), 0.8), bev=0.01)
    b = T.empty("school", (0, 9, 0))
    T.rbox("sbody", (0, 0, 2.6), (14, 5, 5.2), M("schoolw", (1.0, 0.93, 0.7), 0.8), b, bev=0.12)
    T.rbox("sroof", (0, 0, 5.5), (15, 6, 0.6), M("schoolroof", (0.25, 0.55, 0.85), 0.5), b, bev=0.12)
    T.rbox("sdoor", (0, -2.55, 1.3), (2.2, 0.15, 2.6), M("sdoor", (0.25, 0.55, 0.85), 0.5), b, bev=0.08)
    for x in (-4.5, -2.6, 2.6, 4.5):
        T.rbox("swin", (x, -2.55, 2.8), (1.4, 0.12, 1.4), M("hwin", (0.7, 0.88, 1.0), 0.1, coat=1.0), b, bev=0.04)
    T.rbox("signboard", (0, -2.7, 4.4), (8.5, 0.15, 1.3), M("signbg", (0.95, 0.35, 0.45), 0.5), b, bev=0.1)
    text3d("TADIKA CERIA", (0, -2.8, 4.35), 0.95, M("white", (0.97, 0.97, 0.97), 0.4), b, font=FONT_B)
    for i, c in enumerate([(1, 0.4, 0.4), (1, 0.8, 0.2), (0.3, 0.8, 0.4), (0.3, 0.6, 1), (0.8, 0.4, 1)]):
        T.sphere("balloon", (-6 + i * 0.4, -2.9, 5.5 + 0.3 * (i % 2)), (0.3, 0.3, 0.38), M(f"bal{i}", c, 0.25, coat=0.8), b)
    for x in (-9, 9):
        T.cyl("trunk", (x, 5, 1.2), 0.2, 2.4, P["wood"]); T.sphere("leaf", (x, 5, 3.2), (1.5, 1.5, 1.4), P["leaf"], seg=20)
    light_day(2.0); area((0, -10, 7), (0, 5, 2), 800, 8)


# ------------------------------------------------------------------ set: kelas
def classroom(P):
    wall = M("wallmint", (0.82, 0.95, 0.88), 0.9)
    T.rbox("floor", (0, 0, -0.1), (16, 16, 0.2), M("floortile", (0.92, 0.88, 0.8), 0.6), bev=0.02)
    T.rbox("wallB", (0, 5, 3.5), (16, 0.3, 7.2), wall, bev=0.02)
    T.rbox("board", (0, 4.8, 3.4), (6.5, 0.15, 2.8), M("chalk", (0.15, 0.35, 0.28), 0.8), bev=0.08)
    T.rbox("boardframe", (0, 4.86, 3.4), (6.8, 0.1, 3.1), M("wood", (0.62, 0.4, 0.22), 0.6), bev=0.05)
    text3d("A B C", (-1.4, 4.7, 3.9), 0.9, M("chalkw", (0.97, 0.97, 0.9), 0.6, emit=0.3), font=FONT_B)
    text3d("1 2 3", (1.6, 4.7, 2.8), 0.8, M("chalky", (1, 0.9, 0.4), 0.6, emit=0.3), font=FONT_B)
    T.sphere("sun_d", (2.3, 4.7, 4.1), (0.35, 0.02, 0.35), M("chalky", (1, 0.9, 0.4), 0.6, emit=0.3))
    # abjad berwarna di dinding
    for i, ch in enumerate("ABCDEF"):
        c = [(1, 0.4, 0.4), (1, 0.75, 0.2), (0.3, 0.8, 0.4), (0.3, 0.6, 1), (0.8, 0.4, 1), (1, 0.5, 0.7)][i]
        T.rbox("tile", (-5.6 + i * 0.9, 4.84, 5.8), (0.75, 0.05, 0.75), M(f"tile{i}", c, 0.5), bev=0.05)
        text3d(ch, (-5.6 + i * 0.9, 4.78, 5.8), 0.55, M("white", (0.97, 0.97, 0.97), 0.4), font=FONT_B)
    desk = M("desk", (1.0, 0.82, 0.45), 0.45, coat=0.3)
    T.rbox("desktop", (0, 0.5, 1.05), (3.6, 1.6, 0.14), desk, bev=0.05)
    for x in (-1.6, 1.6):
        for y in (-0.15, 1.15):
            T.tube("dleg", (x, y, 0), (x, y, 1.0), 0.06, M("chrome", (0.9, 0.9, 0.92), 0.15))
    # blok mainan atas meja
    for i, (x, c) in enumerate([(-0.9, (1, 0.35, 0.35)), (-0.5, (0.3, 0.6, 1)), (-0.7, (1, 0.8, 0.2))]):
        T.rbox("block", (x, 0.3, 1.33 + (0.42 if i == 2 else 0)), (0.4, 0.4, 0.4), M(f"blk{i}", c, 0.4), bev=0.05)
    T.rbox("book", (0.8, 0.4, 1.16), (0.9, 0.65, 0.08), M("bookcov", (0.3, 0.6, 1), 0.5), bev=0.02)
    T.rbox("crayon", (1.3, 0.1, 1.16), (0.5, 0.06, 0.06), M("crayon", (1, 0.3, 0.3), 0.5), bev=0.02)
    for x in (-1.0, 1.0):  # kerusi kecil (belakang meja, menghadap kamera)
        T.rbox("chair", (x, 1.8, 0.55), (1.1, 1.0, 0.12), M("chairb", (0.4, 0.7, 1.0), 0.5), bev=0.05)
        T.rbox("chairback", (x, 2.3, 1.1), (1.1, 0.12, 1.0), M("chairb", (0.4, 0.7, 1.0), 0.5), bev=0.05)
    light_day(1.0)
    area((-4, -4, 6), (0, 1, 1), 650, 4); area((5, -3, 5), (0, 1, 1), 300, 3, (0.9, 0.95, 1.0))
    area((0, 3, 7), (0, 4.8, 3.4), 200, 4)


# ------------------------------------------------------------------ makanan
def food(kind, loc, parent=None, s=1.0):
    e = T.empty(kind, loc, parent); e.scale = (s, s, s)
    if kind == "chicken":
        for i, (x, r) in enumerate([(-0.25, 0.2), (0.25, -0.3)]):
            T.sphere("meat", (x, 0, 0.2), (0.38, 0.24, 0.22), M("fried", (0.72, 0.38, 0.12), 0.5, coat=0.4), e, rot=(0, 0, r))
            T.tube("bone", (x + 0.3 * math.cos(r), 0.3 * math.sin(r), 0.2), (x + 0.55 * math.cos(r), 0.55 * math.sin(r), 0.22), 0.05, M("bone", (0.98, 0.95, 0.88), 0.5), e)
    elif kind == "vegetable":
        for i in range(7):
            a = i * 0.9
            T.tube("stem", (0.25 * math.cos(a), 0.25 * math.sin(a), 0.05), (0.32 * math.cos(a), 0.32 * math.sin(a), 0.3), 0.06, M("vstem", (0.55, 0.8, 0.4), 0.6), e)
            T.sphere("floret", (0.32 * math.cos(a), 0.32 * math.sin(a), 0.38), (0.2, 0.2, 0.17), M("veg", (0.2, 0.6, 0.2), 0.8, sss=0.2), e)
        for i in range(5):
            T.cyl("carrot", (-0.35 + i * 0.18, -0.35, 0.06), 0.08, 0.06, M("carrot", (1.0, 0.5, 0.1), 0.5), e)
    elif kind == "nasi":
        T.sphere("rice", (0, 0, 0.12), (0.5, 0.5, 0.32), M("rice", (0.99, 0.99, 0.97), 0.7, sss=0.2), e)
        rnd = random.Random(2)
        for i in range(30):
            a = rnd.random() * 6.28; r = rnd.random() * 0.42
            T.sphere("grain", (r * math.cos(a), r * math.sin(a), 0.12 + 0.3 * math.sqrt(max(0, 1 - (r / 0.5) ** 2))), (0.05, 0.025, 0.025), M("rice", (0.99, 0.99, 0.97), 0.7), e, rot=(0, 0, a), seg=8)
    elif kind == "noodle":
        T.cyl("bowl", (0, 0, 0.18), 0.55, 0.36, M("bowl", (0.95, 0.4, 0.35), 0.3, coat=0.6), e)
        T.cyl("soup", (0, 0, 0.33), 0.5, 0.04, M("soup", (0.95, 0.75, 0.4), 0.2), e)
        rnd = random.Random(3)
        for i in range(14):
            T.torus("mee", (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0.37), rnd.uniform(0.1, 0.2), 0.025, M("mee", (1, 0.85, 0.35), 0.5), e, rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0))
        T.tube("chop1", (0.3, -0.4, 0.3), (-0.1, 0.5, 1.0), 0.025, M("chopwood", (0.55, 0.34, 0.18), 0.7), e)
        T.tube("chop2", (0.4, -0.35, 0.3), (0.0, 0.55, 1.0), 0.025, M("chopwood", (0.55, 0.34, 0.18), 0.7), e)
    elif kind == "egg":
        T.sphere("white", (0, 0, 0.05), (0.55, 0.45, 0.05), M("eggw", (1, 1, 0.98), 0.4, sss=0.3), e)
        T.sphere("yolk", (0.05, 0, 0.11), (0.2, 0.2, 0.12), M("yolk", (1, 0.65, 0.05), 0.25, coat=0.6), e)
    elif kind == "icecream":
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.05, radius2=0.25, depth=0.7, location=(0, 0, 0.35))
        c = bpy.context.object; c.parent = e; c.data.materials.append(M("cone", (0.85, 0.6, 0.3), 0.7))
        T.sphere("scoop1", (0, 0, 0.78), (0.3, 0.3, 0.26), M("pinkcream", (1, 0.6, 0.75), 0.5, sss=0.2), e)
        T.sphere("scoop2", (0, 0, 1.08), (0.25, 0.25, 0.22), M("vanilla", (1, 0.97, 0.85), 0.5, sss=0.2), e)
        T.sphere("cherry", (0, 0, 1.32), (0.09, 0.09, 0.09), M("cherry", (0.85, 0.05, 0.1), 0.15, coat=1.0), e)
        for i in range(10):
            a = i * 0.63
            T.rbox("sprinkle", (0.2 * math.cos(a), 0.2 * math.sin(a), 0.92 + 0.05 * (i % 3)), (0.06, 0.015, 0.015), M(f"spr{i%3}", [(0.3, 0.6, 1), (1, 0.85, 0.2), (0.4, 0.85, 0.4)][i % 3], 0.4), e, bev=0.005, rot=(0, 0, a))
    return e


def plate(loc, parent=None, r=0.75):
    T.cyl("plate", loc, r, 0.06, M("plate", (0.98, 0.98, 0.98), 0.2, coat=0.6), parent, verts=48)
    T.torus("platerim", (loc[0], loc[1], loc[2] + 0.04), r * 0.95, 0.04, M("plate", (0.98, 0.98, 0.98), 0.2, coat=0.6), parent)


# ------------------------------------------------------------------ set: meja makan
def dining(P):
    T.rbox("floor", (0, 0, -0.1), (16, 16, 0.2), M("floorwood", (0.78, 0.58, 0.4), 0.55), bev=0.02)
    T.rbox("wallB", (0, 5, 3.5), (16, 0.3, 7.2), M("wallcream", (1.0, 0.94, 0.82), 0.9), bev=0.02)
    T.rbox("cabinet", (-3, 4.5, 1.2), (4, 0.8, 2.4), M("cab", (0.55, 0.78, 0.72), 0.5), bev=0.06)
    T.cyl("lampdine", (0, 1, 5.2), 0.7, 0.5, M("shade", (1, 0.95, 0.85), 0.6, emit=1.2))
    T.rbox("table", (0, 0.6, 1.35), (4.4, 2.4, 0.16), M("tablewood", (0.75, 0.5, 0.3), 0.45, coat=0.3), bev=0.06)
    T.rbox("cloth", (0, 0.6, 1.44), (3.0, 2.2, 0.02), M("cloth", (0.95, 0.55, 0.6), 0.85, sheen=0.5), bev=0.01)
    for x in (-1.9, 1.9):
        for y in (-0.4, 1.6):
            T.tube("tleg", (x, y, 0), (x, y, 1.3), 0.08, M("tablewood", (0.75, 0.5, 0.3), 0.45))
    items = {}
    for kind, pos in [("chicken", (-0.9, 0.9)), ("nasi", (0.2, 1.1)), ("vegetable", (1.2, 0.9)), ("egg", (-0.9, 0.0)), ("noodle", (1.1, 0.05))]:
        plate((pos[0], pos[1], 1.48), r=0.5)
        items[kind] = food(kind, (pos[0], pos[1], 1.52), s=0.65)
    for x in (-1.0, 1.0):
        T.rbox("chair", (x, 2.3, 0.85), (1.2, 1.1, 0.14), M("chairb", (0.4, 0.7, 1.0), 0.5), bev=0.05)
        T.rbox("chairback", (x, 2.85, 1.6), (1.2, 0.14, 1.4), M("chairb", (0.4, 0.7, 1.0), 0.5), bev=0.05)
    light_day(1.0); point((0, 1, 4.6), 260)
    area((-4, -5, 5), (0, 0.6, 1.5), 500, 4); area((4, -3, 4), (0, 0.6, 1.5), 250, 3, (0.9, 0.95, 1))
    return items


# ------------------------------------------------------------------ set: rak menu (grid 2x3)
MENU = ["chicken", "vegetable", "nasi", "noodle", "egg", "icecream"]
MENU_LABEL = {"chicken": "Chicken", "vegetable": "Vegetable", "nasi": "Nasi", "noodle": "Noodle", "egg": "Egg", "icecream": "Ice Cream"}


def menu_shelf(P):
    T.rbox("floor", (0, 0, -0.1), (20, 20, 0.2), M("floortile2", (0.75, 0.78, 0.72), 0.6), bev=0.02)
    T.rbox("wall", (0, 1.6, 4), (20, 0.3, 9), M("tilewall", (0.35, 0.45, 0.4), 0.7), bev=0.02)
    for z in range(0, 9):  # garis jubin
        T.rbox("grout", (0, 1.44, z * 0.9 + 0.2), (20, 0.02, 0.04), M("grout", (0.25, 0.32, 0.29), 0.7), bev=0.0)
    glass = M("shelfglass", (0.55, 0.85, 0.8), 0.05, coat=1.0)
    trim = M("shelftrim", (0.1, 0.3, 0.28), 0.4)
    anchors = {}
    rows = [3.9, 2.5, 1.1]
    for r, z in enumerate(rows):
        T.rbox("shelf", (0, 0.4, z), (4.2, 1.8, 0.08), glass, bev=0.02)
        T.rbox("shelfedge", (0, -0.5, z), (4.2, 0.06, 0.14), trim, bev=0.01)
        for c, x in enumerate((-1.0, 1.0)):
            kind = MENU[r * 2 + c]
            plate((x, 0.4, z + 0.06), r=0.62)
            food(kind, (x, 0.4, z + 0.1), s=0.85 if kind != "icecream" else 0.62)
            T.rbox("label", (x, -0.52, z - 0.06), (1.3, 0.04, 0.22), M("labelbg", (0.06, 0.12, 0.12), 0.5), bev=0.03)
            text3d(MENU_LABEL[kind], (x, -0.555, z - 0.06), 0.15, M("white", (0.97, 0.97, 0.97), 0.4), font=FONT_S, extrude=0.005)
            a = T.empty(f"menu_{kind}", (x, 0.2, z + 0.55)); anchors[kind] = a
    T.rbox("cabinetside", (-2.2, 0.4, 2.5), (0.15, 1.9, 4.4), trim, bev=0.02)
    T.rbox("cabinetside", (2.2, 0.4, 2.5), (0.15, 1.9, 4.4), trim, bev=0.02)
    T.world_sky(top=(0.2, 0.25, 0.25), bottom=(0.3, 0.35, 0.33), strength=0.5)
    area((0, -5, 6), (0, 0.4, 2.5), 700, 5); area((-3, -3, 3), (0, 0.4, 2), 250, 2, (1, 0.9, 0.8))
    for z in rows: point((0, 0.6, z + 1.1), 40, (1, 0.95, 0.85), 0.5)
    return anchors


# ------------------------------------------------------------------ set: taman permainan
def playground(P, sunset=False):
    T.cyl("ground", (0, 0, -0.5), 80, 1, P["grass"], verts=96)
    T.cyl("sandpit", (0, 0, 0.0), 6, 0.06, M("rubber", (0.95, 0.55, 0.45), 0.9), verts=64)
    # gelongsor
    sl = T.empty("slide", (-2.2, 1.0, 0))
    for x in (-0.6, 0.6):
        T.tube("ladder", (x, 2.0, 0), (x, 2.0, 3.3), 0.07, M("ladderc", (0.3, 0.6, 1), 0.4), sl)
    for z in (0.6, 1.2, 1.8, 2.4, 3.0):
        T.tube("rung", (-0.6, 2.0, z), (0.6, 2.0, z), 0.05, M("ladderc", (0.3, 0.6, 1), 0.4), sl)
    T.rbox("platform", (0, 1.6, 3.3), (1.6, 1.2, 0.15), M("plat", (1, 0.8, 0.2), 0.4), sl, bev=0.05)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.6, 1.65)); s = bpy.context.object
    s.scale = (1.3, 4.6, 1); s.rotation_euler = (-0.72, 0, 0); s.parent = sl
    sol = s.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.12
    bv = s.modifiers.new("bev", "BEVEL"); bv.width = 0.05; bv.segments = 3
    s.data.materials.append(M("slidec", (1, 0.35, 0.4), 0.3, coat=0.7))
    # buaian
    sw = T.empty("swingset", (2.6, 1.0, 0))
    for x in (-1.6, 1.6):
        T.tube("swa", (x, -0.8, 0), (x, 0, 4.2), 0.08, M("swingc", (0.35, 0.8, 0.45), 0.4), sw)
        T.tube("swb", (x, 0.8, 0), (x, 0, 4.2), 0.08, M("swingc", (0.35, 0.8, 0.45), 0.4), sw)
    T.tube("swtop", (-1.6, 0, 4.2), (1.6, 0, 4.2), 0.08, M("swingc", (0.35, 0.8, 0.45), 0.4), sw)
    seat = T.empty("swingseat", (0, 0, 4.2), sw)  # pivot di atas
    for x in (-0.45, 0.45):
        T.tube("rope", (x, 0, 0), (x, 0, -3.3), 0.025, M("rope", (0.85, 0.8, 0.7), 0.8), seat)
    T.rbox("seat", (0, 0, -3.35), (1.1, 0.5, 0.1), M("plat", (1, 0.8, 0.2), 0.4), seat, bev=0.04)
    for x in (-8, 8, -5):
        T.cyl("trunk", (x, 7, 1.2), 0.2, 2.4, P["wood"]); T.sphere("leaf", (x, 7, 3.2), (1.5, 1.5, 1.4), P["leaf"], seg=20)
    rnd = random.Random(9)
    for _ in range(25):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-3, 8)
        if abs(x) < 6.5 and y < 6: continue
        T.sphere("flower", (x, y, 0.15), (0.12, 0.12, 0.08), M("flowerA", (1, 0.45, 0.6), 0.5), seg=10)
    if sunset: light_sunset()
    else: light_day(2.0)
    area((0, -10, 6), (0, 1, 1.5), 800, 7)
    return {"slide": sl, "seat": seat}


# ------------------------------------------------------------------ set: ruang tamu (malam)
def livingroom(P):
    T.rbox("floor", (0, 0, -0.1), (16, 16, 0.2), M("floorwood", (0.78, 0.58, 0.4), 0.55), bev=0.02)
    T.rbox("wallB", (0, 5, 3.5), (16, 0.3, 7.2), M("wallblue", (0.7, 0.8, 0.95), 0.9), bev=0.02)
    T.cyl("rug", (0, 0, 0.01), 3.2, 0.04, M("rug2", (1.0, 0.85, 0.6), 0.9, sheen=0.6), verts=64)
    sofa = M("sofa", (0.95, 0.5, 0.55), 0.8, sheen=0.5)
    T.rbox("sofabase", (0, 3.6, 0.7), (5.5, 1.8, 1.0), sofa, bev=0.3)
    T.rbox("sofaback", (0, 4.4, 1.6), (5.5, 0.6, 1.6), sofa, bev=0.3)
    for x in (-2.7, 2.7): T.rbox("arm", (x, 3.6, 1.2), (0.6, 1.9, 1.3), sofa, bev=0.28)
    for i, (x, y, c) in enumerate([(-1.4, -0.6, (1, 0.35, 0.35)), (-1.0, -0.9, (0.3, 0.6, 1)), (1.5, -0.4, (1, 0.8, 0.2)), (1.2, 0.5, (0.4, 0.8, 0.45))]):
        T.rbox("block", (x, y, 0.22), (0.42, 0.42, 0.42), M(f"blk{i}", c, 0.4), bev=0.05, rot=(0, 0, i * 0.5))
    T.rbox("windowframe", (3.8, 4.84, 4.0), (2.6, 0.2, 2.6), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.06)
    T.rbox("windowglass", (3.8, 4.78, 4.0), (2.2, 0.1, 2.2), M("winsky", (0.08, 0.12, 0.35), 0.5, emit=1.2), bev=0.01)
    T.sphere("moon", (4.2, 4.7, 4.5), (0.3, 0.05, 0.3), M("moon", (1, 0.95, 0.7), 0.5, emit=6.0))
    T.tube("flamp", (-3.8, 3.8, 0), (-3.8, 3.8, 3.4), 0.05, M("gold", (0.9, 0.7, 0.3), 0.25))
    T.cyl("flampshade", (-3.8, 3.8, 3.6), 0.5, 0.6, M("shade", (1, 0.95, 0.85), 0.6, emit=1.5))
    light_night(); point((-3.8, 3.8, 3.4), 300, r=0.4)
    area((0, -6, 5), (0, 1, 1), 250, 5, (1.0, 0.85, 0.7))


# ------------------------------------------------------------------ render
def render_setup(w, h, spp, out, f0, f1):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.fps = FPS; sc.frame_start = f0; sc.frame_end = f1
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = out
