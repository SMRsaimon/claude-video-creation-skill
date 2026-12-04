"""Build template: word-synced HyperFrames composition + audio mix for one vertical video.

Copied to <studio>/output/<slug>/tools/build.py by new_video.sh; replace the SCENES section with your own scenes.
Inputs (in <studio>/output/<slug>/):
  voice/elevenlabs_full.mp3   the voice-over
  voice/aligned.json    from the word-sync skill (align.py)
Outputs:
  project/              index.html + local gsap/three/katex/fonts, ready for `npx hyperframes render`
  audio/mix.m4a         voice + ducked music + level-matched sound effects, -14 LUFS
  timing.json           scene start/end times and TOTAL (use TOTAL for the final mux)
Assets come from <studio>/assets (studio-setup install.sh) or the MOTION_ASSETS environment variable.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent
ASSETS = Path(os.environ.get("MOTION_ASSETS", OUT.parent.parent / "assets")).resolve()
PROJ = OUT / "project"
VOICE = OUT / "voice/elevenlabs_full.mp3"
W, H, FPS = 1080, 1920, 30
NAME = OUT.name
USE_THREE, USE_KATEX = True, True

# ---------- timing (from word-sync's aligned.json) ----------
AL = json.loads((OUT / "voice/aligned.json").read_text(encoding="utf-8"))
L = AL["lines"]
TOTAL = round(AL["voice_end"] + 1.2, 2)
scenes = []
for li, line in enumerate(L):
    if not scenes or scenes[-1]["scene"] != line["scene"]:
        scenes.append({"scene": line["scene"], "L": []})
    scenes[-1]["L"].append(li)
for i, sc in enumerate(scenes):
    first = L[sc["L"][0]]["t"]
    prev_end = L[scenes[i - 1]["L"][-1]]["e"] if i else 0
    sc["start"] = 0 if i == 0 else round(max((prev_end + first) / 2, first - 0.45), 3)
for i, sc in enumerate(scenes):
    sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else TOTAL
S = {sc["scene"]: sc for sc in scenes}


def T(li, sub=None, nth=0, frac=0.0):
    """Start time of the nth word in line li containing `sub`; without sub, a fraction through the line."""
    if sub:
        hits = [w for w in L[li]["words"] if sub.lower() in w["w"].lower()]
        if len(hits) > nth:
            return hits[nth]["s"]
        print(f"MISS line {li} {sub!r} nth={nth}: falling back to line start")
    return L[li]["t"] + frac * (L[li]["e"] - L[li]["t"])


# ---------- timeline helpers ----------
js, HTML, SFX = [], [], []


def at(x):
    return round(max(x, 0), 3)


def fin(sel, when, frm="opacity:0,y:24", to_="opacity:1,y:0", d=0.4, ease="power3.out"):
    js.append(f'tl.fromTo("{sel}",{{{frm}}},{{{to_},duration:{d},ease:"{ease}",immediateRender:false}},{at(when)});')


def to(sel, when, props, d=0.3, ease="power2.out"):
    js.append(f'tl.to("{sel}",{{{props},duration:{d},ease:"{ease}"}},{at(when)});')


def show(sel, when, d=0.3):
    fin(sel, when, "opacity:0", "opacity:1", d, "power1.out")


def fout(sel, when, d=0.25):
    js.append(f'tl.to("{sel}",{{opacity:0,duration:{d}}},{at(when)});')


def sfx(name, when, peak=-22, hp=0):
    """Queue a sound: name of assets/sfx/<name>.wav, time, target peak dBFS, optional high-pass Hz."""
    SFX.append((name, at(max(when, 0.05)), peak, hp))


def pop(sel, when, sound=True):
    fin(sel, when, "opacity:0,scale:.6", "opacity:1,scale:1", 0.4, "back.out(2)")
    if sound:
        sfx("pop", when + 0.02, -24, 500)


def slap(sel, when, rot=-3):
    fin(sel, when, f"opacity:0,scale:1.7,rotation:{rot - 10}", f"opacity:1,scale:1,rotation:{rot}", 0.26, "power4.in")
    sfx("drop", when + 0.24, -21, 250)


def pane(name, inner):
    """A full-screen scene layer shown for the scene's span, with a whoosh into it."""
    sc = S[name]
    HTML.append(f'<div class="pane" id="p_{name}">{inner}</div>')
    show(f"#p_{name}", sc["start"], 0.01)
    if sc is not scenes[-1]:
        fout(f"#p_{name}", sc["end"] - 0.25)
    if sc is not scenes[0]:
        sfx("whoosh", sc["start"] - 0.05, -25)


