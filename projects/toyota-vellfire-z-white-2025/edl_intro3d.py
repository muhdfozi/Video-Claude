"""Vellfire Z white 2025 — TRIAL: 3D turntable intro for the first 14.6 s (hook -> question), rest = edl.py.
Intro clip (/home/user/work_3d/intro_3d.mp4, 14.7 s, 60 fps, 2160x3840, tagged BT.2020 like the iPhone source so
build.py's colour conversion round-trips): night showroom built in Three.js (headless Chromium), the car = real
cut-outs from the user's footage (BiRefNet) on depth-displaced planes (Depth Anything V2), so each view turns with
parallax on a spinning turntable with mirror reflection; the VELLFIRE title sits in the 3D scene behind the car.
Views: 3/4 front (IMG_3234) 0-2.52, front (IMG_3237) 2.52-4.20, 3/4 rear (IMG_3240) 4.20-6.70,
rear (IMG_3241) 6.70-9.73, 3/4 front 9.73-14.57; whip turns at each change.
Scene + renderer: /home/user/work_3d/scene.html, render.mjs (kept in projects/toyota-vellfire-z-white-2025/intro3d/).
"""
import os, importlib.util
_s = importlib.util.spec_from_file_location("_base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "edl.py"))
_b = importlib.util.module_from_spec(_s); _s.loader.exec_module(_b)
globals().update({k: v for k, v in vars(_b).items() if not k.startswith("__")})

SOURCES = dict(_b.SOURCES, b3d="/home/user/work_3d/intro_3d.mp4")
# intro timeline == output timeline: v = the segment's output start (minus the edge tightening shift, soalan +0.09)
_V3D = dict(hookA=0.00, hookB=2.52, grade1=4.20, grade2=5.28, mile1=6.70, mile2=7.92, mile3=9.22, soalan=9.64)
SEGMENTS = []
for _g in _b.SEGMENTS:
    if _g["id"] in _V3D:
        _g = dict(_g, vsrc="b3d", v=_V3D[_g["id"]], keys=[(_V3D[_g["id"]], 1.0, 0.5, 0.5)],
                  why="3D turntable intro: " + _g["why"])
    SEGMENTS.append(_g)
BEHIND = []                                     # the title is part of the 3D scene
# view changes get a whoosh on the whip; the title slam keeps its thunder (1.38, from the base list)
_whips = [(3.90, "whoosh2", 0.16), (5.58, "swish", 0.18), (8.08, "whoosh2", 0.16), (12.37, "chargeswoosh", 0.16)]
SFX_EVENTS = [e for e in _b.SFX_EVENTS if not (1.4 < e[0] < 12.3 and e[1] in ("whoosh", "swish", "swoosh2", "whoosh2"))]
SFX_EVENTS += [(1.38, "thump", 0.26)] + _whips
