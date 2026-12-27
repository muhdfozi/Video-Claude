"""TOY3D — pembina watak & prop gaya 'vinyl toy' untuk Blender (bpy).

Dipakai oleh skrip scene Blender dalam projects/<nama>/blender_scene.py.
Semua bentuk dibina dari primitif + subdivision supaya licin, bahan Principled BSDF
(kulit guna subsurface), render Cycles CPU + OpenImageDenoise.
"""
import bpy, math, os
from mathutils import Vector

# ------------------------------------------------------------------ asas
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def mat(name, col, rough=0.5, sss=0.0, sheen=0.0, emit=0.0, coat=0.0, tex=None, tex_scale=1.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.05
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if coat: b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    if tex:
        img = bpy.data.images.load(tex, check_existing=True)
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img; ti.projection = 'BOX'; ti.projection_blend = 0.3
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (tex_scale,) * 3
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
        nt.links.new(ti.outputs[0], b.inputs["Base Color"])
    return m


def _finish(o, m, parent, smooth=True):
    if m: o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o


def subsurf(o, lv=2):
    s = o.modifiers.new("sub", "SUBSURF"); s.levels = lv; s.render_levels = lv
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e


def sphere(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    return _finish(o, m, parent)


def rbox(name, loc, dims, m, parent=None, bev=0.1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = [d / 2 for d in dims]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = bev; bv.segments = 5
    return _finish(o, m, parent)


def cyl(name, loc, r, depth, m, parent=None, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return _finish(o, m, parent)


def tube(name, a, b, r, m, parent=None, verts=16):
    """Silinder dari titik a ke titik b (koordinat tempatan parent)."""
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    _finish(o, m, parent)
    for p in (a, b):  # sendi bulat
        sphere(name + "_j", p, (r, r, r), m, parent, seg=12)
    return o


def torus(name, loc, R, r, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=16, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return _finish(o, m, parent)


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ bahan standard
def palette(here):
    P = {}
    P["skin"] = mat("skin", (0.95, 0.68, 0.53), 0.5, sss=0.25)
    P["hair"] = mat("hair", (0.035, 0.022, 0.016), 0.38, coat=0.25)
    P["eye"] = mat("eye", (0.025, 0.012, 0.008), 0.05, coat=1.0)
    P["iris"] = mat("iris", (0.16, 0.07, 0.03), 0.1, coat=1.0)
    P["glint"] = mat("glint", (1, 1, 1), 0.1, emit=2.0)
    P["mouth"] = mat("mouth", (0.55, 0.16, 0.18), 0.4)
    P["lip"] = mat("lip", (0.88, 0.48, 0.48), 0.4, sss=0.2)
    P["cheek"] = mat("cheek", (1.0, 0.5, 0.5), 0.6, alpha=0.6)
    P["floral"] = mat("floral", (1, 1, 1), 0.75, sheen=0.5, tex=os.path.join(os.path.dirname(__file__), "tex", "floral.png"), tex_scale=0.4)
    P["piping"] = mat("piping", (0.93, 0.6, 0.7), 0.6)
    P["yellow"] = mat("yellow", (1.0, 0.7, 0.04), 0.45, sss=0.12)
    P["red"] = mat("red", (0.92, 0.18, 0.12), 0.4)
    P["pinkin"] = mat("pinkin", (1.0, 0.55, 0.6), 0.5)
    P["bikepink"] = mat("bikepink", (0.95, 0.45, 0.6), 0.25, coat=0.8)
    P["lightpink"] = mat("lightpink", (1.0, 0.7, 0.8), 0.35, coat=0.4)
    P["tyre"] = mat("tyre", (0.03, 0.03, 0.035), 0.6)
    P["chrome"] = mat("chrome", (0.9, 0.9, 0.92), 0.12)
    P["white"] = mat("white", (0.95, 0.95, 0.95), 0.4)
    P["grass"] = mat("grass", (0.42, 0.68, 0.3), 0.9, sheen=0.4)
    P["path"] = mat("path", (0.93, 0.82, 0.66), 0.85)
    P["wood"] = mat("wood", (0.55, 0.34, 0.18), 0.7)
    P["leaf"] = mat("leaf", (0.26, 0.58, 0.22), 0.8, sss=0.2)
    P["cloud"] = mat("cloud", (1, 1, 1), 0.6, emit=0.35)
    P["flowerA"] = mat("flowerA", (1.0, 0.45, 0.6), 0.5)
    P["flowerB"] = mat("flowerB", (1.0, 0.85, 0.3), 0.5)
    # bakul: putih bertitik putih atas pink -> guna tekstur ditik
    dots = os.path.join(here, "dots.png")
    if not os.path.exists(dots):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (512, 512), (245, 110, 165)); d = ImageDraw.Draw(im)
        for y in range(0, 512, 40):
            for x in range(0, 512, 40):
                ox = 20 if (y // 40) % 2 else 0
                d.ellipse([x + ox - 7, y - 7, x + ox + 7, y + 7], fill=(255, 245, 250))
        im.save(dots)
    P["basket"] = mat("basket", (1, 1, 1), 0.4, coat=0.3, tex=dots, tex_scale=2.5)
    return P


# ------------------------------------------------------------------ watak: kanak-kanak (rujukan gambar)
def kid(P, loc=(0, 0, 0), rotz=0.0, mouth="o"):
    """Kanak-kanak perempuan chibi: rambut gelap paras bahu, berponi tepi,
    pijama berkolar corak bunga, kaki ayam. Pulangkan dict tulang (empties)."""
    R = empty("kid", loc, rot=(0, 0, rotz))
    # kaki
    legs = {}
    for s in (-1, 1):
        leg = empty(f"leg{s}", (s * 0.17, 0, 0.62), R); legs[s] = leg
        sphere("pant", (0, 0, -0.27), (0.17, 0.17, 0.33), P["floral"], leg)
        sphere("cuff", (0, 0, -0.52), (0.15, 0.15, 0.05), P["floral"], leg)
        sphere("foot", (0, -0.07, -0.58), (0.12, 0.17, 0.08), P["skin"], leg)
        for t in range(4):
            sphere("toe", (-0.06 + t * 0.04 * s * s, -0.22, -0.6), (0.025, 0.03, 0.025), P["skin"], leg, seg=12)
    # badan
    body = empty("body", (0, 0, 0.62), R)
    sphere("hips", (0, 0, 0.06), (0.32, 0.27, 0.2), P["floral"], body)
    t = sphere("torso", (0, 0, 0.33), (0.33, 0.27, 0.36), P["floral"], body)
    for s in (-1, 1):  # kolar
        sphere("collar", (s * 0.1, -0.2, 0.62), (0.13, 0.04, 0.07), P["floral"], body, rot=(0.3, 0, s * 0.6))
        sphere("collarpipe", (s * 0.1, -0.215, 0.615), (0.135, 0.03, 0.072), P["piping"], body, rot=(0.3, 0, s * 0.6)).scale.y = 0.02
    for i in range(3):  # butang
        sphere("btn", (0, -0.27 + i * 0.0, 0.45 - i * 0.13), (0.025, 0.012, 0.025), P["white"], body, seg=12)
    # tangan
    arms = {}
    for s in (-1, 1):
        sh = empty(f"arm{s}", (s * 0.33, 0, 0.55), body, rot=(0, s * 0.35, 0))
        sphere("sleeve", (0, 0, -0.22), (0.11, 0.11, 0.28), P["floral"], sh)
        sphere("cuffr", (0, 0, -0.47), (0.1, 0.1, 0.04), P["piping"], sh)
        sphere("hand", (0, 0, -0.55), (0.085, 0.07, 0.095), P["skin"], sh)
        arms[s] = sh
    # kepala
    head = empty("head", (0, 0, 1.38), body)
    eyes, shut, mouths = {}, {}, {}
    sphere("neck", (0, 0, -0.38), (0.11, 0.11, 0.12), P["skin"], head)
    sphere("face", (0, 0, 0.0), (0.56, 0.52, 0.55), P["skin"], head)
    for s in (-1, 1):
        sphere("ear", (s * 0.55, 0.02, -0.04), (0.08, 0.05, 0.11), P["skin"], head)
        # mata besar, coklat gelap — dalam empty "eye" supaya boleh pejam (skala Z)
        ey = empty(f"eye{s}", (s * 0.2, -0.45, -0.03), head); eyes[s] = ey
        sphere("eyewhite", (0, 0.02, 0.01), (0.13, 0.08, 0.135), P["white"], ey)
        sphere("iris", (0, -0.035, 0), (0.105, 0.05, 0.115), P["iris"], ey)
        sphere("pupil", (0, -0.07, -0.005), (0.065, 0.03, 0.07), P["eye"], ey)
        sphere("glint", (-0.035, -0.105, 0.05), (0.028, 0.012, 0.03), P["glint"], ey, seg=12)
        sphere("glint2", (0.035, -0.1, -0.04), (0.012, 0.008, 0.012), P["glint"], ey, seg=12)
        sphere("lash", (0, -0.02, 0.115), (0.13, 0.05, 0.025), P["hair"], ey, rot=(0, s * 0.18, 0))
        # garis mata tertutup (lengkung senyum), skala 0 bila mata buka
        cl = empty(f"shut{s}", (s * 0.2, -0.5, -0.04), head); shut[s] = cl; cl.scale = (0, 0, 0)
        torus("shutarc", (0, 0, 0.03), 0.09, 0.018, P["hair"], cl, rot=(math.pi / 2, 0, 0)).scale = (1, 1, 0.55)
        sphere("shutmask", (0, 0.01, 0.075), (0.12, 0.03, 0.075), P["skin"], cl)
        sphere("brow", (s * 0.21, -0.48, 0.19), (0.075, 0.02, 0.015), P["hair"], head, rot=(0, s * 0.18, 0))
        sphere("cheek", (s * 0.34, -0.4, -0.17), (0.1, 0.03, 0.06), P["cheek"], head)
    sphere("nose", (0, -0.535, -0.12), (0.045, 0.035, 0.035), P["skin"], head)
    # mulut: tiga bentuk, tukar dengan skala (0/1)
    mo = empty("mouth_o", (0, -0.49, -0.28), head); mouths["o"] = mo
    sphere("m", (0, 0, 0.01), (0.055, 0.03, 0.04), P["mouth"], mo)
    sphere("lipl", (0, 0, -0.025), (0.05, 0.025, 0.015), P["lip"], mo)
    ms = empty("mouth_smile", (0, -0.5, -0.27), head); mouths["smile"] = ms
    sphere("m", (0, 0, 0), (0.11, 0.03, 0.045), P["mouth"], ms)
    sphere("mtop", (0, -0.02, 0.025), (0.12, 0.03, 0.03), P["skin"], ms)
    ml = empty("mouth_laugh", (0, -0.49, -0.29), head); mouths["laugh"] = ml
    sphere("m", (0, 0, 0), (0.12, 0.035, 0.09), P["mouth"], ml)
    sphere("tongue", (0, -0.015, -0.045), (0.07, 0.03, 0.035), P["lip"], ml)
    sphere("mtop", (0, -0.025, 0.06), (0.14, 0.03, 0.04), P["skin"], ml)
    for k, e in mouths.items(): e.scale = (1, 1, 1) if k == mouth else (0, 0, 0)
    # rambut: tempurung + helaian ke bahu + poni tepi
    hair = empty("hair", (0, 0, 0), head)
    sphere("cap", (0, 0.08, 0.1), (0.58, 0.55, 0.52), P["hair"], hair, rot=(0.15, 0, 0))
    sphere("back", (0, 0.22, -0.2), (0.55, 0.38, 0.48), P["hair"], hair)
    import random; rnd = random.Random(7)
    for i in range(11):  # hujung helaian ke bahu, sedikit serabut
        a = math.radians(-105 + i * (210 / 10))
        x, y = math.sin(a) * 0.52, math.cos(a) * 0.36 + 0.12
        L = 0.3 + rnd.random() * 0.1
        sphere("lock", (x, y, -0.42 - rnd.random() * 0.05), (0.17, 0.14, L), P["hair"], hair,
               rot=(math.cos(a) * 0.2, -math.sin(a) * 0.45 + rnd.uniform(-0.15, 0.15), 0))
    # poni tersisir ke tepi: kepingan nipis lebar atas dahi
    for i in range(8):  # poni: helaian runcing, tersisir sedikit ke kanan
        x = -0.36 + i * 0.1
        sphere("bang", (x, -0.43 + abs(x) * 0.25, 0.27 - abs(x) * 0.12), (0.085, 0.07, 0.2), P["hair"], hair,
               rot=(0.35, -0.35 - x * 0.6, 0))
    for s in (-1, 1):  # helaian depan telinga
        sphere("sidelock", (s * 0.52, -0.18, -0.22), (0.11, 0.1, 0.36), P["hair"], hair, rot=(0.12, s * 0.2, 0))
    return {"root": R, "body": body, "head": head, "arms": arms, "legs": legs, "eyes": eyes, "shut": shut, "mouths": mouths}


# ------------------------------------------------------------------ watak: kawan kuning (rekaan asal)
def buddy(P, loc=(0, 0, 0), scale=1.0, rotz=0.0):
    """Kawan kuning bulat — telinga bulat beruang dengan dalam pink, ekor bulat.
    Rekaan asal (bukan watak berhak cipta)."""
    R = empty("buddy", loc, rot=(0, 0, rotz)); R.scale = (scale,) * 3
    B = empty("bbody", (0, 0, 0), R)   # badan (untuk squash & stretch)
    sphere("body", (0, 0, 0.62), (0.55, 0.5, 0.6), P["yellow"], B)
    sphere("belly", (0, -0.3, 0.5), (0.36, 0.25, 0.36), mat("belly", (1.0, 0.88, 0.55), 0.5, sss=0.1), B)
    eyes, shut, arms = {}, {}, {}
    for s in (-1, 1):
        sphere("ear", (s * 0.34, 0.05, 1.15), (0.18, 0.12, 0.2), P["yellow"], B, rot=(0, s * 0.5, 0))
        sphere("earin", (s * 0.33, -0.05, 1.15), (0.1, 0.04, 0.12), P["pinkin"], B, rot=(0, s * 0.5, 0))
        ey = empty(f"beye{s}", (s * 0.19, -0.45, 0.82), B); eyes[s] = ey
        sphere("eye", (0, 0.01, 0), (0.075, 0.04, 0.095), P["eye"], ey)
        sphere("glint", (-0.02, -0.03, 0.04), (0.024, 0.012, 0.028), P["glint"], ey, seg=12)
        cl = empty(f"bshut{s}", (s * 0.19, -0.47, 0.8), B); shut[s] = cl; cl.scale = (0, 0, 0)
        torus("shutarc", (0, 0, 0.02), 0.06, 0.014, P["eye"], cl, rot=(math.pi / 2, 0, 0)).scale = (1, 1, 0.55)
        sphere("shutmask", (0, 0.008, 0.05), (0.08, 0.02, 0.05), P["yellow"], cl)
        sphere("cheek", (s * 0.34, -0.37, 0.64), (0.1, 0.05, 0.1), P["red"], B)
        ar = empty(f"barm{s}", (s * 0.42, -0.12, 0.62), B, rot=(0.4, s * -0.6, 0)); arms[s] = ar
        sphere("arm", (0, 0, -0.12), (0.1, 0.1, 0.17), P["yellow"], ar)
        sphere("foot", (s * 0.22, -0.1, 0.06), (0.15, 0.2, 0.07), P["yellow"], R)
    sphere("nose", (0, -0.5, 0.72), (0.03, 0.02, 0.02), P["eye"], B, seg=12)
    mouths = {}
    ms = empty("bmouth_smile", (0, -0.49, 0.64), B); mouths["smile"] = ms
    sphere("smile", (0, 0, 0), (0.07, 0.02, 0.03), P["mouth"], ms)
    ml = empty("bmouth_laugh", (0, -0.48, 0.62), B); mouths["laugh"] = ml; ml.scale = (0, 0, 0)
    sphere("m", (0, 0, 0), (0.1, 0.03, 0.08), P["mouth"], ml)
    sphere("tongue", (0, -0.012, -0.04), (0.06, 0.025, 0.03), P["pinkin"], ml)
    sphere("tail", (0, 0.5, 0.45), (0.12, 0.12, 0.12), P["yellow"], B)
    return {"root": R, "body": B, "eyes": eyes, "shut": shut, "arms": arms, "mouths": mouths}


# ------------------------------------------------------------------ prop: basikal kanak-kanak pink
def bicycle(P, loc=(0, 0, 0), rotz=0.0, wheel_r=0.42):
    """Basikal kanak-kanak: rangka step-through pink, bakul bertitik, roda sokong,
    tempat duduk belakang. Paksi panjang = X tempatan."""
    B = empty("bike", loc, rot=(0, 0, rotz))
    r = wheel_r; ax = r + 0.02
    REAR, FRONT = (-0.62, 0, ax), (0.62, 0, ax)
    wheels = []
    for nm, c in (("rear", REAR), ("front", FRONT)):
        w = empty(nm + "wheel", c, B); wheels.append(w)
        torus("tyre", (0, 0, 0), r, 0.055, P["tyre"], w, rot=(math.pi / 2, 0, 0))
        torus("rim", (0, 0, 0), r - 0.06, 0.022, P["bikepink"], w, rot=(math.pi / 2, 0, 0))
        cyl("hub", (0, 0, 0), 0.05, 0.12, P["chrome"], w, rot=(math.pi / 2, 0, 0))
        for k in range(16):
            a = k * 2 * math.pi / 16
            tube("spoke", (0, 0, 0), (math.cos(a) * (r - 0.07), 0, math.sin(a) * (r - 0.07)), 0.006, P["chrome"], w, verts=6)
        # spakbor (separuh torus)
        f = torus("fender", (0, 0, 0), r + 0.06, 0.03, P["bikepink"], w, rot=(math.pi / 2, 0, 0))
        f.scale = (1, 1, 1)
    BB = (-0.05, 0, 0.42); SEAT = (-0.3, 0, 1.12); HEAD = (0.45, 0, 1.0); HEADTOP = (0.43, 0, 1.18)
    pink = P["bikepink"]
    tube("seattube", BB, SEAT, 0.045, pink, B)
    tube("downtube", BB, HEAD, 0.05, pink, B)
    tube("toptube", (-0.2, 0, 0.82), (0.44, 0, 0.92), 0.04, pink, B)
    for s in (-1, 1):
        tube("chainstay", BB, (REAR[0], s * 0.06, REAR[2]), 0.028, pink, B)
        tube("seatstay", (-0.26, 0, 0.98), (REAR[0], s * 0.06, REAR[2]), 0.025, pink, B)
        tube("fork", (HEAD[0], s * 0.03, HEAD[2]), (FRONT[0], s * 0.06, FRONT[2]), 0.028, pink, B)
    tube("headtube", HEAD, HEADTOP, 0.05, pink, B)
    tube("stem", HEADTOP, (0.38, 0, 1.42), 0.03, P["tyre"], B)
    tube("bar", (0.36, -0.32, 1.45), (0.36, 0.32, 1.45), 0.025, P["tyre"], B)
    for s in (-1, 1):
        sphere("grip", (0.34, s * 0.34, 1.45), (0.04, 0.09, 0.04), P["tyre"], B)
    sphere("bell", (0.38, -0.2, 1.5), (0.04, 0.04, 0.03), P["chrome"], B)
    sphere("saddle", (SEAT[0] - 0.02, 0, SEAT[2] + 0.05), (0.2, 0.12, 0.05), P["lightpink"], B)
    rbox("rackseat", (-0.66, 0, 0.98), (0.36, 0.26, 0.07), P["lightpink"], B, bev=0.03)
    tube("rackleg", (-0.55, 0, 0.95), (REAR[0], 0, REAR[2]), 0.015, P["white"], B)
    cyl("chainguard", (BB[0] - 0.15, -0.07, BB[2]), 0.2, 0.03, pink, B, rot=(math.pi / 2, 0, 0))
    torus("chainring", (BB[0], -0.09, BB[2]), 0.1, 0.02, P["white"], B, rot=(math.pi / 2, 0, 0))
    for s in (-1, 1):
        tube("crank", (BB[0], s * 0.1, BB[2]), (BB[0] + s * 0.1, s * 0.12, BB[2] - s * 0.12), 0.018, P["tyre"], B)
        rbox("pedal", (BB[0] + s * 0.1, s * 0.17, BB[2] - s * 0.12), (0.12, 0.1, 0.03), P["tyre"], B, bev=0.01)
    # bakul depan
    bk = cyl("basket", (0.66, 0, 1.3), 0.21, 0.26, P["basket"], B)
    bk.scale = (1, 1.2, 1)
    torus("basketrim", (0.66, 0, 1.43), 0.21, 0.018, P["white"], B).scale = (1, 1.2, 1)
    # roda sokong
    for s in (-1, 1):
        tube("trainarm", (REAR[0], s * 0.08, REAR[2]), (REAR[0] - 0.05, s * 0.3, 0.17), 0.015, P["tyre"], B)
        torus("trainwheel", (REAR[0] - 0.05, s * 0.32, 0.16), 0.12, 0.04, P["tyre"], B, rot=(math.pi / 2, 0, 0))
        cyl("trainhub", (REAR[0] - 0.05, s * 0.32, 0.16), 0.09, 0.05, P["lightpink"], B, rot=(math.pi / 2, 0, 0))
    return {"root": B, "wheels": wheels, "basket": (0.66, 0, 1.43)}


# ------------------------------------------------------------------ persekitaran
def world_sky(top=(0.25, 0.55, 0.95), bottom=(0.85, 0.93, 1.0), strength=0.9):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*bottom, 1); e[1].position = 0.45; e[1].color = (*top, 1)
    nt.links.new(ramp.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = strength


def lights(sun=1.8, fill=110, face=260, face_at=(-0.7, 0, 1.9)):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(58), math.radians(8), math.radians(-30)))
    s = bpy.context.object; s.data.energy = sun; s.data.angle = math.radians(8)
    bpy.ops.object.light_add(type='AREA', location=(0, -6, 3.5), rotation=(math.radians(70), 0, 0))
    a = bpy.context.object; a.data.energy = fill; a.data.size = 5; a.data.color = (1, 0.92, 0.85)
    bpy.ops.object.light_add(type='AREA', location=(3, 4, 4), rotation=(math.radians(-60), 0, math.radians(150)))
    k = bpy.context.object; k.data.energy = 220; k.data.size = 3; k.data.color = (0.85, 0.9, 1.0)  # rim light
    bpy.ops.object.light_add(type='AREA', location=(-2.5, -5, 3.2))
    f = bpy.context.object; f.data.energy = face; f.data.size = 2.5; f.data.color = (1, 0.93, 0.86)  # key muka
    look_at(f, face_at)
    return s, a, k


def park(P, seed=1):
    import random; rnd = random.Random(seed)
    g = cyl("ground", (0, 0, -0.5), 60, 1, P["grass"], verts=96)
    rbox("path", (2.2, 6, 0.005), (1.6, 30, 0.02), P["path"], bev=0.005, rot=(0, 0, 0.25))
    for (x, y, sc) in [(-3.6, 4, 1.2), (4.2, 6, 1.4), (-6, 9, 1.6), (6.5, 12, 1.5)]:
        cyl("trunk", (x, y, 1.2 * sc), 0.18 * sc, 2.4 * sc, P["wood"])
        for (dx, dz, r) in [(0, 2.9, 1.1), (-0.6, 2.4, 0.8), (0.6, 2.5, 0.85)]:
            subsurf(sphere("leaf", (x + dx * sc, y, dz * sc), (r * sc,) * 3, P["leaf"], seg=16), 1)
    for _ in range(60):
        x, y = rnd.uniform(-5, 5), rnd.uniform(-2, 8)
        if abs(x - (y - 2) * 0.15) < 1.8: continue
        m = P["flowerA"] if rnd.random() < 0.5 else P["flowerB"]
        tube("stem", (x, y, 0), (x, y, 0.15), 0.01, P["leaf"], verts=6)
        for k in range(5):
            a = k * 1.2566
            sphere("petal", (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, 0.16), (0.045, 0.045, 0.02), m, seg=10)
        sphere("fc", (x, y, 0.17), (0.03, 0.03, 0.02), P["flowerB"] if m is P["flowerA"] else P["white"], seg=10)
    for (x, y, z) in [(2.5, 14, 6.5), (-3, 16, 7.5), (6, 18, 5.5)]:
        for (dx, r) in [(-0.8, 0.7), (0, 1.0), (0.8, 0.7)]:
            sphere("cloud", (x + dx, y, z), (r, r * 0.8, r * 0.7), P["cloud"], seg=16)


def camera(loc, target, lens=40, fstop=2.8):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object; bpy.context.scene.camera = cam; look_at(cam, target)
    cam.data.lens = lens; cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length; cam.data.dof.aperture_fstop = fstop
    return cam


def render_settings(w, h, spp, out):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = -0.35
    sc.render.filepath = out
