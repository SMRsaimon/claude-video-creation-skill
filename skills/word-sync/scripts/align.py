"""Map whisper word times onto the exact words of script.json.

Whisper's spelling never matches the script exactly, so both sides are reduced to letters
and matched character by character (difflib). Every script word gets the time of the
whisper characters it matched; unmatched words are interpolated from their neighbours.
Line starts are snapped to the nearest silence end (ffmpeg silencedetect) when one is close.

Usage: python align.py <script.json> <words.json> [--voice voice.mp3] [-o aligned.json]
script.json: [{"scene": "hook", "lines": ["line one", "line two"]}, ...]
aligned.json: {"lines": [{"scene", "text", "t", "e", "words": [{"w", "s", "e"}]}], "voice_end"}
"""
import argparse
import difflib
import json
import re
import subprocess
import unicodedata

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("words")
ap.add_argument("--voice", help="voice file; enables snapping line starts to silences")
ap.add_argument("--silence-db", default="-38dB")
ap.add_argument("-o", "--out", default="aligned.json")
A = ap.parse_args()

scenes = json.load(open(A.script, encoding="utf-8"))
WORDS = json.load(open(A.words, encoding="utf-8"))
LINES = [(sc["scene"], line) for sc in scenes for line in sc["lines"]]


def norm(s):
    return "".join(c for c in s.lower() if unicodedata.category(c)[0] in "LMN")


wchars, wtime = [], []
for w in WORDS:
    for c in norm(w["w"]):
        wchars.append(c)
        wtime.append((w["s"], w["e"]))
schars, SW = [], []
for li, (_, line) in enumerate(LINES):
    for tok in line.split():
        n = norm(tok)
        if not n:
            continue
        a = len(schars)
        schars.extend(n)
        SW.append({"li": li, "w": tok, "a": a, "b": len(schars) - 1, "s": None, "e": None})

cmap = {}
for blk in difflib.SequenceMatcher(None, schars, wchars, autojunk=False).get_matching_blocks():
    for k in range(blk.size):
        cmap[blk.a + k] = blk.b + k
missing = []
for sw in SW:
    hits = [cmap[c] for c in range(sw["a"], sw["b"] + 1) if c in cmap]
    if hits:
        sw["s"], sw["e"] = wtime[hits[0]][0], wtime[hits[-1]][1]
for i, sw in enumerate(SW):
    if sw["s"] is None:
        missing.append((sw["li"], sw["w"]))
        prv = next((SW[j] for j in range(i - 1, -1, -1) if SW[j]["s"] is not None), None)
        nxt = next((SW[j] for j in range(i + 1, len(SW)) if SW[j]["s"] is not None), None)
        a = prv["e"] if prv else 0.0
        b = nxt["s"] if nxt else a + 0.4
        sw["s"], sw["e"] = a + 0.05, max(a + 0.1, b - 0.05)

silence_ends = []
if A.voice:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A.voice, "-af", f"silencedetect=n={A.silence_db}:d=0.3",
                        "-f", "null", "-"], capture_output=True, text=True)
    silence_ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]

out = []
for li, (scene, text) in enumerate(LINES):
    ws = [sw for sw in SW if sw["li"] == li]
    if not ws:
        raise SystemExit(f"line {li} has no words: {text!r}")
    t = ws[0]["s"]
    near = [e for e in silence_ends if abs(e - t) < 0.7] if li else []
    if near:
        t = min(near, key=lambda e: abs(e - t))
    out.append({"scene": scene, "text": text, "t": round(t, 3), "e": round(ws[-1]["e"], 3),
                "words": [{"w": sw["w"], "s": round(sw["s"], 3), "e": round(sw["e"], 3)} for sw in ws]})
for li in range(1, len(out)):
    if out[li]["t"] < out[li - 1]["t"]:
        raise SystemExit(f"line {li} starts before line {li - 1}: check the script matches the voice")

with open(A.out, "w", encoding="utf-8") as f:
    json.dump({"lines": out, "voice_end": out[-1]["e"]}, f, ensure_ascii=False, indent=1)
print(f"{len(out)} lines, {len(SW)} words, {len(missing)} interpolated -> {A.out}")
for li, w in missing[:20]:
    print(f"  not heard: line {li} {w!r} (check the voice or run transcribe_range.py)")
