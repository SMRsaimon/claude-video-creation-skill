"""Break a reference video into what makes its style: cuts, pacing, frames, audio.

Usage: python3 analyze_ref.py <video> [out_dir] [--threshold 0.3]
Writes to out_dir (default: <video_dir>/ref-<name>/): report.md, cuts.json, contact.jpg,
cut frames (cuts/NN_<t>.jpg), audio.wav. Read report.md and the images, then describe the style.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("out", nargs="?")
ap.add_argument("--threshold", type=float, default=0.3)
A = ap.parse_args()
src = Path(A.video).resolve()
out = Path(A.out) if A.out else src.parent / f"ref-{src.stem}"
(out / "cuts").mkdir(parents=True, exist_ok=True)

info = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(src)]).stdout)
dur = float(info["format"]["duration"])
v = next(s for s in info["streams"] if s["codec_type"] == "video")
w, h = int(v["width"]), int(v["height"])
num, den = v["r_frame_rate"].split("/")
fps = float(num) / float(den)
has_audio = any(s["codec_type"] == "audio" for s in info["streams"])

r = run(["ffmpeg", "-hide_banner", "-i", str(src), "-vf", f"select='gt(scene,{A.threshold})',showinfo", "-an", "-f", "null", "-"])
cuts = []
for t in (round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)):
    if not cuts or t - cuts[-1] > 0.25:
        cuts.append(t)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "fps=10,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = [raw[i:i + 2304] for i in range(0, len(raw) - 2303, 2304)]
diff = [sum(abs(a - b) for a, b in zip(fr[i], fr[i - 1])) / 2304 for i in range(1, len(fr))]
mu = sum(diff) / max(len(diff), 1)
sd = (sum((d - mu) ** 2 for d in diff) / max(len(diff), 1)) ** 0.5
beats = []
for i in range(1, len(diff) - 1):
    if diff[i] > mu + 1.5 * sd and diff[i] >= diff[i - 1] and diff[i] >= diff[i + 1] and (not beats or (i + 1) / 10 - beats[-1] > 0.3):
        beats.append(round((i + 1) / 10, 1))
bounds = [0.0] + cuts + [dur]
shots = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > 0.04]
avg = sum(shots) / len(shots)
json.dump({"duration": dur, "cuts": cuts, "shots": shots, "visual_beats": beats}, open(out / "cuts.json", "w"), indent=1)

cols = 4
step = max(dur / 16, 0.5)
run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"fps=1/{step:.2f},scale=360:-1,tile={cols}x4:padding=6", "-frames:v", "1", str(out / "contact.jpg")])
for i, t in enumerate(cuts[:40]):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t + 0.05:.2f}", "-i", str(src), "-frames:v", "1", "-vf", "scale=480:-1", str(out / "cuts" / f"{i:02d}_{t:.2f}.jpg")])

audio_lines = ["(no audio track)"]
if has_audio:
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "2", "-ar", "48000", str(out / "audio.wav")])
    lo = run(["ffmpeg", "-hide_banner", "-i", str(out / "audio.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", lo)
    tp = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", lo)
    sil = run(["ffmpeg", "-hide_banner", "-i", str(out / "audio.wav"), "-af", "silencedetect=n=-35dB:d=0.3", "-f", "null", "-"]).stderr
    gaps = re.findall(r"silence_duration: ([0-9.]+)", sil)
    audio_lines = [f"- Integrated loudness: {I[-1] if I else '?'} LUFS, true peak: {tp[-1] if tp else '?'} dBFS",
                   f"- Pauses ≥0.3 s in the full mix: {len(gaps)} (total {sum(map(float, gaps)):.1f} s); music under the voice hides pauses",
                   "- Stems: if `demucs` is installed, run `demucs --two-stems=vocals audio.wav` to hear music and voice apart"]

per_min = len(cuts) / dur * 60
pace = ("1 (very fast reel)" if avg < 1.0 else "2 (fast)" if avg < 2.0 else "3 (medium)" if avg < 3.5
        else "4 (calm)" if avg < 6.0 else "5 (slow, corporate/lesson)")
report = f"""# Reference analysis: {src.name}

- Size {w}×{h} ({'vertical' if h > w else 'horizontal' if w > h else 'square'}), {fps:.2f} fps, {dur:.1f} s
- Hard cuts (scene > {A.threshold}): {len(cuts)}, {per_min:.1f} per minute
- Average shot {avg:.2f} s, shortest {min(shots):.2f} s, longest {max(shots):.2f} s
- Visual change beats (big on-screen changes incl. fades, pops, zooms): {len(beats)}, one every {dur / max(len(beats), 1):.1f} s
- Pace level from hard cuts (references/editing-guide.md, pace levels): {pace}; motion videos with fades: use the beat interval instead
- Shot lengths: {', '.join(f'{s:.1f}' for s in shots[:60])}{' …' if len(shots) > 60 else ''}

## Audio
{chr(10).join(audio_lines)}

## Look next
- contact.jpg: the whole video at a glance (layout, colour, type)
- cuts/: first frame after each cut (transition style, what changes at a cut)
- Continuous one-shot styles show few cuts: judge their pacing from contact.jpg motion instead.
"""
(out / "report.md").write_text(report, encoding="utf-8")
print(report)
print("out:", out)
