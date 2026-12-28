"""28 shot 3D video karipap.
  bl/bin/python shots.py <out_dir> <w> <h> <spp> K01 K02 ... | all
  env: STILL=mid|<frame>  STEP=2 (render setiap 2 frame -> diinterpolasi kemudian)  SKIP_DONE=1"""
import os, sys, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kp
from kp import T, K, kf, ease, lerp, vlerp, M, text3d, karipap, karipap_pile, label_tex, label_plane, image_mat, TEX
import bpy
from mathutils import Vector
FPS = 24
PROJ = os.path.abspath(os.path.join(HERE, ".."))
CAPS = json.load(open(os.path.join(PROJ, "captions.json")))
VT = json.load(open(os.path.join(PROJ, "vo_timing.json")))
LS = [l["start"] for l in VT["lines"]]
END = VT["lines"][-1]["end"] + 1.6

SHOTS = [("K01", 0.0, LS[1]), ("K02", LS[1], LS[2]), ("K03", LS[2], LS[3]), ("K04", LS[3], LS[4]), ("K05", LS[4], LS[5]),
         ("K06", LS[5], 26.0), ("K07", 26.0, LS[6]), ("K08", LS[6], LS[7]), ("K09", LS[7], LS[8]), ("K10", LS[8], LS[9]),
         ("K11", LS[9], LS[10]), ("K12", LS[10], LS[11]), ("K13", LS[11], LS[12]), ("K14", LS[12], LS[13]), ("K15", LS[13], LS[14]),
         ("K16", LS[14], LS[15]), ("K17", LS[15], LS[16]), ("K18", LS[16], LS[17]), ("K19", LS[17], 108.2), ("K20", 108.2, LS[18]),
         ("K21", LS[18], LS[19]), ("K22", LS[19], LS[20]), ("K23", LS[20], LS[21]), ("K24", LS[21], LS[22]), ("K25", LS[22], LS[23]),
         ("K26", LS[23], LS[24]), ("K27", LS[24], LS[25]), ("K28", LS[25], END)]


def span(sid):
    for s, a, b in SHOTS:
        if s == sid: return a, b
def nframes(sid):
    a, b = span(sid); return round(b * FPS) - round(a * FPS)


CUR = {"t0": 0.0}
def wf(word, line=None, nth=0, off=0.0):
    """frame tempatan bila perkataan disebut."""
    hits = [c for c in CAPS if word.lower() in c["w"].lower() and (line is None or c["line"] == line)]
    t = hits[min(nth, len(hits) - 1)]["t"] if hits else CUR["t0"]
    return max(1, round((t + off - CUR["t0"]) * FPS) + 1)


def pop(o, f, s=None, dur=7):
    s = s or tuple(o.scale)
    kf(o, "scale", 1, (0.0001,) * 3); kf(o, "scale", max(1, f - 1), (0.0001,) * 3)
    kf(o, "scale", f + int(dur * 0.6), tuple(x * 1.15 for x in s)); kf(o, "scale", f + dur, s)


def drop(o, f, h=1.2, dur=10):
    z = o.location.z
    kf(o, "location", 1, (o.location.x, o.location.y, z + h)); kf(o, "location", max(1, f - 1), (o.location.x, o.location.y, z + h))
    kf(o, "location", f + int(dur * 0.7), (o.location.x, o.location.y, z)); kf(o, "location", f + int(dur * 0.85), (o.location.x, o.location.y, z + h * 0.06))
    kf(o, "location", f + dur, (o.location.x, o.location.y, z))


def emp(name, loc): return T.empty(name, loc)


S = 0.45  # saiz karipap standard


