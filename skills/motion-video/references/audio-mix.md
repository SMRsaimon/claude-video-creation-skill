# Audio: voice, music, sound effects

The voice must always stay intelligible. Everything else ducks under it.

## Buses

1. **Voice**: the ElevenLabs (or recorded) file, untouched.
2. **Music**: a soft bed at about -13 to -14 dB, faded in and out, sidechain-compressed by the voice:
   `sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300`.
3. **Sound effects**, two kinds:
   - **UI sounds on words** (pop, tick, click, select, toggle): quiet (-20 to -26 dB peak), high-passed
     (pop ~500 Hz, select/ding ~1500 Hz, tick ~2800 Hz), lightly ducked (`ratio=3`).
   - **Transition sounds in pauses** (whoosh between scenes, ding after a key phrase, chime after the last word):
     only in gaps of at least 0.2 s between lines, never on a spoken word. Duck harder if they overlap speech.
4. **Master**: `loudnorm=I=-14:TP=-1.5:LRA=11` (YouTube/Shorts loudness), AAC 192 kbps, 48 kHz stereo.

## Level-matching

Measure each effect's peak once (`ffmpeg -i x.wav -af volumedetect -f null -`, read `max_volume`) and set
`volume = target_peak − measured_peak`. Then a `pop` at -24 means -24 dBFS peak, whatever the file.

## Rules

- No sound on the first frame.
- Counters always get ticks: one per step, spaced by the tween's easing so they slow as the number settles, then a small chime.
- Not every keyword needs a sound; long runs of ticks are tiring.
- Promos and ads: no burned-in subtitles unless asked.
- Need room for a visual (a long scroll)? Insert silence into the voice at a pause in a **separate** step
  (`atrim` before + `anullsrc` + `atrim` after, `concat`), then shift all later word times. Doing it inside the
  big mix graph with `asplit`/`amix`/`apad` can hang ffmpeg.
- Scene cuts: halfway through the pause between lines, but never more than ~0.45 s before the next line.

## Sound library

Keep a small folder of 48 kHz stereo WAVs named by role: `pop, click, ding, chime, toggle, tick, select,
whoosh, slide, drop, boing`. Good free sources: Kenney "Interface Sounds" (CC0, download it yourself) and
sounds you synthesise. `scripts/setup_assets.sh` synthesises a whoosh, a slide and a tick with ffmpeg so a
first build works; replace them with better ones when you have them. Keep each pack's licence file next to it.

Whoosh recipe (pink noise through a sweeping low-pass):
```bash
ffmpeg -f lavfi -i "anoisesrc=d=0.8:c=pink:r=48000:a=1" -af "asendcmd=c='0.00 lowpass f 350;0.10 lowpass f 700;0.18 lowpass f 1400;0.26 lowpass f 2600;0.34 lowpass f 3200;0.44 lowpass f 1800;0.54 lowpass f 900;0.64 lowpass f 450',lowpass=f=350:p=2,highpass=f=120,afade=t=in:d=0.34:curve=qsin,afade=t=out:st=0.34:d=0.46:curve=qsin" -ac 2 whoosh.wav
```

Avoid "shimmer" logo sounds and chirpy risers; they read as cheap.
