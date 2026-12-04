#!/usr/bin/env bash
# Set up (or repair) a complete motion-video studio. Safe to run again: finished steps are skipped.
#
# Usage: bash install.sh [studio_dir] [options]        (default studio_dir: ~/video-creation)
#   --system        also install missing system packages (ffmpeg, node 22, python venv); may ask for sudo
#   --no-model      skip the ~1.6 GB Whisper model download
#   --tts           also install the optional local test voice (Parler-TTS, ~3 GB, CPU)
#   --kenney ZIP    convert Kenney "Interface Sounds" (CC0) from a zip you downloaded into assets/sfx
#   --smoke         finish with a smoke test: build, lint, render and verify the example video
set -euo pipefail

STUDIO="$HOME/video-creation"
SYSTEM=0 MODEL=1 TTS=0 SMOKE=0 KENNEY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --system) SYSTEM=1 ;;
    --no-model) MODEL=0 ;;
    --tts) TTS=1 ;;
    --smoke) SMOKE=1 ;;
    --kenney) KENNEY="$2"; shift ;;
    -h|--help) sed -n 2,11p "$0"; exit 0 ;;
    -*) echo "unknown option $1" >&2; exit 1 ;;
    *) STUDIO="$1" ;;
  esac
  shift
done
[ "$(id -u)" -eq 0 ] && { echo "Do not run as root; the script asks for sudo only when it needs it." >&2; exit 1; }

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS="$(cd "$HERE/../.." && pwd)"
REPO_EXAMPLE="$(cd "$HERE/.." && pwd)/examples/hello-short"
say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }
OS="$(uname -s)"; IS_WSL=0; grep -qi microsoft /proc/version 2>/dev/null && IS_WSL=1

# ---------- 1. system packages ----------
say "1/9 System packages ($OS$([ $IS_WSL = 1 ] && echo ' / WSL'))"
node_ok() { have node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ]; }
py_ok() { have python3 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; }
if [ $SYSTEM = 1 ]; then
  if [ "$OS" = Darwin ]; then
    have brew || { echo "Install Homebrew first: https://brew.sh" >&2; exit 1; }
    have ffmpeg || brew install ffmpeg
    node_ok || brew install node@22
    py_ok || brew install python@3.12
  elif have apt-get; then
    have ffmpeg || sudo apt-get install -y ffmpeg
    py_ok && python3 -c 'import venv, ensurepip' 2>/dev/null || sudo apt-get install -y python3 python3-venv python3-pip
  elif have dnf; then
    have ffmpeg || sudo dnf install -y ffmpeg
    py_ok || sudo dnf install -y python3
  fi
  if ! node_ok; then
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] || curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
    . "$NVM_DIR/nvm.sh"; nvm install 22
  fi
fi
missing=""
have ffmpeg && have ffprobe || missing="$missing ffmpeg"
node_ok || missing="$missing node>=22"
py_ok || missing="$missing python>=3.10"
if [ -n "$missing" ]; then
  echo "Missing:$missing" >&2
  echo "  Ubuntu/Debian/WSL: sudo apt install ffmpeg python3-venv; Node 22 via https://github.com/nvm-sh/nvm" >&2
  echo "  macOS: brew install ffmpeg node@22 python@3.12" >&2
  echo "  Or re-run with --system to install them." >&2
  exit 1
fi
echo "ffmpeg $(ffmpeg -version | head -1 | cut -d' ' -f3) · node $(node -v) · $(python3 --version)"

# ---------- 2. folders ----------
say "2/9 Studio folders in $STUDIO"
mkdir -p "$STUDIO"/{assets/{fonts/files,vendor,sfx,music,backgrounds,channel},scripts,output,input,models/whisper,video-project}
cd "$STUDIO"; STUDIO="$(pwd)"

# ---------- 3. environment ----------
say "3/9 env.sh (telemetry off, model cache inside the studio)"
cat > env.sh <<EOF
# source this before working in the studio: . "$STUDIO/env.sh"
export STUDIO="$STUDIO"
export HF_HOME="$STUDIO/models" HF_HUB_DISABLE_TELEMETRY=1
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 DO_NOT_TRACK=1
export PATH="$STUDIO/video-project/node_modules/.bin:\$PATH"
EOF
. ./env.sh