# ------------------------------------------------------------------ set tambahan
def kedai_runcit(P=None):
    fl = M("floortile", (0.85, 0.84, 0.8), 0.35)
    T.rbox("floor", (0, 0, -0.1), (20, 20, 0.2), fl, bev=0.0)
    T.rbox("wallb", (0, 4.5, 3), (20, 0.2, 7), M("wallcream", (0.96, 0.92, 0.82), 0.85), bev=0.0)
    rnd = random.Random(5)
    cols = [(0.9, 0.2, 0.2), (0.2, 0.5, 0.9), (0.95, 0.8, 0.2), (0.3, 0.7, 0.35), (0.95, 0.5, 0.15), (0.7, 0.3, 0.7)]
    for sx in (-3.2, 0.2, 3.6):
        for lvl in range(4):
            z = 0.4 + lvl * 0.9
            T.rbox("shelf", (sx, 3.9, z), (3.2, 0.9, 0.06), M("steel", (0.75, 0.75, 0.78), 0.3), bev=0.0)
            x = sx - 1.4
            while x < sx + 1.4:
                w = rnd.uniform(0.25, 0.45); h = rnd.uniform(0.35, 0.7)
                T.rbox("item", (x + w / 2, 3.8, z + h / 2 + 0.03), (w * 0.9, 0.5, h), M(f"item{rnd.randint(0, 5)}", cols[rnd.randint(0, 5)], 0.45), bev=0.02)
                x += w
    wood = kp.wood_mat("counterwood", (0.45, 0.28, 0.14), (0.62, 0.42, 0.22), 0.4)
    T.rbox("counter", (0, 0.6, 0.55), (4.5, 1.2, 1.1), wood, bev=0.03)
    T.rbox("ctop", (0, 0.6, 1.12), (4.7, 1.3, 0.06), M("white", (0.95, 0.95, 0.95), 0.25, coat=0.5), bev=0.01)
    # balang karipap
    g = kp.glass_mat("glass", (0.98, 1, 1), 0.02)
    T.cyl("jar", (0.6, 0.55, 1.6), 0.42, 0.85, g)
    T.cyl("jarlid", (0.6, 0.55, 2.06), 0.44, 0.08, M("lidred", (0.85, 0.15, 0.15), 0.3))
    jk = karipap_pile((0.6, 0.55, 1.2), 12, 0.3, seed=7, s=0.36)
    p = label_tex(os.path.join(TEX, "jar.png"), [("KARIPAP", 110, (150, 30, 20)), ("RM1", 130, (30, 30, 30))], size=(512, 384), bg=(255, 245, 210))
    label_plane(p, (0.6, 0.12, 1.5), (0.45, 0.34))
    # mesin daftar tunai
    T.rbox("till", (-1.2, 0.6, 1.35), (0.8, 0.6, 0.4), M("tillc", (0.2, 0.2, 0.22), 0.4), bev=0.04)
    K.light_day(1.2)
    K.area((0, -3, 4.5), (0, 1, 1.2), 350, 4, (1, 0.96, 0.9)); K.area((-3, 2, 4), (0, 1, 1), 150, 3)
    return jk


def freezer():
    T.rbox("floor", (0, 0, -0.1), (20, 20, 0.2), M("floortile", (0.85, 0.84, 0.8), 0.35), bev=0.0)
    T.rbox("wall", (0, 3, 3), (20, 0.2, 7), M("wallmint", (0.85, 0.93, 0.9), 0.85), bev=0.0)
    w = M("fzw", (0.95, 0.96, 0.97), 0.3, coat=0.5)
    # badan peti (dinding berongga)
    for (x, y, dx, dy) in ((0, -0.95, 3.0, 0.1), (0, 0.95, 3.0, 0.1), (-1.45, 0, 0.1, 2.0), (1.45, 0, 0.1, 2.0)):
        T.rbox("fzwall", (x, y, 0.55), (dx, dy, 1.1), w, bev=0.02)
    T.rbox("fzbot", (0, 0, 0.12), (3.0, 2.0, 0.24), w, bev=0.02)
    lid = T.rbox("fzlid", (0, 1.25, 1.6), (3.0, 0.12, 1.1), w, bev=0.03); lid.rotation_euler.x = -0.15
    frost = M("frost", (0.85, 0.92, 1.0), 0.6)
    T.rbox("fzin", (0, 0, 0.26), (2.8, 1.8, 0.04), frost, bev=0.0)
    p = label_tex(os.path.join(TEX, "frozen.png"), [("KARIPAP", 90, (255, 255, 255)), ("SEJUK BEKU", 60, (200, 235, 255)), ("20 BIJI · RM15", 64, (255, 230, 120))],
                  size=(640, 420), bg=(30, 70, 140))
    plast = M("plastic", (0.95, 0.97, 1.0), 0.1)
    plast.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.8
    packs = []
    for i, (x, y, z, rz) in enumerate([(-0.7, -0.35, 0.33, 0.05), (0.7, -0.35, 0.33, -0.08), (-0.7, 0.4, 0.33, -0.04), (0.7, 0.4, 0.33, 0.06), (0.0, 0.0, 0.48, 0.12)]):
        pk = T.empty("pack", (x, y, z)); pk.rotation_euler.z = rz
        for r in range(4):
            for c in range(5):
                kp.karipap_flat(((c - 2) * 0.24, (r - 1.5) * 0.17, -0.06), 0.0, 0.22, raw=True, parent=pk)
        T.rbox("bag", (0, 0, 0.02), (1.3, 0.78, 0.16), plast, parent=pk, bev=0.06)
        label_plane(p, (0.38, -0.12, 0.105), (0.42, 0.28), rot=(0, 0, 0), parent=pk)
        packs.append(pk)
    T.world_sky(top=(0.8, 0.85, 0.9), bottom=(0.9, 0.9, 0.9), strength=0.5)
    K.area((0, -3, 4), (0, 0, 0.3), 280, 4, (0.95, 0.97, 1.0)); K.area((0, 0, 1.0), (0, 0, 0), 40, 2.5, (0.7, 0.85, 1.0))
    K.area((-3, 1, 3), (0, 0, 0.5), 120, 3, (1, 0.95, 0.9))
    return packs


