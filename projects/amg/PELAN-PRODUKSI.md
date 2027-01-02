# AMG: Lagenda Merah Yang Hilang · Pelan Produksi GABUNGAN (v2)

**Sumber utama:** brief *Prof Poji — Creative Direction & Production Brief* (Episod 01). Pelan v1 aku digabungkan ke dalamnya. Kalau bercanggah, **brief menang**, kecuali arahan tetap pengguna:
- Teks video dalam Bahasa Malaysia.
- **Tiada muzik.**
- **Footage Mercedes sebenar hanya di hujung video.**
- Preview dulu. Render akhir hanya bila pengguna kata "Render".

Status: **Gate 0 siap · Gate 1 separuh · Gate 2 (pilot) belum.** Tiada render akhir.

---

## A. Apa yang digabungkan

| Perkara | Dari brief | Dari kerja sedia ada | Keputusan gabungan |
|---|---|---|---|
| Struktur cerita | 6 bab, 32 syot | v1: 5 babak, 37 syot | **Guna 32 syot brief.** Idea v1 yang sesuai dimasukkan ke syot brief. |
| Masa syot | anggaran, belum disahkan | **penjajaran perkataan (whisper) sudah ada** (`vo_whisper.json`) | Semua sempadan syot dikunci pada perkataan sebenar dalam MP3 (jadual B). |
| A35 moden | model 3D tepat atau **foto unit sebenar** | **19 klip footage unit sebenar (4K60)** | Syot 27–32 guna footage sebenar: unit sebenar, odometer sebenar (5451 km), enjin sebenar. Tiada A35 3D generik. |
| Awal/tengah video | semua rekonstruksi 3D | arahan pengguna: footage di hujung sahaja | Syot 01–26 = 100% CG. |
| Enjin 1960-an | 300 SE, 6 silinder sebaris | `amg1.engine()` 6 silinder, baru dinaik taraf | Guna semula (ENGINE_1960S). |
| Pengasas A/M | 2 jurutera berbeza, rig, IK tangan | MPFB: Aufrecht & Melcher, IK tangan terbukti (ujian T1) | Guna semula. Pakaian ikut brief: A = kemeja kerja cerah + seluar gelap; M = pakaian kerja pudar + apron. |
| Red Pig 1971 | **model berlesen W109 300 SEL 6.8**, livery #35 disahkan | `sedan.py`: sedan prosedur generik #35 | **JURANG.** Sedan prosedur hanya pengganti sementara untuk pilot. Lihat D. |
| Spa 1971 | siang → senja → malam → subuh, pit, hutan Ardennes | ujian T2: malam hujan, asfalt basah, hujan, lampu limpah | T2 jadi asas syot 21 (malam). Siang/subuh dan pit perlu dibina. |
| Hilang dalam gelap | syot 25 | ujian T3: sedan menjauh dalam kabus | T3 jadi asas syot 25 (masa disesuaikan). |
| Basement | syot 11: 2 lelaki, lampu meja, kamera turun tangga | ujian T1: Melcher + ratchet + mentol | T1 jadi asas syot 11. Tambah Aufrecht, lampu meja dan tangga. |
| Bunyi | tiada muzik; SFX hanya jika diluluskan | foley disintesis sendiri (asli) | **Perlu kelulusan SFX.** VO sentiasa dominan. |
| Teks | putih + satu aksen merah, margin 10% | kapsyen satu perkataan y≈1420 | Kapsyen kekal di y≈1420. Teks grafik ikut brief, dalam BM. |

**Dibuang dari preview Bahagian 1 lama** (sebab melanggar peraturan kejujuran brief):
- A04 "LAPORAN KEHILANGAN": dokumen rekaan.
- A10 memo "DIBATALKAN": dokumen rekaan.
- A05 kalendar.
- Tajuk "KERETA AMG YANG HILANG" diganti dengan "LAGENDA YANG HILANG" (syot 02).

