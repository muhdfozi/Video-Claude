"""Selaraskan token skrip (teks paparan) dengan masa VO -> captions.json.
Masa diambil dari transkripsi penuh vo_studio.wav (perkataan whisper), dipetakan ikut suku kata."""
import json, re, subprocess, numpy as np
from faster_whisper import WhisperModel
tl = json.load(open("timing_src.json")) if False else None
vt = json.load(open("vo_timing.json")); tml = json.load(open("timeline.json"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "vo/vo_studio.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).copy()
m = WhisperModel("small", compute_type="int8")
segs, _ = m.transcribe(a, language="ms", word_timestamps=True, condition_on_previous_text=False,
                       initial_prompt="karipap, ringgit, sen, tapak, tempahan awal, sejuk beku")
W = [(w.start, w.end) for s in segs for w in s.words]
ONES = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "lapan", "sembilan"]
def num_words(n):
    n = int(n); out = []
    if n >= 1000:
        k = n // 1000; out += (["seribu"] if k == 1 else num_words(k) + ["ribu"]); n %= 1000
    if n >= 100:
        h = n // 100; out += (["seratus"] if h == 1 else [ONES[h], "ratus"]); n %= 100
    if n >= 20: out += [ONES[n // 10], "puluh"]; n %= 10
    elif n >= 10: out += (["sepuluh"] if n == 10 else ["sebelas"] if n == 11 else [ONES[n - 10], "belas"]); n = 0
    if n: out += [ONES[n]]
    return out
def syl(tok):
    t = tok.lower().replace(",", "")
    words = []
    for part in re.findall(r"rm|\d+|[a-z\-]+", t):
        if part == "rm": continue
        if part.isdigit(): words += num_words(part); continue
        words.append(part)
    if tok.upper().startswith("RM"): words.append("ringgit")
    return max(1, sum(max(1, len(re.findall(r"[aeiou]+", w))) for w in words))
caps = []
for i, ln in enumerate(vt["lines"]):
    t0, t1 = ln["start"], ln["end"] + 0.15
    text = tml["lines"][i]["text"].replace("|", " ")
    toks = []
    for tk in text.split():
        emph = "*" in tk; tk = tk.replace("*", "")
        toks.append([tk, emph])
    # gabung "RM8,000" "sebulan" biasa; buang token kosong
    toks = [t for t in toks if t[0]]
    ws = [w for w in W if w[1] > t0 and w[0] < t1]
    if not ws: ws = [(t0, t1)]
    # paksi masa ucapan (buang jeda)
    segs_t = [(max(s, t0), min(e, t1)) for s, e in ws]
    total = sum(e - s for s, e in segs_t)
    weights = [syl(t[0]) for t in toks]; W_tot = sum(weights)
    def at(frac):
        x = frac * total
        for s, e in segs_t:
            if x <= e - s: return s + x
            x -= e - s
        return segs_t[-1][1]
    cum = 0
    for (tk, emph), wgt in zip(toks, weights):
        st = at(cum / W_tot); cum += wgt; en = at(cum / W_tot)
        caps.append({"w": tk, "t": round(st, 3), "e": round(en, 3), "emph": emph, "line": i})
json.dump(caps, open("captions.json", "w"), ensure_ascii=False, indent=0)
for c in caps[:40]: print(c["line"], f'{c["t"]:.2f}', c["w"])
print(len(caps), "token")
