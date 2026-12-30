"""Papan cerita (storyboard) GR86 Bahagian 1 gaya 3D: 14 panel, frame tengah setiap syot + nota.
  python3 storyboard.py <frames_dir> <out.jpg>"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import types; sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.modules.setdefault('g3d', types.SimpleNamespace(FPS=24)); sys.modules.setdefault('toy3d', types.ModuleType('toy3d'))
import importlib
PM = importlib.import_module(os.environ.get('PART', 'shots'))
SHOTS = PM.SHOTS

FR, OUT = sys.argv[1], sys.argv[2]
F = '/home/user/Video-Claude/projects/gr86/build/fonts/'
fT = ImageFont.truetype(F + 'montserrat-latin-900-normal.ttf', 44)
fH = ImageFont.truetype(F + 'montserrat-latin-900-normal.ttf', 26)
fB = ImageFont.truetype(F + 'montserrat-latin-800-normal.ttf', 19)
NOTES = getattr(PM, 'NOTES', None) or {
    'S01': ('"Ada orang beli GR86"', 'Hook saat pertama: sepanduk "KENAPA BELI YANG KOSONG?". Kamera tilt turun dari sepanduk ke GR86 atas meja putar. Abang masuk bawa kunci.'),
    'S02': ('"tapi dia pilih"', 'CU Abang senyum sinis, tangan naik. Lensa 55mm f/1.4, latar kereta kabur.'),
    'S03': ('"yang paling kosong sekali"', 'Whip masuk. Kamera tarik naik ke atas (top-down). Dewan gelap, tinggal satu lampu sorot.'),
    'S04': ('"Rim besi"', 'Makro rim besi, kamera meluncur rendah, roda berpusing perlahan.'),
    'S05': ('"speaker ada 2 biji je"', 'Whip. Keratan X-ray: badan lutsinar biru, 2 speaker merah berdenyut.'),
    'S06': ('"radio pun tak ada"', 'Dalam kabin: lubang radio kosong bersarang labah-labah, rama-rama terbang keluar.'),
    'S07': ('"Mesti korang ingat dia tak ada bajet kan?"', 'Abang buka dompet, rama-rama keluar, muka terkejut.'),
    'S08': ('"Kau tunggu dulu."', 'Abang pusing ke kamera, angkat jari. Snap zoom.'),
    'S09': ('"So GR86 ni ada 3 spek."', 'Whip. 3 kereta jatuh ke podium satu-satu. Kamera gegar setiap hentakan.'),
    'S10': ('"RZ yang paling penuh"', 'RZ putih, rim alloy, podium tertinggi. Kamera dongak.'),
    'S11': ('"SZ yang tengah"', 'SZ perak, podium sederhana. Kamera meluncur sisi.'),
    'S12': ('"RC yang paling bawah"', 'RC merah hampir di lantai. Kamera tunduk, lampu berkelip.'),
    'S13': ('"Kalau kau tengok atas kertas"', 'Whip. POV pegang kertas spek; kamera bergerak ke lajur RC (semua X).'),
    'S14': ('"memang orang akan skip RC ni."', 'Orang ramai jalan lalu RC tanpa pandang. Pada "skip" lampu RC padam.'),
}


def wrap(d, txt, font, width):
    out, line = [], ''
    for w in txt.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) > width and line: out.append(line); line = w
        else: line = t
    return out + [line]


COLS, PW, PH = 4, 300, 533
CW, CH = PW + 30, PH + 250
img = Image.new('RGB', (COLS * CW + 30, 130 + ((len(SHOTS) + COLS - 1) // COLS) * CH), (18, 19, 22)); d = ImageDraw.Draw(img)
d.text((30, 40), getattr(PM, 'TITLE', 'GR86 · BAHAGIAN 1 · PAPAN CERITA 3D'), font=fT, fill=(255, 255, 255))
d.text((30, 92), f'{len(SHOTS)} syot · {SHOTS[0][1]:.2f}–{SHOTS[-1][2]:.2f} s · potong setiap 1–3 s · kapsyen satu perkataan', font=fB, fill=(170, 172, 178))
for i, (sid, a, b) in enumerate(SHOTS):
    fs = sorted(glob.glob(f'{FR}/{sid}/*.jpg'))
    pick = fs[int(len(fs) * 0.6)] if fs else None
    x, y = 30 + (i % COLS) * CW, 130 + (i // COLS) * CH
    if pick: img.paste(Image.open(pick).convert('RGB').resize((PW, PH)), (x, y))
    d.rectangle((x, y, x + 74, y + 34), fill=(200, 20, 25)); d.text((x + 10, y + 5), sid, font=fH, fill=(255, 255, 255))
    d.text((x, y + PH + 10), f'{a:.2f}–{b:.2f} s', font=fB, fill=(255, 200, 60))
    vo, note = NOTES[sid]
    yy = y + PH + 36
    for ln in wrap(d, vo, fB, PW):
        d.text((x, yy), ln, font=fB, fill=(255, 255, 255)); yy += 24
    for ln in wrap(d, note, fB, PW)[:7]:
        d.text((x, yy), ln, font=fB, fill=(160, 163, 170)); yy += 23
img.save(OUT, quality=88); print(OUT)
