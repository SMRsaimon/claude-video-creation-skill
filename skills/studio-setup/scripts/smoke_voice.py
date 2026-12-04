"""Smoke-test stand-in for a real voice: a tone per word plus matching words.json, so the pipeline runs without TTS.

Usage: python smoke_voice.py output/<slug>
"""
import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path

V = Path(sys.argv[1])
scenes = json.loads((V / "script.json").read_text(encoding="utf-8"))
words, t = [], 0.3
for sc in scenes:
    for line in sc["lines"]:
        for w in line.split():
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)})
            t += 0.36
        t += 0.6
(V / "voice").mkdir(exist_ok=True)
(V / "voice/words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
sr, dur = 48000, t + 0.4
wav = V / "voice/smoke.wav"
with wave.open(str(wav), "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(sr)
    k, frames = 0, bytearray()
    for i in range(int(dur * sr)):
        s = i / sr
        while k < len(words) - 1 and s > words[k]["e"]:
            k += 1
        on = words[k]["s"] <= s <= words[k]["e"]
        frames += struct.pack("<h", int(8000 * math.sin(2 * math.pi * 220 * s)) if on else 0)
    f.writeframes(bytes(frames))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), str(V / "voice/elevenlabs_full.mp3")], check=True)
wav.unlink()
print(f"smoke voice: {len(words)} words, {dur:.1f} s")
