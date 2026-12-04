"""Assemble the poji3d design reel (preview): 3D scenes + AR hook + poji padu 2D type + voice/music/SFX.
usage: python3 assemble.py OUT.mp4
Scenes (frames at 30 fps) and their audio (Alphard Z unit 4 recordings, already DeepFilterNet-cleaned):
  hook  69  VO 1.40-3.70   "Toyota Alphard Z, fully loaded"        AR: 3D title tracked behind the real car
  harga 138 VO 17.28-21.88 "harga bodi ... RM296,000"               odometer drums
  otr   132 VO 37.95-42.35 "Total up semua on the road ..."         blocks drop + drums 303,740
  loan  273 VO 44.56-53.66 "full loan 9 tahun ... 2.3%"              9-segment ring + drums 3,308
  gaji  156 TALK 67.20-72.40 "Jadi inilah gaji yang selayaknya ..."   1/3 slice lifts + drums 9,924
"""
import os, subprocess, sys, wave
import numpy as np

W3 = "/home/user/work_3d"; WP = "/home/user/work_p5"; SFX = WP + "/sfx"
OUT = sys.argv[1]
FPS, SR = 30, 48000
SC = [("hook", f"{W3}/anim/hook_comp/%04d.png", 69, "vo", 1.40),
      ("harga", f"{W3}/anim/harga/f_%04d.png", 138, "vo", 17.28),
      ("otr", f"{W3}/anim/otr/f_%04d.png", 132, "vo", 37.95),
      ("loan", f"{W3}/anim/loan/f_%04d.png", 273, "vo", 44.56),
      ("gaji", f"{W3}/anim/gaji/f_%04d.png", 156, "talk", 67.20)]
VO_GAIN = 1.13                      # level match VO -> talk (as in the unit 4 combined edit)
STUDIO = ("highpass=f=75:poles=2,equalizer=f=110:t=q:w=0.9:g=2.0,equalizer=f=320:t=q:w=1.1:g=-3.0,"
          "equalizer=f=900:t=q:w=1.4:g=-1.0,equalizer=f=4200:t=q:w=1.2:g=2.5,treble=g=2.5:f=11000:width_type=q:width=0.7,"
          "deesser=i=0.45:m=0.5:f=0.5,acompressor=threshold=0.125:ratio=2.5:attack=20:release=250:knee=4:makeup=1.4,"
          "acompressor=threshold=0.35:ratio=6:attack=2:release=60:makeup=1.0,loudnorm=I=-15:TP=-2:LRA=7")


def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else x


def wr(p, x, ch=1):
    o = wave.open(p, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()


# ---------------------------------------------------------------- timeline
starts, t = [], 0
for name, pat, n, src, a0 in SC:
    starts.append(t); t += n
TOTAL = t / FPS

# ---------------------------------------------------------------- voice
src = {"vo": rd(f"{WP}/vo_df.wav") * VO_GAIN, "talk": rd(f"{WP}/talk_df.wav")}
voice = np.zeros(int(TOTAL * SR) + SR, np.float32)
fade = int(0.012 * SR)
for (name, pat, n, s, a0), f0 in zip(SC, starts):
    seg = src[s][int(a0 * SR): int(a0 * SR) + int(n / FPS * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    o = int(f0 / FPS * SR); voice[o:o + len(seg)] += seg
voice = voice[:int(TOTAL * SR)]
os.makedirs(W3 + "/reel", exist_ok=True)
wr(W3 + "/reel/voice_raw.wav", voice)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W3 + "/reel/voice_raw.wav", "-af", STUDIO, "-ar", str(SR), "-ac", "1",
                W3 + "/reel/voice.wav"], check=True)
mix = np.repeat(rd(W3 + "/reel/voice.wav")[:, None], 2, 1)
mix = np.vstack([mix, np.zeros((max(0, int(TOTAL * SR) - len(mix)), 2), np.float32)])[:int(TOTAL * SR)]

# ---------------------------------------------------------------- music (ducked under the voice)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-t", f"{TOTAL + 0.5:.2f}", "-i",
                "/home/user/drive_dl/porsche/Music/music.mp4", "-vn", "-af",
                f"loudnorm=I=-29:TP=-3:LRA=11,afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5",
                "-ac", "2", "-ar", str(SR), W3 + "/reel/music.wav"], check=True)
w = wave.open(W3 + "/reel/music.wav"); mus = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
mus = np.vstack([mus, np.zeros((max(0, len(mix) - len(mus)), 2), np.float32)])[:len(mix)]
env = np.abs(mix.mean(1)); blk = 480; nb = len(env) // blk
lv = 20 * np.log10(np.sqrt((env[:nb * blk].reshape(nb, blk) ** 2).mean(1)) + 1e-9)
g = np.ones(nb, np.float32); cur = 1.0; duck = 10 ** (-8 / 20)
for i in range(nb):
    tgt = duck if (lv[max(0, i - 2):i + 3] > -42).any() else 1.0
    cur += (tgt - cur) * (0.35 if tgt < cur else 0.04); g[i] = cur
gain = np.concatenate([np.repeat(g, blk), np.full(len(mix) - nb * blk, g[-1])])
mix += mus * gain[:, None]

# ---------------------------------------------------------------- SFX tied to the 3D motion
def sfx(name, t_out, gain):
    x = rd(f"{SFX}/{name}.wav"); i = max(0, int(t_out * SR)); x = x[: max(0, len(mix) - i)]
    mix[i:i + len(x)] += x[:, None] * gain
S = dict(zip([s[0] for s in SC], [f / FPS for f in starts]))
for name in ("harga", "otr", "loan", "gaji"):
    sfx("whoosh", S[name] - 0.2, 0.18)
