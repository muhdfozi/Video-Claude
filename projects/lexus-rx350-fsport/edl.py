"""Lexus RX350 F Sport 2023 (black, red leather, recond, grade 5A, meter 16,984 km) — POJI PADU (showroom theme),
presenter + voiceover mix (like Alphard unit 4 version C).
Audio = mix_voice.wav: presenter intro IMG_2728 (DeepFilterNet3, 0-17.6 s, +4.8 dB) at 0, voiceover
(Drive "Voiceover/Jalan Sentul 5.m4a", 169.4 s, DeepFilterNet3) at OV = 18.6, presenter CTA IMG_2731 (+1.7 dB) at OC = 188.8.
VO takes used: maths 0-29.12 (single take), monthly = clean take 69.30-82.36, rule/gaji 83.14-94.43, engine 95.94-106.54,
exterior = take 2 123.58-132.91 + rim 132.91-137.91, interior = full take 144.85-166.81.
Dropped: presenter "Guys, hari ni kita ada sebuah unit" (hook starts on the car), every VO retake.
User's quotation (verified, road tax corrected to 2,393 cc = RM773): OTR 310,000 + 4,300 + 773 + 2,800 = RM317,873;
full loan, DP RM0, charges inside the loan: loan RM317,873 @ 2.3% flat: 9 yrs RM3,552.52, 7 yrs RM4,393.46,
5 yrs RM5,907.14; salary (9 yrs) 3,552.52 x 3 = RM10,658 (VO "10,000 lebih").
Order (poji padu): hook -> unit -> question -> maths -> answer -> engine -> exterior -> interior -> CTA.
"""
R = "/home/user/drive_dl/rx350/raw/"
W = "/home/user/work_rx/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2696, 2697, 2698, 2699, 2700, 2701, 2702, 2703, 2704, 2705, 2706, 2707, 2708, 2709, 2710, 2711, 2712, 2713,
            2717, 2719, 2720, 2721]}
