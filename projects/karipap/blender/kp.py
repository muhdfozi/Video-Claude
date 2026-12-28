"""Prop & set 3D untuk video karipap (Blender bpy).
Guna semula kit.py / realism.py dari projek raysha-mg dan toy3d dari tools/blender."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "projects", "raysha-mg", "blender"))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import toy3d as T
import kit as K
from kit import kf, ease, lerp, vlerp, M, text3d, FONT_B

FONT_P = os.path.join(ROOT, "assets", "fonts", "Poppins-ExtraBold.ttf")
FONT_PB = os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")


# ------------------------------------------------------------------ bahan khas
def _nodes(m):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; return nt, b


def pastry_mat(name="pastry", raw=False, edge=False):
    """Kulit karipap: perang keemasan, lepuh halus, kilat minyak. edge=True untuk kelim (lebih perang)."""
    if name in K._M: return K._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 22; nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    if raw:
        e[0].position = 0.35; e[0].color = (0.88, 0.76, 0.55, 1); e[1].position = 0.7; e[1].color = (0.96, 0.88, 0.7, 1)
    elif edge:
        e[0].position = 0.3; e[0].color = (0.3, 0.11, 0.025, 1); e[1].position = 0.75; e[1].color = (0.55, 0.26, 0.06, 1)
    else:
        e[0].position = 0.3; e[0].color = (0.42, 0.17, 0.035, 1); e[1].position = 0.72; e[1].color = (0.7, 0.36, 0.09, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    # tompok garing kecil (lebih gelap)
    sp = nt.nodes.new("ShaderNodeTexVoronoi"); sp.inputs["Scale"].default_value = 55
    nt.links.new(tc.outputs["Object"], sp.inputs["Vector"])
    spm = nt.nodes.new("ShaderNodeMapRange"); spm.inputs["From Min"].default_value = 0.0; spm.inputs["From Max"].default_value = 0.18
    spm.inputs["To Min"].default_value = 0.0 if not raw else 0.85; spm.inputs["To Max"].default_value = 1.0
    nt.links.new(sp.outputs["Distance"], spm.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 0.35
    nt.links.new(ramp.outputs[0], mul.inputs[6])
    inv = nt.nodes.new("ShaderNodeMix"); inv.data_type = 'RGBA'; inv.inputs[6].default_value = (0.55, 0.3, 0.12, 1); inv.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(spm.outputs["Result"], inv.inputs[0]); nt.links.new(inv.outputs[2], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    # lepuh / gelembung
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'SMOOTH_F1'; vo.inputs["Scale"].default_value = 42
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    fine = nt.nodes.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 140; fine.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'FLOAT'; mx.inputs[0].default_value = 0.45
    nt.links.new(vo.outputs["Distance"], mx.inputs[2]); nt.links.new(fine.outputs["Fac"], mx.inputs[3])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4 if raw else 0.9
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(mx.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    rn = nt.nodes.new("ShaderNodeMapRange"); rn.inputs["To Min"].default_value = 0.6 if raw else 0.28
    rn.inputs["To Max"].default_value = 0.85 if raw else 0.6
    nt.links.new(fine.outputs["Fac"], rn.inputs["Value"]); nt.links.new(rn.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Scale"].default_value = 0.008
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.3)
    if not raw:
        b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.22
    K._M[name] = m
    return m


def tile_mat(name="tiles", col=(0.93, 0.93, 0.9), grout=(0.6, 0.6, 0.58), scale=6.0):
    if name in K._M: return K._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*col, 1); br.inputs["Color2"].default_value = (col[0] * 0.95, col[1] * 0.95, col[2] * 0.93, 1)
    br.inputs["Mortar"].default_value = (*grout, 1); br.offset = 0.5
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5; bump.invert = True
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.15; b.inputs["Coat Weight"].default_value = 0.5
    K._M[name] = m
    return m


def wood_mat(name="tabletop", c1=(0.42, 0.22, 0.1), c2=(0.62, 0.38, 0.18), rough=0.32):
    if name in K._M: return K._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.15, 1.0, 1.0)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'
    wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 3.5; wv.inputs["Detail"].default_value = 3
    wv.inputs["Detail Scale"].default_value = 2.5
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].color = (*c1, 1); e[1].color = (*c2, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = 0.4; b.inputs["Coat Roughness"].default_value = 0.12
    K._M[name] = m
    return m


def glass_mat(name="glass", tint=(1, 1, 1), rough=0.02):
    if name in K._M: return K._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _nodes(m)
    b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = 1.45
    K._M[name] = m
    return m


def image_mat(name, path, rough=0.4, emit=0.0):
    if name in K._M: return K._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _nodes(m)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(path, check_existing=True)
    ti.extension = 'CLIP'
    nt.links.new(ti.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    K._M[name] = m
    return m


SKIP_EXTRA = {"pastry", "pastryraw", "pastryedge", "tiles", "tabletop", "glass", "oil", "frost", "plastic", "label"}


# ------------------------------------------------------------------ karipap
_KP_MESH = {}


def _karipap_mesh(raw=False):
    key = "raw" if raw else "fried"
    if key in _KP_MESH: return _KP_MESH[key]
    R, Tk = 0.5, 0.2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=56, ring_count=28, radius=1)
    o = bpy.context.object; o.scale = (R, Tk, R * 0.82)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0.0), plane_no=(0, 0, 1), clear_inner=True)
    edges = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    # sedikit tidak sekata (buatan tangan)
    rnd = random.Random(3)
    for v in bm.verts:
        v.co.y *= 1.0 + 0.25 * max(0, 1 - v.co.z / (R * 0.82)) ** 2  # perut bawah lebih tembam (inti)
    bm.to_mesh(o.data); bm.free()
    sub = o.modifiers.new("s", 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    bpy.ops.object.shade_smooth()
    mat = pastry_mat("pastryraw" if raw else "pastry", raw)
    o.data.materials.append(mat)
    parts = [o]
    # kelim berpintal sepanjang lengkung (macam tali)
    emat = pastry_mat("pastryraw" if raw else "pastryedge", raw, edge=not raw)
    N = 30
    for i in range(N):
        th = math.pi * (0.04 + 0.92 * i / (N - 1))
        p = Vector((R * 0.96 * math.cos(th), 0, R * 0.82 * 0.96 * math.sin(th)))
        tang = Vector((-math.sin(th), 0, math.cos(th) * 0.82)).normalized()
        rad = Vector((math.cos(th), 0, math.sin(th) * 0.82)).normalized()
        y = Vector((0, 1, 0))
        rot = Matrix((tang, y, rad)).transposed().to_4x4() @ Matrix.Rotation(0.5, 4, 'Y') @ Matrix.Rotation(0.3, 4, 'X')
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=p)
        q = bpy.context.object; q.scale = (0.072, 0.046, 0.034)
        q.rotation_euler = rot.to_euler(); q.data.materials.append(emat)
        bpy.ops.object.shade_smooth(); parts.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in parts: q.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    bpy.ops.object.convert(target='MESH')
    o.name = "karipap_" + key
    me = o.data
    bpy.data.objects.remove(o)
    _KP_MESH[key] = me
    return me


def karipap(loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, raw=False, parent=None, name="kp"):
    me = _karipap_mesh(raw)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s)
    if parent: o.parent = parent
    return o


def karipap_flat(loc=(0, 0, 0), yaw=0.0, s=1.0, raw=False, parent=None, tilt=(0.0, 0.0)):
    """Karipap terbaring (bentuk bulan separa dilihat dari atas)."""
    return karipap((loc[0], loc[1], loc[2] + 0.24 * s), (math.pi / 2 + tilt[0], tilt[1], yaw), s, raw, parent)


def bowl(name, loc, r, depth, m, thick=0.04):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, 0))
    o = bpy.context.object; o.scale = (r, r, depth); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
    bm.to_mesh(o.data); bm.free()
    sol = o.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = thick
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.location = loc; o.name = name
    return o


def karipap_pile(center, n, radius, seed=1, s=0.5, base_z=0.0, raw=False, parent=None):
    """Timbunan karipap terbaring berlapis (piramid) — pulangkan senarai objek."""
    rnd = random.Random(seed); objs = []
    layer, z = 0, base_z
    while len(objs) < n:
        rr = max(0.05, radius * (1 - layer * 0.3))
        cnt = max(1, int((rr / (0.36 * s)) ** 2 * 1.1))
        for i in range(cnt):
            if len(objs) >= n: break
            a = rnd.uniform(0, 6.283); d = rr * math.sqrt(rnd.random())
            p = (center[0] + d * math.cos(a), center[1] + d * math.sin(a), z)
            objs.append(karipap_flat(p, rnd.uniform(0, 6.28), s * rnd.uniform(0.92, 1.06), raw, parent, (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3))))
        layer += 1; z += 0.3 * s
    return objs


# ------------------------------------------------------------------ prop
def plate(loc, r=0.9, parent=None, col=(0.97, 0.97, 0.95)):
    m = M("ceramic", col, 0.12, coat=0.8)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=0.05, location=(loc[0], loc[1], loc[2] + 0.025))
    o = bpy.context.object; o.data.materials.append(m)
    bev = o.modifiers.new("b", 'BEVEL'); bev.width = 0.02; bev.segments = 3
    bpy.ops.object.shade_smooth()
    t = T.torus("rim", (loc[0], loc[1], loc[2] + 0.05), r * 0.98, 0.03, m)
    if parent: o.parent = parent; t.parent = parent
    return o


def tray(loc, w=1.8, d=1.2, parent=None, col=(0.75, 0.75, 0.78)):
    m = M("steel", col, 0.25, coat=0.3)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    o = T.rbox("tray", (loc[0], loc[1], loc[2] + 0.02), (w, d, 0.04), m, bev=0.02)
    for sx in (-1, 1):
        T.rbox("trayw", (loc[0] + sx * w / 2, loc[1], loc[2] + 0.06), (0.04, d, 0.12), m, bev=0.015, parent=parent)
    for sy in (-1, 1):
        T.rbox("trayw", (loc[0], loc[1] + sy * d / 2, loc[2] + 0.06), (w, 0.04, 0.12), m, bev=0.015, parent=parent)
    if parent: o.parent = parent
    return o


def label_tex(path, lines, size=(512, 512), bg=(250, 245, 230), fg=(30, 30, 30), font=None, accent=None):
    """Hasilkan tekstur label (PNG) dengan PIL."""
    from PIL import Image, ImageDraw, ImageFont
    if os.path.exists(path): return path
    im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im)
    if accent: d.rectangle((0, 0, size[0], int(size[1] * 0.22)), fill=accent)
    y = size[1] * 0.11
    for txt, sz, col in lines:
        f = ImageFont.truetype(font or FONT_P, sz)
        d.text((size[0] / 2, y), txt, font=f, fill=col or fg, anchor="mm"); y += sz * 1.25
    im.save(path)
    return path


def label_plane(path, loc, size, rot=(math.pi / 2, 0, 0), parent=None, name="lab", rough=0.45, emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0], size[1], 1); o.name = name
    o.data.materials.append(image_mat("label_" + os.path.basename(path), path, rough, emit))
    if parent: o.parent = parent
    return o


TEX = os.path.join(HERE, "tex")
os.makedirs(TEX, exist_ok=True)


def flour_bag(loc, rotz=0.0):
    p = label_tex(os.path.join(TEX, "tepung.png"), [("TEPUNG", 96, (255, 255, 255)), ("GANDUM", 64, (180, 40, 40)), ("1 kg", 60, (60, 60, 60))],
                  accent=(200, 50, 50))
    o = T.rbox("flour", (loc[0], loc[1], loc[2] + 0.55), (0.7, 0.4, 1.1), M("paperbag", (0.95, 0.93, 0.88), 0.85), bev=0.08)
    label_plane(p, (0, -0.205, 0.05), (0.6, 0.6), parent=o)
    o.rotation_euler.z = rotz; return o


def tub(loc, label, col=(1, 0.85, 0.2), r=0.32, h=0.3):
    p = label_tex(os.path.join(TEX, f"tub_{label}.png"), [(label, 110, (120, 60, 0))], size=(512, 256), bg=tuple(int(c * 255) for c in col))
    m = image_mat("label_" + label, p, 0.35)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    o.rotation_euler.z = -math.pi / 2
    lid = T.cyl("lid", (loc[0], loc[1], loc[2] + h + 0.02), r * 1.03, 0.05, M("lidw", (0.97, 0.97, 0.97), 0.3))
    return o


def potato(loc, s=0.2, seed=0):
    rnd = random.Random(seed)
    m = M("potato", (0.62, 0.45, 0.27), 0.8)
    o = T.sphere("pot", loc, (s * rnd.uniform(1.1, 1.4), s, s * 0.85), m)
    o.rotation_euler = (0, 0, rnd.uniform(0, 3)); return o


def onion(loc, s=0.16, red=True):
    m = M("onionr" if red else "oniony", (0.55, 0.16, 0.25) if red else (0.8, 0.55, 0.25), 0.35, coat=0.3)
    o = T.sphere("oni", (loc[0], loc[1], loc[2] + s), (s, s, s * 0.9), m)
    T.cyl("onitip", (loc[0], loc[1], loc[2] + s * 1.9), s * 0.12, s * 0.4, m)
    return o


def bottle_oil(loc, h=1.4):
    g = M("oil", (1.0, 0.75, 0.15), 0.05)
    b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 0.9; b.inputs["IOR"].default_value = 1.47
    o = T.cyl("oilb", (loc[0], loc[1], loc[2] + h * 0.42), 0.18, h * 0.84, g)
    T.cyl("oilneck", (loc[0], loc[1], loc[2] + h * 0.9), 0.07, h * 0.16, g)
    T.cyl("oilcap", (loc[0], loc[1], loc[2] + h), 0.08, 0.06, M("capr", (0.9, 0.15, 0.1), 0.3))
    p = label_tex(os.path.join(TEX, "minyak.png"), [("MINYAK", 80, (255, 255, 255)), ("MASAK", 70, (255, 230, 120))], size=(512, 256), bg=(30, 120, 60))
    lab = T.cyl("oillab", (loc[0], loc[1], loc[2] + h * 0.45), 0.185, h * 0.3, image_mat("label_oil", p, 0.4))
    return o


def spice_pack(loc, rotz=0.3):
    p = label_tex(os.path.join(TEX, "kari.png"), [("SERBUK", 70, (255, 240, 200)), ("KARI", 120, (255, 220, 60))], size=(400, 512), bg=(170, 60, 20))
    o = T.rbox("spice", (loc[0], loc[1], loc[2] + 0.35), (0.45, 0.12, 0.7), M("spicebg", (0.67, 0.24, 0.08), 0.5), bev=0.03)
    label_plane(p, (0, -0.065, 0), (0.42, 0.66), parent=o)
    o.rotation_euler.z = rotz; return o


def gas_tank(loc, s=1.0):
    m = M("gasbody", (0.85, 0.2, 0.2), 0.35, coat=0.5)
    o = T.cyl("gas", (loc[0], loc[1], loc[2] + 0.6 * s), 0.38 * s, 1.0 * s, m)
    T.sphere("gastop", (loc[0], loc[1], loc[2] + 1.1 * s), (0.38 * s, 0.38 * s, 0.18 * s), m)
    T.cyl("gasvalve", (loc[0], loc[1], loc[2] + 1.32 * s), 0.08 * s, 0.15 * s, M("brass", (0.85, 0.65, 0.25), 0.25))
    T.torus("gasring", (loc[0], loc[1], loc[2] + 1.35 * s), 0.25 * s, 0.03 * s, M("steel", (0.75, 0.75, 0.78), 0.25))
    return o


def plastic_mat():
    if "plastic" in K._M: return K._M["plastic"]
    m = bpy.data.materials.new("plastic"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1); b.inputs["Roughness"].default_value = 0.12
    b.inputs["Alpha"].default_value = 0.18; b.inputs["Coat Weight"].default_value = 0.6
    K._M["plastic"] = m
    return m


def plastic_bags(loc, n=3):
    m = plastic_mat()
    for i in range(n):
        T.rbox("bag", (loc[0] + i * 0.05, loc[1] + i * 0.04, loc[2] + 0.015 + i * 0.02), (0.6, 0.8, 0.02), m, bev=0.01)


def calculator(loc, rotz=0.0, s=1.0):
    body = M("calc", (0.15, 0.16, 0.18), 0.4)
    o = T.rbox("calc", (loc[0], loc[1], loc[2] + 0.06 * s), (0.9 * s, 1.3 * s, 0.12 * s), body, bev=0.04)
    o.rotation_euler.z = rotz
    scr = T.rbox("calcscr", (0, 0.38 * s, 0.07 * s), (0.75 * s, 0.32 * s, 0.02 * s), M("lcd", (0.62, 0.72, 0.58), 0.2), parent=o, bev=0.01)
    keys = []
    for r in range(4):
        for c in range(4):
            col = (0.95, 0.55, 0.15) if c == 3 else (0.85, 0.85, 0.86)
            k = T.rbox("key", ((c - 1.5) * 0.19 * s, (0.08 - r * 0.2) * s, 0.075 * s), (0.15 * s, 0.15 * s, 0.04 * s),
                       M("key_o" if c == 3 else "key_w", col, 0.35), parent=o, bev=0.02)
            keys.append(k)
    return o, keys


def coin(loc, r=0.45, label="RM1", rot=(math.pi / 2, 0, 0)):
    m = M("gold", (0.95, 0.72, 0.3), 0.18)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=r * 0.14, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m)
    bv = o.modifiers.new("b", 'BEVEL'); bv.width = r * 0.03; bv.segments = 3; bpy.ops.object.shade_smooth()
    for sgn in (1, -1):
        t = text3d(label, (0, 0, sgn * r * 0.075), r * 0.55, m, parent=o, rot=(0 if sgn > 0 else math.pi, 0, 0), extrude=r * 0.02, font=FONT_P)
        T.torus("coinrim", (0, 0, sgn * r * 0.07), r * 0.88, r * 0.03, m, parent=o)
    return o


# ------------------------------------------------------------------ set
def kitchen(night=False, window=True):
    """Meja dapur kayu + dinding jubin + tingkap cahaya pagi; latar kabur untuk bokeh."""
    tt = wood_mat()
    T.rbox("table", (0, 0, -0.1), (14, 8, 0.2), tt, bev=0.02)
    tiles = tile_mat()
    T.rbox("wall", (0, 3.2, 3), (16, 0.2, 7), tiles, bev=0.0)
    # rak & barang latar (bokeh)
    shelf = wood_mat("shelfwood", (0.5, 0.3, 0.15), (0.65, 0.42, 0.22), 0.5)
    T.rbox("shelf", (0, 2.95, 2.4), (7, 0.4, 0.08), shelf, bev=0.01)
    jars = [(0.85, 0.55, 0.2), (0.4, 0.6, 0.25), (0.9, 0.8, 0.6), (0.7, 0.2, 0.15)]
    for i, c in enumerate(jars):
        T.cyl("jar", (-2.4 + i * 1.3, 2.95, 2.75), 0.28, 0.62, glass_mat("jarg", (0.95, 0.98, 1.0), 0.05))
        T.cyl("jarin", (-2.4 + i * 1.3, 2.95, 2.68), 0.24, 0.45, M(f"jarc{i}", c, 0.8))
    T.cyl("kettle", (3.6, 2.5, 0.5), 0.45, 0.9, M("kettle", (0.85, 0.3, 0.25), 0.25, coat=0.6))
    pl = M("plantpot", (0.85, 0.5, 0.35), 0.7)
    T.cyl("pot", (-4.0, 2.6, 0.35), 0.35, 0.7, pl)
    for k in range(7):
        a = k * 0.9
        T.sphere("leafb", (-4.0 + 0.3 * math.cos(a), 2.6 + 0.3 * math.sin(a), 0.95 + 0.15 * (k % 3)), (0.28, 0.18, 0.12), M("leaf", (0.2, 0.5, 0.2), 0.6))
    if night:
        T.world_sky(top=(0.02, 0.03, 0.08), bottom=(0.05, 0.05, 0.1), strength=0.4)
        K.area((-1, -3, 4), (0, 0, 0.3), 260, 3, (1.0, 0.82, 0.6))
        K.point((2.5, 1.5, 2.5), 60, (1.0, 0.7, 0.45), 0.3)
    else:
        T.world_sky(top=(0.75, 0.82, 0.9), bottom=(0.95, 0.93, 0.88), strength=0.45)
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), math.radians(-25), math.radians(-35)))
        s = bpy.context.object; s.data.energy = 2.2; s.data.angle = math.radians(3); s.data.color = (1, 0.9, 0.75)
        K.area((-4, -4, 4), (0, 0, 0.4), 220, 5, (1, 0.96, 0.9))
        K.area((4, -1, 2.5), (0, 0, 0.4), 90, 3, (0.85, 0.92, 1.0))


def studio(col=(0.95, 0.75, 0.45), floor=(0.9, 0.7, 0.45)):
    """Latar studio lengkung (infinity cove) berwarna."""
    m = M("cove", col, 0.6); mf = M("covefloor", floor, 0.35, coat=0.3)
    T.rbox("floor", (0, 0, -0.1), (30, 30, 0.2), mf, bev=0.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=6, depth=30, location=(0, 6, 6), rotation=(0, math.pi / 2, 0))
    c = bpy.context.object; c.data.materials.append(m)
    T.rbox("back", (0, 12, 8), (30, 0.2, 16), m, bev=0.0)
    T.world_sky(top=col, bottom=col, strength=0.5)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), math.radians(-20), math.radians(-30)))
    s = bpy.context.object; s.data.energy = 2.6; s.data.angle = math.radians(3)
    K.area((-3, -4, 4), (0, 0, 0.5), 380, 4, (1, 0.95, 0.88))
    K.area((3, 2, 3), (0, 0, 0.5), 220, 3, (1.0, 0.85, 0.7))


def stall(P=None, empty=False, evening=False, quiet=False):
    """Gerai tepi jalan: kaunter, bekas kaca karipap, kuali atas dapur, payung, papan tanda."""
    asphalt = M("asphalt", (0.22, 0.23, 0.25), 0.75); pave = M("pave", (0.7, 0.68, 0.64), 0.8)
    T.rbox("road", (0, -6, -0.05), (60, 8, 0.1), asphalt, bev=0.0)
    T.rbox("kerb", (0, -1.9, 0.05), (60, 0.3, 0.3), M("kerbc", (0.85, 0.85, 0.82), 0.7), bev=0.02)
    T.rbox("walk", (0, 4, 0.0), (60, 12, 0.1), pave, bev=0.0)
    lane = M("lanepaint", (0.98, 0.95, 0.85), 0.5)
    for i in range(-8, 9):
        T.rbox("lane", (i * 3.5, -6, 0.01), (1.8, 0.15, 0.02), lane, bev=0.0)
    # rumah kedai di belakang
    for i, c in enumerate([(0.95, 0.85, 0.7), (0.8, 0.88, 0.9), (0.95, 0.78, 0.75), (0.85, 0.92, 0.8), (0.92, 0.9, 0.75)]):
        x = -14 + i * 7
        T.rbox("shop", (x, 10, 3.5), (6.8, 2, 7), M(f"shopw{i}", c, 0.85), bev=0.02)
        T.rbox("shopwin", (x, 8.95, 2.0), (5.0, 0.1, 2.6), glass_mat("shopglass", (0.6, 0.7, 0.8), 0.08), bev=0.0)
        T.rbox("awning", (x, 8.4, 4.0), (6.8, 1.2, 0.12), M(f"awn{i}", (0.9, 0.35, 0.25) if i % 2 else (0.25, 0.5, 0.8), 0.6), bev=0.01)
    # gerai
    wood = wood_mat("stallwood", (0.55, 0.33, 0.16), (0.72, 0.48, 0.25), 0.5)
    T.rbox("counter", (0, 1.0, 0.55), (3.6, 1.4, 1.1), wood, bev=0.03)
    T.rbox("countertop", (0, 1.0, 1.13), (3.8, 1.5, 0.06), M("steel", (0.75, 0.75, 0.78), 0.25), bev=0.01)
    # bekas kaca
    g = glass_mat("glass", (0.98, 1, 1), 0.02)
    T.rbox("case", (-0.6, 0.8, 1.55), (1.8, 1.0, 0.8), g, bev=0.02)
    T.rbox("casebase", (-0.6, 0.8, 1.19), (1.8, 1.0, 0.04), M("white", (0.97, 0.97, 0.97), 0.4), bev=0.01)
    kps = []
    if not empty:
        kps = karipap_pile((-0.6, 0.8, 1.21), 26, 0.62, seed=4, s=0.42)
    # dapur + kuali
    T.cyl("stove", (1.2, 1.0, 1.22), 0.45, 0.12, M("stovec", (0.15, 0.15, 0.16), 0.4))
    wok = M("wok", (0.08, 0.08, 0.09), 0.3)
    wok.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bowl("wok", (1.2, 1.0, 1.62), 0.6, 0.3, wok, 0.03)
    if not empty:
        oil = M("fryoil", (0.85, 0.55, 0.12), 0.05, coat=1.0)
        T.cyl("oilsurf", (1.2, 1.0, 1.52), 0.5, 0.02, oil)
        for i in range(4):
            karipap_flat((0.95 + 0.17 * i, 0.85 + 0.15 * (i % 2), 1.46), 0.8 * i, 0.36)
    gas_tank((2.4, 1.6, 0.0), 0.8)
    # payung
    pole = M("chrome", (0.9, 0.9, 0.92), 0.15)
    T.cyl("upole", (0, 1.8, 1.8), 0.05, 3.6, pole)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=2.8, radius2=0.05, depth=0.9, location=(0, 1.6, 3.8))
    u = bpy.context.object; u.data.materials.append(M("umb", (0.92, 0.25, 0.2), 0.6, sheen=0.4))
    # papan tanda
    p = label_tex(os.path.join(TEX, "sign.png"), [("KARIPAP", 150, (255, 230, 120)), ("PANAS-PANAS", 70, (255, 255, 255)), ("RM1 SEBIJI", 90, (255, 255, 255))],
                  size=(1024, 512), bg=(170, 40, 30))
    sign = T.rbox("sign", (0, 0.27, 0.6), (3.1, 0.05, 1.0), M("signbg", (0.67, 0.16, 0.12), 0.5), bev=0.01)
    label_plane(p, (0, 0.24, 0.6), (3.0, 0.9))
    if evening:
        K.light_sunset(); K.point((0, 1.5, 3.3), 120, (1.0, 0.75, 0.45), 0.2)
    else:
        K.light_day(2.4)
    return kps
