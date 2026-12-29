"""Pilih take terakhir yang lengkap bagi setiap babak dari raw.m4a -> vo/edit.json & timeline.json
  cd projects/gr86 && python3 vo/make_edit.py"""
import json, subprocess, numpy as np
SR = 16000
TEMPO = 1.07  # percepat sedikit (pitch kekal) supaya ~2:15
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "vo/raw.m4a", "-af", f"atempo={TEMPO}", "-ac", "1", "-ar", "48000", "vo/raw_t.wav"], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "vo/raw_t.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
hop = 160; rms = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same")[::hop]) + 1e-9
db = 20 * np.log10(rms); floor = np.percentile(db, 10); thr = floor + 8
sil = db < thr
def snap_start(t):
    i = int(t * 100)
    for j in range(max(0, i - 15), i + 40):
        if not sil[j] and not sil[j + 1] and not sil[j + 2]: return max(0, j / 100 - 0.06)
    return t
def snap_end(t):
    i = min(int(t * 100), len(sil) - 4)
    for j in range(min(i + 15, len(sil) - 1), i - 50, -1):
        if not sil[j] and not sil[j - 1] and not sil[j - 2]: return j / 100 + 0.08
    return t
# (mula, tamat, babak, teks) — take terakhir yang lengkap
SEGS = [
 (1.48, 14.12, 1, "Ada orang beli *GR86*, | tapi dia pilih yang paling *kosong* sekali. | Rim besi, speaker ada *2 biji* je, | radio pun *tak ada.* | Mesti korang ingat dia tak ada bajet kan? | Kau *tunggu* dulu."),
 (15.64, 28.28, 2, "So GR86 ni ada *3 spek.* | *RZ* yang paling penuh, *SZ* yang tengah, | dan *RC* yang paling bawah. | Kalau kau tengok atas kertas, | memang orang akan *skip* RC ni."),
 (62.85, 84.10, 3, "Tapi yang peliknya, enjin dia Toyota *tak usik* pun. | Sama je dengan yang paling mahal, | *2.4 boxer*, buat sekali dengan *Subaru.* | *LSD* pun ada. | *Manual* pula tu, sebab RC ni memang tak ada auto. | So basically Toyota bagi korang *kereta kosong.* | Yang lain tu, pandai-pandai korang lah."),
 (108.94, 126.88, 4, "And then, *jadilah macam ni.* | Rim besi tu dah tak ada dah. | Dah gantikan dengan sport rim *Work.* | Nut dia pun dah warna *merah.* Memang lain macam. | Belakang tu dah letak *GT wing carbon* Japan. | Besar dia, memang ya ampun. | Memang boleh *jemur baju* rasanya."),
 (183.74, 201.18, 6, "Masuk pulak bahagian dalaman, | seat dia dah tukar kepada *Bride.* | Tapi bahagian driver sahaja, | passenger masih lagi seat yang asal. | Steering *Momo*, dan radio yang takde tadi tu, | sekarang dah ada *screen*, boleh touch. | Okay, yang ini saya sendiri pun *tergelak.*"),
 (204.56, 213.46, 7, "Kemudian steering dia *boleh cabut.* | Serius, boleh cabut. Bawa balik rumah. | Kalau orang nak curi pun *pening kepala*, | mana nak jumpa steering dia."),
 (219.46, 229.74, 8, "Buka bonet pula pun sama juga. | Dia dah pasang *strut bar* dengan *camber plate* sekali. | So yang ini bukannya pasang saja-saja untuk bergambar. | Memang ada *fungsi* dia."),
 (253.58, 266.10, 9, "Tapi dalam banyak-banyak tu, | korang tahu tak yang mana paling saya suka? | Cuba tengok bawah ni. | Ada *tow hook*, dia bentuk *kucing.* | Kereta ni punyalah garang, ada GT wing, segala bagai. | Tapi belakang ni... ada *kucing.*"),
 (267.70, 293.70, 10, "So ini adalah *GR86 tahun 2024*, | spek *RC*, mileage baru *19,000* lebih sahaja. | Harga nak jual *RM150,000* sahaja, | belum lagi on the road. | Kalau korang nak beli RC kosong, | pas tu pasang satu-satu macam kereta ni, | korang cuba kira sendiri *modal* dia berapa. | So, yang mana paling minat? | Macam biasa, tekan link yang ada."),
]
starts, ends, gaps = [], [], []
for s, e, _, _ in SEGS:
    s2, e2 = snap_start(s / TEMPO), snap_end(e / TEMPO)
    starts.append(round(s2, 2)); ends.append(round(e2, 2))
    i0, i1 = int(s2 * 100) + 5, int(e2 * 100) - 5; j = i0
    while j < i1:
        if sil[j]:
            k = j
            while k < i1 and sil[k]: k += 1
            L = (k - j) / 100
            if L > 0.32: gaps.append([round(j / 100, 2), round(k / 100, 2), 0.22 if L > 0.7 else 0.18, ""])
            j = k
        j += 1
# jeda antara babak; 1 saat senyap selepas punchline kucing (sebelum babak 10)
extra = {str(i): 0.45 for i in range(1, len(SEGS))}; extra["8"] = 1.15
ed = {"source": "raw_t.wav", "tempo": TEMPO, "note": "Take terakhir yang lengkap dipilih dari 4:54 rakaman.",
      "lineStarts": starts, "lineEnds": ends, "innerGaps": gaps, "fullBeatLines": [], "lineGapRange": [0.1, 0.3], "extraGap": extra}
json.dump(ed, open("vo/edit.json", "w"), indent=1)
tl = {"title": "GR86 RC 2024", "bpm": 120, "beatsPerBar": 4, "fps": 30, "width": 1080, "height": 1920,
      "lines": [{"text": t, "scene": sc} for _, _, sc, t in SEGS]}
json.dump(tl, open("timeline.json", "w"), indent=1, ensure_ascii=False)
print(len(gaps), "jeda dipendekkan")
