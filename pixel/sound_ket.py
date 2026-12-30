"""Soundtrack for the ketamine short: a deep two-step garage groove in B flat minor with a wobbling bass and a sung chop, for an afterparty at sunrise. It comes apart when she does, falls down the hole, and comes back harder and more broken each time, until the bass is all that is left."""
import sys

import numpy as np

import synth
from synth import B, SR, balance, boom, bus, clap, ducking, fade, flt, growl, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, shaker, snap, snare, sub, tt, vox

BARS = 34
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 73)
rnd = synth.rnd
CH = [(34, (61, 65, 68, 72)), (30, (61, 65, 68, 70)), (39, (58, 61, 66, 70)), (29, (60, 63, 67, 68))]  # Bbm9 Gbmaj7 Ebm7 Fm7
HOOK = [(0, 77, 2, "a"), (3, 73, 1, "o"), (4, 75, 3, "u"), (8, 73, 1, "a"), (10, 70, 4, "o"),
        (16, 73, 2, "a"), (19, 75, 1, "o"), (20, 77, 4, "a"), (26, 80, 2, "e"), (28, 77, 3, "o"),
        (32, 78, 2, "a"), (35, 77, 1, "o"), (36, 75, 3, "u"), (40, 73, 1, "a"), (42, 75, 4, "o"),
        (48, 72, 2, "a"), (51, 73, 1, "o"), (52, 75, 3, "a"), (56, 72, 2, "u"), (59, 68, 4, "o")]
LINE = ((0, 0, 3), (3, 12, 1), (6, 0, 2), (10, 7, 2), (12, 10, 2), (14, 12, 2))
LEVEL = dict(kick=0.62, bass=1.8, synth=1.75)
sw = lambda s: s * B / 4 + (0.018 if s % 2 else 0)


