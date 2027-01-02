"""Does a soundtrack follow its story? python pixel/songkit/story.py NAME track.(wav|mp4) [NAME track ...]   (NAME: the short whose CUES give the scenes)
Three numbers, each set against the soundtracks Francis praised (alcohol, weed, stomach, Mountain King):
  change   how far each scene's sound is from the scene before it: colour of sound, drum pattern and density together
  climax   the loudest, busiest two bars against the usual bar, and the scene they fall in
  repeats  share of bars that return almost unchanged in a scene that is not next door and is not the return at the end"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import stft

HERE = Path(__file__).parent
SR, CARD, BAR = 24000, 28 / 30, 1.875
# what the praised tracks reach (2 Jan 2027; alcohol, weed, stomach, Mountain King): change 0.57 to 0.84, climax 1.5 to 1.8 (and 6 dB in three of them), repeats 0.25 to 0.60.
# The two fitted tracks Francis rejected: climax 1.4 and 1.5 (3 dB), repeats 0.80 and 0.91. "change" did not tell them apart, so it is only reported.
MARKS = dict(climax=1.5, climax_db=5.5, repeats=0.6)


def cues(name):
    js = f"process.argv.splice(1,9,'x');const m=await import('{HERE.parent / (name + '.mjs')}');console.log(JSON.stringify([m.CUES,m.DUR]))"
    c, d = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout.splitlines()[-1])
    c = {k: v for k, v in c.items() if isinstance(v, (int, float))}
    return sorted(c.items(), key=lambda v: v[1]), d


def look(name, f):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    cu, dur = cues(name)
    bars = int(round(dur / BAR * 2)) // 2
    fr, t, Z = stft(x, SR, nperseg=2048, noverlap=2048 - 240)
    A = np.abs(Z) ** 2
    ed = np.geomspace(40, 9000, 25)
    S = np.stack([A[(fr >= a) & (fr < max(b, a + 12))].sum(0) for a, b in zip(ed, ed[1:])])  # 24 bands, 10 ms
    L = np.log10(S + 1e-7 * S.max())
    flux = np.maximum(0, np.diff(L, axis=1, prepend=L[:, :1]))
    n16 = BAR / 16

    def grid(M, at, n):
        i = np.searchsorted(t, CARD + at + np.arange(n + 1) * n16)
        return np.stack([M[:, a:max(b, a + 1)].mean(1) if a < M.shape[1] else M[:, -1] for a, b in zip(i, i[1:])], 1)
    # scenes: shots under a bar join the one before
    sc = [cu[0]]
    for c in cu[1:]:
        if c[1] - sc[-1][1] >= 1:
            sc.append(c)
    ends = [c[1] for c in sc[1:]] + [dur / BAR]
    G, E = grid(L, 0, bars * 16), grid(flux, 0, bars * 16)
    lev = np.array([10 * np.log10((x[int((CARD + b * BAR) * SR):int((CARD + (b + 1) * BAR) * SR)] ** 2).mean() + 1e-9) for b in range(bars)])
    busy = E.reshape(24, bars, 16).sum((0, 2))
    lift = 10 ** (lev / 20) * busy ** 0.7
    feats = []
    for (k, a), z in zip(sc, ends):
        g, e = G[:, int(a * 16):int(z * 16)], E[:, int(a * 16):int(z * 16)]
        m = g.mean(1)
        p = np.stack([e[lo:hi].sum(0) for lo, hi in ((0, 7), (7, 16), (16, 24))])
        p = np.stack([p[:, i::8].mean(1) for i in range(8)], 1)
        feats.append((m - m.mean(), p / (np.linalg.norm(p) + 1e-9), e.sum(0).mean(), g.mean()))
    gaps = []
    for (c0, p0, d0, l0), (c1, p1, d1, l1) in zip(feats, feats[1:]):
        gaps.append(np.sqrt(np.mean((c0 - c1) ** 2)) + 0.6 * np.linalg.norm(p0 - p1) + 0.5 * abs(np.log(d1 / d0)))
    # repeats: bars that come back nearly unchanged two scenes or more later
    of = np.array([max(i for i, c in enumerate(sc) if c[1] <= b + 0.5) for b in range(bars)])
    V = np.concatenate([(G.reshape(24, bars, 16) - G.mean()).transpose(1, 0, 2).reshape(bars, -1), 1.5 * E.reshape(24, bars, 16).transpose(1, 0, 2).reshape(bars, -1)], 1)
    V = V - V.mean(0)
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    C = V @ V.T
    last = of.max()
    twin = [b for b in range(bars) if of[b] < last and any(C[b, q] > 0.6 for q in range(bars) if abs(of[q] - of[b]) > 1 and of[q] < last)]
    two = np.convolve(lift, [0.5, 0.5], "valid")
    p = int(two.argmax())
    r = dict(change=round(float(np.mean(gaps)), 2), least=round(float(np.min(gaps)), 2), climax=round(float(two[p] / np.median(lift)), 2), climax_db=round(float(lev[p:p + 2].mean() - np.median(lev)), 1), at=sc[of[p + 1]][0], at_part=round((p + 1) / bars, 2), repeats=round(len(twin) / bars, 2))
    r["follows_the_story"] = r["climax"] >= MARKS["climax"] and r["climax_db"] >= MARKS["climax_db"] and r["repeats"] <= MARKS["repeats"]
    r["scenes"] = {c[0]: round(float(g), 2) for c, g in zip(sc[1:], gaps)}
    r["bars_db"] = [int(round(v - np.median(lev))) for v in lev]
    return r


if __name__ == "__main__":
    a = sys.argv[1:]
    for n, f in zip(a[::2], a[1::2]):
        print(n, Path(f).name, json.dumps(look(n, f)))