RED, GRN, YEL, ACC = "#ef4444", "#22c55e", "#facc15", "#3b82f6"

# ---------- SCENES (replace with your own; one hero effect per scene) ----------
js.append('tl.to("#thumb",{opacity:0,scale:1.03,duration:.4,ease:"power2.in"},0.3);')

# hook: Headline Stack + Snap Zoom on the key word
pane("hook", '''
  <div class="hl" id="h1" style="top:480px">Motion videos</div>
  <div class="hl" id="h2" style="top:640px">without</div>
  <div class="hl" id="h3" style="top:800px"><b>After Effects</b>?</div>''')
fin("#h1", T(0, "motion") - 0.1, 'opacity:0,y:80,clipPath:"inset(0 0 100% 0)"', 'opacity:1,y:0,clipPath:"inset(0 0 0% 0)"')
fin("#h2", T(0, "without") - 0.1, 'opacity:0,y:80,clipPath:"inset(0 0 100% 0)"', 'opacity:1,y:0,clipPath:"inset(0 0 0% 0)"')
ts = T(0, "after")
fin("#h3", ts - 0.15, 'opacity:0,y:80,clipPath:"inset(0 0 100% 0)"', 'opacity:1,y:0,clipPath:"inset(0 0 0% 0)"', 0.3)
js.append(f'tl.fromTo("#p_hook",{{scale:1}},{{scale:1.3,duration:.14,ease:"power4.out",transformOrigin:"540px 860px",immediateRender:false}},{at(ts - 0.1)});')
to("#p_hook", ts + 0.6, "scale:1", 0.35, "power2.inOut")
sfx("drop", ts - 0.08, -18)

# steps: Checklist Pop, one tick per spoken step
li = S["steps"]["L"][0]
ROWS = [("Write", "Script"), ("Generate", "Voice"), ("Sync", "Every word")]
pane("steps", '<div class="lst">' + "".join(
    f'<div class="row" id="r{k}"><i class="tk" id="tk{k}">✓</i><span>{t}</span></div>' for k, (_, t) in enumerate(ROWS)) + '</div>')
for k, (word, _) in enumerate(ROWS):
    t = T(li, word)
    fin(f"#r{k}", t - 0.05, "opacity:0,x:-90", "opacity:1,x:0", 0.35, "back.out(1.6)")
    fin(f"#tk{k}", t + 0.13, "opacity:0,scale:0,rotation:-40", "opacity:1,scale:1,rotation:0", 0.35, "back.out(3)")
    sfx("tick", t + 0.15, -24, 1500)

# three: Three.js surface driven by the proxy object P, plus a KaTeX formula
t3 = T(S["three"]["L"][0], "3D")
pane("three", '<canvas id="c3" width="1080" height="1920"></canvas><div class="kx" id="kx"></div>')
js.append(f'tl.to(P,{{grow:1,duration:1.1,ease:"back.out(1.4)"}},{at(t3 - 0.1)});')
js.append(f'tl.to(P,{{az:2.4,duration:{at(S["three"]["end"] - t3)},ease:"power1.inOut"}},{at(t3)});')
fin("#kx", T(S["three"]["L"][0], "beat") - 0.1, "opacity:0,y:40", "opacity:1,y:0", 0.4)
sfx("whoosh", t3 - 0.2, -24)

# cta: stamp
lc = S["cta"]["L"][0]
pane("cta", '<div class="hl" id="c1" style="top:560px">Free skills</div><div class="stamp" id="stamp">GitHub ✓</div>')
pop("#c1", T(lc, "free") - 0.1)
slap("#stamp", T(lc, "github") - 0.2)
sfx("chime", L[-1]["e"] + 0.1, -24)
fin("#fadeout", TOTAL - 0.5, "opacity:0", "opacity:1", 0.45, "power1.in")

THUMB = ('<div id="thumb"><div class="t1">Pro motion<br/><b>no After Effects</b></div>'
         '<div class="tc">AI + code</div></div>')

