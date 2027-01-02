"""Storyboard hibrid: satu panel setiap syot (frame tengah) + label jenis."""
import sys, os, subprocess, io
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__)); import hyb
part, vid, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
segs = hyb.PARTS[part]; T0 = segs[0][0]
F = ImageFont.truetype('build/fonts/montserrat-latin-800-normal.ttf', 20); F2 = ImageFont.truetype('build/fonts/montserrat-latin-800-normal.ttf', 34)
PW, PH, C = 216, 384, 7
rows = (len(segs) + C - 1) // C
o = Image.new('RGB', (C * (PW + 8) + 8, 70 + rows * (PH + 56)), (14, 14, 16)); d = ImageDraw.Draw(o)
d.text((12, 16), 'GR86 BAHAGIAN 1 — REALISTIK (footage sebenar + CG fotoreal)' if part == 11 else f'GR86 BAHAGIAN {part} — HIBRID (footage sebenar + animasi 3D)', font=F2, fill=(255, 255, 255))
COL = {'CG FOTOREAL': (200, 140, 30), 'FOOTAGE': (60, 170, 90), 'FOOTAGE + 3D': (230, 60, 50), '3D': (70, 120, 220)}
for i, (a, b, s) in enumerate(segs):
    t = (a + b) / 2 - T0 + (0.25 if s.get('ov') else 0)
    png = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', vid, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert('RGB').resize((PW, PH))
    x, y = 8 + (i % C) * (PW + 8), 70 + (i // C) * (PH + 56)
    o.paste(im, (x, y))
    k = 'CG FOTOREAL' if s.get('real') else '3D' if s['kind'] == '3d' else ('FOOTAGE + 3D' if s.get('ov') else 'FOOTAGE')
    d.rectangle((x, y + PH, x + PW, y + PH + 26), fill=COL[k]); d.text((x + 6, y + PH + 3), k, font=F, fill=(255, 255, 255))
    d.text((x + 6, y + PH + 30), f'{a:.1f}–{b:.1f}s', font=F, fill=(200, 200, 200))
o.save(out, quality=88); print(out)
