---
name: voice-script
description: Write voice-over scripts for ElevenLabs Eleven v3 with emotion/delivery tags ([curious], [excited], [pause] ...), in Bangla or English, as a paste-ready full script plus a per-line file table, kept word-for-word in sync with script.json for word timing. Use when someone needs a voice-over, narration or TTS script for a video, asks which ElevenLabs tags to use, or wants a Bangla script that sounds natural.
---

# Voice script (ElevenLabs v3)

Every video gets two files written together:

- `script.json`: the plain spoken words, grouped into scenes. This is what word timing aligns to.
- `script-voice.md`: the same lines with tags, ready to paste into ElevenLabs, plus the effect plan.

## Settings

- **Model:** Eleven v3. Tags only work on v3.
- **Voice:** pick one from the ElevenLabs library that suits the language and mood, and write its name in the file.
  A casual male Bangla voice and a clean, steady British English voice both work well for explainers.
- **Stability:** Creative or Natural. Robust ignores most tags.

## Writing rules

1. Start every line with one emotion tag. If the mood turns mid-line, add one more there.
2. At most 2-3 tags per line; more sounds unnatural.
3. Avoid the same tag on two lines in a row so the tone does not flatten.
4. Tags are not spoken. With tags removed, each line must equal the `script.json` line word for word.
5. Use commas and `!` for rhythm, `[pause]` or `[short pause]` for a beat inside a sentence.
6. Bangla: write English words in Bangla script (সার্চ, বুকিং, ওটিপি) so the pronunciation is right.
   Spell numbers as spoken (পাঁচ, not 5). English for UK audiences: UK spelling.
7. Every factual claim needs a source; list sources at the end of the file and drop claims you cannot source.
8. Short lines. One idea per line; a scene is 1-3 lines.

Tag choice and the full tag list: [references/tags.md](references/tags.md).

## File layout

~~~markdown
# <video name>: voice script

Voice: <name> · Model: Eleven v3 · Stability: Natural · Pace level: 3

## Effect plan
(table from the motion-video skill: line → time → hero effect → peak word → sound)

## Option A: whole script (paste once, save as voice/voice.mp3)
```text
[curious] ভিডিও বানাতে এত খাটনি, তবু কেউ শেষ পর্যন্ত দেখে না?
[confident] কারণটা সহজ। [short pause] মোশন নেই।
```

## Option B: per line (save each as voice/NN_L.mp3)
| File | Text |
|---|---|
| 00_0.mp3 | [curious] ভিডিও বানাতে এত খাটনি, ... |
~~~

Option A is the default: one file, timed by the `word-sync` skill. Option B gives exact line
boundaries and lets you regenerate one line without touching the rest.

`script.json` for the same video:
```json
[{"scene": "hook", "lines": ["ভিডিও বানাতে এত খাটনি, তবু কেউ শেষ পর্যন্ত দেখে না?"]},
 {"scene": "why", "lines": ["কারণটা সহজ। মোশন নেই।"]}]
```

## Tips

- A line sounds over the top: remove its tag and regenerate.
- `[pause]` ignored in Bangla: try `...`.
- Generate 2-3 takes of the hook and keep the best; the hook decides retention.
