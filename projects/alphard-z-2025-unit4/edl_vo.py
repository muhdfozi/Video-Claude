"""Toyota Alphard Z 2025 (unit 4: black, grade 5A, 6,984 km, Modelista) — POJI PADU, VERSION A: studio VOICEOVER.
Audio = separate VOICEOVER (Drive "Voiceover/Prife International.m4a", 116.9 s) -> DeepFilterNet3 (vo_df.wav).
Video (Drive "Raw Video", 4K HLG): 2233 front 3/4, 2234 front, 2235 wheel, 2236 rear 3/4, 2237 rear, 2238 front
wheel/door, 2239 side step, 2242 cabin/steering, 2243 HUD, 2244 meter (6,984 km), 2245 screen (360 camera) + shifter,
2246 JBL speaker, 2247 digital inner mirror, 2248 dash cam, 2254 pilot seats + sunroof, 2255 roof monitor,
2262 presenter talking in front of the car (108 s) — used here ONLY as a tight crop of the car's grille/headlight
(cx 0.68, zoom 2.4), so the presenter (x 0.21-0.40) never shows with out-of-sync lips.
Exact totals (user rule): OTR 296,000 + 4,100 + 840 + 2,800 = RM303,740 (VO "300,000 lebih");
full loan 9 yrs, no DP, 2.3% on 296,000: (296,000 + 61,272) / 108 = RM3,308.07 (VO "3,300 lebih");
x3 = RM9,924 (VO gives no figure). Mileage: VO "6,000 lebih", meter 6,984.
Retakes: "Unit ni datang dengan serba lengkap" (62.14) -> second take 65.30; "Jadi kalau korang berminat" (96.06)
-> second take 100.36. Dropped: "Guys, hari ni kita ada sebuah unit", "Assalamualaikum".
Whisper fixes: "kaya" (gaji berapa kaya) dropped by the cut? no — kept as spoken; "double letak don payment" =
tanpa letak down payment; "daratkan" = darabkan; "teammate" = Toyota Teammate.
Order (poji padu): hook -> unit -> question -> maths -> answer -> features -> warranty promo -> CTA.
"""
R = "/home/user/drive_dl/p5/Raw Video/"
W = "/home/user/work_p5/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2233, 2234, 2235, 2236, 2237, 2238, 2239, 2242, 2243, 2244, 2245, 2246, 2247, 2248, 2254, 2255]}
SOURCES.update({"t62": R + "IMG_2262.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo_df.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
GRILLE = (0.68, 0.62)          # crop of IMG_2262 that shows only the car (presenter stays out of frame)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


CARD = "t62"
SEGMENTS = [
    # hook
    seg("hookA", 1.40, 2.84, "b33", 0.0, K(0.0, 1.08, CC, 1.14, 1.5), "'Toyota Alphard Z' — front 3/4, title behind the car."),
    seg("hookB", 3.04, 4.88, "b34", 0.2, K(0.2, 1.06, CC, 1.12, 1.9), "'fully loaded tahun 2025' — front, title settles and exits."),
    # unit
    seg("grade", 5.04, 7.02, "b35", 0.3, K(0.3, 1.04, CC, 1.10, 2.0), "'Unit ni datang dengan grade 5A dan' (wheel)."),
    seg("mile1", 7.02, 8.30, "b38", 0.3, K(0.3, 1.04, CC, 1.10, 1.3), "'mileage original' (front wheel/door)."),
    seg("mile2", 8.30, 10.28, "b44", 0.6, K(0.6, 1.06, CC, 1.12, 2.0), "'hanya 6,000 lebih sahaja' over the meter (6,984 km)."),
    seg("soalan", 10.62, 13.64, "b36", 0.0, K(0.0, 1.04, CC, 1.12, 3.0), "Question: gaji berapa layak? (rear 3/4)."),
    seg("jom", 14.06, 15.44, "b37", 0.0, K(0.0, 1.04, CC, 1.10, 1.4), "Jom kira-kira (rear)."),
    # maths
    seg("harga", 17.28, 21.88, CARD, 0.0, K(0.0), "Card: body price RM296,000."),
    seg("kos", 22.66, 32.98, "t62", 10.0, K(10.0, 2.4, GRILLE, 2.55, 10.0), "Ledger box over the grille crop."),
    seg("otr", 37.90, 42.40, CARD, 0.0, K(0.0), "Card: OTR RM303,740 (second take; stumble at 33.0 dropped)."),
    seg("loan", 44.56, 53.64, CARD, 0.0, K(0.0), "Card: full loan 9 yrs, 2.3% -> RM3,308."),
    seg("kali", 53.64, 55.96, "b37", 1.6, K(1.6, 1.06, CC, 1.12, 2.3), "'darabkan sahaja dengan 3' (rear)."),
    seg("gaji", 56.12, 59.68, CARD, 0.0, K(0.0), "Card: 1/3 rule -> RM9,924."),
    # features (second take)
    seg("serba", 65.30, 67.36, "t62", 30.0, K(30.0, 2.4, GRILLE, 2.55, 2.1), "'Unit ni datang dengan serba lengkap' (grille)."),
    seg("modelista", 67.58, 69.46, "b33", 0.4, K(0.4, 1.06, CC, 1.12, 1.9), "'luaran ... bodykit Modelista' (front 3/4)."),
    seg("depan", 69.68, 70.50, "b34", 1.2, K(1.2, 1.08), "Modelista front."),
    seg("tepi", 70.50, 71.10, "b35", 2.6, K(2.6, 1.06), "Modelista side."),
    seg("belakang", 71.10, 72.10, "b37", 0.2, K(0.2, 1.06), "Modelista rear."),
    seg("pilot", 72.26, 74.30, "b54", 0.0, K(0.0, 1.04, CC, 1.10, 2.0), "Pilot seats."),
    seg("leather", 74.48, 76.22, "b54", 1.4, K(1.4, 1.08, CC, 1.14, 1.7), "Full leather, black."),
    seg("jbl", 76.48, 79.06, "b46", 0.0, K(0.0, 1.06, CC, 1.14, 2.5), "JBL sound system."),
    seg("cam360", 79.06, 80.80, "b45", 0.0, K(0.0, 1.06, (0.5, 0.4), 1.12, 1.7), "360 camera on the screen."),
    seg("hud", 80.80, 83.22, "b43", 0.0, K(0.0, 1.04, CC, 1.10, 2.4), "Head-up display."),
    seg("teammate", 83.32, 84.50, "b42", 0.0, K(0.0, 1.04, CC, 1.10, 1.2), "Toyota Teammate (cabin)."),
    seg("parking", 84.50, 85.64, "b45", 2.0, K(2.0, 1.06, CC, 1.12, 1.2), "Parking assist (screen)."),
    seg("owner", 86.14, 89.00, "b47", 0.0, K(0.0, 1.04, CC, 1.10, 2.4), "'Tambahan lagi, owner dari' (inner mirror)."),
    seg("japan", 90.80, 92.60, "t62", 60.0, K(60.0, 2.4, GRILLE, 2.5, 1.8), "'Japan bagi sekali' (grille)."),
    seg("dashcam", 92.60, 94.90, "b48", 0.0, K(0.0, 1.04, CC, 1.12, 2.3), "'dengan dash cam'."),
    # warranty promo (second take)
    seg("warranty", 100.36, 112.88, CARD, 0.0, K(0.0), "Card: 8-year warranty, unlimited claim/mileage, open workshop."),
    # CTA
    seg("cta", 113.10, 114.76, "b34", 0.6, K(0.6, 1.04, CC, 1.10, 1.7), "CTA, ends on the front (loops to the hook)."),
]

FRONT, SEATS = W + "still_front.png", W + "still_seats.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.40, 2.84), font=F1, top="TOYOTA", main="ALPHARD *Z*", bottom=640, width=1000, top_scale=0.40, dim=0.40, enter="slam", exit=False),
    dict(win=(3.04, 4.88), font=F1, top="TOYOTA", main="ALPHARD *Z*", bottom=615, width=1000, top_scale=0.40, dim=0.40, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(17.28, 21.88), kicker="Toyota Alphard Z 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=19.56, to=296000, y=1330, fs=170, lab="Harga jual")],
             footer="Toyota Alphard Z 2025 · grade 5A · 6,984 km · Modelista"),
        dict(win=(37.90, 42.20), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(38.00, "Harga body", "296,000"), (38.20, "Insurans", "4,100"),
                                                     (38.40, "Road tax", "840"), (38.60, "Processing", "2,800")]),
                    dict(kind="counter", at=39.52, to=303740, y=1200, fs=180, lab="On the road",
                         sub="296,000 + 4,100 + 840 + 2,800")]),
        dict(win=(44.56, 53.64), kicker="Full loan · tanpa DP", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=45.30, n=9, y=760, unit="TAHUN"),
                    dict(kind="chip", at=46.08, text="TANPA DOWN PAYMENT", y=1055),
                    dict(kind="counter", at=49.08, to=3308, y=1330, fs=160, lab="Bulanan",
                         sub="(296,000 + 61,272) ÷ 108 bulan"),
                    dict(kind="chip", at=51.14, text="INTEREST 2.30%", y=1560, solid=True)]),
        dict(win=(56.12, 59.68), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=56.14, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="counter", at=57.24, to=9924, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM3,308.07 × 3 = RM9,924"),
                    dict(kind="chip", at=58.60, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
        dict(win=(100.36, 112.88), kicker="Promosi year end sale", heading="WARRANTY *8 TAHUN*", head_fs=110, ghost="BONUS",
             photo=SEATS, box=(90, 440, 900, 520),
             items=[dict(kind="checklist", y=1020, x=150,
                         items=[(105.34, "Warranty 8 tahun"), (107.46, "Unlimited claim"), (108.38, "Unlimited mileage"),
                                (109.44, "Open workshop")]),
                    dict(kind="chip", at=111.52, text="PROMOSI YEAR END SALE", y=1600, solid=True)]),
    ],
    lowers=[
        # hook
        dict(at=1.46, until=4.86, kicker="Harga on the road", counter=dict(to=303740, dur=1.2), fs=150, y=1480),
        # unit
        dict(at=5.96, until=7.00, kicker="Grade", big="*5A*", fs=150),
        dict(at=7.02, until=10.26, kicker="Mileage original", odometer=6984, suffix="KM", keep=True),
        dict(at=10.62, until=13.62, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        dict(at=14.06, until=15.42, kicker="Bab 01", big="JOM *KIRA*", thump=True),
        # maths
        dict(at=22.66, until=32.96, box="Kos on the road", box_h=460, y=1300,
             rows=[(23.22, "Insurans · NCD 55%", "RM4,100"), (26.46, "Road tax · 2.5", "RM840"),
                   (31.00, "Processing fee", "RM2,800")]),
        dict(at=53.64, until=55.94, kicker="Ansuran × 3", big="RM3,308 *× 3*", fs=140),
        # features
        dict(at=65.30, until=67.34, kicker="Alphard Z 2025", big="SERBA *LENGKAP*"),
        dict(at=67.58, until=69.44, kicker="Body kit", big="*MODELISTA*", fs=140),
        dict(at=69.68, until=70.48, kicker="01 · Modelista", big="DEPAN"),
        dict(at=70.50, until=71.08, kicker="02 · Modelista", big="TEPI"),
        dict(at=71.10, until=72.08, kicker="03 · Modelista", big="BELAKANG"),
        dict(at=72.26, until=74.28, kicker="Dalaman", big="PILOT *SEAT*"),
        dict(at=74.48, until=76.20, kicker="Full leather", big="WARNA *HITAM*"),
        dict(at=76.48, until=79.04, kicker="Sound system", big="*JBL*", fs=160),
        dict(at=79.44, until=80.78, kicker="Kamera", big="*360°* CAMERA", fs=130),
        dict(at=80.80, until=83.20, kicker="Tambahan lagi", big="HEAD-UP *DISPLAY*", fs=120),
        dict(at=83.32, until=84.48, kicker="Toyota", big="*TEAMMATE*"),
        dict(at=84.50, until=85.62, kicker="Bantuan", big="PARKING *ASSIST*", fs=120),
        dict(at=86.14, until=94.88, kicker="Bonus owner Jepun", big="DASH *CAM*", keep=True),
        # CTA
        dict(at=113.10, until=114.74, kicker="Toyota Alphard Z 2025", big="BERMINAT?",
             chips=[(113.54, "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
