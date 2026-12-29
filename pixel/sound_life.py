"""Soundtrack for the whole-life episode: 10 minutes, 13 ages of 24 bars, one original lullaby that grows up.

The tune is a music box at birth, a toy band in childhood, restless at 13, a club at 17, nearly gone in the dark of
31 and 47, and comes home on a piano in old age. Everything is synthesised here."""
import functools
import json
import os
import sys


import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve

import synth as S
from synth import B, SR, clap, fade, flt, hat, hz, kick, lubdub, reese, riser, snare, stab, sub, tt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
VOICE = sys.argv[2] if len(sys.argv) > 2 else None
DUR = 600
BAR = 4 * B
S.start(DUR, 7)
S.bus["voice"] = np.zeros((S.N, 2))
rnd = S.rnd

# (beat inside 8 bars, note, beats), and a chord per bar
TUNE = [(0, 66, 2), (2, 69, 2), (4, 71, 2), (6, 69, 1), (7, 66, 1), (8, 67, 2), (10, 71, 2), (12, 69, 4), (16, 66, 2), (18, 69, 2), (20, 74, 2), (22, 73, 1), (23, 71, 1), (24, 69, 1), (25, 67, 1), (26, 66, 1), (27, 64, 1), (28, 62, 4)]
MAJ = [(50, 57, 66), (47, 54, 62), (43, 55, 62), (45, 57, 64), (50, 57, 66), (47, 54, 62), (52, 55, 59), (50, 57, 62)]
MIN = [(50, 57, 65), (46, 53, 62), (43, 55, 58), (45, 57, 64), (50, 57, 65), (46, 53, 62), (52, 55, 58), (50, 57, 62)]
minor = lambda m: m - 1 if m % 12 in (6, 11, 1) else m  # F#, B, C# fall a semitone


# ---- instruments ----
def add(b, t, x, g, pan=0.0):
    S.put(b, t, x, g, pan)


@functools.lru_cache(None)
def n_box(m):
    t, f = tt(1.9), hz(m)
    return fade(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for a, r, k in ((1, 1, 2.6), (0.4, 3.0, 6), (0.22, 5.4, 12), (0.1, 9.1, 26))), 0.001, 0.2)


@functools.lru_cache(None)
def n_piano(m, d):
    t, f = tt(d + 0.9), hz(m)
    x = 0
    for h in range(1, 11):
        fh = f * h * np.sqrt(1 + 0.0004 * h * h)
        if fh > 9000:
            break
        x = x + (0.9 / h ** 1.35) * (np.sin(2 * np.pi * fh * t) + 0.6 * np.sin(2 * np.pi * fh * 1.0009 * t)) * np.exp(-t * (0.7 + 0.35 * h) * (f / 260) ** 0.4)
    x = x * np.minimum(1, np.exp(-(t - d) * 5))
    knock = flt(np.random.default_rng(m).standard_normal(len(t)), "band", [300, 1400]) * np.exp(-t * 90)
    return fade(x + 0.12 * knock, 0.003, 0.1)


@functools.lru_cache(None)
def n_pizz(m):
    t, f = tt(0.45), hz(m)
    return fade(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (7 + 5 * h)) / h for h in range(1, 8)), 0.001, 0.05)


@functools.lru_cache(None)
def n_mallet(m):
    t, f = tt(0.6), hz(m)
    return fade(np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 28), 0.001, 0.05)


@functools.lru_cache(None)
def n_hum(m, d, dark):
    """A closed-mouth hum: warm, breathy, a little late vibrato."""
    t = tt(d)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t * 2 - 0.4, 0, 1)
    p = np.cumsum(hz(m) * vib * (1 - 0.03 * np.exp(-t * 14))) / SR
    x = sum(np.sin(2 * np.pi * h * p) * a for h, a in ((1, 1), (2, 0.42), (3, 0.16), (4, 0.08), (5, 0.03)))
    air = flt(np.random.default_rng(m).standard_normal(len(t)), "band", [500, 1500]) * 0.03
    x = flt(x + air, "low", 420 if dark else 1500)
    return fade(x, min(0.09, d / 4), min(0.16, d / 3))


def strings(t0, d, notes, g, cut=1500, a=0.9):
    """Slow bowed chord: a soft swell with no edges."""
    t = tt(d + 0.8)
    env = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d + 0.8 - t) / 1.1))
    for k, m in enumerate(notes):
        x = sum(S.saw(hz(m), t + 0.37 * j + 0.11 * k, e) for j, e in enumerate((-0.004, 0.0, 0.005)))
        add("synth", t0, flt(x, "low", cut) * env, g, -0.7 + 1.4 * k / max(1, len(notes) - 1))


