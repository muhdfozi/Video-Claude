"""AMG — Bahagian 1 (0–27.2 s), versi REALISTIK (rupa footage sebenar): syot CG fotoreal Cycles.
  bl/bin/python amg1.py <out_dir> <w> <h> <spp> <syot...> [--still f1,f2,...]
Aset CC0 Poly Haven (HDRI, tekstur scan, prop) + manusia MPFB/MakeHuman (CC0). AgX, motion blur, DOF, kamera pegang tangan.
Pembantu dikongsi dengan GR86: projects/gr86/r3d/real/{realenv,human,ph}.py"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'gr86', 'r3d', 'real'))
import bpy
from mathutils import Vector
import realenv as R

FPS = 24
FONT = os.path.join(HERE, '..', '..', 'gr86', 'build', 'fonts', 'montserrat-latin-900-normal.ttf')
FONTM = os.path.join(HERE, '..', '..', 'gr86', 'build', 'fonts', 'montserrat-latin-800-normal.ttf')
SCR = '/tmp/claude-0/s/511474633434/scratchpad/assets'
# masa syot dikunci pada VO (vo_whisper.json)
SHOTS = {'A02': (2.26, 4.90), 'A03': (4.90, 6.06), 'A04': (6.06, 9.26), 'A05': (9.26, 12.22), 'A06': (12.22, 14.64),
         'A07': (14.64, 16.42), 'A08': (16.42, 17.86), 'A09': (17.86, 20.80), 'A10': (20.80, 24.56), 'A11': (24.56, 27.20)}


def nframes(sid):
    a, b = SHOTS[sid]; return round(b * FPS) - round(a * FPS)


def fr(sid, t):
    """bingkai (1..N) untuk masa global t dalam syot sid"""
    return max(1, round((t - SHOTS[sid][0]) * FPS) + 1)


def haze(center, size, density=0.02, col=(1, 0.95, 0.9)):
    """Kabus/habuk udara (volume scatter) supaya sinar lampu nampak."""
    bpy.ops.mesh.primitive_cube_add(location=center); o = bpy.context.object; o.scale = [s / 2 for s in size]
    m = bpy.data.materials.new('haze'); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*col, 1)
    v.inputs['Anisotropy'].default_value = 0.35
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); o.data.materials.append(m)
    o.visible_shadow = False
    return o


def hang_lamp(loc, energy=900, cone=70, col=(1.0, 0.78, 0.5), name='lamp'):
    """Lampu industri tergantung (model Poly Haven) + spot ke bawah + mentol bercahaya."""
    root, new = R.import_model('hanging_industrial_lamp', loc=(0, 0, 0))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
    root.location = Vector(loc) - Vector((0, 0, zmin))            # loc = bibir bawah tudung lampu
    sp = R.light('SPOT', tuple(Vector(loc) + Vector((0, 0, 0.05))), energy, col, size=0.08, spot=cone, blend=0.6, name=name, rot=(0, 0, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=tuple(Vector(loc) + Vector((0, 0, 0.06))))
    bulb = bpy.context.object; R.assign(bulb, R.mat(name + 'bulb', col, 0.3, emit=25.0, emit_col=col)); bulb.visible_shadow = False
    return root, sp, bulb


def lamp_off(sp, bulb, f, keep=1.0):
    """padam lampu pada bingkai f (dengan kelip kecil)"""
    e0 = sp.data.energy; em = bulb.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; m0 = em.default_value
    for ff, k in ((1, 1), (f - 1, 1), (f, 0.15), (f + 1, 0.8), (f + 2, 0.0)):
        sp.data.energy = e0 * k; sp.data.keyframe_insert('energy', frame=ff)
        em.default_value = m0 * k; em.keyframe_insert('default_value', frame=ff)


def paper_mat(name, path, rough=0.8, stamp=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(path)
    col = it.outputs[0]
    if stamp:   # imej kedua (dengan cop) dicampur ikut faktor berkunci
        it2 = nt.nodes.new('ShaderNodeTexImage'); it2.image = bpy.data.images.load(stamp)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'stampmix'; mx.inputs['Factor'].default_value = 0
        nt.links.new(it.outputs[0], mx.inputs[6]); nt.links.new(it2.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    nt.links.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = 0.04
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 8
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.06
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def paper(name, loc, size, path, rotz=0.0, curl=0.0, stamp=None):
    """Kertas dengan sedikit lengkung (subdiv + displace) supaya tak rata sempurna."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); o.rotation_euler = (0, 0, rotz)
    bpy.ops.object.transform_apply(scale=True)
    sub = o.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 4; sub.render_levels = 4
    tx = bpy.data.textures.new(name + 'w', 'CLOUDS'); tx.noise_scale = 0.25
    dp = o.modifiers.new('d', 'DISPLACE'); dp.texture = tx; dp.strength = 0.002 + curl; dp.mid_level = 0.5
    R.assign(o, paper_mat(name + 'm', path, stamp=stamp))
    return o


