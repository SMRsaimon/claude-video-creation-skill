"""Transcribe one time range of a voice-over, with absolute timestamps.

Use it to inspect or patch a stretch that align.py reports as missing.
Usage: python transcribe_range.py <voice.mp3> <out.json> <offset_s> <duration_s> [--lang bn]
"""
import argparse
import json
import subprocess

import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("voice")
ap.add_argument("out")
ap.add_argument("offset", type=float)
ap.add_argument("duration", type=float)
ap.add_argument("--lang", default="bn")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--models-dir", default="models/whisper")
A = ap.parse_args()

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(A.offset), "-t", str(A.duration), "-i", A.voice,
                      "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
m = WhisperModel(A.model, device="cpu", compute_type="int8", download_root=A.models_dir)
segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language=A.lang, word_timestamps=True, beam_size=5,
                       condition_on_previous_text=False, vad_filter=True)
w = [{"w": x.word.strip(), "s": round(x.start + A.offset, 2), "e": round(x.end + A.offset, 2)} for s in segs for x in s.words]
with open(A.out, "w", encoding="utf-8") as f:
    json.dump(w, f, ensure_ascii=False, indent=0)
print(" ".join(f'{x["w"]}@{x["s"]}' for x in w))
