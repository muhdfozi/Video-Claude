"""Audi RS6 Avant C8 2021 (Nardo Grey, UK spec, unregistered, meter 17,815 km) — POJI PADU (showroom theme) + studio
voice. VOICEOVER (Drive "Voiceover/99 Speedmart 47.m4a", 411.5 s, many retakes) -> DeepFilterNet3 (vo_df.wav).
Engine start-up from IMG_2475 (3.30-6.60 s, its own audio) spliced in at 149.00 s, right after the engine/performance
take (vo_final.wav). A(t) maps a voiceover time to the spliced track.
Takes used: intro + maths 1.82-81.98 (single take), engine = last take 135.34-148.02, exterior = 167.48-182.80,
interior = complete take 350.28-372.44 ("... boleh guna hari-hari beli barang"), CTA 404.28-409.92.
Dropped: "Guys, hari ni kita ada sebuah unit" (hook starts on the car), every retake.
User's quotation (verified, road tax corrected to 3,996 cc): OTR 588,000 + 7,600 + 6,612 + 2,800 = RM605,012;
DP 20% = RM117,600; loan = 605,012 - 117,600 = RM487,412 (charges inside the loan) @ 2.3% flat:
9 yrs RM5,447.28, 7 yrs RM6,736.73, 5 yrs RM9,057.74; salary (9 yrs) 5,447.28 x 3 = RM16,342.
Order (poji padu): hook -> unit -> question -> maths -> answer -> engine + start-up -> exterior -> interior -> CTA.
"""
R = "/home/user/drive_dl/rs6/raw/"
W = "/home/user/work_rs6/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2475, 2476, 2477, 2478, 2479, 2480, 2481, 2482, 2483, 2484, 2485, 2486, 2487, 2488, 2489, 2490, 2491, 2493,
            2494, 2495, 2496, 2497, 2498, 2499, 2500, 2501, 2502, 2503, 2504, 2505, 2509, 2511, 2512, 2514, 2515, 2516,
            2520, 2521, 2522, 2523, 2524, 2525, 2526]}
