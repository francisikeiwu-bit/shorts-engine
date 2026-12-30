"""Soundtrack for the coffee short: a lazy cafe jazz tune that gets caffeine, too much of it, and then the sleep it needed. F major, swung."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, bus, curve, ride, seasick, sweep, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, pluck, put, reese, riser, roll, snare, sub, tt

BARS = 36
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 41)
rnd = synth.rnd
# Gm9, C13, Fmaj9, D7b9: one bar each
CH = [(43, (58, 62, 65, 69)), (36, (58, 64, 69, 74)), (41, (57, 60, 64, 67)), (38, (60, 63, 66, 69))]
WALK = [(43, 46, 50, 52), (48, 46, 43, 40), (41, 45, 48, 52), (50, 48, 45, 42)]
# the tune, four bars: (swung eighth, note, length in eighths)
TUNE = [(0, 77, 2), (3, 74, 1), (4, 72, 1), (5, 70, 2), (8, 69, 1), (9, 70, 1), (10, 72, 3), (14, 74, 1), (15, 76, 1), (16, 77, 2), (19, 81, 1), (20, 79, 1), (21, 76, 2), (24, 75, 1), (25, 72, 1), (26, 69, 1), (27, 66, 1), (29, 69, 1), (30, 72, 1), (31, 74, 1)]
sw = lambda e: (e // 2 + (0.0 if e % 2 == 0 else 0.62)) * B


def keys(t0, m, d, g, pan=0.0):
    """Electric piano: a soft bell on a warm body, gently shaking left and right."""
    x = tt(d + 0.35)
    f = hz(m)
    e = np.exp(-x * 2.4) * np.where(x > d, np.exp(-(x - d) * 14), 1)
    put("synth", t0, fade(np.sin(2 * np.pi * f * x + 1.1 * np.exp(-x * 5) * np.sin(2 * np.pi * f * x) + 0.35 * np.exp(-x * 16) * np.sin(2 * np.pi * f * 14 * x)) * e, 0.002, 0.03), g, pan)


def brass(t0, m, d, g):
    """Muted horn section for the wide awake part."""
    x = tt(d)
    for j, det in enumerate((-0.006, 0.0, 0.006)):
        o = synth.saw(hz(m), x + 0.13 * j, det)
        put("synth", t0, fade(flt(o, "low", 1500) * 0.5 + flt(o, "band", [900, 3600]) * np.minimum(1, x * 30), 0.008, 0.04), g, 0.45 * (j - 1))


def upright(t0, m, g, d=0.42):
    x = tt(d)
    f = hz(m)
    put("bass", t0, fade(np.tanh(1.6 * (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(4 * np.pi * f * x) * np.exp(-x * 7) + 0.25 * np.sin(6 * np.pi * f * x) * np.exp(-x * 12))) * np.exp(-x * 4), 0.004, 0.05), g)


def shaker(t0, g):
    x = tt(0.07)
    put("fx", t0, flt(rnd.standard_normal(len(x)), "band", [5200, 11000]) * np.sin(np.pi * x / 0.07) ** 2, g, -0.3)


def cup(t0, g=0.3, f=2350):
    """A cup set down on its saucer."""
    x = tt(0.35)
    put("fx", t0, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (18 + 9 * k)) / (k + 1) for k, h in enumerate((1, 1.52, 2.31, 3.1))), g, 0.35)


def sip(t0):
    x = tt(0.55)
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 4200]) * np.sin(np.pi * x / 0.55) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * x))), 0.3)


# The same band plays the same four chords and the same tune all the way: nine rounds. Coffee adds players and brightness, the crash takes them away again, one by one.
drums = curve((0, 0.42), (4, 0.45), (6.5, 0.8), (11.5, 1.1), (16, 1.15), (20.5, 1.2), (22, 0.8), (25, 0.75), (28, 0.45), (29.5, 0.3), (31.5, 0.35), (33, 0.75), (36, 0.95))
fours = curve((0, 0), (4, 0.1), (6, 0.9), (20.5, 1), (22.5, 0.6), (26, 0.3), (28.5, 0), (31.5, 0.1), (33, 0.8), (36, 1))
piano = curve((0, 0.17), (5, 0.21), (9, 0.17), (12, 0.14), (17, 0.13), (21, 0.12), (24, 0.17), (28, 0.2), (32, 0.21), (36, 0.22))
horns = curve((0, 0), (9.5, 0), (12, 0.1), (16, 0.1), (20.4, 0.11), (21.6, 0.03), (23, 0), (32.5, 0), (34.5, 0.045), (36, 0.045))
jitter = curve((0, 0), (10, 0), (12, 0.5), (15.5, 0.65), (18, 1.2), (20.6, 1.6), (22, 0.4), (24, 0.1), (25, 0), (32, 0), (34, 0.5), (36, 0.5))
low = curve((0, 0), (21, 0), (24, 0.6), (26, 0.9), (28.5, 0.4), (30, 0), (36, 0))
for e in range(BARS * 8):
    b, bar, k = e / 8, e // 8, e % 8
    t = bar * BAR + sw(k)
    d, root, notes = drums(b), *CH[bar % 4]
    if k % 2 == 0:
        upright(t, WALK[bar % 4][k // 2], 0.8 * (0.85 + 0.15 * d))
        kick(t, 1.05 * d * (1 if k in (0, 4) else float(fours(b))))
    hat(t, (0.16 if k % 2 else 0.09) * d), shaker(t, 0.12 * d)
    if k in (2, 6):
        snare(t, 0.5 * d)
    if k in (1, 4, 7):
        for i, m in enumerate(notes):
            keys(t, m, B * (0.3 if k != 4 else 0.7), 0.066, 0.3 * (i - 1.5))
    if k == 0:
        pad(t, BAR + 0.1, notes, 0.014, 900)
    if low(b) > 0.05 and k % 2 == 0:  # tiredness, piling up underneath
        reese(t, root - (12 if root > 40 else 0), B * 0.9, 0.36 * low(b), 420)
    for s, m, dd in TUNE:
        if s == (bar % 4) * 8 + k:
            keys(t, m, dd * B / 2 * 0.95, float(piano(b)), 0.1)
            if horns(b) > 0.01:
                brass(t, m, dd * B / 2 * 0.95, float(horns(b))), brass(t, m - 12, dd * B / 2 * 0.95, 0.7 * float(horns(b)))
for e in range(BARS * 16):  # the caffeine itself: a run of quick notes over the chords, swung with the band
    j = float(jitter(e / 16))
    if j > 0.03:
        t = (e // 2 // 2) * B + ((0, 0.31, 0.62, 0.81)[e % 4]) * B
        pluck(t, CH[(e // 16) % 4][1][e % 4] + 12 + (12 if e % 3 == 0 and j > 0.9 else 0), 0.09 * j, 0.6 * (-1) ** e, 2600 + 900 * j, 0.13)
        if j > 0.8:
            hat(t, 0.1 * (j - 0.6), 0.03)
# what happens on top
at = lambda b: b * BAR
cup(at(5) + 0.1), sip(at(5) + 0.95), sip(at(5) + 1.7), cup(at(6.5), 0.22, 2050), cup(at(34), 0.28)
for i in range(9):  # caffeine takes the locks, one click each
    t = at(9) + sw(i)
    pluck(t, CH[(9 + i // 8) % 4][1][i % 4] + 12 + 12 * (i // 4 % 2), 0.2, 0.5 * (-1) ** i, 3800, 0.3)
    x = tt(0.05)
    put("fx", t, np.sin(2 * np.pi * 420 * x) * np.exp(-x * 90), 0.3)
riser(at(10.5), BAR, 0.8), roll(at(10.5), 4, 0.5), boom(at(11.5), 0.7)
for i in range(6):
    cup(at(15.5) + i * B, 0.3, 2100 + 130 * i)
for i in range(16):
    lubdub(at(17) + i * B, 0.7 * float(curve((17, 0.4), (18, 1), (20.5, 1), (21, 0.4))(17 + i / 4)))
riser(at(18.75), 1.9 * BAR, 0.8)
S = 19.5 * BAR + 2.1
x = tt(0.5)
put("fx", S, fade(flt(rnd.standard_normal(len(x)), "band", [500, 3800]) * np.exp(-x * 7)), 0.5)  # splash
cup(S + 0.28, 0.5, 1700), cup(S + 0.4, 0.35, 2600)
for i in range(9):  # the laptop shorts out
    x = tt(0.05)
    put("fx", S + 0.5 + i * 0.11 + 0.03 * rnd.random(), flt(rnd.standard_normal(len(x)), "high", 3000) * np.exp(-x * 60), 0.28, rnd.uniform(-0.4, 0.8))
riser(at(24), BAR, 0.5), boom(at(25), 0.8)
x = tt(3.6 * BAR)
put("fx", at(28.7), fade(flt(rnd.standard_normal(len(x)), "band", [220, 1100]) * (0.5 - 0.5 * np.cos(2 * np.pi * x / BAR)) * np.sin(np.pi * x / x[-1]), 0.3, 0.5), 0.13)  # sleep washes through
riser(at(31), BAR, 0.4), boom(at(32), 0.4)
sweep(curve((0, 2600), (4, 2800), (6.5, 6000), (11.5, 12000), (20.6, 13000), (21.8, 5000), (25, 3500), (28, 1500), (30.5, 1200), (32.3, 6000), (34, 11000), (36, 3500)), "synth", "bass")
seasick(curve((0, 0), (15.5, 0), (20.5, 0.35), (22.5, 0.1), (26.5, 0.2), (29, 0.05), (32, 0), (36, 0)), "synth")
ride(curve((0, 0.92), (5, 0.95), (12, 1.08), (20.5, 1.18), (22, 1), (26, 1.05), (30, 0.85), (33, 1), (36, 1)), "synth", "bass")


def card(L, S0, C):
    """Two beats under the title: a cup goes down, the band turns round into the first bar."""
    cup(L, 0.4), riser(L - 0.5, 0.5, 0.8), boom(L, 0.5)
    for i, m in enumerate((60, 63, 66, 69, 72, 75)):
        keys(S0 + i * B / 3, m + 5 * 0, 0.4, 0.16, 0.4 * (-1) ** i)
    for k in (0, 1):
        kick(S0 + k * B, 0.9), upright(S0 + k * B, (38, 42)[k], 0.85), hat(S0 + (k + 0.62) * B, 0.16)


master(sys.argv[1], ducking(range(BARS * 4), lambda s: 0.4))
