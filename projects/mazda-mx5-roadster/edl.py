"""Mazda MX-5 Roadster S Special Package 2023 (Zircon Sand, 6MT, grade 4.5, 37,920 km, RAYS TE37, BRIDE x2, TEIN)
— POJI PADU (showroom theme), voiceover only.
Audio = vo_df.wav (Drive "Voiceover/Jalan 1-48G 45.m4a", 815.5 s with many retakes, DeepFilterNet3).
Takes used: intro 2.14-22.10 (drops "Guys, hari ni kita ada sebuah unit"), question 23.34-29.08,
maths take 1 30.74-51.38, DP take 2 142.18-149.68, loan take 2 149.68-155.50,
monthly + rule + salary take 2 156.70-180.18, engine 191.82-225.24, exterior 430.44-460.46,
interior + boot + CTA 789.52-813.30 (drops "yang saya mention sebelum ini").
Numbers (road tax for 1,496 cc = RM90): OTR 165,000 + 2,500 + 90 + 2,800 = RM170,390; DP 20% RM33,000;
loan RM137,390 @ 2.3% flat: 9 yrs RM1,535.46, 7 yrs RM1,898.93, 5 yrs RM2,553.16; salary 1,535.46 x 3 = RM4,606.
"""
R = "/home/user/drive_dl/mx5/raw/"
W = "/home/user/work_mx5/"
SOURCES = {f"c{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [2982, 2983, 2984, 2985, 2987, 2988, 2989, 2990, 2991, 2992, 2993, 2995, 2996, 2997, 2998,
            3001, 3002, 3003, 3004, 3010]}
SOURCES.update({f"p{n % 100:02d}": R + f"IMG_{n}.MOV" for n in [3005, 3006, 3007, 3008, 3009]})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo_df.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.24
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def V(id, a0, a1, src, v, why, s=1.04, s2=1.10):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=K(v, s, CC, s2, a1 - a0), why=why)


