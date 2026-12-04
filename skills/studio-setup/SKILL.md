---
name: studio-setup
description: Set up, check or repair a complete local motion-video studio from nothing - folder tree, ffmpeg, Node 22, Python venv, pinned HyperFrames/GSAP/Three.js/KaTeX/fonts, faster-whisper with its model, sound effects, background music, optional local test TTS, telemetry-off environment - and prove it with a rendered, verified smoke-test video. Use when someone gives you this repository link or asks to install or set up the video skills, the motion-video studio or HyperFrames, when a command from the other video skills fails because a tool or folder is missing, or on a new machine.
---

# Studio setup

Goal: after this skill, the `motion-video`, `voice-script`, `word-sync` and `reference-analysis` skills work
with no further setup. Everything runs locally on CPU. Default studio folder: `~/video-creation`.

## Fast path (do this)

1. Find this skill's folder (e.g. `~/.claude/skills/studio-setup` or `<repo>/skills/studio-setup`).
2. Run the installer and show the user its output:
   ```bash
   bash <skill>/scripts/install.sh ~/video-creation
   ```
   It is idempotent: re-running skips finished work and repairs missing pieces.
3. If it stops at **1/9 System packages**, ask the user before anything that needs `sudo`, then either run the
   printed commands or re-run with `--system` (installs ffmpeg/python with apt, dnf or brew, and Node 22 with nvm).
4. Optional extras (ask the user):
   - `--kenney ~/Downloads/<zip>`: real CC0 interface sounds. The user downloads the zip from
     https://kenney.nl/assets/interface-sounds in a browser; never script the site.
   - `--tts`: local Parler-TTS test voice (~3 GB) for layout tests before the ElevenLabs voice exists.
   - `--no-model`: skip the 1.6 GB Whisper download now (it downloads on first use instead).
5. Prove it works:
   ```bash
   bash <skill>/scripts/install.sh ~/video-creation --smoke
   ```
   This makes `output/hello-short` from the example with a tone stand-in voice, aligns, builds, lints, renders,
   muxes and verifies. It must end with `PASS`. Show the user `output/hello-short/snaps` or a frame of the MP4.
6. Tell the user the studio is ready, list anything skipped, and point to `FIRST_VIDEO.md`.

## What the installer does (9 steps)

| Step | What | Check |
|---|---|---|
| 1 | Detect OS (Linux, macOS, WSL). Require `ffmpeg`/`ffprobe`, Node ≥ 22, Python ≥ 3.10; `--system` installs them | versions printed |
| 2 | Folders: `assets/{fonts/files,vendor,sfx,music,backgrounds,channel}`, `scripts/`, `output/`, `input/`, `models/whisper/`, `video-project/` | tree exists |
| 3 | `env.sh`: `HF_HOME=<studio>/models`, `HF_HUB_DISABLE_TELEMETRY=1`, `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_SKIP_SKILLS=1`, `DO_NOT_TRACK=1`, HyperFrames on `PATH` | `. env.sh` |
| 4 | `video-project/package.json` with exact versions: `hyperframes@0.8.169 gsap@3.14.2 three@0.187.0 katex@0.19.1 @fontsource/anek-bangla @fontsource/montserrat @fontsource/inter` (5.3.0); telemetry disabled | `hyperframes --version` = 0.8.169 |
| 5 | Copy `gsap.min.js`, `three.module.js` + `three.core.js`, KaTeX (js, css, fonts) to `assets/vendor/`; build `assets/fonts/fonts.css` + woff2 files + licences (renders never use a CDN) | font-face count printed |
| 6 | Sound effects in `assets/sfx/` (48 kHz stereo WAV): Kenney conversion if given, otherwise synthesised `whoosh slide tick pop click select toggle ding chime drop boing` | file list printed |
| 7 | Copy runtime scripts into `scripts/` and the guides to the studio root (`MOTION_EFFECTS.md`, `EDITING_GUIDE.md`, `ELEVENLABS.md`, `FIRST_VIDEO.md`) plus `examples/` | files exist |
| 8 | `.venv` (uv if present, else venv) with `faster-whisper==1.2.1 numpy`; background music `assets/music/music.wav` (180 s, seeded synth); Whisper `large-v3-turbo` download into `models/whisper/`; optional `.venv-tts` | `whisper ok` |
| 9 | `hyperframes doctor` (whisper-cpp, TTS and BGM lines there are optional); optional smoke test | `PASS` |

## Resulting tree

```
~/video-creation/
  env.sh  MOTION_EFFECTS.md  EDITING_GUIDE.md  ELEVENLABS.md  FIRST_VIDEO.md
  assets/fonts/  assets/vendor/  assets/sfx/  assets/music/  assets/backgrounds/  assets/channel/
  scripts/   new_video.sh  sync_voice.sh  render.sh  verify.py  build_template.py  make_music.py
             transcribe.py  repair.py  transcribe_range.py  align.py  analyze_ref.py  tts_test.py  smoke_voice.py
  video-project/   package.json  node_modules/
  models/whisper/  .venv/  (.venv-tts/)  input/  examples/hello-short/
  output/<slug>/   script.json  script-elevenlabs.md  voice/  tools/build.py  project/  audio/  snaps/
```
`assets/channel/` holds the user's own logo or channel art for thumbnails and end cards; `assets/backgrounds/`
holds reusable background images or loops. Both start empty.

## Per-OS notes

- **Ubuntu/Debian (and WSL2 Ubuntu):** `sudo apt install ffmpeg python3-venv`; Node 22 via nvm (no sudo). On WSL keep the studio
  inside the Linux filesystem (`~/`), not `/mnt/c`, or renders crawl. HyperFrames downloads its own headless Chrome; if it
  complains about missing libraries run `npx hyperframes doctor` in `video-project/` and install what it lists.
- **macOS:** `brew install ffmpeg node@22 python@3.12` (then follow brew's PATH hint for node@22).
- **Windows:** use WSL2 (Ubuntu) and follow the Linux notes; native Windows shells are not supported by the scripts.
- **No GPU needed.** Rough speed on a laptop CPU: transcription about real time; rendering 2-3 s per second of video.

## Known issues

- faster-whisper with some PyAV versions crashes when given a file path; the scripts always decode with ffmpeg to a numpy array.
- `hyperframes` must be the pinned 0.8.169; other versions may change lint rules or CLI flags. `doctor` reporting a newer
  version available is expected; do not upgrade. Always call it from `video-project/` or via `env.sh`'s PATH, never a bare `npx` elsewhere
  (that fetches the latest version).
- Never run the pipeline as root.
- A render that seems stuck is usually a huge composition; snapshot first, and check `hyperframes doctor`.
