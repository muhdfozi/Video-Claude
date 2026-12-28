"""11 teknik realisme (dari reel rujukan) yang dipasang pada setiap shot selepas set dibina.

 01 Procedural Noise      — variasi warna halus pada batu/kayu/dinding/kain
 02 Bump Mapping          — permukaan ada tekstur timbul (lantai, jalan, dinding, kain)
 03 Roughness Map         — sebahagian berkilat/basah, sebahagian kering
 04 Ambient Occlusion     — celah & bucu gelap, objek "melekat" pada lantai
 05 Directional Shadow    — matahari lebih tajam, bayang jatuh jelas
 06 Subsurface Scattering — kulit, badan kawan kuning, daun tembus cahaya
 07 Planar Reflection     — lantai/jalan memantulkan watak
 08 Fresnel Rim           — lampu rim di belakang subjek + kilat tepi
 09 Distance Fog          — yang jauh jadi samar (mist pass)
 10 Emissive Bloom        — lampu/bulan/tingkap bersinar (glare bloom)
 11 ACES Tone Mapping     — tone mapping filem ACES 2.0
"""
import math
import bpy
from mathutils import Vector

SKIP = {"eye", "iris", "glint", "mouth", "cheek", "lip", "labelbg", "moon", "cloud", "chalkw", "chalky", "winsky",
        "pbg", "hwin", "shelfglass", "towerglass"}
CHAR = {"skin", "yellow", "hair", "floral", "piping", "pinkin", "lightpink", "red", "white"}
FLOOR = {"floortile": 0.10, "floortile2": 0.10, "floorwood": 0.14, "asphalt": 0.12, "pave": 0.18, "grout": 0.3}
ROUGH = {"asphalt", "pave", "grass", "path", "grout", "tilewall", "wallblue", "wallcream", "wallmint", "wallpink",
         "schoolw", "wood", "chopwood", "door", "rope", "rubber", "floortile", "floortile2", "floorwood", "tablewood",
         "desk", "cab", "cone", "bone"}
FABRIC = {"blanket", "cloth", "sheet", "pillow", "rug", "rug2", "sofa", "headbd"}
LEAF = {"leaf", "grass", "veg", "vstem"}
GLOW = {"shade": 6.0, "moon": 10.0, "winsky": 2.0, "glint": 3.0}


def base(name): return name.split(".")[0]