def kenduri():
    T.rbox("floor", (0, 0, -1.2), (30, 30, 0.2), M("floorwood", (0.55, 0.35, 0.2), 0.4), bev=0.0)
    from PIL import Image, ImageDraw
    pth = os.path.join(TEX, "batik.png")
    if not os.path.exists(pth):
        im = Image.new("RGB", (512, 512), (150, 30, 60)); d = ImageDraw.Draw(im); rnd = random.Random(2)
        for y in range(0, 512, 64):
            for x in range(0, 512, 64):
                ox = 32 if (y // 64) % 2 else 0
                d.ellipse((x + ox - 22, y - 22, x + ox + 22, y + 22), outline=(240, 190, 80), width=5)
                d.ellipse((x + ox - 8, y - 8, x + ox + 8, y + 8), fill=(250, 220, 140))
        im.save(pth)
    cloth = bpy.data.materials.new("cloth_batik"); cloth.use_nodes = True
    nt = cloth.node_tree; b = nt.nodes["Principled BSDF"]
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(pth); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0]); nt.links.new(ti.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8; b.inputs["Sheen Weight"].default_value = 0.5
    T.rbox("table", (0, 0, -0.1), (8, 4, 0.2), cloth, bev=0.03)
    brass = M("brass", (0.85, 0.62, 0.25), 0.25)
    brass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    T.cyl("dulang", (0, 0, 0.04), 1.3, 0.08, brass, verts=64)
    T.torus("dulrim", (0, 0, 0.09), 1.28, 0.05, brass)
    kps = karipap_pile((0, 0, 0.1), 70, 1.05, seed=9, s=S * 0.95)
    # kuih lain
    for i, (x, y, c) in enumerate([(2.6, 0.4, (0.3, 0.7, 0.3)), (-2.6, 0.5, (0.95, 0.5, 0.6)), (2.4, -1.1, (0.95, 0.85, 0.4))]):
        kp.plate((x, y, 0), 0.75)
        for k in range(6):
            T.rbox("kuih", (x + (k % 3 - 1) * 0.3, y + (k // 3 - 0.5) * 0.32, 0.14 + (0.18 if k == 4 else 0)), (0.26, 0.26, 0.16), M(f"kuih{i}", c, 0.5, sss=0.2), bev=0.03)
    for x in (-1.8, 1.8):
        T.cyl("cup", (x, -1.4, 0.25), 0.22, 0.5, kp.glass_mat("cupg", (1, 0.95, 0.9), 0.05))
        T.cyl("tea", (x, -1.4, 0.2), 0.2, 0.36, M("tea", (0.55, 0.3, 0.12), 0.1))
    T.world_sky(top=(0.6, 0.55, 0.5), bottom=(0.9, 0.8, 0.65), strength=0.45)
    K.area((-3, -4, 5), (0, 0, 0.3), 380, 4, (1, 0.9, 0.75)); K.area((4, 2, 4), (0, 0, 0.4), 220, 3, (1.0, 0.8, 0.6))
    K.point((0, 2.5, 3), 80, (1, 0.75, 0.5), 0.4)
    return kps


def kraft_box(loc, label, open_top=False, rotz=0.0, s=1.0):
    kr = M("kraft", (0.62, 0.45, 0.28), 0.8)
    o = T.rbox("box", (loc[0], loc[1], loc[2] + 0.25 * s), (1.2 * s, 0.9 * s, 0.5 * s), kr, bev=0.02)
    o.rotation_euler.z = rotz
    p = label_tex(os.path.join(TEX, f"box_{label}.png"), [("KARIPAP", 70, (120, 40, 20)), (label, 80, (30, 30, 30))], size=(512, 300), bg=(250, 245, 230))
    label_plane(p, (0, -0.452 * s, 0.0), (0.7 * s, 0.4 * s), parent=o)
    if open_top:
        T.rbox("boxin", (0, 0, 0.2 * s), (1.1 * s, 0.8 * s, 0.05 * s), M("kraftin", (0.5, 0.35, 0.2), 0.9), parent=o, bev=0.0)
        for r in range(3):
            for c in range(4):
                kp.karipap_flat(((c - 1.5) * 0.26 * s, (r - 1) * 0.24 * s, 0.2 * s), 0.1, 0.26 * s, parent=o)
    return o


def phone(loc, rotz=0.0):
    from PIL import Image, ImageDraw, ImageFont
    pth = os.path.join(TEX, "chat.png")
    if not os.path.exists(pth):
        W_, H_ = 540, 1100
        im = Image.new("RGB", (W_, H_), (236, 229, 221)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W_, 120), fill=(30, 110, 90))
        fb = ImageFont.truetype(kp.FONT_PB, 34); fs = ImageFont.truetype(kp.FONT_PB, 30)
        d.ellipse((24, 30, 84, 90), fill=(240, 180, 80)); d.text((100, 60), "Tempahan Karipap", font=fb, fill=(255, 255, 255), anchor="lm")
        msgs = [("Kak, esok nak 50 biji untuk pejabat", 0), ("Boleh! Hantar 7.30 pagi ya", 1), ("Sekolah: 120 biji, Jumaat", 0),
                ("Kilang shift pagi: 200 biji", 0), ("Siap dicatat. Terima kasih!", 1), ("Nak 30 biji lagi boleh?", 0)]
        y = 160
        for txt, me in msgs:
            tw = d.textlength(txt, font=fs) + 40
            x0 = W_ - tw - 20 if me else 20
            d.rounded_rectangle((x0, y, x0 + tw, y + 70), 18, fill=(220, 248, 198) if me else (255, 255, 255))
            d.text((x0 + 20, y + 35), txt, font=fs, fill=(30, 30, 30), anchor="lm"); y += 95
        im.save(pth)
    o = T.rbox("phone", (loc[0], loc[1], loc[2] + 0.04), (0.75, 1.5, 0.08), M("phonebody", (0.06, 0.06, 0.07), 0.25, coat=0.8), bev=0.06)
    o.rotation_euler.z = rotz
    scr = label_plane(pth, (0, 0, 0.042), (0.68, 1.38), rot=(0, 0, 0), parent=o, emit=1.2, rough=0.1)
    return o


def loyalty_card(loc, rotz=0.0):
    from PIL import Image, ImageDraw, ImageFont
    pth = os.path.join(TEX, "loyalty.png")
    if not os.path.exists(pth):
        im = Image.new("RGB", (900, 560), (255, 244, 220)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 900, 130), fill=(170, 40, 30))
        d.text((450, 65), "KAD SETIA KARIPAP", font=ImageFont.truetype(kp.FONT_P, 56), fill=(255, 230, 120), anchor="mm")
        for i in range(10):
            x = 110 + (i % 5) * 170; y = 250 + (i // 5) * 170
            d.ellipse((x - 62, y - 62, x + 62, y + 62), outline=(170, 40, 30), width=6)
            if i < 8:
                d.ellipse((x - 48, y - 48, x + 48, y + 48), fill=(220, 70, 60)); d.text((x, y), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60), fill=(255, 255, 255), anchor="mm")
            elif i == 9:
                d.text((x, y), "FREE", font=ImageFont.truetype(kp.FONT_P, 34), fill=(170, 40, 30), anchor="mm")
        im.save(pth)
    o = T.rbox("card", (loc[0], loc[1], loc[2] + 0.01), (1.8, 1.12, 0.02), M("cardw", (1, 0.97, 0.9), 0.4), bev=0.01)
    o.rotation_euler.z = rotz
    label_plane(pth, (0, 0, 0.0115), (1.78, 1.1), rot=(0, 0, 0), parent=o, rough=0.35)
    return o


def tray_tower(x, n_trays, top_fill=True, seed=0):
    """Menara dulang karipap; pulangkan (senarai dulang, kosong_atas)."""
    trays = []
    for i in range(n_trays):
        z = i * 0.32
        e = T.empty("tr", (x, 0, z))
        kp.tray((0, 0, 0), 1.6, 1.1, parent=e)
        for r in range(4):
            for c in range(5):
                kp.karipap_flat(((c - 2) * 0.3, (r - 1.5) * 0.25, 0.03), 0.1 * ((r + c) % 3), 0.26, parent=e)
        trays.append(e)
    top = T.empty("towertop", (x, 0, n_trays * 0.32 + 0.3))
    return trays, top


# ------------------------------------------------------------------ shot
def K01(N):
    kp.kitchen(); kp.plate((0, 0, 0), 0.75)
    for (x, y, rz) in ((-0.28, 0.22, -0.5), (0.3, 0.2, 0.7)): karipap((x, y, 0.05), (0, 0, rz), S * 0.97)
    hero = karipap((0, -0.08, 0.05), (0, 0, 0.12), S); drop(hero, 4, 0.9, 12)
    kp.potato((-1.2, 0.5, 0.17)); kp.onion((1.1, 0.7, 0)); kp.spice_pack((-0.9, 1.3, 0))
    K.camera_rig([(1, (0.95, -1.75, 0.62), (0, -0.05, 0.16), 62), (N, (-0.55, -1.55, 0.5), (0, -0.02, 0.14), 70)], fstop=2.2)
    return {"hero": hero}


def K02(N):
    kp.kitchen(); calc, keys = kp.calculator((0.1, 0.4, 0), -0.15, 0.85)
    kp.plate((-0.9, -0.6, 0), 0.6); fg = karipap((-0.9, -0.62, 0.05), (0, 0, 0.5), S)
    for k, w in zip([keys[13], keys[3], keys[14]], ["Jom", "kira", "betul"]):
        f = wf(w, 1); z = k.location.z
        kf(k, "location", max(1, f - 1), tuple(k.location)); kf(k, "location", f + 1, (k.location.x, k.location.y, z - 0.03)); kf(k, "location", f + 4, tuple(k.location))
    K.camera_rig([(1, (0.5, -2.1, 1.6), (0.1, 0.35, 0.1), 50), (N, (0.35, -1.45, 1.05), (0.1, 0.4, 0.08), 55)], fstop=2.2)
    return {"calc": calc}


def K03(N):
    kp.kitchen()
    a = {}
    items = [("tepung", lambda: kp.flour_bag((-0.95, 1.55, 0), 0.15)),
             ("marjerin", lambda: kp.tub((0.0, 1.6, 0), "MARJERIN", (1.0, 0.85, 0.25))),
             ("kentang", lambda: kp.potato((0.95, 1.5, 0.17))),
             ("bawang", lambda: kp.onion((-1.05, 0.55, 0))),
             ("rempah", lambda: kp.spice_pack((1.05, 0.6, 0), -0.25)),
             ("minyak", lambda: kp.bottle_oil((-1.05, -0.55, 0))),
             ("gas", lambda: kp.gas_tank((1.1, -0.6, 0), 0.5)),
             ("plastik", lambda: T.empty("bags", (0.0, -1.35, 0)))]
    tray = T.empty("traygrp", (0, 0.05, 0)); kp.tray((0, 0, 0), 1.3, 1.0, parent=tray)
    for r in range(3):
        for c in range(4): kp.karipap_flat(((c - 1.5) * 0.3, (r - 1) * 0.3, 0.03), 0.2, 0.26, raw=True, parent=tray)
    pop(tray, wf("100", 2), (1, 1, 1), 8); a["tray"] = tray
    for w, fn in items:
        before = set(bpy.data.objects)
        o = fn()
        new = [x for x in bpy.data.objects if x not in before and x.parent is None]
        cx = sum(x.location.x for x in new) / len(new); cy = sum(x.location.y for x in new) / len(new)
        grp = T.empty("g_" + w, (cx, cy, 0))
        for x in new:
            if x is grp: continue
            x.parent = grp; x.location = (x.location.x - cx, x.location.y - cy, x.location.z)
        if w == "plastik":
            kp.plastic_bags((0, 0, 0)); [setattr(x, "parent", grp) for x in bpy.data.objects if x.name.startswith("bag") and x.parent is None]
        if w == "kentang":
            p2 = kp.potato((-0.25, 0.25, 0.17), seed=3); p2.parent = grp
        pop(grp, wf(w, 2), (1, 1, 1), 7)
        a[w] = grp
    K.camera_rig([(1, (0.0, -2.2, 4.3), (0.0, 0.2, 0.2), 36), (N, (-0.15, -1.9, 3.9), (0.0, 0.25, 0.2), 36)], fstop=5.6)
    return a


def K04(N):
    kp.kitchen()
    t = T.empty("tray100", (0, 0, 0)); kp.tray((0, 0, 0), 3.4, 3.4, parent=t)
    for r in range(10):
        for c in range(10):
            kp.karipap_flat(((c - 4.5) * 0.32, (r - 4.5) * 0.32, 0.03), 0.3 * ((r * 7 + c) % 5) - 0.6, 0.27, parent=t)
    K.camera_rig([(1, (0.0, -1.4, 4.6), (0, 0.1, 0), 40), (N, (-1.2, -2.2, 3.1), (0, 0.1, 0), 36)], fstop=4.0)
    return {"tray": t}


def K05(N, label="RM1", col=(0.92, 0.75, 0.5)):
    kp.studio(col, tuple(c * 0.92 for c in col))
    c = kp.coin((0.0, 0.0, 0.52), 0.48, label)
    kf(c, "rotation_euler", 1, (math.pi / 2, 0, -0.6)); kf(c, "rotation_euler", N, (math.pi / 2, 0, -0.6 + 2 * math.pi * N / 72))
    for f_ in range(1, N + 1):
        pass
    kp.plate((1.0, -0.2, 0), 0.55); karipap((1.0, -0.22, 0.05), (0, 0, 0.6), S)
    K.camera_rig([(1, (0.5, -4.2, 1.1), (0.45, 0, 0.45), 50), (N, (0.4, -3.6, 0.95), (0.45, 0, 0.45), 52)], fstop=2.8)
    return {"coin": c}


def K06(N):
    kps = kp.stall()
    sign = T.empty("signA", (0, 0.2, 1.0))
    K.camera_rig([(1, (-4.6, -5.2, 2.0), (0, 1.0, 1.4), 32), (N, (-2.6, -5.6, 1.8), (0, 1.0, 1.4), 34)], fstop=4.0)
    return {"stall": sign}


def K07(N):
    kp.stall()
    wok = T.empty("wokA", (1.2, 1.0, 1.6))
    oil = [o for o in bpy.data.objects if o.name.startswith("oilsurf")]
    rnd = random.Random(3)
    for i in range(10):  # gelembung minyak
        b = T.sphere("bub", (1.2 + rnd.uniform(-0.4, 0.4), 1.0 + rnd.uniform(-0.4, 0.4), 1.5), (0.03, 0.03, 0.02), M("bubble", (1, 0.9, 0.6), 0.05, coat=1.0))
        for f in range(1, N + 1, 6):
            kf(b, "scale", f, (0.03 * (0.5 + rnd.random()),) * 3)
    K.camera_rig([(1, (2.6, -2.0, 2.4), (0.6, 1.0, 1.4), 40), (N, (1.8, -2.4, 2.2), (0.4, 1.0, 1.4), 45)], fstop=2.8)
    return {"wok": wok}


def K08(N):
    kp.kitchen(); calc, keys = kp.calculator((0.4, 0.2, 0), 0.25, 0.85)
    kp.plate((-0.7, 0.1, 0), 0.6)
    for (x, y, rz) in ((-0.85, 0.05, 0.3), (-0.55, 0.3, -0.5), (-0.6, -0.15, 1.2)): karipap((x, y, 0.05), (0, 0, rz), S)
    K.camera_rig([(1, (1.6, -1.9, 0.6), (0.0, 0.2, 0.2), 45), (N, (0.9, -2.3, 0.75), (-0.1, 0.2, 0.2), 45)], fstop=2.0)
    return {"calc": calc}


def K09(N):
    kp.studio((0.95, 0.78, 0.5), (0.9, 0.7, 0.45))
    trays, top = tray_tower(0, 8)
    for i, tr in enumerate(trays):
        f = 3 + i * max(2, (N - 30) // 8)
        z = tr.location.z
        kf(tr, "location", 1, (0, 0, z + 6)); kf(tr, "location", max(1, f - 1), (0, 0, z + 6))
        kf(tr, "location", f + 6, (0, 0, z - 0.03)); kf(tr, "location", f + 8, (0, 0, z))
    K.camera_rig([(1, (0.2, -4.2, 0.7), (0, 0, 0.7), 35), (N, (1.2, -4.0, 2.0), (0, 0, 1.3), 35)], fstop=4.0)
    return {"top": top}


def K10(N):
    kp.stall()
    K.camera_rig([(1, (3.5, -3.8, 1.3), (0, 1.0, 1.5), 30), (N, (4.6, -3.0, 1.5), (0, 1.0, 1.6), 30)], fstop=4.0)
    return {}


def K11(N):
    kp.stall(empty=True, evening=True)
    left = [karipap((-0.6 + x, 0.8 + y, 1.21), (0, 0, rz), 0.42) for (x, y, rz) in ((-0.4, 0.1, 0.2), (0.1, -0.2, 1.0), (0.4, 0.2, -0.4))]
    case = T.empty("case", (-0.6, 0.8, 1.55))
    K.camera_rig([(1, (-0.25, -1.3, 2.55), (-0.6, 0.8, 1.3), 42), (N, (-0.45, -0.9, 2.35), (-0.6, 0.8, 1.28), 46)], fstop=2.8)
    return {"case": case}


def K12(N):
    kp.stall(evening=True)
    K.camera_rig([(1, (-2.0, -4.0, 1.4), (0, 1.0, 1.4), 30), (N, (-1.0, -6.0, 4.0), (0, 1.0, 1.2), 30)], fstop=5.6)
    return {}


def K13(N):
    kp.kitchen(); kp.plate((0, 0, 0), 0.75)
    hero = karipap((0.05, -0.05, 0.05), (0, 0, 0.2), S)
    fgk = karipap((-0.6, -1.3, 0.0), (0, 0, -0.4), S)
    cam, tgt = K.camera_rig([(1, (0.4, -2.1, 0.45), (-0.55, -1.3, 0.12), 85), (int(N * 0.35), (0.35, -2.0, 0.45), (0.05, -0.05, 0.15), 85),
                             (N, (0.15, -1.75, 0.4), (0.05, -0.05, 0.15), 85)], fstop=1.6)
    return {"hero": hero}


def K14(N):
    kp.stall(empty=True, evening=True)
    rnd = random.Random(8); lm = M("dryleaf", (0.55, 0.35, 0.12), 0.8)
    for i in range(14):
        lf = T.sphere("leafd", (0, 0, 0), (0.08, 0.05, 0.01), lm)
        x0 = rnd.uniform(-6, -3); y0 = rnd.uniform(-2.5, 0); sp = rnd.uniform(3.5, 6.0)
        for f in range(1, N + 1, 4):
            t = f / FPS
            kf(lf, "location", f, (x0 + sp * t, y0 + 0.3 * math.sin(t * 3 + i), 0.05 + abs(0.4 * math.sin(t * 4 + i))))
            kf(lf, "rotation_euler", f, (t * 5 + i, t * 3, t * 2))
    sign = T.empty("signA", (0, 0.2, 1.0))
    K.camera_rig([(1, (0.5, -7.5, 1.4), (0, 1.0, 1.3), 35), (N, (0.3, -5.6, 1.3), (0, 1.0, 1.3), 35)], fstop=4.0)
    return {"stall": sign}


def K15(N):
    kedai_runcit()
    K.camera_rig([(1, (-2.8, -4.4, 2.4), (0.2, 1.0, 1.4), 32), (N, (-1.4, -4.6, 2.1), (0.3, 1.0, 1.4), 34)], fstop=4.0)
    return {"jar": T.empty("jarA", (0.6, 0.55, 2.1))}


def K16(N): return K05(N, "RM1", (0.55, 0.75, 0.6))


def K17(N):
    kedai_runcit()
    K.camera_rig([(1, (1.6, -1.8, 1.9), (0.6, 0.55, 1.55), 50), (N, (1.0, -1.6, 1.75), (0.6, 0.55, 1.5), 55)], fstop=2.0)
    return {"jar": T.empty("jarA", (0.6, 0.55, 2.1))}


def K18(N):
    kp.kitchen()
    plast = kp.plastic_mat()
    bag = T.empty("bag", (0, 0, 0))
    for i, (x, rz) in enumerate(((-0.22, 0.2), (0.22, -0.15), (0.0, 0.05))):
        karipap((x, 0.05 * i, 0.03 + 0.12 * (i == 2)), (0, 0, rz), S * 0.85, parent=bag)
    T.rbox("bagb", (0, 0, 0.14), (1.1, 0.75, 0.3), plast, parent=bag, bev=0.1)
    from PIL import Image, ImageDraw, ImageFont
    pth = os.path.join(TEX, "qr.png")
    if not os.path.exists(pth):
        im = Image.new("RGB", (400, 480), (255, 255, 255)); d = ImageDraw.Draw(im); rnd = random.Random(11)
        for y in range(25):
            for x in range(25):
                if rnd.random() < 0.5: d.rectangle((25 + x * 14, 25 + y * 14, 25 + x * 14 + 13, 25 + y * 14 + 13), fill=(0, 0, 0))
        for (x, y) in ((25, 25), (25 + 18 * 14, 25), (25, 25 + 18 * 14)):
            d.rectangle((x, y, x + 97, y + 97), fill=(0, 0, 0)); d.rectangle((x + 14, y + 14, x + 83, y + 83), fill=(255, 255, 255))
            d.rectangle((x + 28, y + 28, x + 69, y + 69), fill=(0, 0, 0))
        d.text((200, 440), "TEMPAH: WHATSAPP", font=ImageFont.truetype(kp.FONT_PB, 30), fill=(20, 120, 70), anchor="mm")
        im.save(pth)
    stk = label_plane(pth, (0.3, -0.38, 0.17), (0.28, 0.34), rot=(math.pi / 2, 0, 0), parent=bag, rough=0.3)
    pop(stk, wf("sticker", 16), tuple(stk.scale), 6)
    K.camera_rig([(1, (0.9, -2.0, 0.7), (0.1, -0.2, 0.15), 60), (N, (0.55, -1.5, 0.45), (0.25, -0.35, 0.17), 70)], fstop=2.0)
    return {"qr": stk}


def K19(N):
    kp.kitchen(night=True)
    ph = kp.phone((0, 0, 0), 0.15) if hasattr(kp, "phone") else phone((0, 0, 0), 0.15)
    kraft_box((-1.6, 0.7, 0), "PEJABAT", rotz=0.2)
    kp.plate((1.4, 0.5, 0), 0.6); karipap((1.4, 0.48, 0.05), (0, 0, 0.3), S)
    K.camera_rig([(1, (0.4, -1.9, 1.9), (0, 0, 0.0), 45), (N, (0.15, -1.3, 1.5), (0, 0.05, 0.0), 50)], fstop=2.4)
    return {"phone": ph}


def K20(N):
    kp.kitchen()
    a = {}
    for i, (lab, x, y) in enumerate((("PEJABAT", -1.4, 0.4), ("SEKOLAH", 0.0, 0.5), ("KILANG", 1.4, 0.35))):
        a[lab] = kraft_box((x, y, 0), lab, open_top=(i == 1), rotz=0.08 * (i - 1))
        kraft_box((x, y, 0.5), lab, rotz=-0.05 * (i - 1)) if i != 1 else None
    K.camera_rig([(1, (-2.2, -3.0, 1.6), (-0.6, 0.4, 0.5), 40), (N, (1.6, -3.2, 1.8), (0.4, 0.4, 0.5), 40)], fstop=3.2)
    return {}


def K21(N):
    packs = freezer()
    K.camera_rig([(1, (0.4, -2.6, 2.9), (0, 0, 0.35), 40), (N, (0.2, -1.8, 2.3), (0, 0.0, 0.4), 45)], fstop=3.2)
    return {"pack": packs[-1]}


def K22(N):
    kenduri()
    K.camera_rig([(1, (-2.0, -3.0, 2.0), (0, 0, 0.3), 40), (N, (1.6, -3.3, 2.1), (0, 0, 0.3), 40)], fstop=3.5)
    return {"dulang": T.empty("dul", (0, 0, 0.6))}


def K23(N):
    kp.studio((0.93, 0.82, 0.62), (0.88, 0.76, 0.55))
    a = {}
    P4 = [(-1.15, 1.0), (1.15, 1.0), (-1.15, -1.0), (1.15, -1.0)]
    a["awal"] = kraft_box((P4[0][0], P4[0][1], 0), "PEJABAT", open_top=True, s=0.9)
    g = kp.glass_mat("glass", (0.98, 1, 1), 0.02)
    x, y = P4[1]
    T.cyl("jar", (x, y, 0.45), 0.38, 0.85, g); T.cyl("jarlid", (x, y, 0.91), 0.4, 0.08, M("lidred", (0.85, 0.15, 0.15), 0.3))
    karipap_pile((x, y, 0.05), 10, 0.28, seed=3, s=0.34); a["kedai"] = T.empty("kd", (x, y, 0.5))
    plast = kp.plastic_mat()
    x, y = P4[2]
    pk = T.empty("pack", (x, y, 0.12)); pk.rotation_euler.z = 0.15
    for r in range(4):
        for c in range(5): kp.karipap_flat(((c - 2) * 0.24, (r - 1.5) * 0.17, -0.06), 0.0, 0.22, raw=True, parent=pk)
    T.rbox("bag", (0, 0, 0.02), (1.3, 0.78, 0.16), plast, parent=pk, bev=0.06); a["beku"] = pk
    brass = M("brass", (0.85, 0.62, 0.25), 0.25); brass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    x, y = P4[3]
    T.cyl("dulang", (x, y, 0.04), 0.8, 0.07, brass, verts=64)
    karipap_pile((x, y, 0.08), 22, 0.62, seed=5, s=0.34); a["majlis"] = T.empty("mj", (x, y, 0.4))
    K.camera_rig([(1, (0.0, -3.3, 3.7), (0, 0, 0.25), 36), (N, (0.3, -2.9, 3.3), (0, 0, 0.25), 36)], fstop=5.6)
    return a


def K24(N):
    r = K01(N)
    cam = bpy.context.scene.camera
    return r


def K25(N):
    kp.studio((0.95, 0.8, 0.55), (0.9, 0.72, 0.48))
    t1, top1 = tray_tower(-1.3, 6); t2, top2 = tray_tower(1.3, 8)
    for i, tr in enumerate(t1 + t2):
        f = 2 + (i % len(t1 if tr in t1 else t2)) * 3
        z = tr.location.z; x = tr.location.x
        kf(tr, "location", 1, (x, 0, 0)); kf(tr, "location", f, (x, 0, 0)); kf(tr, "location", f + 8, (x, 0, z))
    K.camera_rig([(1, (0, -5.4, 0.9), (0, 0, 1.0), 32), (N, (0.4, -5.6, 2.0), (0, 0, 1.3), 32)], fstop=5.6)
    return {"t1": top1, "t2": top2}


def K26(N):
    kp.kitchen()
    card = loyalty_card((0.1, 0.1, 0), -0.12)
    kp.plate((-1.1, -0.6, 0), 0.55); karipap((-1.1, -0.62, 0.05), (0, 0, 0.4), S)
    karipap((1.2, -0.5, 0.0), (0, 0, -0.6), S)
    K.camera_rig([(1, (0.3, -2.4, 2.2), (0.1, 0.0, 0.0), 45), (N, (0.15, -1.8, 1.8), (0.1, 0.05, 0.0), 48)], fstop=2.8)
    return {"card": card}


def K27(N):
    kp.kitchen(); kp.plate((0, 0, 0), 0.85)
    karipap_pile((0, 0, 0.05), 16, 0.6, seed=12, s=S)
    K.camera_rig([(1, (1.2, -2.3, 1.1), (0, 0, 0.25), 55), (N, (-0.8, -2.2, 0.9), (0, 0, 0.25), 55)], fstop=2.4)
    return {}


def K28(N):
    kp.kitchen(); kp.plate((0, 0, 0), 0.75)
    for (x, y, rz) in ((-0.28, 0.22, -0.5), (0.3, 0.2, 0.7), (0, -0.08, 0.12)): karipap((x, y, 0.05), (0, 0, rz), S)
    K.camera_rig([(1, (0.3, -1.6, 0.55), (0, 0, 0.15), 60), (N, (0.5, -3.2, 1.5), (0, 0.1, 0.2), 45)], fstop=2.8)
    return {"hero": T.empty("h", (0, 0, 0.25))}


SHOTFN = {s: globals()[s] for s, _, _ in SHOTS}
NIGHT = {"K19"}


def run(sid, out, w, h, spp):
    d = os.path.join(out, sid)
    N = nframes(sid)
    if os.environ.get("SKIP_DONE") and os.path.exists(os.path.join(out, f"{sid}.json")) and os.path.isdir(d) and \
            len(os.listdir(d)) >= len(range(1, N + 1, int(os.environ.get("STEP", "1")))):
        print(f"[{sid}] sudah ada", flush=True); return
    T.reset(); K._M.clear(); kp._KP_MESH.clear()
    CUR["t0"] = span(sid)[0]
    anchors = SHOTFN[sid](N)
    os.makedirs(d, exist_ok=True)
    K.render_setup(w, h, spp, os.path.join(d, "####"), 1, N)
    import realism as R
    R.SKIP |= kp.SKIP_EXTRA
    R.apply(bpy.context.scene, sid, fog=0.12 if sid in ("K06", "K10", "K12", "K14") else 0.0)
    sc = bpy.context.scene; sc.frame_step = int(os.environ.get("STEP", "1"))
    if anchors: K.export_anchors(os.path.join(out, f"{sid}.json"), anchors, 1, N)
    else: json.dump({}, open(os.path.join(out, f"{sid}.json"), "w"))
    t0 = time.time()
    if os.environ.get("STILL"):
        fr = N // 2 if os.environ["STILL"] == "mid" else int(os.environ["STILL"]); sc.frame_set(fr)
        sc.render.filepath = os.path.join(out, f"{sid}_still.jpg"); bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    print(f"[{sid}] {N} frames {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    out, w, h, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    ids = [s for s, _, _ in SHOTS] if a[4:] == ["all"] else a[4:]
    for sid in ids: run(sid, out, w, h, spp)
