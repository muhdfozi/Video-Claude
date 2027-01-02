# AMG — "Kereta AMG Yang Hilang" · Pelan Produksi Sinematik 3D

Status: **PELAN + UJIAN SAHAJA.** Tiada render akhir sehingga pengguna kata "okay" / "Render".
Muzik: **TIADA** (arahan pengguna). Bunyi = VO + ambien + foley sahaja.
**Footage Mercedes sebenar HANYA di hujung video** (Babak V, mula 101.28 s). Awal dan tengah video 100% CG (arahan pengguna).

---

## 1. Analisis voiceover (126.46 s, suara lelaki santai, gaya bercerita)

| Babak | Masa (s) | Isi | Nada / tenaga | Rupa visual |
|---|---|---|---|---|
| I. Cangkuk & latar | 0.00–27.20 | kereta terkenal hilang · 2 jurutera Mercedes · projek enjin dihentikan | misteri → serius | bengkel gelap, fail, memo |
| II. Basement | 27.20–48.28 | "saya okey je" · sayang enjin · kerja malam di basement · 1965 menang | mesra → bersemangat | kayu, mentol suam, malam |
| III. Nama AMG | 48.52–67.40 | buka syarikat 1967 · A-M-G · kampung · "rupanya nama orang" | kagum, lucu | pagi berkabus, logam, kampung |
| IV. Spa 1971 | 67.40–97.22 | lumba 24 jam · sedan merah 1.5 tan · no. 2 · dijual · tayar kapal terbang · hilang | puncak → pelik → sunyi | malam hujan, landasan, kabus |
| V. Jualan A35 | 97.22–126.46 | "yang merah ni boleh" · spek · harga · link | terus, jelas | footage sebenar A35 |

- Rentak potongan ikut frasa VO (masa kata dari `vo_whisper.json`), purata 2.5–3.5 s/syot. Syot tidak dipotong di tengah perkataan.
- Pembetulan teks: VO sebut "Alfred" dan "Gross Aspah". Kapsyen dan grafik ditulis **Aufrecht** dan **Großaspach**. Kalau nak, VO boleh dijana semula dengan sebutan betul.
- Sisipan lucu ("kalau saya lah kan…", "saya dulu ingat…", "hah, tayar kapal terbang!") dijadikan *beat* visual: potongan keras, zum kecil, atau jeda.

## 2. Analisis footage rujukan (19 klip iPhone, 3840×2160 @ 60 fps, potret)

- **Cahaya:** siang mendung, langit putih rata, lantai simen basah-kering, khemah putih. Kontras lembut.
- **Warna kereta:** merah Patagonia (merah gelap metalik). Warna ini yang **disepadankan** dengan sedan merah CG 1971 (B27→B28).
- **Luar:** 3777, 3779, 3781 (depan) · 3778, 3784, 3785, 3787, 3788 (belakang) · 3782 (rim) · 3783 (sisi).
- **Dalam:** 3789 (kokpit) · 3790 (pintu) · 3791, 3798 (tempat duduk) · 3792 (kluster 5451 km) · 3794 (butang stereng) · 3795 (konsol) · 3796 (skrin kamera undur).
- **Enjin:** 3813, penutup enjin "AMG" (dipakai di Babak V sahaja).
- Klip pendek (1.3–4.6 s). Syot jualan guna 1 klip setiap frasa, zum Ken-Burns perlahan, stabil.
- **Padanan CG ↔ footage:** CG di-grade ke arah AgX kontras sederhana + grain halus + halation sama, supaya peralihan tidak "lompat".

## 3. Spesifikasi teknikal

| Perkara | Nilai |
|---|---|
| Format | 1080×1920 (9:16), **60 fps** (footage asal 60 fps, tiada interpolasi) |
| Enjin render | Blender 5.3 **Cycles** (path tracing: GI sebenar, pantulan, bayang sentuh) |
| Warna | AgX "Medium High Contrast", ruang kerja linear, keluaran Rec.709 |
| Kamera | kamera fizikal (mm + f-stop sebenar), DOF optik, bilah apertur 7 |
| Motion blur | shutter 180° (0.5 bingkai), ikut gerak objek + kamera |
| Bahan | PBR: tekstur scan Poly Haven (CC0) + bahan prosedur dengan mikro-bump dan variasi kekasaran. **Tiada permukaan licin sempurna.** |
| Manusia | MPFB / MakeHuman (CC0), rig penuh, pakaian kain sebenar |
| Pasca | bloom fizikal, halation, grain filem, vignette, chromatic aberration halus |
| Kapsyen | satu perkataan, y ≈ 1420/1920, Montserrat 900 |
| Bunyi | VO + ambien + foley (tiada muzik), loudness −14 LUFS |

