"""Toyota Alphard Z 2025 (unit 4: grade 5A, 6,000+ km, Modelista) — POJI PADU + REFERENCE TECHNIQUES (trial).
User: study 3 reference TikToks (real-estate tours) "dengan mata dan telinga", implement their video skills but keep
poji padu, the user's font (Formula1-Bold) and the raw footage. Trial preview only.

Techniques taken (kinetic_fx.py): word-by-word kinetic typography synced to speech, mixed sizes, BEHIND the presenter
(u2net_human_seg mask); a word painted in perspective on the ground; radial zoom-blur speed transitions between B-roll.
Kept from poji padu: night-showroom cards (counter / tiles / loan ring / checklist), ledger box, hook title behind the
car (BiRefNet), lower-thirds on B-roll, champagne accent, studio voice, original colour, music at its own tempo.

Audio = presenter's own on-camera take IMG_2262 (108 s; lip sync needed for the behind-presenter words) ->
DeepFilterNet3 -> studio. The separate voiceover "Prife International.m4a" (same script) is NOT used.
Retakes removed: "Total up semua (on the road) menjadi" x3 (kept the last), "Jadi inilah gaji yang selayaknya untuk" x2.
Exact totals (user rule): 296,000 + 4,100 + 840 + 2,800 = RM303,740 (said "303,000"); RM3,300 x 3 = RM9,900 (estimate).
Whisper fixes: "cedil" = NCD, "Rock Tax" = road tax, "RM6,000" mileage = 6,000 km, "di bayu" = di bio.
"""
R = "/home/user/drive_dl/Raw Video 14/"
W = "/home/user/work14/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in [2233, 2234, 2235, 2236, 2237, 2238, 2239, 2242, 2243, 2244,
                                                           2245, 2246, 2247, 2248, 2254, 2255]}
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "a48k_df.wav"
VOICE = "studio"
RENTAK = dict(bpm="auto")
GAP_MIN, GAP_PAD = 0.20, 0.05
GRAPHICS, KEYPOINTS = [], []

WIDE, MID = (0.38, 0.58), (0.30, 0.58)          # presenter framings (source-normalised zoom centres)
def K(v, s=1.06, c=(0.5, 0.5), s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])
def P(id, a0, a1, keys, why):                    # presenter (IMG_2262, video = audio time)
    return dict(id=id, a=(a0, a1), keys=keys, why=why)
def B(id, a0, a1, src, v, why, s=1.04, s2=1.12):  # B-roll
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=K(v, s, (0.5, 0.5), s2, a1 - a0), why=why)

SEGMENTS = [
    # hook
    B("hookA", 10.84, 11.96, "b33", 0.1, "'Berapakah gaji yang layak' over the front 3/4 (title behind the car)."),
    P("hookB", 11.96, 13.42, K(11.96, 1.70, MID, 1.78, 1.5), "'untuk memiliki Alphard Z ni?' (kinetic words behind him)."),
    # car
    P("intro", 0.00, 4.14, K(0.0, 1.15, WIDE, 1.22, 4.1), "Unit Toyota Alphard Z fully loaded 2025 (+ floor text)."),
    P("grade", 4.14, 9.78, K(4.14, 1.22, WIDE, 1.30, 5.6), "Grade 5A, mileage 6,000+ km."),
    # maths
    P("jom", 13.66, 15.28, K(13.66, 1.70, MID, 1.78, 1.6), "Jom kira-kira."),
    P("harga", 16.12, 21.54, K(16.12, 1.70, MID), "Body price (card)."),
    P("kos", 21.54, 32.04, K(21.54, 1.45, MID, 1.55, 10.5), "Insurance, road tax 2.5, processing fee (ledger box)."),
    P("total", 37.40, 42.70, K(37.40, 1.70, MID), "Last take of 'Total up semua on the road menjadi...' (card)."),
    P("loan", 44.84, 53.70, K(44.84, 1.70, MID), "9-year full loan, no DP, ~RM3,300, 2.3% (card)."),
    P("rule", 56.16, 63.18, K(56.16, 1.70, MID, 1.80, 7.0), "Rules paling simple (kinetic words)."),
    P("answer", 67.20, 71.60, K(67.20, 1.70, MID), "Second take: '... inilah gaji yang selayaknya ...' (card)."),
    # features: fast B-roll with zoom-blur cuts
    B("f_unit", 72.54, 74.70, "b34", 0.1, "Serba lengkap."),
    B("f_kit", 74.72, 76.12, "b37", 0.1, "Body kit Modelista."),
    B("f_depan", 76.12, 77.06, "b38", 0.2, "Bahagian depan."),
    B("f_tepi", 77.06, 77.76, "b35", 0.3, "Bahagian tepi."),
    B("f_belakang", 77.76, 78.96, "b36", 0.2, "Bahagian belakang."),
    B("f_step", 78.96, 80.44, "b39", 0.1, "Side step."),
    B("f_hud", 80.44, 81.14, "b43", 0.3, "HUD."),
    B("f_team", 81.14, 82.68, "b42", 0.2, "Toyota Teammate."),
    B("f_park", 82.68, 83.68, "b45", 0.3, "Parking assist (camera screen)."),
    B("f_hud2", 83.68, 84.94, "b44", 0.3, "Head-up display."),
    B("f_mirror", 84.94, 86.70, "b47", 0.1, "Digital inner mirror."),
    B("f_blind", 86.70, 88.26, "b46", 0.1, "Blind spot monitoring."),
    B("f_sun", 89.04, 89.78, "b54", 0.3, "Sunroof."),
    B("f_roofmon", 89.78, 91.00, "b55", 0.3, "Roof monitor."),
    B("f_lagi", 91.00, 92.68, "b48", 0.2, "Dan macam-macam lagi."),
    # promo + CTA
    P("berminat", 92.68, 95.32, K(92.68, 1.70, MID, 1.78, 2.6), "Kalau korang berminat (kinetic)."),
    P("promo", 95.32, 103.94, K(95.32, 1.70, MID), "8-year warranty, unlimited mileage/claim, open workshop, year-end sale (card)."),
    P("cta", 103.92, 106.74, K(103.92, 1.70, MID, 1.80, 2.8), "Tekan link di bio (kinetic)."),
]
ZOOMBLUR = ["f_kit", "f_depan", "f_tepi", "f_belakang", "f_step", "f_hud", "f_team", "f_park", "f_hud2", "f_mirror",
            "f_blind", "f_sun", "f_roofmon", "f_lagi", "berminat", "hookB"]

