"""Mazda MX-5 Roadster S Special 2023 — POJI PADU, SILENT version (no talking, no voiceover).
User: the Drive video (24.7 s, 1080x1920 SDR 30p) is already cut WITH its own music; use that music (not music2),
keep poji padu, tell the story with graphics only, numbers from the user's quotation poster (Navy & Gold V4).
Shots in the source: 0-2.67 front, 2.67-6.0 front 3/4, 6.0-8.37 wheel, 8.37-10.6 side, 10.6-11.8 BRIDE bucket seat,
11.8-15.1 rear, 15.1-18.0 cockpit from above, 18.0-19.73 dashboard, 19.73-21.67 rear 3/4, 21.67-24.7 rear far + fade.
Every graphic lands on a beat of the video's own music (103 BPM, librosa beat times below).
Numbers: 165,000 + 2,500 + 380 + 2,800 = RM170,680 OTR; DP 20% RM33,000; loan RM137,680 @ 2.3%:
9 yr RM1,538.70 (7 yr RM1,902.93, 5 yr RM2,558.55); salary 1/3 rule: 1,538.70 x 3 = RM4,616.10.
"""
R = "/home/user/drive_dl/Raw Video 17/"
W = "/home/user/work17/"
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "mus48k.wav"       # the video's own soundtrack
VOICE = "raw"                  # music only: no voice processing
NO_ZOOM = True                 # keep the edit's own framing
GRAPHICS, KEYPOINTS = [], []
MUSIC = None

SEGMENTS = [dict(id="all", a=(0.0, 24.66), keys=[(0.0, 1.0, 0.5, 0.5)], cut_pauses=False, why="Whole pre-cut video.")]

F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [dict(win=(0.07, 2.65), font=F1, top="MAZDA", main="MX-*5*", bottom=760, width=900, top_scale=0.30,
               dim=0.42, enter="slam", exit=True)]

FRONT = W + "still_front.png"
SHOWROOM = dict(
    cards=[
        dict(win=(11.73, 15.14), kicker="DP 20% · loan RM137,680 · 2.3%", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=11.80, n=9, y=740, unit="TAHUN"),
                    dict(kind="counter", at=12.86, to=1538.70, dec=2, y=1150, fs=170, lab="Bulanan 9 tahun"),
                    dict(kind="text", at=13.42, text="7 tahun RM1,902.93  ·  5 tahun RM2,558.55", y=1300, fs=40),
                    dict(kind="chip", at=14.00, text="DOWNPAYMENT 20% · RM33,000", y=1420)]),
        dict(win=(17.97, 21.41), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="counter", at=18.20, to=4616.10, dec=2, y=900, fs=180, lab="Sebulan",
                         sub="RM1,538.70 × 3 = RM4,616.10"),
                    dict(kind="chip", at=19.69, text="MAZDA MX-5 2023", y=1180, solid=True)]),
    ],
    lowers=[
        dict(at=0.77, until=2.62, kicker="Mazda MX-5 Roadster 2023", big="GAJI BERAPA *LAYAK?*", fs=120, y=1480, thump=True),
        dict(at=2.65, until=4.30, kicker="Mazda MX-5 · 2023", big="ROADSTER *S SPECIAL*", fs=110),
        dict(at=4.34, until=6.00, kicker="Harga jual", counter=dict(to=165000, dur=1.0), fs=150),
        dict(at=6.04, until=8.33, box="Kos on the road", box_h=460, y=1300,
             rows=[(6.62, "Insurans · NCD 55%", "RM2,500"), (7.20, "Road tax", "RM380"), (7.73, "Processing fee", "RM2,800")]),
        dict(at=8.37, until=10.55, kicker="Jumlah on the road", counter=dict(to=170680, dur=1.0), fs=150),
        dict(at=10.59, until=11.70, kicker="Bucket seat", big="*BRIDE*", fs=160, thump=True),
        dict(at=15.14, until=17.93, kicker="Rule 1/3 gaji", big="RM1,538.70 *× 3*", fs=110),
        dict(at=21.41, until=24.50, kicker="Mazda MX-5 Roadster 2023", big="BERMINAT?", chips=[(22.52, "TEKAN LINK", True)], thump=True),
    ],
)
