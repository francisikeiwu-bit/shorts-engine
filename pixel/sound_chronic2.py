"""Soundtrack for the short cut of the chronic-use video: eight bars picked from the first night, then the chronic track."""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile

BAR = 240 / 128
CUTS = [(0, 2), (4, 1), (16.5, 2), (31, 2), (37, 1)]  # as in chronic2.mjs
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, str(Path(__file__).with_name("sound_chronic.py")), f"{tmp}/a.wav"], check=True)
    sr, x = wavfile.read(f"{tmp}/a.wav")
x = x.astype(float)
main = int(39 * BAR * sr)
F = int(0.012 * sr)  # each piece melts into the next just before the beat
out = np.zeros((int(8 * BAR * sr) + len(x) - main, 2))
at = 0
for i, (a, b) in enumerate([(a * BAR * sr, (a + n) * BAR * sr) for a, n in CUTS] + [(main, len(x))]):
    a, b = int(a), int(b)
    pre = F if i else 0
    piece = x[a - pre:b].copy()
    if pre:
        piece[:pre] *= np.linspace(0, 1, pre)[:, None]
    if b < len(x):
        piece[-F:] *= np.linspace(1, 0, F)[:, None]
    out[at - pre:at - pre + len(piece)] += piece[:len(out) - at + pre]
    at += b - a
wavfile.write(sys.argv[1], sr, np.clip(out, -32767, 32767).astype(np.int16))
