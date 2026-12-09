"""Porsche Macan Facelift 2021 (95B.2, 2.0 turbo, grade 4.5, 18,084 km) — POJI PADU, studio voice.
Audio = user's VOICEOVER recorded from our script (Drive "Voiceover/Jalan 1-48G 12.m4a", 165.7 s) -> DeepFilterNet3 -> studio.
Video (4K HLG): IMG_2754 POV front (21.5 s, 30p), IMG_2755 POV rear (15.8 s), IMG_2750 boot POV, IMG_2753 engine POV,
B-roll 2732/2733/2751 rear 3/4, 2739 front 3/4 (30p), 2740 wheel, 2741 rear seats, 2742 rear vents, 2743 dashboard,
2744 seat switches, 2745 meter (18,084 km), 2747 PDK console, 2749 front seats.
Retakes: the engine/performance block was read 3x (75.8 s abandoned "300...", 84.1 s stopped at "top speed pula boleh",
111.5-132.0 complete) -> kept take 3. "Jadi" before the hook question dropped.
Numbers = user's quotation (Navy & Gold V4): 240,000 + 3,500 + 380 + 2,800 = RM246,680; 9 yr @ 2.3% = RM2,756.88
(7 yr RM3,409.47, 5 yr RM4,584.14); salary 1/3 rule: 2,756.88 x 3 = RM8,270.64.
Whisper fixes: "Rock Tax" = road tax, "Torque speed" = top speed, "bukan jalan-jalan" = bukan calang-calang (to confirm).
"""
R = "/home/user/drive_dl/Raw Video 15/"
W = "/home/user/work15/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in [2732, 2733, 2739, 2740, 2741, 2742, 2743, 2744, 2745, 2747,
                                                           2749, 2750, 2751, 2753]}
SOURCES.update({"m54": R + "IMG_2754.MOV", "m55": R + "IMG_2755.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo48k_df.wav"
VOICE = "studio"
RENTAK = dict(bpm="auto")
GAP_MIN, GAP_PAD = 0.20, 0.05
VAD_DB = -42
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)

def K(v, s=1.05, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])
def S(id, a0, a1, src, v, why, s=1.04, s2=1.12):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=K(v, s, CC, s2, a1 - a0), why=why)

SEGMENTS = [
    # hook
    S("hookA", 13.44, 15.00, "b32", 0.1, "'Gaji berapakah yang layak untuk' over the rear 3/4 (full LED bar)."),
    S("hookB", 15.00, 16.62, "b39", 0.2, "'memiliki Porsche Macan ni?' over the front 3/4."),
    # car
    S("intro", 0.00, 4.88, "m54", 0.5, "Porsche Macan facelift 2021 (POV)."),
    S("grade", 4.88, 10.10, "m54", 5.0, "Grade 4.5, mileage original hanya..."),
    S("mile", 10.10, 12.74, "b45", 0.0, "'18,000 lebih kilometer' over the meter (odometer 18,084 km).", 1.03, 1.10),
    # maths
    S("jom", 16.64, 18.32, "m54", 10.2, "Jom kira."),
    S("harga", 18.98, 23.66, "m54", 12.0, "Body price (card)."),
    S("kos", 23.82, 33.40, "m54", 12.0, "Insurance, road tax 2.0, processing fee (ledger box)."),
    S("total", 33.38, 38.88, "m55", 0.3, "Total on the road (card)."),
    S("loan", 38.86, 47.36, "m55", 0.3, "9-year full loan, no DP -> RM2,756.88 (card)."),
    S("rule", 47.34, 56.30, "m55", 0.3, "Rules paling simple: <= 1/3 gaji, darab 3 (card)."),
    S("answer", 56.28, 61.42, "m55", 0.3, "'Dan inilah gaji yang selayaknya...' (card)."),
    # features
    S("bukan", 63.24, 65.82, "b33", 0.0, "'Unit Porsche Macan ni bukan calang-calang'."),
    S("harimau", 65.88, 71.58, "m55", 0.6, "Macan = harimau (bahasa Indonesia)."),
    S("laris1", 71.58, 73.64, "b51", 0.1, "Antara model Porsche paling laris..."),
    S("laris2", 73.64, 75.64, "b40", 0.1, "...di dunia (wheel)."),
    S("enjin", 111.44, 118.54, "b53", 0.0, "Take 3: 2.0 turbo, ~250 hp, 370 Nm (engine bay)."),
    S("pdk", 118.52, 120.70, "b47", 0.1, "PDK 7-speed."),
    S("awd", 120.70, 122.26, "b40", 1.2, "All-wheel drive (wheel)."),
    S("laju", 122.24, 132.02, "m55", 7.0, "0-100 6.7 s, top speed 225 km/h (card)."),
    S("led", 133.06, 138.82, "m55", 4.0, "Lampu LED penuh belakang (POV rear)."),
    S("dalam", 138.80, 141.24, "b41", 0.0, "Untuk bahagian dalaman..."),
    S("skrin", 141.24, 143.98, "b43", 0.0, "Skrin infotainment 10.9 inci."),
    S("carplay", 143.96, 145.30, "b49", 0.2, "Apple CarPlay."),
    S("seat", 145.30, 147.12, "b44", 0.0, "Electronic seat."),
    S("blower", 147.12, 149.08, "b42", 0.0, "Aircon blower belakang."),
    S("boot", 149.14, 154.96, "b50", 0.2, "Boot 488 liter."),
    # CTA
    S("cta", 158.20, 163.52, "m55", 9.0, "Tekan link di bio (POV rear)."),
]

