---
name: reference-analysis
description: Measure a reference video's editing style (hard cuts, visual beats, shot lengths, pace level, loudness, pauses) and turn it into a written style brief plus pacing, animation-principle and colour rules for a new video. Also covers editing your own camera footage (cuts, punch zooms, captions, text behind a person). Use when someone shares a video and says "make it like this", asks how fast a video should be cut, wants a video's style copied, or wants to edit talking-head footage they shot.
---

# Reference analysis

Measure before you imitate. Never guess a reference's pace by eye.

## Requirements

`ffmpeg`/`ffprobe` on PATH and Python 3.8+ (standard library only).

## Steps

1. Run the analyser (in this skill's `scripts/` folder):
   ```bash
   python3 scripts/analyze_ref.py path/to/reference.mp4 out/ref --threshold 0.3
   ```
   It writes `report.md`, `cuts.json`, `contact.jpg` (the whole video on one sheet),
   `cuts/NN_<time>.jpg` (first frame after every cut) and `audio.wav`.
2. Read `report.md`, then look at `contact.jpg` and the `cuts/` frames yourself.
   Lower `--threshold` (0.2) for soft motion videos, raise it (0.4) for noisy footage.
3. Write a **Reference style** section in the video's script file answering the questions in
   [references/editing-guide.md](references/editing-guide.md) section 1 (hook, pace, type, colour,
   transitions, camera, sound), and choose one of the five pace levels.
4. Hand the brief to the build (the `motion-video` skill) and keep to it.

## Rules

- Take the style, never the content: no images, logos, music or text from the reference.
- Motion-graphics references have few hard cuts; judge them by the visual-beat interval.
- The first 3 seconds run one pace level faster than the rest; formulas and maths one level slower.
- Animate with the 12 principles and colour with 60-30-10 (both in the editing guide).

## Own footage

For talking-head or camera footage (cut silences, punch zooms, captions, text behind the person,
sound clean-up), follow section 5 of [references/editing-guide.md](references/editing-guide.md).
