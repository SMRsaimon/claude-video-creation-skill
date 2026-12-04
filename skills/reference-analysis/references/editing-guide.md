# Editing guide: pace, motion, colour, own footage

The effects playbook (`motion-video/references/effects-playbook.md`) says which effect to use when.
This file says how fast the video moves, how to make motion feel alive, how to pick colours,
and how to edit footage you shot yourself.

## 1. Reading the reference report

`analyze_ref.py` measures three things:

- **Hard cuts:** the picture changes abruptly (ffmpeg scene score above the threshold).
- **Visual beats:** big on-screen changes, including fades, pops and zooms. Motion-graphics videos
  have few hard cuts, so judge their pace from the beat interval instead.
- **Loudness and pauses** of the mix.

Then write a **Reference style** section in the video's script file, answering:

| Look at | Question |
|---|---|
| Hook | What happens in the first 3 seconds? Text, a face, or a surprise? |
| Pace | Average shot or beat length? Which pace level below? |
| Type | Font style, size, words on screen at once, position? |
| Colour | Background, panel and accent colours (60-30-10)? |
| Transitions | Cut, zoom, shape wipe, or slide? |
| Camera | Slow push-in, snap zoom, pan, or locked? |
| Sound | A sound on every change? How loud is the music? Does it duck under the voice? |

Take the style, never the content. Do not put the reference's images, logos, music or text in your video.

## 2. Five pace levels

Pick one before building and write it in the script file so the whole video keeps one rhythm.

| Level | Avg shot/beat | Motion | Sound | Typical use |
|---|---|---|---|---|
| 1 Very fast | 0.5-1 s | something moves on almost every word | on every change | hype promo, trailer |
| 2 Fast | 1-2 s | every phrase | most changes | comedy short, hooks |
| 3 Medium | 2-3.5 s | one key motion per sentence | key moments | tutorial short, news short |
| 4 Calm | 3.5-6 s | one per idea, with breathing room | little, soft | long lessons, explainers |
| 5 Slow | 6 s+ | minimal, slow camera | almost none, music only | corporate, reflective |

- **Hook:** whatever the level, the first 3 seconds run one level faster.
- **Long videos:** every 30-40 seconds, before it gets monotonous, add a small reset: a new scene, a camera move or a snap zoom.
- **Maths and formulas:** drop one level. Viewers need time to read.

## 3. The 12 principles of animation in GSAP

| # | Principle | Meaning | In GSAP / HyperFrames |
|---|---|---|---|
| 1 | Squash & stretch | shape compresses and stretches in motion | at the end of a pop `scaleX:1.08, scaleY:0.92`, then back to 1 |
| 2 | Anticipation | a small move the other way before the big one | `y:+8` for 0.1 s before rising |
| 3 | Staging | the eye goes to one thing at a time | others at `opacity:.4`; one hero effect per scene |
| 4 | Pose to pose | key poses first, in-betweens after | tween between key poses, let easing do the middle |
| 5 | Follow through & overlap | parts do not all stop together | `stagger`, children 0.05-0.1 s late, `back.out` |
| 6 | Slow in, slow out | slow at start and end | `power2/3.inOut`; linear (`none`) only for mechanical things like clocks or orbits |
| 7 | Arcs | natural motion follows curves | different eases on x and y (`x: power1.out`, `y: power2.in`) |
| 8 | Secondary action | a small supporting move | a button's shadow on click, a sparkle with a pop |
| 9 | Timing | duration conveys weight and mood | light things 0.2-0.3 s, heavy things 0.6-0.9 s |
| 10 | Exaggeration | a bit more than real | overshoot `back.out(2)`, stamp at `scale:1.7` then 1 |
| 11 | Solid drawing | shapes have weight and depth | light and shadow in 3D, `box-shadow` on cards, one consistent perspective |
| 12 | Appeal | clear and pleasant | rounded corners, enough whitespace, few things per frame |

## 4. The 60-30-10 colour rule

| Share | Where | Example (dark style) |
|---|---|---|
| 60% dominant | background | deep blue/violet gradient `#0a0b22` |
| 30% secondary | cards, panels, large text | white cards or `rgba(15,23,42,.9)` panels |
| 10% accent | highlights, CTA, key numbers | yellow `#facc15` or green `#22c55e`, pick one as the main accent |

- **Red and green only for meaning** (wrong / right), never as decoration.
- **Contrast:** at least 4.5:1 between text and background, 3:1 for very large text. Shorts are watched on small screens, so more is better.
- **Keep a series consistent:** the same palette across a playlist so viewers recognise the channel from the thumbnail.

## 5. Editing your own camera footage

### While shooting
1080p or 4K at 30 fps. Use a lav mic and light the face from the front. Leave headroom so a later
zoom does not crop the head. If you fluff a line, do not stop: say it again and cut later.

### Steps
1. **Transcript:** faster-whisper word timings (same tools as the `word-sync` skill).
2. **Cut:**
   - shorten silences over 0.4 s to 0.15-0.25 s;
   - remove filler words ("um", "so basically");
   - if a line was said twice, keep the last take;
   - J-cuts and L-cuts: let sound lead or trail the picture so cuts feel smooth.
3. **Punch zoom:** every 3-6 s or on a stressed word, zoom from 1.0 to 1.12-1.2, centred near the face
   (upper third). Change the zoom level at cuts; on continuous footage use a fast 0.15 s tween.
4. **Captions:** 2-4 words at a time, the word being spoken in the accent colour. On Shorts keep clear of
   the bottom 400 px and right 120 px.
5. **Text behind the person:** make per-frame masks of the person (e.g. SAM 2), then stack three layers:
   the original video, big text, the masked person on top (alpha WebM or PNG sequence).
   It looks best when the head slightly overlaps the text.
6. **B-roll and motion:** pick cutaways from the effects playbook, timed to the transcript.
7. **Sound:** reduce room noise (`afftdn`), duck music under the voice (sidechain), finish at -14 LUFS / -1.5 dBTP.

### Render
Do the whole edit in a HyperFrames composition (`<video>` layer + GSAP tweens) or with ffmpeg filters.
Snapshot and check before the full render.
