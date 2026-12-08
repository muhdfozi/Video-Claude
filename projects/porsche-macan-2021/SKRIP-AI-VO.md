# Skrip AI VO — Porsche Macan Facelift 2021 (Poji Padu, suara klon user)

Percubaan pertama tanpa rakam VO: skrip ditulis ikut skill `suara-poji` (frasa, susunan dan kata ganti user),
dibaca oleh suara AI yang diklon daripada rakaman asal user. Nombor dari quotation (Navy & Gold V4), semua
kira-kira disemak semula. Skrip lama (versi pertama): `SKRIP-VO.md`.

Anggaran panjang: ~75 s. Susunan poji padu: hook → unit → soalan → kira-kira → jawapan → enjin → luaran → dalaman → CTA.

## Skrip (bacaan)

| # | Bahagian | Ayat | Shot / kad |
|---|---|---|---|
| 1 | HOOK | Porsche Macan facelift, tahun 2021. | 2732 belakang, LED penuh · tajuk PORSCHE / MACAN di belakang kereta |
| 2 | UNIT | Warna kelabu, grade 4.5, mileage original lapan belas ribu kilometer sahaja. | 2739 depan 3/4 → 2745 odometer 18,084 km |
| 3 | HARGA | Yang ini kita nak jual pada harga RM240,000, belum lagi on the road. | 2754 POV depan · lower-third harga |
| 4 | SOALAN | Jadi, gaji berapakah yang layak untuk memiliki unit yang ada dekat depan mata korang sekarang ini? Jom kita buat kira-kira. | 2751 belakang |
| 5 | KIRA | Untuk harga bodi dia adalah RM240,000. | Kad: HARGA BODY (counter) |
| 6 | KIRA | Untuk insurans pula, NCD 55%, RM3,500. | Ledger atas footage |
| 7 | KIRA | Road tax dia RM380 sahaja, disebabkan dia pakai engine 2.0 turbo. | Ledger |
| 8 | KIRA | Processing fee company adalah RM2,800. Itu fixed daripada company. | Ledger |
| 9 | KIRA | Jadi total on the road dia adalah RM246,680. | Kad: JUMLAH (tiles + counter) |
| 10 | LOAN | Kalau korang buat loan 9 tahun, full loan, tanpa letak down payment, interest 2.3%, bulanan korang akan jadi RM2,756. | Kad: cincin loan 9 tahun |
| 11 | LOAN | Kalau nak habis cepat, 7 tahun RM3,409, 5 tahun RM4,584. | Kad: 7 / 5 tahun |
| 12 | RULE | Dan rules paling simple, bulanan tak lebih 1 per 3 daripada gaji korang. So korang kalikan sahaja dengan 3. | Footage belakang/sisi |
| 13 | JAWAPAN | Jadi, RM8,270 adalah gaji yang layak untuk memiliki unit yang ada dekat depan mata korang sekarang ini. | Kad: cincin 1/3 gaji · RM8,270 |
| 14 | ENJIN | Untuk engine, dia pakai 2.0 turbo, hampir 250 kuasa kuda, tork 370 Nm. | 2753 enjin |
| 15 | ENJIN | Gearbox PDK 7-speed, dan pacuan empat roda. 0 ke 100, sekitar 6.7 saat. | 2747 gear PDK → 2740 roda |
| 16 | LUARAN | Untuk bahagian luaran pula, yang paling menarik sekali, lampu belakang LED penuh, bercantum satu badan. Cantik gila. | 2733 / 2755 POV belakang |
| 17 | DALAMAN | Bahagian dalaman pula, dia datang dengan skrin sentuh 10.9 inci, dan meter klasik Porsche dengan rev counter di tengah. | 2743 dashboard → 2745 meter |
| 18 | DALAMAN | Seat depan elektrik, dan penumpang belakang pun ada aircond sendiri. | 2744 seat → 2741 / 2742 belakang |
| 19 | DALAMAN | Boot 488 liter, cukup untuk barang satu family. | 2750 boot |
| 20 | PENUTUP | SUV untuk family, tapi DNA dia tetap sports car. | 2732 belakang |
| 21 | CTA | Jadi andai kata korang berminat, boleh saja tekan link yang ada. Assalamualaikum. | 2732 / hook frame (loop) |

