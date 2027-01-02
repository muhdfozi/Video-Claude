"""Manusia realistik 'Abang' dari MPFB/MakeHuman (aset CC0): lelaki muda Asia, t-shirt hitam, jeans, kasut putih, cap merah terbalik.
Dipanggil dari real1.py (bpy). Memerlukan sambungan MPFB dipasang (bl_ext.user_default.mpfb) + aset sistem MakeHuman."""
import bpy, math, os
from mathutils import Vector, Euler
import importlib

DATA = '/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data'


def _mpfb():
    import addon_utils
    addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
    HS = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService
    return HS


def abang(loc=(0, 0, 0), rotz=0.0, R=None):
    HS = _mpfb()
    macro = {"gender": 1.0, "age": 0.42, "muscle": 0.6, "weight": 0.52, "proportions": 0.6, "height": 0.62, "cupsize": 0.5, "firmness": 0.5,
             "race": {"asian": 0.9, "caucasian": 0.05, "african": 0.05}}
    bm = HS.create_human(macro_detail_dict=macro, scale=0.1)
    HS.add_builtin_rig(bm, 'default')
    rig = bm.parent if bm.parent and bm.parent.type == 'ARMATURE' else [o for o in bpy.data.objects if o.type == 'ARMATURE'][-1]
    HS.set_character_skin(f'{DATA}/skins/young_asian_male/young_asian_male.mhmat', bm, skin_type='ENHANCED_SSS')
    for kind, rel in (('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', 'eyebrows/eyebrow010/eyebrow010.mhclo'), ('Eyelashes', 'eyelashes/eyelashes02/eyelashes02.mhclo'),
                      ('Hair', 'hair/short02/short02.mhclo'), ('Clothes', 'clothes/male_casualsuit06/male_casualsuit06.mhclo'),
                      ('Clothes', 'clothes/shoes05/shoes05.mhclo')):
        p = f'{DATA}/{rel}'
        if not os.path.exists(p):
            alt = [f for f in os.listdir(os.path.dirname(p)) if f.endswith('.mhclo')] if os.path.isdir(os.path.dirname(p)) else []
            if not alt: print('MISSING', p); continue
            p = os.path.join(os.path.dirname(p), alt[0])
        try:
            HS.add_mhclo_asset(p, bm, asset_type=kind, subdiv_levels=1, material_type='MAKESKIN')
        except Exception as e:
            print('ASSET FAIL', rel, e)
    # t-shirt jadi hitam (darab warna tekstur)
    for o in bpy.data.objects:
        if 'casualsuit06' in o.name.lower():
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == 'BSDF_PRINCIPLED': pass
            o['is_suit'] = 1
    rig.location = loc; rig.rotation_euler = (0, 0, rotz)
    return rig, bm


def person(macro, skin, assets, loc=(0, 0, 0), rotz=0.0, rig_type='default'):
    """Manusia umum MPFB. assets = [(jenis, 'folder/fail.mhclo'), ...]. Pulang (rig, basemesh, [objek aset])."""
    HS = _mpfb()
    full = {"gender": 1.0, "age": 0.5, "muscle": 0.5, "weight": 0.5, "proportions": 0.5, "height": 0.5, "cupsize": 0.5, "firmness": 0.5,
            "race": {"asian": 0.33, "caucasian": 0.33, "african": 0.33}}
    full.update(macro)
    before = set(bpy.data.objects)
    bm = HS.create_human(macro_detail_dict=full, scale=0.1)
    HS.add_builtin_rig(bm, rig_type)
    rig = bm.parent
    HS.set_character_skin(f'{DATA}/skins/{skin}/{skin}.mhmat', bm, skin_type='ENHANCED_SSS')
    for kind, rel in assets:
        try: HS.add_mhclo_asset(f'{DATA}/{rel}', bm, asset_type=kind, subdiv_levels=1, material_type='MAKESKIN')
        except Exception as e: print('ASSET FAIL', rel, e)
    rig.location = loc; rig.rotation_euler = (0, 0, rotz)
    return rig, bm, [o for o in bpy.data.objects if o not in before]


def arms_down(rig, spread=0.18, fwd=0.06):
    M = rig.matrix_world.to_3x3()
    for sd, x in (('R', -spread), ('L', spread)):
        for bn in ('upperarm01', 'upperarm02'): aim(rig, f'{bn}.{sd}', M @ Vector((x, fwd, -0.98)))
        for bn in ('lowerarm01', 'lowerarm02'): aim(rig, f'{bn}.{sd}', M @ Vector((x * 0.5, -0.15, -0.98)))


