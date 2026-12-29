# POJI ANIMATION — resipi gaya video

> Bila pengguna sebut **"Poji animation"**, ikut dokumen ni dari mula sampai habis.
> Rujukan pelaksanaan lengkap: **`projects/gr86/`** (Toyota GR86 RC 2024, siap Dis 2026).
> Salin enjin dari situ, tukar babak sahaja.

---

## 1. Apa itu Poji animation

Video jualan atau review **9:16 portrait** untuk TikTok, IG dan FB, sekitar 1:30–2:30. Ia terdiri daripada:

- **Voice over pengguna sendiri**, disunting jadi bunyi studio. Video *ikut ayat dalam rakaman, bukan skrip*, kalau kedua-duanya berbeza.
- **Animasi vektor canvas** untuk konsep (spek, perbandingan, ikon, "kereta kosong").
- **Footage sebenar pengguna** untuk bukti (mod, dalaman, enjin, meter).
- **Overlay grafik** yang dikunci pada *setiap perkataan* VO: label besar, chip, cop, bulatan, kiraan nombor.
- **Gaya penyampaian:** kelakar santai Bahasa Malaysia, dengan punchline dan callback, dan berakhir dengan kad harga serta CTA.

## 2. Aliran kerja dengan pengguna (WAJIB)

1. **Bahasa Malaysia** sahaja dalam semua teks dan jawapan. Jangan guna perkataan Indonesia.
2. Pengguna beri brief dan link Google Drive. Dalam Drive ada Raw Video, Voiceover, Fonts, Music, Sound Effect dan kadang-kadang Video Effects. Muat turun guna `gdown.download_folder(id=…)` ke `projects/<nama>/raw/`, yang di-gitignore.
3. **Bahagi video kepada 4–6 bahagian** (±20–35 s setiap satu). Biasanya satu bahagian = 2 babak.
4. **Preview kecil satu bahagian pada satu masa:** 720×1280 MP4 + contact sheet 5×2 JPG, dihantar dengan SendUserFile.
   - Tunggu pengguna kata **"okey"** baru buat bahagian seterusnya. Kalau dia beri pembetulan, betulkan dan preview semula bahagian itu.
   - Kalau dia minta beberapa bahagian "sekali jalan", hantar semuanya serentak.
5. **Jangan render akhir** selagi pengguna tak kata **"Render" / "okay render" / "render terus"**.
6. Render akhir **1080×1920**. Lepas tu tawarkan:
   - thumbnail 1080×1920 (`output/<nama>_thumbnail.jpg`)
   - caption dengan hashtag (`output/<nama>_caption.txt`), **juga tampal teksnya terus dalam chat**
   - versi 4:5 (1080×1350) kalau diminta
7. Commit dan push enjin/skrip. Jangan commit `raw/`, `build/`, `output/`, font berbayar atau gambar keluarga.
8. **Jangan guna gambar dari internet.** Guna footage pengguna atau lukisan vektor sendiri sahaja.
9. Patuhi kekangan brief, contohnya "jangan tunjuk harga/mileage sebelum babak akhir" atau "saat pertama mesti ada teks X".

## 3. Spesifikasi teknikal

| Perkara | Nilai |
|---|---|
| Kanvas reka bentuk | 1080×1920; diskala `SC = OW/1080` |
| Preview / akhir | 720×1280 crf 21 veryfast / 1080×1920 crf 16 slow, 30 fps |
| Footage | Frame diekstrak ke `build/foot/<id>/%04d.jpg` (720) & `build/foot1080/<id>` (akhir), fps asal |
| Kapsyen | **y = 1420/1920**, iaitu di atas zon caption media sosial. Font Montserrat ExtraBold Italic 76px, 1–3 patah sekali, kata kunci **merah** |
| Kawasan selamat teks | Tajuk/label pada y 250–800; elak 1500+ (UI apl) dan tepi < 60 px |
| Loudness | −14 LUFS, true peak ≤ −1 dBTP |
| Muzik | Fail pengguna, volume ~0.30, *sidechain duck* bawah VO |
| SFX | Pek pengguna, setiap pop/label/cut ada bunyi (pop, hit, whoosh, shine, notif, shutter, count, click) |

