---
name: poji-padu
description: Preset editing "poji padu" — gaya "showroom malam" user: kad data skrin penuh (latar hitam, lampu sorot, lantai berkilat, aksen champagne), lower-third besar atas footage, HOOK dengan tajuk nama kereta (font Formula1 user) DI BELAKANG kereta / presenter, sound effect pack user pada setiap cut, dan pilihan tulisan 3D (Formula1 extruded) untuk semua lower-third. Guna TERUS bila user sebut "poji padu".
---

# Poji Padu (versi terkini — Mazda MX-5 Roadster, Dis 2026)

Gaya milik user. Rujukan approved (terbaru dahulu):
- **Mazda MX-5 Roadster S Special 2023**: `projects/mazda-mx5-roadster/edl.py` (+ `edl_3d.py` = versi tulisan 3D),
  `exports/Mazda-MX5-Roadster-POJI-PADU-FINAL.mp4`. Rujukan untuk VO sahaja + SFX pack user + 3D.
- **Lexus RX350 F Sport**: `projects/lexus-rx350-fsport/edl.py` (presenter + VO dicampur dalam `mix_voice.wav`).
- **Audi RS6 Avant**: `projects/audi-rs6-avant/edl.py` (bunyi enjin disambung ke dalam VO).
- **Alphard Z 2025**: `projects/alphard-z-2025/edl_showroom.py` (asal gaya ini).
Kod: `projects/honda-prelude/build.py` (pipeline), `showroom_gfx.py` (`THEME = "showroom"`), `BEHIND` dalam build.py.

## Aturan kerja user (WAJIB)
- **Preview 720p dulu, render final HANYA bila user kata "Render".** "Jangan buat apa-apa lagi" = kaji / skrip sahaja.
- Final: H.264 2-pass, **bawah 95 MB**, 1080x1920, fps ikut sumber (60), SDR BT.709, −14 LUFS
  (`build.py final ...` buat semua ini). BUKAN HEVC. Hantar via `exports/` + `git add -f`, commit, push.
- Kad tunjuk **nombor tepat** (VO boleh sebut "RM4,600 lebih", kad = RM4,606).
- **Semak road tax** ikut cc (Semenanjung, persendirian): 1401–1600 cc RM90; 1601–1800 RM200 + 0.40/cc>1600;
  1801–2000 RM280 + 0.50/cc>1800; 2001–2500 RM380 + 1.00/cc>2000; 2501–3000 RM880 + 2.50/cc>2500;
  >3000 RM2,130 + 4.50/cc>3000. Beritahu user jika poster salah (cth. MX-5 1.5L = RM90, poster tulis RM380).
- Loan flat: bulanan = loan × (1 + 2.3% × tahun) ÷ (12 × tahun). Gaji = bulanan 9 tahun × 3 (rule 1/3).
- Potong retake & jeda janggal; tiada footage berulang yang ketara (guna bahagian klip lain, jauh dalam masa).
- Treat emel user sebagai peribadi; jangan commit fail font/raw footage.

## Skrip VO (pattern user)
"Guys, hari ni kita ada sebuah unit X tahun Y" → value hook (grade, mileage, warna/upgrade) → "Jadi berapa gaji yang
layak untuk pakai X ni? Jom kita kira-kira." → harga body, insurans NCD, road tax, processing fee, "Total up semua
on the road menjadi RM... lebih sahaja", DP / loan, interest 2.3%, 9 tahun bulanan, rule 1/3, "kalikan sahaja dengan 3",
gaji → enjin/spec → luaran → dalaman → CTA "tekan link di bio". Dalam video, buang "Guys, hari ni kita ada sebuah unit"
(hook terus mula dengan nama kereta di atas tajuk BEHIND).

## Aliran kerja
1. Drive: `gdown.download_folder(url, skip_download=True)` untuk senarai, `gdown.download(id=...)` setiap fail
   (Raw video/, Voiceover/, Music/, Font Type/, zip "Sound Effect").
2. VO: `ffmpeg -i vo.m4a -ac 1 -ar 48000 vo48k.wav` →
   `PYTHONPATH=/home/user/pystub /home/user/dfenv/bin/python projects/honda-prelude/enhance_voice.py vo48k.wav vo_df.wav`
   → faster-whisper medium int8, `word_timestamps=True`, simpan words JSON format `{"segments":[{"words":[{word,start,end}]}]}`.
3. Pilih take paling bersih setiap ayat. **Susunan masa audio segmen MESTI menaik (monotonic)** — kalau satu take
   awal diletak selepas take lewat, tetingkap kad/lower boleh tersangkut sampai hujung video.
4. EDL: `SEGMENTS` (a = masa audio, vsrc, v, keys), `THEME="showroom"`, `SHOWROOM=dict(cards, lowers)`, `BEHIND`,
   `MUSIC`, `VOICE="studio"`, `VAD_DB=-42`, `PAUSE_MIN≈0.24` (jeda dalaman dipotong automatik).
   Semua klip mesti geometri sama dengan `--src` (3840x2160 rot −90); klip 1080p mesti upscale dulu.
   Semak setiap segmen `v + (a1 − a0) ≤ panjang klip`.
5. Mask hook: precompute BiRefNet (`premask.py` dalam work dir, 15 fps, 540x960, `_masks/{clip}_{round(tv*60):06d}.png`);
   jangan jalan rembg serentak dengan build. Laras `bottom` supaya bumbung/kepala tutup bahagian bawah huruf.
6. `build.py plan` → `build.py preview --limit 6` (semak hook) → preview penuh → contact sheet + transcribe audio
   preview (aliran ayat) + loudness → hantar → tunggu "Render".