FRONT = W + "still_front.png"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(13.44, 15.00), font=F1, top="PORSCHE", main="MACAN", bottom=725, width=1000, top_scale=0.36, dim=0.45, enter="slam", exit=False),
    dict(win=(15.00, 16.62), font=F1, top="PORSCHE", main="MACAN", bottom=795, width=1000, top_scale=0.36, dim=0.45, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(18.98, 23.66), kicker="Porsche Macan 2021", heading="HARGA BODY", head_fs=120, ghost="HARGA",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=21.62, to=240000, y=1330, fs=170, lab="Harga jual")],
             footer="Porsche Macan facelift 2021 · grade 4.5 · 18,084 km"),
        dict(win=(33.38, 38.88), kicker="Kos on the road", heading="JUMLAH", head_fs=130, ghost="TOTAL",
             items=[dict(kind="tiles", y=520, tiles=[(33.50, "Harga body", "240,000"), (33.70, "Insurans", "3,500"),
                                                     (33.90, "Road tax", "380"), (34.10, "Processing", "2,800")]),
                    dict(kind="counter", at=35.68, to=246680, y=1200, fs=180, lab="On the road",
                         sub="240,000 + 3,500 + 380 + 2,800")]),
        dict(win=(38.86, 47.36), kicker="Full loan · tanpa DP · 2.3%", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=40.40, n=9, y=740, unit="TAHUN"),
                    dict(kind="chip", at=41.42, text="TANPA DOWN PAYMENT", y=1035),
                    dict(kind="counter", at=44.92, to=2756.88, dec=2, y=1300, fs=150, lab="Bulanan 9 tahun"),
                    dict(kind="text", at=45.60, text="7 tahun RM3,409.47  ·  5 tahun RM4,584.14", y=1440, fs=40)]),
        dict(win=(47.34, 56.30), kicker="Rules paling simple", heading="BULANAN ≤ 1/3 GAJI", head_fs=100, ghost="RULE",
             items=[dict(kind="fraction", at=51.40, frac=1 / 3, text="1/3", unit="GAJI", y=740),
                    dict(kind="text", at=54.48, text="RM2,756.88 × 3", y=1180, fs=100, bold=True, accent=True),
                    dict(kind="text", at=54.70, text="bulanan darab 3 = gaji layak", y=1300, fs=40)]),
        dict(win=(56.28, 61.42), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="counter", at=56.94, to=8270.64, dec=2, y=900, fs=180, lab="Sebulan",
                         sub="RM2,756.88 × 3 = RM8,270.64"),
                    dict(kind="chip", at=59.40, text="PORSCHE MACAN 2021", y=1180, solid=True)]),
        dict(win=(122.24, 132.02), kicker="Prestasi", heading="0–100 KM/J", head_fs=120, ghost="LAJU",
             items=[dict(kind="counter", at=124.34, to=6.7, dec=1, prefix="", y=760, fs=230, lab="Saat", sub="2.0 turbo · PDK · AWD"),
                    dict(kind="counter", at=128.70, to=225, prefix="", y=1250, fs=170, lab="Top speed (km/j)")]),
    ],
    lowers=[
        dict(at=13.44, until=14.98, kicker="Harga on the road", counter=dict(to=246680, dur=1.1), fs=150, y=1480),
        dict(at=15.00, until=16.60, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, y=1480, thump=True),
        dict(at=1.98, until=4.42, kicker="Porsche", big="MACAN *FACELIFT*", chips=["2021"], fs=120),
        dict(at=6.68, until=8.52, kicker="Grade", big="*4.5*", fs=150),
        dict(at=8.54, until=12.72, kicker="Mileage original", odometer=18000, suffix="KM+", keep=True),
        dict(at=16.66, until=18.30, kicker="Bab 01", big="JOM *KIRA*", thump=True),
        dict(at=23.84, until=33.36, box="Kos on the road", box_h=460, y=1300,
             rows=[(26.60, "Insurans · NCD 55%", "RM3,500"), (29.74, "Road tax · 2.0", "RM380"), (32.20, "Processing fee", "RM2,800")]),
        dict(at=63.26, until=65.80, kicker="Porsche Macan", big="BUKAN *CALANG-CALANG*", fs=104),
        dict(at=66.56, until=70.88, kicker="Nama Macan", big="BAHASA *INDONESIA*", fs=110),
        dict(at=70.90, until=71.56, kicker="Maksudnya", big="*HARIMAU*", fs=150, thump=True),
        dict(at=72.04, until=75.60, kicker="Antara model Porsche", big="PALING *LARIS*", fs=130),
        dict(at=113.24, until=114.52, kicker="Enjin", big="2.0 *TURBO*", fs=140),
        dict(at=114.54, until=116.40, kicker="Kuasa", big="±250 *HP*", fs=150),
        dict(at=116.42, until=118.50, kicker="Tork", big="370 *NM*", fs=150),
        dict(at=119.28, until=120.68, kicker="Gearbox", big="PDK *7-SPEED*", fs=120),
        dict(at=120.70, until=122.22, kicker="Pacuan", big="ALL-WHEEL *DRIVE*", fs=110),
        dict(at=134.62, until=138.78, kicker="Lampu belakang", big="LED *PENUH*", fs=140),
        dict(at=139.28, until=141.22, kicker="Bahagian", big="*DALAMAN*", fs=140),
        dict(at=142.08, until=143.94, kicker="Skrin infotainment", big="*10.9* INCI", fs=140),
        dict(at=144.22, until=145.28, kicker="Siap dengan", big="APPLE *CARPLAY*", fs=120),
        dict(at=145.32, until=147.10, kicker="Siap dengan", big="SEAT *ELEKTRIK*", fs=120),
        dict(at=147.16, until=149.04, kicker="Penumpang belakang", big="AIRCOND *BELAKANG*", fs=110),
        dict(at=149.16, until=152.68, kicker="Boot space", big="SANGAT *LUAS*", fs=130),
        dict(at=152.70, until=154.94, kicker="Boot space", big="*488* LITER", fs=150),
        dict(at=158.94, until=163.50, kicker="Porsche Macan 2021", big="BERMINAT?", chips=[(161.62, "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/Raw Video 10/music2.mp4", start=1.52, lufs=-29, duck_db=8, fade_out=1.8)