SOURCES.update({"p16": R + "IMG_2716.MOV", "p23": R + "IMG_2723.MOV", "p24": R + "IMG_2724.MOV",
                "p28": R + "IMG_2728.MOV", "p31": R + "IMG_2731.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "mix_voice.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.22
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
OV, OC = 18.6, 188.8          # voiceover / CTA offsets inside mix_voice.wav


def vo(t):
    return OV + t


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


def talk(id, a0, a1, why, zoom=1.05, **kw):
    """Presenter on camera, lip-synced: video time = audio time (IMG_2728)."""
    return seg(id, a0, a1, "p28", a0, K(a0, zoom, (0.5, 0.42), zoom + 0.06, a1 - a0), why, **kw)


def V(id, a0, a1, src, v, why, s=1.04, s2=1.10):
    return seg(id, vo(a0), vo(a1), src, v, K(v, s, CC, s2, a1 - a0), why)


CARD = "p23"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook + unit (presenter audio)
    seg("hookA", 1.80, 3.58, "b09", 0.0, K(0.0, 1.04, CC, 1.12, 1.8), "'Lexus RX350' — front 3/4 (user pick IMG_2709), title behind the car."),
    talk("hookB", 3.58, 5.66, "'F Sport tahun 2023' — presenter, title behind him and the car, exits."),
    talk("unit", 5.92, 11.14, "Grade 5A, mileage 16,000+ (odometer lower)."),
    talk("soalan", 11.78, 17.10, "Question: gaji berapa layak? Jom kira.", zoom=1.08),
    # maths (voiceover)
    V("harga", 0.00, 3.94, CARD, 0.0, "Card: body price RM310,000."),
    V("kos", 4.48, 14.46, "p23", 1.0, "Ledger box: insurance, road tax, fee (POV front)."),
    V("otr", 15.08, 18.20, CARD, 0.0, "Card: OTR RM317,873."),
    V("fullloan", 20.52, 23.82, "p24", 1.0, "Full loan, no downpayment (POV)."),
    V("loan", 23.96, 29.12, CARD, 0.0, "Card: DP RM0, charges in loan, loan RM317,873."),
    V("bulanan", 69.30, 82.36, CARD, 0.0, "Card: 2.3%, 9 yrs RM3,552.52, 7 yrs, 5 yrs."),
    V("rule1", 83.14, 86.00, "b06", 0.0, "'Rule paling simple, bulanan tak lebih' (rear 3/4, light bar)."),
    V("rule2", 86.00, 87.88, "p24", 14.0, "'satu per tiga daripada gaji korang' (POV rear)."),
    V("kali", 87.92, 89.88, "p23", 16.0, "'kalikan saja dengan tiga' (POV front)."),
    V("gaji", 90.30, 94.43, CARD, 0.0, "Card: salary RM10,658 (9 years)."),
    # engine
    V("enjin", 95.94, 98.02, "p16", 0.5, "2.4L turbo (hand over the engine)."),
    V("kuasa1", 98.60, 100.34, "b17", 0.0, "279 PS (engine cover)."),
    V("kuasa2", 100.82, 102.92, "p16", 3.0, "430 Nm torque."),
    V("gear", 103.22, 104.56, "b99", 0.0, "8-speed gearbox (console)."),
    V("awd", 104.56, 106.54, "p24", 20.0, "All-wheel drive (POV rear)."),
    # exterior
    V("luar", 123.58, 124.56, "b10", 1.0, "'Untuk bahagian luaran' (straight front, lights on)."),
    V("grille", 124.56, 127.06, "b08", 0.0, "Spindle grille F Sport (front)."),
    V("lampu", 127.18, 128.76, "b21", 0.5, "LED 3 biji mata (headlight animation)."),
    V("belakang", 128.76, 131.32, "b07", 0.0, "Full-width rear light bar."),
    V("tulisan", 131.40, 132.91, "p24", 6.0, "'tulisan Lexus' (POV rear)."),
    V("rim", 132.91, 135.41, "b11", 0.0, "Black rim (wheel close)."),
    V("caliper", 135.41, 137.91, "b12", 0.0, "Orange calipers (side wheel)."),
    # interior
    V("dalam1", 144.85, 146.57, "b03", 0.0, "'Untuk bahagian dalaman pula' (rear seats + sunroof)."),
    V("seat", 146.57, 149.23, "b01", 0.0, "Full leather F Sport seats, red."),
    V("seatel", 149.73, 150.59, "b19", 0.0, "Electric seat controls."),
    V("meter", 150.95, 151.79, "b96", 0.0, "Full digital meter."),
    V("info1", 151.79, 153.87, "b97", 0.0, "Infotainment touchscreen (cockpit)."),
    V("info2", 153.87, 155.57, "b05", 0.0, "'sangat besar' (dashboard)."),
    V("kamera", 155.57, 156.81, "b98", 0.0, "360 camera (panoramic view monitor)."),
    V("mirror", 157.57, 158.53, "b00", 0.0, "Digital inner mirror."),
    V("sunroof", 158.89, 159.75, "b02", 0.0, "Panoramic sunroof."),
    V("aircon", 160.29, 161.80, "b04", 0.0, "Rear aircon panel."),
    V("belakang2", 161.80, 162.93, "b20", 0.0, "'penumpang bahagian belakang' (red seat)."),
    V("boot1", 163.05, 164.47, "p24", 31.5, "'Yang paling penting sekali' (POV to the boot)."),
    V("boot2", 164.47, 166.81, "b13", 0.0, "Big boot."),
    # CTA (presenter)
    seg("cta", OC + 0.00, OC + 5.82, "p31", 0.0, K(0.0, 1.05, (0.5, 0.42), 1.10, 5.8), "CTA, presenter, lip-synced."),
]

FRONT, CABIN = W + "still_front.png", W + "still_cabin.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.80, 3.58), font=F1, top="LEXUS", main="RX*350*", bottom=740, width=860, top_scale=0.26, dim=0.42, enter="slam", exit=False),
    dict(win=(3.58, 5.66), font=F1, top="LEXUS · F SPORT", main="RX*350*", bottom=930, width=860, top_scale=0.22, dim=0.42, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(vo(0.00), vo(3.94)), kicker="Lexus RX350 F Sport · 2023", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=vo(3.04), to=310000, y=1330, fs=170, lab="Harga jual")],
             footer="Lexus RX350 F Sport · 2023 · grade 5A · 16,984 km"),
        dict(win=(vo(15.08), vo(18.20)), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(vo(15.12), "Harga body", "310,000"), (vo(15.32), "Insurans", "4,300"),
                                                     (vo(15.52), "Road tax", "773"), (vo(15.72), "Processing", "2,800")]),
                    dict(kind="counter", at=vo(16.64), to=317873, y=1200, fs=180, lab="On the road",
                         sub="310,000 + 4,300 + 773 + 2,800")]),
        dict(win=(vo(23.96), vo(29.12)), kicker="Full loan · tanpa downpayment", heading="DP *RM0*", head_fs=130, ghost="LOAN",
             items=[dict(kind="chip", at=vo(23.98), text="INSURANS + ROAD TAX + FEE MASUK LOAN", y=700, fs=30),
                    dict(kind="counter", at=vo(27.60), to=317873, y=1100, fs=170, lab="Jumlah loan", sub="Full loan · RM0 downpayment")]),
        dict(win=(vo(69.30), vo(82.36)), kicker="Loan RM317,873", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=vo(70.56), text="INTEREST 2.30%", y=520, solid=True),
                    dict(kind="ring", at=vo(72.40), n=9, y=820, unit="TAHUN"),
                    dict(kind="counter", at=vo(74.82), to=3552.52, y=1300, fs=170, lab="Bulanan · 9 tahun",
                         sub="RM3,552.52 sebulan"),
                    dict(kind="chip", at=vo(76.80), text="7 TAHUN · RM4,393.46", y=1530, fs=30),
                    dict(kind="chip", at=vo(79.64), text="5 TAHUN · RM5,907.14", y=1610, fs=30)]),
        dict(win=(vo(90.30), vo(94.43)), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=vo(90.32), frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="counter", at=vo(92.66), to=10658, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM3,552.52 × 3 = RM10,658"),
                    dict(kind="chip", at=vo(93.60), text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
    ],
    lowers=[
        # hook + unit
        dict(at=1.86, until=5.64, kicker="Harga jual", counter=dict(to=310000, dur=1.2), fs=150, y=1480),
        dict(at=6.32, until=7.68, kicker="Grade", big="*5A*", fs=150),
        dict(at=8.00, until=11.12, kicker="Mileage original", odometer=16984, suffix="KM", keep=True),
        dict(at=11.78, until=17.08, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=vo(4.40), until=vo(14.44), box="Kos on the road", box_h=460, y=1300,
             rows=[(vo(4.48), "Insurans · NCD 55%", "RM4,300"), (vo(8.62), "Road tax · 2.4L", "RM773"),
                   (vo(12.42), "Processing fee", "RM2,800")]),
        dict(at=vo(20.52), until=vo(23.80), kicker="Unit ni boleh", big="FULL LOAN · *RM0 DP*", fs=110, thump=True),
        dict(at=vo(83.14), until=vo(87.86), kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        dict(at=vo(87.92), until=vo(89.86), kicker="Ansuran × 3", big="RM3,553 *× 3*", fs=140),
        # engine
        dict(at=vo(96.26), until=vo(98.00), kicker="Enjin", big="2.4L *TURBO*", fs=140),
        dict(at=vo(98.60), until=vo(100.32), kicker="Kuasa", big="*279* PS", fs=150),
        dict(at=vo(100.82), until=vo(102.90), kicker="Tork", big="*430* NM", fs=150),
        dict(at=vo(103.22), until=vo(104.54), kicker="Gearbox", big="*8*-SPEED", fs=140),
        dict(at=vo(104.56), until=vo(106.52), kicker="Pacuan", big="ALL WHEEL *DRIVE*", fs=110),
        # exterior
        dict(at=vo(124.92), until=vo(127.04), kicker="Luaran · 01", big="SPINDLE GRILLE *F SPORT*", fs=100),
        dict(at=vo(127.18), until=vo(128.74), kicker="02 · Lampu depan", big="LED *3 MATA*", fs=130),
        dict(at=vo(128.76), until=vo(132.89), kicker="03 · Lampu belakang", big="LIGHT *BAR PENUH*", fs=120),
        dict(at=vo(132.91), until=vo(137.89), kicker="04 · Rim hitam", big="CALIPER *OREN*", fs=130),
        # interior
        dict(at=vo(146.57), until=vo(149.21), kicker="Dalaman · seat F Sport", big="KULIT *MERAH*", fs=130),
        dict(at=vo(149.73), until=vo(150.57), kicker="Seat", big="*ELEKTRIK*"),
        dict(at=vo(150.95), until=vo(151.77), kicker="Meter", big="FULL *DIGITAL*", fs=130),
        dict(at=vo(151.79), until=vo(155.55), kicker="Infotainment", big="SKRIN *BESAR*", fs=130),
        dict(at=vo(155.57), until=vo(156.79), kicker="Kamera", big="*360°*", fs=150),
        dict(at=vo(157.57), until=vo(158.51), kicker="Cermin", big="DIGITAL *MIRROR*", fs=120),
        dict(at=vo(158.89), until=vo(159.73), kicker="Bumbung", big="PANORAMIC *SUNROOF*", fs=110),
        dict(at=vo(160.29), until=vo(162.91), kicker="Penumpang belakang", big="AIRCOND *BELAKANG*", fs=110),
        dict(at=vo(164.47), until=vo(166.79), kicker="Ruang boot", big="SANGAT *LUAS*", fs=130),
        # CTA
        dict(at=OC + 0.00, until=OC + 5.80, kicker="Lexus RX350 F Sport", big="BERMINAT?",
             chips=[(OC + 4.12, "TEKAN LINK DI BIO", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/porsche/Music/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)
