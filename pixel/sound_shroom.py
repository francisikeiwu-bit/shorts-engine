"""Soundtrack for the magic mushroom short: a warm hand-drum and thumb-piano groove in D mixolydian by a campfire. It blooms with the trees, rots in the bad trip, goes quiet at dawn, and then the tune keeps playing in a room where nothing should be."""
import sys

import numpy as np

import synth
from synth import B, SR, curve, ride, seasick, sweep, balance, boom, bus, ducking, fade, flt, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, saw, shaker, snap, snare, sub, tt, vox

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


# One round of four chords, one hand-drum pattern and one tune all the way. In the bad trip and on the walls the round turns minor, at the start of a round. The last round holds its final chord one bar longer.
PLACE = [b % 4 for b in range(32)] + [3] + [0, 1]
SOUR = [(38, (57, 62, 65, 69)), (34, (58, 62, 65, 70)), (43, (55, 58, 62, 67)), (33, (57, 61, 64, 67))]  # Dm Bb Gm A7
minor = lambda bar: 20 <= bar < 24 or 28 <= bar < 33
drums = curve((0, 1), (5, 1), (7, 0.85), (9, 1), (15, 0.95), (19, 1), (22.5, 1), (24, 0.45), (26, 0.5), (28, 0.8), (31.5, 1), (32.6, 0.8), (33, 1), (35, 1))
hook = curve((0, 1), (3, 0.9), (4.5, 0.4), (6, 0.6), (9, 0.9), (13, 1.1), (16, 1), (19, 0.8), (21, 0.75), (23, 0.5), (25, 0.35), (28, 0.4), (30.5, 1), (32, 0.8), (33, 1), (35, 1))
wind = curve((0, 0), (3, 0.6), (5, 0.7), (6.5, 0), (9, 0.6), (12, 1), (15, 0.5), (18, 0), (29, 0), (31, 0.7), (32.8, 0), (35, 0))
trail = curve((0, 0), (7, 0), (9.5, 1.5), (13, 3), (16, 1.5), (19, 1), (24, 1.5), (27, 3), (32, 3), (33, 0), (35, 0))
dark = curve((0, 0), (17, 0), (19.5, 0.5), (21.5, 1), (22.8, 0.9), (24, 0), (27, 0), (30, 0.8), (32, 0.7), (33, 0), (35, 0))
for s in range(35 * 16):
    b, k, bar, t = s / 16, s % 16, s // 16, s * B / 4 + (0.012 if s % 2 else 0)
    q = PLACE[bar] * 16 + k
    d, x, e = drums(b), dark(b), trail(b)
    root, notes = (SOUR if minor(bar) else CH)[PLACE[bar]]
    if k in (0, 4, 8, 11, 14):
        kick(t, (1.0 if k in (0, 8) else 0.7) * d)
    if k in DRUM:
        hand(t, DRUM[k][0] * (1 - 0.25 * x), 0.34 * d, DRUM[k][1], 0.35 * (-1) ** k)
    if k in (4, 12):
        snap(t, 0.55 * d)
        if x > 0.15:
            snare(t, 0.4 * x)
    shaker(t, (0.16, 0.07, 0.12, 0.09)[k % 4] * d)
    for p, m, dd in LINE:
        if p == k:
            r = root + m - (12 if root > 40 else 0)
            round_bass(t, r, dd * B / 4 * 0.92, 0.5, 2 if p == 12 else 0)
            if x > 0.1:
                reese(t, r, dd * B / 4 * 0.9, 0.4 * x, 450 + 700 * x)
    m = notes[MBIRA[k]] + (12 if k % 3 == 0 else 0)
    thumb(t, m, 0.15 * (1.2 if k % 4 == 0 else 0.85), 0.45 * (-1) ** k)
    for i in range(1, 4):  # every note grows a tail
        w = min(1, max(0, e - i + 1))
        if w > 0.05:
            thumb(t + i * B / 2, m + 12 * (i % 2), 0.15 * w * 0.5 ** i, -0.7 * (-1) ** (k + i))
    if k == 0:
        keys(t, notes, BAR * 0.95, 0.045)
    for p, m, dd, v in HOOK:
        if p == q:
            if minor(bar):
                m = {78: 77, 76: 76, 71: 70, 72: 72}.get(m, m)
            vox(t, m - 12, dd * B / 4, 0.18 * hook(b), v, "o" if v != "o" else "a", 0.05)
            for i in range(1, 4):
                w = min(1, max(0, e - i + 1))
                if w > 0.05:
                    vox(t + i * B, m - 12, dd * B / 4 * 0.8, 0.09 * hook(b) * w * 0.5 ** i, v, None, 0.8 * (-1) ** i)
            if wind(b) > 0.05:
                flute(t, m, dd * B / 4 * 1.1, 0.09 * wind(b))
# what happens on top
at = lambda b: b * BAR
crackle(0, 6), crackle(33, 35)
for i in range(4):
    x = tt(0.09)
    put("fx", at(2) + 0.75 + 0.2 * i, flt(rnd.standard_normal(len(x)), "band", [900, 3400]) * np.exp(-x * 50), 0.2)
for i in range(8):
    thumb(at(7) + i * B / 2, (74, 78, 81, 84, 86, 90, 93, 98)[i], 0.13, 0.6 * (-1) ** i)
for bar in (9, 11, 13):  # chords played backwards into the bar line
    swell(at(bar) - B * 2, B * 2, CH[PLACE[bar]][1], 0.07)
pad(at(9), 3 * BAR, (62, 69, 74), 0.012, 1900), pad(at(12), 4 * BAR, (62, 66, 69), 0.014, 1900)
pad(at(20), 4 * BAR, (38, 50, 57), 0.022, 900), pad(at(28), 5 * BAR, (50, 57, 62), 0.02, 1100)
boom(at(9), 0.6), boom(at(11), 0.7), riser(at(18), 2 * BAR, 0.8), boom(at(20), 1.0), boom(at(24), 0.5), riser(at(29), BAR, 0.7), boom(at(30), 0.9)
for i, f in enumerate((3400, 2900, 3800, 3100)):
    bird(at(23.75) + i * 1.5 * B, f, 0.045, 0.7 * (-1) ** i)
x = tt(3 * BAR)
put("fx", at(25), fade(flt(rnd.standard_normal(len(x)), "band", [3000, 7000]) * np.sin(np.pi * x / x[-1]), 0.2, 0.2), 0.04)
swell(at(33) - 2 * B, 2 * B, CH[0][1], 0.08)
sweep(curve((0, 11000), (17, 11000), (20, 5000), (22, 9000), (24, 3000), (25.5, 4500), (28, 6000), (30.5, 12000), (32, 9000), (33, 11000), (35, 11000)), "synth", "bass")
seasick(curve((0, 0), (9, 0), (13, 0.12), (17, 0.1), (21.5, 0.5), (23.5, 0.3), (25, 0.08), (28, 0.15), (31, 0.5), (32.8, 0), (35, 0)), "synth")
ride(curve((0, 1), (9, 1), (12, 1.1), (16, 1), (21.5, 1.15), (24, 0.95), (27, 0.95), (31, 1.15), (33, 1), (35, 1)), "synth", "bass")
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



master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.36))
