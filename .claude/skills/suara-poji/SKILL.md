---
name: suara-poji
description: Tone & suara user (Fauzi, jual kereta recon/used di TikTok) — cara dia bercakap, susunan ayat, frasa tetap, kamus salah-dengar Whisper, dan template skrip VO / hook / CTA dalam suara dia. Guna SETIAP KALI menulis skrip voiceover, hook, keypoint, teks kad atau CTA untuk video user, memilih take/ayat semasa edit raw, atau bila user bagi "raw video + detail" sahaja dan minta video siap.
---

# Suara Poji

Dikaji daripada suara asal user (transcript Whisper): `projects/alphard-z`, `gr86-gaji`, `honda-jade`,
`honda-prelude`, `mercedes-cla`, `mercedes-cla-v2`, `vellfire-z/voiceover_words.json`, dan VO Audi RS6
(`projects/audi-rs6-avant/edl.py`). Fail-fail ini ada dalam branch `claude/exciting-curie-9vksnq`.

**Sumber terbaru (Dis 2026), 5 video TikTok user yang dah upload** (gaya poji padu, paling tepat untuk video baru):
Porsche 911 992 FL 2025 (vt.tiktok.com/ZSsoFxd9o), Alphard Z (ZSsoFKWrB), Mercedes-AMG CLE 53 (ZSsoFQDBB),
Alphard Z JBL fully loaded (ZSsoFKEfG), Audi RS6 Avant (ZSsoFTmTB). Lihat §2a untuk frasa terkini.
Bila ada percanggahan dengan transcript lama, **ikut §2a**.

Skill ini tentang **apa yang dicakap dan bagaimana**. Gaya visual/editing ikut skill preset
(`poji-padu`, `poji-hebat`, `style-kira-detail`, `tiktok-edit-style`).

## 1. Identiti suara

- **Siapa:** Fauzi, jurujual kereta. Salam pembuka penuh (bila ada): *"Assalamualaikum dan salam sejahtera
  bersama dengan saya Fauzi."*
- **Kata ganti:** **saya** (diri), **korang** (penonton), **kita** (inklusif: "kita ada", "jom kita kira").
  **Jangan guna "aku / kau"** dalam skrip VO user. Itu bukan cara dia bercakap.
- **Nada:** jurujual yang yakin, mesra, terus terang. Bukan pengacara TV, bukan influencer hype.
  Bangga dengan unit tapi jujur tentang kelemahan ("itu sedikit kekurangan dia lah").
- **Bahasa:** Melayu santai + campur Inggeris semula jadi. Ayat pendek. Banyak senarai feature satu-satu.
- **Kejujuran:** suka berlapik bila tak pasti, contohnya *"kalau tak silap saya"* dan *"sekitar"*.
  Kekalkan lapik tu. Jangan tukar jadi claim yakin.

## 2. Frasa tetap (guna perkataan dia, bukan sinonim)

| Fungsi | Frasa user |
|---|---|
| Buka unit | "Hari ni kita ada sebuah unit [model] tahun [tahun]" · "Guys, hari ni kita ada sebuah unit…" · "Ini adalah [model] tahun [tahun]" |
| Grade / mileage | "grade 4.5" / "grade 5A" · "mileage original [X] km sahaja" · "mileage baru [X] ribu lebih km" |
| Harga | "Yang ini kita nak jual pada harga RM[X], belum lagi on the road" · "harga bodi(nya) adalah…" · "Owner nak pada harga…" |
| Soalan gaji | "Jadi, gaji berapakah yang layak untuk memiliki unit yang ada dekat depan mata korang sekarang ini?" |
| Masuk kira | "Jom kita buat kira-kira." |
| Item kos | "Untuk road tax dia ialah…" · "Untuk insurans pula, NCD 55%…" · "processing fee company adalah RM2,800, itu fixed daripada company" |
| Sebab road tax | "disebabkan dia pakai engine 1.3 turbo" · "sebab dia menggunakan engine 2.4 NA" |
| Jumlah | "Jadi total on the road dia adalah RM[X] lebih sahaja" |
| Loan | "kalau korang buat loan 9 tahun, full loan, tanpa letak down payment" · "dia tak boleh buat full loan, at least korang kena ada 20% down payment" |
| Bulanan | "bulanan korang akan jadi sekitar RM[X] lebih" |
| Rule gaji | "1 per 3 daripada gaji korang" · "rules paling simple, bulanan tak lebih 1 per 3 daripada gaji korang" · "darab saja dengan 3" / "kalikan sahaja dengan 3" |
| Jawapan | "So, RM[X] lebih adalah gaji yang layak untuk memiliki unit yang ada di depan mata korang sekarang ini" |
| Feature | "Dia datang dengan…" · "siap dengan…" · "dan juga…" · "ada juga…" · "Untuk bahagian dalaman/luaran pula…" |
| Pujian | "memang sangat kemas" · "cantik gila" · "yang paling menarik sekali…" · "yang paling seksi…" · "sangat-sangat jarang atas jalan raya" · "executive looks" |
| Kelemahan | "itu sedikit kekurangan dia lah" · "memang tak selesa" |
| Jaminan | "Nak check dengan [tempat check, Whisper dengar 'skrut'] ke, nak check dengan mana-mana pomen ke, tak ada masalah" · "boleh direct nego dengan owner sendiri" |
| CTA | "Jadi andai kata korang berminat, boleh saja tekan link yang ada. Assalamualaikum." · "So yang mana berminat, boleh saja tekan link yang ada." · "tekan link di bio" |

