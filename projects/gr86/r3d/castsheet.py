"""Susun render cast.py jadi helaian watak berlabel.
  python3 castsheet.py <render.png> <out_dir>
Hasil: watak_semua.jpg (50 watak) + watak_1..5.jpg (1080x1920, satu kumpulan setiap helaian)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ast

FONT = '/home/user/Video-Claude/projects/gr86/build/fonts/montserrat-latin-900-normal.ttf'
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cast.py')).read()
COLS, ROWS, CW, CH = 10, 5, 1.25, 2.45
GROUPS = ["WARGA EMAS", "ABANG-ABANG", "KAKAK-KAKAK", "REMAJA", "KANAK-KANAK"]
NAMES = [n for n in __import__('re').findall(r'dict\(n="([^"]+)"', src[src.index('def SPECS'):])]
assert len(NAMES) == 50, len(NAMES)
BG, INK, ACC = (246, 241, 230), (20, 20, 24), (200, 20, 20)


def f(sz): return ImageFont.truetype(FONT, sz)


def cells(img):
    W, H = img.size; ppm = W / (COLS * CW); out = []
    for i in range(50):
        c, r = i % COLS, i // COLS
        x = W / 2 + (c - (COLS - 1) / 2) * CW * ppm
        z0 = ((ROWS - 1) / 2 - r) * CH - 0.95
        top, bot = H / 2 - (z0 + 2.2) * ppm, H / 2 - (z0 - 0.25) * ppm
        out.append(img.crop((int(x - CW / 2 * ppm), int(max(0, top)), int(x + CW / 2 * ppm), int(min(H, bot)))))
    return out


def shadow(d, cx, y, w):
    d.ellipse((cx - w / 2, y - w * 0.07, cx + w / 2, y + w * 0.07), fill=(222, 214, 198))


def label(d, cx, y, text, sz, maxw, wrap=False):
    if wrap:
        parts = text.replace(' (', '\n(').split('\n') if ' (' in text else text.rsplit(' ', 1) if d.textlength(text, font=f(sz)) > maxw and ' ' in text else [text]
        for j, p in enumerate(parts): label(d, cx, y + j * (sz + 6), p, sz if j == 0 else int(sz * 0.8), maxw)
        return
    while sz > 10 and d.textlength(text, font=f(sz)) > maxw: sz -= 1
    d.text((cx, y), text, font=f(sz), fill=INK, anchor='mt')


def paste_char(base, d, cell, cx, ybot, h, idx, name, lsz, lw, wrap=False):
    k = h / cell.height; c = cell.resize((int(cell.width * k), int(h)), Image.LANCZOS)
    shadow(d, cx, ybot - 0.25 / 2.45 * h * 0.98, c.width * 0.55)
    base.alpha_composite(c, (int(cx - c.width / 2), int(ybot - h)))
    d.text((cx - c.width / 2 + 6, ybot - h + 4), f"{idx:02d}", font=f(int(lsz * 0.9)), fill=ACC)
    label(d, cx, ybot + 6, name, lsz, lw, wrap)


def main():
    img = Image.open(sys.argv[1]).convert('RGBA'); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    cs = cells(img)
    # helaian penuh
    cw, chh, head, gh = 300, 560, 170, 70
    W = cw * COLS + 80; H = head + ROWS * (chh + gh + 50) + 60
    base = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(base)
    d.text((W / 2, 50), "50 WATAK · KOMUNITI ABANG", font=f(84), fill=INK, anchor='mt')
    d.text((W / 2, 140), "watak asli gaya Poji animation — tua, muda, lelaki, perempuan", font=f(30), fill=(110, 100, 90), anchor='mt')
    for r in range(ROWS):
        y0 = head + 40 + r * (chh + gh + 50)
        d.rounded_rectangle((40, y0, 40 + 20 + d.textlength(GROUPS[r], font=f(40)) + 20, y0 + 56), 14, fill=ACC)
        d.text((60, y0 + 8), GROUPS[r], font=f(40), fill=(255, 255, 255))
        for c in range(COLS):
            i = r * COLS + c
            paste_char(base, d, cs[i], 40 + cw * c + cw / 2, y0 + gh + chh - 40, chh - 40, i + 1, NAMES[i], 24, cw - 14)
    base.convert('RGB').save(os.path.join(od, 'watak_semua.jpg'), quality=90)
    # 5 helaian portrait 1080x1920
    for r in range(ROWS):
        base = Image.new('RGBA', (1080, 1920), BG + (255,)); d = ImageDraw.Draw(base)
        d.text((540, 90), GROUPS[r], font=f(96), fill=INK, anchor='mt')
        d.text((540, 205), f"KOMUNITI ABANG · {r * 10 + 1:02d}–{r * 10 + 10:02d} / 50", font=f(34), fill=ACC, anchor='mt')
        for k in range(10):
            i = r * 10 + k; c, rr = k % 5, k // 5
            cx = 108 + c * 216; yb = 300 + 640 + rr * 760
            paste_char(base, d, cs[i], cx, yb, 600, i + 1, NAMES[i], 26, 206, wrap=True)
        base.convert('RGB').save(os.path.join(od, f'watak_{r + 1}.jpg'), quality=90)


if __name__ == '__main__':
    main()
