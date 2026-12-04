# Motion effects playbook: which effect, when, how

Effects are chosen while writing the script, not while building. Every recipe below is written for the
build template (`fin(...)`, `to(...)`, `js.append(...)`), with times taken from spoken words (`T(line, "word")`).
Sizes assume vertical 1080x1920; times are in seconds.

## 1. Rules (every video)

1. **Effect plan table** in the script file: line/time → hero effect → why (which word it peaks on). No table, no build.
2. **One hero effect per scene.** Never two big effects at once; everything else is a plain fade or slide.
3. **3-6 different effects per 60 s**, 6-10 in a 2-5 minute video. Never the same effect in two scenes in a row.
4. **Sync to the voice:** the effect's peak (zoom end, pop, tick) lands on the key word's start or up to 0.1 s before.
   Big transitions go in the gaps between lines, never mid-sentence.
5. **Once-only effects:** Dolly Zoom, Frame Break and Zoom Through Cut at most once per video
   (Zoom Through Cut twice in long videos). Repeated, they lose their punch.
6. **Real things first:** for an app or website, use real screenshots of it with Digital Zoom or Phone Mockup
   rather than a drawn imitation. Charts and numbers must match their source.
7. **Readable on a phone:** in vertical video keep important things between y 150 and 1500 (the bottom 400 px
   belongs to the Shorts UI) and keep ~120 px clear on the right for the buttons. Text at least 40 px (44 px landscape).
8. **Frame 0 is the thumbnail:** a designed `#thumb` layer (Magazine Cover or Headline Stack style) that
   dissolves ~0.3 s after the voice starts.
9. **Snapshot before rendering:** check one frame from the middle of every hero effect (overlap, clipped text,
   things visible at the wrong time).

## 2. Quick picker

| Scene job | First choice | Alternative |
|---|---|---|
| Hook, first 2-3 s | Snap Zoom, Headline Stack | Frame Break, Magazine Cover |
| Thumbnail / intro card | Magazine Cover | Headline Stack, Studio Reveal |
| App / website tutorial | Phone Mockup + Digital Zoom | Liquid Glass panel |
| Steps, rules, feature list | Checklist Pop | Headline Stack |
| Numbers, percentages, growth/decline | Growth Curve | Snap Zoom on the number |
| Product / brand launch | Studio Reveal | Orbit Effect, Liquid Glass |
| Many features around one thing | Orbit Effect | Checklist Pop |
| Conversation, prompt, review, comment | Chat Takeover | B-roll Overlay |
| Presenter / person / character | Green Screen | Frame Escape |
| Shock, "wrong", big announcement | Frame Break | Dolly Zoom |
| Sudden realisation ("that's the real problem!") | Dolly Zoom | Snap Zoom |
| Scene change | Zoom Portal | Zoom Through Cut |
| Context, example, proof | B-roll Overlay | Phone Mockup |
| Kids' story, handmade feel | Paper Cutout | Chat Takeover (character dialogue) |
| Premium / modern UI feel | Liquid Glass | Studio Reveal |
| 3D concept (surface, field, orbit, molecule) | Three.js scene (see hyperframes-rules.md) | Growth Curve |
| Formula | KaTeX + Digital Zoom | Headline Stack |

### Typical sets by video type

- **Tutorial short (60 s):** Snap Zoom (hook) → Phone Mockup / Digital Zoom (steps) → Checklist Pop (summary) → Zoom Portal (scene change) → Headline Stack (CTA).
- **News short:** Headline Stack (hook) → Growth Curve (numbers) → B-roll Overlay (source/proof) → Checklist Pop (what to do) → Magazine Cover (thumbnail).
- **Comedy:** Green Screen / Frame Escape (character) → Snap Zoom on every punchline → Chat Takeover (angry messages) → Frame Break (final shout).
- **Product / app ad:** Studio Reveal → Orbit Effect (features) → Phone Mockup → Growth Curve (results) → Liquid Glass CTA.
- **Long lesson:** Headline Stack → Digital Zoom (formula/diagram) → Growth Curve (graph) → Checklist Pop (recap) → Zoom Portal (chapter change).
- **Kids' cartoon:** Paper Cutout or soft-3D characters → Zoom Portal → Snap Zoom (funny moment) → Checklist Pop (lesson).

## 3. The 19 effects

Each: **What** / **When** / **Avoid** / **Recipe** / **Sound**.

