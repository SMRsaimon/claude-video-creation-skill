---
name: voice-script
description: Write voice-over scripts for ElevenLabs Eleven v3 with emotion/delivery tags ([curious], [excited], [short pause] ...), in Bangla or English, as a paste-ready full script plus a per-line file table, kept word-for-word in sync with script.json for word timing; includes ElevenLabs settings, the full tag list, and how to export and place the MP3. Use when someone needs a voice-over, narration or TTS script for a video, asks which ElevenLabs tags or settings to use, wants a Bangla script that sounds natural, or asks how to generate and save the voice.
---

# Voice script (ElevenLabs v3)

Every video gets two files written together in `output/<slug>/`:

- `script.json`: the plain spoken words, grouped into scenes. Word timing aligns to this.
- `script-elevenlabs.md`: the same lines with tags, the effect plan, Option A (whole script) and Option B (per line).

The full guide (settings, every tag, export steps, what runs afterwards) is
[references/elevenlabs-guide.md](references/elevenlabs-guide.md). Read it before writing the first script.

## Essentials

- **Model Eleven v3**, stability **Natural** or **Creative**. Bangla: e.g. "Fahad Mir - Casual"; UK English: e.g. "Oliver - Clean, British and Steady".
- **Tag at the start of every line**; another tag where the mood turns mid-line; at most 2-3 per line; never the same tag on two lines in a row.
- **`[short pause]`** at sentence breaks inside a line, `[pause]` for longer beats.
- **Tags removed = `script.json` line, word for word.** Numbers spelled as spoken; English words in Bangla script for Bangla videos.
- **No sound-effect tags** in the voice (they bake sound into the file and break timing).
- **Sources** for every factual claim at the end of the file.

## Example

`script.json`:
```json
[{"scene": "hook", "lines": ["ভিডিও বানাতে এত খাটনি, তবু কেউ শেষ পর্যন্ত দেখে না?"]},
 {"scene": "why", "lines": ["কারণটা সহজ। মোশন নেই।"]}]
```

Option A block in `script-elevenlabs.md`:
```text
[curious] ভিডিও বানাতে এত খাটনি, তবু কেউ শেষ পর্যন্ত দেখে না?
[confident] কারণটা সহজ। [short pause] মোশন নেই।
```

Option B table:

| File | Text |
|---|---|
| 00_0.mp3 | [curious] ভিডিও বানাতে এত খাটনি, তবু কেউ শেষ পর্যন্ত দেখে না? |
| 01_0.mp3 | [confident] কারণটা সহজ। [short pause] মোশন নেই। |

## Handoff

The user generates the voice and saves it as `output/<slug>/voice/elevenlabs_full.mp3`
(or per-line `NN_L.mp3` files). Then run `bash scripts/sync_voice.sh <slug> bn` (the `word-sync` skill).
Wait for the file; never fabricate the final voice.