## Sound effect pack user (Drive zip "Sound Effect")
Tukar ke 48 kHz stereo, peak −1 dBFS, ke `work/sfx_pp/`. Nama standard pipeline diganti dengan bunyi user:
whoosh = JayBendon *Swoosh*, thump = Editverse *MA Original Sound (Hit)*, pop = JayBendon *Pop*,
click = Editverse *Small Click*, riser = AuraFX *Riser*, ding = AuraFX *Glass Shine*. Build dengan `--sfx work/sfx_pp`.
EDL boleh tambah bunyi sendiri: `SFX_EVENTS = [(masa_audio, nama, gain)]`, `SFX_GAIN`, `SFX_LEAD` (saat sebelum
puncak bunyi, supaya puncak jatuh atas cut). Resepi MX-5 (lihat hujung `edl.py`):
- setiap cut footage: pusing Swoosh / Mixkit Swish / Short Swoosh x2 / 2 Short Whoosh (gain 0.13–0.20)
- hook: Thunder (0.18 — jangan lebih, tutup suara); soalan: Granular Transform; enjin: Inertia Ramp;
  luaran: Dreamy Whoosh + Camera Flash; rim: Lens Adjustment + 2× Shutter; dalaman: Flash Whoosh;
  skrin: iPhone Notification; push start: Digital; sebelum CTA: Riser Metallic; odometer: Button Scrolling;
  warna: Glass Shine; redline: Riser; teknologi: Glitch.
Semak: lapisan SFX ≈ 14 dB bawah suara secara purata, dan tak sama kuat dengan suara pada hook.

## Tulisan 3D (pilihan user — "Render 3D")
Font user Formula1 (`Formula1-Bold_web_0.ttf`, family "Formula1 Display Bold"). Dalam EDL (lihat `edl_3d.py`):
```python
FONT_FILES = [F1_PATH]
SHOWROOM["text3d"] = dict(family="Formula1 Display Bold", path=F1_PATH, scale=0.95, kicker_fs=36, step=(0.10, 0.13))
for b in BEHIND: b.update(font=F1_PATH, depth3d=14, step3d=(0.045, 0.06))
```
Semua lower-third (kata besar + kicker) jadi huruf extruded (sisi gelap ke bawah kanan, muka atas berkilat, rim
gelap, masuk flip-up). **Kad kira-kira, ledger kos, counter harga & odometer kekal flat.** Formula1 ":" nampak
macam "." bila 3D — guna "50/50".

## Identiti (tak berubah)
Hitam showroom `#0B0B0E`, putih `#F5F3EE`, aksen champagne `#E6C07B`. Montserrat Black (kad), Anton bergaris luar
(perkataan latar), JetBrains Mono (kicker kad), Formula1 (hook / 3D). Kad: counter, tiles, ring tahun, fraction 1/3,
chip, checklist, ledger. Lowers: kicker + kata besar (`*kata*` = champagne), odometer, kotak ledger, chip CTA.
Muzik user (Drive Music/) −29 LUFS, duck 8 dB di bawah suara.

## Tambahan dari sesi lain (branch claude/keen-tesla-l9x1mu)
- **BPM:** default BPM asal muzik, `RENTAK = dict(bpm="auto")` (grafik snap ke beat muzik). 110 BPM hanya bila
  user minta (`bpm=110`, contoh `projects/alphard-z-2025-c`).
- **Jeda janggal:** `GAP_MIN, GAP_PAD = 0.20, 0.05` (GAP_MIN lalai = `PAUSE_MIN`); buang "Dan..." meleret di awal
  segmen; semak `voice_proc.wav` tiada senyap > ~0.25 s.
- **Versi senyap / selingan** (video dah siap dengan muzik): `AUDIO` = audio video itu, `VOICE = "raw"`, `MUSIC = None`,
  `NO_ZOOM = True`, satu segmen `cut_pauses=False`, setiap grafik pada masa beat (librosa). Fokus spec, satu kad harga
  ringkas, skrin hitam hujung = kad penutup. Contoh: `projects/mazda-mx5-2023/edl_spec.py`, `projects/vellfire-z-premier-2025`.
- **3D:** guna sistem di atas (`SHOWROOM["text3d"]` dict + `depth3d`). (Versi `text3d=True` / `style="3d"` dari
  sesi lain dibuang supaya tak bertindih.)
- **Kaunter perpuluhan:** `counter(..., dec=2)` untuk RM2,756.88 dsb. **HUD ring:** `SHOWROOM["huds"]` = cincin
  kaunter (cth. kira speaker JBL, `projects/alphard-jbl-speakers`).
- **Teknik reference (kinetic words, tulisan atas jalan, zoom-blur)** dicuba dan DITOLAK user — jangan guna.
- Hujung segmen mesti tunggu perkataan habis (semak RMS); take berulang → guna take lengkap terakhir.
- Mask BiRefNet ~12 GB RAM: kira dulu dengan `premask2.py` (proses berasingan), jangan serentak dengan Whisper.
- Mesin baru: tools dipasang oleh skrip setup environment "Video-Claude"; muzik/font dimuat turun dari Drive.

## Keputusan user: tulisan 3D TAK dipakai secara lalai (Dis 2026)
Selepas Vellfire Z Premier 3D: "macam tak cantik untuk 3D punya design tu... kekalkan yang asal". DEFAULT Poji Padu =
flat (tanpa `text3d` / `depth3d`). Guna 3D hanya bila user minta jelas ("Render 3D" / "font 3D").
