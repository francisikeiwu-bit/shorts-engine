"""Voices the bedtime script and lays out the hour: night.py model_dir wav_dir. Free, runs here.

Reads night.txt, writes one wav per line (kept between runs while the words stay the same) and night.json with every shot's start, length and lines."""
import hashlib
import json
import os
import re
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = {"woman": ((("bf_emma", 0.7), ("bf_isabella", 0.3)), 0.72), "man": ((("bm_george", 0.55), ("bm_fable", 0.45)), 0.72)}
CHAPTER = {"settle": -1, "womb": 0, "breath": 1, "step": 2, "words": 3, "read": 4, "teennight": 5, "love": 6, "leave": 7, "chair": 8, "baby34": 9, "late47": 10, "walk52": 11, "words68": 12, "eighty": 13, "sea80": 14}
LEAD, GAP, TAIL, REST, BREATH = 5.0, 4.2, 6.5, 6.0, 1.2  # silence before the first line, between lines, after the last, and extra at the start of a chapter, between sentences


def main(model, out, who="woman"):
    from kokoro_onnx import Kokoro
    k, (mix, speed) = Kokoro(f"{model}/kokoro-v1.0.onnx", f"{model}/voices-v1.0.bin"), VOICES[who]
    style = sum(k.get_voice_style(v) * w for v, w in mix)
    os.makedirs(out, exist_ok=True)
    shots, t, ch = [], 0.0, -1
    for block in re.split(r"^== ", open(f"{HERE}/night.txt").read(), flags=re.M)[1:]:
        name, *lines = [x.strip() for x in block.strip().split("\n")]
        fresh = name in CHAPTER
        ch = CHAPTER.get(name, ch)
        u, rows = LEAD + (REST if fresh else 0), []
        for text in lines:
            f = f"{out}/{hashlib.md5((who + str(speed) + str(BREATH) + text).encode()).hexdigest()[:12]}.wav"
            if not os.path.exists(f):
                parts, bits = [""], re.split(r"(?<=[.?!]) ", text)
                for i, b in enumerate(bits):  # a breath after each sentence; very short ones stay with the next
                    parts[-1] = (parts[-1] + " " + b).strip()
                    if len(parts[-1].split()) >= 4 and len(" ".join(bits[i + 1:]).split()) >= 4:
                        parts.append("")
                wave = []
                for p in filter(None, parts):
                    x, sr = k.create(p, voice=style, speed=speed, lang="en-gb")
                    wave += [np.asarray(x), np.zeros(int(BREATH * sr))]
                sf.write(f, np.concatenate(wave[:-1]), sr)
            n = sf.info(f).duration
            rows.append({"at": round(u, 2), "len": round(n, 2), "text": text, "wav": os.path.basename(f)})
            u += n + GAP
        dur = round((u - GAP + TAIL) * 24) / 24
        shots.append({"id": name, "ch": ch, "start": round(t, 4), "dur": round(dur, 4), "lines": rows})
        t += dur
        print(name, round(t, 1), flush=True)
    json.dump({"voice": who, "dur": round(t, 4), "shots": shots}, open(f"{HERE}/night.json", "w"), indent=0)


if __name__ == "__main__":
    main(*sys.argv[1:])
