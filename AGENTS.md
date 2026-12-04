# AGENTS.md: set up the motion-video studio and make the first video

You are an AI coding agent. The user gave you this repository so you can set up a complete local
motion-video studio and then help them make videos. Follow these steps in order. After each step, show
the user the key output. If a step fails, stop, explain why and how to fix it; do not guess past a failure.

## Part A: setup

1. **Clone** (skip if you are already inside the repo):
   ```bash
   git clone --depth 1 https://github.com/SMRsaimon/claude-video-creation-skill ~/claude-video-creation-skill
   cd ~/claude-video-creation-skill
   ```
2. **Read** `skills/studio-setup/SKILL.md`. It explains every step the installer takes.
3. **Check the system** (the installer also does this):
   ```bash
   uname -a; ffmpeg -version | head -1; node -v; python3 --version
   ```
   Need: ffmpeg, Node 22+, Python 3.10+. Windows users must be inside WSL2 Ubuntu, in `~/`, not `/mnt/c`.
   If anything is missing, **ask the user before using sudo**, then run `bash install.sh --system ...` or the
   commands the installer prints.
4. **Install** skills and studio (default studio: `~/video-creation`):
   ```bash
   bash install.sh
   ```
   Optional, ask the user first:
   - `--kenney <zip>`: real CC0 interface sounds; the user downloads https://kenney.nl/assets/interface-sounds in a browser.
   - `--tts`: local test voice (~3 GB) to try layouts before ElevenLabs.
   - another folder: `bash install.sh ~/my-studio`.
5. **Smoke test:**
   ```bash
   bash install.sh --smoke
   ```
   It must end with `PASS` (H.264 1080x1920, AAC, duration, -14 LUFS, cover). Extract one frame and show it:
   `ffmpeg -ss 4 -i ~/video-creation/output/hello-short/hello-short.mp4 -frames:v 1 /tmp/frame.jpg`.
6. **Report** what was installed, anything skipped, and where things are:
   `~/video-creation/{env.sh, FIRST_VIDEO.md, MOTION_EFFECTS.md, ELEVENLABS.md, EDITING_GUIDE.md, scripts/, output/}`.

## Part B: every later session

```bash
. ~/video-creation/env.sh && cd ~/video-creation
```
Use the skills: `motion-video` (pipeline), `voice-script` (ElevenLabs), `word-sync` (timing),
`reference-analysis` (when the user shares a reference video).

## Part C: the first real video

Follow `~/video-creation/FIRST_VIDEO.md` (same as `skills/motion-video/references/first-video.md`):

1. Idea → plan; `bash scripts/new_video.sh <slug>`
2. Effect plan table in `output/<slug>/script-elevenlabs.md` (from `MOTION_EFFECTS.md`)
3. `script.json` + tagged ElevenLabs script (`ELEVENLABS.md`); get the user's approval
4. The user generates the voice and saves `output/<slug>/voice/elevenlabs_full.mp3`; wait for it
5. `bash scripts/sync_voice.sh <slug> bn` (or `en`)
6. Write the scenes in `output/<slug>/tools/build.py`; `.venv/bin/python output/<slug>/tools/build.py`
7. `cd output/<slug>/project && hyperframes lint .` → 0 errors
8. `hyperframes snapshot . -o ../snaps --at <times> --no-end --describe false`; look at `contact-sheet.jpg`; fix and repeat
9. `bash scripts/render.sh output/<slug>` → `PASS`
10. Write `output/<slug>/youtube.txt` (3 titles, description, hashtags, tags) and report

## Rules that always apply

- Never fabricate the final voice; never invent facts (sources in the script file).
- One hero effect per scene; peaks land on the spoken word (`T(line, "word")`), never hard-coded seconds.
- Animate transforms and opacity only; no `repeat:-1`; seeded randomness; all assets local.
- Look at the snapshots yourself before every render.
- Keep the user's API keys and personal files out of any repo or upload.