# ---------- CSS ----------
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#05060d}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'Anek Bangla','Montserrat',sans-serif;color:#fff;
  background:radial-gradient(120% 70% at 50% 0%,#1a1446 0%,#0a0b22 55%,#04050d 100%)}
.pane{position:absolute;inset:0;opacity:0}
.hl{position:absolute;left:0;right:0;text-align:center;font-size:104px;font-weight:800;line-height:1.1;white-space:nowrap;opacity:0}
.hl b{color:%YEL%}
.lst{position:absolute;left:110px;right:110px;top:520px}
.row{display:flex;align-items:center;gap:36px;height:200px;margin-bottom:40px;padding:0 40px;border-radius:32px;background:rgba(15,23,42,.92);border:3px solid #1e293b;opacity:0}
.row span{font-size:76px;font-weight:800}
.tk{width:110px;height:110px;border-radius:26px;background:%GRN%;display:grid;place-items:center;font-style:normal;font-size:80px;font-weight:900;opacity:0}
#c3{position:absolute;inset:0;width:1080px;height:1920px}
.kx{position:absolute;left:0;right:0;top:250px;text-align:center;font-size:84px;opacity:0}
.stamp{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:860px;font-size:120px;font-weight:800;background:%GRN%;padding:26px 60px;border-radius:40px;opacity:0}
#thumb{position:absolute;inset:0;z-index:30;background:radial-gradient(110% 70% at 50% 18%,#3b2a9a 0%,#120f3a 55%,#04050d 100%)}
#thumb .t1{position:absolute;left:0;right:0;top:520px;text-align:center;font-size:140px;font-weight:800;line-height:1.1}
#thumb .t1 b{color:%YEL%}
#thumb .tc{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:1200px;font-size:60px;font-weight:800;background:#fff;color:#111;border-radius:999px;padding:14px 44px}
#fadeout{position:absolute;inset:0;background:#000;opacity:0;z-index:40}
"""
for k, v in {"%RED%": RED, "%GRN%": GRN, "%YEL%": YEL, "%ACC%": ACC}.items():
    CSS = CSS.replace(k, v)

# Three.js scene: built once, redrawn from P on every timeline update (frame-exact under seek).
SCENE_JS = r"""
import * as THREE from "./three.module.js";
const r = new THREE.WebGLRenderer({canvas: document.getElementById("c3"), antialias: true, preserveDrawingBuffer: true});
r.setSize(1080, 1920, false); r.setPixelRatio(1);
const sc = new THREE.Scene(); sc.background = new THREE.Color(0x070814);
const cam = new THREE.PerspectiveCamera(42, 1080 / 1920, 0.1, 100);
const hgt = (x, z) => 2.8 * Math.exp(-(x * x + z * z) / 7);
const g = new THREE.PlaneGeometry(13, 13, 120, 120); g.rotateX(-Math.PI / 2);
const pos = g.attributes.position;
for (let i = 0; i < pos.count; i++) pos.setY(i, hgt(pos.getX(i), pos.getZ(i)));
g.computeVertexNormals();
const hill = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color: 0x7c3aed, roughness: .5}));
sc.add(hill);
sc.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({color: 0xc7d2fe, wireframe: true, transparent: true, opacity: .08})));
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const N = 400, base = [];
for (let i = 0; i < N; i++) base.push((rnd() - .5) * 22, .5 + rnd() * 6, (rnd() - .5) * 22);
const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute(base.slice(), 3));
sc.add(new THREE.Points(pg, new THREE.PointsMaterial({color: 0x93c5fd, size: .06, transparent: true, opacity: .7})));
sc.add(new THREE.AmbientLight(0xffffff, .5));
const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(6, 10, 4); sc.add(key);
function draw() {
  const t = tl.time();
  hill.scale.y = Math.max(P.grow, 0.001);
  const a = pg.attributes.position;
  for (let i = 0; i < N; i++) a.setY(i, base[i * 3 + 1] + 0.25 * Math.sin(t * 0.8 + i));
  a.needsUpdate = true;
  cam.position.set(P.dist * Math.cos(P.el) * Math.cos(P.az), 1 + P.dist * Math.sin(P.el), P.dist * Math.cos(P.el) * Math.sin(P.az));
  cam.lookAt(0, 1, 0); r.render(sc, cam);
}
tl.eventCallback("onUpdate", draw); draw();
"""

# ---------- project files ----------
PROJ.mkdir(parents=True, exist_ok=True)
(PROJ / "img").mkdir(exist_ok=True)
shutil.copy2(ASSETS / "vendor/gsap.min.js", PROJ / "gsap.min.js")
if USE_THREE:
    for f in ("three.module.js", "three.core.js"):
        shutil.copy2(ASSETS / "vendor" / f, PROJ / f)
if USE_KATEX:
    shutil.rmtree(PROJ / "katex", ignore_errors=True)
    shutil.copytree(ASSETS / "vendor/katex", PROJ / "katex")
shutil.rmtree(PROJ / "fonts", ignore_errors=True)
shutil.copytree(ASSETS / "fonts", PROJ / "fonts")
(PROJ / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "img"}}))
(PROJ / "meta.json").write_text(json.dumps({"id": NAME, "name": NAME}))

head_extra = ('<link rel="stylesheet" href="katex/katex.min.css" /><script src="katex/katex.min.js"></script>' if USE_KATEX else "")
katex_js = (r'katex.render("z = e^{-(x^2+y^2)/7}", document.getElementById("kx"));' if USE_KATEX else "")
html_doc = f"""<!doctype html>
<html data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<link rel="stylesheet" href="fonts/fonts.css" /><script src="gsap.min.js"></script>{head_extra}<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
 {"".join(HTML)}
 {THUMB}
 <div id="fadeout"></div>