def step(a, b, hook=0.0, chords=1.0, drums=1.0, low=1.0, wob=0.0, phase=None, tr=0.0, late=0.0):
    """Two-step: the kick skips, the snare stays put. late: the drums drag behind; tr: semitones the band has sunk."""
    for s in range(int(round(a * 16)), int(round(b * 16))):
        q = s if phase is None else s - int(round(a * 16)) + phase
        t, k = sw(s) + (late * rnd.random() if s % 4 else 0), q % 16
        root, notes = CH[(q // 16) % 4]
        if drums:
            if k in (0, 10) or k == 7 and (q // 16) % 2:
                kick(t, (1.0 if k == 0 else 0.8) * drums)
            if k in (4, 12):
                snare(t, 0.34 * drums), snap(t, 0.5 * drums), clap(t, 0.16 * drums)
            if k in (7, 15):
                snare(t, 0.07 * drums)
            if k % 4 == 2:
                hat(t, 0.17 * drums, 0.1)
            else:
                hat(t, 0.07 * drums, 0.03)
            shaker(t, (0.05, 0.1)[k % 2] * drums)
        if low:
            for p, m, d in LINE:
                if p == k:
                    r = root + m + tr + (12 if root < 32 else 0) - (0 if root < 38 else 0)
                    round_bass(t, r, d * B / 4 * 0.9, 0.48 * low, 3 if p in (3, 14) else 0)
                    if wob:
                        growl(t, r, d * B / 4 * 0.95, (1.5, 3, 2)[p % 3], 0.2 * wob)
        if chords and k in (0, 3, 6, 11, 14):
            keys(t, [n + tr for n in notes], B * (0.8 if k in (0, 11) else 0.4), 0.08 * chords)
            if k == 11:
                keys(t + 0.75 * B, [n + tr for n in notes[1:]], B * 0.4, 0.03 * chords)
        if hook:
            for p, m, d, v in HOOK:
                if p == q % 64:
                    vox(t, m + tr, d * B / 4, 0.17 * hook, v, "o" if v != "o" else "a", 0.1)
                    vox(t + 0.75 * B, m + tr, d * B / 4 * 0.6, 0.045 * hook, v, None, 0.7 * (-1) ** p)


def sniff(t0, g=0.3):
    x = tt(0.7)
    k = x / 0.7
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 5200]) * k ** 1.5 * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


def bell(t0, m, g, pan=0.0, d=0.9, bend=0.0):
    x = tt(d)
    f = hz(m) * 2 ** (bend * x / d / 12)
    p = 2 * np.pi * np.cumsum(f * np.ones(len(x))) / SR
    put("synth", t0, fade(np.sin(p + 0.9 * np.sin(2.76 * p) * np.exp(-x * 9)) * np.exp(-x * 5), 0.002, 0.05), g, pan)


def drip(t0, g=0.2, m=88):
    x = tt(0.14)
    put("fx", t0, fade(np.sin(2 * np.pi * np.cumsum(hz(m) * (0.6 + 1.6 * x / 0.14)) / SR) * np.exp(-x * 26), 0.002, 0.02), g, rnd.uniform(-0.6, 0.6))


# 0-6: the room at sunrise, the first one, the ride up
step(0, 2, hook=1.0), step(2, 3.5, hook=1.0), sniff(2 * BAR + 0.75), step(3.5, 5, chords=1.1)
for i in range(12):
    bell(3.5 * BAR + 0.2 + i * 0.2, (82, 85, 89, 92)[i % 4] - i // 4, 0.07, 0.6 * (-1) ** i)
step(5, 6, hook=0.8), riser(5.25 * BAR, 0.75 * BAR, 0.6)
# 6-9: messages, then the gates plug one by one and the top of the band goes missing
step(6, 7.3, hook=1.0, chords=0.8)
for i in range(10):
    bell(6 * BAR + 2.35 + i * 0.19, 94 - i, 0.1, 0.5 * (-1) ** i)
boom(7.3 * BAR, 0.7), step(7.3, 9, chords=0.6, wob=1.0, phase=0)
# 9-11: the parts drift out of time with each other
step(9, 10, chords=0.9, wob=0.8, late=0.03, hook=0.6), step(10, 11, chords=0.8, wob=1.0, late=0.07, tr=-0.4)
riser(10.25 * BAR, 0.75 * BAR, 0.5)
# 11-13: floating: no drums at all but a heartbeat, the hook from a long way off
pad(11 * BAR, 2 * BAR, (58, 61, 65, 68, 72), 0.034, 1500), pad(12 * BAR, BAR, (66, 70, 73), 0.022, 2400)
for i, (p, m, d, v) in enumerate(HOOK[:10]):
    vox(11 * BAR + p * B / 4, m, d * B / 4 * 2.2, 0.1, v, "u", 0.6 * (-1) ** i, 4), bell(11 * BAR + p * B / 4 + 0.3, m + 12, 0.06, -0.6 * (-1) ** i, 1.4, -0.6)
for q in range(8):
    lubdub(11 * BAR + q * B, 0.5), round_bass(11 * BAR + q * B, (34, 34, 30, 30, 39, 39, 29, 29)[q] + (12 if q in (2, 3, 6, 7) else 0), 0.9 * B, 0.36)
# 13-15: down the hole: everything slows and sinks
boom(13 * BAR, 1.3)
t, gap, i = 13 * BAR, B / 2, 0
while t < 14.9 * BAR:
    kick(t, 0.9), growl(t, 34 - 0.35 * i, gap * 0.95, 1.5, 0.42), bell(t + gap / 2, 80 - 1.1 * i, 0.12, 0.7 * (-1) ** i, 1.2, -3)
    t, gap, i = t + gap, gap * 1.09, i + 1
x = tt(2 * BAR)
put("synth", 13 * BAR, fade(np.sin(2 * np.pi * np.cumsum(520 * 2 ** (-x / BAR * 1.3)) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * (6 - x) * x)), 0.1, 0.2), 0.07)
riser(14.5 * BAR, 0.5 * BAR, 1.0)
# 15-19: back again; what goes in has to come out
step(15, 16, hook=1.1, wob=0.6, phase=0), sniff(15 * BAR + 0.5)
step(16, 19, chords=0.9, wob=0.35, phase=16, hook=0.5)
for i in range(26):
    drip(16 * BAR + i * 0.215, 0.12, 82 + i % 5)
riser(18.4 * BAR, 0.6 * BAR, 0.9)
# 19-21: weekend, crack, night, peel: half a bar each, a step lower and dirtier
for i in range(4):
    a = (19 + i / 2) * BAR
    tr = -i
    boom(a, 0.5 + 0.1 * i), kick(a, 1.0), kick(a + 0.75 * B, 0.8), snare(a + B, 0.5), clap(a + B, 0.25), kick(a + 1.5 * B, 0.85)
    for q in range(8):
        hat(a + q * B / 4, 0.12)
    keys(a, [n + tr for n in CH[0][1]], 1.4 * B, 0.09), growl(a, 34 + tr, 1.9 * B, 2 + i, 0.4 + 0.05 * i)
    if i % 2 == 0:
        sniff(a - 0.1, 0.25)
        for p, m, d, v in HOOK[:4]:
            vox(a + p * B / 4 * 0.8, m + tr, d * B / 4 * 0.8, 0.16, v, "a")
    else:
        for q in range(5):
            drip(a + 0.1 + q * 0.13, 0.22, 74 - 3 * q)
# 21-25.5: it burns: grinding bass, a siren of two notes a semitone apart
for s in range(21 * 16, int(23.5 * 16)):
    t, k, p = s * B / 4, s % 16, (s / 16 - 21) / 2.5
    if k in (0, 6, 10):
        kick(t, 1.0)
    if k in (4, 12):
        snare(t, 0.5), clap(t, 0.2)
    hat(t, 0.1 + 0.06 * p)
    if k % 4 == 0:
        growl(t, (34, 35, 34, 32)[(s // 4) % 4], B * 0.97, (2, 3, 4, 6)[(s // 4) % 4], 0.5)
    if k % 8 in (0, 3, 6):
        keys(t, (70, 71, 77), 0.24, 0.085)
boom(21 * BAR, 1.1), riser(22.7 * BAR, 0.8 * BAR, 1.1), roll(23 * BAR, 2, 0.7)
boom(23.5 * BAR, 1.0)
for q in range(8):
    t = (23.5 * BAR) + q * B
    lubdub(t, 0.9), round_bass(t, (34, 34, 35, 34, 32, 32, 33, 34)[q], B * 0.85, 0.42, 2)
    if q % 2:
        snare(t, 0.32)
    hat(t + B / 2, 0.14)
    vox(t + 0.1, (73, 72, 73, 70, 71, 70, 68, 67)[q], B * 0.8, 0.13, "u", "o", 0.3 * (-1) ** q, 5)
pad(23.5 * BAR, 2 * BAR, (58, 59, 65), 0.026, 900)
# 25.5-29.5: pressure backing up: the bass climbs, the beat doubles
for s in range(int(25.5 * 16), int(29.5 * 16)):
    t, k, p = s * B / 4, (s - 8) % 16, (s / 16 - 25.5) / 4
    if k % 4 == 0 or p > 0.5 and k % 4 == 3:
        kick(t, 1.0)
    if k % 8 == 4:
        snare(t, 0.55), clap(t, 0.22)
    hat(t, 0.09 + 0.09 * p)
    if k % 2 == 0:
        reese(t, 34 + int(p * 7), B * 0.46, 0.55 + 0.25 * p, 500 + 1500 * p)
    if k % 4 == 0:
        growl(t, 34 + int(p * 7), B * 0.95, 2 + int(4 * p), 0.3)
    if k % 3 == 0:
        bell(t, 70 + int(p * 14) + (k % 2), 0.1, 0.6 * (-1) ** s, 0.4)
boom(26.8 * BAR, 0.9), riser(26 * BAR, 1.8 * BAR, 0.9), boom(28 * BAR, 1.1), riser(28.3 * BAR, 1.2 * BAR, 1.4), roll(29 * BAR, 2, 1.0)
# 29.5-32: she goes down; rain on the glass, a slowing heart, one low note
boom(30.12 * BAR, 1.4)
n = tt(2.4 * BAR)
put("fx", 29.55 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [900, 5000]), 0.3, 0.3), 0.045)
tb, gap = 30.2 * BAR, 0.6
while tb < 31.7 * BAR:
    lubdub(tb, 0.8 * (1 - (tb / BAR - 30.2) / 2.2))
    tb, gap = tb + gap, gap * 1.17
keys(30.4 * BAR, (46, 53, 61, 65, 72), 3.0, 0.08), sub(30.4 * BAR, 34, 2.4, 0.4)
for i, (p, m, d, v) in enumerate(HOOK[:5]):
    bell(30.6 * BAR + p * B / 4 * 1.4, m, 0.07, 0.4 * (-1) ** i, 1.6, -0.4)
riser(31.4 * BAR, 0.6 * BAR, 0.8)
step(32, 34, hook=1.0, phase=0)
balance(**LEVEL)


def card(L, S0, C):
    """A sniff backwards into a wobble, then the skip of the kick into the first bar."""
    boom(L, 0.5), growl(L, 29, C * 0.45, 3, 0.35), keys(L, CH[3][1], 0.8, 0.08)
    for k in range(8):
        t = S0 + sw(k)
        hat(t, 0.14 if k % 4 == 2 else 0.07)
        if k in (0, 3):
            kick(t, 0.9)
        if k == 4:
            snare(t, 0.4), snap(t, 0.5)
        if k in (0, 4, 6):
            round_bass(t, (41, 0, 0, 0, 36, 0, 33)[k], B / 2 * 0.95, 0.48)
    vox(S0 + B, 72, B * 0.9, 0.16, "u", "a")
    balance(**LEVEL)


quiet = lambda s: 44 <= s < 52 or 119 <= s < 128
master(sys.argv[1], ducking([s for s in range(int(BARS * 4)) if not quiet(s)], lambda s: 0.36))
