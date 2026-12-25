"""Toyota Vellfire Z Premier (moonroof) fully loaded JBL 2025, white, black interior, unregistered, 33 km, grade 6A
— POJI PADU (showroom theme, flat Formula1 titles), voiceover only.
Audio = vo_df.wav: Drive "Voiceover/Jalan 1-48G 23.m4a" (237 s, retakes) -> DeepFilterNet3.
Takes used: intro 1.38-11.12 (drops "Guys, hari ni kita ada sebuah unit"), question 12.28-17.20, maths 18.22-35.70,
loan take 3 58.54-83.96 (+1.1 s silent hold on the salary card), exterior 105.24-130.48 (one take: Modelista,
Illumination Blade, 19-inch piano black, universal step), interior 144.26-156.42, safety take 3 192.86-202.70,
CTA take 4 226.50-235.84.
Numbers (as the user's poster; road tax RM780 kept, engine not confirmed): OTR 363,000 + 4,800 + 780 + 2,800 =
RM371,380; full loan, no DP; 2.3% flat: 9 yrs RM4,150.52, 7 yrs RM5,133.00, 5 yrs RM6,901.48;
salary 4,150.52 x 3 = RM12,451 (VO "RM12,000 lebih").
Whisper fixes: "Tambah sekali" = Pertama sekali, "Rocktax" = road tax, "spawring" = sport rim, "bambu ... kurang
bahasan tak" = bampar hadapan korang perasan tak, "di bagi saya" = di bio saya.
"""
R = "/home/user/drive_dl/vfw/raw/"
W = "/home/user/work_vw/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [3232, 3233, 3234, 3236, 3237, 3238, 3239, 3240, 3241, 3242, 3243, 3245, 3246, 3247, 3248, 3249, 3251,
            3252, 3254, 3255, 3256, 3257, 3259, 3260, 3261, 3262]}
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


def V(id, a0, a1, src, v, why, s=1.04, s2=1.10, c=CC, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=K(v, s, c, s2, a1 - a0), why=why, **kw)


