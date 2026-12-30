"""Soundtrack for the magic mushroom short: a warm hand-drum and thumb-piano groove in D mixolydian by a campfire. It blooms with the trees, rots in the bad trip, goes quiet at dawn, and then the tune keeps playing in a room where nothing should be."""
import sys

import numpy as np

import synth
from synth import B, SR, balance, boom, bus, ducking, fade, flt, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, saw, shaker, snap, snare, sub, tt, vox

BARS = 35
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 61)
rnd = synth.rnd
CH = [(38, (57, 62, 66, 69)), (36, (55, 60, 64, 67)), (43, (55, 59, 62, 67)), (38, (57, 62, 66, 72))]  # D C G D7: a round, open and sunny
MBIRA = (0, 2, 1, 3, 2, 0, 3, 1, 2, 3, 0, 2, 1, 3, 2, 1)
HOOK = [(0, 74, 3, "a"), (3, 76, 1, "o"), (4, 78, 4, "a"), (10, 76, 2, "o"), (12, 74, 2, "u"), (14, 71, 2, "o"),
        (16, 72, 3, "a"), (20, 74, 2, "o"), (22, 76, 4, "a"), (28, 72, 2, "u"), (30, 71, 2, "o"),
        (32, 71, 3, "a"), (36, 74, 2, "o"), (38, 79, 5, "a"), (44, 78, 2, "o"), (46, 76, 2, "u"),
        (48, 74, 6, "a"), (56, 69, 3, "u"), (60, 72, 3, "o")]
LINE = ((0, 0, 3), (3, 12, 1), (6, 7, 2), (8, 0, 2), (11, 12, 1), (12, 10, 2), (14, 7, 2))
LEVEL = dict(kick=0.8, bass=2.1, synth=1.4)


def thumb(t0, m, g, pan=0.0, d=0.9, bend=0.0):
    """Thumb piano: a soft tine with a buzz of metal at the start."""
    x = tt(d)
    f = hz(m) * 2 ** (bend * x / d / 12)
    p = np.cumsum(f * np.ones(len(x))) / SR
    y = np.sin(2 * np.pi * p) * np.exp(-x * 5) + 0.35 * np.sin(2 * np.pi * 2 * p) * np.exp(-x * 7) + 0.3 * np.sin(2 * np.pi * 5.4 * p) * np.exp(-x * 24) + 0.08 * rnd.standard_normal(len(x)) * np.exp(-x * 160)
    put("synth", t0, fade(y, 0.002, 0.04), g, pan)


def hand(t0, f, g, slap=0.0, pan=0.0):
    """Hand drum: a skin that drops in pitch, or a slap."""
    x = tt(0.28)
    y = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-x * 50))) / SR) * np.exp(-x * (13 + 14 * slap)) + slap * flt(rnd.standard_normal(len(x)), "band", [700, 2600]) * np.exp(-x * 60)
    put("bass", t0, fade(y, 0.002, 0.03), g, pan)


def flute(t0, m, d, g, pan=0.15, wob=0.006):
    x = tt(d)
    f = hz(m) * (1 + wob * np.sin(2 * np.pi * 5 * x) * np.minimum(1, x * 3))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(p) + 0.28 * np.sin(2 * p) + 0.1 * np.sin(3 * p) + 0.14 * flt(rnd.standard_normal(len(x)), "band", [hz(m) * 0.9, hz(m) * 2.4])
    put("synth", t0, fade(y * np.minimum(1, x * 18) * np.minimum(1, (d - x) * 12), 0.01, 0.05), g, pan)


DRUM = {0: (92, 0), 3: (190, 0.8), 4: (150, 0), 6: (120, 0), 7: (190, 0.6), 10: (92, 0), 11: (190, 0.9), 12: (150, 0), 14: (170, 0), 15: (210, 0.5)}