def lay_flat(root, new, loc, rotz):
    """Baringkan model yang berdiri (paksi panjang = Z) di atas permukaan."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    if ext[2] > max(ext[0], ext[1]): root.rotation_euler = (math.pi / 2, 0, rotz)
    else: root.rotation_euler = (0, 0, rotz)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    root.location = Vector(loc) - Vector((0, 0, min(p.z for p in pts))) + Vector((0, 0, loc[2]))


def pil_fonts(*sizes):
    from PIL import ImageFont
    return [ImageFont.truetype(FONTM, s) for s in sizes]


# ------------------------------------------------------------------ bengkel lama (set dikongsi)
def workshop(room=True, hdri='machine_shop_02', hdri_s=0.5, vis=False):
    floor = R.pbr('floor', 'garage_floor', scale=0.35, rough_mul=1.0, normal=1.0, box=False)
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), floor)
    if room:
        wall = R.pbr('wall', 'concrete_block_wall', scale=0.35, rough_mul=1.0, tint=(0.75, 0.73, 0.7))
        R.box('wallb', (0, 6, 3), (14, 0.2, 6), wall)
        R.box('walll', (-6, 0, 3), (0.2, 14, 6), wall)
        R.box('wallr', (6, 0, 3), (0.2, 14, 6), wall)
        R.box('ceil', (0, 0, 4.6), (14, 14, 0.1), R.mat('ceil', (0.05, 0.05, 0.05), 0.9))
        for x in (-2.5, 0, 2.5): R.box('beam', (x, 0, 4.45), (0.2, 14, 0.3), R.mat('beam', (0.08, 0.07, 0.06), 0.7, noise_bump=0.4))
    R.hdri(hdri, strength=hdri_s, visible=vis)


def A02(N, empty=False, sid='A02'):
    """'...AMG ni jadi terkenal, sebenarnya dah—' kereta bertutup di bengkel gelap bawah satu lampu; kamera tolak perlahan.
    A03 (empty): 'hilang' — sudut sama, kereta tiada; hanya kesan tayar & minyak atas lantai berhabuk."""
    workshop(hdri_s=0.8)
    lamp, sp, bulb = hang_lamp((0, 0.3, 3.0), energy=6000, cone=80)
    root, new = R.import_model('covered_car', loc=(0.0, 0.5, 0), rotz=math.radians(90 - 22))
    for o in new:
        if o.type == 'MESH':
            for m in o.data.materials:
                b = m.node_tree.nodes.get('Principled BSDF')
                if b:
                    b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Roughness'].default_value = 0.9
                    if b.inputs['Base Color'].links:
                        mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
                        m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (1.6, 1.5, 1.4, 1)
                        m.node_tree.links.new(mx.outputs[2], b.inputs['Base Color'])
    if empty:
        root.hide_render = True
        for o in new: o.hide_render = True
        # kesan: tompok minyak gelap berkilat + jalur tayar
        stain = R.mat('stain', (0.02, 0.018, 0.015), 0.12)
        for i, (x, y, r) in enumerate(((0.1, 0.9, 0.28), (-0.2, 0.2, 0.18), (0.35, 0.4, 0.12))):
            R.cyl('stain', (x, y, 0.001), r, 0.001, stain, verts=48).scale = (1.0, 0.7, 1)
        clean = R.mat('clean', (0.32, 0.31, 0.29), 0.7, noise_bump=0.3)
        for sx in (-0.78, 0.78):
            for sy in (-1.3, 1.35):
                o = R.box('tyremark', (sx, sy + 0.5, 0.0008), (0.2, 0.55, 0.001), clean)
                o.rotation_euler = (0, 0, math.radians(-22)); o.location = Vector((0.0, 0.5, 0)) + Vector((sx, sy, 0.0008)).to_3d()
        # kain penutup tertinggal, berlipat di lantai
        bpy.ops.mesh.primitive_plane_add(size=1.6, location=(1.5, -0.6, 0.02)); cl = bpy.context.object
        sub = cl.modifiers.new('s', 'SUBSURF'); sub.levels = 4; sub.render_levels = 4
        tx = bpy.data.textures.new('fold', 'CLOUDS'); tx.noise_scale = 0.3
        dp = cl.modifiers.new('d', 'DISPLACE'); dp.texture = tx; dp.strength = 0.25
        R.assign(cl, R.pbr('cloth', 'cotton_jersey', scale=4, tint=(0.55, 0.53, 0.5), rough_mul=1.0))
        # lampu berayun sedikit (seperti baru disentuh)
        for f in range(1, N + 1, 2):
            lamp.rotation_euler = (math.radians(2.0 * math.sin(f / 5.0)), 0, 0); lamp.keyframe_insert('rotation_euler', frame=f)
    haze((0, 0.5, 2.0), (9, 9, 4.2), density=0.018)
    R.light('AREA', (-4, -4, 3.5), 250, (0.6, 0.7, 0.9), size=3, target=(0, 0.5, 0.5), name='coolfill')
    R.light('AREA', (0, 5.5, 3.5), 200, (0.7, 0.8, 1.0), size=4, target=(0, 0, 0.5), name='back')
    cam = R.camera(32, 2.8)
    if not empty:
        R.cam_path(cam, [(0, (3.6, -5.4, 1.25), (0.0, 0.6, 0.75), 30), (1, (3.0, -4.5, 1.15), (0.0, 0.6, 0.75), 32)], N, shake=0.006, shake_rot=0.3,
                   focus=lambda u, loc: (Vector((0, 0.5, 0.7)) - loc).length)
    else:
        R.cam_path(cam, [(0, (3.0, -4.5, 1.15), (0.0, 0.6, 0.5), 32), (1, (2.9, -4.35, 1.12), (0.0, 0.6, 0.45), 32)], N, shake=0.006, shake_rot=0.3,
                   focus=lambda u, loc: (Vector((0, 0.5, 0.2)) - loc).length)


def A03(N): A02(N, empty=True, sid='A03')


# ------------------------------------------------------------------ fail kehilangan
def missing_file(path):
    from PIL import Image, ImageDraw
    W, H = 1240, 1754; im = Image.new('RGB', (W, H), (236, 228, 208)); d = ImageDraw.Draw(im)
    fb, fm, fs = pil_fonts(70, 40, 34)
    d.text((90, 100), 'LAPORAN KEHILANGAN', font=fb, fill=(30, 28, 26))
    d.line((90, 200, W - 90, 200), fill=(40, 38, 34), width=4)
    rows = [('Kenderaan', 'Sedan merah, 4 pintu'), ('Tahun', '1971'), ('Kegunaan terakhir', 'Ujian tayar'), ('Lokasi terakhir', '? ? ?'), ('Status', 'TIDAK DIKETAHUI')]
    y = 260
    for k, v in rows:
        d.text((100, y), k, font=fs, fill=(80, 76, 70)); d.text((560, y), v, font=fm, fill=(25, 24, 22)); y += 90
        d.line((100, y - 20, W - 100, y - 20), fill=(190, 182, 164), width=2)
    # 'foto' hitam putih: siluet sedan lama (dilukis, bukan gambar internet)
    px, py, pw, ph = 140, 820, 700, 460
    d.rectangle((px, py, px + pw, py + ph), fill=(150, 146, 138)); d.rectangle((px, py, px + pw, py + ph), outline=(250, 248, 240), width=18)
    gy = py + ph - 110
    d.rectangle((px + 18, gy, px + pw - 18, py + ph - 18), fill=(110, 106, 100))
    body = [(px + 80, gy + 20), (px + 90, gy - 60), (px + 200, gy - 80), (px + 270, gy - 160), (px + 470, gy - 160), (px + 540, gy - 80), (px + 640, gy - 65), (px + 645, gy + 20)]
    d.polygon(body, fill=(45, 43, 40))
    for wx in (px + 180, px + 540): d.ellipse((wx - 48, gy - 28, wx + 48, gy + 68), fill=(20, 20, 20))
    d.text((px + pw / 2, py + 60), '?', font=pil_fonts(200)[0], fill=(235, 232, 222), anchor='mt')
    d.text((px + 20, py + ph + 30), 'Foto terakhir — tiada rekod selepas ini', font=fs, fill=(90, 86, 80))
    # cop merah
    from PIL import Image as I
    st = I.new('RGBA', (620, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle((6, 6, 614, 194), outline=(190, 25, 25, 230), width=12); sd.text((310, 100), 'HILANG', font=pil_fonts(120)[0], fill=(190, 25, 25, 230), anchor='mm')
    st = st.rotate(12, expand=True, resample=I.BICUBIC); im.paste(st, (560, 1350), st)
    im.save(path); return path


def A04(N):
    """'sampai sekarang, orang tak tahu dia dekat mana' — fail laporan kehilangan atas meja, kanta pembesar & cermin mata; kamera meluncur."""
    R.box('desk', (0, 0, -0.02), (2.4, 1.4, 0.04), R.pbr('desk', 'wood_table_worn', scale=1.2, rough_mul=0.85, box=True))
    p = paper('file', (0, 0, 0.002), (0.21, 0.297), missing_file(SCR + '/amg_missing.png'), rotz=math.radians(-6))
    R.box('folder', (0.01, 0.0, 0.0005), (0.24, 0.32, 0.001), R.mat('folder', (0.45, 0.33, 0.18), 0.8, noise_bump=0.3)).rotation_euler = (0, 0, math.radians(-3))
    mg, mgn = R.import_model('magnifying_glass_01', loc=(0, 0, 0))
    lay_flat(mg, mgn, (0.03, -0.03, 0.003), math.radians(35))
    sp_, _ = R.import_model('round_spectacles', loc=(-0.17, 0.1, 0.0), rotz=math.radians(-50))
    pw, _ = R.import_model('pocket_watch', loc=(0.19, 0.13, 0.0), rotz=math.radians(20))
    R.hdri('vintage_measuring_lab', strength=0.35, visible=True)
    R.light('SPOT', (0.35, -0.2, 0.7), 60, (1.0, 0.76, 0.5), size=0.05, spot=70, blend=0.8, target=(0, 0, 0), name='desklamp')
    R.light('AREA', (-0.8, 0.6, 1.0), 8, (0.6, 0.7, 0.95), size=1.0, target=(0, 0, 0), name='window')
    haze((0, 0, 0.4), (2, 2, 0.9), density=0.03)
    cam = R.camera(50, 2.2)
    R.cam_path(cam, [(0, (-0.16, -0.44, 0.36), (-0.02, 0.02, 0.0), 40), (1, (0.06, -0.4, 0.3), (0.02, -0.03, 0.0), 48)], N, shake=0.0012, shake_rot=0.2,
               focus=lambda u, loc: (Vector(R._lerp((-0.02, 0.05, 0.0), (0.03, -0.05, 0.004), R._smooth(u))) - loc).length)


# ------------------------------------------------------------------ 1960-an: kalendar & jam dinding
def calendar(path):
    from PIL import Image, ImageDraw
    W, H = 900, 1300; im = Image.new('RGB', (W, H), (238, 232, 216)); d = ImageDraw.Draw(im)
    fb, fm, fs = pil_fonts(210, 64, 36)
    d.rectangle((0, 0, W, 420), fill=(150, 28, 24)); d.text((W / 2, 200), '1966', font=fb, fill=(245, 238, 225), anchor='mm')
    d.text((W / 2, 490), 'APRIL', font=fm, fill=(40, 36, 32), anchor='mm')
    days = ['I', 'S', 'R', 'K', 'J', 'S', 'A']
    for i, dd in enumerate(days): d.text((110 + i * 113, 590), dd, font=fs, fill=(150, 28, 24) if i == 6 else (70, 64, 58), anchor='mm')
    n = 1
    for r in range(5):
        for c in range(7):
            if (r == 0 and c < 4) or n > 30: continue
            d.text((110 + c * 113, 680 + r * 120), str(n), font=fm, fill=(40, 36, 32), anchor='mm'); n += 1
    im.save(path); return path


def A05(N):
    """'so ceritanya macam ni, tahun 60an dulu' — dinding bengkel: jam dinding lama + kalendar 1966; cahaya tingkap menyerong; tolak masuk."""
    wall = R.mat('wall', (0.55, 0.5, 0.42), 0.85, noise_bump=0.25, noise_scale=60)
    R.box('wall', (0, 0.1, 1.5), (5, 0.1, 3), wall)
    R.box('floor', (0, -1.5, -0.05), (5, 3, 0.1), R.pbr('floor', 'garage_floor', scale=0.4))
    cal = paper('cal', (0, 0, 0), (0.3, 0.433), calendar(SCR + '/amg_cal.png'), curl=0.004)
    cal.rotation_euler = (math.pi / 2, 0, 0); cal.location = (0.35, 0.045, 1.55)
    R.cyl('nail', (0.35, 0.03, 1.78), 0.004, 0.02, R.mat('nail', (0.3, 0.3, 0.3), 0.4, metal=1), verts=12, rot=(math.pi / 2, 0, 0))
    clk, new = R.import_model('wall_clock', loc=(0, 0, 0))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    ymin = min(p.y for p in pts); ymax = max(p.y for p in pts); zc = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
    dims = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    if dims[1] > dims[0] and dims[1] > dims[2]:   # muka jam menghadap +Z? pusing supaya menghadap -Y
        pass
    clk.location = (-0.12, 0.05 - ymax, 1.66 - zc)
    R.hdri('abandoned_garage', strength=0.3, visible=False)
    # cahaya matahari melalui tingkap berpalang (bayang jalur di dinding)
    R.light('SUN', (0, -3, 3), 6.0, (1.0, 0.8, 0.58), size=0.6, rot=(65, 0, -35), name='sun')
    for i in range(4): R.box('bar', (-1.8 + i * 0.5, -2.5, 2.0), (0.06, 0.06, 3.0), R.mat('bar', (0.02, 0.02, 0.02), 0.9))
    R.box('winframe', (0, -2.5, 3.7), (6, 0.1, 1.6), R.mat('wf', (0.02, 0.02, 0.02), 0.9))
    R.box('winframe2', (-3.2, -2.5, 1.0), (2.0, 0.1, 4.0), R.mat('wf', (0.02, 0.02, 0.02), 0.9))
    R.light('AREA', (0.5, -2.0, 1.5), 25, (0.75, 0.82, 1.0), size=2.0, target=(0, 0, 1.5), name='fill')
    haze((0, -1.2, 1.5), (5, 2.6, 3), density=0.02)
    cam = R.camera(40, 2.4)
    R.cam_path(cam, [(0, (0.05, -1.7, 1.55), (0.1, 0.1, 1.6), 40), (1, (0.28, -1.0, 1.55), (0.33, 0.1, 1.58), 45)], N, shake=0.003, shake_rot=0.25,
               focus=lambda u, loc: (Vector(R._lerp((0.0, 0.05, 1.6), (0.35, 0.05, 1.58), R._smooth(u))) - loc).length)


# ------------------------------------------------------------------ jurutera
ENG = {
    'aufrecht': dict(macro={"age": 0.58, "muscle": 0.5, "weight": 0.5, "height": 0.6, "proportions": 0.6, "race": {"caucasian": 0.95, "asian": 0.03, "african": 0.02}},
                     skin='young_caucasian_male', assets=[('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', 'eyebrows/eyebrow010/eyebrow010.mhclo'),
                     ('Eyelashes', 'eyelashes/eyelashes02/eyelashes02.mhclo'), ('Hair', 'hair/short04/short04.mhclo'),
                     ('Clothes', 'clothes/male_elegantsuit01/male_elegantsuit01.mhclo'), ('Clothes', 'clothes/shoes02/shoes02.mhclo')]),
    'melcher': dict(macro={"age": 0.56, "muscle": 0.6, "weight": 0.58, "height": 0.5, "proportions": 0.55, "race": {"caucasian": 0.95, "asian": 0.03, "african": 0.02}},
                    skin='young_caucasian_male2', assets=[('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', 'eyebrows/eyebrow003/eyebrow003.mhclo'),
                    ('Eyelashes', 'eyelashes/eyelashes02/eyelashes02.mhclo'), ('Hair', 'hair/short02/short02.mhclo'),
                    ('Clothes', 'clothes/male_worksuit01/male_worksuit01.mhclo'), ('Clothes', 'clothes/shoes01/shoes01.mhclo')]),
}


def engineer(key, loc, rotz, N, look=None, seed=0):
    import human
    e = ENG[key]
    rig, bm, objs = human.person(e['macro'], e['skin'], e['assets'], loc=loc, rotz=math.radians(rotz))
    for o in objs:
        if 'short' in o.name:   # rambut perang gelap
            for m in o.data.materials:
                nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links:
                    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
                    nt.links.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (0.35, 0.26, 0.18, 1)
                    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bpy.context.view_layer.update()
    human.arms_down(rig); human.key_pose(rig, 1)
    # gerak kecil hidup: nafas + kepala toleh sedikit
    rnd = random.Random(seed)
    for f in range(1, N + 1, 6):
        for bn, amp in (('head', 3.0), ('neck01', 1.5), ('spine03', 1.0)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (math.radians(amp * math.sin(f / 17 + seed)), math.radians(amp * 0.4 * math.sin(f / 23 + seed)), math.radians(amp * 1.5 * math.sin(f / 29 + seed * 2)))
            pb.keyframe_insert('rotation_euler', frame=f)
    return rig


def bench(loc=(0, 0.6, 0)):
    x, y, z = loc
    top = R.pbr('benchtop', 'wood_table_worn', scale=1.0, rough_mul=0.9, box=True)
    R.box('btop', (x, y, 0.9), (2.2, 0.8, 0.06), top)
    steel = R.mat('bsteel', (0.08, 0.09, 0.08), 0.5, metal=0.8, noise_bump=0.5)
    for sx in (-1.0, 1.0):
        for sy in (-0.32, 0.32): R.box('bleg', (x + sx, y + sy, 0.45), (0.06, 0.06, 0.9), steel)
    R.import_model('bench_vice_01', loc=(x - 0.8, y - 0.2, 0.93), rotz=math.radians(90))
    R.import_model('combination_wrench', loc=(x + 0.3, y - 0.15, 0.93), rotz=math.radians(15))
    R.import_model('adjustable_wrench', loc=(x + 0.45, y - 0.05, 0.93), rotz=math.radians(-20))
    R.import_model('oil_tin', loc=(x + 0.8, y + 0.15, 0.93))
    R.import_model('metal_tool_chest', loc=(x + 1.6, y + 0.4, 0.0), rotz=math.radians(-10))


def A06(N):
    """'ada 2 orang jurutera kerja dekat Mercedes' — dua lelaki di meja kerja bengkel (latar HDRI bengkel kabur)."""
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35))
    bench((0, 0.75, 0))
    engineer('aufrecht', (-0.45, -0.05, 0), -12, N, seed=1)
    engineer('melcher', (0.55, 0.0, 0), 15, N, seed=2)
    R.hdri('machine_shop_02', strength=0.7, rotz=math.radians(30), visible=True)
    hang_lamp((0.0, 0.3, 2.6), energy=500, cone=90)
    R.light('AREA', (-2.0, -2.2, 2.3), 180, (1.0, 0.9, 0.78), size=1.5, target=(0, 0, 1.5), name='key')
    R.light('AREA', (2.5, 1.5, 2.2), 120, (0.8, 0.88, 1.0), size=1.0, target=(0, 0, 1.6), name='rim')
    cam = R.camera(35, 2.8)
    R.cam_path(cam, [(0, (0.6, -3.4, 1.55), (0.05, 0.0, 1.35), 35), (1, (0.35, -3.0, 1.55), (0.05, 0.0, 1.38), 38)], N, shake=0.005, shake_rot=0.3,
               focus=lambda u, loc: (Vector((0, 0, 1.5)) - loc).length)


def close_up(N, key, loc, rotz, seed):
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35))
    bench((0, 0.9, 0))
    rig = engineer(key, loc, rotz, N, seed=seed)
    bpy.context.view_layer.update()
    hd = rig.matrix_world @ rig.pose.bones['head'].head + Vector((0, 0, 0.08))
    R.hdri('machine_shop_02', strength=0.7, rotz=math.radians(30 + rotz), visible=True)
    fwd = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
    side = Vector((fwd.y, -fwd.x, 0))
    R.light('AREA', tuple(hd + fwd * 1.3 + side * 1.0 + Vector((0, 0, 0.6))), 110, (1.0, 0.88, 0.74), size=1.0, target=tuple(hd), name='key')
    R.light('AREA', tuple(hd - fwd * 1.0 - side * 1.2 + Vector((0, 0, 0.5))), 90, (0.8, 0.88, 1.0), size=0.8, target=tuple(hd), name='rim')
    cam = R.camera(55, 1.8)
    c0 = hd + fwd * 1.15 - side * 0.25 + Vector((0, 0, -0.08)); c1 = hd + fwd * 1.0 - side * 0.18 + Vector((0, 0, -0.07))
    R.cam_path(cam, [(0, tuple(c0), tuple(hd + Vector((0, 0, -0.12))), 55), (1, tuple(c1), tuple(hd + Vector((0, 0, -0.11))), 58)], N, shake=0.003, shake_rot=0.3,
               focus=lambda u, loc: (hd - loc).length - 0.05)


def A07(N): close_up(N, 'aufrecht', (0, 0, 0), -15, 1)
def A08(N): close_up(N, 'melcher', (0, 0, 0), 18, 2)


# ------------------------------------------------------------------ enjin lumba (6 silinder, corong udara)
def lathe(name, prof, m, steps=48):
    import bmesh
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new(); rings = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(steps):
        r0, r1 = rings[i], rings[(i + 1) % steps]
        for j in range(len(prof) - 1): bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    R.assign(o, m); return o


def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); return o


def grime(m, amt=0.5, scale=6.0):
    """kotoran minyak/habuk: gelapkan warna asas + naikkan kekasaran ikut hingar besar (tiada permukaan bersih sempurna)."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; Lk = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 10
    nz.inputs['Roughness'].default_value = 0.7; Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.7
    Lk.new(nz.outputs['Fac'], mr.inputs['Value'])
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = amt; Lk.new(mr.outputs[0], fm.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Lk.new(fm.outputs[0], mx.inputs['Factor'])
    if b.inputs['Base Color'].links: Lk.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6])
    else: mx.inputs[6].default_value = b.inputs['Base Color'].default_value[:]
    mx.inputs[7].default_value = (0.03, 0.025, 0.018, 1); Lk.new(mx.outputs[2], b.inputs['Base Color'])
    return m