CARD = "b59"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook + unit
    V("hookA", 1.38, 3.90, "b36", 0.0, "'Toyota Vellfire Z Premier fully loaded JBL' — 3/4 front, title behind the car.", 1.04, 1.12),
    V("hookB", 3.90, 5.58, "b37", 0.2, "'tahun 2025' — front, title settles and exits."),
    V("grade1", 5.58, 6.66, "b40", 0.2, "'Unit ni datang dengan' (rear 3/4)."),
    V("grade2", 6.66, 8.08, "b34", 0.3, "'grade 6A dan' (3/4 front)."),
    V("mile1", 8.08, 9.30, "b54", 0.1, "'mileage baru' (meter)."),
    V("mile2", 9.30, 10.60, "b48", 0.0, "'33 km' over the odometer."),
    V("mile3", 10.60, 11.12, "b42", 0.0, "'sahaja' (wheel)."),
    V("soalan", 12.28, 17.20, "b59", 2.0, "Question: gaji berapa layak? Jom kira (POV front)."),
    # maths
    V("harga", 18.22, 22.52, CARD, 0.0, "Card: body price RM363,000."),
    V("kos1", 22.52, 27.10, "b61", 0.5, "Ledger: insurance (POV rear)."),
    V("kos2", 27.10, 28.90, "b41", 0.0, "Ledger: road tax RM780 (rear)."),
    V("kos3", 28.90, 31.48, "b61", 6.0, "Ledger: processing fee (POV rear)."),
    V("otr", 31.48, 35.70, CARD, 0.0, "Card: OTR RM371,380."),
    V("tanpadp", 58.54, 62.34, CARD, 0.0, "Card: full loan, no downpayment (take 3)."),
    V("bulanan", 62.34, 72.70, CARD, 0.0, "Card: loan RM371,380, 2.3%, 9 yrs RM4,150.52 (+ 7/5 yr chips)."),
    V("rule", 74.04, 80.04, "b61", 12.0, "'Rules paling simple ... darab 3' (POV rear)."),
    V("gaji", 80.04, 83.96, CARD, 0.0, "Card: x3, salary RM12,451."),
    V("hold", 83.96, 85.10, CARD, 0.0, "Card hold: 1.1 s on the answer (pause, music only).", cut_pauses=False),
    # exterior
    V("luar", 105.24, 107.52, "b59", 8.0, "'Untuk bahagian luaran, Toyota Vellfire ni datang dengan' (POV front)."),
    V("mod", 107.52, 109.18, "b38", 0.0, "'body kit Modelista original' (front lower close)."),
    V("depan", 109.18, 110.28, "b37", 0.0, "'Bahagian hadapan'."),
    V("tepi", 110.28, 110.96, "b40", 1.5, "'bahagian tepi'."),
    V("belakang", 110.96, 112.20, "b33", 0.0, "'dan juga bahagian belakang' (rear spoiler)."),
    V("bampar", 112.20, 113.86, "b59", 14.0, "'Untuk bampar hadapan korang perasan tak' (POV front)."),
    V("led", 113.86, 116.24, "b60", 0.0, "'lampu LED berwarna biru' (hand on the blue LED)."),
    V("blade1", 116.24, 118.20, "b34", 0.0, "'iaitu Illumination Blade' (3/4 front)."),
    V("blade2", 118.20, 119.52, "b60", 2.25, "'original daripada Japan' (LED close)."),
    V("rim1", 119.74, 121.24, "b42", 0.5, "'Untuk sport rim pula, dia datang dengan' (wheel)."),
    V("rim2", 121.24, 123.32, "b39", 0.0, "'sport rim berukuran 19 inci' (wheel)."),
    V("piano", 123.32, 124.74, "b42", 0.3, "'berwarna piano black' (wheel punch-in).", 1.35, 1.42),
    V("step1", 125.10, 127.04, "b57", 0.0, "'Dan unit ini datang juga dengan side step' (door)."),
    V("step2", 127.04, 130.48, "b62", 0.0, "'universal original untuk senang naik ke atas' (POV into the cabin)."),
    # interior
    V("dalam1", 144.26, 146.68, "b43", 0.0, "'Kemudian untuk bahagian dalam pula, dia datang dengan' (captain seats)."),
    V("hitam", 146.68, 148.38, "b46", 0.0, "'interior berwarna hitam' (dashboard)."),
    V("pilot", 148.38, 150.08, "b62", 3.6, "'pilot seat dan juga' (POV cabin)."),
    V("leather", 150.08, 151.16, "b56", 0.5, "'full leather seat' (front seat)."),
    V("moon", 151.16, 151.90, "b45", 0.0, "'Ada moonroof' (roof)."),
    V("roofmon", 151.90, 152.58, "b47", 0.5, "'ada roof monitor'."),
    V("jbl1", 152.58, 154.66, "b51", 0.0, "'dan ada sound system JBL' (speaker)."),
    V("jbl2", 154.66, 156.42, "b62", 5.6, "'Total ada 15 speaker' (POV cabin)."),
    # safety
    V("safety", 192.86, 195.44, "b61", 18.0, "'Untuk safety features pula, unit ini datang dengan' (POV rear)."),
    V("hud", 195.44, 196.34, "b49", 0.2, "Head-up display."),
    V("dim", 196.34, 197.68, "b52", 0.3, "Digital inner mirror."),
    V("bsm", 197.68, 198.54, "b33", 1.3, "Blind spot monitoring (rear corner)."),
    V("park1", 198.54, 201.28, "b55", 0.0, "'paling penting sekali, unit ini ada auto parking' (screen)."),
    V("park2", 201.28, 202.70, "b41", 0.4, "'untuk senang korang parking' (rear)."),
    # CTA
    V("cta1", 226.50, 228.24, "b59", 0.0, "'Jadi andai kata korang berminat dengan' (POV front)."),
    V("cta2", 228.24, 230.24, "b34", 0.0, "'Toyota Vellfire yang mileage baru' (3/4 front)."),
    V("cta3", 230.24, 231.54, "b48", 0.0, "'33 km' (odometer)."),
    V("cta4", 231.54, 233.24, "b37", 0.2, "'dan grade 6A ni' (front)."),
    V("cta5", 233.24, 235.84, "b36", 0.1, "'korang boleh saja tekan link yang ada di bio saya' (hero 3/4 front, bookend)."),
]

