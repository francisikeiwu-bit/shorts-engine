"""What tunes.mjs draws: python pixel/tunes_data.py sound.wav out.json   (every tune's notes in seconds, and 20 bands of the sound for each frame)"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import flow
import synth

wav, dest = sys.argv[1:3]
pieces = []
flow.play = lambda a, bars, notes, chords, L, unit=4: pieces.append([[a * 1.875 + s * 0.46875 / unit, m, d * 0.46875 / unit] for s, m, d in notes])
synth.master = lambda *a, **k: None
sys.argv = ["", ""]
exec(compile((HERE / "sound_tunes.py").read_text(), "tunes", "exec"), {"__name__": "tunes"})
sr, x = wavfile.read(wav)
x = x.mean(1) / 32768
ed = np.geomspace(45, 9000, 21)
f = np.fft.rfftfreq(4096, 1 / sr)
rows = []
for k in range(int(len(x) / sr * 30)):
    y = x[max(0, k * sr // 30 - 1024):][:4096]
    F = np.abs(np.fft.rfft(np.pad(y, (0, 4096 - len(y))) * np.hanning(4096)))
    rows.append([float(F[(f >= a) & (f < max(b, a + 12))].max() * (a / 300) ** 0.35) for a, b in zip(ed, ed[1:])])
R = np.sqrt(np.array(rows) / np.percentile(rows, 99.5)).clip(0, 1).round(2).tolist()
json.dump(dict(notes=sorted(sum(pieces, [])), bands=R, dur=len(x) / sr), open(dest, "w"))
