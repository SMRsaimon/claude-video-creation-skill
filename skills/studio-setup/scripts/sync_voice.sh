#!/usr/bin/env bash
# Voice -> words.json -> repaired -> aligned.json for one video.
# Usage: bash scripts/sync_voice.sh <slug> [lang]     (lang default bn)
# If voice/elevenlabs_full.mp3 is missing but per-line files voice/NN_L.mp3 exist, they are joined first.
set -euo pipefail
STUDIO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
. "$STUDIO/env.sh"
V="$STUDIO/output/${1:?usage: sync_voice.sh <slug> [lang]}"; LANG_="${2:-bn}"
PY="$STUDIO/.venv/bin/python"; S="$STUDIO/scripts"
cd "$V"
if [ ! -f voice/elevenlabs_full.mp3 ]; then
  parts=$(ls voice/[0-9][0-9]_[0-9]*.mp3 2>/dev/null | sort -V || true)
  [ -n "$parts" ] || { echo "no voice: save voice/elevenlabs_full.mp3 (or voice/NN_L.mp3 per line)" >&2; exit 1; }
  ffmpeg -v error -y -f lavfi -i anullsrc=r=44100:cl=mono -t 0.35 voice/gap.wav
  : > voice/list.txt
  for p in $parts; do printf "file '%s'\nfile 'gap.wav'\n" "$(basename "$p")" >> voice/list.txt; done
  ffmpeg -v error -y -f concat -safe 0 -i voice/list.txt -ar 44100 -ac 1 -c:a libmp3lame -q:a 2 voice/elevenlabs_full.mp3
  echo "joined $(echo "$parts" | wc -w) line files"
fi
"$PY" "$S/transcribe.py" voice/elevenlabs_full.mp3 voice/words.json --lang "$LANG_" --models-dir "$STUDIO/models/whisper"
"$PY" "$S/repair.py" voice/elevenlabs_full.mp3 voice/words.json --lang "$LANG_" --models-dir "$STUDIO/models/whisper"
"$PY" "$S/align.py" script.json voice/words.json --voice voice/elevenlabs_full.mp3 -o voice/aligned.json