**Partikel & tabiat:** "sahaja" selepas nombor bagus ("6,000 km sahaja", "RM250,000 sahaja") · "lah", "kan", "je", "pun", "dah", "tu" · "of course", "basically", "which is", "and then", "so", "guys", "everything" · ulang untuk tekanan ("sangat-sangat").

## 2a. Gaya terkini (dari 5 video TikTok poji padu) — UTAMAKAN ini

Skrip "gaji layak" versi terbaru, ayat demi ayat (contoh CLE 53 / Audi RS6 / Alphard Z):

| Bahagian | Cara dia sebut sekarang |
|---|---|
| Hook | Terus nama penuh + tahun, tiada salam: "Mercedes AMG CLE 53 4Matic Plus tahun 2024." · "Porsche 911 facelift yang baru tahun 2025." · "Audi RS6 Avant tahun 2021." · kadang "Hari ni kita ada sebuah unit Toyota Alphard Z fully loaded tahun 2025." |
| Daya tarik harga | "Harga dia hampir RM120,000 lebih murah berbanding dengan harga rasmi Mercedes Malaysia." · "Kalau dulu beli baru, harga rasmi Audi Malaysia lebih RM1,000,000." |
| Asal unit | "Unit ni adalah Japan spec / UK spec." · "unit recon imported daripada Jepun, belum lagi diregisterkan di Malaysia." |
| Grade / mileage | "(Unit ni) datang dengan grade 5A dan mileage original hanya [X] km sahaja." |
| Soalan | "Jadi, berapakah gaji yang layak untuk pakai/memiliki [model] ni?" |
| Masuk kira | "Jom kita buat kira-kira." / "Jom, kita kira." |
| Harga bodi | "**Pertama sekali**, untuk harga bodi(nya) yang kita nak jual adalah RM[X]." |
| Kos | Ringkas, tanpa "untuk … pula": "Insurans NCD 55% (anggaran / sekitar) RM[X]." · "Road tax 2.5 adalah RM840." · "Road tax 3 liter adalah RM2,130." · "Processing fee (company) RM2,800." |
| Jumlah | "**Total up semua, on the road menjadi** RM[X] lebih sahaja." |
| Full loan | "Kalau korang buat loan 9 tahun tanpa letak down payment, full loan, korang akan dapat bulanan sekitar RM[X] lebih (sahaja) dengan interest rate 2.3%." |
| Kereta performance | "So kereta performance macam ni tak boleh buat full loan. Down payment haruslah 20%, iaitu RM[X] lebih sahaja. Insurans, road tax dan (juga) fee masuk dalam loan. Jadi jumlah loan hanya RM[X] lebih." · "Dengan interest rate 2.3%, buat loan 9 tahun, bulanan korang (dalam) RM[X] lebih sahaja." |
| Rule | "Dan rules paling simple, bulanan tak (boleh) lebih 1 per 3 daripada gaji korang." |
| Jawapan | "(Jadi) kalikan / darab sahaja dengan 3. Untuk loan 9 tahun, gaji yang diperlukan adalah RM[X] lebih sahaja." · "Dan inilah gaji yang selayaknya untuk (korang) masuk loan [model] ni." |
| Enjin | "Untuk engine 4 liter V8 twin turbo dengan mild hybrid, 600 PS dan 800 Nm torque, quattro all-wheel drive, 0 ke 100 mengambil masa 3.6 saat sahaja." (senarai padat, angka + unit Inggeris: PS, Nm torque) |
| Feature | "Unit ni datang dengan serba lengkap." · "Dah siap package dengan…" · "Tambahan lagi, datang dengan…" · "…dan macam-macam lagi." · senarai satu-satu tanpa kata sambung (seat, meter full digital, 360 camera, aircon 4-zone, wireless charger, panoramic sunroof) |
| Penutup feature | Satu ayat padu: "Laju macam supercar, tapi boleh guna hari-hari beli barang." |
| Tawaran | "Kita bagi waranti 8 tahun, unlimited mileage dan unlimited claim." (bila ada promo) |
| CTA | "Jadi andai kata korang berminat dengan unit [model] ni, (macam biasa) boleh saja tekan link yang ada di bio (saya)." |

