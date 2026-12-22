"""Toyota Vellfire Z Premier 2.4 Turbo 2025 (Precious Metal 1L5, brown interior, grade 6A, 6,766 km, one owner)
— POJI PADU (showroom theme, flat Formula1 titles), voiceover only.
Audio = vo_fix.wav: Drive "Voiceover/Platinum Lake PV20 2.m4a" (647.6 s, many retakes) -> DeepFilterNet3, with the
misread "RM11,000 lebih sahaja" (74.74-77.0) muted: the GAJI LAYAK card shows the real answer RM12,012 instead.
Takes used: hook 94.60-101.54 ("Di Jepun, engine turbo ni cuma ada pada Vellfire ... Alphard tak akan ada turbo",
flash-forward), intro 0.00-12.60, question 14.90-20.60, maths 21.68-76.24 (one take), engine 190.82-200.64 +
suspension 208.10-217.64 (last full take; its second "di Jepun" line dropped, the hook already says it), exterior
343.08-362.56, interior 552.60-573.72 (the take with moonroof + 14"/12.1"), CTA 629.90-646.20.
Numbers (road tax 2,393 cc = RM380 + RM393 = RM773): OTR 350,000 + 4,700 + 773 + 2,800 = RM358,273; full loan, no DP;
2.3% flat: 9 yrs RM4,004.03, 7 yrs RM4,951.84, 5 yrs RM6,657.91; salary 4,004.03 x 3 = RM12,012.
Mileage: meter in IMG_3189 = 6,766 km (auction sheet 6,747 km); VO "6,700 lebih".
"""
R = "/home/user/drive_dl/vf/raw/"
W = "/home/user/work_vf/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [3174, 3177, 3178, 3179, 3180, 3183, 3184, 3186, 3187, 3188, 3189, 3190, 3191, 3192, 3193, 3194, 3195,
            3196, 3197, 3198, 3199, 3200, 3203, 3204]}
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo_fix.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.24
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def V(id, a0, a1, src, v, why, s=1.04, s2=1.10, c=CC, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=K(v, s, c, s2, a1 - a0), why=why, **kw)