**Perlu dari user:** grade unit (ayat 2). Kalau tiada grade, ayat 2 jadi "Warna kelabu, mileage original…".

## Teks untuk TTS (nombor ditulis ikut sebutan)

Model suara baca perkataan lebih tepat daripada angka. Ini yang dihantar ke TTS, satu baris satu klip:

```
01 Porsche Macan facelift, tahun dua ribu dua puluh satu.
02 Warna kelabu, grade four point five, mileage original lapan belas ribu kilometer sahaja.
03 Yang ini kita nak jual pada harga dua ratus empat puluh ribu ringgit, belum lagi on the road.
04 Jadi, gaji berapakah yang layak untuk memiliki unit yang ada dekat depan mata korang sekarang ini? Jom kita buat kira-kira.
05 Untuk harga bodi dia adalah dua ratus empat puluh ribu ringgit.
06 Untuk insurans pula, NCD lima puluh lima peratus, tiga ribu lima ratus ringgit.
07 Road tax dia tiga ratus lapan puluh ringgit sahaja, disebabkan dia pakai engine two point oh turbo.
08 Processing fee company adalah dua ribu lapan ratus ringgit. Itu fixed daripada company.
09 Jadi total on the road dia adalah dua ratus empat puluh enam ribu, enam ratus lapan puluh ringgit.
10 Kalau korang buat loan sembilan tahun, full loan, tanpa letak down payment, interest dua point tiga peratus, bulanan korang akan jadi dua ribu tujuh ratus lima puluh enam ringgit.
11 Kalau nak habis cepat, tujuh tahun tiga ribu empat ratus sembilan ringgit, lima tahun empat ribu lima ratus lapan puluh empat ringgit.
12 Dan rules paling simple, bulanan tak lebih satu per tiga daripada gaji korang. So korang kalikan sahaja dengan tiga.
13 Jadi, lapan ribu dua ratus tujuh puluh ringgit adalah gaji yang layak untuk memiliki unit yang ada dekat depan mata korang sekarang ini.
14 Untuk engine, dia pakai two point oh turbo, hampir dua ratus lima puluh kuasa kuda, tork tiga ratus tujuh puluh Newton meter.
15 Gearbox PDK seven speed, dan pacuan empat roda. Kosong ke seratus, sekitar enam point tujuh saat.
16 Untuk bahagian luaran pula, yang paling menarik sekali, lampu belakang LED penuh, bercantum satu badan. Cantik gila.
17 Bahagian dalaman pula, dia datang dengan skrin sentuh sepuluh point sembilan inci, dan meter klasik Porsche dengan rev counter di tengah.
18 Seat depan elektrik, dan penumpang belakang pun ada aircond sendiri.
19 Boot empat ratus lapan puluh lapan liter, cukup untuk barang satu family.
20 SUV untuk family, tapi DNA dia tetap sports car.
21 Jadi andai kata korang berminat, boleh saja tekan link yang ada. Assalamualaikum.
```

## Kira-kira (disemak)
- OTR: 240,000 + 3,500 + 380 + 2,800 = **RM246,680**
- 9 tahun @ 2.3% flat: (246,680 + 246,680 × 2.3% × 9) ÷ 108 = **RM2,756.88**
- 7 tahun: **RM3,409.47** · 5 tahun: **RM4,584.14**
- Gaji layak: 2,756.88 × 3 = **RM8,270.64** (VO sebut RM8,270; kad tunjuk nilai tepat)

## Spec (sumber: `SKRIP-VO.md` § Spec)
2.0L turbo 4 silinder (1,984 cc) · 245–252 PS → "hampir 250 kuasa kuda" · 370 Nm · PDK 7-speed · AWD ·
0–100 6.7 s · skrin PCM 10.9" · boot 488 L · facelift pertama (95B.2): LED belakang penuh merentang.