def engine(loc=(0, 0, 0.95)):
    """Enjin lumba 6 silinder sebaris (gaya lewat 60-an): blok besi tuang, kepala aluminium tuang, penutup kam cat 'wrinkle' hitam
    dengan rusuk aluminium, 6 badan pendikit + corong pendek, pengepala keluli terbakar, plag + wayar ke distributor, tali sawat, hos."""
    x0, y0, z0 = loc
    alu = grime(R.mat('alu', (0.42, 0.41, 0.39), 0.55, metal=1.0, noise_bump=1.0, noise_scale=300), 0.55)
    alub = R.mat('alubright', (0.75, 0.74, 0.72), 0.22, metal=1.0, noise_bump=0.3, noise_scale=800, aniso=0.6)
    cast = grime(R.pbr('cast', 'rusty_metal_02', scale=3.0, tint=(0.13, 0.13, 0.13), sat=0.0, rough_mul=0.9, normal=0.8, metal=0.6, box=True), 0.6)
    wrinkle = R.mat('wrinkle', (0.018, 0.018, 0.018), 0.55, noise_bump=2.0, noise_scale=1400)
    chrome = R.mat('chrome', (0.85, 0.85, 0.85), 0.1, metal=1.0, noise_bump=0.15)
    bolt = R.mat('bolt', (0.45, 0.44, 0.42), 0.4, metal=1.0, noise_bump=0.4)
    hdr = R.mat('header', (0.3, 0.2, 0.15), 0.5, metal=1.0, noise_bump=0.8)
    rubber = R.mat('hose', (0.02, 0.02, 0.02), 0.6, noise_bump=0.6, noise_scale=500)
    wire = R.mat('wire', (0.22, 0.03, 0.02), 0.45, noise_bump=0.2)
    R.box('block', (x0, y0, z0 + 0.2), (0.8, 0.3, 0.4), cast, bevel=0.012, seg=3)
    for i in range(7):    # rusuk tuangan sisi blok
        for sy in (-1, 1): R.box('rib', (x0 - 0.36 + i * 0.12, y0 + sy * 0.152, z0 + 0.2), (0.022, 0.012, 0.36), cast, bevel=0.003)
    for i in range(3):    # palam teras (core plug)
        R.cyl('core', (x0 - 0.24 + i * 0.24, y0 - 0.16, z0 + 0.12), 0.022, 0.006, alub, verts=24, rot=(math.pi / 2, 0, 0))
    R.box('gasket', (x0, y0, z0 + 0.405), (0.8, 0.3, 0.008), R.mat('gask', (0.12, 0.08, 0.04), 0.7))
    R.box('head', (x0, y0, z0 + 0.465), (0.79, 0.29, 0.115), alu, bevel=0.006)
    for i in range(8):    # bolt kepala (sisi)
        for sy in (-1, 1): R.cyl('hb', (x0 - 0.35 + i * 0.1, y0 + sy * 0.15, z0 + 0.44), 0.009, 0.01, bolt, verts=6, rot=(math.pi / 2, 0, 0))
    # penutup kam: hitam 'wrinkle' + dua rusuk aluminium berkilat + bibir flens
    R.box('camflange', (x0, y0, z0 + 0.528), (0.76, 0.22, 0.012), alu, bevel=0.003)
    R.box('camcover', (x0, y0, z0 + 0.57), (0.72, 0.18, 0.075), wrinkle, bevel=0.018, seg=4)
    for sy in (-0.045, 0.045): R.box('camrib', (x0, y0 + sy, z0 + 0.611), (0.62, 0.014, 0.008), alub, bevel=0.003)
    R.cyl('oilcap', (x0 + 0.24, y0, z0 + 0.615), 0.028, 0.02, alub, verts=32, bevel=0.004)
    for i in range(7):
        for sy in (-1, 1):
            cx = x0 - 0.33 + i * 0.11
            R.cyl('cw', (cx, y0 + sy * 0.1, z0 + 0.536), 0.011, 0.003, bolt, verts=24)
            R.cyl('cb', (cx, y0 + sy * 0.1, z0 + 0.542), 0.0075, 0.009, bolt, verts=6)
    R.box('sump', (x0, y0, z0 - 0.04), (0.72, 0.26, 0.1), alu, bevel=0.01)
    for i in range(10): R.box('sumpfin', (x0 - 0.3 + i * 0.066, y0, z0 - 0.095), (0.008, 0.24, 0.02), alu)
    # sisi masuk (-Y): larian manifold + badan pendikit + corong pendek
    for i in range(6):
        cx = x0 - 0.3125 + i * 0.125
        R.box('runner', (cx, y0 - 0.19, z0 + 0.45), (0.06, 0.1, 0.06), alu, bevel=0.012)
        R.cyl('throttle', (cx, y0 - 0.26, z0 + 0.45), 0.031, 0.06, alu, verts=32, rot=(math.pi / 2, 0, 0))
        t = lathe('stack', [(0.027, 0.0), (0.027, 0.045), (0.031, 0.065), (0.039, 0.078), (0.041, 0.082), (0.036, 0.083)], chrome)
        t.location = (cx, y0 - 0.29, z0 + 0.45); t.rotation_euler = (math.radians(90), 0, 0)
    R.box('linkage', (x0, y0 - 0.245, z0 + 0.49), (0.7, 0.01, 0.01), alub)
    # sisi ekzos (+Y): pengepala + plag + wayar ke tiub penyusun -> distributor di depan
    R.box('loom', (x0, y0 + 0.165, z0 + 0.555), (0.66, 0.018, 0.02), R.mat('loom', (0.02, 0.02, 0.02), 0.5))
    dx, dy, dz = x0 + 0.46, y0 + 0.12, z0 + 0.5
    R.cyl('distbody', (dx, dy, dz), 0.035, 0.09, alu, verts=32)
    R.cyl('distcap', (dx, dy, dz + 0.06), 0.045, 0.04, R.mat('distcap', (0.25, 0.04, 0.02), 0.35), verts=32, bevel=0.01)
    for i in range(6):
        cx = x0 - 0.3125 + i * 0.125
        tube('hdr', [(cx, y0 + 0.15, z0 + 0.38), (cx, y0 + 0.3, z0 + 0.32), (cx * 0.5 + x0 * 0.5, y0 + 0.36, z0 - 0.05), (x0 + 0.2, y0 + 0.36, z0 - 0.35)], 0.018, hdr)
        R.cyl('plugboot', (cx, y0 + 0.16, z0 + 0.5), 0.01, 0.05, R.mat('boot', (0.03, 0.03, 0.03), 0.5), verts=12, rot=(math.radians(-60), 0, 0))
        tube('wire', [(cx, y0 + 0.175, z0 + 0.515), (cx, y0 + 0.168, z0 + 0.555), (x0 + 0.33, y0 + 0.166, z0 + 0.556),
                      (dx - 0.02, dy + 0.01 * i - 0.025, dz + 0.085)], 0.0032, wire)
    # depan: pulli, tali sawat, alternator, penapis minyak, hos air
    R.cyl('pulley', (x0 + 0.42, y0, z0 + 0.12), 0.1, 0.035, alu, verts=48, rot=(0, math.pi / 2, 0))
    R.cyl('wpump', (x0 + 0.42, y0, z0 + 0.34), 0.06, 0.03, alu, verts=48, rot=(0, math.pi / 2, 0))
    R.cyl('alt', (x0 + 0.38, y0 - 0.2, z0 + 0.3), 0.06, 0.12, alu, verts=32, rot=(0, math.pi / 2, 0))
    tube('belt', [(x0 + 0.44, y0 + 0.02, z0 + 0.02), (x0 + 0.44, y0 - 0.2, z0 + 0.25), (x0 + 0.44, y0 - 0.02, z0 + 0.4), (x0 + 0.44, y0 + 0.1, z0 + 0.15),
                  (x0 + 0.44, y0 + 0.02, z0 + 0.02)], 0.007, rubber)
    R.cyl('oilfilter', (x0 - 0.12, y0 - 0.19, z0 + 0.1), 0.045, 0.11, R.mat('filt', (0.05, 0.12, 0.25), 0.45, noise_bump=0.4), verts=32, bevel=0.006,
          rot=(math.pi / 2, 0, 0))
    tube('hose', [(x0 + 0.42, y0 + 0.03, z0 + 0.38), (x0 + 0.5, y0 + 0.05, z0 + 0.48), (x0 + 0.62, y0 + 0.02, z0 + 0.5)], 0.02, rubber)
    R.cyl('clamp', (x0 + 0.48, y0 + 0.045, z0 + 0.455), 0.023, 0.01, bolt, verts=24, rot=(0, math.radians(50), 0))
    st = R.mat('stand', (0.03, 0.03, 0.03), 0.6, metal=0.6, noise_bump=0.6)
    for sx in (-0.3, 0.3): R.box('stand', (x0 + sx, y0, (z0 - 0.09) / 2), (0.05, 0.05, z0 - 0.09), st)
    R.box('standbase', (x0, y0, 0.03), (0.8, 0.5, 0.05), st)