### Font (dari Drive pengguna)

- **'Euro'** (Eurostile Extended Black) untuk tajuk dan label besar. Fail asal ada cmap rosak, jadi baiki dengan `projects/gr86/fix_font.py`.
- **'F1'** (Formula1 Bold) untuk subtajuk dan teks teknikal yang diberi *tracking*.
- **'Mont'** (Montserrat ExtraBoldItalic) untuk kapsyen.

### Palet (GR86)

Gunakan warna yang ikut subjek; GR86 = merah:

- MERAH `#E0141B`
- HITAM `#0A0B0E`
- PUTIH `#F5F5F3`
- KELABU `#9AA0A8`
- Kapsyen kata kunci `#FF2B2B`
- Tanda ✓ hijau `#1fa35b`

## 4. Bahasa visual Poji

- **Saat pertama mesti ada teks hook** (soalan). Video tak boleh mula dengan skrin kosong.
- **Setiap perkataan penting ada aksi:**
  - label besar 2 baris (atas putih, bawah merah, stroke hitam)
  - chip pil (merah atau putih) yang sedikit condong
  - cop "SKIP" / "MANUAL SAHAJA" yang jatuh dari besar
  - bulatan yang dilukis sekeliling objek
- **Punch-in zum** pada setiap cut footage (1.07 → 1.0). **Snap zoom** ke butiran pada perkataan kunci (contoh "nut" → nat merah).
- **Whip zoom + kilat** antara babak. Grain halus dan vignette sepanjang video.
- **Animasi vektor** untuk konsep yang tak ada footage, contohnya:
  - kereta sisi dilukis dengan kod (bukan gambar internet)
  - susunan RZ / SZ / RC
  - gate gear manual
  - ikon speaker / radio / enjin boxer
- **Transisi kreatif dari footage**, contohnya gerak tangan pengguna (IMG_3734) dibuka sebagai bulatan yang mendedahkan kereta sebenar.
- **Callback:** benda yang "tiada" di awal muncul semula sebagai ✓. Contoh: "TIADA RADIO" bertukar jadi "SKRIN TOUCH ✓".
- **Lawak visual:** baju tergantung pada wing ("boleh jemur baju"), tanda "?" berpusing (pencuri pening) dan overlay kamera REC yang dipangkah ("bukan untuk bergambar").
- **Punchline:**
  - zoom perlahan pada objek kelakar (tow hook kucing)
  - teks besar
  - **±1 s senyap penuh**, iaitu muzik + SFX dimatikan melalui `window.MUSIC_MUTE`
- **Babak penutup:**
  - montaj polaroid / tajuk model
  - kiraan naik mileage
  - kad harga, dengan nombor mengira naik dan "BELUM ON THE ROAD"
  - senarai mod bertambah satu-satu + "MODAL = RM ???"
  - "YANG MANA PALING MINAT?" + butang "TEKAN LINK" berdenyut
  - pudar ke hitam

## 5. Suntingan VO "studio"

Fail: `projects/gr86/vo/make_edit.py` dan `tools/vo_studio.py`.

1. **`atempo`** ~1.05–1.08 untuk capai sasaran durasi. Pic suara kekal.
2. **Pilih take terakhir yang lengkap** untuk setiap babak (`SEGS` = mula/tamat dalam rakaman asal).
   - Buang restart, gagap dan ayat yang pengguna tak mahu. Cari sempadan dengan analisis RMS.