FRONT = W + "still_front.png"
F1 = W + "Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.38, 3.90), font=F1, top="TOYOTA · Z PREMIER", main="VELLFIRE", bottom=800, width=1000, top_scale=0.24, dim=0.40, enter="slam", exit=False),
    dict(win=(3.90, 5.58), font=F1, top="FULLY LOADED · JBL · 2025", main="VELLFIRE", bottom=600, width=1000, top_scale=0.22, dim=0.40, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(18.22, 22.52), kicker="Toyota Vellfire Z Premier · 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=20.20, to=363000, y=1330, fs=170, lab="Harga jual")],
             footer="Vellfire Z Premier · belum register · grade 6A · 33 km"),
        dict(win=(31.48, 35.70), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(31.52, "Harga body", "363,000"), (31.72, "Insurans", "4,800"),
                                                     (31.92, "Road tax", "780"), (32.12, "Processing", "2,800")]),
                    dict(kind="counter", at=33.24, to=371380, y=1200, fs=180, lab="On the road",
                         sub="363,000 + 4,800 + 780 + 2,800")]),
        dict(win=(58.54, 62.34), kicker="Full loan", heading="TANPA *DP*", head_fs=130, ghost="FULL LOAN",
             items=[dict(kind="chip", at=60.24, text="FULL LOAN", y=760, fs=46, solid=True),
                    dict(kind="text", at=61.08, text="Downpayment", y=1000, fs=44),
                    dict(kind="text", at=61.60, text="RM0", y=1150, fs=150, bold=True, accent=True)]),
        dict(win=(62.34, 72.70), kicker="Loan RM371,380", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=63.48, text="LOAN RM371,380", y=520, fs=34),
                    dict(kind="chip", at=66.68, text="INTEREST 2.30%", y=610, solid=True),
                    dict(kind="ring", at=68.28, n=9, y=860, unit="TAHUN"),
                    dict(kind="counter", at=70.84, to=4150.52, y=1300, fs=150, lab="Bulanan · 9 tahun", dec=2,
                         sub="Loan 9 tahun · 2.30%"),
                    dict(kind="chip", at=71.88, text="7 TAHUN · RM5,133.00", y=1530, fs=30),
                    dict(kind="chip", at=72.30, text="5 TAHUN · RM6,901.48", y=1610, fs=30)]),
        dict(win=(80.04, 85.10), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=80.08, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="chip", at=80.72, text="RM4,150.52 × 3", y=905, fs=34, solid=True),
                    dict(kind="counter", at=82.62, to=12451, y=1220, fs=190, lab="Gaji sebulan", dur=0.9,
                         sub="RM4,150.52 × 3 = RM12,451"),
                    dict(kind="chip", at=83.80, text="KORANG LAYAK? KOMEN ↓", y=1480, solid=True)]),
    ],
    lowers=[
        # hook + unit
        dict(at=1.45, until=5.56, kicker="Harga jual", counter=dict(to=363000, dur=1.2), fs=150, y=1480),
        dict(at=6.66, until=8.06, kicker="Grade auction · belum register", big="*6A*", fs=170),
        dict(at=8.52, until=11.10, kicker="Mileage", odometer=33, suffix="KM", keep=True),
        dict(at=12.28, until=17.18, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=22.40, until=31.46, box="Kos on the road", box_h=460, y=1300,
             rows=[(22.52, "Insurans · NCD 55%", "RM4,800"), (27.10, "Road tax", "RM780"),
                   (29.46, "Processing fee", "RM2,800")]),
        dict(at=74.04, until=80.02, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        # exterior
        dict(at=107.52, until=109.16, kicker="Body kit · original", big="*MODELISTA*", fs=140),
        dict(at=109.18, until=110.26, kicker="Modelista · 01", big="*DEPAN*", fs=140),
        dict(at=110.28, until=110.94, kicker="Modelista · 02", big="*TEPI*", fs=140),
        dict(at=110.96, until=112.18, kicker="Modelista · 03", big="*BELAKANG*", fs=140),
        dict(at=113.86, until=116.22, kicker="Bampar depan", big="LED *BIRU*", fs=140),
        dict(at=116.24, until=119.50, kicker="Original dari Jepun", big="ILLUMINATION *BLADE*", fs=100),
        dict(at=121.24, until=124.72, kicker="Sport rim · piano black", big="*19* INCI", fs=160),
        dict(at=126.58, until=130.46, kicker="Side step original", big="UNIVERSAL *STEP*", fs=120),
        # interior
        dict(at=146.68, until=148.36, kicker="Dalaman", big="INTERIOR *HITAM*", fs=120),
        dict(at=148.66, until=150.06, kicker="Kerusi", big="PILOT *SEAT*", fs=140),
        dict(at=150.08, until=151.14, kicker="Kerusi", big="FULL *LEATHER*", fs=130),
        dict(at=151.16, until=151.88, kicker="Bumbung", big="*MOONROOF*", fs=140),
        dict(at=151.90, until=152.56, kicker="Penumpang belakang", big="ROOF *MONITOR*", fs=130),
        dict(at=152.58, until=154.64, kicker="Sound system", big="*JBL*", fs=170),
        dict(at=154.66, until=156.40, kicker="JBL premium", big="*15* SPEAKER", fs=150),
        # safety
        dict(at=195.44, until=196.32, kicker="Head-up display", big="*HUD*", fs=160),
        dict(at=196.34, until=197.66, kicker="Cermin", big="DIGITAL *MIRROR*", fs=120),
        dict(at=197.68, until=198.52, kicker="Keselamatan", big="BLIND *SPOT*", fs=140),
        dict(at=198.74, until=202.68, kicker="Paling penting", big="AUTO *PARKING*", fs=130),
        # CTA
        dict(at=226.50, until=235.82, kicker="Vellfire Z Premier · 33 km · grade 6A", big="BERMINAT?",
             chips=[(234.20, "TEKAN LINK DI BIO", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/vfw/dl/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)

# ---------------------------------------------------------------- sound design (user's SFX pack -> /home/user/work_vw/sfx_pp)
SFX_GAIN = dict(whoosh=0.16, thump=0.30, pop=0.20, click=0.20, riser=0.15, ding=0.18)
SFX_LEAD = dict(swish=0.10, swoosh2=0.01, whoosh2=0.31, shortwhoosh=0.28, dreamy=0.30, flashwhoosh=0.29,
                granular=0.14, chargeswoosh=0.21, lens=0.36, inertia=1.01, metalriser=1.69,
                thunder=0.28, scroll=0.0, glitch=0.03, shutter=0.07, camflash=0.18, digital=0.01, notif=0.02)
_SPECIAL = {
    1.38: [("thunder", 0.18)],                                   # hook impact
    12.28: [("granular", 0.22)],                                 # the question
    105.24: [("dreamy", 0.24), ("camflash", 0.14)],              # exterior
    113.86: [("glitch", 0.14)],                                  # blue LED
    121.24: [("lens", 0.24)],                                    # 19-inch rim
    123.32: [("shutter", 0.22)],                                 # piano black snap
    125.10: [("swoosh2", 0.20)],                                 # side step
    144.26: [("flashwhoosh", 0.24)],                             # interior
    152.58: [("notif", 0.18)],                                   # JBL
    192.86: [("chargeswoosh", 0.20)],                            # safety
    195.44: [("digital", 0.20)],                                 # HUD
    198.54: [("inertia", 0.18)],                                 # auto parking
    226.50: [("metalriser", 0.18)],                              # build into the CTA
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
SFX_EVENTS += [(1.38, "thunder", 0.18),
               (6.66, "ding", 0.20),                             # grade 6A shine
               (8.52, "scroll", 0.16),                           # odometer rolls
               (116.24, "ding", 0.16),                           # Illumination Blade
               (82.62, "cash", 0.16)]                            # the salary answer
SFX_EVENTS = list(dict.fromkeys(SFX_EVENTS))
