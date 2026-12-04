"""Fix stretched words in words.json by re-transcribing just those stretches.

Whisper sometimes gives one word a 2-3 s span (it swallowed the next words or a pause).
Any word longer than --max-len is re-transcribed on its own slice of audio, up to 3 rounds.

Usage: python repair.py <voice.mp3> <words.json> [--lang bn] [--max-len 1.4] [--numbers numbers.json]
--numbers: optional JSON map {"5": "five"} so digits whisper writes match the spelled-out script.
The file is rewritten in place.
"""
import argparse
import json
import re
import subprocess

import numpy as np
from faster_whisper import WhisperModel

BN_NUMBERS = {"0": "শূন্য", "1": "এক", "2": "দুই", "3": "তিন", "4": "চার", "5": "পাঁচ", "6": "ছয়", "7": "সাত",
              "8": "আট", "9": "নয়", "10": "দশ", "20": "বিশ", "25": "পঁচিশ", "50": "পঞ্চাশ", "100": "একশো"}

ap = argparse.ArgumentParser()
ap.add_argument("voice")
ap.add_argument("words")
ap.add_argument("--lang", default="bn")
ap.add_argument("--max-len", type=float, default=1.4)
ap.add_argument("--numbers", help="JSON file mapping digits to spoken words")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--models-dir", default="models/whisper")
A = ap.parse_args()

NUM = json.load(open(A.numbers, encoding="utf-8")) if A.numbers else (BN_NUMBERS if A.lang == "bn" else {})
SR = 16000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", A.voice, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel(A.model, device="cpu", compute_type="int8", download_root=A.models_dir)


def fix(x):
    mm = re.fullmatch(r"([0-9]+)([^0-9]*)", x["w"])
    if mm and mm.group(1) in NUM:
        x["w"] = NUM[mm.group(1)] + mm.group(2)
    return x


def load():
    return json.load(open(A.words, encoding="utf-8"))


for rnd in range(3):
    w = load()
    bad = [(i, x) for i, x in enumerate(w) if x["e"] - x["s"] > A.max_len]
    if not bad:
        break
    out = []
    for i, x in bad:
        a = x["s"]
        b = w[i + 1]["s"] if i + 1 < len(w) else x["e"]
        seg = audio[int(max(a - 0.05, 0) * SR):int(b * SR)]
        segs, _ = m.transcribe(seg, language=A.lang, word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False, vad_filter=False)
        got = [fix({"w": y.word.strip(), "s": round(a - 0.05 + y.start, 2), "e": round(a - 0.05 + y.end, 2)})
               for s in segs for y in s.words]
        got = [g for g in got if a - 0.1 <= g["s"] < b]
        print(f"round {rnd}: {a:.2f}-{b:.2f}s -> {' '.join(g['w'] for g in got)[:120]}")
        out.append((x, got))
    drop = {id(x) for x, _ in out}
    w2 = [y for y in w if id(y) not in drop] + [g for _, gs in out for g in gs]
    w2 = sorted((fix(y) for y in w2), key=lambda y: y["s"])
    with open(A.words, "w", encoding="utf-8") as f:
        json.dump(w2, f, ensure_ascii=False, indent=0)
left = [(x["w"], x["s"], x["e"]) for x in load() if x["e"] - x["s"] > A.max_len]
print("still stretched:", left or "none")