**Peraturan kualiti (setiap syot):**
1. Tiada objek terapung: semua objek disemak bersentuh dengan permukaan, dan ada bayang sentuh.
2. Tiada persekitaran statik: sekurang-kurangnya satu elemen hidup setiap syot (habuk, asap, hujan, lampu berayun, kain, nafas watak).
3. Gerak kamera tidak berulang: setiap syot dapat gerak berbeza (dolly, orbit, crane, tracking, rack focus, handheld, whip, tilt-reveal, locked-off). Lihat lajur "Kamera".
4. Fizik betul: roda berpusing ikut laju, suspensi mampat ikut berat, kain dan bendera ikut angin, rantai tergantung ikut graviti.
5. Kesinambungan: watak, pakaian, enjin dan kereta sama model merentas syot (satu fail aset dikongsi).

## 4. Watak

| Watak | Rupa | Pakaian | Muncul |
|---|---|---|---|
| **Hans Werner Aufrecht** (~28 th, 1966) | tinggi, lampai, rambut perang gelap disikat ke sisi, tiada misai | kemeja putih, tali leher gelap nipis, sut kelabu (bengkel) · lengan disinsing + kardigan (basement) | A06, A07, B03, B06, B10 |
| **Erhard Melcher** (~26 th) | sedikit tegap, rambut perang cerah pendek | overall biru + kemeja putih, tangan bergris | A06, A08, B03, B06, B07 |
| **Rakan sekerja / pelumba 1965** | muka tertutup (topi keledar terbuka + goggle) | jaket kulit | B08, B09 |
| **Pelumba 1971** | topi keledar penuh, visor | sut lumba lama | B18–B22 |
| **Krew pit 1971** | siluet, baju hujan berkilat | kot hujan, topi | B18, B19 |
| **"Orang pergi meeting"** | siluet belakang | kot panjang, beg bimbit | B21 |

Muka watak hanya close-up pada A07/A08 (sudah ada). Syot lain guna sudut separa, tangan, siluet atau DOF cetek, supaya muka CG tidak nampak kaku.

## 5. Persekitaran

| Kod | Tempat | Elemen utama | Cahaya |
|---|---|---|---|
| E1 | Bengkel Mercedes 1966 | lantai simen berminyak, dinding blok, rasuk, meja kerja, peti alat | lampu industri tergantung + cahaya tingkap sejuk |
| E2 | Meja pejabat 1966 | kayu lusuh, fail, memo, cop getah | matahari serong, habuk |
| E3 | **Basement rumah Aufrecht** | dinding batu-bata lama, siling rasuk kayu rendah, satu mentol bertali, tingkap kecil paras tanah, rak balang skru, enjin atas dudukan | mentol 2700K suam + bulan biru dari tingkap |
| E4 | Litar Jerman 1965 | tar basah, guni jerami, pagar kayu, penonton jauh (siluet kabur) | mendung, langit putih |
| E5 | Bengkel AMG 1967 | bangunan kilang lama, papan tanda lukisan tangan, pintu kayu | pagi keemasan |
| E6 | Kampung Großaspach | bumbung curam, menara gereja, bukit ladang anggur | fajar berkabus |
| E7 | **Spa 1971, malam hujan** | lorong pit, papan masa, lampu limpah, armco, asfalt basah memantul | lampu limpah natrium + lampu depan, hujan diterangi dari belakang |
| E8 | Landasan ujian tayar | landasan simen, rig tayar kapal terbang, kon | mendung pagi, kabus tanah |
| E9 | Dunia kini | footage A35 sebenar | semula jadi |

## 6. Aset 3D

| Aset | Sumber | Nota ketepatan |
|---|---|---|
| Kereta bertutup kain | Poly Haven `covered_car` | siap |
| Enjin 6 silinder lumba | prosedur (amg1.engine) | perlu naik taraf: tuangan, nat, wayar, kesan minyak |
| **Sedan mewah merah 1971** | prosedur (loft keratan rentas + subdiv) | siluet sedan mewah besar lewat 60-an: 4 pintu, gril menegak krom, lampu depan tegak, bumper krom, rim lumba lebar. Bukan replika tepat (tiada pelan rasmi). |
| Sedan perak 1965 | prosedur (varian badan sama, ekor bersirip) | siluet umum zaman itu |
| Tayar kapal terbang + rig | prosedur (lathe: bunga tayar, rim, gear pendaratan) | |
| Manusia | MPFB (CC0) | 2 jurutera + figura |
| Perabot / alat | Poly Haven: bench_vice, wrenches, oil_tin, tool_chest, lamp, clipboard, clock… | |
| Bangunan kampung | prosedur (rumah kekuda kayu, bumbung jubin) + HDRI | |
| Bahan | Poly Haven: garage_floor, concrete_block_wall, brick, wood, asphalt, rusty_metal, fabric… | |
| Teks dalam dunia (kalendar, memo, papan masa) | PIL → tekstur | Bahasa Malaysia |

