"""Mazda MX-5 Roadster S Special 2023 — POJI PADU, SPEC version ("video selingan"): silent, the video's own music,
the car's details are the star; the money part is ONE simple card. Every graphic on a beat (103 BPM).
User's spec list: 1.5L SKYACTIV-G NA 4-cyl, 6-speed manual, RWD, lightweight 2-seater convertible, electric soft top,
BRIDE Classic full bucket seats (BOTH sides), RAYS TE37 gunmetal, TEIN suspension, double wishbone front / multi-link
rear, high-performance brakes, ABS + DSC, driver-focused cockpit, multifunction steering, Mazda Connect + Bluetooth.
Numbers (road tax corrected to RM90 by the user): 165,000 + 2,500 + 90 + 2,800 = RM170,390 OTR; DP 20% RM33,000;
loan RM137,390 @ 2.3%: 9 yr RM1,535.46 (7 yr RM1,898.93, 5 yr RM2,553.16); salary 1/3: RM4,606.38.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import R, W, THEME, ACCENT, AUDIO, VOICE, NO_ZOOM, GRAPHICS, KEYPOINTS, MUSIC, SEGMENTS, F1, MASK_MODEL, BEHIND  # noqa

SHOWROOM = dict(
    cards=[
        dict(win=(11.73, 15.14), kicker="Chassis & safety", heading="SPEC PADU", head_fs=130, ghost="SPEC",
             items=[dict(kind="checklist", y=560, x=150, items=[(12.31, "Double wishbone depan"), (12.86, "Multi-link belakang"),
                                                                (13.42, "Brek prestasi tinggi"), (14.00, "ABS + DSC")])]),
        dict(win=(19.69, 21.97), kicker="Harga jual RM165,000 · DP 20%", heading="BULANAN", head_fs=130, ghost="RM",
             items=[dict(kind="counter", at=19.80, to=1535.46, dec=2, y=820, fs=170, lab="9 tahun · 2.3%"),
                    dict(kind="text", at=20.25, text="On the road RM170,390", y=1010, fs=52, bold=True),
                    dict(kind="text", at=20.83, text="Gaji layak RM4,606.38", y=1110, fs=52, bold=True, accent=True)]),
    ],
    lowers=[
        dict(at=0.77, until=2.62, kicker="2023 · S Special Package", big="MANUAL · *RWD*", fs=130, y=1480, thump=True),
        dict(at=2.65, until=4.30, kicker="Enjin naturally aspirated", big="1.5L *SKYACTIV-G*", fs=110, chips=[(3.20, "4 SILINDER", False)]),
        dict(at=4.34, until=6.00, kicker="Transmisi", big="6-SPEED *MANUAL*", fs=120, chips=[(4.92, "REAR-WHEEL DRIVE", True)]),
        dict(at=6.04, until=7.16, kicker="Sport rims · gunmetal grey", big="RAYS *TE37*", fs=140, thump=True),
        dict(at=7.20, until=8.27, kicker="Suspension upgrade", big="*TEIN*", fs=170),
        dict(at=8.31, until=10.55, kicker="Two-seater convertible", big="LIGHTWEIGHT *ROADSTER*", fs=100, chips=[(9.47, "SOFT-TOP ELEKTRIK", False)]),
        dict(at=10.59, until=11.70, kicker="Full bucket seat · kiri & kanan", big="BRIDE *CLASSIC*", fs=120, chips=[(11.15, "× 2", True)], thump=True),
        dict(at=15.14, until=17.93, kicker="Driver-focused · multifunction steering", big="COCKPIT *DRIVER*", fs=120),
        dict(at=17.97, until=19.65, kicker="Infotainment · Bluetooth", big="MAZDA *CONNECT*", fs=120),
        dict(at=21.97, until=24.50, kicker="Mazda Roadster S Special 2023", big="BERMINAT?", chips=[(22.52, "TEKAN LINK", True)], thump=True),
    ],
)