def camp(a, b, g=1.0, hook=0.0, wind=0.0, drums=1.0, low=1.0, tines=1.0, phase=None, echo=0, tr=0):
    """The groove. echo: how many copies trail behind every note of the tune."""
    for s in range(int(round(a * 16)), int(round(b * 16))):
        q = s if phase is None else s - int(round(a * 16)) + phase
        t, k = s * B / 4 + (0.012 if s % 2 else 0), q % 16
        root, notes = CH[(q // 16) % 4]
        if drums:
            if k in (0, 4, 8, 11, 14):
                kick(t, (1.0 if k in (0, 8) else 0.7) * drums)
            if k in DRUM:
                hand(t, DRUM[k][0], 0.34 * drums, DRUM[k][1], 0.35 * (-1) ** k)
            if k in (4, 12):
                snap(t, 0.55 * drums)
            shaker(t, (0.16, 0.07, 0.12, 0.09)[k % 4] * drums)
        if low:
            for p, m, d in LINE:
                if p == k:
                    round_bass(t, root + m + tr - (12 if root > 40 else 0), d * B / 4 * 0.92, 0.5 * low, 2 if p == 12 else 0)
        if tines:
            m = notes[MBIRA[k]] + (12 if k % 3 == 0 else 0) + tr
            thumb(t, m, 0.15 * tines * g * (1.2 if k % 4 == 0 else 0.85), 0.45 * (-1) ** k)
            for e in range(1, echo + 1):
                thumb(t + e * 0.75 * B / 2, m + 12 * (e % 2), 0.15 * tines * g * 0.5 ** e, -0.7 * (-1) ** (k + e))
        if k == 0:
            keys(t, [n + tr for n in notes], BAR * 0.9, 0.045 * g)
        for p, m, d, v in HOOK:
            if p == q % 64:
                if hook:
                    vox(t, m - 12 + tr, d * B / 4, 0.18 * hook, v, "o" if v != "o" else "a", 0.05)
                    for e in range(1, echo + 1):
                        vox(t + e * 0.75 * B, m - 12 + tr, d * B / 4 * 0.8, 0.09 * hook * 0.6 ** e, v, None, 0.8 * (-1) ** e)
                if wind:
                    flute(t, m + tr, d * B / 4 * 1.1, 0.09 * wind)


def crackle(a, b, g=0.06):
    """The fire."""
    for _ in range(int((b - a) * BAR * 13)):
        x = tt(0.006)
        put("fx", (a + (b - a) * rnd.random()) * BAR, rnd.standard_normal(len(x)) * np.exp(-x * 700), g * rnd.uniform(0.3, 1.8), rnd.uniform(-0.6, 0.6))


def bird(t0, f, g, pan):
    for i in range(3):
        x = tt(0.09)
        put("fx", t0 + 0.12 * i, fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.sin(np.pi * x / 0.09 + i))) / SR), 0.01, 0.03), g, pan)


def swell(t0, d, notes, g):
    """A chord played backwards."""
    x = tt(d)
    for i, m in enumerate(notes):
        put("synth", t0, fade((np.sin(2 * np.pi * hz(m) * x) + 0.3 * saw(hz(m), x)) * (x / d) ** 3, 0.01, 0.01), g, 0.5 * (-1) ** i)


# 0-6: the fire, the bite, the slow road through the gut
crackle(0, 6), camp(0, 2, hook=1.0), camp(2, 3.5, hook=0.9, wind=0.5)
for i in range(4):
    x = tt(0.09)
    put("fx", 2 * BAR + 0.75 + 0.2 * i, flt(rnd.standard_normal(len(x)), "band", [900, 3400]) * np.exp(-x * 50), 0.2)
camp(3.5, 5, hook=0.0, wind=0.9), camp(5, 6, hook=0.7), riser(5.25 * BAR, 0.75 * BAR, 0.5)
# 6-9: serotonin, and then the copy that sits in its seats
camp(6, 7.3, drums=0.7, tines=1.1, phase=0)
for i in range(9):
    thumb(6 * BAR + 2.4 + i * 0.2, (74, 78, 81, 84, 86, 90, 93, 96, 98)[i], 0.16, 0.6 * (-1) ** i)