# ---------- 4. node packages ----------
say "4/9 Node packages (pinned) in video-project/"
cd video-project
[ -f package.json ] || npm init -y >/dev/null
npm install --save-exact --no-fund --no-audit \
  hyperframes@0.8.169 gsap@3.14.2 three@0.187.0 katex@0.19.1 \
  @fontsource/anek-bangla@5.3.0 @fontsource/montserrat@5.3.0 @fontsource/inter@5.3.0
npx hyperframes telemetry disable >/dev/null 2>&1 || true
echo "hyperframes $(npx hyperframes --version)"
NM="$STUDIO/video-project/node_modules"
cd "$STUDIO"

# ---------- 5. vendor files + fonts ----------
say "5/9 Local GSAP, Three.js, KaTeX and fonts (renders run offline, no CDN)"
cp "$NM/gsap/dist/gsap.min.js" assets/vendor/
cp "$NM/three/build/three.module.js" "$NM/three/build/three.core.js" assets/vendor/
rm -rf assets/vendor/katex && mkdir -p assets/vendor/katex
cp "$NM/katex/dist/katex.min.js" "$NM/katex/dist/katex.min.css" assets/vendor/katex/
cp -r "$NM/katex/dist/fonts" assets/vendor/katex/
: > assets/fonts/fonts.css
for pkg in anek-bangla montserrat inter; do
  for w in 400 600 800; do [ -f "$NM/@fontsource/$pkg/$w.css" ] && cat "$NM/@fontsource/$pkg/$w.css" >> assets/fonts/fonts.css; done
  cp "$NM/@fontsource/$pkg/files/"*-{400,600,800}-normal.woff* assets/fonts/files/ 2>/dev/null || true
  cp "$NM/@fontsource/$pkg/LICENSE" "assets/fonts/LICENSE-$pkg.txt" 2>/dev/null || true
done
echo "fonts: $(grep -c '@font-face' assets/fonts/fonts.css) faces"

# ---------- 6. sound effects + music ----------
say "6/9 Sound effects and background music"
if [ -n "$KENNEY" ]; then
  tmp="$(mktemp -d)"; unzip -q -o "$KENNEY" -d "$tmp"
  for pair in drop_002:pop click_002:click confirmation_001:ding glass_002:chime toggle_002:toggle tick_002:tick select_002:select; do
    src="$(find "$tmp" -name "${pair%%:*}.ogg" | head -1)"
    [ -n "$src" ] && ffmpeg -v error -y -i "$src" -ar 48000 -ac 2 "assets/sfx/${pair##*:}.wav"
  done
  lic="$(find "$tmp" -iname 'license*' | head -1)"; [ -n "$lic" ] && cp "$lic" assets/sfx/LICENSE-kenney-CC0.txt
  rm -rf "$tmp"
fi
mk() { [ -f "assets/sfx/$1.wav" ] || ffmpeg -v error -y -f lavfi -i "$2" -af "$3" -ar 48000 -ac 2 "assets/sfx/$1.wav"; }
mk whoosh "anoisesrc=d=0.8:c=pink:r=48000:a=1" "asendcmd=c='0.00 lowpass f 350;0.10 lowpass f 700;0.18 lowpass f 1400;0.26 lowpass f 2600;0.34 lowpass f 3200;0.44 lowpass f 1800;0.54 lowpass f 900;0.64 lowpass f 450',lowpass=f=350:p=2,highpass=f=120,afade=t=in:d=0.34:curve=qsin,afade=t=out:st=0.34:d=0.46:curve=qsin"
mk slide "anoisesrc=d=0.45:c=white:r=48000:a=0.6" "bandpass=f=2500:w=1800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.3"
mk tick "sine=f=2400:d=0.04:r=48000" "afade=t=out:st=0.005:d=0.035"
mk pop "sine=f=520:d=0.12:r=48000" "vibrato=f=30:d=0.6,afade=t=out:st=0.01:d=0.11"
mk click "anoisesrc=d=0.03:c=white:r=48000:a=0.8" "highpass=f=1800,afade=t=out:st=0.003:d=0.027"
mk select "sine=f=880:d=0.09:r=48000" "afade=t=out:st=0.01:d=0.08"
mk toggle "sine=f=660:d=0.07:r=48000" "afade=t=out:st=0.01:d=0.06"
mk ding "sine=f=1320:d=0.9:r=48000" "afade=t=out:st=0.02:d=0.88"
mk chime "aevalsrc=0.4*sin(2*PI*1047*t)+0.3*sin(2*PI*1568*t)+0.2*sin(2*PI*2093*t):d=1.4:s=48000" "afade=t=out:st=0.02:d=1.38"
mk drop "sine=f=110:d=0.35:r=48000" "afade=t=out:st=0.02:d=0.33"
mk boing "sine=f=300:d=0.4:r=48000" "vibrato=f=12:d=0.9,afade=t=out:st=0.05:d=0.35"
ls assets/sfx | tr '\n' ' '; echo

