"""Voices the few narrated lines of an episode with Kokoro (free, runs here): narrate.py lines.json model_dir out_dir.

Writes one wav per line and voice.json with every start and length, which the picture uses for its subtitles.
Model files: github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0."""
import json
import os
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

src, model, out = sys.argv[1:4]
spec = json.load(open(src))
k = Kokoro(f"{model}/kokoro-v1.0.onnx", f"{model}/voices-v1.0.bin")
os.makedirs(out, exist_ok=True)
done = []
for i, line in enumerate(spec["lines"]):
    x, sr = k.create(line.get("say", line["text"]), voice=spec["voice"], speed=spec["speed"], lang=spec["lang"])
    sf.write(f"{out}/{i:02d}.wav", x, sr)
    done.append({"at": line["at"], "len": round(len(x) / sr, 2), "text": line["text"]})
    print(done[-1])
json.dump(done, open(os.path.splitext(src)[0] + ".voice.json", "w"), indent=1)
