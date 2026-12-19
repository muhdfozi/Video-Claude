"""MX-5 Roadster — same edit as edl.py, but every title / lower-third (not the calculation cards, the cost ledger,
the price counter or the odometer) is extruded "3D" lettering in the user's Formula1 font (trial for the user)."""
import os as _os
exec(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "edl.py")).read())

F1_PATH = "/home/user/drive_dl/mx5/font/Formula1-Bold_web_0.ttf"     # user's font (Drive "Font Type")
FONT_FILES = [F1_PATH]
SHOWROOM["text3d"] = dict(family="Formula1 Display Bold", path=F1_PATH, scale=0.95, kicker_fs=36, step=(0.10, 0.13))
for _b in BEHIND:
    _b.update(font=F1_PATH, depth3d=14, step3d=(0.045, 0.06))
for _lo in SHOWROOM["lowers"]:                  # Formula1's colon reads as a full stop when extruded: use a slash
    if _lo.get("big") == "*50:50*": _lo["big"] = "*50*/*50*"
