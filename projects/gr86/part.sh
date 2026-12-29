#!/usr/bin/env bash
# Preview satu bahagian 720p: bash projects/gr86/part.sh <no> <t0> <t1>
set -euo pipefail
cd "$(dirname "$0")/../.."
node projects/gr86/render.js preview $2 $3
mkdir -p output
python3 projects/gr86/mix.py $2 $3 output/gr86_bahagian$1.mp4
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 projects/gr86/build/part_video.mp4)
ffmpeg -v error -y -i projects/gr86/build/part_video.mp4 -vf "select='not(mod(n\,$((N/10))))',scale=216:384,tile=5x2:padding=4" -frames:v 1 -q:v 3 output/gr86_bahagian$1.jpg
