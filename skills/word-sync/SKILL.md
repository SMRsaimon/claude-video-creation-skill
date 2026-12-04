---
name: word-sync
description: Get word-level timings for a voice-over (Bangla, English or any Whisper language) and map them onto the exact words of the script, so animations can land on a spoken word. Uses faster-whisper locally on CPU plus difflib character alignment and silence snapping. Use when a video, caption or animation has to be synced to speech, when someone has a voice file (ElevenLabs, recording) and a script, or when word times look stretched or wrong.
---

# Word sync

Turn `voice/elevenlabs_full.mp3` + `script.json` into `voice/aligned.json`: every script word with a start and end time.
The build then asks "when is the word X in line N spoken?" instead of guessing seconds.

## Requirements

- `ffmpeg` on PATH
- Python 3.10+ with `pip install faster-whisper numpy`
- The `large-v3-turbo` model downloads (~1.6 GB) into `--models-dir` on first run. CPU + int8 runs at about real time.

## Steps

In a studio made by the `studio-setup` skill, one command does steps 1-3:
```bash
. ~/video-creation/env.sh && bash ~/video-creation/scripts/sync_voice.sh <slug> bn
```
It also joins per-line files (`voice/00_0.mp3`, `00_1.mp3` ...) into `elevenlabs_full.mp3` when the full file is missing.

By hand: the scripts are in this skill's `scripts/` folder (copied to `<studio>/scripts/`). Run them from `output/<slug>/`
with the studio's `.venv/bin/python` and `--models-dir <studio>/models/whisper`.

1. **Transcribe** the whole voice file:
   ```bash
   python scripts/transcribe.py voice/elevenlabs_full.mp3 voice/words.json --lang bn
   ```
2. **Repair** stretched words (any word longer than 1.4 s usually swallowed its neighbours):
   ```bash
   python scripts/repair.py voice/elevenlabs_full.mp3 voice/words.json --lang bn
   ```
3. **Align** to the script and snap line starts to pauses:
   ```bash
   python scripts/align.py script.json voice/words.json --voice voice/elevenlabs_full.mp3 -o voice/aligned.json
   ```
   It prints words it could not hear. A few interpolated words are fine. Many in one line means
   the voice and the script differ: fix the script (or regenerate that line), not the times.
4. **Inspect a range** when something is still off:
   ```bash
   python scripts/transcribe_range.py voice/elevenlabs_full.mp3 /tmp/r.json 19.6 6
   ```

## Rules

- `script.json` must match the spoken words exactly once voice tags (`[excited]`) are removed.
  Numbers are spelled the way they are spoken (Bangla "পাঁচ", not "5"); `repair.py --numbers map.json` maps digits whisper writes back to words.
- Always decode with ffmpeg and pass a numpy array to `model.transcribe()`; some PyAV versions crash when given a path.
- Keep VAD on for full files, off for tiny re-transcribed slices (repair does this).
- Never hand-edit seconds into the build. If a time is wrong, fix `words.json` and re-run `align.py`.

## Using the result

`aligned.json` looks like:
```json
{"lines": [{"scene": "hook", "text": "...", "t": 0.12, "e": 2.9,
            "words": [{"w": "ভিডিও", "s": 0.12, "e": 0.55}]}], "voice_end": 41.2}
```
In a build, look up a word by line index and substring, with `nth` for repeats:
`T(3, "টিক")` returns the start of the first word in line 3 containing "টিক".
The `motion-video` skill's build template already has this helper.
