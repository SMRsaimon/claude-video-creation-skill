"""Synthesise a calm, royalty-free background bed (pads + soft arpeggio + light pulse), seeded and loopable.

Usage: python make_music.py out.wav [--seconds 120] [--bpm 96] [--seed 7] [--mood calm|bright|tense]
The mix later lowers it to about -14 dB and ducks it under the voice, so it only needs to be pleasant and steady.
"""
import argparse
import wave

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--seconds", type=float, default=120)
ap.add_argument("--bpm", type=float, default=96)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--mood", choices=["calm", "bright", "tense"], default="calm")
A = ap.parse_args()

SR = 48000
n = int(SR * A.seconds)
t = np.arange(n) / SR
rng = np.random.default_rng(A.seed)
beat = 60 / A.bpm
bar = 4 * beat
PROG = {"calm": [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 60], [55, 59, 62, 67]],
        "bright": [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]],
        "tense": [[57, 60, 64, 69], [57, 60, 63, 69], [53, 57, 60, 65], [52, 56, 59, 64]]}[A.mood]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


out = np.zeros((n, 2))
nbars = int(np.ceil(A.seconds / bar))
for b in range(nbars):
    chord = PROG[b % len(PROG)]
    a, z = int(b * bar * SR), min(int((b + 1) * bar * SR + 0.5 * SR), n)
    seg = t[a:z] - b * bar
    env = np.minimum(seg / 0.8, 1) * np.exp(-np.maximum(seg - bar, 0) / 0.3)
    for i, m in enumerate(chord):
        det = 1 + (i - 1.5) * 0.0015
        tone = sum(np.sin(2 * np.pi * hz(m) * k * det * seg) / k ** 1.6 for k in (1, 2, 3))
        pan = 0.3 + 0.4 * i / 3
        out[a:z, 0] += 0.05 * env * tone * (1 - pan)
        out[a:z, 1] += 0.05 * env * tone * pan
    for s in range(8):
        m = chord[rng.integers(0, 4)] + 12
        st = int((b * bar + s * beat / 2) * SR)
        ln = min(int(0.5 * SR), n - st)
        if ln <= 0:
            continue
        sg = np.arange(ln) / SR
        note = np.sin(2 * np.pi * hz(m) * sg) * np.exp(-sg * 7) * 0.04
        out[st:st + ln, 0] += note * (0.6 if s % 2 else 0.4)
        out[st:st + ln, 1] += note * (0.4 if s % 2 else 0.6)
    for s in range(4):
        st = int((b * bar + s * beat) * SR)
        ln = min(int(0.25 * SR), n - st)
        if ln <= 0:
            continue
        sg = np.arange(ln) / SR
        kick = np.sin(2 * np.pi * (45 + 60 * np.exp(-sg * 30)) * sg) * np.exp(-sg * 14) * 0.12
        out[st:st + ln] += kick[:, None]
fade = int(2 * SR)
out[:fade] *= np.linspace(0, 1, fade)[:, None]
out[-fade:] *= np.linspace(1, 0, fade)[:, None]
out *= 10 ** (-3 / 20) / max(np.abs(out).max(), 1e-9)
with wave.open(A.out, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((out * 32767).astype("<i2").tobytes())
print(f"music: {A.out} ({A.seconds:.0f} s, {A.mood}, {A.bpm:.0f} bpm)")