## B. Sempadan syot dikunci pada VO sebenar (MP3 126.85 s)

**Ketidakpadanan VO ↔ skrip (perlu keputusan pengguna):**
1. VO menyebut **"Alfred"** 3 kali (15.64 s, 39.20 s, 52.30 s). Skrip tulis "Aufrecht". Kapsyen akan tulis **Aufrecht**, tapi bunyinya tetap "Alfred". Pilihan: jana semula VO, atau biarkan.
2. VO menyebut **"Gross Aspah"** (55.58 s). Kapsyen: **Großaspach**.
3. Ucapan tamat pada 126.46 s. Fail MP3 126.85 s, jadi ada senyap ±0.4 s di hujung.

| # | Masuk–keluar (s) | Perkataan sebenar | Sumber | Nota gabungan |
|---:|---|---|---|---|
| 01 | 0.00–4.48 | "korang tahu tak … jadi terkenal" | CG baru | hidung W109 merah di bawah jalur cahaya; set gelap A02 diguna semula |
| 02 | 4.48–6.06 | "sebenarnya dah hilang tau" | CG baru | foto arkib (cetakan render CG kita sendiri, bukan gambar internet) → petak kosong; teks "LAGENDA YANG HILANG" |
| 03 | 6.06–9.26 | "sampai sekarang … dekat mana" | CG guna semula A03 | lantai kosong + kesan tayar; larut ke pelan kertas |
| 04 | 9.26–14.64 | "so ceritanya … dekat Mercedes" | CG guna semula A06 | luas; 2 lelaki di sisi dudukan enjin; juruteknik latar; "JERMAN · 1960-AN"; notis "REKONSTRUKSI 3D" |
| 05 | 14.64–17.86 | "seorang nama Aufrecht, seorang lagi Melcher" | CG (watak A06–A08) | syot berdua: A tengok pelan, M mengukur; label nama (sudah ada) |
| 06 | 17.86–20.80 | "kerja diorang … kereta lumba lah" | CG guna semula A09 | makro enjin + jarum tolok + jari melaras |
| 07 | 20.80–27.50 | "tapi satu masa tu … macam tu je" | CG guna semula A11 | alat diletak, laci ditutup, lampu padam |
| 08 | 27.50–31.78 | "kalau saya lah kan … hujung bulan" | CG baru | slip gaji (tiada angka), jam hujung syif |
| 09 | 31.78–35.28 | "tapi dia orang berdua ni, sayang gila dengan engine tu" | CG | toleh pada enjin → angkat peti alat |
| 10 | 35.28–38.30 | "so siang kerja macam biasa, balik kerja" | CG baru | siluet siang → malam, lap bingkai pintu |
| 11 | 38.30–40.88 | "turun basement rumah si Aufrecht, sambung buat sendiri" | CG dari ujian T1 | kamera turun tangga; 2 lelaki; lampu meja |
| 12 | 40.88–46.04 | "sekali tahun 65 … dekat Jerman" | CG baru | tangan lepas bonet → kereta lumba 1965 keluar padok; "1965" |
| 13 | 46.04–48.52 | "eh, boleh menang juara pula!" | CG baru | garisan penamat; "10 KEMENANGAN · 1965" |
| 14 | 48.52–51.12 | "tahun 67 … company sendiri" | CG baru | pintu bekas kilang dibuka; "1967 · BURGSTALL" |
| 15 | 51.12–54.52 | "A tu, Aufrecht. M tu, Melcher" | CG + tipografi | 2 pengasas, huruf A / M |
| 16 | 54.52–58.44 | "G tu, Großaspach … basement tadi tu" | CG baru | peta 3D Jerman Barat → Großaspach; "G · GROẞASPACH" |
| 17 | 58.44–65.12 | "saya dulu ingat … nama kampung je" | CG + tipografi | A M G bergabung; senyum kecil |
| 18 | 65.12–68.88 | "okey, yang ni part paling best. Tahun 71" | CG baru | pendedahan penuh Red Pig di garaj Spa; "1971 · LUMBA 24 JAM SPA, BELGIUM" |
| 19 | 68.88–74.72 | "dia orang masuk lumba 24 jam … sedan mewah tau" | CG | keluar garaj melepasi kereta lumba kecil; suspensi mampat |
| 20 | 74.72–79.96 | "warna merah … orang buat pergi meeting" | CG | sedan stok di halaman pejabat → padanan ke W109 lumba; "300 SEL 6.8 · ±1.6 TAN" |
| 21 | 79.96–82.46 | "bukan buat pergi litar. Last last" | CG dari ujian T2 | montaj laju di litar, siang → malam |
| 22 | 82.46–85.64 | "dapat nombor 2 keseluruhan, juara untuk kelas dia" | CG | "#2 KESELURUHAN" → "JUARA KELAS" |
| 23 | 85.64–89.02 | "yang peliknya … kena jual" | CG baru | pintu bengkel → hangar; "MATRA, PERANCIS" |
| 24 | 89.02–94.32 | "orang guna untuk tes tayar kapal terbang … hah, tayar kapal terbang!" | CG baru | padanan tayar kereta → tayar kapal terbang; "ILUSTRASI UJIAN TAYAR" |
| **25** | 94.32–97.22 | "lepas daripada tu, terus tak tahu pergi mana" | CG dari ujian T3 | menjauh ke gelap; "UNIT ASAL DIPERCAYAI HILANG" |
| **26** | 97.22–101.28 | "so, yang merah tu, memang korang tak boleh belilah" | CG baru | panel merah + kilau rim krom, kamera terkunci, jalur cahaya |
| **27** | 101.28–104.94 | "tapi, yang merah ni, boleh" | **footage 3782 → 3777** | padanan panel/pusat roda dengan 26; lap cahaya 2–4 bingkai; dedah penuh pada "boleh" (103.86) |
| **28** | 104.94–109.94 | "yang ni, Mercedes A35 tahun 2023, yang facelift-nya" | footage 3779 → 3781 → 3788 | "MERCEDES-AMG A35 · 2023 FACELIFT" selepas pendedahan |
| 29 | 109.94–113.20 | "engine 2 liter turbo, 306 kuda" | footage 3813 (enjin sebenar) | "2.0L TURBO · 306 PS" |
| 30 | 113.20–117.84 | "mileage dia … grade 4.5a" | footage 3792 (odometer sebenar 5451) → 3783 | "5,400+ KM · GRED 4.5A" |
| 31 | 117.84–122.16 | "harga dia, RM228,000, harga body, belum lagi on the road" | footage 3784 → 3791 | "RM228,000" + "HARGA BODI · BELUM OTR" (kekal lama di skrin) |
| 32 | 122.16–126.85 | "so kalau korang berminat … tekan link yang ada" | footage 3778 | "NAK TENGOK AUCTION REPORT? TEKAN LINK" + tanda Prof Poji |