def deep(t0, m, d, g):
    t = tt(d)
    add("bass", t0, fade((np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 0.9), 0.01, 0.06), g)


def softkick(t0, g):
    t = tt(0.25)
    add("kick", t0, fade(np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 13)), g)


def shaker(t0, g):
    t = tt(0.07)
    add("fx", t0, flt(rnd.standard_normal(len(t)), "band", [4500, 11000]) * np.sin(np.pi * t / 0.07) ** 2, g, -0.3)


def tick(t0, g, f=2100):
    t = tt(0.05)
    add("fx", t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 130), g, 0.4)


def tune(t0, play, scale=1.0, up=0, fix=lambda m: m, part=(0, 32), only=lambda i: True):
    for i, (s, m, n) in enumerate(TUNE):
        if part[0] <= s < part[1] and only(i):
            play(t0 + (s - part[0]) * B * scale, fix(m) + up, n * B * scale)


box = lambda g, pan=0.1: lambda t, m, d: add("synth", t, n_box(m), g, pan)
piano = lambda g, pan=-0.1: lambda t, m, d: add("synth", t, n_piano(m, round(d, 3)), g, pan)
pizz = lambda g, pan=0.0: lambda t, m, d: add("synth", t, n_pizz(m), g, pan)
mallet = lambda g, pan=0.0: lambda t, m, d: add("synth", t, n_mallet(m), g, pan)
hum = lambda g, dark=False: lambda t, m, d: add("synth", t, n_hum(m, round(d * 0.97, 3), dark), g)


def lead(g, cut=3200):
    def f(t0, m, d):
        t = tt(d * 0.95)
        x = sum(S.saw(hz(m), t + 0.2 * j, e) for j, e in enumerate((-0.008, 0, 0.007))) + 0.6 * S.saw(hz(m - 12), t)
        add("synth", t0, fade(flt(x, "low", cut), 0.006, 0.05), g, 0.05)
    return f


def noise(t0, d, lo, hi, g, a=0.5, r=0.5, pan=0.0):
    t = tt(d)
    add("fx", t0, flt(rnd.standard_normal(len(t)), "band", [lo, hi]) * np.minimum(1, t / a) * np.minimum(1, (d - t) / r), g, pan)


at = lambda c, bar=0, beat=0.0: (c * 24 + bar) * BAR + beat * B  # age number, bar, beat
E8 = range(8)


# ---- 0: before birth, first breath, a song through the blur ----
for i in range(8):
    lubdub(0.3 + i * 2 * B, 0.8)
noise(0, 9.4, 60, 260, 0.9, 1.5, 1.2)
tune(at(0, 1), hum(0.5, True), 1, -12, part=(0, 16))
noise(9.0, 1.3, 300, 3200, 0.5, 1.0, 0.25)
strings(at(0, 5), 3 * BAR, (50, 57, 62, 66), 0.045, 1600)
for i in range(12):
    add("synth", at(0, 5) + i * B, n_box((62, 66, 69, 74, 78, 81)[i % 6]), 0.11, 0.6 * (-1) ** i)
tune(at(0, 8), hum(0.3)), tune(at(0, 8), box(0.24), 1, 12)
tune(at(0, 16), box(0.32), 1, 12), tune(at(0, 16), hum(0.24), 1, 0, part=(0, 32))
for b in range(8, 24):
    c = MAJ[b % 8]
    strings(at(0, b), BAR, c, 0.028, 1100), deep(at(0, b), c[0] - 12, BAR, 0.22)
    if 12 <= b < 19:  # the cells find each other: a net of small notes thickens
        for s in range(0, 16, 4 if b < 14 else 2 if b < 16 else 1):
            add("synth", at(0, b) + s * B / 4, n_box((c[2], c[1] + 12, c[0] + 24, c[2] + 12)[s % 4] + 12), 0.05, 0.7 * (-1) ** s)