def A09(N, lamp_off_t=None, sid='A09'):
    """'kerja diorang basically buat engine kereta lumba lah' — enjin 6 silinder atas dudukan; makro meluncur sepanjang corong udara.
    A11: 'so projek tu kena stop' — sudut lebih luas, lampu atas dipadam pada 'stop'."""
    R.box('floor', (0, 0, -0.05), (30, 30, 0.1), R.pbr('floor', 'garage_floor', scale=0.35))
    engine((0, 0, 0.75))
    R.import_model('old_tyre', loc=(1.4, 0.8, 0.0))
    R.import_model('metal_tool_chest', loc=(-1.6, 1.2, 0.0), rotz=math.radians(20))
    R.import_model('small_oil_can_01', loc=(0.6, -0.5, 0.0))
    R.hdri('machine_shop_02', strength=0.55 if lamp_off_t is None else 0.3, rotz=math.radians(120), visible=True)
    lamp, sp, bulb = hang_lamp((0, 0.0, 2.1), energy=700, cone=80)
    R.light('AREA', (-1.5, -1.5, 1.6), 60, (0.8, 0.86, 1.0), size=1.2, target=(0, 0, 1.0), name='fill')
    haze((0, 0, 1.2), (4, 4, 2.6), density=0.025)
    if lamp_off_t is None:
        cam = R.camera(50, 2.0)
        R.cam_path(cam, [(0, (-0.75, -1.05, 1.38), (-0.15, -0.1, 1.15), 45), (1, (0.45, -1.0, 1.36), (0.15, -0.1, 1.15), 45)], N, shake=0.0015, shake_rot=0.2,
                   focus=lambda u, loc: (Vector(R._lerp((-0.2, -0.24, 1.2), (0.2, -0.24, 1.2), R._smooth(u))) - loc).length)
    else:
        lamp_off(sp, bulb, fr(sid, lamp_off_t))
        cam = R.camera(32, 2.8)
        R.cam_path(cam, [(0, (0.75, -1.35, 1.05), (0, 0, 1.45), 30), (1, (0.65, -1.2, 1.02), (0, 0, 1.45), 30)], N, shake=0.004, shake_rot=0.25,
                   focus=lambda u, loc: (Vector((0, -0.1, 1.2)) - loc).length)