Footage 3787, 3789, 3790, 3794, 3795, 3796 dan 3798 jadi simpanan untuk syot 28–32.
Footage sebenar dari lot kereta (siang mendung), bukan studio. Footage di-grade supaya nampak premium. Tiada model A35 3D.

## C. Gate 0: keupayaan sebenar
- **Perisian:** Blender 5.3.1 + **Cycles** (path tracing sebenar: GI, pantulan, transmisi, motion blur, DOF) + denoiser OIDN.
- **Aset boleh diimport:** glTF, FBX, OBJ, .blend.
- **Mesin:** **4 teras CPU, tiada GPU**, RAM 15 GB.
- **Masa render diukur:**
  - 1080×1920 @ 48 spp ≈ **4–4.5 min/bingkai**.
  - 540×960 @ 20–24 spp ≈ 20–40 s/bingkai.
- **Video penuh 60 fps:** ≈ 7,611 bingkai. CG (0–101.28 s) ≈ **6,080 bingkai**.
  - 1080p di sini ≈ **400–450 jam**. Tidak praktikal.
- **Pilihan render akhir** (keputusan pengguna):
  1. PC pengguna dengan GPU NVIDIA RTX (Blender percuma, skrip sama) ≈ 10–30 jam untuk 1080p60. **Disyorkan.**
  2. Di sini: 540×960 @ 60 fps ≈ 40–70 jam (dalam kelompok), dinaikkan ke 1080p. Mesti dilabel **bukan** kualiti akhir penuh.
  3. 30 fps: hanya dengan kelulusan. **Tiada interpolasi yang didakwa 60 fps.**
