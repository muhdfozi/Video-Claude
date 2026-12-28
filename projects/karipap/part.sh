#!/usr/bin/env bash
# Preview satu bahagian: bash projects/karipap/part.sh <no> K01,K02,...
#   -> output/karipap_bahagian<no>.mp4 (540x960) + output/karipap_bahagian<no>.jpg (helaian gambar)
set -euo pipefail
cd "$(dirname "$0")"
NO=$1; IDS=$2
python3 interp.py ${IDS//,/ }
PART=$IDS python3 overlay.py preview
read T0 T1 <<<"$(python3 -c "
__file__='overlay.py'
exec(open('overlay.py').read().split('# ------------------------------------------------------------------ primitif')[0])
ids='$IDS'.split(',')
g=[STARTS[i] for i in ids]
print(g[0][0]/FPS, sum(x[1] for x in g)/FPS)")"
OUT=../../output/karipap_bahagian$NO.mp4
ffmpeg -v error -y -i build/part_video.mp4 \
  -ss $T0 -t $T1 -i build/music.wav -ss $T0 -t $T1 -i build/sfx.wav -ss $T0 -t $T1 -i vo/vo_studio.wav \
  -filter_complex "[3:a]aformat=channel_layouts=stereo,asplit[vo][key];\
[1:a]volume=0.34[m];[m][key]sidechaincompress=threshold=0.02:ratio=5:attack=20:release=400[md];\
[2:a]volume=0.42[s];[vo][md][s]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
# helaian gambar: 8 frame sama jarak
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 build/part_video.mp4)
ffmpeg -v error -y -i build/part_video.mp4 -vf "select='not(mod(n\,$((N/8))))',scale=270:480,tile=4x2:padding=4" -frames:v 1 -q:v 3 ../../output/karipap_bahagian$NO.jpg
echo "-> $OUT ($T0 s, ${T1} s)"
