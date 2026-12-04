#!/bin/bash
# Usage: ./make.sh [out.mp4] ["contact line, e.g. 📞 0555 00 00 00"]
set -e
cd "$(dirname "$0")"
OUT=${1:-ecofeed-founder-reel.mp4}; CONTACT=${2:-}
TMP=$(mktemp -d); FPS=30; N=630; W=4; CH=$(( (N+W-1)/W ))
for k in $(seq 0 $((W-1))); do node render.js "$TMP" $FPS all "$CONTACT" $((k*CH)) $(((k+1)*CH)) & done; wait
python3 music.py "$TMP/music.wav"
ffmpeg -y -loglevel error -framerate $FPS -i "$TMP/f_%05d.png" -i "$TMP/music.wav" \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
rm -rf "$TMP"; echo "done: $OUT"