CARD = "b97"     # footage under full-screen cards is never seen
SEGMENTS = [
    # hook (flash-forward)
    V("hookA", 94.60, 98.98, "b74", 0.0, "'Di Jepun, engine turbo ni cuma ada pada Vellfire' — front low, title behind the car.", 1.04, 1.12),
    V("hookB", 98.98, 101.54, "b04", 0.5, "'Alphard tak akan ada datang dengan turbo' — front, lights on, title exits."),
    # unit
    V("intro1", 0.00, 3.20, "b77", 0.2, "'Guys, hari ni kita ada sebuah unit Toyota Vellfire' (3/4 front)."),
    V("intro2", 3.20, 5.56, "b03", 0.2, "'Z Premier tahun 2025' (3/4 front, other side)."),
    V("grade1", 5.56, 6.60, "b78", 0.3, "'Unit ni datang dengan'."),
    V("grade2", 6.60, 7.66, "b87", 0.6, "'grade 6A' over the auction sheet."),
    V("mile1", 7.66, 9.56, "b89", 0.0, "Mileage over the meter (6,766 km)."),
    V("mile2", 9.56, 12.60, "b00", 0.3, "'6,700 lebih km sahaja' (POV)."),
    V("soalan", 14.90, 20.60, "b00", 3.8, "Question: gaji berapa layak? Jom kira (POV)."),
    # maths
    V("harga", 21.68, 26.00, CARD, 0.0, "Card: body price RM350,000."),
    V("kos1", 26.00, 30.48, "b97", 0.5, "Ledger: insurance (POV rear)."),
    V("kos2", 30.48, 32.90, "b95", 0.0, "Ledger: road tax 2.4L RM773 (rear)."),
    V("kos3", 32.90, 35.00, "b96", 0.0, "(rear close)."),
    V("kos4", 35.00, 38.10, "b97", 9.0, "Ledger: processing fee (POV rear)."),
    V("otr", 38.16, 42.60, CARD, 0.0, "Card: OTR RM358,273."),
    V("tanpadp", 44.94, 52.40, CARD, 0.0, "Card: full loan 9 yrs, no downpayment."),
    V("bulanan", 52.40, 62.60, CARD, 0.0, "Card: loan RM358,273, 2.3%, 9 yrs RM4,004.03 (+ 7/5 yr chips)."),
    V("rule", 65.68, 70.76, "b97", 13.0, "'Rules paling simple ... 1/3 gaji' (POV rear)."),
    V("gaji", 70.76, 74.74, CARD, 0.0, "Card: x3, salary RM12,012 (misread 'RM11,000 lebih' muted)."),
    V("hold", 74.74, 76.24, CARD, 0.0, "Card hold: 1.5 s on the answer (muted audio, music only).", cut_pauses=False),
    # engine
    V("enjin", 190.82, 200.64, CARD, 0.0, "Card: 2.4 turbo, 279 PS, 430 Nm, 8-speed."),
    V("susp1", 208.10, 210.32, "b94", 0.0, "'Suspension Vellfire pula' (rear 3/4)."),
    V("susp2", 210.32, 212.42, "b96", 0.0, "'ditala sporty' (rear close)."),
    V("susp3", 212.42, 214.70, "b95", 0.0, "'MPV ni walaupun dia besar' (rear)."),
    V("susp4", 214.70, 217.64, "b04", 0.3, "'rasa tegap atas jalan raya' (front, lights on)."),
    # exterior
    V("luar1", 343.08, 345.66, "b78", 0.0, "'Untuk bahagian luaran, Toyota Vellfire'."),
    V("rim1", 345.66, 347.48, "b74", 2.55, "'wajib datang dengan sport rim' (sweep to the wheel)."),
    V("rim2", 347.48, 349.42, "b80", 0.5, "'original 19 inch' (wheel)."),
    V("rim3", 349.42, 352.62, "b97", 6.0, "'Berbanding Alphard 18 inch sahaja' (POV)."),
    V("muka1", 352.86, 354.94, "b79", 0.0, "'Muka hadapan Vellfire' (grille close)."),
    V("muka2", 354.94, 357.60, "b03", 0.0, "'nampak lebih garang berbanding Alphard' (3/4 front)."),
    V("door", 357.92, 359.70, "b98", 0.0, "'2 power door' (power back door opening)."),
    V("step", 359.70, 361.28, "b84", 0.1, "'side step' (universal step)."),
    V("step2", 361.28, 362.56, "b00", 0.0, "'untuk kedua-dua belah' (POV)."),
    # interior
    V("dalam1", 552.60, 554.54, "b83", 0.0, "'Masuk pula ke bahagian dalaman' (captain seats)."),
    V("dalam2", 554.54, 556.30, "b87", 0.1, "'interior berwarna' (sheet over the brown leather)."),
    V("brown", 556.30, 557.66, "b83", 1.0, "'brown' (seat leather punch-in).", 1.35, 1.42, (0.45, 0.62)),
    V("pilot", 557.66, 559.46, "b86", 0.0, "'full leather seat dan pilot seat'."),
    V("moon", 559.46, 560.90, "b83", 0.6, "'moon roof' (top of the cabin shot).", 1.55, 1.62, (0.5, 0.2)),
    V("scr14a", 560.90, 562.70, "b88", 0.0, "'screen infotainment' (14 in)."),
    V("scr14b", 562.70, 565.90, "b92", 0.0, "'14 inch di bahagian depan' (screen)."),
    V("scr12a", 565.90, 568.10, "b99", 0.0, "'screen bahagian penumpang' (roof monitor)."),
    V("scr12b", 568.10, 569.98, "b86", 0.55, "'12.1 inch' (rear cabin, monitor).", 1.35, 1.42, (0.5, 0.25)),
    V("cam360", 569.98, 571.34, "b93", 0.0, "360 camera."),
    V("mirror", 571.34, 572.44, "b91", 0.0, "Digital inner mirror."),
    V("hud", 572.44, 573.72, "b90", 0.0, "Head-up display."),
    # CTA
    V("cta1", 629.90, 633.43, "b74", 0.0, "'Jadi andai kata korang berminat dengan Toyota Vellfire' (hero front, bookend)."),
    V("cta2", 633.43, 636.60, "b77", 0.0, "'Z Premier' (3/4 front)."),
    V("cta3", 638.00, 640.60, "b03", 0.0, "'berwarna Precious Metal ni' (3/4 front)."),
    V("cta4", 640.60, 643.60, "b00", 0.0, "'korang boleh sahaja' (POV)."),
    V("cta5", 643.60, 646.20, "b04", 0.6, "'tekan link' (front, lights on)."),
]

