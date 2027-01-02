"""Is every scene change seamless? python pixel/joints.py track.(wav|mp4) 1.5,3.5,5,...   (the bars where scenes start)
For each join, from half a beat before to half a beat after:
  dip   how far the sound under the drums (120 Hz to 6 kHz, 60 ms steps) falls below the quieter of the two scenes, in dB; 0 is none
  hole  how long it stays more than 8 dB under them, in ms
  step  change of level from the two beats before to the two beats after
  carry how much of what sounds just before the line still sounds just after it (same pitches), 0 to 1"""
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

import joins

SR, B, C = joins.SR, joins.B, joins.CARD


def look(f, cuts):
    x = sosfiltfilt(butter(4, [120, 6000], "band", fs=SR, output="sos"), joins.load(f))
    w = int(0.06 * SR)
    e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-6)
    out = []
    for c in cuts:
        t = C + c * 4 * B
        s = lambda a, z: slice(int((t + a * B) * SR), int((t + z * B) * SR))
        before, after = np.median(e[s(-2.5, -0.5)]), np.median(e[s(0.5, 2.5)])
        near = e[s(-0.5, 0.5)]
        ref = min(np.percentile(e[s(-2.5, -0.5)], 20), np.percentile(e[s(0.5, 2.5)], 20))
        sp = lambda a, z: np.abs(np.fft.rfft(x[s(a, z)] * np.hanning(s(a, z).stop - s(a, z).start), 32768))[200:4200]
        p, q = sp(-0.5, -0.02), sp(0.02, 0.5)
        out.append((c, round(float(max(0, ref - near.min())), 1), int(1000 * (near < min(before, after) - 8).sum() / SR), round(float(after - before), 1), round(float(p @ q / np.linalg.norm(p) / np.linalg.norm(q)), 2)))
    return out


if __name__ == "__main__":
    r = look(sys.argv[1], [float(v) for v in sys.argv[2].split(",")])
    for c, d, h, l, k in r:
        print(f"bar {c:5}: dip {d:4} dB  hole {h:3} ms  step {l:+5} dB  carry {k:.2f}")
    a = np.array([v[1:] for v in r], float)
    print(f"all: dip {a[:, 0].mean():.1f} (worst {a[:, 0].max()}), hole {a[:, 1].mean():.0f} ms (worst {a[:, 1].max():.0f}), step {np.abs(a[:, 2]).mean():.1f} dB (worst {np.abs(a[:, 2]).max()}), carry {a[:, 3].mean():.2f} (least {a[:, 3].min()})")
