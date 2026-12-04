# First video in 10 steps

The agent follows these steps in order, in the studio made by the `studio-setup` skill
(default `~/video-creation`). Start every shell with `. ~/video-creation/env.sh && cd ~/video-creation`.
Stop and tell the user when a step fails; never guess past a failure.

## 1. Idea → plan

Ask for (or decide and state): topic, audience, language (bn/en), length (Short 30-60 s or long 2-5 min),
format (vertical 1080x1920 default), goal/CTA, style (dark + one accent by default, 60-30-10).
If the user gives a reference video, run the `reference-analysis` skill and write its "Reference style" notes.
Pick a pace level (1-5, `EDITING_GUIDE.md`). Choose a slug: `bash scripts/new_video.sh <slug>`.

## 2. Effect plan

In `output/<slug>/script-elevenlabs.md` fill the `## Effect plan` table: line → approx. time → hero effect →
peak word → sound. Choose from `MOTION_EFFECTS.md` (quick picker + typical sets).
Rules: one hero effect per scene, 3-6 distinct effects per minute, Dolly Zoom / Frame Break / Zoom Through Cut once at most,
real screenshots before drawn mock-ups, a designed frame-0 thumbnail.

## 3. script.json + ElevenLabs script

Write `output/<slug>/script.json` (scenes → lines, plain spoken words) and the tagged Option A / Option B
blocks in `script-elevenlabs.md` following `ELEVENLABS.md` (tag at the start of every line, `[short pause]` at
sentence breaks, tags removed = script.json word for word, sources listed). Show both to the user for approval.

## 4. The user generates the voice

The user pastes Option A into ElevenLabs (Eleven v3, stability Natural/Creative), downloads the MP3 and saves it as
`output/<slug>/voice/elevenlabs_full.mp3` (or the per-line `NN_L.mp3` files). Wait for it.
(Optional layout test before that: `.venv-tts/bin/python scripts/tts_test.py output/<slug> --lang bn`.)

## 5. Transcribe and align

```bash
bash scripts/sync_voice.sh <slug> bn
```
Check the "not heard" list. If many words in a line are missing, the voice differs from `script.json`: fix and rerun.

## 6. Build

Edit `output/<slug>/tools/build.py`: replace the SCENES section with one block per scene from the effect plan,
using `T(line, "word")` for every time, `pane()`, `fin/to/pop/slap/show/fout`, `sfx()`, and the `#thumb` layer.
Recipes: `MOTION_EFFECTS.md`; Three.js/KaTeX patterns: motion-video `references/hyperframes-rules.md`.
```bash
.venv/bin/python output/<slug>/tools/build.py        # → project/, audio/mix.m4a, timing.json
```
Any `MISS` line means a word lookup failed; fix the substring.

## 7. Lint

```bash
cd output/<slug>/project && hyperframes lint . ; cd ~/video-creation
```
Must be `0 errors`. Fix warnings too (see the lint table in `references/hyperframes-rules.md`).

## 8. Snapshot review

```bash
cd output/<slug>/project
hyperframes snapshot . -o ../snaps --at 0.1,<mid-point of every hero effect>,<last second> --no-end --describe false
cd ~/video-creation
```
Open `output/<slug>/snaps/contact-sheet.jpg` and look at it. Check: frame 0 is the thumbnail; no overlap; no
wrapped or clipped text; nothing visible before its word; nothing important below y 1500 or in the right 120 px;
text ≥ 40 px. Fix in `build.py`, rebuild, snapshot again until clean.

## 9. Render, mux, verify

```bash
bash scripts/render.sh output/<slug>
```
It lints, renders (`-f 30 --crf 18`), exports frame 0 as `thumbnail.jpg`, muxes `audio/mix.m4a` with the
cover embedded, trims to `TOTAL`, and runs `verify.py` (H.264 1080x1920 yuv420p 30 fps, AAC, duration ±0.12 s,
-14 LUFS ±1.5). It must print `PASS`. Audio-only fixes: `python tools/build.py` then `SKIP_RENDER=1 bash scripts/render.sh output/<slug>`.

## 10. YouTube text

Write `output/<slug>/youtube.txt` in the video's language:

```
TITLE (pick one)
1. <curiosity hook, ≤ 70 characters> #shorts
2. <benefit-led title> #shorts
3. <question title> #shorts

DESCRIPTION
<2 lines: the problem and the promise>

In this video:
✅ <point 1>
✅ <point 2>
✅ <point 3>

<CTA: comment / subscribe / link>

#shorts #<topic> #<language>tutorial ...

TAGS
<10-15 comma-separated search phrases>
```
`#shorts` only on vertical videos under 60 s (3 min max). Report to the user: the final file
`output/<slug>/<slug>.mp4`, its duration, the effects used, the verify result and the three title options.
