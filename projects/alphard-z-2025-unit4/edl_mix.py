"""Toyota Alphard Z 2025 (unit 4) — POJI PADU, VERSION C: presenter on camera + studio voiceover combined.
One voice track (mix_voice.wav) = talk_df.wav (IMG_2262's own sound, 0-108.55 s) + 1 s silence + vo_df.wav
(voiceover, level-matched x1.13) starting at OV = 109.564 s. T(t) = talk time, V(t) = voiceover time.
Presenter (face, his own voice): hook, unit, question, salary answer, "serba lengkap", extra features + "macam-macam
lagi", warranty promo, CTA. Voiceover (studio, b-roll/cards only, so no out-of-sync lips): the maths and the main
feature list (Modelista, pilot seat, leather, JBL, 360 camera, HUD, Teammate, parking assist, dash cam bonus).
Talk takes already reviewed in v2 of B: on-the-road and salary use the second takes; the second HUD is dropped.
Window ends must sit INSIDE kept speech here: source order != output order at the VO -> presenter
switches, so an end that falls in a trimmed gap would snap to a much later piece.
Exact totals (user rule): OTR RM303,740; full loan 9 yrs, no DP, 2.3% on 296,000 -> RM3,308.07/month; x3 = RM9,924.
"""
R = "/home/user/drive_dl/p5/Raw Video/"
W = "/home/user/work_p5/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2233, 2234, 2235, 2236, 2237, 2238, 2239, 2242, 2243, 2244, 2245, 2246, 2247, 2248, 2254, 2255]}
SOURCES.update({"t62": R + "IMG_2262.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "mix_voice.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
P = (0.33, 0.60)               # presenter framing in IMG_2262
GRILLE = (0.68, 0.62)          # IMG_2262 crop showing only the car (presenter out of frame)
LAMP = (0.80, 0.56)            # IMG_2262 close crop on the right headlight
OV = 109.564


def T(t): return t
def V(t): return OV + t


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


def talk(id, a0, a1, why, s=1.6, s2=1.7):
    """Presenter on camera: video = same clip and time as his audio."""
    return seg(id, a0, a1, "t62", a0, K(a0, s, P, s2, max(1.0, a1 - a0)), why)


def vo(id, a0, a1, src, v, keys, why, **kw):
    return seg(id, V(a0), V(a1), src, v, keys, why, **kw)


CARD = "t62"
SEGMENTS = [
    # ---- presenter: hook, unit, question
    talk("hookA", 0.00, 3.20, "'Hi guys ... Toyota Alphard Z fully loaded' — title behind the presenter's head."),
    seg("hookB", 3.20, 4.95, "b33", 0.0, K(0.0, 1.08, CC, 1.14, 1.8), "'tahun 2025' — front 3/4, title exits."),
    talk("grade", 4.95, 7.22, "'Unit ni datang dengan grade 5A dan'."),
    seg("mile1", 7.22, 8.26, "b35", 0.3, K(0.3, 1.04, CC, 1.10, 1.1), "'mileage original' (wheel)."),
    seg("mile2", 8.26, 10.10, "b44", 0.6, K(0.6, 1.06, CC, 1.12, 1.9), "'6,000 lebih sahaja' (meter 6,984 km)."),
    talk("soalan", 10.90, 13.70, "Question: gaji berapa layak?", 1.7, 1.8),
    talk("jom", 14.10, 16.10, "Jom kita buat kira-kira."),
    # ---- voiceover: the maths
    vo("harga", 17.28, 21.88, CARD, 0.0, K(0.0), "VO card: body price RM296,000."),
    vo("kos", 22.66, 32.98, "t62", 10.0, K(10.0, 2.4, GRILLE, 2.55, 10.0), "VO ledger over the grille crop."),
    vo("otr", 37.90, 42.40, CARD, 0.0, K(0.0), "VO card: OTR RM303,740 (second take; 'tiga ratus... tiga ratus' stumble at 33.0 dropped)."),
    vo("loan", 44.56, 53.64, CARD, 0.0, K(0.0), "VO card: full loan 9 yrs, 2.3% -> RM3,308."),
    vo("rule", 53.64, 59.68, CARD, 0.0, K(0.0), "VO card: x3, max 1/3 of salary."),
    # ---- presenter: the answer
    seg("gaji", 67.00, 72.40, CARD, 0.0, K(0.0), "Presenter (second take): 'inilah gaji yang selayaknya' -> card RM9,924."),
    talk("serba", 73.00, 74.50, "'Unit ni datang dengan serba lengkap'."),
    # ---- voiceover: main feature list
    vo("modelista", 67.58, 69.46, "b36", 0.2, K(0.2, 1.06, CC, 1.12, 1.9), "VO body kit Modelista (rear 3/4)."),
    vo("depan", 69.68, 70.50, "b34", 1.2, K(1.2, 1.08), "Modelista front."),
    vo("tepi", 70.50, 71.10, "b35", 2.6, K(2.6, 1.06), "Modelista side."),
    vo("belakang", 71.10, 72.10, "b37", 0.2, K(0.2, 1.06), "Modelista rear."),
    vo("pilot", 72.26, 74.30, "b54", 0.0, K(0.0, 1.04, CC, 1.10, 2.0), "Pilot seats."),
    vo("leather", 74.48, 76.22, "b54", 2.0, K(2.0, 1.10, CC, 1.18, 1.7), "Full leather, black (continues the pilot-seat shot)."),
    vo("jbl", 76.48, 79.06, "b46", 0.0, K(0.0, 1.06, CC, 1.14, 2.5), "JBL sound system."),
    vo("cam360", 79.06, 80.80, "b45", 0.0, K(0.0, 1.06, (0.5, 0.4), 1.12, 1.7), "360 camera on the screen."),
    vo("hud", 80.80, 83.22, "b43", 0.0, K(0.0, 1.04, CC, 1.10, 2.4), "Head-up display."),
    vo("teammate", 83.32, 84.50, "b42", 0.0, K(0.0, 1.04, CC, 1.10, 1.2), "Toyota Teammate (cabin)."),
    vo("parking", 84.50, 85.64, "b45", 2.0, K(2.0, 1.06, CC, 1.12, 1.2), "Parking assist (screen)."),
    vo("owner", 86.14, 89.00, "t62", 40.0, K(40.0, 3.2, LAMP, 3.3, 2.9), "'Tambahan lagi, owner dari' (headlight close-up)."),
    vo("japan", 90.80, 92.60, "t62", 42.8, K(42.8, 3.3, LAMP, 3.4, 1.8), "'Japan bagi sekali' (headlight, continues)."),
    vo("dashcam", 92.60, 94.90, "b48", 0.0, K(0.0, 1.04, CC, 1.12, 2.3), "'dengan dash cam'."),
    # ---- presenter: extra features not in the voiceover, then promo + CTA
    seg("sidestep", 79.30, 80.75, "b39", 0.3, K(0.3, 1.04, CC, 1.10, 1.5), "Presenter: 'Datang dengan sidestep'."),
    seg("mirror", 85.60, 87.25, "b47", 0.3, K(0.3, 1.06, CC, 1.14, 1.7), "Digital inner mirror."),
    seg("blindspot", 87.30, 88.80, "b38", 1.0, K(1.0, 1.06, (0.55, 0.4), 1.12, 1.5), "Blind spot monitoring."),
    seg("sunroof", 88.85, 90.15, "b55", 0.0, K(0.0, 1.30, (0.5, 0.25), 1.36, 1.3), "Sunroof (roof)."),
    seg("roofmon", 90.20, 91.60, "b55", 1.5, K(1.5, 1.04, CC, 1.10, 1.4), "Roof monitor."),
    talk("lagi", 91.60, 93.20, "'dan macam-macam lagi'."),
    talk("promo", 93.40, 96.40, "'Kalau korang berminat unit ni kita nak bagi'."),
    seg("warranty", 96.40, 104.15, CARD, 0.0, K(0.0), "Card: 8-year warranty, unlimited mileage/claim, open workshop."),
    talk("cta", 104.20, 107.10, "CTA on camera.", 1.6, 1.5),
]

FRONT, SEATS = W + "still_front.png", W + "still_seats.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(0.00, 3.20), font=F1, top="TOYOTA", main="ALPHARD *Z*", bottom=720, width=1000, top_scale=0.40, dim=0.40, enter="slam", exit=False),
    dict(win=(3.20, 4.95), font=F1, top="TOYOTA", main="ALPHARD *Z*", bottom=640, width=1000, top_scale=0.40, dim=0.40, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(V(17.28), V(21.88)), kicker="Toyota Alphard Z 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=V(19.56), to=296000, y=1330, fs=170, lab="Harga jual")],
             footer="Toyota Alphard Z 2025 · grade 5A · 6,984 km · Modelista"),
        dict(win=(V(37.90), V(42.20)), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(V(38.00), "Harga body", "296,000"), (V(38.20), "Insurans", "4,100"),
                                                     (V(38.40), "Road tax", "840"), (V(38.60), "Processing", "2,800")]),
                    dict(kind="counter", at=V(39.52), to=303740, y=1200, fs=180, lab="On the road",
                         sub="296,000 + 4,100 + 840 + 2,800")]),
        dict(win=(V(44.56), V(53.64)), kicker="Full loan · tanpa DP", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=V(45.30), n=9, y=760, unit="TAHUN"),
                    dict(kind="chip", at=V(46.08), text="TANPA DOWN PAYMENT", y=1055),
                    dict(kind="counter", at=V(49.08), to=3308, y=1330, fs=160, lab="Bulanan",
                         sub="(296,000 + 61,272) ÷ 108 bulan"),
                    dict(kind="chip", at=V(51.14), text="INTEREST 2.30%", y=1560, solid=True)]),
        dict(win=(V(53.64), V(59.20)), kicker="Rule paling simple", heading="BULANAN *× 3*", head_fs=120, ghost="RULE",
             items=[dict(kind="text", at=V(53.64), text="RM3,308 × 3", y=760, fs=120, bold=True, accent=True),
                    dict(kind="chip", at=V(56.12), text="MAKS 1/3 DARIPADA GAJI", y=1000, solid=True)]),
        dict(win=(67.00, 72.40), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=67.05, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="counter", at=67.96, to=9924, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM3,308.07 × 3 = RM9,924"),
                    dict(kind="chip", at=70.20, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
        dict(win=(96.40, 104.15), kicker="Promosi year end sale", heading="WARRANTY *8 TAHUN*", head_fs=110, ghost="BONUS",
             photo=SEATS, box=(90, 440, 900, 520),
             items=[dict(kind="checklist", y=1020, x=150,
                         items=[(96.84, "Warranty 8 tahun"), (98.48, "Unlimited mileage"), (99.84, "Unlimited claim"),
                                (101.12, "Open workshop")]),
                    dict(kind="chip", at=102.24, text="PROMOSI YEAR END SALE", y=1600, solid=True)]),
    ],
    lowers=[
        # presenter: hook, unit, question
        dict(at=0.30, until=4.93, kicker="Harga on the road", counter=dict(to=303740, dur=1.2), fs=150, y=1480),
        dict(at=6.02, until=7.20, kicker="Grade", big="*5A*", fs=150),
        dict(at=7.22, until=10.08, kicker="Mileage original", odometer=6984, suffix="KM", keep=True),
        dict(at=10.98, until=13.68, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        dict(at=14.24, until=16.08, kicker="Bab 01", big="JOM *KIRA*", thump=True),
        # voiceover: maths
        dict(at=V(22.66), until=V(32.96), box="Kos on the road", box_h=460, y=1300,
             rows=[(V(23.22), "Insurans · NCD 55%", "RM4,100"), (V(26.46), "Road tax · 2.5", "RM840"),
                   (V(31.00), "Processing fee", "RM2,800")]),
        # presenter
        dict(at=73.00, until=74.48, kicker="Alphard Z 2025", big="SERBA *LENGKAP*"),
        # voiceover: features
        dict(at=V(67.58), until=V(69.44), kicker="Body kit", big="*MODELISTA*", fs=140),
        dict(at=V(69.68), until=V(70.48), kicker="01 · Modelista", big="DEPAN"),
        dict(at=V(70.50), until=V(71.08), kicker="02 · Modelista", big="TEPI"),
        dict(at=V(71.10), until=V(72.08), kicker="03 · Modelista", big="BELAKANG"),
        dict(at=V(72.26), until=V(74.28), kicker="Dalaman", big="PILOT *SEAT*"),
        dict(at=V(74.48), until=V(76.20), kicker="Full leather", big="WARNA *HITAM*"),
        dict(at=V(76.48), until=V(79.04), kicker="Sound system", big="*JBL*", fs=160),
        dict(at=V(79.44), until=V(80.78), kicker="Kamera", big="*360°* CAMERA", fs=130),
        dict(at=V(80.80), until=V(83.20), kicker="Tambahan lagi", big="HEAD-UP *DISPLAY*", fs=120),
        dict(at=V(83.32), until=V(84.48), kicker="Toyota", big="*TEAMMATE*"),
        dict(at=V(84.50), until=V(85.62), kicker="Bantuan", big="PARKING *ASSIST*", fs=120),
        dict(at=V(86.14), until=V(94.20), kicker="Bonus owner Jepun", big="DASH *CAM*", keep=True),
        # presenter: extra features, promo, CTA
        dict(at=79.30, until=80.73, kicker="Datang dengan", big="*SIDE* STEP"),
        dict(at=85.60, until=87.23, kicker="Cermin", big="DIGITAL *INNER MIRROR*", fs=100),
        dict(at=87.30, until=88.78, kicker="Keselamatan", big="BLIND SPOT *MONITOR*", fs=110),
        dict(at=88.85, until=90.13, kicker="Bumbung", big="*SUNROOF*"),
        dict(at=90.20, until=91.58, kicker="Penumpang belakang", big="ROOF *MONITOR*"),
        dict(at=91.60, until=93.18, kicker="Dan banyak lagi", big="MACAM-MACAM *LAGI*", fs=120),
        dict(at=93.40, until=96.38, kicker="Kalau korang berminat", big="PROMOSI *YEAR END*", fs=120, thump=True),
        dict(at=104.20, until=107.08, kicker="Toyota Alphard Z 2025", big="BERMINAT?",
             chips=[(105.82, "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