FRONT, GRILLE = W + "still_front.png", W + "still_grille.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(94.60, 98.98), font=F1, top="TOYOTA · Z PREMIER", main="VELLFIRE", bottom=800, width=1000, top_scale=0.24, dim=0.40, enter="slam", exit=False),
    dict(win=(98.98, 101.54), font=F1, top="2.4 TURBO · 2025", main="VELLFIRE", bottom=590, width=1000, top_scale=0.24, dim=0.40, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(21.68, 26.00), kicker="Toyota Vellfire Z Premier · 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=24.20, to=350000, y=1330, fs=170, lab="Harga jual")],
             footer="Vellfire Z Premier 2.4 turbo · grade 6A · 6,766 km · one owner"),
        dict(win=(38.16, 42.60), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(38.20, "Harga body", "350,000"), (38.40, "Insurans", "4,700"),
                                                     (38.60, "Road tax", "773"), (38.80, "Processing", "2,800")]),
                    dict(kind="counter", at=40.16, to=358273, y=1200, fs=180, lab="On the road",
                         sub="350,000 + 4,700 + 773 + 2,800")]),
        dict(win=(44.94, 52.40), kicker="Full loan · 9 tahun", heading="TANPA *DP*", head_fs=130, ghost="FULL LOAN",
             items=[dict(kind="ring", at=47.82, n=9, y=760, unit="TAHUN"),
                    dict(kind="chip", at=49.06, text="FULL LOAN", y=1060, fs=40, solid=True),
                    dict(kind="text", at=50.92, text="Downpayment", y=1230, fs=44),
                    dict(kind="text", at=51.52, text="RM0", y=1360, fs=150, bold=True, accent=True)]),
        dict(win=(52.40, 62.60), kicker="Loan RM358,273", heading="ANSURAN", head_fs=130, ghost="BULAN",
             items=[dict(kind="chip", at=53.92, text="LOAN RM358,273", y=520, fs=34),
                    dict(kind="chip", at=57.44, text="INTEREST 2.30%", y=610, solid=True),
                    dict(kind="ring", at=58.68, n=9, y=860, unit="TAHUN"),
                    dict(kind="counter", at=60.54, to=4004.03, y=1300, fs=170, lab="Bulanan · 9 tahun",
                         sub="RM4,004.03 sebulan"),
                    dict(kind="chip", at=61.30, text="7 TAHUN · RM4,951.84", y=1530, fs=30),
                    dict(kind="chip", at=61.80, text="5 TAHUN · RM6,657.91", y=1610, fs=30)]),
        dict(win=(70.76, 76.24), kicker="Jawapan · loan 9 tahun", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="fraction", at=70.80, frac=1 / 3, text="1/3", unit="ANSURAN", y=720),
                    dict(kind="chip", at=71.84, text="RM4,004.03 × 3", y=1000, fs=34, solid=True),
                    dict(kind="counter", at=73.80, to=12012, y=1170, fs=190, lab="Gaji sebulan", dur=0.9,
                         sub="RM4,004.03 × 3 = RM12,012"),
                    dict(kind="chip", at=75.00, text="KORANG LAYAK? KOMEN ↓", y=1440, solid=True)]),
        dict(win=(190.82, 200.64), kicker="Toyota Vellfire Z Premier", heading="ENJIN *TURBO*", head_fs=120, ghost="TURBO",
             photo=GRILLE, box=(90, 450, 900, 520),
             items=[dict(kind="tiles", y=1030, tiles=[(192.96, "Enjin turbo", "2.4L"), (194.98, "Kuasa · PS", "279"),
                                                      (196.56, "Tork · Nm", "430"), (199.62, "Gearbox", "8-SPEED")]),
                    dict(kind="chip", at=199.90, text="DI JEPUN · VELLFIRE SAHAJA", y=1490, fs=30, solid=True)],
             footer="T24A-FTS · 2,393 cc · Direct Shift-8AT"),
    ],
    lowers=[
        # hook + unit
        dict(at=99.10, until=101.52, kicker="Enjin turbo ni", big="ALPHARD *TAK DAPAT*", fs=110, y=1480),
        dict(at=0.30, until=5.54, kicker="Harga jual", counter=dict(to=350000, dur=1.2), fs=150, y=1480),
        dict(at=5.60, until=7.64, kicker="Grade auction · hampir baru", big="*6A*", fs=170),
        dict(at=7.98, until=12.58, kicker="Mileage original", odometer=6766, suffix="KM", keep=True),
        dict(at=14.90, until=20.58, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, thump=True),
        # maths
        dict(at=25.90, until=38.08, box="Kos on the road", box_h=460, y=1300,
             rows=[(26.00, "Insurans · NCD 55%", "RM4,700"), (30.48, "Road tax · 2.4L", "RM773"),
                   (35.54, "Processing fee", "RM2,800")]),
        dict(at=65.68, until=70.74, kicker="Rule paling simple", big="MAKS *1/3 GAJI*", fs=130),
        # engine
        dict(at=208.10, until=212.40, kicker="Suspension Vellfire", big="TALAAN *SPORTY*", fs=130),
        dict(at=212.42, until=217.62, kicker="Walaupun MPV besar", big="RASA *TEGAP*", fs=140),
        # exterior
        dict(at=345.66, until=349.40, kicker="Luaran · 01 · rim original", big="*19* INCI", fs=160),
        dict(at=349.42, until=352.60, kicker="Alphard cuma", big="*18* INCI", fs=150),
        dict(at=352.86, until=357.58, kicker="02 · Muka depan", big="LEBIH *GARANG*", fs=130),
        dict(at=357.96, until=359.68, kicker="03", big="POWER *DOOR*", fs=130),
        dict(at=360.74, until=362.54, kicker="04 · Kedua-dua belah", big="SIDE *STEP*", fs=140),
        # interior
        dict(at=556.12, until=557.64, kicker="Dalaman", big="INTERIOR *BROWN*", fs=120),
        dict(at=557.66, until=559.44, kicker="Full leather", big="PILOT *SEAT*", fs=140),
        dict(at=559.46, until=560.88, kicker="Bumbung", big="*MOONROOF*", fs=140),
        dict(at=562.70, until=565.88, kicker="Skrin depan", big="*14* INCI", fs=160),
        dict(at=565.90, until=569.96, kicker="Skrin penumpang belakang", big="*12.1* INCI", fs=150),
        dict(at=569.98, until=571.34, kicker="Kamera", big="*360°*", fs=160),
        dict(at=571.36, until=572.42, kicker="Cermin", big="DIGITAL *MIRROR*", fs=120),
        dict(at=572.44, until=573.70, kicker="Head-up display", big="*HUD*", fs=160),
        # CTA
        dict(at=629.90, until=646.18, kicker="Vellfire Z Premier · grade 6A", big="BERMINAT?",
             chips=[(644.40, "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/mx5/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)

# ---------------------------------------------------------------- sound design (user's SFX pack -> /home/user/work_mx5/sfx_pp)
SFX_GAIN = dict(whoosh=0.16, thump=0.30, pop=0.20, click=0.20, riser=0.15, ding=0.18)
SFX_LEAD = dict(swish=0.10, swoosh2=0.01, whoosh2=0.31, shortwhoosh=0.28, dreamy=0.30, flashwhoosh=0.29,
                granular=0.14, chargeswoosh=0.21, lens=0.36, inertia=1.01, metalriser=1.69, riserpre=1.05,
                thunder=0.28, scroll=0.0, glitch=0.03, shutter=0.07, camflash=0.18, digital=0.01, notif=0.02)
_SPECIAL = {
    94.60: [("thunder", 0.18)],                                  # hook impact
    14.90: [("granular", 0.22)],                                 # the question
    208.10: [("chargeswoosh", 0.20)],                            # suspension
    343.08: [("dreamy", 0.24), ("camflash", 0.14)],              # exterior
    347.48: [("lens", 0.24)],                                    # 19-inch rim
    357.92: [("swoosh2", 0.20)],                                 # power door
    552.60: [("flashwhoosh", 0.24)],                             # interior
    562.70: [("notif", 0.18)],                                   # 14-inch screen
    569.98: [("shutter", 0.22)],                                 # 360 camera
    571.36: [("digital", 0.20)],                                 # digital mirror
    629.90: [("metalriser", 0.18)],                              # build into the CTA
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
SFX_EVENTS += [(94.60, "thunder", 0.18),
               (6.64, "ding", 0.20),                             # grade 6A shine
               (7.98, "scroll", 0.16),                           # odometer rolls
               (192.66, "inertia", 0.20),                        # turbo
               (73.80, "cash", 0.16)]                            # the salary answer
SFX_EVENTS = list(dict.fromkeys(SFX_EVENTS))