# ---- 1, 2, 3: childhood ----
def toy(t0, c, full, skip=()):
    """One bar of the toy band: oom-pah pizzicato, shaker, and claps when it is full."""
    for k in range(4):
        if k in skip:
            continue
        add("synth", t0 + k * B, n_pizz(c[0] if k % 2 == 0 else c[0] + (7 if c[0] < 50 else -5)), 0.34)
        for m in c[1:]:
            add("synth", t0 + (k + 0.5) * B, n_pizz(m + 12), 0.15, 0.4)
        softkick(t0 + k * B, 0.7 if k % 2 == 0 else 0.35 + 0.25 * full)
        shaker(t0 + k * B, 0.14), shaker(t0 + (k + 0.5) * B, 0.24)
        if full > 0.5 and k % 2:
            clap(t0 + k * B, 0.3 * full)


bounce = lambda play: lambda t, m, d: [play(t + o, m + q, B / 2) for o, q in (((0, 0),) if d < 1.5 * B else ((0, 0), (0.75 * B, 0), (1.5 * B, 0)) if d < 3 * B else ((0, 0), (B, 4), (2 * B, 7), (3 * B, 12)))]
for b in range(24):  # age 1: little steps that trip over
    trip = b in (3, 7, 11)
    toy(at(1, b), MAJ[b % 8], 0.0 if b < 12 else 0.6, (3,) if trip else ())
    if trip:  # down again
        for i, m in enumerate((74, 71, 67, 62)):
            add("synth", at(1, b, 3 + i * 0.22), n_mallet(m), 0.34, 0.2)
        softkick(at(1, b, 3.9), 1.1)
    if b >= 14:
        strings(at(1, b), BAR, [m + 12 for m in MAJ[b % 8]], 0.012, 2400, 0.3)
tune(at(1), bounce(mallet(0.42)), 1, 12), tune(at(1, 8), bounce(mallet(0.42)), 1, 12), tune(at(1, 8), box(0.14), 1, 24)
tune(at(1, 16), box(0.3), 1, 12), tune(at(1, 16), hum(0.3))

DARK2 = range(16, 22)  # age 4: the wardrobe
for b in range(24):
    if b in DARK2:
        continue
    toy(at(2, b), MAJ[b % 8], 0.7 if b < 9 else 0 if b < 16 else 1)
    strings(at(2, b), BAR, [m + 12 for m in MAJ[b % 8]], 0.012, 2600, 0.3)
tune(at(2), bounce(mallet(0.42)), 1, 12)
for i in range(18):  # why why why
    add("synth", at(2, 5, 2) + i * B, n_pizz((81, 78)[i % 2]), 0.16, 0.5 * (-1) ** i)
tune(at(2, 8), box(0.34), 1, 12, part=(0, 32))
strings(at(2, 15.7), 6 * BAR, (38, 50, 51), 0.05, 520)
for i in range(8):
    add("synth", at(2, 16, 1 + 3 * i), n_box((86, 87, 80, 81)[i % 4]), 0.14, 0.5)
    lubdub(at(2, 17.5, 2 * i), 0.5 + 0.09 * i)
riser(at(2, 19.6), 2 * BAR, 0.5)
t = tt(0.55)  # the cat
f = 520 + 330 * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) ** 1.5
meow = sum(np.sin(2 * np.pi * h * np.cumsum(f) / SR) / h for h in range(1, 7))
add("fx", 131.35, fade(flt(meow, "band", [600, 2600]), 0.05, 0.18), 0.32, 0.3)

for b in range(24):  # age 7: the biggest, brightest band
    c = MAJ[b % 8]
    g = 1 if b < 19 else 0.3
    toy(at(3, b), c, g)
    strings(at(3, b), BAR, [m + 12 for m in c], 0.017, 3000 if b < 19 else 1700, 0.25)
    if b < 19:
        for s in (0, 1.5, 2, 3, 3.5):  # strum
            for k, m in enumerate((c[1] + 12, c[2] + 12, c[0] + 24)):
                S.pluck(at(3, b, s) + k * 0.012, m, 0.07, -0.4 + 0.4 * k, 4200, 0.4)
        deep(at(3, b), c[0] - 12, 2 * B, 0.3), deep(at(3, b, 2), c[0] - 12, 2 * B, 0.26)
tune(at(3), bounce(mallet(0.46)), 1, 12), tune(at(3, 8), bounce(mallet(0.46)), 1, 12)
tune(at(3, 8), lead(0.035, 3600), 1, 12), tune(at(3), box(0.14), 1, 24)
tune(at(3, 16), box(0.3), 1, 12), tune(at(3, 16), piano(0.22))
for o in (0, 0.16):  # bicycle bell
    for q in (2350, 3120):
        t = tt(0.7)
        add("fx", 151.6 + o, np.sin(2 * np.pi * q * t) * np.exp(-t * 8), 0.07, 0.3)

