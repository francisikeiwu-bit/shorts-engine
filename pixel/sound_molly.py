"""Soundtrack for the molly short: heavy warehouse techno in F minor. A rumbling kick, a hoover, an acid line; it opens into trance when the serotonin pours out, dies on Tuesday, and comes back harder and higher until it overheats."""
import sys

import numpy as np

import synth
from synth import balance, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, saw, snare, stab, sub, tt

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


# 0-6: the warehouse, the sweet, on its way in
rave(0, 2, 0.95, hook=0.1, cut=900), twinkle(0.3)
rave(2, 3.5, 0.95, hook=0.05, cut=700), twinkle(2 * BAR + 0.7, 14, 0.09)
rave(3.5, 5, 0.9, cut=600, sweep=1200)
for i in range(6):
    x = tt(0.2)
    put("fx", 3.5 * BAR + 0.2 + i * 0.3, fade(np.sin(2 * np.pi * np.cumsum(560 - 50 * i - 500 * x) / SR) * np.exp(-x * 14)), 0.2, 0.4 * (-1) ** i)
rave(5, 6, 0.95, cut=1800, sweep=2200), riser(5 * BAR, BAR, 1.0)
# 6-9: the pumps: tight and mechanical, then they flip
rave(6, 7, 0.9, cut=1100)
for s in range(8):
    x = tt(0.1)
    put("fx", 6 * BAR + s * B / 2, fade(np.sin(2 * np.pi * np.cumsum(300 + 2600 * x) / SR) * np.exp(-x * 22)), 0.2, 0.5 * (-1) ** s)
riser(6.6 * BAR, 0.73 * BAR, 1.4), roll(6.6 * BAR, 2.9, 0.8)
boom(7.33 * BAR, 1.4), crowd(7.33 * BAR, 3, 0.1)
rave(7.5, 9, 1.05, tune=0.05, acidg=0.02, cut=2600)
# 9-14: love, trance wide open
rave(9, 12, 1.05, tune=0.06, acidg=0.02, cut=2600)
for i in range(3):
    pad((9 + i) * BAR, BAR, [n + 12 for n in CH[(9 + i) % 4][1]], 0.024, 2600)
crowd(10.6 * BAR, 2.5, 0.07), twinkle(12 * BAR, 14, 0.08)
rave(12, 13, 1.0, tune=0.045, acidg=0.03, cut=3000)
rave(13, 14, 1.0, hook=0.08, cut=1500)
for i in range(16):  # teeth
    x = tt(0.07)
    put("fx", 13 * BAR + i * B / 4 + 0.03, flt(rnd.standard_normal(len(x)), "band", [900, 2600]) * np.exp(-x * 45) * np.sign(np.sin(2 * np.pi * 95 * x)), 0.24, 0.3 * (-1) ** i)
rave(14, 15.5, 1.0, hook=0.05, cut=900, sweep=2600), riser(14.5 * BAR, BAR, 1.0)
# 15.5-18: Tuesday
boom(15.5 * BAR, 0.6)
n = tt(2.5 * BAR)
put("fx", 15.5 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [900, 5200]) * (0.8 + 0.2 * np.sin(n * 2)), 0.1, 0.2), 0.05)
for i, m in enumerate((72, 72, 75, 77, 75, 72, 68)):  # Saturday's tune, one finger
    x = tt(1.4)
    put("synth", 15.6 * BAR + i * 0.62, fade((np.sin(2 * np.pi * hz(m - 12) * x) + 0.3 * np.sin(4 * np.pi * hz(m - 12) * x)) * np.exp(-x * 2.4), 0.004, 0.1), 0.17, 0.2)
pad(15.5 * BAR, 1.3 * BAR, (41, 53, 56), 0.03, 600), pad(16.8 * BAR, 1.2 * BAR, (37, 53, 56), 0.03, 600)
for q in range(5):
    lubdub(15.5 * BAR + q * 2 * B, 0.5)