SOURCES.update({f"b{n % 100:02d}": "/home/user/drive_dl/rs6/up/" + f"IMG_{n}.MOV" for n in [2477, 2478, 2479]})   # 1080p clips upscaled to the 4K grid
SOURCES.update({"p07": R + "IMG_2507.MOV", "p10": R + "IMG_2510.MOV", "p18": R + "IMG_2518.MOV", "p19": R + "IMG_2519.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo_final.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
INS, ENG = 149.00, 3.30          # engine start-up spliced into the voiceover here (seconds of the VO / its length)


def A(t):
    """Voiceover time -> time in the spliced track (vo_final.wav)."""
    return t + (ENG if t >= INS else 0.0)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(A(a0), A(a1) if a1 < INS or a0 >= INS else a1), vsrc=src, v=v, keys=keys, why=why, **kw)


CARD = "p07"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook
    seg("hookA", 1.82, 3.38, "b20", 0.0, K(0.0, 1.08, CC, 1.14, 1.6), "'Audi RS6 Avant' — low front, RS6 title behind the car."),
    seg("hookB", 3.38, 5.10, "b80", 0.5, K(0.5, 1.06, CC, 1.12, 1.8), "'tahun 2021' — front 3/4 under the canopy, title exits."),
    # unit
    seg("uk", 5.26, 9.36, "p07", 0.5, K(0.5, 1.05, CC, 1.12, 4.1), "UK spec, not registered (POV front)."),
    seg("mile1", 9.66, 10.78, "b98", 0.0, K(0.0, 1.04, CC, 1.10, 1.0), "'Mileage baru' (rear wheel)."),
    seg("mile2", 10.78, 13.12, "b24", 0.0, K(0.0, 1.04, CC, 1.10, 2.3), "'17 ribu lebih km' (rear walk-around)."),
    seg("rasmi", 13.36, 17.40, "b77", 0.0, K(0.0, 1.04, CC, 1.10, 4.0), "Official price > RM1 million (front -> rear)."),
    seg("soalan", 18.20, 24.48, "p18", 2.0, K(2.0, 1.05, CC, 1.12, 6.3), "Question: gaji berapa layak? Jom kira."),
    # maths
    seg("harga", 25.62, 30.84, CARD, 0.0, K(0.0), "Card: body price RM588,000."),
    seg("kos", 30.96, 41.78, "p18", 13.0, K(13.0, 1.05, CC, 1.12, 10.0), "Ledger box: insurance, road tax, fee (POV rear -> side)."),
    seg("otr", 42.00, 45.40, CARD, 0.0, K(0.0), "Card: OTR RM605,012."),
    seg("fullloan", 46.64, 48.68, "p19", 1.0, K(1.0, 1.05, CC, 1.12, 2.0), "No full loan."),
    seg("loan", 48.82, 60.06, CARD, 0.0, K(0.0), "Card: DP 20% RM117,600, charges in loan, loan RM487,412."),
    seg("bulanan", 61.74, 68.68, CARD, 0.0, K(0.0), "Card: 2.3%, 9 years -> RM5,447.28 (+ 7 / 5 years)."),
    seg("rule1", 70.10, 71.40, "b81", 0.0, K(0.0, 1.04, CC, 1.10, 1.3), "'Dan rules paling simple' (front)."),
    seg("rule2", 71.40, 72.58, "b78", 0.0, K(0.0, 1.04, CC, 1.10, 1.2), "'bulanan tak lebih' (rear orbit)."),
    seg("rule3", 72.58, 74.52, "b16", 0.0, K(0.0, 1.04, CC, 1.10, 1.9), "'1 per 3 daripada gaji korang' (rear low)."),
    seg("kali", 74.62, 76.20, "b23", 0.0, K(0.0, 1.04, CC, 1.10, 1.6), "'kalikan sahaja dengan 3' (rear, lights)."),
    seg("gaji", 76.44, 81.98, CARD, 0.0, K(0.0), "Card: salary RM16,342 (9 years)."),
    # engine / performance
    seg("enjin", 135.34, 138.10, "p10", 0.5, K(0.5, 1.04, CC, 1.12, 2.8), "4.0 V8 twin turbo (hand over the engine)."),
    seg("hybrid", 138.10, 138.92, "b09", 0.0, K(0.0, 1.04, CC, 1.10, 0.8), "'dengan mild hybrid' (engine cover)."),
    seg("kuasa", 138.92, 141.34, "b76", 0.0, K(0.0, 1.04, CC, 1.10, 2.4), "600 PS, 800 Nm (rear, lights)."),
    seg("awd", 141.34, 143.86, "b97", 0.0, K(0.0, 1.04, CC, 1.10, 2.5), "quattro all-wheel drive (side profile)."),
    seg("pecut1", 143.86, 145.54, "b84", 0.0, K(0.0, 1.04, CC, 1.10, 1.7), "'0 ke 100' (rear light, RS6 badge)."),
    seg("pecut2", 145.54, 148.02, "b14", 0.0, K(0.0, 1.04, CC, 1.10, 2.5), "'3.6 saat sahaja' (rear high)."),
    dict(id="engine", a=(INS, INS + ENG), vsrc="b75", v=3.30, keys=K(3.30, 1.06, CC, 1.14, 3.3), cut_pauses=False,
         why="Engine start-up, its own sound (rear exhaust)."),
    # exterior
    seg("luar1", 167.48, 169.74, "b21", 0.5, K(0.5, 1.04, CC, 1.10, 2.3), "'Untuk bahagian luaran, Audi RS6 ni' (front, matrix lights on)."),
    seg("luar2", 169.74, 173.60, "p19", 3.0, K(3.0, 1.04, CC, 1.10, 3.2), "Wider than A6 (POV side)."),
    seg("fender", 173.68, 174.98, "b83", 0.0, K(0.0, 1.04, CC, 1.10, 1.3), "Flared fenders (wheel arch)."),
    seg("bumper", 174.98, 177.04, "b12", 0.0, K(0.0, 1.04, CC, 1.10, 2.1), "RS bumper (grille)."),
    seg("lampu", 177.04, 178.58, "b82", 0.0, K(0.0, 1.04, CC, 1.10, 1.5), "Matrix LED (headlight)."),
    seg("warna1", 178.58, 180.42, "b79", 0.0, K(0.0, 1.04, CC, 1.10, 1.8), "Nardo Grey (rear 3/4)."),
    seg("warna2", 180.42, 182.80, "b15", 0.0, K(0.0, 1.04, CC, 1.10, 2.4), "'ikonik untuk Audi RS' (rear)."),
    # interior
    seg("dalam1", 350.28, 352.38, "b85", 0.0, K(0.0, 1.04, CC, 1.10, 2.1), "'Bahagian dalaman pula' (cockpit)."),
    seg("seat", 352.38, 354.60, "b02", 0.0, K(0.0, 1.04, CC, 1.10, 2.2), "RS honeycomb seats."),
    seg("seatel", 354.60, 355.36, "b05", 0.0, K(0.0, 1.06, CC, 1.10, 0.8), "Electric seat controls."),
    seg("meter", 355.36, 357.10, "b91", 0.0, K(0.0, 1.04, CC, 1.10, 1.7), "Full digital meter."),
    seg("rsmode", 357.10, 358.64, "b90", 0.0, K(0.0, 1.04, CC, 1.10, 1.5), "RS MODE button."),
    seg("stereng", 358.64, 359.62, "b95", 0.5, K(0.5, 1.04, CC, 1.10, 1.0), "'pada steering'."),
    seg("bno", 359.62, 361.54, "b93", 0.0, K(0.0, 1.04, CC, 1.10, 1.9), "Bang & Olufsen speaker."),
    seg("kamera", 361.54, 362.80, "b89", 0.0, K(0.0, 1.04, CC, 1.10, 1.3), "360 camera."),
    seg("aircon", 362.80, 364.16, "b04", 0.0, K(0.0, 1.04, CC, 1.10, 1.4), "4-zone aircon (rear panel)."),
    seg("wireless", 364.16, 365.30, "b88", 0.0, K(0.0, 1.04, CC, 1.10, 1.2), "Wireless charger."),
    seg("sunroof", 365.30, 366.42, "b87", 0.0, K(0.0, 1.04, CC, 1.10, 1.2), "Panoramic sunroof."),
    seg("but", 366.42, 369.22, "b99", 0.0, K(0.0, 1.04, CC, 1.10, 2.8), "Big boot."),
    seg("harian", 369.22, 372.44, "b96", 0.0, K(0.0, 1.04, CC, 1.10, 3.2), "Supercar fast, daily usable (rear seats)."),
    # CTA
    seg("cta", 404.28, 409.92, "b25", 0.0, K(0.0, 1.04, CC, 1.12, 5.6), "CTA, front with lights (loops to the hook)."),
]