- **Lesen aset:**
  - Poly Haven CC0 (tekstur, HDRI, prop).
  - MPFB/MakeHuman CC0 (manusia).
  - Montserrat (OFL).
  - VO ElevenLabs dan footage milik pengguna.
  - Senarai fail penuh akan dieksport bersama projek.

## D. Senarai aset & jurang
| Aset brief | Status | Tindakan |
|---|---|---|
| HERO_1971_RED_PIG (W109 300 SEL 6.8) | ❌ tiada model berlesen. `sedan.py` generik (lampu, gril, bumbung tidak tepat W109) | **Pengguna beli/sediakan model berlesen** (.blend/.fbx/.glb), ATAU benarkan aku modelkan sendiri dari foto rujukan yang pengguna beri (dilabel "ilustrasi") |
| Livery #35 Spa 1971 | ⚠ dari ingatan sahaja | perlu foto rujukan |
| HERO_2023_A35 | ✅ footage unit sebenar | — |
| ENGINE_1960S | ✅ 6 silinder prosedur (dinaik taraf) | butiran karburetor/suntikan ikut rujukan jika ada |
| ENGINE_A35 | ✅ footage 3813 | — |
| FOUNDERS_A/M | ✅ MPFB + IK tangan | kelip mata/ekspresi muka perlu diuji; pakaian ikut brief |
| Kereta lumba 1965 (W112 300 SE) | ❌ | model berlesen, atau siluet neutral |
| Kereta lumba lain, garaj pit Spa, hutan | ❌ | siluet neutral prosedur + aset CC0 |
| Rig tayar kapal terbang, hangar | ❌ | prosedur (dilabel ilustrasi) |
| Tanda/logo Prof Poji | ❌ | pengguna beri fail (PNG/SVG) |
| Laporan lelong sebenar | ❌ (tidak perlu) | CTA sahaja, tiada dokumen palsu |

## E. Status gate
- **Gate 1 (4 still):**
  - (A) bengkel pengasas: ✅ ada still 1080×1920 (basement, Melcher + ratchet).
  - (B) dan (C) Red Pig: hanya dengan pengganti generik, **belum boleh diluluskan sebagai W109**.
  - (D) A35: ✅ bingkai footage sebenar.
- **Gate 2 (pilot):** syot 25–28, VO tepat 94.32–104.94 + ekor 0.6 s (≈ 11.2 s).
  - CG 25 dan 26 dirender 540×960 @ 60 fps sebenar. Ditambah 3 still penuh 1080×1920.
  - Pilot guna pengganti sedan sehingga model W109 tersedia. Dilabel dengan jelas.
- **Gate 3–5:** selepas pilot diluluskan.

## F. Keputusan yang diperlukan daripada pengguna
1. Model Red Pig: beli model berlesen, atau aku modelkan sendiri dari foto rujukan yang kau beri?
2. Laluan render akhir: PC GPU kau / di sini 540p / 30 fps?
3. SFX: boleh atau tidak (foley asli yang aku jana sendiri, perlahan di bawah VO)?
4. VO "Alfred" dan "Gross Aspah": biarkan, atau jana semula VO?
5. Fail logo Prof Poji.
