"""Tekstur kertas spek (RZ / SZ / RC) untuk syot 'atas kertas'. Lukisan sendiri (PIL)."""
from PIL import Image, ImageDraw, ImageFont
import sys
F = '/home/user/Video-Claude/projects/gr86/build/fonts/'
out = sys.argv[1] if len(sys.argv) > 1 else '../build/r3d/paper.png'
W, H = 1200, 1600
im = Image.new('RGB', (W, H), (246, 243, 234)); d = ImageDraw.Draw(im)
fb = ImageFont.truetype(F + 'montserrat-latin-900-normal.ttf', 92); fm = ImageFont.truetype(F + 'montserrat-latin-800-normal.ttf', 50)
fe = ImageFont.truetype(F + 'Euro.ttf', 120)
d.text((W / 2, 120), 'GR86 2024', font=fe, fill=(25, 25, 28), anchor='mm')
d.text((W / 2, 230), 'PERBANDINGAN SPEK', font=fm, fill=(120, 120, 120), anchor='mm')
cols = [('RZ', 640), ('SZ', 860), ('RC', 1080)]
for n, x in cols:
    d.text((x, 360), n, font=fb, fill=(200, 20, 25) if n == 'RC' else (25, 25, 28), anchor='mm')
rows = ['Rim alloy', 'Speaker 8', 'Radio skrin', 'Aircond auto', 'Lampu LED', 'Kusyen kulit']
for i, r in enumerate(rows):
    y = 480 + i * 165
    d.line((60, y - 80, W - 60, y - 80), fill=(205, 200, 190), width=4)
    d.text((80, y), r, font=fm, fill=(40, 40, 44), anchor='lm')
    for n, x in cols:
        ok = n == 'RZ' or (n == 'SZ' and i in (0, 1, 2, 4))
        if ok:
            d.line((x - 30, y, x - 8, y + 26), fill=(30, 150, 60), width=14); d.line((x - 8, y + 26, x + 34, y - 30), fill=(30, 150, 60), width=14)
        else:
            d.line((x - 26, y - 26, x + 26, y + 26), fill=(205, 25, 30), width=14); d.line((x - 26, y + 26, x + 26, y - 26), fill=(205, 25, 30), width=14)
d.rectangle((960, 380 - 70, 1200 - 0, H - 90), outline=(205, 25, 30), width=0)
im.save(out); print(out)