### 1. Orbit Effect
- **What:** icons or badges travel an elliptical path around a centre object (logo, phone, person); smaller and dimmer behind, bigger in front.
- **When:** many features of one product, an ecosystem, "everything in one place".
- **Avoid:** more than 6 items, or when order matters (use Checklist Pop).
- **Recipe:** for angle θ: `x = cx + rx·cos θ`, `y = cy + ry·sin θ` (ry ≈ 0.35·rx), `scale = 0.75 + 0.25·sin θ`, higher `z-index` in front. Generate ~10-24 keyframes per item in Python with a phase offset per item, `ease:"none"`. The centre object floats gently (a finite yoyo on `y`).
- **Sound:** no whoosh loop; a small pop as each item enters.

### 2. Chat Takeover
- **What:** chat bubbles arrive one by one with typing dots; finally a bubble scales up and takes over the screen into the next scene.
- **When:** AI prompts, customer messages, reviews, comments, two characters arguing.
- **Avoid:** paragraphs. One line per bubble, two at most.
- **Recipe:** bubble `fin(y:40, scale:.9 → 1, back.out(2))`, earlier bubbles pushed up with `y:"-=" + h`. Typing: three dots `stagger:.15` yoyo, text after 0.6 s. Takeover: last bubble `scale:6, duration:.5, power3.in` into the next scene's colour.
- **Sound:** a message pop per bubble (highpass 800 Hz).

### 3. Frame Escape
- **What:** the picture sits inside a card, but the person's head or hand breaks out of the frame (pop-out 3D).
- **When:** presenter or character intro, a product that "comes out".
- **Avoid:** without a clean cut-out (transparent PNG).
- **Recipe:** two layers: (a) the full photo inside an `overflow:hidden` card, (b) the cut-out of the same photo **above** the frame, `clip-path` showing only what is above the frame's top edge. At the peak: cut-out `y:-40, scale:1.06`, frame `rotation:-3`.
- **Sound:** pop + soft whoosh.

### 4. Snap Zoom
- **What:** a sudden zoom-in (1.2-1.6x) in 0.12-0.2 s with a small overshoot, then hold or return.
- **When:** hook, punchline, key number, surprise word.
- **Avoid:** more than 3 in a row; it gets tiring.
- **Recipe:** `tl.fromTo("#cam",{scale:1},{scale:1.35,duration:.14,ease:"power4.out",transformOrigin:"<x>px <y>px",immediateRender:false}, t)`; optionally `.to(scale:1, duration:.35, power2.inOut)` 0.8 s later. Add a 4-8 px shake.
- **Sound:** boom or punch just before the word.

### 5. Checklist Pop
- **What:** list items arrive one at a time and a tick springs in beside each.
- **When:** steps, rules, features, "what to do now", recaps.
- **Avoid:** more than 5 items on one screen.
- **Recipe:** item `fin(x:-60 → 0, .35)`, tick `fromTo(scale:0, rotation:-90 → 1, 0, back.out(3))` 0.1 s after the item, each on its own spoken word. After the last tick the whole list does one `scale:1.03` yoyo.
- **Sound:** tick/ding per tick (highpass 1500 Hz, about -24 dB).

### 6. Headline Stack
- **What:** big bold lines stack one above another (kinetic typography), alternating colours, key word highlighted.
- **When:** hook, thumbnail, news headline, CTA.
- **Avoid:** more than 4 lines or ~18 characters per line (choose short words).
- **Recipe:** each line `fromTo(y:80, opacity:0, clipPath:"inset(0 0 100% 0)" → y:0, opacity:1, clipPath:"inset(0 0 0% 0)", .4, power3.out)`, 0.2 s stagger; earlier lines move `y:"-=" + lineH`. Highlight bar behind the key word `scaleX:0 → 1, transformOrigin:"0 50%"`.
- **Sound:** a light whoosh/slide per line.

### 7. Zoom Portal
- **What:** the camera flies into something (phone screen, door, circle, window) and that becomes the next scene.
- **When:** scene or chapter change, "let's look inside", opening an app.
- **Avoid:** mid-sentence; only between lines.
- **Recipe:** `#cam` `scale:1 → 8, duration:.6, power3.in` with `transformOrigin` at the portal centre; at the same time the next scene scales `.15 → 1` inside the portal; then hide the old scene. Round portal: next scene `clipPath:"circle(8% at x y)" → "circle(150% at x y)"`.
- **Sound:** rising whoosh, soft hit at the end.

