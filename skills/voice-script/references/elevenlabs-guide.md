# ElevenLabs voice-over guide (all videos)

Every video's voice script lives in `output/<slug>/script-elevenlabs.md`, next to `script.json`.

## 1. Settings

| Setting | Value | Why |
|---|---|---|
| Model | **Eleven v3** | emotion/delivery tags only work on v3 |
| Voice, Bangla | "Fahad Mir - Casual" (library) or any natural Bangla voice | casual, clear explainer tone |
| Voice, UK English | "Oliver - Clean, British and Steady" (library) | steady narrator |
| Stability | **Creative** or **Natural** | Robust mostly ignores tags |
| Speed | default (1.0); 0.95 for lessons with formulas | |
| Output | MP3, 44.1 kHz, 128 kbps or better | what the pipeline expects |

Another voice is fine; write its name at the top of `script-elevenlabs.md` so later videos match.

## 2. Writing rules

1. **Every line starts with an emotion tag.**
2. **Mood turns mid-line? Add a tag at that point.** At most 2-3 tags per line; more sounds unnatural.
3. **No same tag on two lines in a row** (the tone flattens).
4. **`[short pause]` at sentence breaks inside a line** where you want a beat, `[pause]` for a longer one.
   Commas and `!` also shape rhythm. If `[pause]` is ignored in Bangla, try `...`.
5. **Tags are not spoken.** With tags removed, each line must equal the `script.json` line word for word,
   or word timing breaks.
6. **Bangla:** write English words in Bangla script (সার্চ, বুকিং, ওটিপি) and numbers as spoken (পাঁচ, not 5).
   **UK English:** UK spelling (enrol, memorise, centre).
7. **Facts need sources.** List them under `## Sources` at the end; drop any claim you cannot source.
8. **Short lines,** one idea each; a scene is 1-3 lines.

## 3. Complete tag list

### Emotion and delivery (use these)

| Tag | When |
|---|---|
| `[curious]` | questions, hooks, building curiosity |
| `[excited]` | the main benefit, "all in one place", success moments |
| `[warmly]` | guiding, talking like a friend |
| `[confident]` | clear instructions, the first step |
| `[cheerful]` | ordinary steps, breaking monotony |
| `[playful]` | examples, light jokes, the CTA |
| `[reassuring]` | login, payment, privacy: wherever the viewer needs trust |
| `[slowly]` | important facts that need attention |
| `[softly]` | the last line, ending gently |
| `[pause]` / `[short pause]` | a beat inside a sentence |
| `[voice breaking]` | a real emotional moment; at most once per video |

### Character voices (stories and comedy only)

`[sleepy drowsy voice]`, `[witch voice]`, `[drunken voice]`. Never in educational, religious or brand videos.

### Sound-effect tags (do not use in the voice)

`[keyboard typing]` `[echoing]` `[knocking on door]` `[bell ringing]` `[phone ringing]` `[dog barking]`
`[crowd cheering]` `[applause]` `[rain falling]` `[drum roll]` `[heartbeat]` `[engine starting]`

They bake the sound into the voice file (it cannot be turned down, moved or removed), and they confuse
word timing. Sound effects are mixed separately (motion-video `references/audio-mix.md`).
Exceptions: `[echoing]` on a single word after listening to it; `[heartbeat]` or `[rain falling]` generated
as a **separate** file (tag only, no words) and mixed like any other effect. No `[dog barking]`, `[crowd cheering]`,
`[applause]` or `[drum roll]` in religious content.

## 4. File layout (`script-elevenlabs.md`)

1. Header: voice, model, stability, pace level, format.
2. `## Effect plan` (mandatory, from the motion-video skill).
3. `## Option A: whole script` in one `text` code block, for a single paste.
4. `## Option B: per line`, a table per scene: file name `NN_L.mp3` (two-digit scene number, line number:
   `00_0.mp3`, `00_1.mp3`, `01_0.mp3`) and the tagged text.
5. `## Sources`.

## 5. Generate and export

1. Open ElevenLabs → **Text to Speech**. Choose model **Eleven v3**, the voice, and stability **Natural** or **Creative**.
2. **Option A (default):** paste the whole Option A block → Generate. Listen through once. If one line sounds
   over the top, remove or change its tag and regenerate (or fix only that line with Option B).
3. Download as **MP3** and save it exactly as:
   ```
   output/<slug>/voice/elevenlabs_full.mp3
   ```
4. **Option B (exact line control):** generate each table row separately and save each as
   `output/<slug>/voice/00_0.mp3`, `00_1.mp3`, `01_0.mp3` ... `sync_voice.sh` joins them with 0.35 s gaps into
   `elevenlabs_full.mp3` automatically when the full file is missing. By hand:
   ```bash
   cd output/<slug>/voice
   ffmpeg -f lavfi -i anullsrc=r=44100:cl=mono -t 0.35 gap.wav
   for f in $(ls [0-9][0-9]_*.mp3 | sort -V); do echo "file '$f'"; echo "file 'gap.wav'"; done > list.txt
   ffmpeg -f concat -safe 0 -i list.txt -ar 44100 -ac 1 -c:a libmp3lame -q:a 2 elevenlabs_full.mp3
   ```
5. Tell the agent the file is in place. Never let the agent invent or synthesise the final voice.
   (For layout tests before the real voice exists, the studio's optional `scripts/tts_test.py` makes a local test voice.)

## 6. What happens next (word timing)

```bash
. ~/video-creation/env.sh
bash scripts/sync_voice.sh <slug> bn        # en for English
```
which runs:
1. `transcribe.py` – faster-whisper `large-v3-turbo` (CPU, int8, VAD on) → `voice/words.json`
2. `repair.py` – re-transcribes any word stretched over 1.4 s → fixes `words.json` in place
3. `align.py` – matches whisper's words to `script.json` letter by letter, snaps line starts to pauses → `voice/aligned.json`

`align.py` prints any script word it could not hear. Many in one line means the voice and the script differ:
fix the script line (or regenerate that voice line), then run `sync_voice.sh` again.

## 7. Tips

- Generate 2-3 takes of the hook and keep the best.
- A whole take sounds flat: switch stability to Creative.
- Mispronounced English word in Bangla: spell it phonetically in Bangla script.
