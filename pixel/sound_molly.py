"""Soundtrack for the molly short: heavy warehouse techno in F minor. A rumbling kick, a hoover, an acid line; it opens into trance when the serotonin pours out, dies on Tuesday, and comes back harder and higher until it overheats."""
import sys

import numpy as np

import synth
from synth import balance, climb, tumble, strings, B, SR, curve, ride, seasick, sweep, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, saw, snare, stab, sub, tt

BARS = 34
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 1414)
rnd = synth.rnd
CH = [(29, (53, 56, 60)), (25, (53, 56, 61)), (32, (51, 56, 60)), (27, (51, 55, 58))]  # Fm Db Ab Eb
ACID = (29, 41, 29, 32, 29, 44, 41, 29, 30, 29, 41, 36, 29, 41, 39, 32)


def hard(t0, g=1.0):
    """Distorted warehouse kick with its own rumble."""
    x = tt(0.36)
    p = 2 * np.pi * np.cumsum(44 + 190 * np.exp(-x * 34)) / SR
    put("kick", t0, fade(np.tanh(3.6 * np.sin(p) * np.exp(-x * 7.5)) + 0.3 * rnd.standard_normal(len(x)) * np.exp(-x * 260)), g * 0.95)
    for k, a in ((1, 0.5), (2, 0.62), (3, 0.5)):
        r = tt(B / 4)
        put("bass", t0 + k * B / 4, fade(np.tanh(2.4 * np.sin(2 * np.pi * hz(29) * r)) * np.sin(np.pi * r / (B / 4)) ** 0.7, 0.004, 0.01), a * g * 0.75)


def acid(t0, m, cut, g, d=B / 4):
    x = tt(d * 0.95)
    f = cut * (0.45 + np.exp(-x * 14))
    s = np.sign(np.sin(2 * np.pi * hz(m + 12) * x)) + saw(hz(m + 12), x)
    lo, hi = flt(s, "low", min(9000, cut * 0.6)), flt(s, "band", [cut * 0.7, min(11000, cut * 1.5)])
    e = f / f.max()
    put("synth", t0, fade(np.tanh(1.5 * (lo * 0.6 + 1.7 * hi * e)) * np.exp(-x * 4), 0.002, 0.01), g, 0.2)


def hoover(t0, m, d, g):
    """The rave siren: detuned saws that slide up into the note."""
    x = tt(d)
    bend = 1 - 0.32 * np.exp(-x * 13)
    o = sum(2 * ((np.cumsum(hz(m + n) * bend * det) / SR + 0.21 * j) % 1) - 1 for j, (n, det) in enumerate(((0, 0.99), (0, 1.012), (-12, 1.0), (7, 1.004), (12, 0.996))))
    put("synth", t0, fade(np.tanh(0.5 * flt(o, "band", [180, 3400])) * np.minimum(1, (d - x) * 18), 0.006, 0.02), g)


def lead(t0, m, d, g):
    x = tt(d + 0.1)
    for j, det in enumerate((0.991, 0.996, 1.0, 1.005, 1.01)):
        put("synth", t0, fade(flt(saw(hz(m) * det, x + 0.13 * j), "low", 5200) * np.minimum(1, (d + 0.1 - x) * 12), 0.004, 0.05), g, -0.8 + 0.4 * j)


TUNE = [(0, 72, 3), (3, 72, 3), (6, 75, 2), (8, 77, 4), (12, 75, 2), (14, 72, 2), (16, 73, 3), (19, 73, 3), (22, 77, 2), (24, 80, 4), (28, 79, 2), (30, 77, 2),
        (32, 75, 3), (35, 75, 3), (38, 80, 2), (40, 84, 4), (44, 82, 2), (46, 80, 2), (48, 79, 3), (51, 79, 3), (54, 75, 2), (56, 74, 4), (60, 70, 4)]