**Caption TikTok (teks post):** satu ayat pendek gaya perbualan + ❤️‍🔥 + 4–5 hashtag.
Contoh: "Model CLE 53 AMG ni sexy betul lah ❤️‍🔥" · "Korang rasa lawa tak 911 facelift ni?" ·
"Audi RS6 ni dah mampu milik sangat dah" · "Toyota Alphard Fully Loaded JBL susah nak dapat kan? ❤️‍🔥" ·
"Toyota Alphard Z siap semuanya ❤️‍🔥". Hashtag: model (#alphardz #cle53 #audirs6), jenama, + umum
(#recondcarkl #keretarecondkl #recondcarnearme #tiktokmalaysia #fypmalaysia).

**Audio video siap:** suara bawah muzik latar berterusan (trough ~−39 dB). Untuk ambil suara user daripada video
TikTok (contoh rujukan klon suara), asingkan dulu dengan Demucs `htdemucs --two-stems vocals`.

## 2b. Klon suara AI (percubaan tanpa rakam VO) — DIHENTIKAN oleh user (Dis 2026)

**Keputusan user:** percubaan klon suara dihentikan. Hasil F5-TTS "macam bukan aku": terlalu laju, tiada naik turun
nada (rujukan diambil dari video TikTok yang dah dijump-cut + dimampatkan, jadi model tiru rentak rata itu).
User tak teruskan dengan ElevenLabs. **Jangan cadang klon suara lagi melainkan user minta.** Video seterusnya
guna suara sebenar user (cakap depan kamera atau VO yang dia rakam sendiri).
Kalau user minta semula: guna rakaman MENTAH (ada jeda semula jadi, tiada muzik), bukan video siap; untuk
intonasi naik turun, ElevenLabs Professional Voice Clone (plan Creator, web) paling sesuai.

Nota teknikal percubaan (rujukan sahaja):

- Model: `mesolitica/Malaysian-F5-TTS-v3` (`checkpoints/model_220000.pt`, ambil `ema_model_state_dict` sahaja),
  vocab F5-TTS asal (2546). Lesen **CC-BY-NC-4.0 (bukan komersial)** — beritahu user sebelum guna untuk video jualan.
- Rujukan: klip suara user ≤ 11 s, potong pada sempadan perkataan (Whisper word timestamps), + 0.4 s senyap,
  teks rujukan TEPAT dengan nombor ditulis ikut sebutan. Rujukan > 12 s dipotong F5 → sisa perkataan rujukan
  bocor ke awal klip ("…sahaja").
- Teks jana: nombor dalam perkataan ("dua ratus empat puluh ribu", "grade four point five", "two point oh turbo").
- CPU sahaja: ~5 min untuk satu klip 10–15 s (nfe 32). Jangan jalankan proses berat lain serentak.
- torchaudio baru perlukan torchcodec yang rosak di sini: tampal `torchaudio.load` dengan `soundfile`.

## 3. Susunan video (format yang dia ulang)

**A. "Gaji layak" (poji padu / kira detail), paling kerap:**
hook (nama + tahun kereta, atau claim) → unit (tahun, grade, mileage, spec/asal) → harga "belum lagi on the road"
→ soalan gaji → "Jom kita buat kira-kira" → harga bodi → insurans → road tax (+ sebab enjin) → processing fee
→ total OTR → loan (9 tahun / DP) → bulanan → rule 1/3 → jawapan gaji → feature (enjin → luaran → dalaman)
→ CTA + salam.

**B. Walkaround jualan (Honda Jade, Prelude):** nama + spec → apa yang menarik / untuk siapa → feature sambil
jalan → harga ("owner nak pada harga…") → nego / boleh check → CTA.

**C. Explainer "Sebab Apa?" / topik (Alphard register, Park Assist):** soalan hook → fakta → "Tapi…" → jawapan
→ jualan unit sebenar → CTA "komen …". Tetap guna **saya / korang**.

## 4. Menulis skrip VO baru (bila footage tiada suara)

1. Tulis **macam dia cakap**, bukan macam buku: ayat 5–12 perkataan, satu idea satu ayat, ikut susunan §3.
2. Guna frasa §2 dulu. Tambah ayat baru hanya untuk fakta yang dia tak pernah sebut.
3. Nombor ditulis supaya senang dibaca: "RM2,756" / "18 ribu kilometer". Jawapan gaji = **nilai sebenar**
   hasil kira (ikut `style-kira-detail`), boleh disebut bulat dengan "lebih" / "sekitar" dalam VO,
   tapi kad tunjuk nilai tepat.
4. Bagi **3 pilihan hook** (rujuk Porsche Macan `projects/porsche-macan-2021/SKRIP-VO.md`):
   - nama + tahun kereta terus (gaya Audi RS6: hook bermula atas kereta, tiada "Guys, hari ni…")
   - nombor mengejut ("RM2,756 sebulan, dan korang dah boleh bawa balik Porsche. Betul ke? Jom kira.")
   - salah faham ("Ramai ingat [kereta] ni untuk gaji RM20 ribu. Sebenarnya tak.")
   - claim unik bila ada ("First in Malaysia, …")
5. Semak setiap spec (kuasa, tork, 0–100, saiz) dengan sumber. Letak bahagian **Fakta & sumber** di hujung skrip.
   Yang tak pasti → berlapik "kalau tak silap saya" atau tanya user.
6. Tamat dengan CTA §2 + "Assalamualaikum".
7. Tambah jadual **padanan shot** (bahagian → klip) macam Porsche Macan.

## 5. Edit raw (bila footage ada suara dia)

- **Jangan tulis semula ayat dia.** Pilih take terbaik, buang retake, "erm", ayat tergantung ("Jadi untuk…",
  "Selama…") dan jeda. Kekalkan perkataan khas dia (contoh Audi: *keep "biasa"*).
- Bila ada beberapa take: ambil take paling lengkap & lancar untuk setiap bahagian (rujuk header `audi-rs6-avant/edl.py`).
- Pembuka "Guys, hari ni kita ada sebuah unit" boleh dibuang supaya hook terus atas kereta (keputusan RS6).
- Salah sebut lucu (Prelude "Honda Civic… sorry") = momen lawak, bukan sentiasa dibuang (`tiktok-edit-style` §8).
- Nombor yang dia sebut salah / anggaran kasar: kad tunjuk nilai sebenar, beritahu user dalam ringkasan.

## 6. Kamus salah-dengar Whisper (suara user)

| Whisper tulis | Sebenarnya |
|---|---|
| Rock tax / Rocktex / Rod tax | road tax |
| under load / Honda Road / on the load | on the road |
| 1.3 daripada gaji / 80 pesan | 1/3 daripada gaji / 80 peratus |
| anda kata | andai kata |
| bagian | bahagian |
| semi ladder / semi-ladder | semi leather |
| Prosesi fee | processing fee |
| kupih | coupe |
| pedal shifter | paddle shifter |
| darapkan / bundakan | darabkan / bundarkan |
| GL86 / GA86 | GR86 |
| preload / Honda preload | Prelude |
| seragahan USE | (tak jelas — dengar semula klip) |
| tombol telefon | nombor telefon |
| full ladder | full leather |

## 7. Input minimum daripada user ("raw video + detail")

Bila user bagi raw sahaja, ini yang perlu ada. Tanya **sekali**, dalam satu senarai, hanya yang hilang:

- Model penuh + tahun + spec/varian, grade, mileage (atau ambil dari footage odometer)
- Harga bodi
- Insurans (default NCD 55%), road tax (boleh kira dari cc enjin), processing fee (default RM2,800)
- Loan: full loan atau DP %, tempoh (default 9 tahun; tambah 7 / 5 tahun bila ada quotation), kadar (Audi/Porsche: 2.3% flat)
- Preset edit (default **poji padu**), muzik (folder Drive `Music`) atau tiada
- Raw ada suara dia, atau perlukan skrip VO untuk dia rakam?

Lepas tu: skrip / paper edit → **preview** → user approve → final (standard export TikTok, < 100 MB, `exports/`).