F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
KINETIC_FONT = F1
MASK_MODEL = "birefnet-general-lite"
BEHIND = [dict(win=(10.84, 11.96), font=F1, top="TOYOTA", main="ALPHARD *Z*", bottom=640, width=1050, top_scale=0.42,
               dim=0.40, enter="slam", exit=True)]
FLOOR = [dict(win=(0.98, 9.78), text="ALPHARD Z", quad=[(0.12, 0.858), (0.62, 0.858), (0.70, 0.955), (0.02, 0.955)], alpha=0.80)]

XW, YW = 400, 800          # kinetic block centre on WIDE framing (above his head)
XM, YM = 460, 560          # on MID framing
KINETIC = [
    dict(until=0.98, x=XW, y=YW, words=[(0.00, "hari ni", "s"), (0.30, "kita ada", "s"), "/", (0.58, "SEBUAH UNIT", "m")]),
    dict(until=4.14, x=XW, y=YW, words=[(0.98, "TOYOTA", "m"), "/", (1.22, "ALPHARD", "B"), (2.00, "Z", "A"), "/",
                                         (2.24, "fully loaded", "s"), (3.32, "2025", "m")]),
    dict(until=6.92, x=XW, y=YW, words=[(4.14, "unit ni datang dengan", "s"), "/", (5.84, "GRADE", "m"), (6.06, "5A", "X")]),
    dict(until=9.78, x=XW, y=YW, words=[(6.94, "mileage original", "s"), "/", (7.88, "6,000", "X"), (8.38, "KM", "m"), "/", (9.12, "sahaja", "s")]),
    dict(until=13.42, x=XM, y=YM, words=[(11.96, "untuk memiliki", "s"), "/", (12.58, "ALPHARD", "B"), (13.02, "Z?", "A")]),
    dict(until=15.28, x=XM, y=YM, words=[(13.68, "JOM", "B"), "/", (14.28, "kita buat", "s"), "/", (14.74, "KIRA-KIRA", "A")]),
    dict(until=57.72, x=XM, y=YM, words=[(56.18, "RULES", "B"), "/", (56.78, "yang paling", "s"), "/", (57.08, "SIMPLE", "A")]),
    dict(until=59.26, x=XM, y=YM, words=[(57.74, "korang", "s"), (58.00, "DARABKAN", "B"), "/", (58.42, "sahaja", "s"), (58.84, "BULANAN", "A")]),
    dict(until=61.84, x=XM, y=YM, words=[(59.28, "tak boleh lebih", "s"), "/", (59.90, "1/3", "X"), "/", (60.88, "daripada", "s"), (61.24, "GAJI", "B")]),
    dict(until=63.18, x=XM, y=YM, words=[(61.84, "korang akan dapat", "s"), "/", (62.48, "JUMLAHNYA", "A")]),
    dict(until=95.32, x=XM, y=YM, words=[(92.68, "kalau korang", "s"), "/", (93.82, "BERMINAT", "A"), "/", (94.22, "unit ni kita nak", "s")]),
    dict(until=105.10, x=XM, y=YM, words=[(103.92, "jadi kalau korang", "s"), "/", (104.74, "BERMINAT?", "A")]),
    dict(until=106.74, x=XM, y=YM, words=[(105.12, "boleh saja", "s"), "/", (105.58, "TEKAN", "B"), (105.96, "LINK", "A"), "/", (106.32, "di bio", "m")]),
]

