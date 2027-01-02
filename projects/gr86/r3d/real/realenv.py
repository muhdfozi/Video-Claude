"""Pembantu 'rupa footage sebenar' untuk GR86 Bahagian 1 versi realistik (Blender Cycles).
Bahan PBR dari tekstur scan Poly Haven (CC0), langit HDRI sebenar, lensa fizikal, motion blur, AgX.
Aset dimuat turun ke cache oleh ph.py (tidak di-commit)."""
import bpy, math, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph

FPS = 24


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    return sc


# ------------------------------------------------------------------ bahan
def _img(nt, path, non_color=False, proj=None):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True)
    if non_color: n.image.colorspace_settings.name = 'Non-Color'
    if proj: n.projection = proj
    return n


def pbr(name, tex, scale=1.0, tint=None, rough_mul=1.0, rough_add=0.0, normal=1.0, coat=0.0, coat_rough=0.05, spec=0.5,
        metal=None, box=False, rot=0.0, res='2k', sat=1.0, bright=1.0):
    """Bahan PBR dari tekstur Poly Haven. scale = ulangan per meter (koordinat objek/UV)."""
    t = ph.tex(tex, res)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale); mp.inputs['Rotation'].default_value = (0, 0, rot)
    L.new(tc.outputs['Object' if box else 'UV'], mp.inputs['Vector'])
    proj = 'BOX' if box else None
    d = _img(nt, t['diff'], proj=proj); L.new(mp.outputs[0], d.inputs[0])
    col = d.outputs[0]
    hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = sat; hsv.inputs['Value'].default_value = bright
    L.new(col, hsv.inputs['Color']); col = hsv.outputs[0]
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1); L.new(col, mx.inputs[6]); col = mx.outputs[2]
    if 'ao' in t:
        ao = _img(nt, t['ao'], True, proj); L.new(mp.outputs[0], ao.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.7
        L.new(col, mx.inputs[6]); L.new(ao.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    L.new(col, b.inputs['Base Color'])
    if 'rough' in t:
        r = _img(nt, t['rough'], True, proj); L.new(mp.outputs[0], r.inputs[0])
        ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.use_clamp = True
        ma.inputs[1].default_value = rough_mul; ma.inputs[2].default_value = rough_add
        L.new(r.outputs[0], ma.inputs[0]); L.new(ma.outputs[0], b.inputs['Roughness'])
    if 'nor' in t and normal > 0:
        n = _img(nt, t['nor'], True, proj); L.new(mp.outputs[0], n.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = normal
        L.new(n.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
    if metal is not None: b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coat_rough
    return m


def mat(name, col, rough=0.5, metal=0.0, coat=0.0, coat_rough=0.03, emit=0.0, emit_col=None, spec=0.5, trans=0.0, ior=1.45,
        noise_bump=0.0, noise_scale=400.0, aniso=0.0, sss=0.0):
    """Bahan prosedur (masih fizikal) + mikro-bump hingar supaya tiada permukaan licin 'plastik'."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coat_rough
    if emit: b.inputs['Emission Color'].default_value = (*(emit_col or col), 1); b.inputs['Emission Strength'].default_value = emit
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior
    if aniso: b.inputs['Anisotropic'].default_value = aniso
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    if noise_bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 8
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = noise_bump; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        # variasi kekasaran halus
        ma = nt.nodes.new('ShaderNodeMapRange'); ma.inputs['To Min'].default_value = rough * 0.8; ma.inputs['To Max'].default_value = min(1, rough * 1.25)
        nt.links.new(nz.outputs['Fac'], ma.inputs['Value']); nt.links.new(ma.outputs['Result'], b.inputs['Roughness'])
    return m


def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o


# ------------------------------------------------------------------ geometri ringkas
def box(name, loc, dims, m=None, bevel=0.0, seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = [d / 2 for d in dims]; bpy.ops.object.transform_apply(scale=True)
    if bevel: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth() if bevel else None
    if m: assign(o, m)
    return o


def cyl(name, loc, r, depth, m=None, verts=64, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    if bevel: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); o.data.shade_smooth()
    if m: assign(o, m)
    return o


def plane(name, loc, size, m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    if m: assign(o, m)
    return o


def text(body, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.01, font=None, bevel=0.002, align='CENTER'):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = body; o.data.size = size; o.data.extrude = extrude; o.data.bevel_depth = bevel; o.data.bevel_resolution = 2
    o.data.align_x = align; o.data.align_y = 'CENTER'
    if font: o.data.font = bpy.data.fonts.load(font, check_existing=True)
    o.data.materials.append(m); return o


def import_model(name, res='2k', loc=(0, 0, 0), rotz=0.0, scale=1.0):
    path = ph.model(name, res)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rotz); root.scale = (scale,) * 3
    return root, new


# ------------------------------------------------------------------ cahaya / dunia
def hdri(name, strength=1.0, rotz=0.0, res='2k', visible=True):
    path = ph.hdri(name, res)
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = strength
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(path, check_existing=True)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, rotz)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], env.inputs[0])
    nt.links.new(env.outputs[0], bg.inputs['Color'])
    w.cycles_visibility.camera = visible
    return w


def light(kind, loc, energy, color=(1, 1, 1), size=0.5, target=None, spot=45, blend=0.3, name='L', rot=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind in ('AREA',): d.size = size
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'SUN': d.angle = math.radians(size)
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = blend
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    if target is not None:
        dv = Vector(target) - Vector(loc); o.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    elif rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o


# ------------------------------------------------------------------ kamera fizikal
def camera(lens=24, fstop=2.8, sensor=36.0):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = sensor; c.sensor_fit = 'HORIZONTAL'
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 7; c.clip_start = 0.02; c.clip_end = 500
    o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    return o


def _smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _lerp(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(len(a))]


def cam_path(cam, keys, N, shake=0.004, shake_rot=0.25, seed=1, roll=None, focus=None):
    """keys: [(frac, loc, target, lens)] — dikunci setiap bingkai (tiada bezier mengejut) + goncang tangan rendah-frekuensi."""
    rnd = random.Random(seed); ph1 = [rnd.random() * 100 for _ in range(6)]
    for f in range(1, N + 1):
        u = (f - 1) / max(1, N - 1)
        for i in range(len(keys) - 1):
            if keys[i][0] <= u <= keys[i + 1][0]: break
        a, b = keys[i], keys[i + 1]; t = _smooth((u - a[0]) / max(1e-6, b[0] - a[0]))
        loc = Vector(_lerp(a[1], b[1], t)); tgt = Vector(_lerp(a[2], b[2], t)); lens = a[3] + (b[3] - a[3]) * t
        tt = f / FPS
        n = lambda k, fr: (math.sin(tt * fr * 2.1 + ph1[k]) * 0.6 + math.sin(tt * fr * 3.7 + ph1[k] * 1.3) * 0.4)
        loc += Vector((n(0, 1.1), n(1, 0.9), n(2, 1.3))) * shake
        rq = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        rq.x += math.radians(n(3, 1.7) * shake_rot); rq.z += math.radians(n(4, 1.4) * shake_rot)
        rq.y += math.radians(n(5, 0.8) * shake_rot * 0.6 + (roll(u) if roll else 0.0))
        cam.location = loc; cam.rotation_euler = rq; cam.data.lens = lens
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
        if focus is not None:
            fd = focus(u, loc) if callable(focus) else (Vector(focus) - loc).length
            cam.data.dof.focus_distance = fd; cam.data.dof.keyframe_insert('focus_distance', frame=f)


# ------------------------------------------------------------------ render
def render_setup(w, h, spp, out, N, mb=True, exposure=0.0, look='AgX - Medium High Contrast', transparent=False, fmt='JPEG'):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    try: sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception: pass
    sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0; sc.cycles.sample_clamp_indirect = 8.0
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = mb; sc.render.motion_blur_shutter = 0.5     # 180° shutter
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = exposure
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = fmt
    if fmt == 'JPEG': sc.render.image_settings.quality = 94
    else: sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = out