swell(7.3 * BAR - 1.4, 1.4, (62, 66, 69, 74), 0.08), boom(7.3 * BAR, 0.6)
camp(7.3, 9, hook=0.9, echo=1, phase=0)
# 9-16: colour. Every note grows a tail, the chords swell backwards, the flute climbs over the top
swell(9 * BAR - 1.2, 1.2, (62, 69, 74, 78), 0.09), boom(9 * BAR, 0.8)
camp(9, 11, hook=0.8, wind=0.8, echo=2, phase=32)
swell(11 * BAR - 1.4, 1.4, (66, 69, 74, 81), 0.1), boom(11 * BAR, 1.0)
camp(11, 13.5, hook=1.1, wind=1.0, echo=3, phase=0), pad(11 * BAR, 2.5 * BAR, (62, 66, 69, 76), 0.026, 1900)
for i in range(6):
    swell((11.5 + i * 0.33) * BAR, 0.55, (74 + 2 * i, 78 + 2 * i), 0.05)
camp(13.5, 15, hook=1.0, wind=0.7, echo=2, phase=40), camp(15, 16, drums=0.8, echo=2, tines=1.2, phase=0)
riser(15.4 * BAR, 0.6 * BAR, 0.6)
# 16-19: again, and more, half a step higher every time
camp(16, 17, hook=1.0, phase=0)
for i in range(4):
    a = 17 + i / 2
    boom(a * BAR, 0.35 + 0.1 * i), camp(a, a + 0.5, hook=1.0, echo=i, phase=0, tr=i + 1)