## 7. Senarai syot (shot-by-shot)

Legenda kamera: DL dolly · OR orbit · CR crane · TR tracking · RF rack focus · HH handheld · WP whip pan · LO locked-off · TL tilt.

### Babak I (0.00–27.20) — sudah ada dalam preview (A01–A11)
- **A01 (0.00–2.26) ditukar:** bukan footage lagi. Sekarang CG: sedan merah 1971 di dalam gelap berkabus. Lampu belakang menyala, kemudian kereta ditelan kabus. Tajuk "KERETA AMG / YANG HILANG". Aset sama dengan B26/B27, jadi cangkuk bersambung dengan penutup cerita.
- Naik taraf untuk versi akhir: 60 fps, 1080p, gerak watak A06–A08 lebih hidup, enjin A09 ditambah butiran.

### Babak II — Basement (27.20–48.28)
| ID | Masa | VO | Visual | Kamera | Hidup / fizik | Peralihan masuk |
|---|---|---|---|---|---|---|
| B01 | 27.20–29.60 | "kalau saya lah kan, saya okey je" | E1: mesin punch-card di dinding, kad masa ditebuk (tuas turun, kad melantun sedikit) | LO makro, 85mm | tuas, kad, habuk | potong keras + klik |
| B02 | 29.60–31.78 | "gaji masuk juga hujung bulan" | sampul gaji 1966 ditolak atas meja, syiling bergolek dan jatuh rata | TL atas → sisi | syiling fizik | padanan gerak |
| B03 | 31.78–35.28 | "tapi dia orang berdua ni, sayang gila dengan engine tu" | E1 senja, kosong; dua jurutera berdiri di sisi enjin atas dudukan, tangan Melcher atas penutup kam | OR perlahan 20° | nafas, lampu berayun, habuk | larut cahaya |
| B04 | 35.28–37.40 | "so siang kerja macam biasa" | tingkap bengkel: bayang matahari meluncur merentas lantai (time-lapse pagi → petang), jam dinding berpusing laju | LO lebar | bayang, jarum jam | potong |
| B05 | 37.40–39.54 | "balik kerja, turun basement rumah si Aufrecht" | E3: pintu basement dibuka, tangga kayu, tangan tarik tali mentol, mentol menyala dan berayun | HH turun tangga (POV) | mentol berayun, bayang bergerak | cahaya kelip |
| **B06** | 39.54–40.88 | "sambung buat sendiri" | **UJIAN T1**: tangan mengetatkan bolt penutup kam dengan sepana, enjin dalam basement | DL sisi + RF dari sepana ke muka kabur | sepana berpusing, tangan ikut (IK), habuk, mentol berayun | potong padanan |
| B07 | 40.88–43.50 | "sekali tahun 65, kawan sekerja dia orang" | pintu garaj dibuka pada subuh, enjin diturunkan ke dalam kereta dengan takal rantai | CR turun | rantai berayun, enjin berpusing perlahan | cahaya pintu |
| B08 | 43.50–46.04 | "bawa engine tu pergi lumba dekat Jerman" | E4: sedan perak meluncur rendah melepasi guni jerami, semburan air | TR paras tanah, WP keluar | roda, suspensi, semburan | whip |
| B09 | 46.04–48.28 | "eh, boleh menang juara pula!" | bendera berpetak berkibar (kain fizik), piala berkilat | LO ke CR naik | kain, kilauan | flash putih |

