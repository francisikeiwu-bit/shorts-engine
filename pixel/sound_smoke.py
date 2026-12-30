"""Soundtrack for the nicotine short: smoky half-time trip-hop in C minor. Lazy drums, a round bass, electric piano, a low sung hook. It tightens every time he needs another one, and when the clot lands one side of the sound goes dead."""
import sys

import numpy as np

import synth
from synth import B, SR, balance, boom, bus, clap, ducking, fade, flt, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, saw, shaker, snap, snare, sub, tt, vox

BARS = 33
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 88)
rnd = synth.rnd
CH = [(36, (58, 62, 63, 67)), (32, (56, 60, 63, 67)), (29, (56, 60, 63, 67)), (31, (53, 59, 63, 68))]  # Cm9 Abmaj7 Fm9 G7alt
HOOK = [(0, 67, 3, "u"), (4, 70, 2, "o"), (6, 72, 5, "a"), (14, 70, 2, "o"), (16, 67, 4, "a"), (22, 63, 2, "o"), (24, 65, 6, "u"),
        (32, 67, 3, "u"), (36, 70, 2, "o"), (38, 75, 5, "a"), (46, 72, 2, "o"), (48, 74, 3, "a"), (52, 71, 3, "o"), (56, 67, 6, "u")]
LINE = ((0, 0, 4), (6, 0, 2), (10, 12, 1), (11, 10, 1), (16, 0, 3), (20, 7, 2), (24, 12, 2), (27, 10, 1), (28, 7, 2), (30, -1, 2))
LEVEL = dict(kick=0.6, bass=1.2, synth=1.75)
sw = lambda s: s * B / 4 + (0.03 if s % 2 else 0)