</div>
<script>
{katex_js}
var P = {{grow:0,az:0.7,el:0.42,dist:21}};
var tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script>
{'<script type="module">' + SCENE_JS + '</script>' if USE_THREE else ''}
</body></html>"""
(PROJ / "index.html").write_text(html_doc, encoding="utf-8")

# ---------- audio mix ----------
AUD = OUT / "audio"
AUD.mkdir(exist_ok=True)
SFX_DIR = ASSETS / "sfx"
MUSIC = next((m for m in (OUT / "audio/music.wav", ASSETS / "music/music.wav") if m.exists()), None)


def peak_db(f):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(f), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(r.stderr.split("max_volume:")[1].split("dB")[0])


ev = sorted((e for e in SFX if (SFX_DIR / f"{e[0]}.wav").exists()), key=lambda e: e[1])
for name in sorted({e[0] for e in SFX} - {e[0] for e in ev}):
    print(f"no sound file {SFX_DIR / name}.wav: skipped")
peaks = {n: peak_db(SFX_DIR / f"{n}.wav") for n in sorted({e[0] for e in ev})}
inputs = ["-i", str(VOICE)]
keys = (["[vk]"] if MUSIC else []) + (["[vk2]"] if ev else [])
parts = ["[0:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:%s[v0]" % TOTAL,
         f"[v0]asplit={1 + len(keys)}[v]{''.join(keys)}"]
mix = ["[v]"]
if MUSIC:
    inputs += ["-i", str(MUSIC)]
    parts += [f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-14dB,apad,atrim=0:{TOTAL},"
              f"afade=t=in:d=0.8,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]",
              "[m0][vk]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300:makeup=1[mus]"]
    mix.append("[mus]")
base = len(inputs) // 2
if ev:
    lab = ""
    for j, (n, t, p, hp) in enumerate(ev):
        inputs += ["-i", str(SFX_DIR / f"{n}.wav")]
        hpf = f"highpass=f={hp}," if hp else ""
        parts.append(f"[{base + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,{hpf}"
                     f"volume={p - peaks[n]:.1f}dB,adelay={int(t * 1000)}:all=1[e{j}]")
        lab += f"[e{j}]"
    parts.append(f"{lab}amix=inputs={len(ev)}:duration=longest:normalize=0,apad,atrim=0:{TOTAL}[fx0]")
    parts.append("[fx0][vk2]sidechaincompress=threshold=0.05:ratio=3:attack=5:release=150:makeup=1[fx]")
    mix.append("[fx]")
parts.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,atrim=0:{TOTAL},"
             f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
(AUD / "graph.txt").write_text(";".join(parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex_script", str(AUD / "graph.txt"),
                "-map", "[a]", "-c:a", "aac", "-b:a", "192k", str(AUD / "mix.m4a")], check=True)

json.dump({"total": TOTAL, "scenes": [{"scene": sc["scene"], "start": sc["start"], "end": sc["end"]} for sc in scenes]},
          open(OUT / "timing.json", "w"), indent=1)
print("TOTAL", TOTAL, "sfx", len(ev), "music", MUSIC.name if MUSIC else "none")
for sc in scenes:
    print(f"  {sc['scene']:<10} {sc['start']:7.2f} -> {sc['end']:7.2f}")
