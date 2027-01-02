"""Footage 3692 (dash sebenar): tutup skrin radio 2DIN dengan panel plastik kosong (rupa kereta spek RC asas).
Homografi SIFT bingkai-ke-bingkai (ciri pada dash sahaja) -> panel ikut gerak kamera tangan.
  python3 blankradio.py  -> build/foot1080/3692blank/NNNN.jpg"""
import os, numpy as np, cv2
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build')
SRC = os.path.join(B, 'foot1080', '3692'); DST = os.path.join(B, 'foot1080', '3692blank'); os.makedirs(DST, exist_ok=True)
# sudut unit radio pada bingkai 1 (px 1080x1920): kiri-atas, kanan-atas, kanan-bawah, kiri-bawah
Q = np.float32([[262, 668], [806, 676], [800, 1004], [268, 996]])


TONE = np.array([0.3, 0.32, 0.35])


def panel(w, h, seed=1):
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    base = TONE.mean() * (0.88 + 0.22 * (1 - y / h) ** 1.5 + 0.03 * np.sin(x / w * 3.1))          # pantulan langit lembut di atas
    grain = cv2.GaussianBlur(rnd.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0) * 0.01
    v = base / TONE.mean() + grain * 3
    img = np.dstack([v * TONE[0], v * TONE[1], v * TONE[2]])
    # lekuk (bevel) tepi + garisan pemisah laci kecil
    e = 10
    img[:e] *= 0.35; img[-e:] *= 0.8; img[:, :e] *= 0.4; img[:, -e:] *= 0.45; img[:3] *= 0.3; img[-3:] *= 0.3; img[:, :3] *= 0.3; img[:, -3:] *= 0.3
    img[e:e + 3] *= 1.35                       # sorotan tepi atas
    cy = int(h * 0.58); img[cy:cy + 3, int(w * 0.08):int(w * 0.92)] *= 0.35; img[cy + 3:cy + 5, int(w * 0.08):int(w * 0.92)] *= 1.3
    hx = int(w * 0.5); img[cy + 20:cy + 34, hx - 50:hx + 50] *= 0.4      # pemegang laci
    # habuk halus
    d = (rnd.random((h, w)) > 0.9985).astype(np.float32); d = cv2.GaussianBlur(d, (0, 0), 0.8) * 1.6
    img += d[..., None] * 0.25
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1]


def main():
    fs = sorted(f for f in os.listdir(SRC) if f.endswith('.jpg'))
    sift = cv2.SIFT_create(3000)
    f0 = cv2.imread(os.path.join(SRC, fs[0])); g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)
    mask = np.zeros_like(g0); mask[560:1500, :] = 255; mask[640:1030, 240:830] = 0        # dash sahaja, bukan skrin/pokok
    k0, d0 = sift.detectAndCompute(g0, mask)
    global TONE
    TONE = f0[1030:1080, 300:760].reshape(-1, 3).mean(0)[::-1] / 255 * 0.78      # padan warna plastik dash (RGB)
    W, H = 560, 340; P = panel(W, H)
    src_q = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    bm = cv2.BFMatcher()
    Hprev = np.eye(3)
    for i, f in enumerate(fs):
        fr = cv2.imread(os.path.join(SRC, f)); g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        if i == 0: Hk = np.eye(3)
        else:
            k1, d1 = sift.detectAndCompute(g, mask)
            m = [a for a, b in bm.knnMatch(d0, d1, k=2) if a.distance < 0.7 * b.distance]
            p0 = np.float32([k0[a.queryIdx].pt for a in m]); p1 = np.float32([k1[a.trainIdx].pt for a in m])
            Hk, inl = cv2.findHomography(p0, p1, cv2.RANSAC, 3.0)
            if Hk is None: Hk = Hprev
        Hprev = Hk
        q = cv2.perspectiveTransform(Q[None], Hk)[0]
        M = cv2.getPerspectiveTransform(src_q, q)
        warped = cv2.warpPerspective(P, M, (fr.shape[1], fr.shape[0]), flags=cv2.INTER_LINEAR)
        a = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (fr.shape[1], fr.shape[0]))
        a = cv2.GaussianBlur(a, (0, 0), 1.2).astype(np.float32)[..., None] / 255
        # padan kecerahan/kabur footage
        warped = cv2.GaussianBlur(warped, (0, 0), 0.7)
        out = (fr * (1 - a) + warped * a).astype(np.uint8)
        cv2.imwrite(os.path.join(DST, f), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('OK', len(fs))


if __name__ == '__main__':
    main()
