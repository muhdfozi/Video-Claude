#!/usr/bin/env bash
# Gabung video overlay + VO studio + muzik (ducking) + SFX -> output/raysha-mg_<MODE>.mp4
#   bash projects/raysha-mg/mix.sh preview|final
set -euo pipefail
cd "$(dirname "$0")/../.."
MODE=${1:-preview}
P=projects/raysha-mg
VID=$P/build/$([ "$MODE" = final ] && echo video.mp4 || echo preview_video.mp4)
OUT=output/raysha-mg_$([ "$MODE" = final ] && echo final || echo PREVIEW).mp4
mkdir -p output
ffmpeg -v error -y -i "$VID" -i $P/build/music.wav -i $P/build/sfx.wav -i projects/anim3d/vo/vo_studio.wav \
  -filter_complex "[3:a]aformat=channel_layouts=stereo,asplit[vo][key];\
[1:a]volume=0.34[m];[m][key]sidechaincompress=threshold=0.02:ratio=5:attack=20:release=400[md];\
[2:a]volume=0.42[s];[vo][md][s]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "-> $OUT"