3. Mampatkan jeda dalam ayat > 0.32 s jadi 0.18–0.22 s.
4. Rantai penapis studio: HPF, de-ess, EQ, kompresor, limiter.
5. Ayat diletak pada grid beat. `extraGap` diguna untuk jeda dramatik (contoh 1.15 s sebelum babak akhir).
6. **faster-whisper** memberi masa setiap perkataan → `vo_timing.json`. Semua animasi dikunci dengan `Wd(ayat, 'perkataan', ke-n)`.
   - Hantar numpy array (bukan fail wav) kepada whisper.
7. Teks dalam `SEGS`: `*kata kunci*` untuk warna merah, `|` untuk pecahan kapsyen.

## 6. Paip (salin dari `projects/gr86/`)

```
projects/<nama>/
  scene.html, scene.js   # canvas; helper di atas, BABAK n di bawah, scheduleScenes() + SFX
  render.js              # preview <t0> <t1> | final | stills t1 t2 ...
  mix.py                 # VO + muzik(duck, mute) + SFX -> mp4, loudnorm -14
  part.sh                # bash part.sh <no> <t0> <t1> -> output/<nama>_bahagian<no>.mp4/.jpg
  fix_font.py            # baiki font Eurostile
  vo/make_edit.py        # pilih take + tempo -> vo/edit.json, timeline.json
```

Perintah:

```bash
cd projects/<nama> && python3 vo/make_edit.py && cd ../.. && python3 tools/vo_studio.py projects/<nama>
node projects/<nama>/render.js stills 12.0 15.5 ...     # semak susun atur dulu (build/stills)
bash projects/<nama>/part.sh 1 0 24.35                   # preview kecil bahagian 1
# ekstrak footage 1080 ke build/foot1080, kemudian:
node projects/<nama>/render.js final && python3 projects/<nama>/mix.py 0 <DUR> output/<nama>_final.mp4 projects/<nama>/build/video.mp4
```

Helper yang boleh guna semula dalam `scene.js`:

- **Teks dan label:** `txt`, `chip`, `stamp`, `bigLabel`, `ring`, `win`
- **Footage dan kamera:** `drawShots` (shot list + kunci zum), `zoomAt` (zum lancar / 'snap'), `drawCover`, `grade`, `footFrame`
- **Latar dan kesan:** `studio`, `grain`, `vignette`, `flash`
- **Kapsyen:** `buildCaps` / `captions`
- **Objek khas:** `priceCard`, `polaroid`, `viewfinder`

## 7. Senarai semak sebelum hantar preview

- [ ] Tiada teks melimpah tepi skrin. Semak contact sheet; kecilkan saiz kalau perlu.
- [ ] Label tak bertindih dengan kapsyen (y 1420) atau objek utama.
- [ ] Bulatan atau sorotan betul-betul pada objek, dan hilang bila topik bertukar.
- [ ] Harga / grade / mileage tak muncul lebih awal daripada yang dibenarkan brief.
- [ ] Ejaan nama jenama tepat ikut pengesahan pengguna (contoh "GT WING CARBON FIBER · RESULT JAPAN", "WORK").
- [ ] Bunyi senyap punchline betul-betul senyap (semak dengan `volumedetect`).
- [ ] Loudness −14 LUFS.

## 8. Thumbnail & caption

- **Thumbnail:**
  - frame footage paling menonjol
  - gradien gelap di atas
  - hook (putih + blok merah condong)
  - chip model di bawah
  - **tanpa harga**, supaya orang tonton video
  - Skrip contoh: `projects/gr86/thumb.py` (PIL; `python3 projects/gr86/thumb.py output/x.jpg` dari dalam projects/gr86).
- **Caption:**
  - hook soalan
  - 2 ayat konteks
  - senarai ✅ mod
  - 🚗 model / 📍 mileage / 💰 harga
  - ajakan "kira sendiri modal"
  - soalan untuk komen
  - "tekan link di bio"
  - ~15 hashtag (#fypmalaysia, model, jenama mod)
  - Sertakan versi pendek. **Tampal dalam chat**, bukan fail sahaja.