CARD = "p05"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook + unit
    V("hookA", 2.14, 3.96, "c03", 0.2, "'Mazda MX-5 Roadster' — 3/4 front, title behind the car.", 1.04, 1.12),
    V("hookB", 3.96, 6.56, "c85", 0.1, "'S Special tahun 2023' — 3/4 front with city, title behind, exits."),
    V("grade", 6.56, 9.36, "c87", 0.3, "Grade 4.5 (front)."),
    V("mileage", 9.36, 13.48, "p06", 3.5, "Mileage 37,000+ km (POV front, odometer lower)."),
    V("warna1", 13.48, 15.58, "c88", 0.6, "'warna yang korang tengok sekarang' (3/4 high)."),
    V("warna2", 15.58, 18.20, "c84", 0.2, "Zircon Sand (full side)."),
    V("jarang1", 18.20, 20.06, "c10", 0.5, "'sangat jarang' (side, front fender)."),
    V("jarang2", 20.06, 22.10, "c01", 0.0, "'atas jalan raya' (rear low)."),
    V("soalan", 23.34, 29.08, "p05", 0.5, "Question: gaji berapa layak? Jom kira."),
    # maths
    V("harga", 30.74, 35.40, CARD, 0.0, "Card: body price RM165,000."),
    V("kos1", 35.40, 40.10, "p06", 9.0, "Ledger: insurance (POV front)."),
    V("kos2", 40.10, 44.46, "p07", 0.5, "Ledger: road tax 1.5L RM90 (POV rear)."),
    V("kos3", 44.46, 46.94, "c83", 0.3, "Ledger: processing fee (rear)."),
    V("otr", 46.94, 51.38, CARD, 0.0, "Card: OTR RM170,390."),
    V("dp", 142.18, 149.68, CARD, 0.0, "Card: DP 20% RM33,000 (take 2)."),
    V("loan", 149.68, 155.50, CARD, 0.0, "Card: loan RM137,390 (take 2, keeps audio monotonic)."),
    V("bulanan", 156.70, 165.64, CARD, 0.0, "Card: 2.3%, 9 yrs RM1,535.46 (+ 7/5 yr chips)."),
    V("rule1", 165.64, 168.14, "c82", 0.5, "'Rules paling simple' (rear, far)."),
    V("rule2", 168.14, 171.66, "p05", 7.0, "'1/3 daripada gaji korang' (POV)."),
    V("gaji", 171.66, 180.18, CARD, 0.0, "Card: x3, salary RM4,606."),
    # engine
    V("enjin1", 191.82, 196.48, "p07", 5.0, "'Skyactiv-G 1.5 liter' (POV rear)."),
    V("enjin2", 196.48, 198.30, "c93", 0.5, "'NA' (cockpit from the side)."),
    V("kuasa1", 198.30, 200.56, "c04", 0.3, "132 PS (front close)."),
    V("kuasa2", 200.56, 202.50, "c02", 0.2, "152 Nm (rear exhaust low)."),
    V("rev", 202.50, 206.88, "p06", 14.0, "Redline 7,500 rpm (POV front)."),
    V("gear", 206.88, 209.30, "c92", 0.3, "6-speed manual (gear knob)."),
    V("rwd", 209.30, 211.08, "p07", 10.0, "Rear wheel drive (POV rear)."),
    V("berat", 211.08, 214.14, "p05", 10.8, "1,010 kg (POV front)."),
    V("agihan", 214.14, 219.50, "p07", 11.9, "50:50 (POV around the rear)."),
    V("kpc", 219.50, 222.28, "p05", 13.9, "Kinematic Posture Control (POV front)."),
    V("stabil", 222.28, 225.20, "c98", 0.3, "'lebih stabil' (rear)."),
    # exterior
    V("luar1", 430.44, 432.88, "p06", 0.0, "'Untuk bahagian luaran pula' (POV wide)."),
    V("rim1", 432.88, 435.54, "c89", 0.0, "Sport rim aftermarket from Japan (side low)."),
    V("rim2", 435.54, 437.78, "c95", 0.4, "RAYS TE37 (front wheel)."),
    V("rim3", 437.78, 439.08, "c96", 0.5, "gunmetal (rear wheel)."),
    V("rendah1", 439.08, 441.18, "c01", 0.0, "'set up lebih rendah' (rear low)."),
    V("rendah2", 441.18, 442.76, "c02", 0.3, "'nampak lebih' (rear low, exhaust)."),
    V("rendah3", 442.76, 443.82, "c96", 1.85, "'clean' (rear wheel)."),
    V("tein", 443.82, 447.06, "c82", 0.1, "TEIN suspension (stance, rear far)."),
    V("led", 447.06, 448.98, "c85", 0.6, "LED headlamps (3/4 front)."),
    V("bodykit", 448.98, 451.90, "c87", 0.4, "Front lip + side skirt (front)."),
    V("siap", 451.90, 453.68, "c10", 0.4, "'dah siap untuk kereta ni' (side)."),
    V("softtop", 453.68, 460.46, "p08", 0.0, "Soft top closed by hand (POV), then rear pan."),
    # interior
    V("seat", 789.52, 794.62, "p09", 0.0, "BRIDE Classic full bucket x2 (POV seat)."),
    V("screen", 794.62, 797.74, "c91", 0.3, "Multifunction steering + Mazda Connect."),
    V("push", 797.74, 800.78, "c90", 0.0, "Push start + 6-speed manual (BRIDE seat, console)."),
    V("boot1", 802.66, 804.70, "c97", 0.0, "Boot."),
    V("boot2", 804.70, 807.06, "p09", 4.7, "'beg weekend korang' (POV cockpit pan)."),
    V("cta1", 807.06, 809.46, "c88", 0.0, "CTA: kalau korang berminat (3/4 high)."),
    V("cta2", 809.46, 813.30, "c03", 0.4, "CTA: tekan link di bio (hero 3/4 front, bookend)."),
]

