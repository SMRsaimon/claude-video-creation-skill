# Audio: voice, music, sound effects, master, mux

The voice must always stay intelligible. Everything else ducks under it.
`build_template.py` does all of this automatically; the commands below are what it runs, for reference and repairs.

## 1. Buses and levels

| Bus | Content | Level | Ducking |
|---|---|---|---|
| Voice | `voice/elevenlabs_full.mp3`, untouched | as is | none |
| Music | soft bed, faded in 0.8 s and out 1.5 s | about -14 dB (-13 for short promos) | `sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300` keyed by the voice |
| UI sounds on words | pop, tick, click, select, toggle | -20 to -26 dBFS peak; high-pass pop 500 Hz, select/ding 1500 Hz, tick 2800 Hz | light: `threshold=0.05:ratio=3:attack=5:release=150` |
| Transition sounds | whoosh between scenes, ding after a key phrase, chime after the last word | -21 to -25 dBFS | only in gaps ≥ 0.2 s between lines; if one must overlap speech duck hard: `threshold=0.02:ratio=8` |
| Master | everything | **-14 LUFS integrated, -1.5 dBTP** | `loudnorm=I=-14:TP=-1.5:LRA=11`, AAC 192 kbps, 48 kHz stereo |

## 2. Music

Generate a royalty-free bed (seeded, so the same every time):
```bash
.venv/bin/python scripts/make_music.py assets/music/music.wav --seconds 180 --mood calm --bpm 96
.venv/bin/python scripts/make_music.py output/<slug>/audio/music.wav --seconds 70 --mood bright   # per-video override
```
The build uses `output/<slug>/audio/music.wav` if present, else `assets/music/music.wav`, else no music.
Make the bed at least as long as the video. A licensed track works too: convert it with
`ffmpeg -i track.mp3 -ar 48000 -ac 2 assets/music/music.wav`.

## 3. Sound-effect placement

In `build.py`: `sfx(name, time, peak_db, highpass_hz)`; `name` is `assets/sfx/<name>.wav`.

- Land UI sounds on the word with the animation (`sfx("tick", T(2, "word") + 0.15, -24, 1500)`).
- Whoosh 0.05 s before a scene starts (the `pane()` helper does this).
- No sound on the first frame; no sound on every keyword; no long runs of ticks.
- Counters: one tick per step, spaced by the tween's easing (ticks slow down as the number settles), then a small chime.
- Promos and ads: no burned-in subtitles unless asked.

Level-matching: measure each file's peak once and set `volume = target − measured`:
```bash
ffmpeg -i assets/sfx/pop.wav -af volumedetect -f null - 2>&1 | grep max_volume
```

## 4. The mix command (what build.py writes to audio/graph.txt)

Inputs: `0` voice, `1` music, `2..` one input per sound event.
```
[0:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:TOTAL[v0];
[v0]asplit=3[v][vk][vk2];
[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-14dB,apad,atrim=0:TOTAL,afade=t=in:d=0.8,afade=t=out:st=TOTAL-1.5:d=1.5[m0];
[m0][vk]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300:makeup=1[mus];
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=500,volume=GAINdB,adelay=MS:all=1[e0];
...;
[e0][e1]...amix=inputs=N:duration=longest:normalize=0,apad,atrim=0:TOTAL[fx0];
[fx0][vk2]sidechaincompress=threshold=0.05:ratio=3:attack=5:release=150:makeup=1[fx];
[v][mus][fx]amix=inputs=3:duration=first:normalize=0,atrim=0:TOTAL,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]
```
```bash
ffmpeg -y -i voice/elevenlabs_full.mp3 -i music.wav -i pop.wav ... -filter_complex_script audio/graph.txt \
  -map "[a]" -c:a aac -b:a 192k audio/mix.m4a
```
Every split output must be consumed and every stream trimmed to `TOTAL`, or ffmpeg waits forever.
`TOTAL` = last spoken word + 1.2 s (written to `timing.json`).

## 5. Render, thumbnail, mux, verify (render.sh)

```bash
cd output/<slug>/project
hyperframes lint .
hyperframes render . -o ../render.mp4 -f 30 --crf 18 --quiet
cd ..
ffmpeg -y -i render.mp4 -frames:v 1 -q:v 2 thumbnail.jpg                  # frame 0 = designed thumbnail
ffmpeg -y -i render.mp4 -i audio/mix.m4a -i thumbnail.jpg \
  -map 0:v:0 -map 1:a:0 -map 2:v:0 \
  -c:v:0 libx264 -crf 18 -pix_fmt:v:0 yuv420p -profile:v:0 high \
  -c:v:1 mjpeg -disposition:v:1 attached_pic \
  -c:a copy -t TOTAL -movflags +faststart <slug>.mp4
python ../../scripts/verify.py <slug>.mp4 --duration TOTAL
```
Only the audio changed? Rebuild the mix (`python tools/build.py`) and re-mux without rendering:
`SKIP_RENDER=1 bash scripts/render.sh output/<slug>`, or by hand keep the video stream with `-c:v:0 copy`.

## 6. Making room in the voice

Need a pause for a visual (a long scroll)? Insert silence in a **separate** step, then re-run `sync_voice.sh`
(or shift every later word time by the gap):
```bash
ffmpeg -i voice/elevenlabs_full.mp3 -i voice/elevenlabs_full.mp3 -f lavfi -t 1.5 -i anullsrc=r=44100:cl=mono -filter_complex \
 "[0:a]atrim=0:12.40,asetpts=PTS-STARTPTS[a];[1:a]atrim=12.40,asetpts=PTS-STARTPTS[b];[a][2:a][b]concat=n=3:v=0:a=1[o]" \
 -map "[o]" voice/paused.mp3
```
Doing this inside the big mix graph with `asplit`/`amix`/`apad` can hang ffmpeg.

## 7. Scene cuts

Cut halfway through the pause between lines, but never more than ~0.45 s before the next line (the template does this).

## 8. Sound library

48 kHz stereo WAVs in `assets/sfx/` named by role: `pop click ding chime toggle tick select whoosh slide drop boing`.
`install.sh` synthesises starters. Better: Kenney "Interface Sounds" (CC0, https://kenney.nl/assets/interface-sounds).
Download the zip in a browser yourself (do not script the site), then `bash install.sh --kenney ~/Downloads/kenney_interface-sounds.zip`,
which converts `drop_002→pop, click_002→click, confirmation_001→ding, glass_002→chime, toggle_002→toggle, tick_002→tick, select_002→select`
and keeps the licence file. Avoid "shimmer" logo sounds and chirpy risers; they read as cheap.

Whoosh recipe (pink noise through a sweeping low-pass):
```bash
ffmpeg -f lavfi -i "anoisesrc=d=0.8:c=pink:r=48000:a=1" -af "asendcmd=c='0.00 lowpass f 350;0.10 lowpass f 700;0.18 lowpass f 1400;0.26 lowpass f 2600;0.34 lowpass f 3200;0.44 lowpass f 1800;0.54 lowpass f 900;0.64 lowpass f 450',lowpass=f=350:p=2,highpass=f=120,afade=t=in:d=0.34:curve=qsin,afade=t=out:st=0.34:d=0.46:curve=qsin" -ac 2 whoosh.wav
```
