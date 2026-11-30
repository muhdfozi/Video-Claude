"""Toyota Alphard Z 2025 (unit 4: black, grade 5A, 6,984 km, Modelista) — POJI PADU, VERSION B: PRESENTER ON CAMERA.
Audio = the presenter's own sound from IMG_2262 (108.5 s, under a flyover) -> DeepFilterNet3 (talk_df.wav) -> studio
chain. Presenter shots are IMG_2262 itself (same clock as the audio), punched in on him (zoom 1.6-1.7 around
x 0.33, y 0.60: he stands at x 0.21-0.40 in front of the car); b-roll cutaways keep his voice underneath.
Feature-list timings come from the audio energy (Whisper ran ~0.4 s late there).
v2 (user review): retakes inside the talk removed (on-the-road 32.8 and salary 63.2 -> second takes),
the second HUD mention ("head-up display", 84.2) dropped, repeated b-roll replaced (b33, b38).
Exact totals (user rule): OTR 296,000 + 4,100 + 840 + 2,800 = RM303,740 (presenter "303,000");
full loan 9 yrs, no DP, 2.3% on 296,000: (296,000 + 61,272) / 108 = RM3,308.07 (presenter "3,300 lebih");
x3 = RM9,924 (presenter gives no figure). Mileage: presenter "6,000 lebih", meter 6,984.
Whisper fixes: "daratkan" = darabkan, "teammate" = Toyota Teammate, "di payok" = di bawah (CTA).
Order (poji padu): hook -> unit -> question -> maths -> answer -> features -> warranty promo -> CTA.
"""
R = "/home/user/drive_dl/p5/Raw Video/"
W = "/home/user/work_p5/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2233, 2234, 2235, 2236, 2237, 2238, 2239, 2242, 2243, 2244, 2245, 2246, 2247, 2248, 2254, 2255]}
SOURCES.update({"t62": R + "IMG_2262.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "talk_df.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
P = (0.33, 0.60)               # presenter framing in IMG_2262


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


def talk(id, a0, a1, why, s=1.6, s2=1.7):
    """Presenter on camera: video = same clip and time as the audio."""
    return seg(id, a0, a1, "t62", a0, K(a0, s, P, s2, max(1.0, a1 - a0)), why)


CARD = "t62"
SEGMENTS = [
    # hook
    talk("hookA", 0.00, 3.20, "'Hi guys ... Toyota Alphard Z fully loaded' — title behind the presenter's head + car roof."),
    seg("hookB", 3.20, 4.95, "b33", 0.0, K(0.0, 1.08, CC, 1.14, 1.8), "'tahun 2025' — front 3/4, title settles and exits."),
    # unit
    talk("grade", 4.95, 7.22, "'Unit ni datang dengan grade 5A dan'."),
    seg("mile1", 7.22, 8.26, "b35", 0.3, K(0.3, 1.04, CC, 1.10, 1.1), "'mileage original' (wheel; b38 is kept for blind spot)."),
    seg("mile2", 8.26, 10.10, "b44", 0.6, K(0.6, 1.06, CC, 1.12, 1.9), "'6,000 lebih sahaja' over the meter (6,984 km)."),
    talk("soalan", 10.90, 13.70, "Question: gaji berapa layak?", 1.7, 1.8),
    talk("jom", 14.10, 16.10, "Jom kita buat kira-kira."),
    # maths
    seg("harga", 16.60, 21.80, CARD, 0.0, K(0.0), "Card: body price RM296,000."),
    talk("kos", 22.00, 32.50, "Ledger box under the presenter.", 1.6, 1.75),
    seg("otr", 35.30, 43.00, CARD, 0.0, K(0.0), "Card: OTR RM303,740 (second take; the cut-off first take at 32.8 is dropped)."),
    seg("loan", 44.90, 54.10, CARD, 0.0, K(0.0), "Card: full loan 9 yrs, 2.3% -> RM3,308."),
    talk("rule", 56.40, 63.45, "Rule: x3, max 1/3 of salary.", 1.65, 1.8),
    seg("gaji", 67.00, 72.40, CARD, 0.0, K(0.0), "Card: salary RM9,924 (second take; the cut-off first take at 63.2 is dropped)."),
    # features
    talk("serba", 73.00, 74.50, "'Unit ni datang dengan serba lengkap'."),
    seg("modelista", 74.50, 76.10, "b36", 0.2, K(0.2, 1.06, CC, 1.12, 1.6), "Body kit Modelista (rear 3/4; b33 is the hook shot)."),
    seg("depan", 76.10, 77.00, "b34", 1.1, K(1.1, 1.08), "Modelista front."),
    seg("tepi", 77.00, 77.70, "b35", 2.5, K(2.5, 1.06), "Modelista side."),
    seg("belakang", 77.70, 79.20, "b37", 0.2, K(0.2, 1.06, CC, 1.12, 1.5), "Modelista rear."),
    seg("sidestep", 79.30, 80.75, "b39", 0.3, K(0.3, 1.04, CC, 1.10, 1.5), "Side step."),
    seg("hud", 80.80, 81.85, "b43", 0.0, K(0.0, 1.04, CC, 1.10, 1.1), "HUD."),
    seg("teammate", 81.90, 83.00, "b42", 0.0, K(0.0, 1.04, CC, 1.10, 1.1), "Toyota Teammate (cabin)."),
    seg("parking", 83.00, 84.15, "b45", 1.8, K(1.8, 1.06, CC, 1.12, 1.2), "Parking assist (screen)."),
    seg("mirror", 85.60, 87.25, "b47", 0.3, K(0.3, 1.06, CC, 1.14, 1.7), "Digital inner mirror."),
    seg("blindspot", 87.30, 88.80, "b38", 1.0, K(1.0, 1.06, (0.55, 0.4), 1.12, 1.5), "Blind spot monitoring (door/mirror)."),
    seg("sunroof", 88.85, 90.15, "b54", 0.5, K(0.5, 1.04, (0.5, 0.35), 1.10, 1.3), "Sunroof."),
    seg("roofmon", 90.20, 91.60, "b55", 0.5, K(0.5, 1.04, CC, 1.10, 1.4), "Roof monitor."),
    talk("lagi", 91.60, 93.20, "'dan macam-macam lagi'."),
    # warranty promo
    talk("promo", 93.40, 96.40, "'Kalau korang berminat unit ni kita nak bagi'."),
    seg("warranty", 96.40, 104.15, CARD, 0.0, K(0.0), "Card: 8-year warranty, unlimited mileage/claim, open workshop."),
    # CTA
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
        dict(win=(16.60, 21.80), kicker="Toyota Alphard Z 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=19.60, to=296000, y=1330, fs=170, lab="Harga jual")],
             footer="Toyota Alphard Z 2025 · grade 5A · 6,984 km · Modelista"),
        dict(win=(35.30, 43.00), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(35.40, "Harga body", "296,000"), (35.60, "Insurans", "4,100"),
                                                     (35.80, "Road tax", "840"), (36.00, "Processing", "2,800")]),
                    dict(kind="counter", at=40.20, to=303740, y=1200, fs=180, lab="On the road",
                         sub="296,000 + 4,100 + 840 + 2,800")]),
        dict(win=(44.90, 54.10), kicker="Full loan · tanpa DP", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=45.72, n=9, y=760, unit="TAHUN"),
                    dict(kind="chip", at=46.26, text="TANPA DOWN PAYMENT", y=1055),
                    dict(kind="counter", at=49.94, to=3308, y=1330, fs=160, lab="Bulanan",
                         sub="(296,000 + 61,272) ÷ 108 bulan"),
                    dict(kind="chip", at=52.54, text="INTEREST 2.30%", y=1560, solid=True)]),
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
        # hook
        dict(at=0.30, until=4.93, kicker="Harga on the road", counter=dict(to=303740, dur=1.2), fs=150, y=1480),
        # unit
        dict(at=6.02, until=7.20, kicker="Grade", big="*5A*", fs=150),
        dict(at=7.22, until=10.08, kicker="Mileage original", odometer=6984, suffix="KM", keep=True),
        dict(at=10.98, until=13.68, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        dict(at=14.24, until=16.08, kicker="Bab 01", big="JOM *KIRA*", thump=True),
        # maths
        dict(at=22.10, until=32.48, box="Kos on the road", box_h=460, y=1300,
             rows=[(22.68, "Insurans · NCD 55%", "RM4,100"), (26.30, "Road tax · 2.5", "RM840"),
                   (30.34, "Processing fee", "RM2,800")]),
        dict(at=56.46, until=59.50, kicker="Ansuran × 3", big="RM3,308 *× 3*", fs=140),
        dict(at=59.54, until=63.43, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        # features
        dict(at=73.00, until=74.48, kicker="Alphard Z 2025", big="SERBA *LENGKAP*"),
        dict(at=74.50, until=76.08, kicker="Body kit", big="*MODELISTA*", fs=140),
        dict(at=76.10, until=76.98, kicker="01 · Modelista", big="DEPAN"),
        dict(at=77.00, until=77.68, kicker="02 · Modelista", big="TEPI"),
        dict(at=77.70, until=79.18, kicker="03 · Modelista", big="BELAKANG"),
        dict(at=79.30, until=80.73, kicker="Datang dengan", big="*SIDE* STEP"),
        dict(at=80.80, until=81.83, kicker="Paparan", big="*HUD*", fs=150),
        dict(at=81.90, until=82.98, kicker="Toyota", big="*TEAMMATE*"),
        dict(at=83.00, until=84.13, kicker="Bantuan", big="PARKING *ASSIST*", fs=120),
        dict(at=85.60, until=87.23, kicker="Cermin", big="DIGITAL *INNER MIRROR*", fs=100),
        dict(at=87.30, until=88.78, kicker="Keselamatan", big="BLIND SPOT *MONITOR*", fs=110),
        dict(at=88.85, until=90.13, kicker="Bumbung", big="*SUNROOF*"),
        dict(at=90.20, until=91.58, kicker="Penumpang belakang", big="ROOF *MONITOR*"),
        dict(at=91.60, until=93.18, kicker="Dan banyak lagi", big="MACAM-MACAM *LAGI*", fs=120),
        dict(at=93.40, until=96.38, kicker="Kalau korang berminat", big="PROMOSI *YEAR END*", fs=120, thump=True),
        # CTA
        dict(at=104.20, until=107.08, kicker="Toyota Alphard Z 2025", big="BERMINAT?",
             chips=[(105.82, "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