def A11(N): A09(N, lamp_off_t=25.66, sid='A11')


# ------------------------------------------------------------------ memo + cop 'DIBATALKAN'
def memo(path, stamped=False):
    from PIL import Image, ImageDraw
    W, H = 1240, 1754; im = Image.new('RGB', (W, H), (240, 236, 224)); d = ImageDraw.Draw(im)
    fb, fm, fs = pil_fonts(64, 40, 34)
    d.text((90, 110), 'MEMO DALAMAN', font=fb, fill=(30, 28, 26))
    d.text((90, 200), 'Kepada: Bahagian Pembangunan Enjin Lumba', font=fs, fill=(60, 56, 50))
    d.text((90, 250), 'Perkara: Program perlumbaan', font=fs, fill=(60, 56, 50))
    d.line((90, 320, W - 90, 320), fill=(40, 38, 34), width=3)
    body = ['Syarikat memutuskan untuk tidak lagi', 'menyertai perlumbaan.', '', 'Semua kerja pembangunan enjin lumba', 'dihentikan serta-merta.', '',
            'Peralatan dan komponen hendaklah', 'dikembalikan ke stor.']
    for i, ln in enumerate(body): d.text((90, 380 + i * 62), ln, font=fm, fill=(35, 33, 30))
    d.text((90, 1000), 'Pengurusan', font=fm, fill=(35, 33, 30)); d.line((90, 990, 450, 990), fill=(60, 56, 50), width=2)
    if stamped:
        from PIL import Image as I
        st = I.new('RGBA', (900, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rectangle((8, 8, 892, 252), outline=(185, 20, 20, 235), width=16)
        sd.text((450, 130), 'DIBATALKAN', font=pil_fonts(112)[0], fill=(185, 20, 20, 235), anchor='mm')
        # rupa cop sebenar: dakwat tak sekata
        import random as rr
        rnd = rr.Random(4); px = st.load()
        for _ in range(26000):
            x, y = rnd.randrange(900), rnd.randrange(260)
            r, g, b, a = px[x, y]
            if a: px[x, y] = (r, g, b, int(a * rnd.uniform(0.2, 0.9)))
        st = st.resize((760, 220)).rotate(-9, expand=True, resample=I.BICUBIC); im.paste(st, (200, 1150), st)
    im.save(path); return path


def A10(N):
    """'tapi satu masa tu, Mercedes decide tak nak masuk lumba dah' — memo atas meja besi; cop getah turun 'DIBATALKAN' pada 'tak nak'."""
    R.box('desk', (0, 0, -0.02), (2.4, 1.4, 0.04), R.pbr('desk', 'metal_plate', scale=1.5, tint=(0.35, 0.42, 0.38), rough_mul=0.9, box=True))
    a = memo(SCR + '/amg_memo.png'); b = memo(SCR + '/amg_memo_st.png', stamped=True)
    pp = paper('memo', (0, 0, 0.001), (0.21, 0.297), a, rotz=math.radians(4), stamp=b)
    mix = pp.active_material.node_tree.nodes['stampmix'].inputs['Factor']
    fh = fr('A10', 23.28)              # cop kena kertas pada 'tak nak'
    for f, v in ((1, 0), (fh - 1, 0), (fh, 1)): mix.default_value = v; mix.keyframe_insert('default_value', frame=f)
    # cop getah: tapak + pemegang kayu
    st = bpy.data.objects.new('stamp', None); bpy.context.scene.collection.objects.link(st)
    base = R.box('sbase', (0, 0, 0.012), (0.11, 0.035, 0.024), R.mat('sb', (0.08, 0.06, 0.05), 0.5), bevel=0.003); base.parent = st
    rub = R.box('srub', (0, 0, 0.002), (0.108, 0.033, 0.004), R.mat('rub', (0.45, 0.04, 0.04), 0.7)); rub.parent = st
    nk = R.cyl('sneck', (0, 0, 0.04), 0.009, 0.035, R.mat('sn', (0.5, 0.5, 0.5), 0.3, metal=1), verts=24); nk.parent = st
    hd = lathe('shandle', [(0.0, 0.0), (0.018, 0.0), (0.014, 0.03), (0.022, 0.06), (0.018, 0.075), (0.0, 0.08)], R.pbr('handle', 'wood_table_worn', scale=8, box=True))
    hd.location = (0, 0, 0.055); hd.parent = st
    tgt = Vector((-0.01, -0.06, 0.001)); st.rotation_euler = (0, 0, math.radians(-9))
    for f, p in ((1, tgt + Vector((0.05, -0.02, 0.32))), (fh - 7, tgt + Vector((0.02, 0, 0.16))), (fh - 1, tgt + Vector((0, 0, 0.004))), (fh, tgt),
                 (fh + 3, tgt), (fh + 12, tgt + Vector((0.08, -0.05, 0.3))), (N, tgt + Vector((0.12, -0.1, 0.5)))):
        st.location = p; st.keyframe_insert('location', frame=f)
    R.import_model('vintage_stapler', loc=(0.2, 0.15, 0.0), rotz=math.radians(30)) if False else None
    R.hdri('vintage_measuring_lab', strength=0.4, rotz=math.radians(200), visible=True)
    R.light('SPOT', (-0.3, -0.25, 0.8), 70, (1.0, 0.8, 0.6), size=0.06, spot=70, blend=0.8, target=(0, 0, 0), name='desklamp')
    cam = R.camera(45, 2.4)
    R.cam_path(cam, [(0, (0.12, -0.4, 0.36), (0.0, -0.02, 0.0), 45), (1, (0.08, -0.36, 0.32), (-0.01, -0.05, 0.0), 45)], N, shake=0.0015, shake_rot=0.2,
               focus=lambda u, loc: (Vector((-0.01, -0.05, 0.0)) - loc).length)


def build(sid):
    R.reset(); N = nframes(sid); globals()[sid](N); return N


if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    args = sys.argv[5:]; still = None
    if '--still' in args:
        i = args.index('--still'); still = [float(x) for x in args[i + 1].split(',')]; args = args[:i]
    for sid in args:
        N = build(sid)
        d = os.path.join(out, sid); os.makedirs(d, exist_ok=True)
        R.render_setup(w, h, spp, os.path.join(d, '####'), N)
        sc = bpy.context.scene
        if still:
            for f_ in still:
                f = max(1, min(N, round(f_ * (N - 1)) + 1)); sc.frame_set(f)
                sc.render.filepath = os.path.join(d, 'still_%04d' % f); bpy.ops.render.render(write_still=True)
        else:
            sc.frame_start = int(os.environ.get('FSTART', sc.frame_start))
            bpy.ops.render.render(animation=True)
        print('DONE', sid, N, flush=True)
