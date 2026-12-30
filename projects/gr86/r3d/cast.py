"""Barisan 50 watak asli gaya 'Abang' (kepala bulat putih, garis luar hitam) — untuk animation GR86 & siri akan datang.
Semua watak dibina dari G.abang() + aksesori. Render satu still lutsinar (grid 10x5), label ditambah oleh castsheet.py.
  bl/bin/python cast.py <out_dir> <w> <h> <spp> <indeks 0-49>   -> <out_dir>/NN.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import g3d as G, toy3d as T

rad = math.radians
_mc = {}


def C(col, rough=0.6, metal=0.0, emit=0.0):
    k = (tuple(round(c, 3) for c in col), rough, metal, emit)
    if k not in _mc: _mc[k] = G.M("c%d" % len(_mc), col, rough, metal=metal, emit=emit)
    return _mc[k]


# warna
RED, BLK, WHT = (0.75, 0.04, 0.04), (0.03, 0.03, 0.035), (0.95, 0.95, 0.95)
NAVY, BLUE, SKY = (0.04, 0.07, 0.22), (0.1, 0.3, 0.8), (0.4, 0.65, 0.95)
YEL, ORG, GRN, DGRN = (0.97, 0.78, 0.05), (0.98, 0.4, 0.03), (0.2, 0.62, 0.18), (0.06, 0.25, 0.1)
PINK, PURP, BRN, GREY = (0.95, 0.45, 0.62), (0.42, 0.18, 0.7), (0.38, 0.22, 0.1), (0.45, 0.46, 0.48)
CREAM, MAROON, TEAL, STRAW = (0.92, 0.86, 0.7), (0.42, 0.04, 0.08), (0.05, 0.55, 0.55), (0.88, 0.72, 0.38)
SILV = (0.7, 0.72, 0.75)


# ------------------------------------------------------------------ aksesori kepala (koordinat tempatan 'head')
def cap(a, col, back=True):
    h = a['head']; m = C(col)
    G.outline(T.sphere("cap", (0, 0.03, 0.47), (0.3, 0.285, 0.15), m, h, seg=32))
    T.cyl("capbtn", (0, 0.03, 0.62), 0.03, 0.03, m, h)
    sy = 1 if back else -1
    G.outline(T.rbox("brim", (0, sy * 0.3, 0.43), (0.28, 0.2, 0.025), m, h, bev=0.01, rot=(rad(-12 * sy), 0, 0)))


def beanie(a, col):
    h = a['head']; m = C(col, 0.9)
    G.outline(T.sphere("beanie", (0, 0, 0.43), (0.315, 0.3, 0.22), m, h, seg=28))
    T.torus("roll", (0, 0, 0.42), 1.0, 0.05, m, h).scale = (0.31, 0.295, 1.0)


def pompom(a, col):
    T.sphere("pom", (0, 0, 0.66), (0.07, 0.07, 0.07), C(col, 0.9), a['head'], seg=14)


def songkok(a, col=BLK, z=0.5, d=0.2):
    o = T.cyl("songkok", (0, 0.01, z), 0.285, d, C(col, 0.7), a['head'], verts=40); o.scale = (1, 0.96, 1); G.outline(o)


def tudung(a, col):
    h = a['head']; m = C(col, 0.85)
    G.outline(T.sphere("tudung", (0, 0.07, 0.29), (0.365, 0.34, 0.35), m, h, seg=40))
    G.outline(T.sphere("drape", (0, 0.0, 1.1), (0.27, 0.21, 0.16), m, a['body'], seg=28))


def hair(a, col=BLK, style="short"):
    h = a['head']; m = C(col, 0.7)
    G.outline(T.sphere("hair", (0, 0.035, 0.42), (0.318, 0.3, 0.19), m, h, seg=32))
    if style == "spiky":
        for i in range(7):
            ang = rad(-70 + i * 23)
            T.sphere("spk", (math.sin(ang) * 0.17, 0.05 + math.cos(ang) * 0.04, 0.56), (0.07, 0.07, 0.11), m, h,
                     rot=(0, math.sin(ang) * 0.6, 0), seg=12)
    if style == "pony":
        G.outline(T.sphere("pony", (0, 0.33, 0.33), (0.1, 0.12, 0.17), m, h, seg=16))
    if style == "pigtail":
        for sx in (-1, 1): G.outline(T.sphere("pig", (sx * 0.33, 0.06, 0.32), (0.09, 0.09, 0.15), m, h, seg=16))
    if style == "bun":
        G.outline(T.sphere("bun", (0, 0.12, 0.62), (0.12, 0.12, 0.11), m, h, seg=16))
    if style == "slick":
        T.sphere("quiff", (0.05, -0.12, 0.54), (0.2, 0.14, 0.08), m, h, rot=(0, rad(-10), 0), seg=20)


def glasses(a, col=BLK, sun=False):
    h = a['head']; m = C(col, 0.3)
    for sx in (-1, 1):
        if sun:
            G.outline(T.rbox("lens", (sx * 0.1, -0.305, 0.3), (0.12, 0.02, 0.075), m, h, bev=0.02))
        else:
            T.torus("rim", (sx * 0.1, -0.3, 0.3), 0.055, 0.009, m, h, rot=(rad(90), 0, 0))
    T.tube("bridge", (-0.045, -0.305, 0.31), (0.045, -0.305, 0.31), 0.008, m, h)


def goggles(a):
    h = a['head']
    T.torus("band", (0, 0, 0.42), 1.0, 0.018, C(BLK), h).scale = (0.315, 0.3, 1.0)
    for sx in (-1, 1):
        T.cyl("gog", (sx * 0.1, -0.29, 0.43), 0.06, 0.04, C(SKY, 0.1, emit=0.3), h, rot=(rad(90), 0, 0))


def moustache(a, col=BLK):
    G.outline(T.rbox("misai", (0, -0.29, 0.235), (0.16, 0.03, 0.035), C(col, 0.8), a['head'], bev=0.015))


def beard(a, col=WHT):
    G.outline(T.sphere("beard", (0, -0.17, 0.0), (0.19, 0.12, 0.1), C(col, 0.9), a['head'], seg=24))


def cheeks(a):
    for sx in (-1, 1):
        T.sphere("pipi", (sx * 0.18, -0.24, 0.22), (0.04, 0.01, 0.025), C(PINK, 0.8), a['head'], rot=(0, 0, sx * 0.6), seg=10)


def helmet(a, col, visor=BLK):
    h = a['head']
    G.outline(T.sphere("helmet", (0, 0.1, 0.32), (0.37, 0.36, 0.37), C(col, 0.25), h, seg=40))
    G.outline(T.rbox("visor", (0, -0.2, 0.55), (0.42, 0.14, 0.04), C(visor, 0.1, 0.4), h, bev=0.02, rot=(rad(28), 0, 0)))


def hardhat(a, col=YEL):
    h = a['head']; m = C(col, 0.4)
    G.outline(T.sphere("hh", (0, 0, 0.45), (0.33, 0.32, 0.21), m, h, seg=32))
    G.outline(T.cyl("hhb", (0, -0.03, 0.45), 0.39, 0.025, m, h, verts=40))
    T.rbox("hhr", (0, 0, 0.62), (0.06, 0.5, 0.05), m, h, bev=0.02)


def chefhat(a):
    h = a['head']; m = C(WHT, 0.9)
    G.outline(T.cyl("ch", (0, 0, 0.62), 0.25, 0.3, m, h, verts=32))
    G.outline(T.sphere("chp", (0, 0, 0.8), (0.31, 0.3, 0.13), m, h, seg=24))


def wide_hat(a, col=STRAW, r=0.5, top=0.18):
    h = a['head']; m = C(col, 0.85)
    G.outline(T.cyl("brim", (0, 0, 0.47), r, 0.02, m, h, verts=48))
    G.outline(T.cyl("crown", (0, 0, 0.47 + top / 2), 0.27, top, m, h, verts=32))
    T.cyl("band", (0, 0, 0.5), 0.275, 0.04, C(BRN), h, verts=32)


def bucket(a, col):
    h = a['head']; m = C(col, 0.9)
    G.outline(T.sphere("bk", (0, 0, 0.47), (0.31, 0.3, 0.17), m, h, seg=28))
    G.outline(T.cyl("bkb", (0, 0, 0.44), 0.4, 0.05, m, h, rot=(rad(-6), 0, 0), verts=40))


def peaked(a, col, band=BLK):
    h = a['head']; m = C(col, 0.6)
    G.outline(T.cyl("pk", (0, 0.02, 0.53), 0.31, 0.12, m, h, verts=40))
    T.cyl("pkb", (0, 0.02, 0.47), 0.29, 0.05, C(band), h, verts=40)
    G.outline(T.rbox("pkv", (0, -0.27, 0.45), (0.3, 0.14, 0.02), C(BLK, 0.2), h, bev=0.01, rot=(rad(18), 0, 0)))
    T.sphere("badge", (0, -0.29, 0.53), (0.04, 0.01, 0.04), C(YEL, 0.3, 0.8), h, seg=10)


def bandana(a, col):
    h = a['head']; m = C(col, 0.8)
    G.outline(T.sphere("bd", (0, 0.03, 0.44), (0.32, 0.305, 0.17), m, h, seg=28))
    T.sphere("knot", (0, 0.32, 0.4), (0.06, 0.05, 0.05), m, h, seg=12)


def headband(a, col):
    T.torus("hb", (0, 0, 0.42), 1.0, 0.03, C(col), a['head']).scale = (0.315, 0.3, 1.0)


def headphones(a, col):
    h = a['head']; m = C(col, 0.4)
    G._arc_tube("hp", 0, 0.3, 0.335, rad(0), rad(180), 0.0, 0.025, m, h, 12)
    for sx in (-1, 1):
        G.outline(T.cyl("cup", (sx * 0.32, 0, 0.29), 0.1, 0.08, m, h, rot=(0, rad(90), 0)))


def kopiah(a):
    songkok(a, WHT, 0.48, 0.12)


def crown(a):
    h = a['head']; m = C(YEL, 0.2, 1.0)
    G.outline(T.cyl("crn", (0, 0, 0.6), 0.2, 0.14, m, h, verts=8))
    for i in range(8):
        ang = i * math.pi / 4
        T.sphere("crp", (math.cos(ang) * 0.2, math.sin(ang) * 0.2, 0.7), (0.03,) * 3, m, h, seg=8)


def antenna(a):
    h = a['head']
    T.tube("ant", (0, 0, 0.56), (0, 0, 0.75), 0.012, C(SILV, 0.3, 1.0), h)
    T.sphere("antb", (0, 0, 0.78), (0.04,) * 3, C(RED, 0.3, emit=2.0), h, seg=12)


# ------------------------------------------------------------------ badan (koordinat tempatan 'body')
def torso(a):
    return [o for o in a['body'].children if o.name.startswith('torso')][0]


def logo(a, col=None):
    for o in a['body'].children:
        if o.name.startswith('logo'):
            if col is None: o.hide_render = True
            else: o.material_slots[0].material = C(col)


def belly(a, k=1.25):
    t = torso(a); t.scale = (t.scale[0] * k, t.scale[1] * k * 1.08, t.scale[2])


def pants(a, col, short=False):
    m = C(col, 0.85)
    G.outline(T.sphere("hipb", (0, 0, 0.74), (0.17, 0.125, 0.09), m, a['body'], seg=20))
    for s in ("L", "R"):
        T.tube("pant", (0, 0, 0), (0, 0, -0.22 if short else -0.55), 0.06 if short else 0.052, m, a['J']['hip' + s], verts=14)


def skirt(a, col, long=True):
    G.outline(T.sphere("kain", (0, 0, 0.6 if long else 0.75), (0.22, 0.17, 0.4 if long else 0.18), C(col, 0.85), a['body'], seg=28))


def jacket(a, col, inner=WHT, tie=None, longc=False):
    b = a['body']; t = torso(a); sx, sy, sz = t.scale
    zc, kz = (0.86, 1.3) if longc else (0.95, 1.0)
    G.outline(T.sphere("jkt", (0, 0.005, zc), (sx * 1.06, sy * 1.06, sz * 1.02 * kz), C(col, 0.7), b, seg=28))
    T.rbox("inner", (0, -sy * 1.03, 1.06), (0.08, 0.02, 0.2), C(inner), b, bev=0.01, rot=(rad(-12), 0, 0))
    if tie: necktie(a, tie, y=-sy * 1.07)
    for s in ("L", "R"):
        T.tube("slv", (0, 0, 0), (0, 0, -0.3), 0.04, C(col, 0.7), a['J']['sh' + s], verts=12)


def necktie(a, col, y=-0.16):
    b = a['body']; m = C(col, 0.5)
    T.rbox("tie", (0, y, 0.98), (0.05, 0.012, 0.2), m, b, bev=0.008, rot=(rad(-10), 0, 0))
    T.sphere("knot", (0, y + 0.03, 1.1), (0.025, 0.015, 0.022), m, b, seg=10)


def bowtie(a, col):
    b = a['body']; m = C(col, 0.5)
    for sx in (-1, 1): T.sphere("bow", (sx * 0.035, -0.12, 1.15), (0.035, 0.012, 0.025), m, b, seg=10)


def apron(a, col):
    b = a['body']; m = C(col, 0.85)
    G.outline(T.rbox("apron", (0, -0.165, 0.86), (0.26, 0.015, 0.42), m, b, bev=0.01, rot=(rad(-4), 0, 0)))
    T.tube("strap", (-0.1, -0.13, 1.08), (0.1, -0.13, 1.08), 0.008, m, b, verts=8)


def stripes(a, col, zs=(-0.1, 0.0, 0.1), k=1.01):
    t = torso(a); sx, sy, sz = t.scale
    for dz in zs:
        f = math.sqrt(max(0.0, 1 - (dz / sz) ** 2))
        tr = T.torus("str", (0, 0, 0.95 + dz), 1.0, 0.014, C(col), a['body']); tr.scale = (sx * k * f, sy * k * f, 1.0)


def vest(a, col=ORG, refl=SILV):
    t = torso(a); sx, sy, sz = t.scale
    G.outline(T.sphere("vest", (0, 0, 0.95), (sx * 1.05, sy * 1.06, sz * 0.95), C(col, 0.6), a['body'], seg=28))
    for dz in (-0.08, 0.06):
        f = math.sqrt(max(0.0, 1 - (dz / sz) ** 2))
        tr = T.torus("rf", (0, 0, 0.95 + dz), 1.0, 0.016, C(refl, 0.2, 0.8), a['body']); tr.scale = (sx * 1.07 * f, sy * 1.08 * f, 1.0)


def backpack(a, col):
    G.outline(T.rbox("bag", (0, 0.2, 0.98), (0.26, 0.12, 0.3), C(col, 0.8), a['body'], bev=0.04))


def deliverybox(a, col):
    G.outline(T.rbox("box", (0, 0.34, 1.05), (0.44, 0.36, 0.42), C(col, 0.6), a['body'], bev=0.03))


def towel(a):
    G.outline(T.rbox("tuala", (0.13, 0.0, 1.17), (0.12, 0.34, 0.03), C(WHT, 0.95), a['body'], bev=0.012, rot=(0, rad(28), 0)))


def samping(a, col=YEL):
    G.outline(T.sphere("samping", (0, 0, 0.74), (0.215, 0.165, 0.13), C(col, 0.5, 0.3), a['body'], seg=24))


def scarf(a, col):
    T.torus("scarf", (0, 0, 1.16), 1.0, 0.04, C(col, 0.9), a['body']).scale = (0.15, 0.12, 1.0)


def stethoscope(a):
    G._arc_tube("stet", 0, 1.08, 0.09, rad(200), rad(340), -0.15, 0.008, C(BLK), a['body'], 8)


def cape(a, col):
    G.outline(T.rbox("cape", (0, 0.17, 0.85), (0.38, 0.02, 0.6), C(col, 0.7), a['body'], bev=0.01, rot=(rad(-8), 0, 0)))


def wings(a):
    for sx in (-1, 1):
        G.outline(T.sphere("wing", (sx * 0.2, 0.18, 1.05), (0.18, 0.02, 0.28), C(WHT, 0.8), a['body'], rot=(0, sx * 0.5, 0), seg=16))


def longhair(a, col=BLK, braid=False):
    """Rambut panjang hingga bahu (atau tocang panjang)."""
    hair(a, col)
    h = a['head']; m = C(col, 0.7)
    for sx in (-1, 1):       # rambut sisi turun ke bahu supaya nampak panjang dari depan
        G.outline(T.sphere("lock", (sx * 0.28, 0.06, 0.12), (0.085, 0.13, 0.26), m, h, seg=16))
    if braid:
        for i in range(5): T.sphere("braid", (0.27, -0.04, -0.12 - i * 0.1), (0.055, 0.05, 0.065), m, h, seg=12)
    else:
        G.outline(T.sphere("hairbk", (0, 0.12, 0.18), (0.335, 0.22, 0.33), m, h, seg=32))


def lashes(a):
    h = a['head']; m = C(BLK); fy = -0.285
    for sx in (-1, 1):
        for k in (0, 1):
            T.tube("lash", (sx * (0.115 + k * 0.02), fy, 0.335 - k * 0.012), (sx * (0.14 + k * 0.025), fy - 0.004, 0.36 - k * 0.01), 0.006, m, h, verts=6)


def earrings(a, col=YEL):
    for sx in (-1, 1): T.sphere("ear", (sx * 0.29, -0.02, 0.18), (0.025,) * 3, C(col, 0.2, 1.0), a['head'], seg=10)


def bindi(a):
    T.sphere("bindi", (0, -0.268, 0.395), (0.018, 0.008, 0.018), C(RED, 0.3), a['head'], seg=10)


def turban(a, col):
    h = a['head']; m = C(col, 0.8)
    G.outline(T.sphere("tb", (0, 0.03, 0.46), (0.33, 0.32, 0.2), m, h, seg=32))
    G.outline(T.sphere("tb2", (0, -0.02, 0.58), (0.27, 0.27, 0.14), m, h, rot=(rad(-10), 0, 0), seg=28))


def veil(a, col=WHT):
    """Selendang pengantin di atas tudung."""
    T.torus("crownv", (0, 0.02, 0.5), 1.0, 0.025, C(YEL, 0.2, 1.0), a['head']).scale = (0.3, 0.29, 1.0)
    G.outline(T.rbox("veil", (0, 0.3, 0.1), (0.5, 0.02, 0.7), C(col, 0.9), a['head'], bev=0.02, rot=(rad(12), 0, 0)))


def kurung(a, col, kain=None):
    """Baju kurung / kurta: baju labuh + kain panjang."""
    jacket(a, col, col, None, True)
    if kain: skirt(a, kain)


def saree(a, col, border=YEL):
    skirt(a, col)
    G.outline(T.rbox("pallu", (0.03, -0.14, 0.97), (0.12, 0.02, 0.5), C(col, 0.6), a['body'], bev=0.01, rot=(rad(-6), rad(-32), 0)))
    T.rbox("pallub", (0.03, -0.152, 0.97), (0.03, 0.02, 0.5), C(border, 0.3, 0.6), a['body'], bev=0.005, rot=(rad(-6), rad(-32), 0))


def cheongsam(a, col, trim=YEL):
    b = a['body']
    G.outline(T.sphere("qipao", (0, 0, 0.62), (0.19, 0.15, 0.4), C(col, 0.4), b, seg=28))
    T.torus("collar", (0, 0, 1.17), 1.0, 0.02, C(trim, 0.3, 0.6), b).scale = (0.1, 0.08, 1.0)
    for dz in (0.0, 0.08): T.sphere("frog", (0.07, -0.14, 1.0 + dz), (0.02, 0.01, 0.012), C(trim, 0.3, 0.6), b, seg=8)


def coverall(a, col):
    jacket(a, col, col, None, False); pants(a, col)
    T.rbox("pocket", (0.08, -0.16, 1.02), (0.07, 0.01, 0.06), C(WHT), a['body'], bev=0.005)


def diaper(a):
    G.outline(T.sphere("diaper", (0, 0, 0.74), (0.19, 0.145, 0.11), C(WHT, 0.9), a['body'], seg=20))


def pacifier(a):
    T.sphere("pcf", (0, -0.3, 0.17), (0.05, 0.015, 0.035), C(SKY, 0.3), a['head'], seg=12)


# ------------------------------------------------------------------ barang di tangan (koordinat tempatan bahu, tangan di z=-0.44)
def held(a, side, kind, col=None):
    sh = a['J']['sh' + side]; z = -0.47
    if kind == 'phone':
        G.outline(T.rbox("ph", (0, -0.03, z), (0.07, 0.012, 0.13), C(BLK, 0.2), sh, bev=0.01))
    elif kind == 'wrench':
        m = C(SILV, 0.25, 1.0); T.tube("wr", (0, 0, z + 0.05), (0, 0, z - 0.22), 0.015, m, sh, verts=10)
        T.torus("wrh", (0, 0, z - 0.25), 0.035, 0.012, m, sh, rot=(rad(90), 0, 0))
    elif kind == 'clip':
        G.outline(T.rbox("cb", (0, -0.04, z - 0.05), (0.18, 0.015, 0.24), C(BRN), sh, bev=0.008))
        T.rbox("paper", (0, -0.05, z - 0.07), (0.15, 0.01, 0.18), C(WHT, 0.9), sh, bev=0.004)
    elif kind == 'flag':
        T.tube("pole", (0, 0, z + 0.1), (0, 0, z - 0.45), 0.012, C(SILV, 0.3, 1.0), sh, verts=8)
        G.outline(T.rbox("flag", (0.15, 0, z - 0.33), (0.28, 0.01, 0.2), C(col or ORG, 0.8), sh, bev=0.004))
    elif kind == 'torch':
        T.cyl("tch", (0, 0, z - 0.06), 0.03, 0.18, C(BLK, 0.3), sh, verts=12)
        T.sphere("tl", (0, 0, z - 0.16), (0.035, 0.035, 0.02), C((1, 0.95, 0.7), 0.2, emit=3.0), sh, seg=10)
    elif kind == 'camera':
        G.outline(T.rbox("cam", (0, -0.06, z), (0.16, 0.08, 0.11), C(BLK, 0.3), sh, bev=0.015))
        T.cyl("lens", (0, -0.12, z), 0.04, 0.07, C(GREY, 0.2, 0.8), sh, rot=(rad(90), 0, 0))
    elif kind == 'cane':
        T.tube("cane", (0, 0, z + 0.05), (0, 0, z - 0.6), 0.016, C(BRN, 0.6), sh, verts=8)
    elif kind == 'cup':
        G.outline(T.cyl("cup", (0, -0.03, z), 0.045, 0.11, C(col or WHT, 0.6), sh, verts=16))
    elif kind == 'spatula':
        T.tube("spt", (0, 0, z + 0.05), (0, 0, z - 0.22), 0.012, C(BRN), sh, verts=8)
        T.rbox("spb", (0, 0, z - 0.27), (0.09, 0.01, 0.1), C(SILV, 0.3, 1.0), sh, bev=0.005)
    elif kind == 'key':
        G.outline(T.rbox("fob", (0, -0.03, z - 0.05), (0.05, 0.025, 0.09), C(BLK, 0.3), sh, bev=0.012))
        T.sphere("fobl", (0, -0.045, z - 0.03), (0.012, 0.005, 0.012), C(RED, 0.3, emit=1.0), sh, seg=8)
    elif kind == 'balloon':
        T.tube("str", (0, 0, z), (0, 0, z + 0.55), 0.004, C(WHT), sh, verts=6)
        G.outline(T.sphere("bal", (0, 0, z + 0.7), (0.13, 0.13, 0.16), C(col or RED, 0.2), sh, seg=20))
    elif kind == 'trophy':
        m = C(YEL, 0.2, 1.0); G.outline(T.sphere("cupt", (0, -0.03, z + 0.14), (0.08, 0.08, 0.07), m, sh, seg=16))
        T.cyl("stem", (0, -0.03, z + 0.05), 0.015, 0.1, m, sh); T.cyl("base", (0, -0.03, z), 0.05, 0.03, C(BLK), sh)
    elif kind == 'tyre':
        G.outline(T.torus("ty", (0, -0.12, z - 0.1), 0.14, 0.06, C(BLK, 0.85), sh, rot=(0, rad(90), 0)))
    elif kind == 'mic':
        T.cyl("mic", (0, -0.03, z + 0.05), 0.018, 0.14, C(BLK, 0.3), sh, verts=10)
        T.sphere("mich", (0, -0.03, z + 0.14), (0.035,) * 3, C(GREY, 0.4, 0.6), sh, seg=12)
    elif kind == 'money':
        G.outline(T.rbox("cash", (0, -0.03, z), (0.14, 0.03, 0.07), C(GRN, 0.8), sh, bev=0.006))
    elif kind == 'whistle':
        T.sphere("wh", (0, -0.03, z), (0.03, 0.02, 0.025), C(SILV, 0.2, 1.0), sh, seg=10)


ARM = {'up': (0, 160, 0), 'hold': (-75, 0, 0), 'wave': (0, 140, 0), 'hip': (0, 35, -30), 'down': (0, 0, 0), 'ear': (-40, 150, 0),
       'thumb': (-80, 20, 0), 'cross': (-80, -35, 0)}


def arms(a, L=None, R=None):
    for side, v in (("L", L), ("R", R)):
        if v is None: continue
        x, y, z = ARM[v] if isinstance(v, str) else v
        sgn = -1 if side == "L" else 1       # +Y ke luar untuk R, -Y untuk L
        a['J']['sh' + side].rotation_euler = (rad(x), rad(y * sgn), rad(z * sgn))


# ------------------------------------------------------------------ 50 watak
def mk(P, x, z, spec):
    shirt = C(spec.get('shirt', BLK), 0.8)
    P2 = dict(P, shoe=C(spec.get('shoe', RED), 0.5), cap=C(spec.get('logo', RED), 0.6),
              skin=C(spec['skin'], 0.4, spec.get('skinmetal', 0.0)) if 'skin' in spec else P['skin'])
    a = G.abang(P2, (x, 0, z), rad(spec.get('rot', -14)), shirt=shirt, cap=False, name="c", scale=spec.get('scale', 1.0))
    if spec.get('headk'): a['head'].scale = (spec['headk'],) * 3
    G.set_face(a, 1, spec.get('face', 'open'))
    if 'logo' not in spec: logo(a, None)
    for f in spec.get('do', []):
        f(a)
    arms(a, spec.get('L'), spec.get('R'))
    return a


GROUPS = ["WARGA EMAS", "ABANG-ABANG", "KAKAK-KAKAK", "REMAJA", "KANAK-KANAK"]


def SPECS():
    L = lambda f, *ar, **kw: (lambda a: f(a, *ar, **kw))
    J = (0.12, 0.2, 0.38)   # jeans
    return [
        # ---- WARGA EMAS (5 L / 5 P)
        dict(n="TOK WAN", shirt=CREAM, shoe=BRN, do=[kopiah, L(beard, WHT), L(glasses), L(kurung, CREAM, None), L(pants, CREAM), L(held, 'R', 'cane')], face='happy', R=(-15, 10, 0)),
        dict(n="OPAH", shirt=(0.5, 0.35, 0.6), shoe=BRN, do=[L(tudung, GREY), L(glasses), L(kurung, (0.5, 0.35, 0.6), (0.5, 0.35, 0.6)), cheeks], face='happy'),
        dict(n="PAKCIK HASSAN", shirt=WHT, shoe=BRN, do=[songkok, L(glasses, BLK), L(moustache, GREY), L(pants, GREY)], face='flat'),
        dict(n="MAKCIK SALMAH", shirt=PINK, shoe=WHT, do=[L(tudung, MAROON), L(kurung, PINK, MAROON), cheeks, lashes], face='happy', L='wave'),
        dict(n="UNCLE LIM", shirt=WHT, shoe=(0.3, 0.3, 0.3), do=[L(hair, GREY), L(glasses), L(pants, BLUE, short=True), towel, L(held, 'R', 'cup', WHT)], face='happy', R='hold'),
        dict(n="AUNTY LIM", shirt=(0.6, 0.15, 0.2), shoe=BLK, do=[L(hair, GREY, 'bun'), L(glasses), L(cheongsam, (0.6, 0.15, 0.2)), earrings, lashes], face='happy'),
        dict(n="UNCLE GURDEV", shirt=SKY, shoe=BRN, do=[L(turban, NAVY), L(beard, WHT), L(pants, GREY)], face='happy', L='wave'),
        dict(n="PAATI", shirt=GRN, shoe=BRN, do=[L(hair, GREY, 'bun'), L(saree, GRN, YEL), bindi, L(glasses), earrings], face='happy'),
        dict(n="PAKCIK KEBUN", shirt=DGRN, shoe=(0.2, 0.2, 0.2), do=[L(wide_hat, STRAW), L(moustache, GREY), L(pants, BRN)], face='smug'),
        dict(n="NENEK KAMPUNG", shirt=(0.85, 0.7, 0.4), shoe=BRN, do=[L(tudung, WHT), L(kurung, (0.85, 0.7, 0.4), BRN), L(held, 'R', 'cane')], face='flat', R=(-15, 10, 0)),
        # ---- ABANG-ABANG (dewasa lelaki)
        dict(n="ABANG", logo=RED, do=[L(cap, RED)], face='smug'),
        dict(n="MAT", shirt=WHT, shoe=BLUE, do=[L(cap, BLUE), L(pants, J)], face='happy', R='thumb'),
        dict(n="WEI JIE (MEKANIK)", shirt=(0.1, 0.25, 0.55), shoe=BLK, do=[L(hair, BLK), L(coverall, (0.1, 0.25, 0.55)), L(held, 'R', 'wrench')], face='smug', R='hold'),
        dict(n="RAVI (SALESMAN)", shirt=WHT, shoe=BLK, do=[L(hair, BLK, 'slick'), L(moustache), L(jacket, NAVY, WHT, RED), L(pants, NAVY), L(held, 'R', 'key')], face='happy', R='hold'),
        dict(n="KAKI MODIFY", shirt=BLK, shoe=WHT, logo=YEL, do=[L(cap, BLK), L(glasses, BLK, True), L(pants, GREY), L(held, 'R', 'tyre')], face='smug', R='hold'),
        dict(n="RIDER PENGHANTAR", shirt=ORG, shoe=BLK, do=[L(helmet, WHT), L(pants, BLK), L(deliverybox, ORG)], face='open', R='thumb'),
        dict(n="ABANG BURGER", shirt=WHT, shoe=BLK, do=[L(bandana, RED), L(apron, (0.25, 0.25, 0.28)), L(pants, BLK), L(held, 'R', 'spatula')], face='smug', R='hold'),
        dict(n="ENCIK AZMAN (BOS)", shirt=WHT, shoe=BLK, do=[L(belly, 1.3), L(hair, BLK, 'slick'), L(jacket, (0.15, 0.15, 0.17), WHT, MAROON), L(pants, (0.15, 0.15, 0.17))], face='smug', L='hip'),
        dict(n="PENGANTIN LELAKI", shirt=CREAM, shoe=BLK, do=[L(songkok, BLK), L(kurung, CREAM, None), L(samping, YEL), L(pants, CREAM)], face='happy'),
        dict(n="PENCURI", shirt=(0.12, 0.12, 0.14), shoe=BLK, do=[L(beanie, BLK), L(stripes, WHT), L(pants, BLK)], face='wide'),
        # ---- KAKAK-KAKAK (dewasa perempuan)
        dict(n="KAK NORA (OFIS)", shirt=SKY, shoe=BLK, do=[L(tudung, NAVY), L(kurung, SKY, NAVY), lashes, L(held, 'R', 'cup', (0.6, 0.35, 0.2))], face='open', R='hold'),
        dict(n="KAK TIMAH (NASI LEMAK)", shirt=GRN, shoe=WHT, do=[L(tudung, (0.95, 0.7, 0.2)), L(apron, WHT), L(skirt, DGRN), cheeks, lashes, L(held, 'R', 'spatula')], face='happy', R='up'),
        dict(n="CIKGU AMINAH", shirt=(0.7, 0.4, 0.5), shoe=BRN, do=[L(tudung, (0.95, 0.85, 0.9)), L(glasses), L(kurung, (0.7, 0.4, 0.5), (0.7, 0.4, 0.5)), lashes, L(held, 'R', 'clip')], face='open', R='hold'),
        dict(n="DR. FARAH", shirt=SKY, shoe=BLK, do=[L(tudung, TEAL), L(jacket, WHT, TEAL, None, True), stethoscope, lashes, L(pants, NAVY)], face='happy'),
        dict(n="WANI (MEKANIK)", shirt=RED, shoe=BLK, do=[L(hair, BRN, 'pony'), L(coverall, (0.55, 0.05, 0.05)), lashes, L(held, 'R', 'wrench')], face='smug', R='up'),
        dict(n="SARA (PELUMBA)", shirt=BLK, shoe=BLK, do=[L(helmet, PINK, (0.05, 0.1, 0.3)), L(pants, BLK), L(stripes, PINK, (0.05,)), L(held, 'R', 'trophy')], face='happy', R='up'),
        dict(n="AUNTY MEI", shirt=TEAL, shoe=BLK, do=[L(longhair, BLK), L(cheongsam, TEAL), earrings, lashes, L(held, 'R', 'money')], face='smug', R='hold'),
        dict(n="KAK DEVI", shirt=MAROON, shoe=BRN, do=[L(longhair, BLK, True), L(saree, (0.85, 0.2, 0.45), YEL), bindi, earrings, lashes], face='happy', L='wave'),
        dict(n="PUAN SRI (USAHAWAN)", shirt=WHT, shoe=RED, do=[L(longhair, BRN), L(jacket, (0.15, 0.2, 0.35), WHT), L(skirt, (0.15, 0.2, 0.35), False), earrings, lashes, L(glasses, BLK, True)], face='smug', L='hip'),
        dict(n="PENGANTIN PEREMPUAN", shirt=CREAM, shoe=WHT, do=[L(tudung, WHT), L(veil, WHT), L(kurung, CREAM, CREAM), lashes, cheeks], face='happy'),
        # ---- REMAJA (5 L / 5 P)
        dict(n="AMIR (RACING)", shirt=ORG, shoe=BLK, do=[L(hair, BLK, 'spiky'), L(headband, RED), L(pants, ORG), L(stripes, WHT, (0.0,))], face='smug', L='up'),
        dict(n="JUN (GAMER)", shirt=RED, shoe=BLK, do=[L(hair, BLK, 'spiky'), L(headphones, (0.1, 0.9, 0.4)), L(pants, BLK)], face='squint', L='up', R='up'),
        dict(n="HAZIQ (STREET)", shirt=(0.95, 0.95, 0.9), shoe=RED, do=[L(bucket, BLK), L(scarf, RED), L(pants, (0.3, 0.35, 0.2))], face='smug'),
        dict(n="KUMAR (BUDAK IT)", shirt=GRN, shoe=GREY, do=[L(hair, BLK), L(glasses), L(headphones, BLK), L(pants, GREY), L(held, 'R', 'phone')], face='flat', R='hold'),
        dict(n="DANIEL (DRIFTER)", shirt=TEAL, shoe=BLK, do=[L(cap, YEL), L(pants, BLK), L(held, 'R', 'key')], face='squint', R='hold'),
        dict(n="MIRA (INFLUENCER)", shirt=PURP, shoe=WHT, do=[L(tudung, (0.95, 0.75, 0.85)), L(glasses, BLK, True), L(pants, WHT), lashes, L(held, 'R', 'phone')], face='happy', R='ear'),
        dict(n="AISYAH (SUKAN)", shirt=(0.1, 0.5, 0.9), shoe=WHT, do=[L(tudung, BLK), L(pants, BLK), lashes, L(headphones, WHT)], face='smug', L='up'),
        dict(n="MEI LING", shirt=YEL, shoe=WHT, do=[L(hair, BLK, 'pony'), L(skirt, BLUE, False), lashes, L(backpack, PINK)], face='happy', L='wave'),
        dict(n="PRIYA", shirt=(0.95, 0.55, 0.2), shoe=BRN, do=[L(longhair, BLK, True), L(kurung, (0.95, 0.55, 0.2), None), L(pants, (0.95, 0.85, 0.7)), bindi, earrings, lashes, L(held, 'R', 'camera')], face='happy', R='hold'),
        dict(n="NURUL (PELAJAR U)", shirt=WHT, shoe=BLK, do=[L(tudung, (0.4, 0.2, 0.5)), L(glasses), L(skirt, BLK), lashes, L(backpack, (0.4, 0.2, 0.5))], face='open'),
        # ---- KANAK-KANAK (5 L / 5 P)
        dict(n="ADIK IMAN", shirt=YEL, shoe=BLUE, scale=0.7, headk=1.15, do=[L(cap, SKY, back=False), L(pants, BLUE, short=True)], face='happy', L='wave'),
        dict(n="ADIK AH BOY", shirt=RED, shoe=WHT, scale=0.68, headk=1.15, do=[L(hair, BLK, 'spiky'), L(pants, NAVY, short=True), L(held, 'R', 'balloon', YEL)], face='happy', R=(0, 20, 0)),
        dict(n="ADIK ARJUN", shirt=WHT, shoe=WHT, scale=0.78, headk=1.1, do=[L(hair, BLK), L(pants, (0.1, 0.25, 0.15)), L(backpack, BLUE)], face='open'),
        dict(n="ADIK RAYYAN", shirt=GRN, shoe=RED, scale=0.66, headk=1.18, do=[kopiah, L(kurung, GRN, None), L(pants, GRN)], face='smug'),
        dict(n="BABY UMAR", shirt=SKY, shoe=WHT, scale=0.5, headk=1.35, do=[diaper, pacifier, cheeks], face='open', L='up', R='up'),
        dict(n="ADIK ALYA", shirt=PINK, shoe=PINK, scale=0.7, headk=1.15, do=[L(hair, BRN, 'pigtail'), L(skirt, PURP, False), cheeks, lashes, L(held, 'R', 'balloon', RED)], face='happy', R=(0, 20, 0)),
        dict(n="ADIK SOFEA (SEKOLAH)", shirt=WHT, shoe=WHT, scale=0.78, headk=1.1, do=[L(tudung, WHT), L(kurung, WHT, (0.1, 0.25, 0.6)), lashes, L(backpack, RED)], face='happy'),
        dict(n="ADIK MEI MEI", shirt=(0.95, 0.4, 0.4), shoe=RED, scale=0.66, headk=1.18, do=[L(hair, BLK, 'bun'), L(cheongsam, (0.95, 0.4, 0.4)), cheeks, lashes], face='happy', L='wave'),
        dict(n="ADIK ANJALI", shirt=YEL, shoe=BRN, scale=0.68, headk=1.15, do=[L(longhair, BLK, True), L(skirt, (0.95, 0.4, 0.1), False), bindi, cheeks, lashes], face='smug'),
        dict(n="ADIK HANA", shirt=SKY, shoe=WHT, scale=0.62, headk=1.2, do=[L(tudung, PINK), L(kurung, SKY, SKY), cheeks, lashes, L(held, 'R', 'balloon', BLUE)], face='happy', R=(0, 20, 0)),
    ]


COLS, ROWS, CW, CH = 10, 5, 1.25, 2.45

if __name__ == '__main__':
    # satu watak setiap render (bina 50 watak dalam satu babak jadi kuadratik dalam bpy.ops)
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    i = int(sys.argv[5]); os.makedirs(out, exist_ok=True)
    T.reset(); G.OUTLINED.clear(); P = G.palette()
    specs = SPECS(); assert len(specs) == 50, len(specs)
    mk(P, 0, 0, specs[i])
    wd = bpy.data.worlds.new("w"); bpy.context.scene.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.88, 0.92, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = 1.5
    k = bpy.data.lights.new("soft", 'AREA'); k.energy = 1100; k.size = 6; ko = bpy.data.objects.new("soft", k)
    bpy.context.scene.collection.objects.link(ko); ko.location = (-3, -4, 6); T.look_at(ko, (0, 0, 0.8))
    zc = -0.25 + CH / 2
    cam = G.camera((0, -40, zc), (0, 0, zc), 50, 11); cam.data.type = 'ORTHO'; cam.data.ortho_scale = CH; cam.data.dof.use_dof = False
    G.render_setup(w, h, spp, os.path.join(out, "%02d.png" % (i + 1)), 1, 1, mb=False)
    sc = bpy.context.scene; sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    px = max(1.0, w / 230); sc.render.line_thickness = px
    for ls in sc.view_layers[0].freestyle_settings.linesets: ls.linestyle.thickness = px
    sc.frame_set(1); bpy.ops.render.render(write_still=True)
