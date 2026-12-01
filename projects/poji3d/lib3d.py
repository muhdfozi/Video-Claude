"""Poji 3D — Blender (bpy) helpers for the "poji padu + 3D motion" look.

Real 3D, not 2D tricks: extruded/bevelled type with physically based gold, a glossy black showroom floor with
real reflections, softbox strips that the metal reflects, area-light shadows, depth of field and motion blur,
plus mechanical props (odometer drums that really roll, blocks that drop and settle, a 9-segment loan ring,
a salary disc whose 1/3 slice lifts out).
"""
import math, os
import bpy

MONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Montserrat-900-flat.ttf")  # overlaps removed: clean bevel fill
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
CHAMPAGNE = (0.90, 0.70, 0.40, 1)


def reset(res=(540, 960), fps=30, samples=16, blur=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.fps = fps
    sc.render.use_motion_blur = blur
    sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    return sc


def world(color=(0.004, 0.004, 0.005), strength=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    return w


def mat_principled(name, color, metallic=0.0, rough=0.3, coat=0.0, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if coat: b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = emission; b.inputs["Emission Strength"].default_value = estr
    return m


def gold(rough=0.18):
    return mat_principled("gold", CHAMPAGNE, metallic=1.0, rough=rough)


def black_gloss():
    return mat_principled("blackgloss", (0.006, 0.006, 0.007, 1), metallic=0.0, rough=0.08, coat=1.0)


def floor(size=60, mat=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object; f.data.materials.append(mat or black_gloss()); return f


def softbox(loc, rot, size=(6, 0.4), strength=6.0, color=(1, 0.95, 0.88)):
    """Emissive strip the metal reflects (invisible to camera)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    p = bpy.context.object; p.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new("softbox"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    p.data.materials.append(m); p.visible_camera = False
    return p


def area(loc, rot, energy=400, size=2.0, color=(1, 0.96, 0.9)):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot)
    L = bpy.context.object; L.data.energy = energy; L.data.size = size; L.data.color = color
    L.visible_glossy = False          # lights the set but never shows up as a white square in the floor
    return L


def studio(key=500, rim=250, front=True):
    """Overhead spotlight look of the showroom theme + reflection strips."""
    area((0, -1.5, 5.0), (math.radians(15), 0, 0), energy=key, size=3.0)
    if front:
        # big soft panel behind the camera: what flat gold faces mirror (this is what makes metal read as gold)
        softbox((0, -14, 2.4), (math.radians(90), 0, 0), size=(7, 2.4), strength=1.6, color=(1, 0.93, 0.82))
        area((1.5, -6, 3.5), (math.radians(60), 0, math.radians(15)), energy=key * 0.8, size=2.5)
    area((3.5, 3, 2.0), (math.radians(70), 0, math.radians(130)), energy=rim, size=1.5, color=(1, 0.85, 0.6))
    area((-3.5, 3, 2.0), (math.radians(70), 0, math.radians(-130)), energy=rim * 0.7, size=1.5, color=(1, 0.85, 0.6))
    softbox((0, 2.5, 3.2), (math.radians(60), 0, 0), size=(9, 0.25), strength=8)
    # champagne horizon glow line far back (poji padu signature)
    hz = softbox((0, 14, 0.02), (0, 0, 0), size=(30, 0.06), strength=40, color=(1, 0.72, 0.38))
    hz.visible_camera = True
    studio.horizon = hz


def cut_to(cam_b, frame, cam_a=None):
    """Hard cut: scene camera switches to cam_b at `frame` (timeline markers, works in animation renders)."""
    sc = bpy.context.scene
    if cam_a is not None:
        sc.timeline_markers.new("A", frame=1).camera = cam_a
    sc.timeline_markers.new("B", frame=frame).camera = cam_b


def show_from(obj, frame):
    """Hidden in render before `frame`, visible from it on."""
    obj.hide_render = True; obj.keyframe_insert("hide_render", frame=frame - 1)
    obj.hide_render = False; obj.keyframe_insert("hide_render", frame=frame)


def camera(loc, look_at=(0, 0, 0.6), lens=50, fstop=2.8, focus=None):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object; bpy.context.scene.camera = cam; cam.data.lens = lens
    tgt = bpy.data.objects.new("cam_target", None); bpy.context.collection.objects.link(tgt); tgt.location = look_at
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_object = focus or tgt
    return cam, tgt


def text3d(body, size=1.0, extrude=0.12, bevel=0.02, font=MONT, mat=None, align='CENTER', loc=(0, 0, 0), upright=True):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.object
    t.data.body = body; t.data.size = size; t.data.extrude = extrude
    t.data.bevel_depth = bevel; t.data.bevel_resolution = 3
    t.data.align_x = align; t.data.align_y = 'BOTTOM_BASELINE'
    t.data.font = bpy.data.fonts.load(font)
    if upright: t.rotation_euler = (math.radians(90), 0, 0)
    if mat: t.data.materials.append(mat)
    return t


def key(obj, frame, **props):
    """key(obj, 12, location=(..), rotation_euler=(..), scale=(..))"""
    for k, v in props.items():
        setattr(obj, k, v); obj.keyframe_insert(data_path=k, frame=frame)


def ease_all(obj, interp='BEZIER', easing='AUTO'):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = interp; kp.easing = easing


def back_out(obj):
    """Overshoot-and-settle on every key of obj (mechanical, physical feel)."""
    ad = obj.animation_data
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BACK'; kp.easing = 'EASE_OUT'; kp.back = 1.4


# ------------------------------------------------------------------ odometer drums
def drum_number(value_str, x0=0.0, z=0.55, y=0.0, digit_size=0.62, mat=None, core_mat=None, pitch=0.50, name="drum",
                bezel=True, prefix="RM"):
    """Row of real rolling drums. Returns [(pivot_empty, final_digit)]; punctuation is static.
    Each drum = 10 extruded digits lying on the drum surface 36 deg apart around X + a dark core.
    A black bezel with a champagne-lit window in front shows one digit band, like a real counter."""
    mat = mat or gold(); core_mat = core_mat or black_gloss()
    before = set(bpy.data.objects)
    cap = digit_size * 0.72
    r = cap / (2 * math.sin(math.radians(18))) * 1.04     # chord between digits >= glyph height
    chars = list(value_str)
    width = sum(pitch if c.isdigit() else pitch * 0.42 for c in chars)
    x = x0 - width / 2
    drums = []
    for c in chars:
        w = pitch if c.isdigit() else pitch * 0.42
        cx = x + w / 2
        if c.isdigit():
            piv = bpy.data.objects.new(f"{name}_piv", None); bpy.context.collection.objects.link(piv)
            piv.location = (cx, y, z)
            for d in range(10):
                t = text3d(str(d), size=digit_size, extrude=0.035, bevel=0.008, mat=mat)
                t.data.align_y = 'CENTER'
                ang = math.radians(36 * d)
                t.parent = piv
                t.location = (0, -r * math.cos(ang), -r * math.sin(ang))   # comes to the front at rot = -36*d
                t.rotation_euler = (math.radians(90) + ang, 0, 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.985, depth=w * 0.94,
                                                rotation=(0, math.radians(90), 0))
            core = bpy.context.object; core.parent = piv; core.data.materials.append(core_mat)
            drums.append((piv, int(c)))
        else:
            text3d(c, size=digit_size, extrude=0.035, bevel=0.008, mat=mat, loc=(cx, y - r - 0.02, z - cap * 0.5))
        x += w
    if bezel:
        bm = black_gloss(); em = mat_principled("edge", CHAMPAGNE, 1, 0.2, emission=CHAMPAGNE, estr=3.0)
        H = cap * 1.28; W = width + 0.35; D = 2 * r + 0.3
        # hood over the drums (hides their tops even from a high camera) + sill below: a real counter housing
        Tt = r - H / 2 + 0.06; Tb = r - H / 2 + 0.02
        for zz, T in ((z + H / 2 + Tt / 2, Tt), (z - H / 2 - Tb / 2, Tb)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x0, y - 0.02, zz)); b = bpy.context.object
            b.scale = (W, D, T); b.data.materials.append(bm)
            bv = b.modifiers.new("b", 'BEVEL'); bv.width = 0.02; bv.segments = 3
        if prefix:
            lab = text3d(prefix, size=0.22, extrude=0.03, bevel=0.006, mat=mat, align='LEFT',
                         loc=(x0 - W / 2 + 0.08, y - r - 0.15, z + H / 2 + Tt + 0.03))
        for zz in (z + H / 2, z - H / 2):                          # lit champagne window edges
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x0, y - r - 0.17, zz)); e = bpy.context.object
            e.scale = (W, 0.012, 0.014); e.data.materials.append(em)
    root = bpy.data.objects.new(f"{name}_root", None); bpy.context.collection.objects.link(root)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not root: ob.parent = root
    drum_number.root = root
    return drums, width, r


def rise(obj, f0, f1, depth=2.6):
    """Bring an assembly up through the (opaque) floor between f0 and f1, with a settle."""
    key(obj, 1, location=(0, 0, -depth)); key(obj, f0, location=(0, 0, -depth)); key(obj, f1, location=(0, 0, 0))
    back_out(obj)


def roll_drums(drums, f0, f1, spins=2, stagger=3):
    """Right-most digit spins most (like a real counter), all land exactly on their digit at f1 (+stagger)."""
    n = len(drums)
    for i, (piv, d) in enumerate(drums):
        extra = spins + (n - 1 - i)          # lower digits spin more
        start = 0.0                           # every drum starts on 0, like a reset counter
        end = -math.radians(36 * d + 360 * extra)
        key(piv, f0, rotation_euler=(start, 0, 0))
        key(piv, f1 + i * stagger, rotation_euler=(end, 0, 0))
        for fc in piv.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BACK'; kp.easing = 'EASE_OUT'; kp.back = 0.9


def render_anim(path, f0, f1):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = path
    bpy.ops.render.render(animation=True)


# ------------------------------------------------------------------ solids
def arc_prism(r0, r1, a0, a1, h, steps=24, name="arc"):
    """Ring segment (angles in degrees, 0 = +X, CCW) standing on z = 0 with height h."""
    import bmesh
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    ring = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ring.append((math.cos(a), math.sin(a)))
    outer = [bm.verts.new((r1 * c, r1 * s_, 0)) for c, s_ in ring]
    inner = [bm.verts.new((r0 * c, r0 * s_, 0)) for c, s_ in ring]
    for i in range(steps):
        bm.faces.new((outer[i], outer[i + 1], inner[i + 1], inner[i]))
    bm.normal_update()
    geom = bm.faces[:]
    ext = bmesh.ops.extrude_face_region(bm, geom=geom)
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    mod = ob.modifiers.new("bev", 'BEVEL'); mod.width = min(0.02, h * 0.2); mod.segments = 3
    return ob


def emissive_gold(name="glowgold", strength=0.0):
    m = mat_principled(name, CHAMPAGNE, metallic=1.0, rough=0.2, emission=CHAMPAGNE, estr=strength)
    return m


def anim_emission(mat, frames_values):
    b = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in frames_values:
        b.default_value = v; b.keyframe_insert("default_value", frame=f)