for i in range(9):                                   # hook letters landing
    sfx("click", S["hook"] + (4 + i * 2 + 11) / FPS, 0.10)
sfx("thump", S["hook"] + 15 / FPS, 0.30)
for k, f in enumerate([66 + 3 * i for i in range(6)]):   # harga drums landing (right-most last)
    sfx("click", S["harga"] + f / FPS, 0.22)
for i in range(4):                                   # otr blocks landing
    sfx("thump", S["otr"] + (4 + i * 11 + 9) / FPS, 0.34)
for f in [101 + 3 * i for i in range(6)]:
    sfx("click", S["otr"] + f / FPS, 0.20)
sfx("riser", S["loan"] + 10 / FPS, 0.18)
for i in range(9):                                   # loan ring segments
    sfx("pop", S["loan"] + (10 + i * 7 + 4) / FPS, 0.16)
sfx("whoosh", S["loan"] + 141 / FPS - 0.12, 0.16)          # cut to the drums
for f in [201 + 3 * i for i in range(4)]:
    sfx("click", S["loan"] + f / FPS, 0.22)
sfx("whoosh", S["gaji"] + 12 / FPS, 0.16)             # slice lifts
sfx("whoosh", S["gaji"] + 70 / FPS - 0.12, 0.14)      # cut to the drums
for f in [122 + 3 * i for i in range(4)]:
    sfx("click", S["gaji"] + f / FPS, 0.22)
wr(W3 + "/reel/mix.wav", mix, ch=2)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W3 + "/reel/mix.wav", "-af", "alimiter=limit=0.89:level=false,loudnorm=I=-14:TP=-1:LRA=11",
                "-ar", str(SR), W3 + "/reel/mix_lim.wav"], check=True)

# ---------------------------------------------------------------- poji padu 2D type (ASS, 1080x1920 design space)
def ts(x):
    return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
ev = []
def add(t0, t1, txt, layer=5):
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},S,,0,0,0,,{txt}")
ACC, WHT, GRY = "&H7BC0E6&", "&HEEF3F5&", "&H9BA3A7&"
def kicker(t0, t1, text, y=230):
    add(t0, t1, r"{\an5\pos(540,%d)\fad(200,150)\fnJetBrains Mono ExtraBold\fs34\fsp9\bord0\shad0\c%s}%s" % (y, ACC, text.upper()))
def heading(t0, t1, text, y=330, fs=120):
    body = text.replace("*", "")
    add(t0, t1, r"{\an5\move(540,%d,540,%d,0,280)\fad(160,150)\blur6\t(0,240,\blur0)\fnMontserrat Black\fs%d\bord0\shad0\c%s}%s"
        % (y + 28, y, fs, WHT, body), 6)
    add(t0, t1, r"{\an5\move(540,%d,540,%d,0,280)\fad(160,150)\fnMontserrat Black\fs%d\bord10\blur18\shad0\c%s\3c%s\alpha&HC8&}%s"
        % (y + 28, y, fs, ACC, ACC, body), 5)
def sub(t0, t1, text, y=1700, fs=34, col=GRY):
    add(t0, t1, r"{\an5\pos(540,%d)\fad(250,150)\fnJetBrains Mono ExtraBold\fs%d\fsp3\bord0\shad0\c%s}%s" % (y, fs, col, text))
def chip(t0, t1, text, y=1790):
    w = 36 * len(text) * 0.62 + 70
    add(t0, t1, r"{\an5\pos(540,%d)\fad(150,150)\p1\bord0\shad0\c%s}m 0 0 l %d 0 l %d 70 l 0 70" % (y, ACC, w, w), 6)
    add(t0, t1, r"{\an5\pos(540,%d)\fad(150,150)\fnJetBrains Mono ExtraBold\fs34\fsp3\bord0\shad0\c&H0E0B0B&}%s" % (y + 1, text), 7)
T = {k: (S[k], S[k] + n / FPS) for (k, _, n, _, _) in SC}
a, b = T["hook"]; sub(a + 0.6, b, "2025  ·  FULLY LOADED  ·  GRADE 5A", y=1650, fs=36, col=ACC)
a, b = T["harga"]; kicker(a + 0.1, b, "Toyota Alphard Z 2025"); heading(a + 0.15, b, "HARGA BODY")
a, b = T["otr"]; kicker(a + 0.1, b, "Kos on the road"); heading(a + 0.15, b, "JUMLAH")
sub(a + 1.8, b, "296,000 + 4,100 + 840 + 2,800 = RM303,740")
a, b = T["loan"]; kicker(a + 0.1, b, "Full loan · tanpa DP · 2.3%"); heading(a + 0.15, b, "KIRA LOAN")
sub(a + 6.6, b, "(296,000 + 61,272) ÷ 108 bulan = RM3,308")
a, b = T["gaji"]; kicker(a + 0.1, b, "Jawapan"); heading(a + 0.15, b, "GAJI LAYAK")
sub(a + 3.0, b, "RM3,308.07 × 3 = RM9,924"); chip(a + 4.2, b, "KORANG LAYAK? KOMEN ↓")
open(W3 + "/reel/type.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Montserrat Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")

# ---------------------------------------------------------------- video: concat scenes (short champagne flash at cuts)
lst = W3 + "/reel/frames.txt"
with open(lst, "w") as f:
    for name, pat, n, s, a0 in SC:
        for i in range(1, n + 1):
            f.write(f"file '{pat % i}'\nduration {1 / FPS:.6f}\n")
fontsdir = "/home/user/Video-Claude/projects/honda-prelude/fonts"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", W3 + "/reel/mix_lim.wav",
                "-vf", f"fps={FPS},scale=540:960,ass={W3}/reel/type.ass:fontsdir={fontsdir},format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", OUT], check=True)
print("reel", OUT, f"{TOTAL:.2f}s")