def _n(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n


def noise(nt, scale, detail=6.0, rough=0.6, coord="Object"):
    tc = nt.nodes.get("_tc") or _n(nt, "ShaderNodeTexCoord", name="_tc")
    nz = _n(nt, "ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rough
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    return nz


def maprange(nt, src, lo, hi, flo=0.3, fhi=0.7):
    m = _n(nt, "ShaderNodeMapRange"); m.clamp = True
    m.inputs["From Min"].default_value = flo; m.inputs["From Max"].default_value = fhi
    m.inputs["To Min"].default_value = lo; m.inputs["To Max"].default_value = hi
    nt.links.new(src, m.inputs["Value"])
    return m.outputs["Result"]


def mult_color(nt, b, fac_socket, amount):
    """warna_asal * fac_socket (dicampur ikut amount)."""
    inp = b.inputs["Base Color"]
    mx = _n(nt, "ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY')
    mx.inputs[0].default_value = amount
    if inp.is_linked:
        nt.links.new(inp.links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = inp.default_value
    nt.links.new(fac_socket, mx.inputs[7])
    nt.links.new(mx.outputs[2], inp)


def treat(m):
    nm = base(m.name)
    if nm in SKIP or not m.use_nodes: return
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    if b is None: return
    r0 = b.inputs["Roughness"].default_value
    env = nm not in CHAR
    # 01 noise warna (2 skala: tompok besar + bintik halus)
    if env:
        big = noise(nt, 1.6, 4, 0.55); fine = noise(nt, 22, 8, 0.7)
        mxn = _n(nt, "ShaderNodeMix", data_type='FLOAT'); mxn.inputs[0].default_value = 0.35
        nt.links.new(big.outputs["Fac"], mxn.inputs[2]); nt.links.new(fine.outputs["Fac"], mxn.inputs[3])
        amt = 0.22 if nm in ROUGH or nm in FABRIC else 0.12
        mult_color(nt, b, maprange(nt, mxn.outputs[0], 0.78, 1.08), amt * 4)
    # 04 ambient occlusion pada celah
    if env:
        ao = _n(nt, "ShaderNodeAmbientOcclusion", samples=8); ao.inputs["Distance"].default_value = 0.35
        mult_color(nt, b, maprange(nt, ao.outputs["AO"], 0.45, 1.0, 0.0, 1.0), 0.75)
    # 02 bump
    if nm in ROUGH: bs, st, dist = 38, 0.35, 0.02
    elif nm in FABRIC: bs, st, dist = 140, 0.25, 0.006
    elif nm in CHAR: bs, st, dist = 260, 0.06, 0.002
    else: bs, st, dist = 60, 0.12, 0.01
    bn = noise(nt, bs, 10, 0.65)
    bump = _n(nt, "ShaderNodeBump"); bump.inputs["Strength"].default_value = st; bump.inputs["Distance"].default_value = dist
    nt.links.new(bn.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # 03 roughness map + 07 lantai memantul (tompok basah/kering)
    if nm in FLOOR:
        wet = noise(nt, 0.55, 3, 0.5)
        nt.links.new(maprange(nt, wet.outputs["Fac"], FLOOR[nm], min(0.75, r0 + 0.1), 0.42, 0.58), b.inputs["Roughness"])
        b.inputs["Specular IOR Level"].default_value = 0.6
    elif not b.inputs["Roughness"].is_linked:
        rn = noise(nt, 4.0, 5, 0.6)
        v = 0.06 if nm in CHAR else 0.16
        nt.links.new(maprange(nt, rn.outputs["Fac"], max(0.03, r0 - v), min(1.0, r0 + v)), b.inputs["Roughness"])
    # 06 SSS
    if nm == "skin":
        b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.09
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.25); b.inputs["Coat Weight"].default_value = 0.08
    if nm == "yellow":
        b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Scale"].default_value = 0.08
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.75, 0.2)
    if nm in LEAF:  # daun tembus cahaya
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        tl = _n(nt, "ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.55, 0.85, 0.2, 1)
        ms = _n(nt, "ShaderNodeMixShader"); ms.inputs[0].default_value = 0.3
        nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tl.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs["Surface"])
    # 08 fresnel: kilat tepi pada plastik/vinyl watak
    if nm in CHAR and nm != "skin":
        b.inputs["Coat Weight"].default_value = max(b.inputs["Coat Weight"].default_value, 0.15)
        b.inputs["Coat Roughness"].default_value = 0.25
    # 10 emissive lebih terang -> bloom
    if nm in GLOW and b.inputs["Emission Strength"].default_value > 0:
        b.inputs["Emission Strength"].default_value = max(b.inputs["Emission Strength"].default_value, GLOW[nm])


def fog_color(sc):
    try:
        e = next(n for n in sc.world.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements[0].color
        return (e[0], e[1], e[2], 1.0)
    except Exception:
        return (0.85, 0.9, 1.0, 1.0)


OUTDOOR = {"S01", "S02", "S08", "S09", "S10", "S19", "S20", "S21", "S22"}


def apply(sc=None, sid="", fog=None):
    import os
    fog = (0.2 if sid in OUTDOOR else 0.0) if fog is None else fog
    sc = sc or bpy.context.scene
    for m in list(bpy.data.materials):
        if m.users: treat(m)
    # 05 bayang matahari tajam + kontras arah
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.data.angle = min(o.data.angle, math.radians(2.0)); o.data.energy *= 1.35
    if sc.world and sc.world.use_nodes:
        bg = sc.world.node_tree.nodes.get("Background")
        if bg: bg.inputs[1].default_value *= 0.85
    # 08 lampu rim di belakang subjek (ikut sasaran kamera)
    cam = sc.camera; tgt = bpy.data.objects.get("camtarget")
    if cam and tgt:
        sc.frame_set(sc.frame_start)
        back = tgt.matrix_world.translation - cam.matrix_world.translation; back.z = 0
        back = back.normalized() if back.length > 1e-4 else Vector((0, 1, 0))
        side = Vector((-back.y, back.x, 0))
        bpy.ops.object.light_add(type='AREA'); rim = bpy.context.object; rim.name = "rimlight"
        rim.data.energy = 420; rim.data.size = 1.6; rim.data.color = (1.0, 0.93, 0.82)
        c = rim.constraints.new('COPY_LOCATION'); c.target = tgt; c.use_offset = True
        rim.location = back * 2.6 + side * 1.2 + Vector((0, 0, 1.6))
        t = rim.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
        rim.visible_camera = False
        # light linking: rim hanya kena watak, bukan latar
        col = bpy.data.collections.new("rim_receivers")
        keep = CHAR | {"eye", "iris", "lip", "cheek", "tyre", "bikepink", "basket", "chrome"}
        for o in sc.objects:
            if o.type in ('MESH', 'CURVE') and any(s.material and base(s.material.name) in keep for s in o.material_slots):
                col.objects.link(o)
        rim.light_linking.receiver_collection = col
        cam.data.clip_end = 200
    # bounces lebih untuk pantulan / SSS / AO
    cy = sc.cycles
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 3
    # 11 ACES
    sc.view_settings.view_transform = os.environ.get("VT", "ACES 1.3"); sc.view_settings.look = 'None'
    sc.view_settings.exposure = float(os.environ.get("EXPO", "0.3"))
    # 09 + 10 kompositor: kabus jarak (mist) + bloom
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    ms = sc.world.mist_settings; ms.start = 9.0; ms.depth = 45.0; ms.falloff = 'QUADRATIC'
    ng = bpy.data.node_groups.new("realism_comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new("CompositorNodeRLayers")
    fogmix = ng.nodes.new("ShaderNodeMix"); fogmix.data_type = 'RGBA'
    ng.links.new(rl.outputs["Mist"], fogmix.inputs[0]); ng.links.new(rl.outputs["Image"], fogmix.inputs[6])
    fogmix.inputs[7].default_value = fog_color(sc)
    amt = ng.nodes.new("ShaderNodeMix"); amt.data_type = 'RGBA'; amt.inputs[0].default_value = fog
    ng.links.new(rl.outputs["Image"], amt.inputs[6]); ng.links.new(fogmix.outputs[2], amt.inputs[7])
    gl = ng.nodes.new("CompositorNodeGlare")
    gl.inputs["Type"].default_value = 'Bloom'
    gl.inputs["Threshold"].default_value = 3.0; gl.inputs["Strength"].default_value = 0.35
    gl.inputs["Size"].default_value = 0.6
    ng.links.new(amt.outputs[2], gl.inputs["Image"])
    hs = ng.nodes.new("CompositorNodeHueSat")
    for i in hs.inputs:
        if i.name == "Saturation": i.default_value = 1.18
    ng.links.new(gl.outputs["Image"], hs.inputs[0])
    go = ng.nodes.new("NodeGroupOutput"); ng.links.new(hs.outputs[0], go.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
