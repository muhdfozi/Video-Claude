# Kajian gaya: akaun "Ricks Clips" (IG @ricks_clips01 / YouTube @RicksClips3000)

## Bahan yang dikaji
- **5 reel IG penuh** (720×1280, 30 fps), dianalisis **setiap frame** (≈8,700 frame). Untuk setiap frame dikira: potongan syot (histogram), aliran optik (pan/tilt/zoom), ketajaman (kabur atau DOF), kecerahan, saturasi dan kedudukan kapsyen.
- **20 short pertama** (senarai YouTube, tajuk sama dengan IG) dilihat melalui papan cerita YouTube pada ~1 fps (101×180). Instagram dan YouTube menyekat muat turun penuh tanpa log masuk, jadi 15 video lagi hanya dapat dilihat pada resolusi rendah.

## Penemuan

| Aspek | Apa yang dibuat |
|---|---|
| **Reka bentuk 3D** | Dua jenis. (1) Watak kartun kepala bulat putih bergaris luar hitam, badan kecil dan tangan/kaki batang. (2) Watak semi-realistik (sejarah, misalnya Rom). Dunia 3D penuh dengan bahan PBR, model ringkas tetapi kemas. Prop besar dan jelas (papan tanda, beg kerepek, kereta). |
| **Pencahayaan** | Cahaya utama hangat, rim/latar biru sejuk, langit cerah tepu. Untuk babak dramatik: malam, satu lampu sorot, cahaya dari papan pemuka. Bloom lembut pada lampu. |
| **Kamera** | Setiap syot bergerak: 72% frame *push-in* perlahan, 20% tarik keluar, ~15% pan/tilt. Sudut ekstrem: POV, atas-bawah (top-down), rendah, dutch, close-up muka. |
| **Kabur** | Kedalaman medan (DOF) cetek pada close-up. Motion blur pada aksi laju. *Whip-pan blur* sebagai peralihan antara babak (contoh: 4–5 frame kabur mendatar). |
| **Tempo potongan** | Purata 1–2.5 s satu syot. Babak "tunjuk" lebih laju (0.5–1 s), babak cerita lebih panjang (2–5 s). |
| **Kapsyen** | Satu perkataan sahaja, putih, sans-serif tebal, berbayang lembut. Kedudukan tetap pada ~68–70% tinggi skrin. Bertukar ikut setiap perkataan (2.5–3 perkataan/saat). Tiada animasi pop. |
| **Penceritaan** | Ayat pertama ialah *hook* yang terus visual. Gunakan "you" (orang kedua). Setiap ayat ditunjukkan secara literal (contoh: "udara tolak dinding" jadi awan-awan bermuka menolak dinding). Prop/papan tanda dalam dunia 3D menggantikan teks grafik. Ada lawak visual dan punchline di hujung. |
| **Warna** | Tepu dan terang (saturasi purata 120–140/255), kontras tinggi, gred hangat/sejuk. |

## Penerapan pada GR86 Bahagian 1
- Watak asli **"Abang"** (kepala bulat, cap merah, t-shirt hitam). Bukan salinan watak mereka.
- Set **bilik pameran**. Hook "KENAPA BELI YANG KOSONG?" diletak pada sepanduk dalam dunia 3D di saat pertama.
- 14 syot, setiap satu ada gerakan kamera, DOF dan motion blur. Whip-blur digunakan pada 4 peralihan.
- Lawak visual literal:
  - "kosong" → dewan gelap dengan satu lampu
  - "2 speaker" → X-ray
  - "radio tak ada" → sarang labah-labah dan rama-rama
  - "tak ada bajet" → rama-rama keluar dompet
  - "skip" → orang lalu dan lampu RC padam
- Kapsyen satu perkataan (Montserrat 800) pada y≈1420/1920.

## Alat
Blender 5.3 (bpy) Cycles CPU dengan OIDN, Freestyle untuk garis luar watak. Komposit dibuat dengan PIL/numpy: kapsyen, whip, vignette dan gegar. Fail: `g3d.py` (aset), `shots.py` (syot), `comp.py` (komposit), `storyboard.py`.
