"""Toyota Alphard Z 2025 (unit 4) — pure POJI PADU (user: the reference-technique trial "macam tak jadi",
"kekalkan saja dengan cara editing Poji Padu"). Same cut, audio and numbers as edl.py, but WITHOUT kinetic words,
floor text and zoom-blur: presenter shots get poji padu lower-thirds, the "rules" part is a card, framing is the
usual poji padu zoom. Hook title behind the car (Formula1) is kept.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl as _t

R, W = _t.R, _t.W
SOURCES = _t.SOURCES
THEME, ACCENT, AUDIO, VOICE = "showroom", "E6C07B", _t.AUDIO, "studio"
RENTAK = dict(bpm="auto")
GAP_MIN, GAP_PAD = 0.20, 0.05
GRAPHICS, KEYPOINTS = [], []
F1, MASK_MODEL, BEHIND, MUSIC = _t.F1, _t.MASK_MODEL, _t.BEHIND, _t.MUSIC

FACE = (0.34, 0.52)
SEGMENTS = []
for s in _t.SEGMENTS:
    s = dict(s)
    if "vsrc" not in s:                                   # presenter: usual poji padu framing + slow push
        a0, a1 = s["a"]
        s["keys"] = [(a0, 1.15, *FACE), (a1, 1.26, *FACE)]
    SEGMENTS.append(s)

SHOWROOM = dict(
    cards=list(_t.SHOWROOM["cards"]) + [
        dict(win=(56.16, 63.18), kicker="Rules paling simple", heading="BULANAN ≤ 1/3 GAJI", head_fs=100, ghost="RULE",
             items=[dict(kind="fraction", at=59.90, frac=1 / 3, text="1/3", unit="GAJI", y=740),
                    dict(kind="text", at=58.42, text="RM3,300 × 3", y=1180, fs=110, bold=True, accent=True),
                    dict(kind="text", at=58.60, text="bulanan darab 3 = gaji layak", y=1300, fs=40)]),
    ],
    lowers=list(_t.SHOWROOM["lowers"]) + [
        dict(at=11.96, until=13.40, kicker="Soalan hari ni", big="GAJI BERAPA *LAYAK?*", fs=120, y=1480, thump=True),
        dict(at=0.98, until=2.22, kicker="Toyota", big="ALPHARD *Z*", chips=["2025"]),
        dict(at=2.24, until=4.12, kicker="Serba lengkap", big="FULLY *LOADED*"),
        dict(at=5.84, until=6.92, kicker="Grade", big="*5A*", fs=150),
        dict(at=6.94, until=9.76, kicker="Mileage original", odometer=6000, suffix="KM+", keep=True),
        dict(at=13.68, until=15.26, kicker="Bab 01", big="JOM *KIRA*", thump=True),
        dict(at=92.68, until=95.30, kicker="Kalau korang berminat", big="ADA *PROMOSI*", thump=True),
        dict(at=103.92, until=106.72, kicker="Alphard Z 2025", big="BERMINAT?", chips=[(105.58, "TEKAN LINK", True)], thump=True),
    ],
)
