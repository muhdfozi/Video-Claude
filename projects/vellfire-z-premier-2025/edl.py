"""Toyota Vellfire Z Premier 2025 (AGH40, grey, sunset-brown interior) — POJI PADU SPEC version (silent, the video's own
music, like the MX-5 "selingan"). Same edit template as the MX-5 (cuts 2.67/6.0/8.37/10.6/11.8/15.1/18.0/19.73/21.67,
music 103 BPM, black from ~21.9 s) -> the black tail carries the closing price card + CTA.
SFX from the user's pack (Drive "Sound Effect"): swoosh, click, pop, glass shine, hit, riser, digital counting.
Numbers (quotation): 353,000 + 4,700 + 780 + 2,800 = RM361,280 OTR; full loan, no DP, 2.3%: 9 yr RM4,037.64
(7 yr RM4,993.41, 5 yr RM6,713.79); salary 1/3: 4,037.64 x 3 = RM12,112.92.
Spec (to confirm with the user): road tax RM780 fits the 2.4L turbo (2,393 cc) -> 279 PS / 430 Nm, 8-speed auto.
"""
R = "/home/user/drive_dl/Raw Video 18/"
W = "/home/user/work18/"
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "mus48k.wav"
VOICE = "raw"
NO_ZOOM = True
GRAPHICS, KEYPOINTS = [], []
MUSIC = None
SEGMENTS = [dict(id="all", a=(0.0, 24.66), keys=[(0.0, 1.0, 0.5, 0.5)], cut_pauses=False, why="Whole pre-cut video.")]

F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [dict(win=(0.07, 2.65), font=F1, top="TOYOTA", main="VELLFIRE", bottom=715, width=980, top_scale=0.36, depth3d=14, step3d=(0.045, 0.06),
               dim=0.45, enter="slam", exit=True)]

SHOWROOM = dict(
    cards=[
        dict(win=(11.73, 15.14), kicker="Siap dengan", heading="SPEC PADU", head_fs=130, ghost="SPEC",
             items=[dict(kind="checklist", y=560, x=130, items=[(12.31, "Dual power sliding door"), (12.86, "Power back door"),
                                                                (13.42, "Toyota Safety Sense"), (14.00, "Head-up display")])]),
        dict(win=(21.97, 24.60), kicker="Harga jual RM353,000 · full loan", heading="BULANAN", head_fs=130, ghost="RM",
             items=[dict(kind="counter", at=22.00, to=4037.64, dec=2, y=760, fs=170, lab="9 tahun · 2.3% · tanpa DP"),
                    dict(kind="text", at=22.52, text="Gaji layak RM12,112.92", y=960, fs=56, bold=True, accent=True),
                    dict(kind="chip", at=23.10, text="BERMINAT? TEKAN LINK", y=1130, solid=True, fs=44)]),
    ],
    lowers=[
        dict(at=0.77, until=2.62, kicker="Toyota Vellfire 2025", big="Z *PREMIER*", fs=150, y=1480, thump=True, font3d="mont"),
        dict(at=2.65, until=4.30, kicker="Enjin turbo", big="2.4L *TURBO*", fs=130, chips=[(3.20, "279 PS · 430 NM", False)]),
        dict(at=4.34, until=6.00, kicker="Transmisi", big="8-SPEED *AUTO*", fs=130),
        dict(at=6.04, until=8.33, kicker="Sport rims", big="*19* INCI", fs=160, thump=True),
        dict(at=8.37, until=10.55, kicker="Interior sunset brown", big="CAPTAIN *SEAT*", fs=130,
             chips=[(8.89, "OTTOMAN ELEKTRIK", False), (9.47, "TWIN SUNROOF", True)]),
        dict(at=10.59, until=11.70, kicker="Penumpang belakang", big="ROOF *MONITOR*", fs=130),
        dict(at=15.14, until=17.93, kicker="Kamera", big="PANORAMIC *360°*", fs=120),
        dict(at=17.97, until=19.65, kicker="Skrin sentuh", big="*14* INCI", fs=160),
        dict(at=19.69, until=21.90, kicker="Jumlah on the road", counter=dict(to=361280, dur=1.1), fs=150),
    ],
)

# 3D lettering = the user's approved "Render 3D" look from main (MX-5 edl_3d.py): Formula1 extruded lower-thirds,
# cards / ledger / counters stay flat.
FONT_FILES = [F1]
SHOWROOM["text3d"] = dict(family="Formula1 Display Bold", path=F1, scale=0.95, kicker_fs=36, step=(0.10, 0.13))
