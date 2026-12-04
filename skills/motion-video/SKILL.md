---
name: motion-video
description: Make an advanced motion-graphics video (YouTube Shorts, Reels, explainers, lessons) from code with HyperFrames + GSAP, optional Three.js 3D and KaTeX formulas, every animation timed to the words of a voice-over, with ducked music, level-matched sound effects and a designed first-frame thumbnail. Full pipeline: plan → script → voice → word timing → build → lint/snapshot → render → mix → verify. Use when someone asks for a motion video, animated short, explainer, kinetic-typography video, or "an After Effects-style video" made with AI or code, or wants an existing HyperFrames composition improved.
---

# Motion video

A video is a Python `build.py` that writes one HTML page with one paused GSAP timeline. HyperFrames
seeks that timeline frame by frame in headless Chrome and renders an MP4. Every tween's time comes
from a spoken word, so motion lands on the voice.

## Requirements

- Node.js 22+, `ffmpeg`, Python 3.10+ with `faster-whisper` (for the `word-sync` skill).
- Once per machine: `bash scripts/setup_studio.sh my-studio` installs pinned `hyperframes`, `gsap`,
  `three`, `katex` and fonts, copies them into `my-studio/assets/`, and synthesises starter sound effects.
- Each video lives in `my-studio/videos/<name>/`.

## Pipeline

1. **Plan.** Ask (or decide) format (vertical 1080x1920 by default), length, language, audience and goal.
   If a reference video is given, run the `reference-analysis` skill first. Pick a pace level.
2. **Script + effect plan.** Write `script.json` and the voice script with the `voice-script` skill.
   In the same file write the **effect plan table**: line → time → hero effect → peak word → sound.
   Choose effects from [references/effects-playbook.md](references/effects-playbook.md).
   No table, no build. One hero effect per scene; 3-6 distinct effects per minute.
3. **Voice.** The user generates the voice (ElevenLabs v3) and saves it as `voice/voice.mp3`.
   Never invent a voice file; wait for it.
4. **Word timing.** Run the `word-sync` skill: `transcribe.py` → `repair.py` → `align.py` → `voice/aligned.json`.
5. **Build.** Copy [scripts/build_template.py](scripts/build_template.py) to `tools/build.py` and replace
   its SCENES section. Keep its helpers: `T(line, "word", nth)` for times, `fin/to/show/fout/pop/slap` for
   tweens, `sfx(name, t, peak_db, highpass)` for sounds, `pane(scene, html)` for scene layers.
   Times are always `T(...) ± a small offset`, never hard-coded seconds.
   Run `python tools/build.py`: it writes `project/`, `audio/mix.m4a` and `timing.json`.
6. **Lint and snapshot.** In `project/`: `npx hyperframes lint .` must show 0 errors. Then
   `npx hyperframes snapshot . -o ../snaps --at <mid-point of every hero effect> --no-end --describe false`
   and **look at the contact sheet yourself**. Fix overlap, wrapped or clipped text, things shown at the
   wrong time, anything in the Shorts UI zone (bottom 400 px, right 120 px). Repeat until clean.
7. **Render, mix, verify.** `bash scripts/render.sh videos/<name>` renders, muxes the mix, embeds frame 0
   as the cover thumbnail and runs `verify.py` (H.264, size, fps, AAC, duration, -14 LUFS).
   If only the audio changed, `SKIP_RENDER=1` re-muxes without rendering.
8. **Report** the output path, duration, effects used, and the verify result.

## Hard rules

- Animate only `x, y, scale, rotation, opacity` (plus SVG `attr` and counter `innerText`). No `left/top/width`.
- No CSS `transform` on anything GSAP moves; set start poses with `tl.set(..., 0)`.
- Late `fromTo` tweens get `immediateRender:false`; elements that enter later get `opacity:0` in CSS.
- No `repeat:-1`; no overlapping tweens on the same property; no `Math.random()` (seeded PRNG only).
- Never animate `filter: blur` or `backdrop-filter`; motion blur is ghost copies.
- Three.js: tween a plain proxy object with GSAP and redraw from it in `tl.eventCallback("onUpdate", draw)`;
  `preserveDrawingBuffer: true`; time from `tl.time()`. KaTeX: render before the timeline, animate the wrapper.
- All assets local (no CDN). Frame 0 is a designed `#thumb` layer that fades ~0.3 s after the voice starts.
- Voice always intelligible: music and effects sidechain-ducked, transition sounds only in pauses, master at -14 LUFS.
- Text ≥ 40 px on vertical video. Red/green only for wrong/right.

Details: [references/hyperframes-rules.md](references/hyperframes-rules.md) (page contract, lint fixes,
Three.js and KaTeX patterns) and [references/audio-mix.md](references/audio-mix.md) (buses, levels, sound library).

## Folder layout

```
my-studio/
  assets/   vendor/ (gsap, three, katex)  fonts/  sfx/  music/
  videos/<name>/
    script.json  script-voice.md  voice/voice.mp3  voice/words.json  voice/aligned.json
    tools/build.py  project/  audio/mix.m4a  snaps/  timing.json  render.mp4  <name>.mp4  thumbnail.jpg
```