### 8. Growth Curve
- **What:** a line/area chart draws left to right, a big counter at the last point, an arrow up or down.
- **When:** percentages, sales, users, pass rates, before/after.
- **Avoid:** made-up or estimated numbers. Every point needs a source (listed in the script file).
- **Recipe:** SVG `path` with `pathLength="100" stroke-dasharray="100"`, tween `attr:{"stroke-dashoffset":0}` from 100 over 1-1.5 s; area revealed with `clipPath inset`; last point pops; the number is an `innerText` tween with `snap` (a tick per step, a ding at the end). Decline stories: red and a down arrow. Axis labels show real values.
- **Sound:** counter ticks that slow down as it settles, then a chime.

### 9. Studio Reveal
- **What:** a dark stage, a spotlight, a light streak sweeps across to reveal a product/logo/person, with a reflection below.
- **When:** product launch, new feature, brand intro, a new character.
- **Avoid:** information-heavy scenes; this is a mood effect.
- **Recipe:** black background; `radial-gradient` spotlight `opacity:0 → 1, scale:.6 → 1`; the object `filter:brightness(0) → brightness(1)` over 0.8 s (only once, filter animation is heavy); a diagonal white gradient bar sweeps `x:-W → W`; below, a `scaleY(-1)` copy at opacity .25 with a mask gradient.
- **Sound:** a deep boom, then a chime (avoid "shimmer" sounds, they read as cheap).

### 10. B-roll Overlay
- **What:** a small floating card over the main scene holding a screenshot, clip, headline or source (picture-in-picture), with a lower-third label.
- **When:** proof (headline, review), an example, context while a presenter talks.
- **Avoid:** misleading use of other people's logos or branding; name the source of news clippings.
- **Recipe:** card `fromTo(x:120, rotation:6, opacity:0 → 0, 2, 1, back.out(1.6))`, soft shadow, leaves after 2-3 s; clips are `<video>` elements with `data-start`. Push the main scene back with `scale:.96, opacity:.6` rather than blur (cheaper).
- **Sound:** slide in/out.

### 11. Paper Cutout
- **What:** paper texture, scissor-cut shapes, thick drop shadow, stop-motion jitter (12 fps steps).
- **When:** kids' stories, handmade/crafty mood, school topics.
- **Avoid:** corporate or premium brands.
- **Recipe:** SVG shapes with a thick white border (the cut edge) + `drop-shadow(6px 8px 0 rgba(0,0,0,.25))`; a noise texture background; `ease:"steps(n)"` and ±1° random `rotation` every 2-3 frames, generated in Python with a fixed seed.
- **Sound:** short paper rustles, pops.

### 12. Dolly Zoom
- **What:** the subject stays the same size while the background grows or shrinks (vertigo): sudden realisation.
- **When:** the moment of realisation or shock. At most once per video.
- **Avoid:** information scenes; only emotional peaks.
- **Recipe:** front layer fixed at `scale:1` (or barely growing); background `scale:1 → 1.6`. For depth, use two background layers at different speeds (far 1.8x, near 1.3x) instead of animated blur. 1.2-1.8 s, `power1.inOut`.
- **Sound:** riser/tension, then silence.

### 13. Magazine Cover
- **What:** a magazine-cover layout: big masthead at the top, a person cut-out in front of the masthead, cover lines at the side, small details like a barcode or issue number.
- **When:** thumbnail/first frame, character intro, "top 5" intros.
- **Avoid:** copying a real magazine's name or logo.
- **Recipe:** masthead `z-index` **below** the cut-out so the head sits in front of the letters; cover lines arrive one by one with `fin(x:-40)`; at the end the cover moves off like paper (`rotation:-2, scale:.9`).
- **Sound:** camera shutter or page flip (a click if neither exists).

### 14. Liquid Glass
- **What:** frosted transparent glass panels (`backdrop-filter: blur`), a light line on the edge, soft round corners, coloured blobs moving behind.
- **When:** modern app/tech products, settings cards, CTA buttons, pricing/feature cards.
- **Avoid:** a plain background (the glass disappears); more than 3 panels at once (slow render).
- **Recipe:** panel `background:rgba(255,255,255,.12); backdrop-filter:blur(24px) saturate(160%); border:1.5px solid rgba(255,255,255,.35)`; a diagonal white highlight sweeps on `x`; blobs behind rotate slowly. Panels enter with `y:40, opacity:0 → 0, 1`; never animate the blur.
- **Sound:** a soft select/chime.

