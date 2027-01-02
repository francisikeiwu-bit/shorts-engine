"""Look for the places where a soundtrack jumps: python pixel/joins.py file.(wav|mp4) [...]
Nobody here can listen, so every bar is compared with the one before it: loudness, the pattern of hits, the notes, hits off the beat grid, and holes in the sound.
Flags (worst first): LEVEL more than 5 dB from one bar to the next; HOLE more than 0.6 s at 14 dB under the track; GRID hits that leave the sixteenths; GROOVE a drum pattern that shares little with the last bar; KEY notes that share little with the last bar. One flag at a planned moment is fine, two or more in the same bar is a jump."""
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt, stft

B = 60 / float(os.environ.get("BPM", 128))
SR, CARD = 24000, round(2 * B * 30) / 30
BAR = 4 * B


def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def look(f):
    x = load(f)
    bars = int((len(x) / SR - CARD) / BAR + 0.02)
    env = lambda y, w: np.sqrt(np.convolve(y ** 2, np.ones(int(w * SR)) / int(w * SR), "same") + 1e-12)
    f_, t_, Z = stft(x, SR, nperseg=1024, noverlap=1024 - 120)  # 5 ms steps
    M = np.log1p(200 * np.abs(Z))
    flux = np.maximum(0, np.diff(M, axis=1)).sum(0)
    flux = np.maximum(0, flux - np.convolve(flux, np.ones(41) / 41, "same"))
    f2, t2, Z2 = stft(x, SR, nperseg=8192, noverlap=8192 - 2400)
    P, ok = np.abs(Z2) ** 0.7, (f2 > 60) & (f2 < 2200)
    pc = np.round(12 * np.log2(f2[ok] / 440) + 69).astype(int) % 12
    loud = env(x, 0.3)
    ref = 20 * np.log10(np.sqrt((x ** 2).mean()))
    rows = []
    for b in range(bars):
        a = CARD + b * BAR
        z = a + BAR
        s = x[int(a * SR):int(z * SR)]
        db = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        i0 = np.searchsorted(t_, a)
        pat, on, tot = np.zeros(16), 0.0, 1e-9
        for i in range(i0, min(len(flux), np.searchsorted(t_, z))):
            g = (t_[i] - a) / (B / 4)
            pat[int(round(g)) % 16] += flux[i]
            tot += flux[i]
            on += flux[i] * (abs(g - round(g)) < 0.27)
        ch = np.zeros(12)
        np.add.at(ch, pc, P[ok][:, np.searchsorted(t2, a):np.searchsorted(t2, z)].sum(1))
        rows.append((b, db, pat / (np.linalg.norm(pat) + 1e-9), on / tot, ch / (np.linalg.norm(ch) + 1e-9), tot))
    rows.append((0,) + rows[0][1:])  # and round again
    dbs = 20 * np.log10(loud + 1e-9)
    print(f"\n{f}: {bars} bars, {ref:.1f} dB")
    out, score = [], 0
    for p, q in zip(rows, rows[1:]):
        fl = []
        if abs(q[1] - p[1]) > 5: fl.append(f"LEVEL {q[1] - p[1]:+.0f}dB")
        r = np.corrcoef(p[2], q[2])[0, 1]
        if r < 0.35: fl.append(f"GROOVE {r:.2f}")
        if p[4] @ q[4] < 0.8: fl.append(f"KEY {p[4] @ q[4]:.2f}")
        if q[3] < 0.62: fl.append(f"GRID {q[3]:.2f}")
        a, z = int((CARD + q[0] * BAR) * SR), int((CARD + (q[0] + 1) * BAR) * SR)
        h = (dbs[a:z] < ref - 14).sum() / SR
        if h > 0.6: fl.append(f"HOLE {h:.1f}s")
        if fl: out.append(f"{q[0]}: " + " ".join(fl)); score += len(fl)
    F = np.abs(np.fft.rfft(x)) ** 2
    hz = np.fft.rfftfreq(len(x), 1 / SR)
    share = [F[(hz >= a) & (hz < z)].sum() / F.sum() * 100 for a, z in ((20, 120), (120, 600), (600, 12000))]
    print("  bars, dB against the track: " + " ".join(f"{r[1] - ref:+.0f}" for r in rows[:-1]) + f"\n  energy: {share[0]:.0f}% sub and kick, {share[1]:.0f}% warm, {share[2]:.0f}% above 600 Hz")
    fl_ = np.array([r[5] for r in rows[:-1]]); fl_ = fl_ / np.median(fl_)
    print("  busyness, 10 is typical:            " + " ".join(f"{10 * v:.0f}" for v in fl_))
    lift = np.array([10 ** ((r[1] - ref) / 20) for r in rows[:-1]]) * fl_ ** 0.7
    sm = np.convolve(lift, np.ones(2) / 2, "valid")
    p = int(np.argmax(sm))
    print(f"  peak at bars {p}-{p + 2}, {sm[p] / np.median(lift):.2f} times the usual energy")
    g = [np.corrcoef(p[2], q[2])[0, 1] for p, q in zip(rows, rows[1:])]
    print(f"  {score} flags; groove likeness {np.median(g):.2f}, on grid {np.median([r[3] for r in rows]):.2f}\n  " + "\n  ".join(out))
    return score


if __name__ == "__main__":
    for f in sys.argv[1:]:
        look(f)