# ---------- 7. scripts + guides ----------
say "7/9 Studio scripts and guides"
cp "$SKILLS/word-sync/scripts/"{transcribe.py,repair.py,transcribe_range.py,align.py} scripts/
cp "$SKILLS/motion-video/scripts/"{build_template.py,render.sh,verify.py} scripts/
cp "$SKILLS/reference-analysis/scripts/analyze_ref.py" scripts/
cp "$HERE/"{new_video.sh,sync_voice.sh,make_music.py,tts_test.py,smoke_voice.py} scripts/
chmod +x scripts/*.sh
cp "$SKILLS/motion-video/references/effects-playbook.md" MOTION_EFFECTS.md
cp "$SKILLS/reference-analysis/references/editing-guide.md" EDITING_GUIDE.md
cp "$SKILLS/voice-script/references/elevenlabs-guide.md" ELEVENLABS.md
cp "$SKILLS/motion-video/references/first-video.md" FIRST_VIDEO.md
[ -d "$REPO_EXAMPLE" ] && mkdir -p examples && cp -r "$REPO_EXAMPLE" examples/

# ---------- 8. python ----------
say "8/9 Python venv with faster-whisper"
if [ ! -x .venv/bin/python ]; then
  if have uv; then uv venv -q .venv; else python3 -m venv .venv; fi
fi
if have uv; then uv pip install -q -p .venv/bin/python faster-whisper==1.2.1 numpy
else .venv/bin/pip install -q faster-whisper==1.2.1 numpy; fi
[ -f assets/music/music.wav ] || .venv/bin/python scripts/make_music.py assets/music/music.wav --seconds 180
if [ $MODEL = 1 ]; then
  echo "downloading/checking Whisper large-v3-turbo into models/whisper (~1.6 GB the first time)"
  .venv/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', download_root='models/whisper'); print('whisper ok')"
fi
if [ $TTS = 1 ]; then
  [ -x .venv-tts/bin/python ] || python3 -m venv .venv-tts
  .venv-tts/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu
  .venv-tts/bin/pip install -q "git+https://github.com/huggingface/parler-tts.git" soundfile
  echo "test TTS ready: .venv-tts/bin/python scripts/tts_test.py output/<slug> --lang bn"
fi

# ---------- 9. checks ----------
say "9/9 Checks"
(cd video-project && npx hyperframes doctor) || echo "(doctor: whisper-cpp / TTS / BGM lines are optional)"
if [ $SMOKE = 1 ]; then
  bash scripts/new_video.sh hello-short --from examples/hello-short
  .venv/bin/python scripts/smoke_voice.py output/hello-short
  .venv/bin/python scripts/align.py output/hello-short/script.json output/hello-short/voice/words.json \
    --voice output/hello-short/voice/elevenlabs_full.mp3 -o output/hello-short/voice/aligned.json
  .venv/bin/python output/hello-short/tools/build.py
  bash scripts/render.sh output/hello-short
fi
cat <<EOF

Studio ready: $STUDIO
  . $STUDIO/env.sh                       load the environment
  bash scripts/new_video.sh <slug>       start a video in output/<slug>/
  FIRST_VIDEO.md                         the 10-step walkthrough
EOF
