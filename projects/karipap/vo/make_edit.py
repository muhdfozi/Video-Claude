"""Pilih take terbaik setiap ayat dari raw.m4a + kesan jeda dalaman -> vo/edit.json & timeline.json"""
import json, subprocess, numpy as np
SR = 16000
TEMPO = 1.15  # percepat sedikit, pitch kekal
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "vo/raw.m4a", "-af", f"atempo={TEMPO}", "-ac", "1", "-ar", "48000", "vo/raw_t.wav"], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "vo/raw_t.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
hop = 160; rms = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same")[::hop]) + 1e-9
db = 20 * np.log10(rms); floor = np.percentile(db, 10); thr = floor + 7
sil = db < thr
def snap_start(t):
    i = int(t * 100); lo = max(0, i - 10); hi = i + 40
    for j in range(lo, hi):  # bunyi pertama
        if not sil[j] and not sil[j + 1] and not sil[j + 2]: return max(0, j / 100 - 0.06)
    return t
def snap_end(t):
    i = int(t * 100)
    for j in range(i + 15, i - 50, -1):
        if not sil[j] and not sil[j - 1] and not sil[j - 2]: return j / 100 + 0.06
    return t
LINES = [  # (mula, tamat, teks) — take terpilih
 (0.0, 6.9, "Nak untung bersih *RM8,000* sebulan, jual *karipap* je. | Berapa biji kena jual *sehari?*"),
 (7.3, 8.75, "Jom kira *betul-betul.*"),
 (9.3, 18.25, "Untuk *100 biji* karipap: | tepung, marjerin, kentang, bawang, rempah, minyak goreng, gas, dan plastik."),
 (18.25, 24.95, "Semua sekali lebih kurang *RM40.* | Maknanya, kos satu karipap, *40 sen.*"),
 (30.0, 34.1, "Jual *seringgit*, untung kasar *60 sen* sebiji."),
 (34.6, 46.5, "Tapi tunggu. Ada kos bulanan: | sewa tapak, gaji pembantu, minyak kereta, bil api air, dan lesen. | Semua sekali, *RM2,800* sebulan."),
 (47.1, 55.7, "Jadi, *8,000* tambah *2,800.* | Kau perlukan untung kasar *RM10,800.*"),
 (72.9, 78.1, "Bahagi *60 sen*, jadi *18,000* biji karipap sebulan."),
 (78.0, 86.6, "Kalau niaga *26 hari*, itu hampir *700 biji* sehari."),
 (91.9, 101.1, "Tapi bukan semua habis. | Jadi kena buat *750*, jual *720* sehari."),
 (110.8, 123.3, "Jualan sebulan, *RM18,720.* | Tolak kos bahan, tolak kos bulanan. | Baki, *RM8,120.* Lepas target!"),
 (130.2, 134.7, "Untung bersih sebenar satu karipap? | Cuma *43 sen.*"),
 (140.6, 149.55, "Tapi macam mana kalau tapak kau, orang tak lalu? | Atau tak mampu bayar sewa? | Ni cara jual karipap *tanpa tapak.*"),
 (175.0, 184.0, "Cara pertama: letak karipap kat *kedai orang.* | Kedai runcit, kantin kilang, kedai serbaneka stesen minyak."),
 (190.1, 196.1, "Tapi biasanya kedai ambil *25 sen* sebiji. | Untung kau tinggal *35 sen.*"),
 (196.1, 206.6, "Kalau 720 biji sehari, potongan tu *RM4,680* sebulan. | Lagi mahal dari *sewa tapak!*"),
 (210.6, 216.9, "Ini supaya orang *kenal* karipap kau. | Tampal sticker *QR WhatsApp* dekat setiap plastik."),
 (217.3, 229.6, "Cara kedua: *tempahan awal.* | Ambil order waktu malam, hantar pagi ke pejabat, sekolah, dan kilang. | Untung penuh *60 sen*, tak ada yang terbuang."),
 (237.4, 246.6, "Cara ketiga: karipap *sejuk beku.* | Satu pek 20 biji, *RM15.* | Mak-mak beli, simpan dalam peti sejuk."),
 (247.4, 255.3, "Cara keempat: *tempahan majlis.* | Kenduri, mesyuarat, tahlil. | Sekali order, *400 biji.*"),
 (277.2, 288.7, "Gabung semua: | *420* tempahan awal, *200* letak kat kedai, | *12 pek* sejuk beku sehari, dan *5 majlis* sebulan."),
 (289.0, 298.3, "Tolak kos tanpa tapak, *RM2,600.* | Untung bersih, *RM8,254.*"),
 (298.3, 307.5, "Tapi perasan tak? Kena buat hampir *940 biji* sehari. | Lebih banyak dari ada tapak."),
 (319.3, 324.5, "Sebab tu, tapak bukan masalah utama. | Masalahnya… *pelanggan tetap.*"),
 (332.4, 339.8, "Letak kat kedai, supaya orang kenal. | Tempahan awal, untuk untung. | Sejuk beku, untuk pendapatan stabil."),
 (340.95, 343.6, "Kau pilih cara mana? | *Komen* kat bawah!"),
]
starts, ends, gaps = [], [], []
for s, e, _ in LINES:
    s2, e2 = snap_start(s / TEMPO), snap_end(e / TEMPO)
    starts.append(round(s2, 2)); ends.append(round(e2, 2))
    # jeda dalaman > 0.28s -> dipendekkan
    i0, i1 = int(s2 * 100) + 5, int(e2 * 100) - 5; j = i0
    while j < i1:
        if sil[j]:
            k = j
            while k < i1 and sil[k]: k += 1
            L = (k - j) / 100
            if L > 0.30: gaps.append([round(j / 100, 2), round(k / 100, 2), 0.2 if L > 0.7 else 0.16, ""])
            j = k
        j += 1
ed = {"source": "raw_t.wav", "tempo": TEMPO, "note": "Take terbaik dipilih dari 5:45 rakaman. Ayat '2 biji setiap minit' dibuang (disebut '20'); klausa 'bukan untuk besar' dibuang.",
      "lineStarts": starts, "lineEnds": ends, "innerGaps": gaps, "fullBeatLines": [0, 12, 13], "lineGapRange": [0.12, 0.3]}
json.dump(ed, open("vo/edit.json", "w"), indent=1)
tl = {"title": "Untung RM8,000 jual karipap", "bpm": 110, "beatsPerBar": 4, "fps": 24, "width": 1080, "height": 1920,
      "lines": [{"text": t} for _, _, t in LINES]}
json.dump(tl, open("timeline.json", "w"), indent=1, ensure_ascii=False)

print(len(gaps), "jeda")
