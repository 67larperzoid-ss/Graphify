#!/bin/bash
# Join the silently rendered scenes and lay the pre-mixed soundtrack (assets/mix.wav) under them.
set -e
cd "$(dirname "$0")"
OUT=${1:-renders/Math_That_Heals_You_Up.mp4}
: > renders/scenes/list.txt
for sc in intro part1 part2 part3 outro; do echo "file '$sc.mp4'" >> renders/scenes/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i renders/scenes/list.txt -i assets/mix.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "wrote $OUT"