riser(18 * BAR, BAR, 1.2), roll(18 * BAR, 4, 0.5)
# 19-20.5: the alarm
boom(19 * BAR, 1.2)
for s in range(19 * 16, int(20.5 * 16)):
    t, k = s * B / 4, s % 16
    if k % 4 == 0:
        kick(t, 1.0), hand(t + B / 2, 80, 0.5)
    if k % 2 == 0:
        reese(t, (38, 38, 39, 38, 41, 39, 38, 37)[k // 2], B * 0.46, 0.55, 700)
    if k % 4 == 2:
        thumb(t, 80, 0.2, 0.5 * (-1) ** (k // 4), 0.4, -2)
pad(19 * BAR, 1.5 * BAR, (50, 51, 57), 0.03, 900), riser(19.6 * BAR, 0.9 * BAR, 1.3)
# 20.5-23.5: the same campfire tune, sour, sagging, and chased by heavy drums
boom(20.5 * BAR, 1.5)
for s in range(int(20.5 * 16), int(23.5 * 16)):
    q = s - int(20.5 * 16)
    t, k, p = s * B / 4, q % 16, q / 48
    if k in (0, 3, 6, 8, 11, 14):
        kick(t, 1.05), hand(t, 70, 0.5, 0.3)
    if k in (4, 12):
        snare(t, 0.6)
    if k % 2 == 0:
        reese(t, (38, 38, 39, 38, 44, 43, 39, 37)[k // 2] - 12 * (k > 7) + 12 * (k > 7), B * 0.46, 0.6, 500 + 1300 * p)
    if p > 0.35 and k % 3 == 0:
        thumb(t, 74 + (q * 5) % 13, 0.17, rnd.uniform(-0.9, 0.9), 0.35, -5)
    for pp, m, d, v in HOOK[:14]:
        if pp == q:
            vox(t, m - 13 - 3 * p, d * B / 4 * 1.5, 0.16, "u", "a", 0.6 * (-1) ** pp, 5)
            vox(t + 0.06, m - 19 - 3 * p, d * B / 4 * 1.5, 0.12, "o", "u", -0.6 * (-1) ** pp, -4)
pad(20.5 * BAR, 3 * BAR, (38, 50, 51, 56, 57), 0.032, 1100), riser(22 * BAR, 1.5 * BAR, 1.5), roll(22.5 * BAR, 4, 0.8)
# 23.5-25: morning
boom(23.5 * BAR, 0.8)
for i, f in enumerate((3400, 2900, 3800, 3100)):
    bird(23.65 * BAR + 0.62 * i, f, 0.05, 0.7 * (-1) ** i)
for i, m in enumerate((74, 69, 66, 62, 69, 74)):
    thumb(23.6 * BAR + i * B, m, 0.2, 0.3 * (-1) ** i, 1.4)
keys(23.6 * BAR, (50, 57, 62, 66), 2.6, 0.07)
# 25-27.5: home, sober, and the tines still leave a tail
camp(25, 27.5, drums=0.35, low=0.6, tines=0.9, hook=0.35, echo=4, phase=0)
x = tt(2.5 * BAR)
put("fx", 25 * BAR, fade(flt(rnd.standard_normal(len(x)), "band", [3000, 7000]) * np.clip(x / x[-1] * 2 - 0.7, 0, 1), 0.2, 0.05), 0.05)
riser(26.8 * BAR, 0.7 * BAR, 0.7)
# 27.5-30: one brake after another lets go: each one frees another copy of the tune
boom(27.5 * BAR, 0.7)
for s in range(int(27.5 * 16), 30 * 16):
    q = s - int(27.5 * 16)
    t, k, p = s * B / 4, q % 16, q / 40
    if k % 4 == 0:
        kick(t, 0.9)
    if k % 2 == 0:
        round_bass(t, 38 + (0, 0, 3, 0, 5, 3, 1, 0)[k // 2], B * 0.46, 0.45)
    for v in range(1 + int(max(0, p - 0.25) * 7)):
        if (s * (v + 2) + v) % 3 == 0:
            thumb(t + 0.02 * v, CH[(q // 16) % 4][1][MBIRA[(k + 3 * v) % 16]] + 12 * (v % 3) + (v > 3), 0.13, rnd.uniform(-0.9, 0.9), 0.5)
    if p < 0.4 and k % 8 == 4:
        x = tt(0.3)
        put("synth", t, np.sin(2 * np.pi * 294 * x) * np.exp(-x * 12), 0.18)
x = tt(0.4)
for i in range(6):  # brakes switching off
    put("synth", (28.15 + 0.13 * i) * BAR, fade(np.sin(2 * np.pi * np.cumsum(hz(70 - 2 * i) * np.exp(-x * 3)) / SR) * np.exp(-x * 6), 0.002, 0.05), 0.2, 0.6 * (-1) ** i)
riser(28.7 * BAR, 1.3 * BAR, 1.5), roll(29 * BAR, 4, 0.8)
# 30-33: the walls. The campfire tune at full height in the wrong key, never finishing
boom(30 * BAR, 1.5), camp(30, 32.4, hook=1.0, wind=1.0, echo=3, phase=0, tr=-1)
for s in range(30 * 16, int(32.4 * 16)):
    if s % 2 == 0:
        reese(s * B / 4, (37, 37, 38, 37, 40, 38, 37, 36)[(s % 16) // 2], B * 0.46, 0.4, 900 + 500 * ((s / 16 - 30) / 2.4))
pad(30 * BAR, 2.6 * BAR, (49, 50, 56, 61), 0.03, 1500), riser(31.2 * BAR, 1.2 * BAR, 1.2)
boom(32.4 * BAR, 0.8)
for i in range(7):
    thumb(32.45 * BAR + i * 0.15, 73, 0.2 * 0.75 ** i, 0.8 * (-1) ** i, 0.6)
swell(32.5 * BAR, 0.5 * BAR, (62, 66, 69, 74), 0.1)
crackle(33, 35), camp(33, 35, hook=1.0, phase=0)
balance(**LEVEL)


def card(L, S0, C):
    """A backwards chord and a run up the tines into the first bar."""
    crackle(L / BAR, S0 / BAR + 0.5), swell(L, max(0.4, S0 - L), (62, 66, 69, 74), 0.1), boom(L, 0.5)
    for k in range(8):
        t = S0 + k * B / 4
        thumb(t, (62, 66, 69, 72, 74, 78, 81, 84)[k], 0.17, 0.5 * (-1) ** k)
        shaker(t, 0.12)
        if k in (0, 3, 6):
            kick(t, 0.8), hand(t, 150, 0.35)
        if k in (0, 4, 6):
            round_bass(t, (33, 0, 0, 0, 36, 0, 37)[k], B / 2 * 0.95, 0.5)
    vox(S0 + B, 64, B * 0.9, 0.17, "u", "a")
    balance(**LEVEL)


quiet = lambda s: 94 <= s < 100
master(sys.argv[1], ducking([s for s in range(int(BARS * 4)) if not quiet(s)], lambda s: 0.36))
