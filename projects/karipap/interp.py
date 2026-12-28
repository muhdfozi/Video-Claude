"""frames12/<SID> (setiap 2 frame) -> frames24/<SID> (interpolasi gerakan, tepat N frame)."""
import os, sys, shutil, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv += []
import importlib.util
src = open(os.path.join(HERE, "overlay.py")).read()
ns = {"__file__": os.path.join(HERE, "overlay.py")}
exec(src.split("# ------------------------------------------------------------------ primitif")[0], ns)
SHOTS, STARTS = ns["SHOTS"], ns["STARTS"]
ids = sys.argv[1:] or [s for s, _, _ in SHOTS]
for sid in ids:
    _, n, _ = STARTS[sid]
    src_d = os.path.join(HERE, "build", "frames12", sid); dst = os.path.join(HERE, "build", "frames24", sid)
    files = sorted(glob.glob(os.path.join(src_d, "*.jpg")))
    need = len(range(1, n + 1, 2))
    if len(files) < need: print(sid, f"belum lengkap {len(files)}/{need}"); continue
    if os.path.isdir(dst) and len(os.listdir(dst)) >= n: continue
    shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12", "-pattern_type", "glob", "-i", os.path.join(src_d, "*.jpg"),
                    "-vf", "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", "-q:v", "2",
                    os.path.join(dst, "%04d.jpg")], check=True)
    out = sorted(os.listdir(dst))
    for i in range(len(out) + 1, n + 1): shutil.copy(os.path.join(dst, out[-1]), os.path.join(dst, f"{i:04d}.jpg"))
    for f in sorted(os.listdir(dst))[n:]: os.remove(os.path.join(dst, f))
    print(sid, "->", len(os.listdir(dst)), "/", n)