### Babak III — Nama AMG (48.52–67.40)
| ID | Masa | VO | Visual | Kamera | Hidup / fizik | Peralihan |
|---|---|---|---|---|---|---|
| B10 | 48.52–51.12 | "tahun 67, baru dia orang buka company sendiri" | E5: kunci dipusing, pintu kayu kilang lama terbuka, cahaya pagi masuk, habuk | DL masuk | pintu engsel, habuk dalam sinar | cahaya |
| B11 | 51.12–52.72 | "A tu, Aufrecht" | blok huruf besi "A" diketuk masuk stensil atas peti kayu, nama AUFRECHT muncul sebagai label | LO makro, 100mm | huruf melantun sikit, serpih cat | potong pada rentak |
| B12 | 52.72–54.52 | "M tu, Melcher" | huruf "M" di sebelah | sama, slaid kiri | | slaid |
| B13 | 54.52–56.28 | "G tu, Großaspach" | huruf "G"; tarik ke belakang: A-M-G | DL keluar | | slaid |
| B14 | 56.28–58.44 | "nama tempat rumah yang ada basement tadi tu" | E6: udara fajar berkabus atas kampung, tolak ke satu rumah, tingkap basement bercahaya | drone CR turun | kabus bergerak, asap cerobong | larut kabus |
| B15 | 58.44–62.20 | "saya dulu ingat AMG ni nama teknologi apa entah" | CG: lukisan teknikal enjin atas meja draf, label teknikal palsu ("A = ?", "M = ?", "G = ?") dan pensel bergolek | DL atas meja | pensel, kertas berkibar sikit | potong |
| B16 | 62.20–65.12 | "rupanya nama orang, dengan nama kampung je" | tanda soal dipadam, diganti foto hitam-putih dua jurutera + papan tanda kampung; huruf A-M-G atas peti kayu 1967, dua jurutera berdiri di belakang (kabur) | RF | | padanan bentuk |
| B17 | 65.12–67.40 | "okey, yang ni part paling best" | skrin gelap → kilat → hujan mula turun atas asfalt (makro titisan memercik) | LO makro | percikan hujan | blackout + bunyi guruh |

### Babak IV — Spa 1971 (67.40–97.22)
| ID | Masa | VO | Visual | Kamera | Hidup / fizik | Peralihan |
|---|---|---|---|---|---|---|
| **B18** | 67.40–71.60 | "tahun 71, dia orang masuk lumba 24 jam dekat Belgium" | **UJIAN T2**: E7 malam hujan, sedan merah meluru melepasi kamera, lampu depan memantul atas asfalt basah, papan masa "24 JAM" di latar | TR rendah, pan ikut kereta | hujan, semburan tayar, motion blur, pantulan | potong keras selepas kilat |
| B19 | 71.60–74.72 | "korang bayangkan, dia orang bawa sedan mewah tau" | kereta merah di lorong pit, dikelilingi kereta lumba kecil (siluet); krew bergerak | CR naik perlahan | krew, wiper, wap dari bonet | |
| B20 | 74.72–77.68 | "warna merah, berat dekat satu setengah tan" | makro cat merah dengan manik hujan, kemudian roda hadapan melanggar kerb dan suspensi mampat | makro → LO rendah | suspensi, air melompat | RF |
| B21 | 77.68–81.32 | "kereta macam tu, orang buat pergi meeting, bukan buat pergi litar" | separuh kiri: lelaki berkot dengan beg bimbit masuk tempat duduk belakang (siang). Potong ke kereta sama menggelongsor di selekoh hujan | skrin pisah / potong pada "litar" | beg, pintu, gelongsor | potong pada rentak |
| B22 | 81.32–85.64 | "last last, dapat nombor 2 keseluruhan, juara untuk kelas dia" | fajar, papan keputusan mekanikal berputar ke "2", bendera berpetak | LO → DL keluar | kepingan papan berpusing | flash |
| B23 | 85.64–89.02 | "yang peliknya, lepas tu kereta tu kena jual" | kunci kereta diletak atas dokumen jual, tangan orang lain mengambilnya | makro TL | kunci, kertas | potong |
| B24 | 89.02–91.30 | "orang guna untuk tes tayar kapal terbang" | E8: kereta merah menarik rig tayar kapal terbang di landasan | TR sisi | tayar besar berpusing | |
| B25 | 91.30–93.94 | "hah, tayar kapal terbang!" | makro: tayar kapal terbang menyentuh landasan, asap getah | zum laju + LO | asap, getaran | zum tumbuk |
| B26 | 94.32–97.22 | "lepas daripada tu, terus tak tahu pergi mana" | kereta merah memandu masuk ke kabus landasan, lampu belakang pudar | LO lebar, kamera pegun | kabus volumetrik | larut perlahan |

