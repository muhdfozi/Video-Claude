"""Sediakan aset ilustrasi (gaya 'editorial collage') daripada footage pengguna.
  cd projects/gr86 && python3 v2/prep.py
Hasil: build/v2/car_rc.png, car_rz.png, car_sz.png, bg_street.jpg"""
import os, math, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from rembg import remove, new_session

OUT = 'build/v2'; os.makedirs(OUT, exist_ok=True)
SRC = 'raw/Raw Video'
sess = new_session('isnet-general-use')

def frame(id, t):
    p = f'build/illu/src_{id}_{t}.jpg'
    if not os.path.exists(p):
        os.system(f'ffmpeg -v error -y -ss {t} -i "{SRC}/IMG_{id}.MOV" -frames:v 1 -q:v 1 {p}')
    return cv2.imread(p)

def cutout(img):
    rgba = np.array(remove(Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), session=sess))
    return rgba[..., 3]

def painterly(img, sp=8, sr=22, sharpen=0.55):
    """Lukisan digital licin: mean-shift + edge preserving, kontur ditajamkan semula."""
    o = cv2.pyrMeanShiftFiltering(img, sp, sr, maxLevel=1)
    o = cv2.edgePreservingFilter(o, flags=1, sigma_s=20, sigma_r=0.3)
    bl = cv2.GaussianBlur(o, (0, 0), 3)
    o = cv2.addWeighted(o, 1 + sharpen, bl, -sharpen, 0)
    h = cv2.cvtColor(o, cv2.COLOR_BGR2HSV).astype(np.float32)
    h[..., 1] *= 1.08; h[..., 2] = np.clip(h[..., 2] * 1.03 + 4, 0, 255)
    return cv2.cvtColor(h.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)

def smooth_paint(bgr, mask):
    """Permudahkan pantulan (pokok) tapi kekalkan garisan panel yang tajam."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 2.2), 40, 110)
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3), np.uint8)), (0, 0), 2).astype(np.float32) / 255
    e = np.clip(e * 1.6, 0, 1)
    m = (mask > 0).astype(np.float32)
    vb = cv2.GaussianBlur(v, (0, 0), 9); sb = cv2.GaussianBlur(s, (0, 0), 9)
    vs = v * 0.4 + vb * 0.6; ss = s * 0.4 + sb * 0.6
    k = m * (1 - e)
    v = v * (1 - k) + vs * k; s = s * (1 - k) + ss * k
    return cv2.cvtColor(cv2.merge([h, s, v]).clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)

# ------------------------------------------------------------------ roda
def wheel_face(kind, R=600):
    """Muka rim (RGBA, bulatan) dilihat dari depan. kind: steel | alloy_black | alloy_silver"""
    S = R * 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = R
    def circ(r, fill, outline=None, w=0): d.ellipse((c - r, c - r, c + r, c + r), fill=fill, outline=outline, width=w)
    if kind == 'steel':
        circ(R, (22, 23, 25, 255))                       # bibir dalam gelap
        circ(R * 0.96, (52, 54, 58, 255))
        circ(R * 0.90, (38, 40, 44, 255))
        # cakera bertingkat
        for i in range(40):
            r = R * (0.86 - i * 0.006); v = int(48 + 26 * math.sin(i / 40 * math.pi))
            circ(r, (v, v + 2, v + 6, 255))
        # lubang angin bujur x8
        for k in range(8):
            a = k / 8 * 2 * math.pi + math.pi / 8
            x, y = c + math.cos(a) * R * 0.58, c + math.sin(a) * R * 0.58
            lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.ellipse((x - R * 0.13, y - R * 0.085, x + R * 0.13, y + R * 0.085), fill=(8, 8, 9, 255))
            lay = lay.rotate(-math.degrees(a), center=(x, y), resample=Image.BICUBIC)
            im.alpha_composite(lay); d = ImageDraw.Draw(im)
        circ(R * 0.30, (70, 72, 77, 255)); circ(R * 0.27, (44, 46, 50, 255))
        for k in range(5):                                # nat
            a = k / 5 * 2 * math.pi - math.pi / 2
            x, y = c + math.cos(a) * R * 0.19, c + math.sin(a) * R * 0.19
            d.ellipse((x - R * 0.045, y - R * 0.045, x + R * 0.045, y + R * 0.045), fill=(150, 152, 156, 255))
        circ(R * 0.09, (25, 25, 27, 255))
    else:
        base = (30, 31, 34) if kind == 'alloy_black' else (176, 180, 186)
        lip = (60, 62, 66) if kind == 'alloy_black' else (215, 218, 222)
        circ(R, lip + (255,)); circ(R * 0.95, (14, 14, 16, 255))
        for k in range(10):                               # 10 jejari
            a = k / 10 * 2 * math.pi
            pts = []
            for rr, da in ((0.24, -0.16), (0.93, -0.07), (0.93, 0.07), (0.24, 0.16)):
                pts.append((c + math.cos(a + da) * R * rr, c + math.sin(a + da) * R * rr))
            d.polygon(pts, fill=base + (255,))
            sh = tuple(min(255, v + 30) for v in base)
            d.line([pts[0], pts[1]], fill=sh + (255,), width=int(R * 0.02))
        circ(R * 0.27, base + (255,)); circ(R * 0.12, (20, 20, 22, 255))
        for k in range(5):
            a = k / 5 * 2 * math.pi - math.pi / 2
            x, y = c + math.cos(a) * R * 0.19, c + math.sin(a) * R * 0.19
            d.ellipse((x - R * 0.035, y - R * 0.035, x + R * 0.035, y + R * 0.035), fill=(120, 122, 126, 255))
    # bayang: gelap di bawah-kanan & bahagian atas (lengkung tayar), kilauan di kiri atas
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); nx, ny = (xx - c) / R, (yy - c) / R
    arr = np.array(im).astype(np.float32)
    shade = 1 - 0.35 * np.clip((nx * 0.5 + ny * 0.8), 0, 1) - 0.30 * np.clip(-ny - 0.45, 0, 1) / 0.55
    spec = np.exp(-((np.hypot(nx, ny) - 0.9) ** 2) / 0.002) * np.clip(-nx * 0.7 - ny * 0.7, 0, 1) * 90
    arr[..., :3] = np.clip(arr[..., :3] * shade[..., None] + spec[..., None], 0, 255)
    return arr.astype(np.uint8)

def place_wheel(car, cx, cy, rx, ry, ang, kind, scale):
    """Tutup rim asal dengan tayar, kemudian letak muka rim baharu (afin ke elips)."""
    H, W = car.shape[:2]
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (int(cx), int(cy)), (int(rx * 1.07), int(ry * 1.04)), ang, 0, 360, 255, -1)
    tyre = np.full_like(car[..., :3], 24)
    g = np.linspace(0, 1, H)[:, None].repeat(W, 1); tyre = (tyre + (g * 10)[..., None]).astype(np.uint8)
    car[..., :3] = np.where(m[..., None] > 0, tyre, car[..., :3])
    face = wheel_face(kind)
    R = face.shape[0] / 2
    a = math.radians(ang)
    sx, sy = rx * scale / R, ry * scale / R
    M = np.array([[sx * math.cos(a), -sy * math.sin(a), 0], [sx * math.sin(a), sy * math.cos(a), 0]], np.float32)
    M[:, 2] = [cx - (M[0, 0] * R + M[0, 1] * R), cy - (M[1, 0] * R + M[1, 1] * R)]
    w = cv2.warpAffine(face, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    al = w[..., 3:4].astype(np.float32) / 255
    rgb = cv2.cvtColor(w[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32)
    car[..., :3] = (car[..., :3] * (1 - al) + rgb * al).astype(np.uint8)
    # bayang dalam lengkung tayar
    return car

def recolor(bgr, mask, target):
    """Tukar cat merah -> warna lain (kekal bayang & pantulan)."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    red = (((h < 15) | (h > 158)) & (s > 18) & (v > 40)).astype(np.float32)
    red = cv2.GaussianBlur(red, (0, 0), 1.5) * (mask > 0)
    lum = v / 255.0
    if target == 'white':
        new = np.stack([lum, lum, lum], -1) * 255
        new = np.clip(new * 0.62 + 118, 0, 255); new[..., 0] += 3   # putih mutiara, sedikit sejuk
    elif target == 'silver':
        new = np.stack([lum * 0.95 + 0.05, lum * 0.97 + 0.05, lum], -1) * 255
        new = np.clip(new * 0.75 + 70, 0, 255); new[..., 0] += 14; new[..., 1] += 6  # biru kelabu
    out = bgr.astype(np.float32) * (1 - red[..., None]) + new * red[..., None]
    return out.clip(0, 255).astype(np.uint8)

