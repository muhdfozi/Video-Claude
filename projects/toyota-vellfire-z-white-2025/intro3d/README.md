# Intro 3D turntable (percubaan)

1. `cutout.py out clip:t:name ...`: potong kereta dengan BiRefNet dan anggar kedalaman dengan Depth Anything V2.
   Jalankan satu sudut setiap proses, sebab memori terhad. Kemudian penuhkan kedalaman di luar mask dan haluskan
   (lihat sejarah sesi), lalu simpan ke `assets/{name}.png` + `{name}_d.png`. Letak font ke `assets/f1.ttf`.
2. `python3 -m http.server 8765 --bind 127.0.0.1` dalam folder kerja, kemudian:
   - `node render.mjs test 1.5,3.3` untuk frame ujian
   - `node render.mjs video 60 14.70 intro_raw.mp4` untuk klip penuh
3. Encode ke 2160x3840 dengan tag BT.2020, supaya warna sepadan bila build.py tukar dari BT.2020 ke BT.709:
   `scale=2160:3840:flags=lanczos:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p10le,`
   `setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,colorspace=all=bt2020:iall=bt709:fast=0:format=yuv420p10`
4. `build.py preview --edl edl_intro3d.py ...`
