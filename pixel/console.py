"""The old game-console voices of sound_mixking.py, for any soundtrack. They play into the buses of synth.py."""
import numpy as np

from synth import B, SR, fade, flt, hz, put, tt


def pulse(t0, m, d, g, duty=0.5, pan=0.0, vib=0.0, scoop=0.0, fall=3.0, top=9000):
    """Square wave of a given width, its loudness in sixteen steps like the old chips. Built from its overtones, so it never whistles."""
    t = tt(d)
    f = hz(m - scoop * np.exp(-t * 26)) * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.clip(t * 8 - 0.8, 0, 1))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(np.pi * n * duty) / n * np.cos(n * p) for n in range(1, max(2, min(36, int(top / hz(m))))))
    e = np.ceil(np.exp(-t * fall) * 15) / 15
    put("synth", t0, fade(x * e, 0.002, 0.012), g, pan)


def tri(t0, m, d, g):
    """The console's bass: a triangle drawn in sixteen steps."""
    t = tt(d)
    p = (hz(m) * t) % 1
    x = np.round((4 * np.abs(p - 0.5) - 1) * 7.5) / 7.5
    put("bass", t0, fade(flt(x, "low", 3800), 0.003, 0.012), g)


def chip(t0, ns, d, g, duty=0.25, pan=0.0):
    """A chord the way a console plays one: its notes one after another, far too fast to count."""
    n = max(1, int(round(d / (1 / 48))))
    t = tt(d)
    f = hz(np.array([ns[i % len(ns)] for i in range(n + 1)])[np.minimum((t * 48).astype(int), n)])
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(np.pi * k * duty) / k * np.cos(k * p) for k in range(1, 13))
    put("synth", t0, fade(x * np.ceil(np.exp(-t * 7) * 15) / 15, 0.002, 0.012), g, pan)