FRONT = W + "still_front.png"
SHOWROOM = dict(
    cards=[
        dict(win=(16.12, 21.54), kicker="Alphard Z 2025", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=19.20, to=296000, y=1330, fs=170, lab="Harga jual")],
             footer="Toyota Alphard Z 2025 · grade 5A · 6,000+ km"),
        dict(win=(37.40, 42.70), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(37.60, "Harga body", "296,000"), (37.80, "Insurans", "4,100"),
                                                     (38.00, "Road tax", "840"), (38.20, "Processing", "2,800")]),
                    dict(kind="counter", at=39.62, to=303740, y=1200, fs=180, lab="On the road",
                         sub="296,000 + 4,100 + 840 + 2,800")]),
        dict(win=(44.84, 53.70), kicker="Full loan · tanpa DP", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=45.60, n=9, y=760, unit="TAHUN"),
                    dict(kind="chip", at=46.42, text="TANPA DOWN PAYMENT", y=1055),
                    dict(kind="counter", at=49.46, to=3300, y=1330, fs=160, pre="± ", lab="Bulanan (anggaran)"),
                    dict(kind="chip", at=52.32, text="INTEREST RATE 2.3%", y=1480, solid=True)]),
        dict(win=(67.20, 71.60), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="counter", at=67.40, to=9900, y=900, fs=220, lab="Sebulan",
                         sub="RM3,300 × 3 = RM9,900 (anggaran)"),
                    dict(kind="chip", at=69.60, text="ALPHARD Z 2025", y=1180, solid=True)]),
        dict(win=(95.32, 103.94), kicker="Promosi year end sale", heading="WARANTI 8 TAHUN", head_fs=110, ghost="SALE",
             items=[dict(kind="checklist", y=560, x=150, items=[(96.20, "Waranti 8 tahun"), (98.28, "Unlimited mileage"),
                                                                (99.52, "Unlimited claim"), (100.50, "Open workshop")]),
                    dict(kind="chip", at=102.52, text="YEAR END SALE", y=1180, solid=True, fs=46)]),
    ],
    lowers=[
        dict(at=10.84, until=11.94, kicker="Harga on the road", counter=dict(to=303740, dur=1.0), fs=150, y=1480),
        dict(at=21.54, until=32.02, box="Kos on the road", box_h=460, y=1300,
             rows=[(24.90, "Insurans · NCD 55%", "RM4,100"), (28.32, "Road tax · 2.5", "RM840"), (30.88, "Processing fee", "RM2,800")]),
        dict(at=73.82, until=74.70, kicker="Unit ni", big="SERBA *LENGKAP*"),
        dict(at=75.22, until=76.10, kicker="Body kit", big="*MODELISTA*", fs=140),
        dict(at=76.12, until=77.04, kicker="Modelista", big="*DEPAN*", fs=140),
        dict(at=77.08, until=77.74, kicker="Modelista", big="*TEPI*", fs=140),
        dict(at=77.78, until=78.94, kicker="Modelista", big="*BELAKANG*", fs=140),
        dict(at=79.90, until=80.42, kicker="Siap dengan", big="SIDE *STEP*"),
        dict(at=80.44, until=81.12, kicker="Siap dengan", big="*HUD*", fs=150),
        dict(at=81.14, until=82.66, kicker="Siap dengan", big="TOYOTA *TEAMMATE*"),
        dict(at=82.68, until=83.66, kicker="Siap dengan", big="PARKING *ASSIST*"),
        dict(at=83.68, until=84.92, kicker="Siap dengan", big="HEAD-UP *DISPLAY*"),
        dict(at=84.94, until=86.68, kicker="Siap dengan", big="DIGITAL *INNER MIRROR*", fs=104),
        dict(at=86.70, until=88.24, kicker="Siap dengan", big="BLIND SPOT *MONITOR*", fs=110),
        dict(at=89.04, until=89.76, kicker="Siap dengan", big="*SUNROOF*", fs=140),
        dict(at=89.78, until=90.98, kicker="Siap dengan", big="ROOF *MONITOR*"),
        dict(at=91.00, until=92.66, kicker="Dan", big="MACAM-MACAM *LAGI*"),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/Raw Video 10/music2.mp4", start=1.52, lufs=-29, duck_db=8, fade_out=1.8)