### Babak V — Jualan A35 (97.22–126.46)
| ID | Masa | VO | Visual | Kamera | Teks skrin | Peralihan |
|---|---|---|---|---|---|---|
| **B27** | 97.22–101.28 | "so yang merah tu, memang korang tak boleh belilah" | **UJIAN T3a**: sedan merah CG dalam kabus, lampu belakang, kamera mara | DL masuk | — | — |
| **B28** | 101.28–104.94 | "tapi, yang merah ni, boleh" | **UJIAN T3b**: peralihan kabus/cahaya ke **footage 3777** (A35 merah, sudut sama kiri) | zum footage | — | **lap kabus + padanan warna merah** |
| B29 | 104.94–108.50 | "yang ni, Mercedes A35 tahun 2023" | 3779 → 3781 depan | zum perlahan | MERCEDES-AMG A35 · 2023 | whip |
| B30 | 108.50–109.94 | "yang facelift-nya" | 3782 rim + lampu | | FACELIFT | potong |
| B31 | 109.94–113.20 | "engine 2 liter turbo, 306 kuda" | 3813 enjin | | 2.0L TURBO · 306 HP | potong |
| B32 | 113.20–116.28 | "mileage dia, baru 5,400 lebih kilometer je" | 3792 kluster | zum ke "5451" | 5,400+ KM | |
| B33 | 116.28–117.84 | "grade 4.5a" | 3791 tempat duduk | | GRED 4.5A | |
| B34 | 117.84–120.34 | "harga dia, RM228,000" | 3784 → 3788 belakang | | RM228,000 | hentak |
| B35 | 120.34–122.16 | "harga body, belum lagi on the road" | 3794 butang stereng | | HARGA BODY | |
| B36 | 122.16–125.22 | "kalau korang berminat, ataupun nak tengok auction report dia" | 3789 kokpit → 3796 skrin | | AUCTION REPORT | |
| B37 | 125.22–126.46 | "boleh je tekan link yang ada" | 3778 belakang, kereta pegun, pudar | | TEKAN LINK | pudar hitam |

## 8. Peralihan (tidak berulang)
- Potongan keras pada rentak VO (kebanyakan).
- **Padanan gerak/bentuk:** B02 syiling → B03; B15 lukisan teknikal → B16 huruf A-M-G; B27 kereta merah CG → B28 A35 merah.
- **Cahaya:** kelip mentol (B05), pintu terbuka (B07, B10), kilat (B17), flash kemenangan (B09, B22).
- **Whip pan** hanya 3 kali (B08, B29, dan satu dalam Babak I).
- **Kabus/larut:** B14 dan B26→B27→B28.

## 9. Bunyi (tiada muzik)
- **Ambien** ikut tempat: dengung lampu bengkel, detik jam, titisan basement, angin kampung, hujan lebat + guruh (Spa), angin landasan.
- **Foley:** klik kad masa, syiling, sepana berdetak, tali mentol, rantai takal, huruf besi diketuk, papan keputusan berputar, pintu kereta.
- Bunyi enjin dan hujan yang tiada dalam pek SFX akan disintesis (hingar ditapis / harmonik enjin), bukan dimuat turun.
- VO sentiasa paling depan. Ambien −24 hingga −30 dB di bawah VO.

## 10. Jujukan ujian (untuk kelulusan visual)

| Ujian | Syot | Apa yang diuji |
|---|---|---|
| T1 | B06 basement, tangan + sepana | pergerakan tangan semula jadi (IK), bayang sentuh, GI suam, DOF + rack focus, habuk |
| T2 | B18 Spa malam hujan | pantulan asfalt basah, motion blur laju, hujan, lampu depan, kereta CG prosedur |
| T3 | B27→B28 | peralihan CG → footage sebenar tanpa "lompat" warna |

- Ujian dirender pada **60 fps, 540×960** (gerakan sebenar), kemudian dinaikkan ke 1080×1920 untuk ditonton.
- Setiap ujian disertakan **still 1080×1920 penuh** untuk semak butiran dan bahan.

## 11. Bajet render (jujur)
Mesin awan ini: **4 teras CPU, tiada GPU**. Anggaran Cycles sekarang ≈ 12 s/bingkai pada 360×640.
- CG dalam video penuh (0–101.28 s, semua CG) ≈ 101 s × 60 fps ≈ **6,100 bingkai**.
- 1080×1920 di sini ≈ 100–150 s/bingkai ≈ **170–250 jam**. Tidak praktikal.

Pilihan untuk render akhir (pengguna pilih selepas ujian lulus):
1. **PC pengguna dengan GPU NVIDIA (OptiX):** skrip Blender sama, ≈ 5–15 s/bingkai → ≈ 8–20 jam. *Kualiti penuh, disyorkan.*
2. **Di sini, CG 30 fps** (footage kekal 60 fps, bingkai CG diulang 2×): separuh kos, gerakan CG kurang licin.
3. **Di sini, CG 720×1280 @ 60 fps** + naikkan skala ke 1080p: ≈ 50–60 jam. Dibahagi ikut babak dan diserahkan bahagian demi bahagian.
