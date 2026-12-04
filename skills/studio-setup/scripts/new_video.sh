#!/usr/bin/env bash
# Start a new video folder: output/<slug>/{voice,tools,project,audio,snaps} + build.py + script stubs.
# Usage: bash scripts/new_video.sh <slug> [--from examples/hello-short]   (run from the studio root or anywhere)
set -euo pipefail
STUDIO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SLUG="${1:?usage: new_video.sh <slug> [--from dir]}"
FROM=""; [ "${2:-}" = "--from" ] && FROM="$(cd "$3" && pwd)"
case "$SLUG" in *[!a-z0-9-]*) echo "slug: lowercase letters, digits and dashes only" >&2; exit 1 ;; esac
V="$STUDIO/output/$SLUG"
mkdir -p "$V"/{voice,tools,project,audio,snaps}
[ -f "$V/tools/build.py" ] || cp "$STUDIO/scripts/build_template.py" "$V/tools/build.py"
if [ -n "$FROM" ]; then
  cp -n "$FROM/script.json" "$V/script.json" 2>/dev/null || true
  cp -n "$FROM/script-elevenlabs.md" "$V/script-elevenlabs.md" 2>/dev/null || true
fi
[ -f "$V/script.json" ] || cat > "$V/script.json" <<'J'
[
 {"scene": "hook", "lines": ["first line of the hook"]},
 {"scene": "cta", "lines": ["last line, the call to action"]}
]
J
[ -f "$V/script-elevenlabs.md" ] || cat > "$V/script-elevenlabs.md" <<'M'
# <video title>: voice script

Voice: <ElevenLabs voice> · Model: Eleven v3 · Stability: Natural · Pace level: 3 · Format: 1080x1920

## Effect plan

| Line | Time (approx.) | Hero effect | Peak word | Sound |
|---|---|---|---|---|
| 00_0 | 0-3 s | | | |

Distinct effects: · Once-only effects:

## Option A: whole script (save as voice/elevenlabs_full.mp3)

```text
[curious] ...
```

## Option B: per line (save as voice/NN_L.mp3)

| File | Text |
|---|---|
| 00_0.mp3 | [curious] ... |

## Sources
M
echo "ready: $V"
echo "next: write script.json + script-elevenlabs.md, generate the voice, save it as $V/voice/elevenlabs_full.mp3"
