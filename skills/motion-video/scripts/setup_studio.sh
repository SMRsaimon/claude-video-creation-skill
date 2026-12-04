#!/usr/bin/env bash
# Set up a motion-video studio folder: pinned npm deps, local GSAP/Three.js/KaTeX/fonts, starter sound effects.
# Usage: bash setup_studio.sh [studio_dir]   (default: ./motion-studio)
set -euo pipefail

STUDIO="${1:-motion-studio}"
command -v node >/dev/null || { echo "Node.js 22+ is required" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is required" >&2; exit 1; }
mkdir -p "$STUDIO"/{assets/vendor,assets/fonts/files,assets/sfx,assets/music,videos}
cd "$STUDIO"
STUDIO_ABS="$(pwd)"

[ -f package.json ] || npm init -y >/dev/null
npm install --save-exact --no-fund --no-audit \
  hyperframes@0.8.169 gsap@3.14.2 three@0.187.0 katex@0.19.1 \
  @fontsource/anek-bangla@5.3.0 @fontsource/montserrat@5.3.0
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
npx hyperframes telemetry disable >/dev/null 2>&1 || true

NM=node_modules
cp "$NM/gsap/dist/gsap.min.js" assets/vendor/
cp "$NM/three/build/three.module.js" "$NM/three/build/three.core.js" assets/vendor/
rm -rf assets/vendor/katex && mkdir -p assets/vendor/katex
cp "$NM/katex/dist/katex.min.js" "$NM/katex/dist/katex.min.css" assets/vendor/katex/
cp -r "$NM/katex/dist/fonts" assets/vendor/katex/

: > assets/fonts/fonts.css
for pkg in anek-bangla montserrat; do
  for w in 600 800; do cat "$NM/@fontsource/$pkg/$w.css" >> assets/fonts/fonts.css; done
  cp "$NM/@fontsource/$pkg/files/"*-{600,800}-normal.woff* assets/fonts/files/
  cp "$NM/@fontsource/$pkg/LICENSE" "assets/fonts/LICENSE-$pkg.txt" 2>/dev/null || true
done

cd assets/sfx
mk() { [ -f "$1.wav" ] || ffmpeg -v error -y -f lavfi -i "$2" -af "$3" -ar 48000 -ac 2 "$1.wav"; }
mk whoosh "anoisesrc=d=0.8:c=pink:r=48000:a=1" "asendcmd=c='0.00 lowpass f 350;0.10 lowpass f 700;0.18 lowpass f 1400;0.26 lowpass f 2600;0.34 lowpass f 3200;0.44 lowpass f 1800;0.54 lowpass f 900;0.64 lowpass f 450',lowpass=f=350:p=2,highpass=f=120,afade=t=in:d=0.34:curve=qsin,afade=t=out:st=0.34:d=0.46:curve=qsin"
mk slide "anoisesrc=d=0.45:c=white:r=48000:a=0.6" "bandpass=f=2500:w=1800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.3"
mk tick "sine=f=2400:d=0.04:r=48000" "afade=t=out:st=0.005:d=0.035"
mk pop "sine=f=520:d=0.12:r=48000" "vibrato=f=30:d=0.6,afade=t=out:st=0.01:d=0.11"
mk click "anoisesrc=d=0.03:c=white:r=48000:a=0.8" "highpass=f=1800,afade=t=out:st=0.003:d=0.027"
mk ding "sine=f=1320:d=0.9:r=48000" "afade=t=out:st=0.02:d=0.88"
mk chime "aevalsrc=0.4*sin(2*PI*1047*t)+0.3*sin(2*PI*1568*t)+0.2*sin(2*PI*2093*t):d=1.4:s=48000" "afade=t=out:st=0.02:d=1.38"
mk drop "sine=f=110:d=0.35:r=48000" "afade=t=out:st=0.02:d=0.33"
cd "$STUDIO_ABS"

echo "Studio ready: $STUDIO_ABS"
echo "  assets/vendor  gsap, three, katex     assets/fonts  Anek Bangla + Montserrat"
echo "  assets/sfx     synthesised starter sounds (replace with real ones, e.g. Kenney CC0 Interface Sounds)"
echo "  assets/music   put a royalty-free bed here as music.wav (optional)"
echo "  videos/        one folder per video"
npx hyperframes --version
