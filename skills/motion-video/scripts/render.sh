#!/usr/bin/env bash
# Lint, render, mux the audio, embed the frame-0 thumbnail as cover, verify.
# Usage: bash render.sh output/<slug>   (after tools/build.py has written project/, audio/mix.m4a, timing.json)
# Env: SKIP_RENDER=1 re-muxes audio only (when only the sound changed).
set -euo pipefail
DIR="$(cd "$1" && pwd)"
NAME="$(basename "$DIR")"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 DO_NOT_TRACK=1
HF="$DIR/../../video-project/node_modules/.bin/hyperframes"
[ -x "$HF" ] || HF="npx hyperframes"
TOTAL="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['total'])" "$DIR/timing.json")"

cd "$DIR/project"
$HF lint .
if [ "${SKIP_RENDER:-0}" != "1" ]; then
  $HF render . -o ../render.mp4 -f 30 --crf 18 --quiet
fi
cd "$DIR"
ffmpeg -v error -y -i render.mp4 -frames:v 1 -q:v 2 thumbnail.jpg
ffmpeg -v error -y -i render.mp4 -i audio/mix.m4a -i thumbnail.jpg \
  -map 0:v:0 -map 1:a:0 -map 2:v:0 \
  -c:v:0 libx264 -crf 18 -pix_fmt:v:0 yuv420p -profile:v:0 high \
  -c:v:1 mjpeg -disposition:v:1 attached_pic \
  -c:a copy -t "$TOTAL" -movflags +faststart "$NAME.mp4"
python3 "$HERE/verify.py" "$NAME.mp4" --duration "$TOTAL"
echo "done: $DIR/$NAME.mp4"