# ------------------------------------------------------------------ kereta 3/4 depan (IMG_3668)
img = frame(3668, 1.0)
alpha = cutout(img)
# tutup lubang (kaca lut sinar)
cs, _ = cv2.findContours((alpha > 40).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
fill = np.zeros_like(alpha); cv2.drawContours(fill, [max(cs, key=cv2.contourArea)], -1, 255, -1)
alpha = np.maximum(alpha, cv2.erode(fill, np.ones((7, 7), np.uint8)))
# buang wing belakang (RC asal tiada wing)
wing = np.zeros_like(alpha)
cv2.fillPoly(wing, [np.array([(1640, 1450), (1980, 1450), (1980, 1778), (1745, 1778), (1700, 1755), (1640, 1725)])], 255)
alpha[wing > 0] = 0
WHEELS = [(1347, 2243, 78, 194, 3.0), (1893, 2077, 41, 118, 6.0)]
for kind, name, paint in (('steel', 'rc', None), ('alloy_black', 'rz', 'white'), ('alloy_silver', 'sz', 'silver')):
    car = img.copy()
    if paint: car = recolor(car, alpha, paint)
    car = smooth_paint(car, alpha)
    car = np.dstack([car, alpha])
    for cx, cy, rx, ry, ang in WHEELS:
        sc = 0.80 if kind == 'steel' else 0.93
        car = place_wheel(car, cx, cy, rx, ry, ang, kind, sc)
    rgb = painterly(car[..., :3], sp=8, sr=24)
    a = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    out = np.dstack([rgb, a])
    x, y, w, h = cv2.boundingRect((alpha > 20).astype(np.uint8))
    out = out[y:y + h, x:x + w]
    cv2.imwrite(f'{OUT}/car_{name}.png', out)
    print(name, out.shape)

# ------------------------------------------------------------------ latar jalan (IMG_3666)
bg = frame(3666, 0.5)
am = cutout(bg)
am = cv2.dilate((am > 30).astype(np.uint8) * 255, np.ones((25, 25), np.uint8))
bgp = painterly(cv2.resize(bg, (1440, 2560), interpolation=cv2.INTER_AREA), sp=10, sr=26, sharpen=0.4)
cv2.imwrite(f'{OUT}/bg_street_raw.jpg', bgp, [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(f'{OUT}/bg_street_mask.png', cv2.resize(am, (1440, 2560)))
print('bg ok')
