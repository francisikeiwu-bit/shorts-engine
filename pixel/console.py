"""The old game-console voices of sound_mixking.py, for any soundtrack. They play into the buses of synth.py."""
import numpy as np

import synth
from synth import B, SR, fade, flt, hz, put, strings, tt, vox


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


# ---- voices for the tune ----
def bell(t, m, d, g=1.0, pan=0.0):
    """A music box out of a console: a thin square with a glass ring above it."""
    pulse(t, m, min(d, 0.5), 0.17 * g, 0.25, pan, 0, 0, 5), pulse(t, m + 12, min(d, 0.4), 0.09 * g, 0.125, -pan, 0, 0, 7)
    x = tt(0.9)
    put("synth", t, fade(np.sin(2 * np.pi * hz(m + 12) * x) * np.exp(-x * 5) + 0.4 * np.sin(2 * np.pi * hz(m + 12) * 2.76 * x) * np.exp(-x * 11)), 0.07 * g, pan)


def numb(t, m, d, g=1.0):
    """K*tamine: low, round, late, and it slides into every note."""
    vox(t + 0.03, m - 24, d * 1.05, 0.26 * g, "o", "u", -0.1, 4), pulse(t + 0.03, m - 24, d, 0.15 * g, 0.5, 0.1, 0.012, 4, 1.2, 1500), pulse(t + 0.03, m - 12, d, 0.06 * g, 0.5, 0.2, 0.012, 4, 1.4, 1800)


def warm(t, m, d, g=1.0):
    """M*MA: wide, in thirds, everything glowing."""
    for dm, pan, k in ((0, -0.35, 1), (0.08, 0.35, 1), (-4, 0.5, 0.55), (-12, 0, 0.5)):
        pulse(t, m + dm, d * 0.98, 0.14 * g * k, 0.5, pan, 0.007, 0.6, 1.3, 5200)
    vox(t, m - 12, d, 0.12 * g, "a", "o", 0, 1)


def tick(t, m, d, g=1.0, n=None):
    """Caffeine: every note is hammered in sixteenths."""
    for i in range(n or max(1, round(d / (B / 4)))):
        pulse(t + i * B / 4, m + 12 * (i % 2), B * 0.16, (0.19 - 0.05 * (i % 2)) * g, 0.125, 0.45 * (-1) ** i, 0, 0, 8)


def full(t, m, d, g=1.0):
    pulse(t, m, d * 0.95, 0.18 * g, 0.5, -0.3, 0.005, 0.4, 2), pulse(t, m + 0.09, d * 0.95, 0.15 * g, 0.25, 0.3, 0.005, 0.4, 2), pulse(t, m + 12, d * 0.9, 0.07 * g, 0.125, 0, 0, 0, 3), strings(t, m, d, 0.03 * g, 4200)


# ---- joins ----
def swell(b, ns, g=1.0, before=0.5, after=0.6):
    """A chord both sides share, breathing in before the line and out after it."""
    d = (before + after) * 4 * B
    x = tt(d)
    k = x / d
    top = before / (before + after)
    e = np.where(k < top, np.sin(np.pi / 2 * k / top) ** 2, np.maximum(0, np.cos(np.pi / 2 * (k - top) / (1 - top))) ** 1.5)
    for n, m in enumerate(ns):
        p = 2 * np.pi * hz(m) * x
        v = sum(np.sin(q * p * (1 + 0.0015 * w) + w) / q for q in range(1, 9) for w in (-1, 1))
        put("synth", b * 4 * B - before * 4 * B, v * np.clip(e, 0, 1), 0.021 * g, 0.5 * (-1) ** n)


def run_in(b, ms, voice, g=0.6):
    """The next scene's own voice comes in early and walks up to its first note."""
    for q, m in enumerate(ms):
        voice(b * 4 * B - (len(ms) - q) * B / 4, m, B / 4, g * (0.55 + 0.45 * (q + 1) / len(ms)))


def brush(b, g=1.0):
    """A breath drawn in and let go: no hole above the drums."""
    for t0, d, e in ((b * 4 * B - B, B, lambda k: k ** 2), (b * 4 * B, 1.6 * B, lambda k: (1 - k) ** 2.5)):
        x = tt(d)
        put("fx", t0, flt(synth.rnd.standard_normal(len(x)), "band", [2500, 9000]) * e(x / d), 0.05 * g)
