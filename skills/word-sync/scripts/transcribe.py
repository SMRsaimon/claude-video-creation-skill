"""Transcribe a voice-over to word-level timings with faster-whisper.

Usage: python transcribe.py <voice.mp3> <words.json> [--lang bn] [--model large-v3-turbo] [--models-dir models/whisper]
Writes a list of {"w": word, "s": start, "e": end} in seconds.
"""
import argparse
import json
import subprocess

import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("voice")
ap.add_argument("out")
ap.add_argument("--lang", default="bn", help="language code, e.g. bn, en")
ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--models-dir", default="models/whisper")
ap.add_argument("--device", default="cpu")
ap.add_argument("--compute-type", default="int8")
A = ap.parse_args()

# Decode with ffmpeg and pass a numpy array: passing a path crashes with some PyAV versions.
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", A.voice, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel(A.model, device=A.device, compute_type=A.compute_type, download_root=A.models_dir)
segs, _ = m.transcribe(audio, language=A.lang, word_timestamps=True, vad_filter=True)
words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
with open(A.out, "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False, indent=0)
print(len(words), "words ->", A.out)
