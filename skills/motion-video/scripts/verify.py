"""Check a finished video with ffprobe/ffmpeg before publishing.

Usage: python verify.py video.mp4 [--duration 42.5] [--width 1080 --height 1920 --fps 30] [--lufs -14]
Exits 1 if any check fails.
"""
import argparse
import json
import re
import subprocess
import sys

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--duration", type=float)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--height", type=int, default=1920)
ap.add_argument("--fps", type=float, default=30)
ap.add_argument("--lufs", type=float, default=-14)
A = ap.parse_args()

p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", A.video],
                              capture_output=True, text=True, check=True).stdout)
st = p["streams"]
v = next((s for s in st if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), {})
a = next((s for s in st if s["codec_type"] == "audio"), {})
cover = any(s.get("disposition", {}).get("attached_pic") for s in st)
dur = float(p["format"]["duration"])
num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
fps = float(num) / float(den or 1) if float(den or 1) else 0
checks = []


def check(name, ok, detail):
    checks.append((name, bool(ok), detail))


check("H.264 video", v.get("codec_name") == "h264", f"{v.get('codec_name')} {v.get('profile')}")
check("size", (v.get("width"), v.get("height")) == (A.width, A.height), f"{v.get('width')}x{v.get('height')}")
check("yuv420p", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"))
check("fps", abs(fps - A.fps) < 0.05, f"{fps:.3f}")
check("AAC audio", a.get("codec_name") == "aac", f"{a.get('codec_name')} {a.get('channels')}ch {a.get('sample_rate')}Hz")
if A.duration is not None:
    check("duration", abs(dur - A.duration) <= 0.12, f"{dur:.3f}s (expected {A.duration:.3f}s)")
dec = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", A.video, "-f", "null", "-"], capture_output=True, text=True)
check("decodes cleanly", dec.returncode == 0 and not dec.stderr.strip(), dec.stderr.strip()[:200] or "no errors")
lo = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", A.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
i_ = re.findall(r"I:\s+(-?[0-9.]+) LUFS", lo)
tp = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", lo)
lufs = float(i_[-1]) if i_ else -99
check("loudness", abs(lufs - A.lufs) <= 1.5, f"{lufs} LUFS, true peak {tp[-1] if tp else '?'} dBFS")
check("cover thumbnail", True, "embedded" if cover else "none (optional)")

for name, ok, detail in checks:
    print(f"  [{'ok' if ok else 'FAIL'}] {name}: {detail}")
ok = all(c[1] for c in checks)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