HOOK = [(0, 53, 3), (3, 53, 1), (6, 56, 2), (10, 53, 2), (12, 60, 2), (14, 59, 2)]


def rave(a, b, g=1.0, hook=0.0, cut=900.0, sweep=0.0, up=0, tune=0.0, acidg=0.045, double=False):
    for s in range(int(round(a * 16)), int(round(b * 16))):
        t, k = s * B / 4, s % 16
        p = (s / 16 - a) / max(1e-6, b - a)
        if k % 4 == 0 or double and k % 2 == 0:
            hard(t, g * (1 if k % 4 == 0 else 0.6))
        hat(t, (0.06, 0.05, 0.3, 0.06)[k % 4] * g, 0.1 if k % 4 == 2 else 0.04)
        if k in (4, 12):
            clap(t, 0.42 * g), snare(t, 0.28 * g)
        if k in (7, 15):
            hat(t, 0.14 * g, 0.03)
        if acidg:
            acid(t, ACID[k] + up, cut + sweep * p, acidg * g)
        if hook:
            for q, m, d in HOOK:
                if q == k:
                    hoover(t, m + up, d * B / 4 * 0.95, hook)
        if tune:
            for q, m, d in TUNE:
                if q == s % 64:
                    lead(t, m + up, d * B / 4 * 0.92, tune)
            root, notes = CH[(s // 16) % 4]
            if k % 4 == 2:
                stab(t, B / 2 * 0.9, [n + 12 + up for n in notes], 0.026, 3400)


def twinkle(t0, n=10, g=0.06):
    for i in range(n):
        x = tt(0.5)
        put("synth", t0 + i * 0.055, fade(np.sin(2 * np.pi * hz((84, 87, 92, 96, 99)[i % 5]) * x) * np.exp(-x * 9)), g, 0.6 * (-1) ** i)


def crowd(t0, d, g):
    x = tt(d)
    n = sum(flt(rnd.standard_normal(len(x)), "band", [f, f * 1.35]) * (0.7 + 0.3 * np.sin(2 * np.pi * r * x + f)) for f, r in ((700, 3.1), (1150, 4.3), (1900, 5.7)))
    put("fx", t0, fade(n * np.minimum(1, x * 5) * np.minimum(1, (d - x) * 1.5), 0.05, 0.2), g)


# One kick, one acid line and one round of four chords from the door to the door again. It opens, sinks, and heats up by curves.
drums = curve((0, 0.95), (9, 1.05), (14.5, 1), (16.3, 0.55), (17.3, 0.6), (18.2, 1.05), (21.9, 1.05), (27, 0.65), (28, 0.6), (30.5, 0.55), (32, 0.95), (34, 0.95))
hoov = curve((0, 1), (3, 0.6), (6, 0.5), (8, 0.2), (12, 0.2), (13.5, 0.8), (15, 0.4), (17, 0.25), (18.5, 0.9), (21.9, 0.9), (27, 0.35), (29, 0.3), (31, 0.4), (32, 1), (34, 1))
trance = curve((0, 0), (6.5, 0), (8.5, 0.9), (12, 1), (14, 0.6), (16, 0.75), (18, 0.45), (21, 0.4), (25, 0.55), (28, 0.6), (30.5, 0.5), (32, 0), (34, 0))
cutoff = curve((0, 900), (3, 700), (6, 2200), (9, 2600), (13, 2000), (15, 1500), (17, 900), (20, 2000), (21.9, 2400), (27, 1300), (29, 1100), (32, 900), (34, 900))
heat = curve((0, 0), (17.5, 0), (21.9, 0.4), (26.9, 0), (29, 0), (34, 0))
PLACE = [b % 4 for b in range(27)] + [0, 1, 2, 3, 3] + [0, 1]  # home again when she drops, and Eb held to lead back to the door
for s in range(34 * 16):
    b, k, t = s / 16, s % 16, s * B / 4
    if 22 <= b < 27:  # the hottest part is written out below
        continue
    d, h, x, tr = drums(b), hoov(b), heat(b), trance(b)
    root, notes = CH[PLACE[s // 16]]
    if k % 4 == 0:
        hard(t, d)
    elif k % 4 == 2 and x > 0.3:
        hard(t, 0.45 * x * d)
    hat(t, (0.06, 0.05, 0.3, 0.06)[k % 4] * d, 0.1 if k % 4 == 2 else 0.04)
    if k in (4, 12):
        clap(t, 0.42 * d), snare(t, 0.28 * d)
    if k in (7, 15):
        hat(t, 0.14 * d, 0.03)
    if x > 0.1 and k % 2:
        hat(t, 0.14 * x, 0.03)
    acid(t, ACID[k], float(cutoff(b)), 0.034 + 0.026 * x)
    for q, m, dd in HOOK:
        if q == k:
            hoover(t, m, dd * B / 4 * 0.95, 0.1 * h)
    if x > 0.1 and k in (0, 8):  # the heat: a second siren a fifth up, then nearer
        hoover(t, 60 + (k == 8), B * 1.6, 0.04 * x)
    if tr > 0.05:
        for q, m, dd in TUNE:
            if q == PLACE[s // 16] * 16 + k:
                lead(t, m, dd * B / 4 * 0.92, 0.055 * tr)
        if k % 4 == 2:
            stab(t, B / 2 * 0.9, [n + 12 for n in notes], 0.026 * tr, 3400)
        if k == 0:
            pad(t, BAR + 0.15, [n + 12 for n in notes], 0.02 * tr, 2400)
# 22-24: the way up: the acid line opens, the kick doubles, the chords climb to C
climb(22 * BAR, 8, (29, 32, 34, 36), ((60, 65, 68, 72), (63, 68, 72, 75), (65, 70, 73, 77), (64, 67, 70, 76)), 0.8, False)
for s in range(32):
    t, p = 22 * BAR + s * B / 4, s / 32
    if s < 28 and (s % 4 == 0 or p >= 0.5 and s % 2 == 0):
        hard(t, 0.95 if s % 4 == 0 else 0.55)
    acid(t, ACID[s % 16] + (0, 3, 5, 7)[s // 8], 1500 + 4500 * p, 0.045 + 0.02 * p)
# 24-26.5: the hottest room: home key, the siren an octave up, the kick on every eighth
for s in range(24 * 16, int(26.5 * 16)):
    t, k = s * B / 4, s % 16
    if k % 2 == 0:
        hard(t, 1.1 if k % 4 == 0 else 0.7)
    if k in (4, 12):
        clap(t, 0.5), snare(t, 0.45)
    hat(t, (0.14, 0.18, 0.32, 0.18)[k % 4], 0.06)
    acid(t, ACID[k], 6500, 0.075)
    for q, m, dd in HOOK:
        if q == k:
            hoover(t, m + 12, dd * B / 4 * 0.95, 0.13), hoover(t, m, dd * B / 4 * 0.95, 0.1)
    for q, m, dd in TUNE:
        if q == s % 64:
            lead(t, m, dd * B / 4 * 0.92, 0.06)
    if k % 2 == 0:
        reese(t, CH[s // 16 % 4][0] + 12, B * 0.46, 0.4, 2000)
    strings(t, (84, 89, 92, 91)[s % 4], B / 4 * 0.6, 0.05, 6500)
# 26.5-27: everything runs downhill, and lands on F
tumble(26.5 * BAR, (92, 89, 87, 84, 82, 80, 77, 76), lambda t, m, g: (lead(t, m, B / 4 * 0.9, 0.06), reese(t, 36, B / 4 * 0.9, 0.4, 1200)))
# what happens on top
at = lambda b: b * BAR
twinkle(0.3), twinkle(at(2) + 0.7, 14, 0.09), twinkle(at(12), 14, 0.07), twinkle(at(32) + 0.3)
for i in range(6):
    x = tt(0.2)
    put("fx", at(3.5) + i * B, fade(np.sin(2 * np.pi * np.cumsum(560 - 50 * i - 500 * x) / SR) * np.exp(-x * 14)), 0.18, 0.4 * (-1) ** i)
for s in range(8):  # the pumps
    x = tt(0.1)
    put("fx", at(6) + s * B / 2, fade(np.sin(2 * np.pi * np.cumsum(300 + 2600 * x) / SR) * np.exp(-x * 22)), 0.16, 0.5 * (-1) ** s)
riser(at(6), 2 * BAR, 0.9), roll(at(7), 4, 0.35), boom(at(8), 0.9), crowd(at(8), 3, 0.08), crowd(at(10.5), 2.5, 0.06)
for i in range(16):  # teeth
    x = tt(0.07)
    put("fx", at(13) + (i + 0.5) * B / 4, flt(rnd.standard_normal(len(x)), "band", [900, 2600]) * np.exp(-x * 45) * np.sign(np.sin(2 * np.pi * 95 * x)), 0.18, 0.3 * (-1) ** i)
n = tt(2.8 * BAR)
put("fx", at(15.3), fade(flt(rnd.standard_normal(len(n)), "band", [900, 5200]) * (0.8 + 0.2 * np.sin(n * 2)), 0.5, 0.5), 0.04)  # Tuesday's rain
riser(at(17), BAR, 0.8), boom(at(18), 0.7), boom(at(21), 0.7), crowd(at(21), 2.6, 0.05), boom(at(24), 1.1), boom(at(27), 1.0)
for i in range(16):  # fibres tearing
    x = tt(0.12)
    put("fx", at(24.5) + i * B / 4, flt(rnd.standard_normal(len(x)), "band", [400, 2400]) * np.exp(-x * 34), 0.2, rnd.uniform(-0.7, 0.7))
x = tt(3.6 * BAR)
put("synth", at(27.2), fade((np.sin(2 * np.pi * 3150 * x) + 0.5 * np.sin(2 * np.pi * 3163 * x)) * np.exp(-x * 0.5), 0.3, 0.4), 0.016)
for q in range(110, 127):  # a heart on the beat, tiring
    lubdub(q * B, 0.75 * float(curve((27, 0.2), (28.5, 1), (30, 0.9), (31.8, 0.1))(q / 4)))
riser(at(31), BAR, 0.7)
# Tuesday, and then the floor: the same record, heard through a wall
sweep(curve((0, 11000), (14.5, 11000), (16.2, 1300), (17.2, 1500), (18.3, 9000), (22, 9000), (23.9, 15000), (26.7, 15000), (27.3, 1100), (28.3, 900), (30.6, 1000), (32, 11000), (34, 11000)), "synth", "bass")
seasick(curve((0, 0), (21, 0), (26.5, 0.3), (29, 0.4), (31.5, 0), (34, 0)), "synth")
ride(curve((0, 0.8), (22, 0.8), (24, 0.95), (26.8, 0.95), (27.2, 0.8), (34, 0.8)), "kick", "synth", "bass")


def card(L, S0, C):
    """The siren calls, and the kick answers."""
    twinkle(L, 9, 0.09), boom(L, 0.8), hoover(L, 53, 0.5, 0.1)
    for k in range(8):
        t = S0 + k * B / 4
        if k % 4 == 0:
            hard(t, 1.0)
        hat(t, 0.28 if k % 4 == 2 else 0.08), acid(t, ACID[8 + k], 700 + 200 * k, 0.045)
        if k == 4:
            clap(t, 0.4)
        if k in (4, 6):
            hoover(t, (60, 59)[k // 6], B / 2 * 0.9, 0.09)
    balance(**LEVEL)


LEVEL = dict(kick=0.72, bass=1.1, synth=1.9)
balance(**LEVEL)

master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.55))
