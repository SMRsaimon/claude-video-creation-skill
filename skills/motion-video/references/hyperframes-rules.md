# HyperFrames composition rules

HyperFrames renders an HTML page frame by frame in headless Chrome: it seeks a paused GSAP timeline
to each frame time and screenshots it. Anything that is not driven by that timeline (CSS animations,
`setInterval`, `Math.random()` at render time, video playing on its own) will not be frame-exact.

## Page contract

```html
<div id="root" data-composition-id="main" data-start="0" data-duration="42.5"
     data-width="1080" data-height="1920" data-fps="30"> ... </div>
<script>
  var tl = gsap.timeline({paused: true});
  // every tween: tl.fromTo(..., atSeconds)
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
```

- One timeline, registered as `window.__timelines["main"]`, matching `data-composition-id="main"`.
- All files local: copy `gsap.min.js`, fonts, `three.module.js`, KaTeX into the project. No CDN; the render may run offline.
- `hyperframes.json` next to `index.html`: `{"paths": {"assets": "img"}}`.

## Lint rules that bite (and the fix)

| Problem | Fix |
|---|---|
| `gsap_non_transform_motion`: animating `left/top/width/height` | animate only `x, y, scale, rotation, opacity` (and `attr`/`innerText` for SVG and counters) |
| `gsap_css_transform_conflict`: CSS `transform` on an element GSAP moves | set the start pose with `tl.set("#el", {y: 1600}, 0)` instead of CSS |
| element visible on frame 0 | give it `opacity:0` in CSS and use `immediateRender:false` on late `fromTo` |
| `repeat:-1` | the render never ends; use a finite count `int(duration / period)` |
| `overlapping_gsap_tweens`: two tweens on the same property overlap | space them (per-word pulses at least 0.16 s apart) or tween a wrapper |
| random layouts change between frames | seeded PRNG, never `Math.random()` |

Seeded PRNG for JS (same output every frame and every render):
```js
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
```
In Python, `random.Random(7)` when generating keyframes.

## Performance

- Never animate `filter: blur()` or `backdrop-filter`; keep them static. Motion blur = 2-3 ghost copies at lower opacity.
- At most 3 glass panels on screen.
- Rotate SVG parts around a joint with `svgOrigin:"x y"`.
- Put labels that belong to a moving element **inside** it, so they move and scale together.
- Counters: tween `innerText` with `snap:{innerText:1}`; format with `toLocaleString`.

## Three.js inside HyperFrames: the proxy-object pattern

WebGL has no DOM properties for GSAP to tween, so tween a plain JS object and redraw the scene from it
on every timeline update. Because the seek calls `onUpdate`, every frame is reproducible.

```html
<canvas id="c3" width="1080" height="1920"></canvas>
<script>
  var P = {grow: 0, az: 0.7, el: 0.55, dist: 13};       // the proxy object
  var tl = gsap.timeline({paused: true});
  tl.to(P, {grow: 1, duration: 1.2, ease: "power2.out"}, 3.4);   // tween numbers, word-timed
  tl.to(P, {az: 2.2, duration: 4, ease: "power1.inOut"}, 4.0);
  window.__timelines = {main: tl}; tl.seek(0);
</script>
<script type="module">
  import * as THREE from "./three.module.js";
  const r = new THREE.WebGLRenderer({canvas: document.getElementById("c3"), antialias: true,
                                     preserveDrawingBuffer: true});   // needed for screenshots
  r.setSize(1080, 1920, false); r.setPixelRatio(1);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(42, 1080 / 1920, 0.1, 100);
  // ... build meshes once ...
  function draw() {
    const t = tl.time();                                   // time comes from the timeline, never a clock
    mesh.scale.y = Math.max(P.grow, 0.001);
    cam.position.set(P.dist * Math.cos(P.el) * Math.cos(P.az), P.dist * Math.sin(P.el),
                     P.dist * Math.cos(P.el) * Math.sin(P.az));
    cam.lookAt(0, 0, 0); r.render(scene, cam);
  }
  tl.eventCallback("onUpdate", draw); draw();
</script>
```

- Copy `three.module.js` **and** `three.core.js` (newer builds split them) from `node_modules/three/build/`.
- `preserveDrawingBuffer: true` or frames come out black.
- Scales of exactly 0 break normals and matrices; clamp to 0.001.
- Ambient particles: base positions from the seeded PRNG, motion from `t` (e.g. `sin(t*0.8 + i)`), never accumulated per frame.
- Fade the canvas in and out with GSAP on the `<canvas>` element like any other layer.

## KaTeX formulas

Copy `katex.min.js`, `katex.min.css` and the `fonts/` folder from `node_modules/katex/dist/` into `project/katex/`.

```html
<link rel="stylesheet" href="katex/katex.min.css"><script src="katex/katex.min.js"></script>
<div id="kx" class="formula"></div>
<script>katex.render("\\nabla h = \\frac{\\partial h}{\\partial x}\\hat i + \\frac{\\partial h}{\\partial y}\\hat j",
                     document.getElementById("kx"));</script>
```

Render formulas before the timeline is built, then animate the wrapper (`#kx`) like any element.
Highlight a term with a box positioned over it inside the same wrapper. When writing the LaTeX from a
Python f-string, double the backslashes and braces.

## Commands

After `. ~/video-creation/env.sh` the pinned `hyperframes` binary is on PATH (do not use a bare `npx hyperframes`
outside `video-project/`, it fetches the latest version):
```bash
cd output/<slug>/project
hyperframes lint .
hyperframes snapshot . -o ../snaps --at 1,5.2,12.8 --no-end --describe false
hyperframes render . -o ../render.mp4 -f 30 --crf 18 --quiet
```

`env.sh` sets `HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 DO_NOT_TRACK=1`.
Snapshot the middle of every hero effect and look at the images before the full render.