FRONT, CABIN = W + "still_front.png", W + "still_cabin.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(2.14, 3.96), font=F1, top="MAZDA", main="MX*-5*", bottom=740, width=760, top_scale=0.26, dim=0.42, enter="slam", exit=False),
    dict(win=(3.96, 6.56), font=F1, top="ROADSTER · S SPECIAL", main="MX*-5*", bottom=850, width=760, top_scale=0.20, dim=0.42, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(30.74, 35.40), kicker="Mazda MX-5 Roadster · 2023", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=33.74, to=165000, y=1330, fs=170, lab="Harga jual")],
             footer="MX-5 Roadster S Special · 2023 · grade 4.5 · 37,920 km"),
        dict(win=(46.94, 51.38), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(47.00, "Harga body", "165,000"), (47.20, "Insurans", "2,500"),
                                                     (47.40, "Road tax", "90"), (47.60, "Processing", "2,800")]),
                    dict(kind="counter", at=48.98, to=170390, y=1200, fs=180, lab="On the road",
                         sub="165,000 + 2,500 + 90 + 2,800")]),
        dict(win=(142.18, 149.68), kicker="Downpayment · 20% harga body", heading="DP *20%*", head_fs=130, ghost="DEPOSIT",
             items=[dict(kind="chip", at=145.30, text="20% × RM165,000", y=700, fs=34, solid=True),
                    dict(kind="counter", at=148.28, to=33000, y=1100, fs=180, lab="Downpayment", sub="Booking termasuk dalam DP")]),
        dict(win=(149.68, 155.50), kicker="On the road − downpayment", heading="JUMLAH *LOAN*", head_fs=120, ghost="LOAN",
             items=[dict(kind="chip", at=149.72, text="INSURANS + ROAD TAX + FEE MASUK LOAN", y=700, fs=30),
                    dict(kind="counter", at=152.36, to=137390, y=1100, fs=170, lab="Jumlah loan",
                         sub="RM170,390 − RM33,000")]),
        dict(win=(156.70, 165.64), kicker="Loan RM137,390", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=157.26, text="INTEREST 2.30%", y=520, solid=True),
                    dict(kind="ring", at=159.50, n=9, y=820, unit="TAHUN"),
                    dict(kind="counter", at=163.38, to=1535.46, y=1300, fs=170, lab="Bulanan · 9 tahun",
                         sub="RM1,535.46 sebulan"),
                    dict(kind="chip", at=164.30, text="7 TAHUN · RM1,898.93", y=1530, fs=30),
                    dict(kind="chip", at=164.90, text="5 TAHUN · RM2,553.16", y=1610, fs=30)]),
        dict(win=(171.66, 180.18), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=171.70, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="chip", at=172.86, text="RM1,535.46 × 3", y=1000, fs=34, solid=True),
                    dict(kind="counter", at=177.26, to=4606, y=1170, fs=190, lab="Gaji sebulan",
                         sub="RM1,535.46 × 3 = RM4,606"),
                    dict(kind="chip", at=179.00, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
    ],
    lowers=[
        # hook + unit
        dict(at=2.20, until=6.54, kicker="Harga jual", counter=dict(to=165000, dur=1.2), fs=150, y=1480),
        dict(at=7.76, until=9.34, kicker="Grade", big="*4.5*", fs=160),
        dict(at=9.70, until=13.46, kicker="Mileage", odometer=37920, suffix="KM", keep=True),
        dict(at=16.48, until=22.08, kicker="Warna · jarang jumpa", big="ZIRCON *SAND*", fs=130),
        dict(at=23.34, until=29.06, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=35.30, until=46.92, box="Kos on the road", box_h=460, y=1300,
             rows=[(35.40, "Insurans · NCD 55%", "RM2,500"), (40.10, "Road tax · 1.5L", "RM90"),
                   (44.46, "Processing fee", "RM2,800")]),
        dict(at=165.64, until=171.64, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        # engine
        dict(at=194.90, until=198.28, kicker="Enjin", big="SKYACTIV-G *1.5L NA*", fs=105),
        dict(at=198.30, until=200.54, kicker="Kuasa", big="*132* PS", fs=150),
        dict(at=200.56, until=202.48, kicker="Tork", big="*152* NM", fs=150),
        dict(at=204.62, until=206.86, kicker="Redline", big="*7,500* RPM", fs=140),
        dict(at=206.90, until=209.28, kicker="Gearbox", big="*6*-SPEED MANUAL", fs=110),
        dict(at=209.30, until=211.06, kicker="Pacuan", big="REAR WHEEL *DRIVE*", fs=110),
        dict(at=211.68, until=214.12, kicker="Berat", big="*1,010* KG", fs=150),
        dict(at=214.48, until=219.48, kicker="Agihan berat", big="*50:50*", fs=170),
        dict(at=219.50, until=225.18, kicker="Selekoh lebih stabil", big="KINEMATIC *POSTURE CONTROL*", fs=90),
        # exterior
        dict(at=432.88, until=439.06, kicker="Luaran · 01 · gunmetal", big="RAYS *TE37*", fs=150),
        dict(at=439.08, until=447.04, kicker="02 · Rendah & clean", big="TEIN *SUSPENSION*", fs=120),
        dict(at=447.06, until=448.96, kicker="03 · Lampu depan", big="*LED*", fs=150),
        dict(at=448.98, until=453.66, kicker="04 · Bodykit", big="FRONT LIP *+ SIDE SKIRT*", fs=100),
        dict(at=453.88, until=460.44, kicker="05 · Bumbung", big="SOFT TOP *MANUAL*", fs=120),
        # interior
        dict(at=790.60, until=794.60, kicker="Dalaman · 2 seat", big="BRIDE *CLASSIC*", fs=130),
        dict(at=794.62, until=797.72, kicker="Infotainment", big="MAZDA *CONNECT*", fs=120),
        dict(at=797.74, until=800.76, kicker="Keyless", big="PUSH *START*", fs=130),
        dict(at=802.66, until=807.04, kicker="Boot belakang", big="MUAT *BEG WEEKEND*", fs=110),
        # CTA
        dict(at=807.06, until=813.28, kicker="Mazda MX-5 Roadster", big="BERMINAT?",
             chips=[(811.40, "TEKAN LINK DI BIO", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/mx5/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)

# ---------------------------------------------------------------- sound design (user's SFX pack, Drive "Sound Effect")
# Build with --sfx /home/user/work_mx5/sfx_pp: the standard names (whoosh, thump, pop, click, riser, ding) there are the
# user's sounds (JayBendon Swoosh, Editverse MA Hit, JayBendon Pop, Editverse Small Click, AuraFX Riser, AuraFX Glass
# Shine), all peak-normalised to -1 dBFS; the extra names below are placed on every cut and section change.
SFX_GAIN = dict(whoosh=0.16, thump=0.30, pop=0.20, click=0.20, riser=0.15, ding=0.18)
SFX_LEAD = dict(swish=0.10, swoosh2=0.01, whoosh2=0.31, shortwhoosh=0.28, dreamy=0.30, flashwhoosh=0.29,
                granular=0.14, chargeswoosh=0.21, lens=0.36, inertia=1.01, metalriser=1.69, riserpre=1.05,
                thunder=0.28, scroll=0.0, glitch=0.03, shutter=0.07, camflash=0.18, digital=0.01, notif=0.02)
_SPECIAL = {   # segment start (audio time) -> section / accent sound
    2.14: [("thunder", 0.18)],                                   # hook impact
    23.34: [("granular", 0.24)],                                 # into the question
    191.82: [("inertia", 0.22)],                                 # engine section
    430.44: [("dreamy", 0.26), ("camflash", 0.16)],              # exterior section
    432.88: [("lens", 0.26)],                                    # focus on the TE37
    435.54: [("shutter", 0.26)], 437.78: [("shutter", 0.22)],    # rim snaps
    443.82: [("chargeswoosh", 0.20)],                            # TEIN
    453.68: [("swoosh2", 0.20)],                                 # soft top
    789.52: [("flashwhoosh", 0.26)],                             # interior section
    794.62: [("notif", 0.20)],                                   # Mazda Connect
    797.74: [("digital", 0.22)],                                 # push start
    807.06: [("metalriser", 0.20)],                              # build into the CTA
}
_ROT = [("whoosh", 0.14), ("swish", 0.20), ("swoosh2", 0.13), ("whoosh2", 0.16)]
SFX_EVENTS = []
for _i, _s in enumerate(SEGMENTS[1:], 1):
    _a = _s["a"][0]
    if _a in _SPECIAL:
        SFX_EVENTS += [(_a, n, g) for n, g in _SPECIAL[_a]]
    elif not _s["why"].startswith("Card"):                       # plain cut (cards bring their own flash + whoosh)
        n, g = _ROT[_i % len(_ROT)]
        SFX_EVENTS.append((_a, n, g))
SFX_EVENTS += [(2.14, "thunder", 0.18),                         # first segment
               (9.70, "scroll", 0.16),                           # odometer rolls
               (16.48, "ding", 0.20),                            # Zircon Sand shine
               (204.62, "riserpre", 0.16),                       # rev up into the 7,500 rpm
               (219.50, "glitch", 0.14)]                         # Kinematic Posture Control (tech)
SFX_EVENTS = list(dict.fromkeys(SFX_EVENTS))
