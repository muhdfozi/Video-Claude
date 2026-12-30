"""Aset 3D gaya 'kartun 3D kepala bulat' untuk GR86 (Blender bpy, Cycles).
Watak asli (bukan salinan): 'Abang' — kepala bulat putih bergaris luar hitam, cap merah terbalik,
t-shirt hitam, tangan/kaki batang hitam, kasut merah. GR86 bergaya mainan/game dibina dari profil sisi ZN8."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'tools', 'blender'))
import toy3d as T

FPS = 24
OUTLINE = None


# ------------------------------------------------------------------ bahan
def M(name, col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, alpha=1.0):
    m = T.mat(name, col, rough=rough, coat=coat, emit=emit)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = metal
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def outline_mat():
    global OUTLINE
    if OUTLINE: return OUTLINE
    m = bpy.data.materials.new("outline"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); geo = nt.nodes.new("ShaderNodeNewGeometry")
    em.inputs[0].default_value = (0.01, 0.01, 0.012, 1); em.inputs[1].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0]); nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    OUTLINE = m; return m


OUTLINED = []


def outline(o, th=0.018):
    """Tanda objek untuk garis luar Freestyle (dipasang dalam render_setup)."""
    OUTLINED.append(o); return o


def _freestyle(px=1.6):
    sc = bpy.context.scene
    if not OUTLINED: return
    col = bpy.data.collections.new("ink"); sc.collection.children.link(col)
    for o in OUTLINED:
        if o.name in bpy.data.objects: col.objects.link(o)
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = px
    vl = sc.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings
    fs.as_render_pass = False
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
    ls.select_by_collection = True; ls.collection = col
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False; ls.select_external_contour = True
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = (0.01, 0.01, 0.012); ls.linestyle.thickness = px


def palette():
    return dict(
        skin=M("skin", (0.93, 0.92, 0.9), 0.55), black=M("black", (0.02, 0.02, 0.025), 0.4),
        shirt=M("shirt", (0.05, 0.05, 0.06), 0.8), cap=M("cap", (0.75, 0.04, 0.04), 0.6), capw=M("capw", (0.95, 0.95, 0.95), 0.6),
        shoe=M("shoe", (0.8, 0.05, 0.05), 0.5), sole=M("sole", (0.95, 0.95, 0.95), 0.6), jeans=M("jeans", (0.12, 0.2, 0.38), 0.8),
        tongue=M("tongue", (0.85, 0.25, 0.3), 0.5), teeth=M("teeth", (0.98, 0.98, 0.98), 0.4),
        red=M("paint_red", (0.62, 0.01, 0.012), 0.22, coat=1.0), white_car=M("paint_white", (0.86, 0.87, 0.88), 0.22, coat=1.0),
        silver_car=M("paint_silver", (0.52, 0.56, 0.6), 0.25, metal=0.6, coat=1.0),
        glass=M("glass", (0.03, 0.04, 0.06), 0.06, coat=1.0), trim=M("trim", (0.025, 0.025, 0.03), 0.5),
        tyre=M("tyre", (0.025, 0.025, 0.028), 0.85), steel=M("steel", (0.09, 0.095, 0.1), 0.45, metal=0.5),
        alloy=M("alloy", (0.75, 0.77, 0.8), 0.25, metal=1.0), alloyblk=M("alloyblk", (0.04, 0.04, 0.045), 0.3, metal=0.8),
        lamp=M("lamp", (1.0, 0.98, 0.92), 0.1, emit=3.0), lampoff=M("lampoff", (0.8, 0.82, 0.85), 0.05, metal=0.6),
        tail=M("tail", (0.9, 0.02, 0.02), 0.2, emit=1.5), chrome=M("chrome", (0.9, 0.9, 0.92), 0.08, metal=1.0),
        asphalt=M("asphalt", (0.09, 0.09, 0.1), 0.9), lane=M("lane", (0.95, 0.95, 0.92), 0.7), yellow=M("yellow", (0.95, 0.75, 0.05), 0.6),
        curb=M("curb", (0.62, 0.62, 0.6), 0.8), walk=M("walk", (0.72, 0.7, 0.66), 0.85), grass=M("grass", (0.12, 0.42, 0.08), 0.9),
        leaf=M("leaf", (0.09, 0.38, 0.06), 0.8), leaf2=M("leaf2", (0.18, 0.5, 0.08), 0.8), trunk=M("trunk", (0.25, 0.15, 0.08), 0.9),
        bldA=M("bldA", (0.72, 0.8, 0.86), 0.3, metal=0.3), bldB=M("bldB", (0.86, 0.84, 0.8), 0.6), bldC=M("bldC", (0.4, 0.55, 0.68), 0.2, metal=0.4),
        floor=M("floor", (0.85, 0.86, 0.88), 0.15, coat=0.6), wall=M("wall", (0.18, 0.19, 0.22), 0.7), podium=M("podium", (0.08, 0.08, 0.09), 0.3),
        dash=M("dash", (0.06, 0.06, 0.07), 0.7), seat=M("seat", (0.08, 0.08, 0.09), 0.8), sign=M("sign", (0.98, 0.97, 0.94), 0.6),
        wood=M("wood", (0.45, 0.28, 0.13), 0.7), paper=M("paper", (0.96, 0.95, 0.9), 0.8), weed=M("weed", (0.55, 0.38, 0.18), 0.9),
        wallet=M("wallet", (0.28, 0.15, 0.07), 0.6), moth=M("moth", (0.62, 0.55, 0.45), 0.8),
    )


# ------------------------------------------------------------------ watak "Abang"
FACES = {
    # mata: open | happy | squint | wide | smug ; mulut: smile | grin | flat | open | o | smirk ; kening sudut
}


def _arc_tube(name, cx, cz, r, a0, a1, y, rad, m, parent, n=10):
    pts = [(cx + math.cos(a) * r, y, cz + math.sin(a) * r) for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
    objs = []
    for i in range(n):
        objs.append(T.tube(name, pts[i], pts[i + 1], rad, m, parent, verts=8))
    for i in range(n + 1):
        objs.append(T.sphere(name + "j", pts[i], (rad,) * 3, m, parent, seg=8))
    return objs


def abang(P, loc=(0, 0, 0), rotz=0.0, shirt=None, cap=True, name="abang", scale=1.0):
    """Pulangkan dict dengan root + empties sendi + kumpulan ekspresi (ditukar dengan set_face)."""
    R = T.empty(name, loc, rot=(0, 0, rotz)); R.scale = (scale,) * 3
    body = T.empty(name + "_body", (0, 0, 0), R)
    # badan (t-shirt) — bentuk bujur
    tor = T.sphere("torso", (0, 0, 0.95), (0.2, 0.15, 0.27), shirt or P["shirt"], body, seg=24); outline(tor, 0.012)
    T.rbox("logo", (0, -0.148, 1.0), (0.12, 0.01, 0.05), P["cap"], body, bev=0.01)
    # kepala
    head = T.empty(name + "_head", (0, 0, 1.18), body)
    hs = T.sphere("head", (0, 0, 0.27), (0.31, 0.29, 0.3), P["skin"], head, seg=40); outline(hs, 0.016)
    if cap:
        c = T.sphere("cap", (0, 0.03, 0.47), (0.3, 0.285, 0.15), P["cap"], head, seg=32); outline(c, 0.012)
        T.cyl("capbtn", (0, 0.03, 0.62), 0.03, 0.03, P["cap"], head)
        br = T.rbox("brim", (0, 0.3, 0.43), (0.28, 0.2, 0.025), P["cap"], head, bev=0.01, rot=(math.radians(-12), 0, 0)); outline(br, 0.01)
        T.rbox("capfront", (0, -0.27, 0.52), (0.12, 0.012, 0.05), P["capw"], head, bev=0.004, rot=(math.radians(18), 0, 0))
    # muka — set ekspresi (setiap set ialah empty; hanya satu dipapar)
    faces = {}
    fy = -0.285
    def grp(n):
        e = T.empty(name + "_f_" + n, (0, 0, 0), head); faces[n] = e; return e
    g = grp("open")
    for sx in (-1, 1):
        T.sphere("eye", (sx * 0.1, fy, 0.3), (0.034, 0.02, 0.05), P["black"], g, seg=12)
        T.sphere("hl", (sx * 0.1 - 0.01, fy - 0.017, 0.32), (0.011, 0.006, 0.013), P["teeth"], g, seg=8)
    _arc_tube("m", 0, 0.2, 0.07, math.radians(200), math.radians(340), fy + 0.005, 0.011, P["black"], g)
    g = grp("happy")
    for sx in (-1, 1): _arc_tube("e", sx * 0.1, 0.27, 0.045, math.radians(20), math.radians(160), fy, 0.012, P["black"], g, 8)
    T.sphere("mo", (0, fy - 0.003, 0.17), (0.075, 0.02, 0.05), P["black"], g, seg=16)
    T.sphere("tg", (0, fy - 0.012, 0.15), (0.045, 0.012, 0.022), P["tongue"], g, seg=12)
    g = grp("smug")
    for sx in (-1, 1):
        T.sphere("eye", (sx * 0.1, fy, 0.29), (0.034, 0.02, 0.03), P["black"], g, seg=12)
        T.tube("lid", (sx * 0.1 - 0.05, fy - 0.005, 0.315), (sx * 0.1 + 0.05, fy - 0.005, 0.315), 0.01, P["black"], g)
        T.tube("brow", (sx * 0.1 - 0.05, fy, 0.39 + sx * 0.02), (sx * 0.1 + 0.05, fy, 0.38 - sx * 0.01), 0.011, P["black"], g)
    _arc_tube("m", 0.03, 0.22, 0.06, math.radians(210), math.radians(330), fy + 0.005, 0.011, P["black"], g)
    g = grp("wide")
    for sx in (-1, 1):
        T.sphere("eyew", (sx * 0.1, fy + 0.004, 0.3), (0.055, 0.012, 0.06), P["teeth"], g, seg=14)
        T.sphere("pup", (sx * 0.1, fy - 0.006, 0.3), (0.022, 0.01, 0.026), P["black"], g, seg=10)
    T.sphere("mo", (0, fy - 0.003, 0.17), (0.035, 0.02, 0.04), P["black"], g, seg=12)
    g = grp("squint")
    for sx in (-1, 1):
        T.tube("x1", (sx * 0.1 - 0.04, fy, 0.33), (sx * 0.1 + 0.03 * sx, fy, 0.3), 0.011, P["black"], g)
        T.tube("x2", (sx * 0.1 - 0.04, fy, 0.27), (sx * 0.1 + 0.03 * sx, fy, 0.3), 0.011, P["black"], g)
    T.rbox("teeth", (0, fy - 0.002, 0.19), (0.13, 0.012, 0.055), P["teeth"], g, bev=0.012)
    T.tube("tl", (-0.06, fy - 0.01, 0.19), (0.06, fy - 0.01, 0.19), 0.004, P["black"], g)
    g = grp("flat")
    for sx in (-1, 1): T.sphere("eye", (sx * 0.1, fy, 0.3), (0.03, 0.02, 0.035), P["black"], g, seg=12)
    T.tube("m", (-0.05, fy, 0.2), (0.05, fy, 0.2), 0.011, P["black"], g)
    # tangan & kaki (batang hitam) — empties untuk pose
    J = {}
    for side, sx in (("L", 1), ("R", -1)):
        sh = T.empty(f"{name}_sh{side}", (sx * 0.19, 0, 1.12), body); J["sh" + side] = sh
        T.tube("arm", (0, 0, 0), (0, 0, -0.42), 0.022, P["black"], sh)
        T.sphere("hand", (0, 0, -0.44), (0.045, 0.045, 0.05), P["black"], sh, seg=12)
        sh.rotation_euler = (0, sx * math.radians(14), 0)
        hp = T.empty(f"{name}_hip{side}", (sx * 0.08, 0, 0.72), body); J["hip" + side] = hp
        T.tube("leg", (0, 0, 0), (0, 0, -0.62), 0.026, P["black"], hp)
        s = T.rbox("shoe", (0, -0.05, -0.66), (0.11, 0.2, 0.08), P["shoe"], hp, bev=0.035); outline(s, 0.008)
        T.rbox("sole", (0, -0.05, -0.7), (0.115, 0.205, 0.02), P["sole"], hp, bev=0.008)
    return dict(root=R, body=body, head=head, faces=faces, J=J)


def set_face(ch, f, name):
    for n, e in ch["faces"].items():
        for o in [e] + list(e.children_recursive):
            o.hide_render = n != name; o.keyframe_insert("hide_render", frame=f)
            o.hide_viewport = n != name


def walk(ch, f0, f1, speed=1.0, amp=0.5):
    """Kitaran berjalan: hayun kaki/tangan + lonjakan badan."""
    J = ch["J"]
    for f in range(f0, f1 + 1, 2):
        ph = (f - f0) / FPS * 2 * math.pi * 1.6 * speed
        J["hipL"].rotation_euler = (math.sin(ph) * amp, 0, 0); J["hipL"].keyframe_insert("rotation_euler", frame=f)
        J["hipR"].rotation_euler = (-math.sin(ph) * amp, 0, 0); J["hipR"].keyframe_insert("rotation_euler", frame=f)
        J["shL"].rotation_euler = (-math.sin(ph) * amp * 0.8, math.radians(14), 0); J["shL"].keyframe_insert("rotation_euler", frame=f)
        J["shR"].rotation_euler = (math.sin(ph) * amp * 0.8, -math.radians(14), 0); J["shR"].keyframe_insert("rotation_euler", frame=f)
        ch["body"].location = (0, 0, abs(math.sin(ph)) * 0.04); ch["body"].keyframe_insert("location", frame=f)


def pose(ch, f, **rots):
    """pose(ch, f, shL=(x,y,z) dalam darjah, ...)."""
    for k, v in rots.items():
        o = ch["J"].get(k) or ch.get(k)
        o.rotation_euler = tuple(math.radians(a) for a in v); o.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ GR86 3D
BODY = [(-438, -50), (-451, -96), ('q', -458, -150, -449, -192), (-431, -212), ('q', -420, -214, -404, -208), ('q', -340, -214, -276, -236),
        ('q', -180, -270, -96, -278), ('q', -30, -281, 22, -268), ('q', 80, -240, 150, -198), ('q', 240, -186, 330, -178),
        ('q', 410, -170, 442, -150), ('q', 462, -128, 458, -96), (448, -54)]
S = 0.0047   # unit kanvas -> meter (panjang ~4.27 m)


def _poly(spec, n=8):
    pts = []; cur = None
    for p in spec:
        if p[0] == 'q':
            _, cx, cy, x, y = p
            for i in range(1, n + 1):
                t = i / n; px = (1 - t) ** 2 * cur[0] + 2 * (1 - t) * t * cx + t * t * x; py = (1 - t) ** 2 * cur[1] + 2 * (1 - t) * t * cy + t * t * y
                pts.append((px, py))
            cur = (x, y)
        else:
            pts.append(p); cur = p
    return pts


def _extrude(name, pts2, width, m, parent, bev=0.1, seg=4, y0=0.0):
    """Poligon 2D (x, z dalam meter) diekstrud sepanjang Y, dibevel."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()
    vs = [bm.verts.new((x, -width / 2 + y0, z)) for x, z in pts2]
    f = bm.faces.new(vs); bm.normal_update()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += width
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(30)
    for p in me.polygons: p.use_smooth = True
    o.parent = parent
    return o