def smoky(a, b, g=1.0, hook=0.0, chords=1.0, drums=1.0, low=1.0, busy=0, phase=None):
    """Two real bars make one slow one."""
    for s in range(int(round(a * 16)), int(round(b * 16))):
        q = s if phase is None else s - int(round(a * 16)) + phase
        t, k = sw(s), q % 32
        root, notes = CH[(q // 32) % 4]
        if drums:
            if k in (0, 6, 10, 19, 22) or busy and k in (13, 28):
                kick(t, (1.0 if k in (0, 10) else 0.75) * drums)
            if k in (8, 24):
                snare(t, 0.5 * drums), snap(t, 0.5 * drums)
            if k in (15, 30, 31):
                snare(t, 0.09 * drums)
            if k % 2 == 0:
                hat(t, (0.15, 0.08)[(k // 2) % 2] * drums, 0.09 if k in (14, 26) else 0.04)
            elif busy:
                shaker(t, 0.09 * drums)
        if low:
            for p, m, d in LINE:
                if p == k:
                    round_bass(t, root + m, d * B / 4 * 0.95, 0.52 * low, 2 if p in (10, 27) else 0)
        if chords and k in (0, 7, 12, 20, 26):
            keys(t, notes, B * (1.7 if k in (0, 12) else 0.8), 0.08 * chords * g)
        if hook:
            for p, m, d, v in HOOK:
                if p == q % 64:
                    vox(t, m, d * B / 4, 0.17 * hook, v, "o" if v != "o" else "a", 0.1)
                    vox(t + 1.5 * B, m, d * B / 4 * 0.7, 0.035 * hook, v, None, 0.7 * (-1) ** p)


def crackle(a, b, g=0.045):
    for _ in range(int((b - a) * BAR * 9)):
        x = tt(0.004)
        put("fx", (a + (b - a) * rnd.random()) * BAR, rnd.standard_normal(len(x)) * np.exp(-x * 900), g * rnd.uniform(0.3, 1.6), rnd.uniform(-0.5, 0.5))


def breath(t0, d, g, out=False):
    x = tt(d)
    k = x / d
    n = rnd.standard_normal(len(x))
    y = flt(n, "band", [500, 1600]) * (k if out else 1 - k) + flt(n, "band", [1800, 5200]) * (1 - k if out else k)
    put("fx", t0, fade(y * np.sin(np.pi * k) ** 1.2, 0.03, 0.05), g)


def spark(t0):
    for i in range(3):
        x = tt(0.03)
        put("fx", t0 + 0.05 * i, flt(rnd.standard_normal(len(x)), "high", 2600) * np.exp(-x * 130), 0.3)


crackle(0, 33)
# 0-6: the roof, the first one
smoky(0, 2, hook=1.0), spark(0.25)
smoky(2, 3.5, hook=0.9), breath(2 * BAR + 0.4, 1.3, 0.24), breath(2 * BAR + 1.95, 0.9, 0.24, True)
smoky(3.5, 5, chords=1.1), smoky(5, 6, busy=1), riser(5.25 * BAR, 0.75 * BAR, 0.6)
# 6-9: the lock
smoky(6, 7.3, chords=0.9, busy=0)
for i in range(9):  # molecules clicking in
    x = tt(0.3)
    put("synth", 6 * BAR + 2.4 + i * 0.2, fade(np.sin(2 * np.pi * hz((72, 75, 79, 82, 84, 87, 91, 94, 96)[i]) * x) * np.exp(-x * 12)), 0.12, 0.5 * (-1) ** i)
boom(7.3 * BAR, 0.6), smoky(7.3, 9, hook=1.0, busy=1, phase=0)
# 9-13.5: the hit, the rush, the calm
boom(9 * BAR, 0.8), smoky(9, 10.5, hook=1.1, chords=1.2, busy=1, phase=32), pad(9 * BAR, 1.5 * BAR, (68, 72, 75, 79), 0.02, 2400)
smoky(10.5, 12, chords=0.6, busy=1)
for q in range(6):
    lubdub((42 + q) * B, 0.7)
riser(11.5 * BAR, 0.5 * BAR, 0.6)
smoky(12, 13.5, hook=1.0, drums=0.8, phase=0), breath(12 * BAR + 0.2, 1.2, 0.18, True)
# 13.5-17: more locks, more hunger: the tune loses its middle and starts to itch
smoky(13.5, 15.5, chords=0.7, busy=1)
for i in range(9):
    x = tt(0.4)
    put("synth", 13.5 * BAR + 0.4 + i * 0.32, fade(np.sin(2 * np.pi * np.cumsum(hz(60 + i) * (1 + 0.25 * x)) / SR) * np.exp(-x * 7)), 0.13, 0.5 * (-1) ** i)
for s in range(int(15.5 * 16), 17 * 16):
    t, k = s * B / 4, s % 16
    hat(t, 0.15)
    if k % 8 == 0:
        kick(t, 0.9), round_bass(t, 36, B * 0.9, 0.5), round_bass(t + B, 37, B * 0.9, 0.5)
    if k % 4 == 2:
        keys(t, (60, 61, 66), 0.2, 0.09)
pad(15.5 * BAR, 1.5 * BAR, (48, 49, 55), 0.028, 900), riser(16 * BAR, BAR, 0.9)
# 17-20: a year, ten, twenty: one half bar each, a step lower and heavier
for i in range(6):
    a = 17 + i / 2
    t, d = a * BAR, -(i // 2)
    boom(t, 0.4 + 0.06 * i), kick(t, 1.0), kick(t + 0.75 * B, 0.8), snare(t + B, 0.5), snap(t + B, 0.4), kick(t + 1.5 * B, 0.8)
    for q in range(8):
        hat(t + q * B / 4, 0.12)
    if i % 2 == 0:
        spark(t + 0.05), breath(t + 0.25, 0.6, 0.2)
        for p, m, dd, v in HOOK[:3]:
            vox(t + p * B / 4, m + d, dd * B / 4 * 0.9, 0.17, v, "a")
        round_bass(t, 36 + d, 1.7 * B, 0.52), keys(t, [n + d for n in CH[0][1]], 1.6 * B, 0.085)
    else:
        reese(t, 32 + d, 1.8 * B, 0.5, 480 + 60 * i), keys(t, [n + d for n in CH[3][1]], 1.6 * B, 0.08)
# 20-24.5: the blood goes bad, the plaque gives
smoky(20, 21.5, chords=0.8, busy=1), pad(20 * BAR, 1.5 * BAR, (48, 51, 54), 0.022, 700)
for s in range(int(21.5 * 16), int(24.5 * 16)):
    t, k, p = s * B / 4, s % 16, (s / 16 - 21.5) / 3
    burst = s >= 22.5 * 16
    if k % 4 == 0 or burst and k in (6, 11, 14):
        kick(t, 1.0)
    if k % 8 == 4:
        snare(t, 0.55)
    hat(t, 0.1 + 0.08 * p)
    if k % 2 == 0:
        reese(t, (36, 36, 37, 36, 39, 36, 35, 37)[k // 2] - 12 * burst + 12 * burst, B * 0.46, 0.6 + 0.2 * p, 500 + 1300 * p)
    if burst and s % 3 == 0:
        keys(t, (72 + s % 5, 78 + s % 5), 0.18, 0.09)
riser(21.5 * BAR, BAR, 1.2), boom(22.55 * BAR, 1.4), roll(23.5 * BAR, 4, 0.9), riser(23.5 * BAR, BAR, 1.4)
n = tt(0.5)
put("fx", 22.55 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [300, 2400]) * np.exp(-n * 9)), 0.6)
# 24.5-28.5: the words come out wrong: the hook slurs, and falls apart
boom(24.5 * BAR, 1.1)
for i, (p, m, d, v) in enumerate(HOOK[:12]):
    if p < 60:
        vox(24.5 * BAR + p * B / 4 * 1.05, m - 0.35 * i * 0.6 - (i % 3 == 2), d * B / 4 * 1.5, 0.17 * (1 - 0.03 * i), "u" if i > 3 else v, "o", 0, 4)
for q in range(8):
    t = 24.5 * BAR + q * B * (1 + 0.012 * q)
    lubdub(t, 0.9)
    if q % 2 == 0:
        round_bass(t, 36 - q // 3, 1.7 * B, 0.45, 5)
pad(24.5 * BAR, 2 * BAR, (48, 54, 55), 0.028, 800)
boom(26.5 * BAR, 1.3)
for s in range(int(26.5 * 16), int(28.5 * 16)):
    t, p = s * B / 4, (s / 16 - 26.5) / 2
    if s % 4 == 0:
        kick(t, 1.05)
    if rnd.random() > p * 0.9:  # cells switching off
        x = tt(0.12)
        put("synth", t, np.sin(2 * np.pi * hz(rnd.choice([84, 87, 90, 91, 96])) * x) * np.exp(-x * 26), 0.13, rnd.uniform(-0.8, 0.8))
    if s % 2 == 0:
        reese(t, 36 - int(p * 5), B * 0.46, 0.75, 1500 - 1000 * p)
pad(26.5 * BAR, 2 * BAR, (48, 49, 54, 60), 0.034, 1300), roll(27.5 * BAR, 4, 0.7)
# 28.5-31: rain on the roof
boom(28.95 * BAR, 1.4)
n = tt(2.5 * BAR)
put("fx", 28.5 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [900, 5200]), 0.3, 0.3), 0.05)
x = tt(2.3 * BAR)
put("synth", 28.6 * BAR, fade(np.sin(2 * np.pi * 2790 * x) * np.exp(-x * 0.7), 0.2, 0.4), 0.025)
tb, gap = 29.1 * BAR, 0.62
while tb < 30.7 * BAR:
    lubdub(tb, 0.8 * (1 - (tb / BAR - 29.1) / 2.4))
    tb += gap
    gap *= 1.16
keys(29.6 * BAR, (48, 55, 58, 62, 63), 3.0, 0.08), sub(29.6 * BAR, 36, 2.4, 0.4)
# from the clot to the end of the fall, the left ear hears less and less
a, z = int(24.5 * BAR * SR), int(30.9 * BAR * SR)
k = np.clip(np.linspace(0, 2.2, z - a), 0, 1) * np.clip((z - np.arange(a, z)) / SR / 0.5, 0, 1)
for name in bus:
    bus[name][a:z, 0] *= 1 - 0.85 * k
riser(30.4 * BAR, 0.6 * BAR, 0.8)
smoky(31, 33, hook=1.0, phase=0), spark(31 * BAR + 0.25)
balance(**LEVEL)


def card(L, S0, C):
    """A lighter, a breath in, and the drums fall over into the first bar."""
    spark(L), breath(L + 0.1, 0.6, 0.24), boom(L, 0.5), keys(L, CH[3][1], 0.9, 0.08)
    for k in range(8):
        t = S0 + sw(k)
        if k % 2 == 0:
            hat(t, 0.13)
        if k in (0, 3):
            kick(t, 0.9)
        if k == 4:
            snare(t, 0.5), snap(t, 0.4)
        if k in (0, 4, 6):
            round_bass(t, (31, 0, 0, 0, 34, 0, 35)[k], B / 2 * 0.95, 0.5)
    vox(S0 + B, 65, B * 0.9, 0.17, "u", "o")
    balance(**LEVEL)


quiet = lambda s: 98 <= s < 106 or 114 <= s < 124
master(sys.argv[1], ducking([s for s in range(int(BARS * 4)) if not quiet(s)], lambda s: 0.38))