riser(17.4 * BAR, 0.6 * BAR, 1.2)
# 18-21: weekend, Tuesday, weekend: each one a semitone up
for i in range(6):
    a = 18 + i / 2
    boom(a * BAR, 0.5 + 0.06 * i)
    if i % 2 == 0:
        rave(a, a + 0.5, 1.1, hook=0.09 + 0.01 * i, cut=1500 + 500 * i, up=i // 2, acidg=0.05), twinkle(a * BAR + 0.1, 5 + 2 * i, 0.06)
    else:
        for q in range(4):
            hard((a * 4 + q / 2) * B, 0.7)
        reese(a * BAR, 29 + i // 2, 1.9 * B, 0.55, 420), hoover(a * BAR, 44 + i // 2, 1.8 * B, 0.05)
# 21-28.5: the hottest room: up a step each scene, faster feet, more dirt
rave(21, 22.5, 1.1, hook=0.11, cut=1800, sweep=1500, up=3, acidg=0.055), crowd(21 * BAR, 2.6, 0.06)
rave(22.5, 24, 1.1, hook=0.09, cut=2600, sweep=1500, up=4, acidg=0.06)
rave(24, 25.5, 1.15, hook=0.1, cut=3200, sweep=1800, up=5, acidg=0.065, double=True)
for i in range(18):  # fibres tearing
    x = tt(0.12)
    put("fx", 24.3 * BAR + i * 0.13, flt(rnd.standard_normal(len(x)), "band", [400, 2400]) * np.exp(-x * 34), 0.32, rnd.uniform(-0.7, 0.7))
boom(25.5 * BAR, 1.4), rave(25.5, 27, 1.2, hook=0.12, cut=4000, sweep=2500, up=6, acidg=0.07, double=True)
riser(25.5 * BAR, 1.5 * BAR, 1.8), roll(26 * BAR, 4, 1.0)
x = tt(1.5 * BAR)
put("synth", 25.5 * BAR, fade(np.sin(2 * np.pi * np.cumsum(700 + 1500 * (x / x[-1]) ** 2 + 60 * np.sin(2 * np.pi * 6 * x)) / SR) * (x / x[-1]), 0.05, 0.01), 0.08)
# 27-29: she drops; the music goes on in another room
boom(27.1 * BAR, 1.6)
x = tt(0.9)
put("synth", 27 * BAR, fade(flt(sum(saw(1, np.cumsum(hz(m) * np.exp(-x * 2.4)) / SR) for m in (59, 62, 66)), "low", 2600) * (1 - x / 0.9), 0.01, 0.1), 0.09)
x = tt(4 * BAR)
put("synth", 27.3 * BAR, fade((np.sin(2 * np.pi * 3150 * x) + 0.5 * np.sin(2 * np.pi * 3163 * x)) * np.exp(-x * 0.5), 0.3, 0.4), 0.02)
for q in range(1, 14):
    t = 27.25 * BAR + q * B
    y = tt(0.2)
    put("bass", t, fade(np.sin(2 * np.pi * 46 * y) * np.exp(-y * 14), 0.004, 0.03), 0.42 * (1 - q / 17))
# 29-31: organs: a heart that cannot keep up
pad(29 * BAR, 2 * BAR, (29, 41, 42, 48), 0.034, 520), reese(29 * BAR, 29, 1.9 * BAR, 0.3, 260)
tb, gap = 29 * BAR, 0.46
while tb < 31.15 * BAR:
    lubdub(tb, 1.0 * (1 - 0.5 * (tb / BAR - 29) / 2.6))
    tb += gap
    gap *= 1.13
for a in (0.3, 1.5, 2.6):
    boom(29 * BAR + a, 0.7)
    y = tt(1.0)
    put("synth", 29 * BAR + a, fade(np.sin(2 * np.pi * np.cumsum(330 * np.exp(-y * 1.3)) / SR) * np.exp(-y * 2.5), 0.01, 0.2), 0.14)
x = tt(0.65 * BAR)
put("synth", 31.15 * BAR, fade(np.sin(2 * np.pi * 988 * x) * 0.8, 0.02, 0.2), 0.055)
# 32... the first night again
riser(31.35 * BAR, 0.65 * BAR, 1.2)
CUTS = (32, 34)


def opening(shift):
    for s in range(32):
        t, k = shift + s * B / 4, s % 16
        if k % 4 == 0:
            hard(t, 0.95)
        hat(t, (0.06, 0.05, 0.3, 0.06)[k % 4], 0.1 if k % 4 == 2 else 0.04)
        if k in (4, 12):
            clap(t, 0.4), snare(t, 0.27)
        acid(t, ACID[k], 900, 0.043)
        for q, m, d in HOOK:
            if q == k:
                hoover(t, m, d * B / 4 * 0.95, 0.1)
    twinkle(shift + 0.3)


opening(32 * BAR)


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
quiet = lambda s: 62 <= s < 72 or 108 <= s < 128
master(sys.argv[1], ducking([s for s in range(int(BARS * 4)) if not quiet(s)], lambda s: 0.55))
