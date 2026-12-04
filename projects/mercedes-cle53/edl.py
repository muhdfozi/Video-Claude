"""Mercedes-AMG CLE 53 4MATIC+ Coupe 2024 (white, recond Japan, unregistered, grade 5A, 5,582 km) — POJI PADU
(showroom theme) + studio voice. VOICEOVER v2 (Drive "Voiceover/CLE53.m4a", 131.1 s) -> DeepFilterNet3 (vo2_df.wav).
Awkward pauses: every internal pause >= 0.22 s becomes a jump cut (PAUSE_MIN), VAD at -42 dB so breaths count as pause.
Video (Drive "Raw Video", 4K HLG): 1997 rear static (start-up), 1998 rear -> drives away, 1999 side, 2001 front 3/4,
2002 front wheel (red caliper), 2003 rear 3/4 (quad exhaust), 2004 rear 3/4 wide, 2005 rear (CLE 53), 2007 rear corner
badge + exhaust, 2008 POV rear 3/4 (19 s), 2009 rear wheel, 2010 door (Burmester, seat controls), 2012 cabin,
2013 seat + panoramic roof, 2014 meter (5,582 km), 2016 screen + carbon, 2018 AMG drive-mode dial, 2019 engine bay,
2020 POV front 3/4 (21 s).
User's quotation (verified): OTR 598,000 + 7,800 + 2,130 + 2,800 = RM610,730; DP 20% of 598,000 = RM119,600;
loan = 610,730 - 119,600 = RM491,130 (charges inside the loan) @ 2.3%, 9 yrs RM5,488.83 (VO "5,400 lebih");
salary 5,488.83 x 3 = RM16,466 (VO "16,000 lebih"). VO v2 mentions the 9-year term only.
Official price RM722,888 (OTR without insurance, Sept 2025) vs this unit without insurance 598,000 + 2,130 + 2,800 =
RM602,930 -> RM119,958 cheaper (VO "hampir RM120,000").
Dropped: "Guys, hari ni kita ada sebuah unit" (hook starts on the car).
Whisper fixes: "bermasas" = Burmester, "kelipa" = caliper, "di payung" = di bio.
Order (poji padu): hook -> unit -> question -> maths -> answer -> engine/performance -> features -> CTA.
"""
R = "/home/user/drive_dl/cle53/Raw Video/"
W = "/home/user/work_cle53/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [1997, 1998, 1999, 2001, 2002, 2003, 2004, 2005, 2007, 2009, 2010, 2012, 2013, 2014, 2016, 2018, 2019]}
SOURCES.update({"p08": R + "IMG_2008.MOV", "p20": R + "IMG_2020.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo2_df.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


CARD = "p20"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook
    seg("hookA", 1.68, 3.62, "b01", 0.0, K(0.0, 1.08, CC, 1.15, 2.0), "'Mercedes-AMG CLE 53' — front 3/4, CLE 53 title behind the car."),
    seg("hookB", 3.62, 6.00, "p20", 0.5, K(0.5, 1.08, (0.5, 0.48), 1.15, 2.4), "'4MATIC+ tahun 2024' — POV, title settles and exits."),
    seg("murah", 6.36, 8.78, "b99", 0.0, K(0.0, 1.04, CC, 1.12, 2.4), "'Harganya hampir RM120,000 lebih murah' (side)."),
    seg("murah2", 8.78, 11.02, "b04", 0.0, K(0.0, 1.04, CC, 1.12, 2.3), "'berbanding harga rasmi Mercedes Malaysia' (rear 3/4)."),
    # unit
    seg("unit", 12.22, 17.40, "p08", 0.0, K(0.0, 1.05, CC, 1.12, 5.0), "Recond from Japan, unregistered (POV rear 3/4)."),
    seg("grade", 17.66, 19.28, "b07", 0.0, K(0.0, 1.04, CC, 1.10, 1.6), "'Datang dengan grade 5A' (CLE 53 badge + exhaust)."),
    seg("mile1", 19.28, 20.66, "b09", 0.0, K(0.0, 1.04, CC, 1.10, 1.4), "'dan mileage original hanya' (rear wheel)."),
    seg("mile2", 20.66, 22.56, "b14", 0.2, K(0.2, 1.06, CC, 1.12, 1.9), "5,582 over the meter."),
    seg("mile3", 22.56, 24.36, "b12", 0.0, K(0.0, 1.04, CC, 1.08, 1.8), "'kilometer sahaja' (cabin)."),
    seg("soalan", 24.64, 27.76, "p08", 5.5, K(5.5, 1.05, CC, 1.12, 3.1), "Question: gaji berapa layak?"),
    # maths
    seg("harga", 29.28, 33.28, CARD, 0.0, K(0.0), "Card: body price RM598,000."),
    seg("kos", 33.78, 42.48, "p20", 4.0, K(4.0, 1.05, CC, 1.12, 8.5), "Ledger box: insurance, road tax, fee."),
    seg("otr", 43.16, 46.76, CARD, 0.0, K(0.0), "Card: OTR RM610,730."),
    seg("fullloan", 48.34, 50.12, "p08", 9.2, K(9.2, 1.05, CC, 1.12, 1.8), "No full loan."),
    seg("loan", 50.28, 62.84, CARD, 0.0, K(0.0), "Card: DP 20% RM119,600, charges in loan, loan RM491,130."),
    seg("bulanan", 64.12, 71.40, CARD, 0.0, K(0.0), "Card: 2.3%, 9 years -> RM5,488.83."),
    seg("rule", 71.84, 76.54, "b97", 6.0, K(6.0, 1.04, CC, 1.12, 4.7), "1/3 rule (rear, lights on)."),
    seg("kali", 76.82, 78.14, "b05", 0.5, K(0.5, 1.04, CC, 1.10, 1.3), "'kalikan sahaja dengan 3' (rear, CLE 53)."),
    seg("gaji", 78.32, 83.06, CARD, 0.0, K(0.0), "Card: salary RM16,466 (9 years)."),
    # engine / performance
    seg("enjin", 85.84, 89.16, "b19", 0.0, K(0.0, 1.04, CC, 1.12, 3.2), "3.0 inline-6 turbo (engine bay)."),
    seg("hybrid", 89.16, 90.06, "b03", 0.0, K(0.0, 1.04, CC, 1.10, 0.9), "'dengan mild hybrid' (rear 3/4, quad exhaust)."),
    seg("kuasa", 90.58, 94.58, "b98", 0.0, K(0.0, 1.04, CC, 1.10, 4.0), "449 PS, 560 Nm (car drives away)."),
    seg("awd", 94.84, 100.92, "b18", 0.0, K(0.0, 1.06, CC, 1.14, 6.0), "AWD 4MATIC+, 0-100 4.2 s (AMG drive-mode dial)."),
    # features
    seg("dynamic", 102.44, 105.54, "p08", 12.0, K(12.0, 1.06, CC, 1.12, 3.1), "AMG Dynamic Plus (POV rear 3/4)."),
    seg("axle", 105.54, 107.02, "b99", 2.5, K(2.5, 1.04, CC, 1.10, 1.5), "Rear-axle steering (side)."),
    seg("rim", 107.42, 109.04, "b02", 0.0, K(0.0, 1.04, CC, 1.10, 1.7), "AMG 20-inch rim."),
    seg("caliper", 109.04, 110.56, "b09", 0.6, K(0.6, 1.10, CC, 1.16, 1.5), "Red calipers."),
    seg("sunroof", 110.56, 114.04, "b13", 0.0, K(0.0, 1.04, CC, 1.10, 3.4), "Panoramic sunroof."),
    seg("burmester", 114.18, 115.22, "b10", 0.0, K(0.0, 1.06, (0.6, 0.4), 1.14, 1.1), "Burmester speaker (door)."),
    seg("hud", 115.68, 116.42, "b12", 0.2, K(0.2, 1.06, (0.65, 0.4), 1.12, 0.8), "Head-up display (cabin)."),
    seg("carbon", 116.42, 118.60, "b16", 0.0, K(0.0, 1.04, CC, 1.12, 2.2), "Carbon fibre trim."),
    seg("ambient", 119.10, 119.72, "b12", 1.2, K(1.2, 1.04, CC, 1.10, 0.7), "Ambient lighting."),
    seg("seatel", 119.72, 121.12, "b10", 1.2, K(1.2, 1.08, (0.4, 0.45), 1.14, 1.4), "Electric seat controls (door)."),
    seg("massage", 121.12, 123.56, CARD, 0.0, K(0.0), "Card: interior checklist, massage seat last."),
    # CTA
    seg("cta", 125.18, 129.86, "p20", 15.9, K(15.9, 1.04, CC, 1.12, 4.7), "CTA, ends on the front 3/4 (loops to the hook)."),
]

FRONT, CABIN = W + "still_front.png", W + "still_cabin.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.68, 3.62), font=F1, top="MERCEDES-AMG", main="CLE *53*", bottom=615, width=920, top_scale=0.24, dim=0.42, enter="slam", exit=False),
    dict(win=(3.62, 6.00), font=F1, top="MERCEDES-AMG", main="CLE *53*", bottom=830, width=920, top_scale=0.24, dim=0.42, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(29.28, 33.28), kicker="Mercedes-AMG CLE 53 4MATIC+", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=31.84, to=598000, y=1330, fs=170, lab="Harga jual")],
             footer="Mercedes-AMG CLE 53 4MATIC+ · 2024 · grade 5A · 5,582 km"),
        dict(win=(43.16, 46.76), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(43.20, "Harga body", "598,000"), (43.40, "Insurans", "7,800"),
                                                     (43.60, "Road tax", "2,130"), (43.80, "Processing", "2,800")]),
                    dict(kind="counter", at=44.72, to=610730, y=1200, fs=180, lab="On the road",
                         sub="598,000 + 7,800 + 2,130 + 2,800")]),
        dict(win=(50.28, 62.84), kicker="Kereta performance · tiada full loan", heading="DP *20%*", head_fs=130, ghost="LOAN",
             items=[dict(kind="counter", at=51.42, to=119600, y=680, fs=150, lab="Down payment 20%", sub="598,000 × 20%"),
                    dict(kind="chip", at=54.86, text="INSURANS + ROAD TAX + FEE MASUK LOAN", y=900, fs=30),
                    dict(kind="counter", at=60.14, to=491130, y=1170, fs=170, lab="Jumlah loan", sub="610,730 − 119,600")]),
        dict(win=(64.12, 71.40), kicker="Loan RM491,130", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=65.16, text="INTEREST 2.30%", y=520, solid=True),
                    dict(kind="ring", at=66.96, n=9, y=820, unit="TAHUN"),
                    dict(kind="counter", at=68.90, to=5488.83, y=1330, fs=170, lab="Bulanan",
                         sub="RM5,488.83 sebulan")]),
        dict(win=(78.32, 83.06), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=78.34, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="counter", at=81.30, to=16466, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM5,488.83 × 3 = RM16,466"),
                    dict(kind="chip", at=82.10, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
        dict(win=(121.12, 123.56), kicker="Bahagian dalam", heading="SIAP *DENGAN*", head_fs=120, ghost="DALAM",
             photo=CABIN, box=(90, 440, 900, 520),
             items=[dict(kind="checklist", y=1020, x=150,
                         items=[(121.14, "Panoramic sunroof"), (121.20, "Burmester sound"), (121.26, "Head-up display"),
                                (121.32, "Carbon fibre"), (121.38, "Ambient · seat elektrik"), (122.46, "Massage seat")])]),
    ],
    lowers=[
        # hook
        dict(at=1.74, until=5.98, kicker="Harga on the road", counter=dict(to=610730, dur=1.2), fs=150, y=1480),
        dict(at=6.80, until=11.00, kicker="Lebih murah dari harga rasmi", counter=dict(to=119958, dur=1.3), fs=150, y=1480,
             chips=[(9.48, "RASMI RM722,888", False)]),
        # unit
        dict(at=13.18, until=17.38, kicker="Status", big="RECOND *JEPUN*", chips=[(15.32, "BELUM REGISTER", True)]),
        dict(at=18.14, until=19.26, kicker="Grade", big="*5A*", fs=150),
        dict(at=19.28, until=24.34, kicker="Mileage original", odometer=5582, suffix="KM", keep=True),
        dict(at=24.64, until=27.74, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=33.78, until=42.46, box="Kos on the road", box_h=460, y=1300,
             rows=[(34.18, "Insurans · NCD 55%", "RM7,800"), (37.26, "Road tax · 3.0L", "RM2,130"),
                   (40.52, "Processing fee", "RM2,800")]),
        dict(at=48.34, until=50.10, kicker="Kereta performance", big="TAK BOLEH *FULL LOAN*", fs=110, thump=True),
        dict(at=71.84, until=76.52, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        dict(at=76.82, until=78.12, kicker="Ansuran × 3", big="RM5,489 *× 3*", fs=140),
        # engine / performance
        dict(at=86.72, until=90.04, kicker="Enjin", big="3.0L *INLINE-6*", chips=["TURBO", (89.16, "MILD HYBRID", True)]),
        dict(at=90.58, until=94.56, kicker="Kuasa · tork", big="449 PS · *560 NM*", fs=120),
        dict(at=94.84, until=97.06, kicker="All-wheel drive", big="4MATIC*+*", fs=150),
        dict(at=97.08, until=100.90, kicker="0–100 km/j", big="*4.2* SAAT", fs=150),
        # features
        dict(at=103.68, until=105.52, kicker="Siap dengan · 01", big="AMG DYNAMIC *PLUS*", fs=110),
        dict(at=105.54, until=107.00, kicker="02", big="REAR-AXLE *STEERING*", fs=110),
        dict(at=107.42, until=109.02, kicker="03 · Rim AMG", big="*20* INCI", fs=150),
        dict(at=109.04, until=110.54, kicker="04 · Caliper", big="WARNA *MERAH*"),
        dict(at=112.52, until=114.02, kicker="Dalaman", big="PANORAMIC *SUNROOF*", fs=110),
        dict(at=114.18, until=115.20, kicker="Sound system", big="*BURMESTER*"),
        dict(at=115.68, until=116.40, kicker="Paparan", big="HEAD-UP *DISPLAY*", fs=120),
        dict(at=117.34, until=118.58, kicker="Trim", big="CARBON *FIBRE*"),
        dict(at=119.10, until=119.70, kicker="Lampu", big="AMBIENT *LIGHTING*", fs=120),
        dict(at=119.72, until=121.10, kicker="Seat", big="SEAT *ELEKTRIK*"),
        # CTA
        dict(at=125.18, until=129.84, kicker="Mercedes-AMG CLE 53", big="BERMINAT?",
             chips=[(128.50, "TEKAN LINK DI BIO", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