FRONT, CABIN = W + "still_front.png", W + "still_cabin.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.82, 3.38), font=F1, top="AUDI SPORT", main="RS *6*", bottom=700, width=820, top_scale=0.24, dim=0.42, enter="slam", exit=False),
    dict(win=(3.38, 5.10), font=F1, top="AUDI SPORT", main="RS *6*", bottom=640, width=820, top_scale=0.24, dim=0.42, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(25.62, 30.84), kicker="Audi RS6 Avant · 2021", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=28.88, to=588000, y=1330, fs=170, lab="Harga jual")],
             footer="Audi RS6 Avant 4.0 TFSI · 2021 · spec UK · Nardo Grey"),
        dict(win=(42.00, 45.40), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(42.04, "Harga body", "588,000"), (42.24, "Insurans", "7,600"),
                                                     (42.44, "Road tax", "6,612"), (42.64, "Processing", "2,800")]),
                    dict(kind="counter", at=43.26, to=605012, y=1200, fs=180, lab="On the road",
                         sub="588,000 + 7,600 + 6,612 + 2,800")]),
        dict(win=(48.82, 60.06), kicker="Kereta performance · tiada full loan", heading="DP *20%*", head_fs=130, ghost="LOAN",
             items=[dict(kind="counter", at=50.00, to=117600, y=680, fs=150, lab="Down payment 20%", sub="588,000 × 20%"),
                    dict(kind="chip", at=53.38, text="INSURANS + ROAD TAX + FEE MASUK LOAN", y=900, fs=30),
                    dict(kind="counter", at=58.04, to=487412, y=1170, fs=170, lab="Jumlah loan", sub="605,012 − 117,600")]),
        dict(win=(61.74, 68.68), kicker="Loan RM487,412", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=62.62, text="INTEREST 2.30%", y=520, solid=True),
                    dict(kind="ring", at=64.24, n=9, y=820, unit="TAHUN"),
                    dict(kind="counter", at=66.06, to=5447.28, y=1300, fs=170, lab="Bulanan",
                         sub="RM5,447.28 sebulan"),
                    dict(kind="chip", at=67.40, text="7 TAHUN · RM6,736.73", y=1530, fs=30),
                    dict(kind="chip", at=67.80, text="5 TAHUN · RM9,057.74", y=1610, fs=30)]),
        dict(win=(76.44, 81.98), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=76.46, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="counter", at=79.68, to=16342, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM5,447.28 × 3 = RM16,342"),
                    dict(kind="chip", at=80.80, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
    ],
    lowers=[
        # hook
        dict(at=1.88, until=5.08, kicker="Harga jual", counter=dict(to=588000, dur=1.2), fs=150, y=1480),
        # unit
        dict(at=5.30, until=9.34, kicker="Status", big="SPEC *UK*", chips=[(6.98, "BELUM REGISTER", True)]),
        dict(at=9.76, until=13.10, kicker="Mileage", odometer=17815, suffix="KM", keep=True),
        dict(at=13.36, until=17.38, kicker="Harga rasmi masa baru", big="RM1 *JUTA+*", fs=150,
             chips=[(15.78, "UNIT NI RM588K", True)]),
        dict(at=18.20, until=24.46, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=31.00, until=41.76, box="Kos on the road", box_h=460, y=1300,
             rows=[(31.14, "Insurans", "RM7,600"), (35.82, "Road tax · 4.0L", "RM6,612"),
                   (38.68, "Processing fee", "RM2,800")]),
        dict(at=46.64, until=48.66, kicker="Kereta performance", big="TAK BOLEH *FULL LOAN*", fs=110, thump=True),
        dict(at=70.10, until=74.50, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        dict(at=74.62, until=76.18, kicker="Ansuran × 3", big="RM5,447 *× 3*", fs=140),
        # engine / performance
        dict(at=A(136.02), until=A(138.90), kicker="Enjin", big="4.0L *V8*", chips=["TWIN TURBO", (138.10, "MILD HYBRID", True)]),
        dict(at=A(138.92), until=A(141.32), kicker="Kuasa · tork", big="600 PS · *800 NM*", fs=120),
        dict(at=A(141.34), until=A(143.84), kicker="All-wheel drive", big="*QUATTRO*", fs=150),
        dict(at=A(143.86), until=A(148.00), kicker="0–100 km/j", big="*3.6* SAAT", fs=150),
        dict(at=INS + 0.05, until=INS + ENG - 0.02, kicker="Kuatkan volume", big="BUNYI *ENJIN*", fs=130,
             chips=[(INS + 0.2, "VOLUME ↑", True)], thump=True),
        # exterior
        dict(at=A(169.74), until=A(173.58), kicker="Berbanding A6 biasa", big="BODY *LEBIH LEBAR*", fs=110),
        dict(at=A(173.68), until=A(174.96), kicker="Luaran · 01", big="FENDER *KEMBANG*", fs=120),
        dict(at=A(174.98), until=A(177.02), kicker="02", big="BUMPER *KHAS RS*", fs=120),
        dict(at=A(177.04), until=A(178.56), kicker="03 · Lampu", big="MATRIX *LED*", fs=130),
        dict(at=A(178.58), until=A(182.78), kicker="Warna ikonik Audi RS", big="NARDO *GREY*", fs=140),
        # interior
        dict(at=A(352.38), until=A(354.58), kicker="Dalaman · seat RS", big="CORAK *HONEYCOMB*", fs=110),
        dict(at=A(354.60), until=A(355.34), kicker="Seat", big="*ELEKTRIK*"),
        dict(at=A(355.36), until=A(357.08), kicker="Meter", big="FULL *DIGITAL*", fs=130),
        dict(at=A(357.10), until=A(359.60), kicker="Stereng", big="BUTANG *RS MODE*", fs=120),
        dict(at=A(359.62), until=A(361.52), kicker="Sound system", big="BANG & *OLUFSEN*", fs=110),
        dict(at=A(361.54), until=A(362.78), kicker="Kamera", big="*360°*", fs=150),
        dict(at=A(362.80), until=A(364.14), kicker="Aircond", big="*4* ZON", fs=150),
        dict(at=A(364.16), until=A(365.28), kicker="Caj telefon", big="*WIRELESS*", fs=130),
        dict(at=A(365.30), until=A(366.40), kicker="Bumbung", big="PANORAMIC *SUNROOF*", fs=110),
        dict(at=A(366.42), until=A(369.20), kicker="Ruang but", big="SANGAT *BESAR*", fs=130),
        dict(at=A(369.22), until=A(372.42), kicker="Laju macam supercar", big="GUNA *HARI-HARI*", fs=120),
        # CTA
        dict(at=A(404.28), until=A(409.90), kicker="Audi RS6 Avant", big="BERMINAT?",
             chips=[(A(408.64), "TEKAN LINK DI BIO", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
