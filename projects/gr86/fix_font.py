"""Baiki EurostileExtendedBlack.ttf (jadual cmap terpotong -> ditolak Chromium). Output: build/fonts/Euro.ttf
  python3 projects/gr86/fix_font.py"""
import os
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4
from fontTools.ttLib.tables import ttProgram
from fontTools import agl
HERE = os.path.dirname(os.path.abspath(__file__))
f = TTFont(os.path.join(HERE, "raw", "Font Type", "EurostileExtendedBlack.ttf"))
m = {}
for g in f.getGlyphOrder():
    u = agl.toUnicode(g)
    if len(u) == 1 and ord(u) not in m: m[ord(u)] = g
cm = newTable("cmap"); cm.tableVersion = 0; cm.tables = []
for pid, eid in ((3, 1), (0, 3)):
    st = cmap_format_4(4); st.platformID, st.platEncID, st.language, st.cmap = pid, eid, 0, dict(m); cm.tables.append(st)
f["cmap"] = cm
for t in ("fpgm", "prep", "cvt ", "kern", "hdmx", "VDMX", "LTSH"):
    if t in f: del f[t]
for g in f["glyf"].glyphs.values():
    p = ttProgram.Program(); p.fromBytecode(b""); g.program = p
f["maxp"].maxSizeOfInstructions = 0
os2 = f["OS/2"]
if os2.version < 1: os2.version, os2.ulCodePageRange1, os2.ulCodePageRange2 = 1, 1, 0
os2.usFirstCharIndex, os2.usLastCharIndex = min(m), max(m)
for n in list(f["name"].names):
    if n.nameID in (1, 2, 3, 4, 6): f["name"].setName("Regular" if n.nameID == 2 else "EuroX", n.nameID, 3, 1, 0x409)
os.makedirs(os.path.join(HERE, "build", "fonts"), exist_ok=True)
f.save(os.path.join(HERE, "build", "fonts", "Euro.ttf")); print(len(m), "aksara")
