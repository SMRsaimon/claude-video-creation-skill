"""Optional local test voice with Parler-TTS (CPU), so you can build before the real ElevenLabs voice exists.

Usage: .venv-tts/bin/python scripts/tts_test.py output/<slug> [--lang bn|en]
Writes voice/elevenlabs_full.mp3 (replace it with the real ElevenLabs file later, then re-run sync_voice.sh).
"""
import argparse
import json
import subprocess
from pathlib import Path

import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--lang", default="bn")
A = ap.parse_args()
V = Path(A.video).resolve()
RAW = V / "voice/raw"
RAW.mkdir(parents=True, exist_ok=True)
MODEL = "ai4bharat/indic-parler-tts" if A.lang != "en" else "parler-tts/parler-tts-mini-v1"
DESC = ("Arjun speaks in a confident, energetic and clear tone at a moderately fast pace with a moderate pitch. "
        "The recording is very clear with no background noise.") if A.lang != "en" else (
        "A male speaker delivers a clear, confident and friendly speech at a moderate pace. "
        "The recording is very clear with no background noise.")
lines = [ln for sc in json.loads((V / "script.json").read_text(encoding="utf-8")) for ln in sc["lines"]]
model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL)
tok = AutoTokenizer.from_pretrained(MODEL)
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
d = dtok(DESC, return_tensors="pt")
parts = []
for i, text in enumerate(lines):
    p = tok(text, return_tensors="pt")
    torch.manual_seed(11)
    audio = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                           prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    raw = RAW / f"{i:02d}.wav"
    sf.write(raw, audio.cpu().numpy().squeeze(), model.config.sampling_rate)
    clean = RAW / f"{i:02d}_clean.wav"
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_threshold=-45dB:stop_duration=0.25,"
          "loudnorm=I=-18:TP=-2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", "48000", "-ac", "1", str(clean)], check=True)
    parts.append(clean)
    print(f"line {i} done", flush=True)
gap = RAW / "gap.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.35", str(gap)], check=True)
lst = RAW / "list.txt"
lst.write_text("".join(f"file '{p}'\nfile '{gap}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c:a", "libmp3lame", "-q:a", "2", str(V / "voice/elevenlabs_full.mp3")], check=True)
print("test voice:", V / "voice/elevenlabs_full.mp3")