def _profile_top():
    """Lengkung atas profil sisi (meter): senarai (x, z) menaik ikut x."""
    pts = [(x * S, -y * S) for x, y in _poly(BODY, 12)]
    return sorted(pts, key=lambda p: p[0])


def _ztop(x, prof):
    best = None
    for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
        if x0 <= x <= x1 and x1 > x0:
            z = z0 + (z1 - z0) * (x - x0) / (x1 - x0); best = z if best is None else max(best, z)
    return best if best is not None else prof[0][1]


def _smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)


def gr86(P, loc=(0, 0, 0), rotz=0.0, paint="red", wheel="steel", name="gr86", wing=False, low=0.0):
    """GR86 menghadap +X, dibina secara 'loft' keratan rentas dari profil sisi ZN8.
    Kaca (cermin depan/sisi/belakang) ialah muka berbahan kaca pada mesh yang sama."""
    R = T.empty(name, loc, rot=(0, 0, rotz))
    prof = _profile_top()
    # hanya titik bahagian atas (z > 0.3) untuk lengkung atas
    top = [p for p in prof if p[1] > 0.3]
    x0, x1 = -2.1, 2.13; xc = (x0 + x1) / 2; hl = (x1 - x0) / 2
    NS = 64; BELT = 0.97; B = 0.2
    xs = [xc + hl * math.sin(-math.pi / 2 + math.pi * i / (NS - 1)) for i in range(NS)]
    rings = []; info = []
    for x in xs:
        t = _ztop(x, top); u = min(0.999, abs(x - xc) / hl)
        w = 0.885 * (1 - u ** 5) ** 0.2
        belt = min(t, BELT); gh = max(0.0, t - belt); s = _smooth(0.0, 0.12, gh)
        b = B + 0.08 * _smooth(0.8, 1.0, u)
        side = [(w * 0.92, b), (w, b + 0.1), (w, belt - 0.14), (w * 0.985, belt)]
        fr = [(0.25, 0.25), (0.5, 0.5), (0.75, 0.8)]
        ys = [(1 - s) * (w * 0.985) * (1 - f) + s * w * g for f, g in [(0.25, 0.86), (0.5, 0.74), (0.75, 0.6)]]
        zs = [belt + (gh * h if s > 0 else 0) + (1 - s) * 0.012 * (k + 1) for k, h in enumerate((0.12, 0.85, 1.0))]
        side += list(zip(ys, zs))
        tc = t + 0.025 * (1 - s) + 0.015
        ring = [(0.0, b - 0.02)] + side + [(0.0, tc)] + [(-y, z) for y, z in reversed(side)]
        rings.append([(x, y, z) for y, z in ring]); info.append(s)
    me = bpy.data.meshes.new(name + "_body"); o = bpy.data.objects.new(name + "_body", me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rings]; n = len(rings[0])
    pm = P[{"red": "red", "white": "white_car", "silver": "silver_car"}[paint]]
    me.materials.append(pm); me.materials.append(P["glass"]); me.materials.append(P["trim"])
    for i in range(NS - 1):
        xm = (xs[i] + xs[i + 1]) / 2; sm = min(info[i], info[i + 1])
        for j in range(n):
            f = bm.faces.new((V[i][j], V[i][(j + 1) % n], V[i + 1][(j + 1) % n], V[i + 1][j]))
            k = min(j, (j + 1) % n) if abs(j - (j + 1) % n) == 1 else -1
            jj = j if j <= 8 else n - 1 - j   # indeks simetri (0..8)
            if sm > 0.5:
                if jj in (5, 6) and -1.33 < xm < 0.66: f.material_index = 1            # tingkap sisi
                if jj in (7, 8) and (0.12 < xm < 0.66 or -1.3 < xm < -0.46): f.material_index = 1   # cermin depan/belakang
                if jj == 5 and -1.33 < xm < 0.66: f.material_index = 2 if abs(xm + 0.36) < 0.05 else f.material_index
            if jj in (0, 1) : f.material_index = 2   # bawah gelap
    for r in (V[0], V[-1]):
        c = bm.verts.new((sum(v.co.x for v in r) / n, 0, sum(v.co.z for v in r) / n))
        for j in range(n): bm.faces.new((r[j], r[(j + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    for wx in (-272 * S, 272 * S):
        for sy in (-1, 1):
            cut = T.cyl("arch", (wx, sy * 0.85, 0.32), 0.385, 0.5, None, None, rot=(math.pi / 2, 0, 0), verts=48)
            bo = o.modifiers.new("arch", "BOOLEAN"); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
            cut.hide_render = True; cut.hide_viewport = True; cut.parent = R
            T.cyl("well", (wx, sy * 0.6, 0.32), 0.38, 0.02, P["trim"], R, rot=(math.pi / 2, 0, 0), verts=48)
    o.parent = R
    # bakar modifier (subsurf + boolean) ke mesh supaya tidak dinilai semula setiap frame / langkah motion blur
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    nm = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); old = o.data; o.data = nm; bpy.data.meshes.remove(old)
    def zt(x): return _ztop(x, top)
    # depan
    T.rbox("grille", (2.1, 0, 0.36), (0.1, 0.95, 0.22), P["trim"], R, bev=0.06)
    T.rbox("lip", (2.06, 0, 0.21), (0.14, 1.5, 0.05), P["trim"], R, bev=0.02)
    for sy in (-1, 1):
        T.rbox("lamp", (1.92, sy * 0.6, zt(1.92) - 0.06), (0.28, 0.34, 0.06), P["lamp"], R, bev=0.025, rot=(0, math.radians(-14), sy * math.radians(16)))
        T.rbox("fog", (2.04, sy * 0.68, 0.36), (0.08, 0.16, 0.16), P["trim"], R, bev=0.03)
        T.rbox("tail", (-2.03, sy * 0.58, zt(-2.0) - 0.08), (0.1, 0.44, 0.07), P["tail"], R, bev=0.03)
        T.rbox("mirror", (0.62, sy * 0.86, 1.0), (0.2, 0.12, 0.1), P["trim"], R, bev=0.04)
        T.rbox("handle", (-0.15, sy * 0.885, 0.86), (0.16, 0.02, 0.03), P["trim"], R, bev=0.01)
    T.cyl("badge", (2.13, 0, 0.55), 0.055, 0.012, P["chrome"], R, rot=(0, math.pi / 2, 0))
    T.rbox("ducktail", (-1.95, 0, zt(-1.95) + 0.015), (0.18, 1.3, 0.03), pm, R, bev=0.012)
    T.rbox("diffuser", (-2.02, 0, 0.27), (0.12, 1.3, 0.14), P["trim"], R, bev=0.03)
    for sy in (-0.38, 0.38): T.cyl("exhaust", (-2.08, sy, 0.27), 0.05, 0.1, P["chrome"], R, rot=(0, math.pi / 2, 0))
    wheels = []
    for wx in (-272 * S, 272 * S):
        for sy in (-1, 1):
            W = T.empty("wheel", (wx, sy * 0.76, 0.315), R); wheels.append(W)
            T.cyl("tyre", (0, 0, 0), 0.315, 0.22, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=40)
            fy = sy * 0.112
            if wheel == "steel":
                T.cyl("rim", (0, fy * 0.9, 0), 0.205, 0.02, P["steel"], W, rot=(math.pi / 2, 0, 0), verts=40)
                for k in range(8):
                    a = k * math.pi / 4
                    T.cyl("hole", (math.cos(a) * 0.135, fy * 0.97, math.sin(a) * 0.135), 0.03, 0.012, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=12)
                T.cyl("hub", (0, fy, 0), 0.07, 0.03, P["steel"], W, rot=(math.pi / 2, 0, 0))
                for k in range(5):
                    a = k * 2 * math.pi / 5
                    T.cyl("nut", (math.cos(a) * 0.045, fy * 1.08, math.sin(a) * 0.045), 0.012, 0.02, P["chrome"], W, rot=(math.pi / 2, 0, 0), verts=6)
            elif wheel == "work":
                work_rim(P, W, fy)
            else:
                mm = P["alloy"] if wheel == "alloy" else P["alloyblk"]
                T.cyl("rim", (0, fy * 0.88, 0), 0.25, 0.02, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=40)
                T.torus("lip", (0, fy * 0.95, 0), 0.245, 0.012, mm, W, rot=(math.pi / 2, 0, 0))
                for k in range(10):
                    a = k * math.pi / 5
                    T.tube("spoke", (math.cos(a) * 0.05, fy, math.sin(a) * 0.05), (math.cos(a) * 0.24, fy * 0.96, math.sin(a) * 0.24), 0.017, mm, W, verts=6)
                T.cyl("hub", (0, fy, 0), 0.06, 0.03, mm, W, rot=(math.pi / 2, 0, 0))
    if low:
        for W in wheels: W.location.z += low
        R.location.z -= low
    wg = gt_wing(P, R, zt) if wing else None
    return dict(root=R, wheels=wheels, body=o, ztop=zt, wing=wg)


def carbon():
    """Bahan karbon: tenunan kotak-kotak halus, berkilat (coat)."""
    if "carbon" in bpy.data.materials: return bpy.data.materials["carbon"]
    m = T.mat("carbon", (0.03, 0.03, 0.035), 0.3, coat=1.0); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 90
    ch.inputs["Color1"].default_value = (0.012, 0.012, 0.014, 1); ch.inputs["Color2"].default_value = (0.07, 0.07, 0.08, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    return m


def gt_wing(P, R, zt, scale=1.0):
    """GT wing karbon: 2 tiang + bilah aerofoil + plat hujung. Pulang empty (boleh dianimasi turun)."""
    x = -1.78; z0 = zt(x)
    E = T.empty("wing", (x, 0, z0), R)
    cm = carbon(); al = P["alloyblk"]
    for sy in (-0.42, 0.42):
        T.rbox("upright", (0.02, sy, 0.2), (0.16, 0.025, 0.42), al, E, bev=0.01, rot=(0, math.radians(-8), 0))
    bl = T.rbox("blade", (-0.05, 0, 0.42 * scale), (0.36, 1.78 * scale, 0.035), cm, E, bev=0.015, rot=(0, math.radians(8), 0))
    T.rbox("gurney", (-0.23, 0, 0.45 * scale), (0.012, 1.78 * scale, 0.05), cm, E, bev=0.004)
    for sy in (-1, 1):
        T.rbox("endplate", (-0.06, sy * 0.9 * scale, 0.38 * scale), (0.46, 0.012, 0.22), cm, E, bev=0.01)
    return E


def work_rim(P, W, fy):
    """Rim sport gaya 'deep dish': bibir krom lebar, 6 jejari gangsa, nat merah."""
    if "bronze" not in P:
        P["bronze"] = M("bronze", (0.45, 0.3, 0.14), 0.3, metal=1.0); P["rednut"] = M("rednut", (0.85, 0.03, 0.03), 0.25, metal=0.6)
    T.cyl("rimback", (0, fy * 0.8, 0), 0.26, 0.02, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=48)
    T.cyl("lipface", (0, fy * 0.97, 0), 0.268, 0.012, P["chrome"], W, rot=(math.pi / 2, 0, 0), verts=48)
    T.cyl("dish", (0, fy * 0.98, 0), 0.215, 0.014, P["tyre"], W, rot=(math.pi / 2, 0, 0), verts=48)
    for k in range(6):
        a = k * math.pi / 3
        T.tube("spoke", (math.cos(a) * 0.06, fy * 0.92, math.sin(a) * 0.06), (math.cos(a) * 0.215, fy * 0.99, math.sin(a) * 0.215), 0.03, P["bronze"], W, verts=8)
    T.cyl("hub", (0, fy * 0.93, 0), 0.075, 0.04, P["bronze"], W, rot=(math.pi / 2, 0, 0), verts=24)
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        T.cyl("nut", (math.cos(a) * 0.048, fy * 1.08, math.sin(a) * 0.048), 0.014, 0.03, P["rednut"], W, rot=(math.pi / 2, 0, 0), verts=6)


# ------------------------------------------------------------------ set
def tree(P, loc, s=1.0, rnd=None):
    rnd = rnd or random.Random(int(loc[0] * 13 + loc[1] * 7))
    x, y, z = loc
    T.cyl("trunk", (x, y, z + 1.6 * s), 0.16 * s, 3.2 * s, P["trunk"], verts=10)
    for i in range(6):
        dx, dy, dz = rnd.uniform(-1, 1) * s, rnd.uniform(-1, 1) * s, rnd.uniform(3.0, 4.4) * s
        r = rnd.uniform(0.9, 1.5) * s
        T.sphere("leaf", (x + dx, y + dy, z + dz), (r, r, r * 0.85), P["leaf"] if i % 2 else P["leaf2"], seg=14)


def street(P, length=120, seed=3):
    """Jalan bandar tropika: 2 lorong, kaki lima, pokok, menara kaca di belakang."""
    rnd = random.Random(seed)
    T.rbox("ground", (0, 0, -0.05), (length, 200, 0.1), P["grass"], bev=0.0)
    T.rbox("road", (0, 0, 0.0), (length, 9.0, 0.02), P["asphalt"], bev=0.0)
    for i in range(-30, 31):
        T.rbox("dash", (i * 4.0, 0, 0.012), (2.0, 0.15, 0.01), P["lane"], bev=0.0)
    for sy in (-1, 1):
        T.rbox("edge", (0, sy * 4.2, 0.012), (length, 0.12, 0.01), P["yellow"], bev=0.0)
        T.rbox("curb", (0, sy * 4.65, 0.08), (length, 0.3, 0.16), P["curb"], bev=0.02)
        T.rbox("walk", (0, sy * 6.0, 0.1), (length, 2.4, 0.2), P["walk"], bev=0.02)
        for i in range(-6, 7):
            tree(P, (i * 9.0 + rnd.uniform(-1, 1), sy * 8.5, 0), rnd.uniform(1.0, 1.3), rnd)
    # menara latar
    for i in range(14):
        x = -60 + i * 9 + rnd.uniform(-2, 2); y = 40 + rnd.uniform(0, 30); h = rnd.uniform(18, 60); w = rnd.uniform(6, 11)
        m = [P["bldA"], P["bldB"], P["bldC"]][i % 3]
        T.rbox("tower", (x, y, h / 2), (w, w, h), m, bev=0.2)
        for k in range(int(h / 3)):
            T.rbox("band", (x, y - w / 2 - 0.02, 1.5 + k * 3), (w * 0.94, 0.05, 0.12), P["trim"], bev=0.0)


def sky(strength=1.0):
    T.world_sky(top=(0.12, 0.42, 0.95), bottom=(0.75, 0.88, 1.0), strength=strength)


def sun(energy=4.0, rot=(52, 6, -40)):
    bpy.ops.object.light_add(type='SUN', rotation=tuple(math.radians(a) for a in rot))
    s = bpy.context.object; s.data.energy = energy; s.data.angle = math.radians(3); s.data.color = (1.0, 0.95, 0.86)
    return s


def billboard(P, loc, rotz, lines, size=(5.2, 2.6), col=(0.98, 0.84, 0.1)):
    """Papan iklan tepi jalan dengan teks 3D (gaya papan tanda dalam dunia)."""
    R = T.empty("bb", loc, rot=(0, 0, rotz))
    for sx in (-1, 1): T.cyl("pole", (sx * size[0] * 0.35, 0, 1.6), 0.08, 3.2, P["trim"], R, verts=10)
    bd = M("bbface", col, 0.6)
    T.rbox("board", (0, 0, 3.2 + size[1] / 2), (size[0], 0.2, size[1]), bd, R, bev=0.08)
    T.rbox("frame", (0, 0.02, 3.2 + size[1] / 2), (size[0] + 0.15, 0.16, size[1] + 0.15), P["trim"], R, bev=0.06)
    ink = M("bbink", (0.03, 0.03, 0.035), 0.5)
    n = len(lines)
    for i, (txt, sz) in enumerate(lines):
        z = 3.2 + size[1] / 2 + (n - 1) * sz * 0.62 - i * sz * 1.24
        t = T.text3d(txt, (0, -0.12, z - sz * 0.35), sz, ink, R) if hasattr(T, 'text3d') else None
    return R


def text3d(body, loc, size, m, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.02, font=None):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.data.body = body; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    if font: o.data.font = bpy.data.fonts.load(font, check_existing=True)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def camera(loc, target, lens=35, fstop=2.0):
    return T.camera(loc, target, lens, fstop)


def cam_keys(cam, keys):
    """keys: [(frame, loc, target, lens)] — interpolasi Bezier."""
    tgt = T.empty("camtgt", keys[0][2])
    tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    cam.rotation_euler = (0, 0, 0)
    cam.data.dof.focus_object = tgt
    for f, loc, target, lens in keys:
        cam.location = loc; cam.keyframe_insert("location", frame=f)
        tgt.location = target; tgt.keyframe_insert("location", frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    return tgt


def render_setup(w, h, spp, out, f0, f1, mb=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 6
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = mb; sc.render.motion_blur_shutter = 0.5
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.fps = FPS; sc.frame_start = f0; sc.frame_end = f1
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = out
    _freestyle(max(1.0, w / 260))