def tint_shirt_black(suit_obj):
    """male_casualsuit06 = t-shirt putih berlogo + jeans biru. Tukar tekstur: semua yang bukan biru (baju + logo) jadi kain hitam; jeans kekal."""
    import numpy as np
    for m in suit_obj.data.materials:
        nt = m.node_tree
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE' and n.name == 'diffuseTexture' and n.image:
                im = n.image; w, h = im.size
                px = np.array(im.pixels[:], np.float32).reshape(h, w, -1)
                rgb = px[..., :3]; blue = np.zeros((h, w), bool); blue[:int(h * 0.56)] = True   # separuh bawah tekstur = jeans
                lum = rgb.mean(-1, keepdims=True)
                dark = 0.02 + 0.03 * (lum / max(1e-3, float(lum.max())))
                out = px.copy(); out[..., :3] = np.where(blue[..., None], rgb, dark)
                p = '/tmp/claude-0/s/511474633434/scratchpad/assets/shirt_black.png'
                ni = bpy.data.images.new('shirt_black', w, h, alpha=px.shape[2] == 4)
                ni.pixels[:] = out.ravel(); ni.filepath_raw = p; ni.file_format = 'PNG'; ni.save()
                n.image = bpy.data.images.load(p)
                bsdf = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
                if bsdf: nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])   # pintas peta AO (ada logo)
            if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = 0.2
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b: b.inputs['Roughness'].default_value = 0.85; b.inputs['Sheen Weight'].default_value = 0.15


def tint_hair_black(rig):
    for o in rig.children:
        if 'short02' in o.name:
            for m in o.data.materials:
                nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if not b or not b.inputs['Base Color'].links: continue
                src = b.inputs['Base Color'].links[0].from_socket
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (0.09, 0.075, 0.065, 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])


def bone_world(rig, name):
    pb = rig.pose.bones[name]; M = rig.matrix_world
    return M @ pb.head, M @ pb.tail


def aim(rig, name, direction, roll_up=None):
    """Putar tulang (ruang armature) supaya paksi Y-nya menghala ke 'direction' (vektor dunia)."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[name]; M = pb.matrix.copy()
    cur = M.col[1].xyz.normalized()
    tgt = (rig.matrix_world.inverted().to_3x3() @ Vector(direction)).normalized()
    q = cur.rotation_difference(tgt)
    R3 = q.to_matrix() @ M.to_3x3()
    N = R3.to_4x4(); N.translation = M.translation
    pb.matrix = N
    bpy.context.view_layer.update()


def curl(rig, names, ang):
    for n in names:
        pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(ang), 0, 0)
    bpy.context.view_layer.update()


def key_pose(rig, f):
    for pb in rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
        pb.keyframe_insert('location', frame=f)


def red_cap(rig, R, fwd=False):
    """Cap besbol merah (kain cotton jersey scan) pada tulang kepala, visor ke belakang."""
    h0, h1 = bone_world(rig, 'head')
    top = h1 if (h1 - h0).length > 0.05 else h0 + Vector((0, 0, 0.2))
    cot = R.pbr('capfab', 'cotton_jersey', scale=60.0, tint=(0.75, 0.04, 0.04), rough_mul=1.0, normal=0.8, box=True, sat=0.0, bright=1.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, 0, 0))
    crown = bpy.context.object; crown.name = 'cap'
    me = crown.data
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -0.02], context='VERTS'); b.to_mesh(me); b.free()
    for v in me.vertices: v.co = Vector((v.co.x * 0.1, v.co.y * 0.112, v.co.z * 0.085))
    R.assign(crown, cot); so = crown.modifiers.new('t', 'SOLIDIFY'); so.thickness = 0.004
    for p in me.polygons: p.use_smooth = True
    sy = 1 if not fwd else -1
    bpy.ops.mesh.primitive_cube_add(location=(0, sy * 0.15, -0.005)); brim = bpy.context.object; brim.name = 'brim'
    for v in brim.data.vertices: v.co = Vector((v.co.x * 0.085, v.co.y * 0.05, v.co.z * 0.003))
    bv = brim.modifiers.new('b', 'BEVEL'); bv.width = 0.002; bv.segments = 3; R.assign(brim, cot)
    brim.rotation_euler = (math.radians(-10 * sy), 0, 0); brim.parent = crown
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.008, depth=0.006, location=(0, 0, 0.085)); btn = bpy.context.object; R.assign(btn, cot); btn.parent = crown
    # letak atas kepala: titik tengah antara hujung tulang kepala dan sedikit ke bawah
    crown.location = top + Vector((0, 0.005, -0.075)); crown.rotation_euler = (math.radians(-8), 0, 0)
    bpy.context.view_layer.update()
    mw = crown.matrix_world.copy()
    crown.parent = rig; crown.parent_type = 'BONE'; crown.parent_bone = 'head'
    bpy.context.view_layer.update(); crown.matrix_world = mw
    return crown
