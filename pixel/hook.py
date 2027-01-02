"""Can the tune be heard? python pixel/hook.py track.wav sound_file.py [from_bar to_bar]   (BPM=... as for the track)
For every note of the tune in those bars: is it the strongest note in its own range at that moment, in the finished audio? Aim for 70% or more in the opening."""
import re
import sys

import numpy as np

import joins

x, src = joins.load(sys.argv[1]), open(sys.argv[2]).read()
TUNE = eval(re.search(r"^TUNE = (\[.*?\])\n", src, re.S | re.M).group(1))
a, b = (float(v) for v in (sys.argv[3:5] or (0, 1.5)))
SR, Q = joins.SR, joins.B / 4
hit, miss = 0, []
lo, hi = min(m for _, m, _ in TUNE) - 2, max(m for _, m, _ in TUNE) + 2
for p, m, d in TUNE:
    if not a * 16 <= p < b * 16: continue
    i = int((joins.CARD + p * Q + 0.02) * SR)
    s = x[i:i + int(max(0.13, d * Q) * SR)]
    F, f = np.abs(np.fft.rfft(s * np.hanning(len(s)), 65536)), np.fft.rfftfreq(65536, 1 / SR)
    v = {n: max(F[int(np.searchsorted(f, joins.np.exp2((n + o - 69) / 12) * 440)) - 5:][:11].max() for o in (0,)) for n in range(lo, hi + 1)}
    best = max(v, key=v.get)
    if abs(best - m) <= 1 and v[best] * 0.9 <= v[m] or best == m: hit += 1
    else: miss.append((p, m, best))
print(f"{sys.argv[1]}: {hit} of {hit + len(miss)} tune notes lead; covered (sixteenth, note, by): {miss}")