### 15. Zoom Through Cut
- **What:** a very fast zoom into a point (with motion blur), a cut inside a white/colour flash, and the next scene zooms out into place (whip zoom).
- **When:** a strong scene change, "now the real thing", before → after.
- **Avoid:** repeatedly in calm or educational scenes.
- **Recipe:** old scene `scale:1 → 3.5, duration:.25, power4.in` + 3 ghost copies (opacity .3/.2/.1, slightly delayed) as motion blur; a flash `opacity:0 → 1 → 0` over 0.12 s on the cut frame; new scene `scale:2.2 → 1, duration:.35, power3.out`.
- **Sound:** a pitched-up whoosh, a small hit on the cut.

### 16. Green Screen
- **What:** a person/presenter separated from the background (cut-out PNG or keyed video) and placed over any scene.
- **When:** a presenter talking, reactions, comedy characters, a face beside a tutorial.
- **Avoid:** bad cut-out edges (green fringe in hair).
- **Recipe:** stills as transparent PNG; video keyed with ffmpeg `chromakey=0x00FF00:0.12:0.08,despill` into an alpha WebM, used as `<video>`. While the character talks, a `scaleY:1.035` yoyo per word fakes speech (keep tweens ≥0.16 s apart), with a soft shadow below. Check bottom corners against the Shorts buttons.
- **Sound:** none needed.

### 17. Frame Break
- **What:** the screen or a card cracks like glass and shards fly, or the border breaks and something bursts out.
- **When:** the biggest surprise, "wrong!", the final comedy shout, breaking a rule. Once per video.
- **Avoid:** confusing it with Frame Escape (Escape: the frame stays whole and something comes out; Break: the frame itself shatters).
- **Recipe:** an SVG crack polyline from the centre (`opacity:0 → 1, scale:.6 → 1, .12, power4.out`) + a 40-50 px shake; shards: 6-10 `clip-path polygon` copies of the screen, each thrown with its own `x, y, rotation`, `power2.in`; then silence.
- **Sound:** glass/boom (or drop + rimshot), then 1 s of silence.

### 18. Digital Zoom
- **What:** the camera smoothly zooms and pans across a screenshot or screen recording, following a cursor (screen-recorder style).
- **When:** an app or website's button or setting, part of a formula, small text the viewer must read.
- **Avoid:** changing zoom too often; hold each zoom at least 1.5 s.
- **Recipe:** a `world` div inside a card holds the screenshot at native size. `cam(cx, cy, z, t, d)` tweens the world to `x = CW/2 − cx·z, y = CH/2 − cy·z, scale:z` with `transformOrigin:"0 0"`, `power2.inOut`, 0.6-0.9 s. The cursor lives in card coordinates; a click is a ring + `scale:.82` yoyo. Highlight boxes live in screenshot coordinates (inside the world) so they move with it.
- **Sound:** a click on clicks, a light tick on scrolls.

### 19. Phone Mockup
- **What:** content inside a phone frame, slightly tilted in 3D or floating, with scrolling and taps inside.
- **When:** mobile app tutorials, a site's mobile view, showing social posts.
- **Avoid:** desktop-size screenshots in a phone (unreadable); use Digital Zoom.
- **Recipe:** frame `border-radius:76px; padding:18px; background:#111` + shadow; an `overflow:hidden` screen inside; scroll = `y` tween of a tall screenshot; tap = a round ring; 3D tilt: `perspective:1600px` on an outer wrapper and `rotationY:-14, rotationX:6` on the phone via GSAP; it enters rising from `y:1700`.
- **Sound:** a click on taps.

## 4. Effect plan template (goes in the script file)

```markdown
## Effect plan

Pace level: 3 · Palette: bg #0a0b22 / panels white / accent #facc15

| Line | Time (approx.) | Hero effect | Peak word | Sound |
|---|---|---|---|---|
| 00_0 | 0-3 s | Snap Zoom | "fail?" | boom |
| 01_0-01_2 | 4-20 s | Growth Curve | "fifty-two" | ticks → chime |
| 02_0 | 20-24 s | Zoom Portal (into the calendar) | between lines | whoosh |
| 02_1-02_3 | 24-40 s | Checklist Pop | "ten o'clock", "half an hour" | tick |
| 03_0 | 40-50 s | B-roll Overlay (source card) | "lawsuit" | slide |
| 04_0 | 50-55 s | Headline Stack (CTA) | "subscribe" | click |

Distinct effects: 5 · Once-only effects (Dolly / Frame Break / Zoom Through): none
```