# ---- 4: thirteen, everything itches ----
BM = [47, 47, 43, 45]
for b in range(24):
    r = BM[(b // 2) % 4]
    c = (r, r + 7, r + (12 + 3 if r == 47 else 12 + 4))
    t0 = at(4, b)
    open_ = 700 + 2600 * min(1, b / 16)
    for s in range(16):
        if b >= 2:
            S.pluck(t0 + s * B / 4, (c[0] + 12, c[2] + 12, c[1] + 12, c[0] + 24, c[2] + 12, c[1] + 24)[(s * 5 + b) % 6], 0.13 * (1 if s % 4 == 0 else 0.65), 0.6 * (-1) ** s, open_, 0.2)
    strings(t0, BAR, (c[0], c[1], c[2]), 0.05 if b < 3 else 0.022, 1000 if b < 3 else 700, 0.2)
    if b >= 3:
        for s in (0, 5, 10):  # never quite where you expect it
            kick(t0 + s * B / 4, 0.75)
            reese(t0 + s * B / 4, r - 12, B * 0.9, 0.38, 520)
        for s in range(2, 16, 4):
            hat(t0 + s * B / 4, 0.16)
        snare(t0 + 2 * B, 0.4)
        if b % 4 == 3:
            for s in (13, 14, 15):
                clap(t0 + s * B / 4, 0.16)
tune(at(4, 8), lead(0.03, 1500), 1, 0, minor), tune(at(4, 16), lead(0.034, 2100), 1, 0, lambda m: m)
riser(at(4, 22), 2 * BAR, 0.6)

# ---- 5: seventeen ----
EU = [(43, 55, 59, 62), (45, 57, 61, 64), (47, 54, 59, 62), (50, 57, 62, 66)]


def club(t0, c, g, hook=True, soft=False):
    for s in range(16):
        q = t0 + s * B / 4
        if s % 4 == 0:
            kick(q, (0.8 if soft else 1.2) * g)
        hat(q, (0.05, 0.08, 0.2, 0.09)[s % 4] * g)
        if s in (4, 12):
            snare(q, 0.55 * g)
        if s % 4:
            reese(q, c[0] - 12 if c[0] > 45 else c[0], B / 4 * 0.95, 0.46 * g, 700)
        if s in (0, 3, 6, 10, 13):
            stab(q, B / 4 * 1.7, [m + 12 for m in c[1:]], 0.022 * g, 2600)
        if hook:
            S.pluck(q, (c[1] + 24, c[3] + 12, c[2] + 24, c[3] + 24)[s % 4], 0.07 * g, 0.6 * (-1) ** s, 4200, 0.25)


for b in range(24):
    c, t0 = EU[b % 4], at(5, b)
    if b < 5:  # not the same today
        strings(t0, BAR, c[1:], 0.03, 1300 + 200 * b, 0.4)
        for m in c[1:]:
            add("synth", t0, n_piano(m, round(BAR, 3)), 0.16)
        lubdub(t0, 0.7), lubdub(t0 + 2 * B, 0.7)
    elif b < 9:
        strings(t0, BAR, c[1:], 0.03, 1800 + 500 * (b - 5), 0.2)
        for k in range(4):
            kick(t0 + k * B, 0.5 + 0.1 * (b - 5))
        for s in range(16):
            S.pluck(t0 + s * B / 4, (c[1] + 12, c[3], c[2] + 12, c[3] + 12)[s % 4], 0.12, 0.5 * (-1) ** s, 1500 + 600 * (b - 5), 0.25)
    elif b < 21:
        club(t0, c, 1.0 if b < 14 or b > 16 else 0.9)
        strings(t0, BAR, [m + 12 for m in c[1:]], 0.012, 3200, 0.1)
    else:  # three centimetres
        strings(t0, BAR, c[1:], 0.034, 1500, 0.4)
        lubdub(t0, 0.9), lubdub(t0 + 2 * B, 0.9)
riser(at(5, 7), 2 * BAR + 0.0, 1.0), S.roll(at(5, 7), 7, 0.8), S.boom(at(5, 9), 0.8)
tune(at(5, 9), lead(0.055, 3800), 1, 12), tune(at(5, 17), lead(0.055, 4200), 1, 12, part=(0, 16))
tune(at(5, 21), piano(0.3), 1, 0, part=(16, 28))

# ---- 6: twenty-six ----
for b in range(24):
    c, t0 = EU[(b + 0) % 4], at(6, b)
    if b < 5:  # leaving home
        for k in range(4):
            add("synth", t0 + k * B, n_piano(c[1 + k % 3], round(B * 2, 3)), 0.2)
        strings(t0, BAR, c[1:], 0.025, 1500, 0.4)
        softkick(t0, 0.6), softkick(t0 + 2 * B, 0.4)
    elif b < 20:
        club(t0, c, 0.8, b >= 10, True)
        strings(t0, BAR, c[1:], 0.02, 1900, 0.2)
    else:  # sunrise
        strings(t0, BAR, [m + 12 for m in c[1:]], 0.02, 2200, 0.6), deep(t0, c[0] - 12 if c[0] > 45 else c[0], BAR, 0.3)
        softkick(t0, 0.5), softkick(t0 + 2 * B, 0.4)
tune(at(6, 5), lead(0.035, 2400), 1, 0), tune(at(6, 13), lead(0.04, 2900), 1, 12, part=(0, 28)), tune(at(6, 20), piano(0.34), 1, 0, part=(16, 32))

# ---- 7: thirty-one. The band is gone ----
for i in range(4):  # the phone
    t = tt(0.5)
    add("fx", at(7) + 0.3 + i * 0.95, fade(np.sign(np.sin(2 * np.pi * 148 * t)) * 0.5 + np.sin(2 * np.pi * 74 * t), 0.01, 0.03) * 0.6, 0.42)
strings(at(7), 24 * BAR, (38, 45), 0.05, 420, 2.5)
for b in range(4, 24, 2):  # half speed, minor, holes where notes should be
    c = MIN[(b // 2) % 8] if b < 20 else MAJ[(b // 2 - 2) % 8]
    add("synth", at(7, b), n_piano(c[0] - 12 if c[0] > 47 else c[0], round(2 * BAR, 3)), 0.24), add("synth", at(7, b, 0.06), n_piano(c[1], round(2 * BAR, 3)), 0.15)
    if b >= 14:
        strings(at(7, b), 2 * BAR, c, 0.026, 900, 1.2)
tune(at(7, 4), piano(0.36), 2, 0, minor, only=lambda i: i not in (3, 8, 13))
tune(at(7, 20), piano(0.34), 1, 0, part=(16, 32)), tune(at(7, 20), hum(0.2), 1, 0, part=(16, 32))
for k in range(4, 40):
    tick(at(7, 4) + k * 2 * B, 0.05, 1700 if k % 2 else 2100)

# ---- 8: thirty-four. The song comes back by itself ----
for b in range(24):
    c, t0 = MAJ[b % 8], at(8, b)
    strings(t0, BAR, c, 0.03, 1200 + 40 * b, 0.5), deep(t0, c[0] - 12, BAR, 0.26)
    softkick(t0, 0.5), softkick(t0 + 0.36, 0.3)
    if b >= 6:
        for s in range(8):
            add("synth", t0 + s * B / 2, n_piano((c[0], c[1], c[2], c[1] + 12, c[2], c[1] + 12, c[2], c[1])[s], round(B, 3)), 0.085, 0.3 * (-1) ** s)
    if 9 <= b < 21:
        shaker(t0 + B, 0.1), shaker(t0 + 3 * B, 0.1)
tune(at(8), box(0.34), 1, 12, part=(0, 32), only=lambda i: i % 3 == 0)
tune(at(8, 8), piano(0.16), 1, 0, part=(0, 16)), tune(at(8, 12), hum(0.44)), tune(at(8, 12), box(0.13), 1, 12)
tune(at(8, 20), box(0.3), 1, 12, part=(16, 32))

# ---- 9: forty-seven. The long night ----
strings(at(9), 24 * BAR, (26, 38, 39), 0.06, 420, 2)
noise(at(9), 7.4, 900, 7000, 0.05, 1, 1.2), noise(at(9, 15.7), 15.6, 900, 7000, 0.11, 1.2, 3)
for i in range(46):  # typing
    tick(at(9) + 0.5 + i * 0.13 + 0.05 * rnd.random(), 0.05 * rnd.random() + 0.02, 1100 + 700 * rnd.random())
D9 = [38, 38, 46 - 12, 45 - 12]
for b in range(24):
    r, t0 = D9[(b // 2) % 4], at(9, b)
    if b >= 1 and b < 20:
        for s in range(16):
            if s % 2 == 0:
                tick(t0 + s * B / 4, 0.05)
        for m in (r + 12, r + 19):
            S.pluck(t0 + 1.5 * B, m + 12, 0.08, 0.3, 900, 0.5)
    if 4 <= b < 20:
        hard = 1 if b < 15 else 0.5
        kick(t0, 1.1 * hard), kick(t0 + 1.75 * B, 0.7 * hard), snare(t0 + 2 * B, 0.7 * hard)
        for s in (0, 3, 6, 7, 10, 13):
            reese(t0 + s * B / 4, r, B / 4 * 1.8, 0.62 * hard, 480 + 25 * b)
        for s in range(2, 16, 4):
            hat(t0 + s * B / 4, 0.12 * hard)
        stab(t0 + 3 * B, B * 0.7, (r + 24, r + 27, r + 31), 0.028 * hard, 1100)
    if b >= 20 and b % 2 == 0:
        add("synth", t0, n_piano(r + 12, round(2 * BAR, 3)), 0.24)
tune(at(9, 4), lambda t, m, d: S.dark_lead(t, m, d, 0.075, 1100), 1, -12, minor), tune(at(9, 12), lambda t, m, d: S.dark_lead(t, m, d, 0.08, 1500), 1, 0, minor, part=(0, 14))
tune(at(9, 20), piano(0.3), 1, 0, minor, part=(16, 30))

# ---- 10: fifty-two. One foot, then the other ----
for b in range(24):
    k = b / 23
    c, t0 = MAJ[b % 8], at(10, b)
    if b < 19:
        strings(t0, BAR, c, 0.018 + 0.016 * k, 700 + 1700 * k, 0.6)
        for q in range(4):  # footsteps
            softkick(t0 + q * B, 0.3 + 0.35 * k), shaker(t0 + (q + 0.5) * B, 0.05 + 0.1 * k)
        for s in range(8):
            add("synth", t0 + s * B / 2, n_piano((c[0], c[1], c[2], c[1] + 12)[s % 4], round(B, 3)), 0.07 + 0.08 * k, 0.3 * (-1) ** s)
        if b >= 5:
            deep(t0, c[0] - 12, BAR, 0.3)
        if b >= 10:
            clap(t0 + B, 0.1), clap(t0 + 3 * B, 0.12)
tune(at(10), piano(0.24), 1, 0, part=(0, 32), only=lambda i: i % 2 == 0), tune(at(10, 8), piano(0.3), 1, 0), tune(at(10, 8), mallet(0.14), 1, 12)
for i, (s, m, n) in enumerate([(0, 66, 1), (1, 69, 1), (2, 70, 2), (5, 66, 1), (6, 69, 1), (7, 71, 2)]):  # finding the tune, one wrong note first
    piano(0.44)(at(10, 19) + s * B, m, n * B)
tune(at(10, 21, 2), piano(0.42), 1, 0, part=(20, 30))

# ---- 11, 12 and the end: nothing left to prove ----
CALM = [(50, 57, 64, 66), (43, 55, 59, 66), (47, 54, 62, 69), (45, 57, 62, 64)]
for b in range(0, 24, 2):
    c = CALM[(b // 2) % 4]
    strings(at(11, b), 2 * BAR, [m + 12 for m in c], 0.026, 1500, 1.6), deep(at(11, b), c[0] - 12, 2 * BAR, 0.3)
    for s in range(8):
        add("synth", at(11, b, s), n_piano(sorted(c)[s % 4] + 12 * (s // 4), round(2 * B, 3)), 0.12, 0.4 * (-1) ** s)
tune(at(11), piano(0.36), 2, 0), tune(at(11, 16), piano(0.34), 1, 0), tune(at(11, 16), lambda t, m, d: strings(t, d, (m + 12,), 0.03, 1900, 0.25))
END = 24 + 8
for b in range(0, END - 2, 2):
    c = CALM[(b // 2) % 4]
    strings(at(12, b), 2 * BAR, c if b < 12 else [m + 12 for m in c], 0.026, 900 + 30 * b, 1.6), deep(at(12, b), c[0] - 12, 2 * BAR, 0.26)
tune(at(12), piano(0.24), 1, 0, only=lambda i: i not in (4, 7, 11, 12, 15), part=(0, 32))  # some notes have gone
tune(at(12, 8), hum(0.46)), tune(at(12, 16), hum(0.34), part=(0, 24)), tune(at(12, 16), box(0.28), 1, 12, part=(0, 24))
for b in range(16, 22):  # a new net of small notes, the same as the first one
    c = MAJ[(b - 16) % 8]
    for s in range(0, 16, 4 if b < 18 else 2):
        add("synth", at(12, b) + s * B / 4, n_box((c[2], c[1] + 12, c[0] + 24, c[2] + 12)[s % 4] + 12), 0.05, 0.7 * (-1) ** s)
tune(at(12, 22), piano(0.34), 1, 0), tune(at(12, 22), box(0.26), 1, 12), tune(at(12, 22), hum(0.24))
for i, m in enumerate((50, 57, 62, 66, 69, 74)):
    add("synth", at(12, 30) + i * 0.09, n_piano(m, 3.0), 0.2, -0.4 + 0.16 * i)
lubdub(at(12, 30, 2), 0.6), lubdub(at(12, 31), 0.5)

# ---- mix: each age is levelled on its own, so grief is quieter than the club but never inaudible ----
LEVEL = [-20, -16.5, -16.5, -15, -18, -14.5, -15.5, -21, -18.5, -17.5, -18, -19.5, -20, -20]
ir = rnd.standard_normal((int(2.2 * SR), 2)) * np.exp(-tt(2.2) * 2.9)[:, None]
ir = flt(flt(ir, "low", 4800), "high", 300)
ir /= np.sqrt((ir ** 2).sum(0))
beat = np.ones(S.N)
for lo, hi, depth in ((at(5, 9), at(5, 21), 0.55), (at(6, 5), at(6, 20), 0.35), (at(9, 4), at(9, 20), 0.2)):
    for k in range(int(round((hi - lo) / B))):
        i = int((lo + k * B) * SR)
        e = 1 - depth * np.exp(-tt(B) * 9)
        beat[i:i + len(e)] = e
wet = S.bus["synth"] * 0.34 + S.bus["fx"] * 0.12
wet = np.stack([fftconvolve(wet[:, c], ir[:, c])[:S.N] for c in (0, 1)], 1)
mix = S.bus["kick"] * 0.55 + (S.bus["bass"] * 0.9 + S.bus["synth"] + wet * 0.9) * beat[:, None] + S.bus["fx"] * 0.8
mix = flt(flt(mix, "high", 28), "low", 14000)
gain = []
heard = flt(mix, "high", 120)  # judge loudness roughly the way ears do
for c in range(14):
    q = heard[int(c * 45 * SR):int(min(DUR, (c + 1) * 45) * SR)]
    gain.append(10 ** (LEVEL[c] / 20) / np.sqrt(np.mean(q ** 2)))
print("chapter gains dB", [round(20 * np.log10(g), 1) for g in gain])
x = np.arange(S.N) / SR
g = np.exp(np.interp(x, [v for c in range(14) for v in (c * 45 + 0.0, min(DUR, (c + 1) * 45) - 0.5)], [v for q in gain for v in (np.log(q),) * 2]))
mix *= g[:, None]

if VOICE:
    lines = json.load(open(os.path.join(HERE, "life.voice.json")))
    dip = np.ones(S.N)
    for i, l in enumerate(lines):
        r, v = wavfile.read(f"{VOICE}/{i:02d}.wav")
        v = v.astype(float) / (32768 if v.dtype == np.int16 else 1)
        v = v if v.ndim == 1 else v.mean(1)
        v = np.interp(np.arange(int(len(v) * SR / r)) * r / SR, np.arange(len(v)), v)
        v = flt(v, "high", 85)
        loud = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2))
        S.put("voice", l["at"], np.tanh(v * 0.17 / loud * 1.1) , 1.35)
        a, b = int((l["at"] - 0.25) * SR), int((l["at"] + len(v) / SR + 0.35) * SR)
        dip[a:b] = 10 ** (-9 / 20)
    k = int(0.22 * SR)
    dip = fftconvolve(np.pad(dip, k, mode="edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
    mix = mix * dip[:, None] + S.bus["voice"] + fftconvolve(S.bus["voice"], ir * 0.03, axes=0)[:S.N]
mix[int(597.6 * SR):] *= np.linspace(1, 0, S.N - int(597.6 * SR))[:, None] ** 1.5
mix = np.tanh(mix * 1.25) * 0.72
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))
