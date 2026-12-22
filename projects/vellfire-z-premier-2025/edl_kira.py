"""Toyota Vellfire Z Premier 2025 — POJI PADU with the FULL calculation (user: the spec version "tak cantik",
"buat yang asal punya" = poji padu kira-kira penuh, like the MX-5 first version). Silent, the video's own music,
the user's SFX pack, every graphic on a beat (103 BPM). Same cut template as the MX-5.
Numbers (quotation): 353,000 + 4,700 + 780 + 2,800 = RM361,280 OTR; full loan, no DP, 2.3%: 9 yr RM4,037.64
(7 yr RM4,993.41, 5 yr RM6,713.79); salary 1/3: 4,037.64 x 3 = RM12,112.92.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import R, W, THEME, ACCENT, AUDIO, VOICE, NO_ZOOM, GRAPHICS, KEYPOINTS, MUSIC, SEGMENTS, F1, MASK_MODEL, BEHIND  # noqa

SHOWROOM = dict(
    cards=[
        dict(win=(11.73, 15.14), kicker="Full loan · tanpa DP · 2.3%", heading="KIRA LOAN", head_fs=120, ghost="LOAN",
             items=[dict(kind="ring", at=11.80, n=9, y=740, unit="TAHUN"),
                    dict(kind="counter", at=12.86, to=4037.64, dec=2, y=1150, fs=170, lab="Bulanan 9 tahun"),
                    dict(kind="text", at=13.42, text="7 tahun RM4,993.41  ·  5 tahun RM6,713.79", y=1300, fs=40),
                    dict(kind="chip", at=14.00, text="TANPA DOWN PAYMENT", y=1420)]),
        dict(win=(17.97, 21.41), kicker="Jawapan", heading="GAJI LAYAK", head_fs=120, ghost="GAJI",
             items=[dict(kind="counter", at=18.20, to=12112.92, dec=2, y=900, fs=170, lab="Sebulan",
                         sub="RM4,037.64 × 3 = RM12,112.92"),
                    dict(kind="chip", at=19.69, text="VELLFIRE Z PREMIER 2025", y=1180, solid=True)]),
    ],
    lowers=[
        dict(at=0.77, until=2.62, kicker="Toyota Vellfire Z Premier 2025", big="GAJI BERAPA *LAYAK?*", fs=120, y=1480, thump=True),
        dict(at=2.65, until=4.30, kicker="Toyota Vellfire 2025", big="Z *PREMIER*", fs=140),
        dict(at=4.34, until=6.00, kicker="Harga jual", counter=dict(to=353000, dur=1.0), fs=150),
        dict(at=6.04, until=8.33, box="Kos on the road", box_h=460, y=1300,
             rows=[(6.62, "Insurans · NCD 55%", "RM4,700"), (7.20, "Road tax", "RM780"), (7.73, "Processing fee", "RM2,800")]),
        dict(at=8.37, until=10.55, kicker="Jumlah on the road", counter=dict(to=361280, dur=1.0), fs=150),
        dict(at=10.59, until=11.70, kicker="Interior sunset brown", big="CAPTAIN *SEAT*", fs=130, thump=True),
        dict(at=15.14, until=17.93, kicker="Rule 1/3 gaji", big="RM4,037.64 *× 3*", fs=110),
        dict(at=21.41, until=24.50, kicker="Toyota Vellfire Z Premier 2025", big="BERMINAT?", chips=[(22.52, "TEKAN LINK", True)], thump=True),
    ],
)
