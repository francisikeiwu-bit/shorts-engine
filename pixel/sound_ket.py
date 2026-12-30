"""Soundtrack for the ketamine short: a deep two-step garage groove in B flat minor with a wobbling bass and a sung chop, for an afterparty at sunrise. It comes apart when she does, falls down the hole, and comes back harder and more broken each time, until the bass is all that is left."""
import sys

import numpy as np

import synth
from synth import climb, tumble, strings, B, SR, curve, ride, seasick, sweep, balance, boom, bus, clap, ducking, fade, flt, growl, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, shaker, snap, snare, sub, tt, vox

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


# One round of four chords, the same two-step and the same sung hook all the way. Floating and the hole take the band under water; the beat keeps walking.
PLACE = [b % 4 for b in range(34)]
drums = curve((0, 1), (9, 1), (11, 0.6), (13, 0.6), (15, 0.95), (17, 1), (24, 1), (28, 1.1), (29.5, 0.7), (31, 0.65), (32, 1), (34, 1))
hook = curve((0, 1), (3.5, 0.9), (5, 0.7), (7, 0.9), (9, 0.6), (11, 0.7), (13.5, 0.4), (15, 1), (17, 0.6), (19, 0.8), (22, 0.5), (25, 0.55), (28, 0.35), (30, 0.4), (32, 1), (34, 1))
wob = curve((0, 0), (6.5, 0), (8.5, 0.8), (11, 0.4), (13, 1.2), (14.5, 0.9), (16, 0.3), (19, 0.7), (22, 1.2), (25, 1.1), (28.5, 1.5), (30, 0.2), (32, 0), (34, 0))
dark = curve((0, 0), (18, 0), (21.5, 0.6), (24, 0.5), (28, 1), (29.3, 0.7), (30.5, 0), (34, 0))
for s in range(34 * 16):
    b, k, bar, t = s / 16, s % 16, s // 16, sw(s)
    if 24 <= b < 30:  # the pressure, the peak and the fall are written out below
        continue
    q = PLACE[bar] * 16 + k
    d, x, w = drums(b), dark(b), wob(b)
    root, notes = CH[PLACE[bar]]
    if k in (0, 10) or k == 7 and PLACE[bar] % 2:
        kick(t, (1.0 if k == 0 else 0.8) * d)
    elif k in (8, 14) and x > 0.2:
        kick(t, 0.75 * x * d)
    if k in (4, 12):
        snare(t, 0.34 * d), snap(t, 0.5 * d), clap(t, 0.16 * d)
    if k in (7, 15):
        snare(t, 0.07 * d)
    hat(t, (0.17 if k % 4 == 2 else 0.07) * d, 0.1 if k % 4 == 2 else 0.03), shaker(t, (0.05, 0.1)[k % 2] * d)
    for p, m, dd in LINE:
        if p == k:
            r = root + m + (12 if root < 32 else 0)
            round_bass(t, r, dd * B / 4 * 0.9, 0.48, 3 if p in (3, 14) else 0)
            if w > 0.05:
                growl(t, r, dd * B / 4 * 0.95, (1.5, 3, 2)[p % 3], 0.2 * w)
            if x > 0.1:
                reese(t, r, dd * B / 4 * 0.9, 0.35 * x, 450 + 800 * x)
    if k in (0, 3, 6, 11, 14):
        keys(t, notes, B * (0.8 if k in (0, 11) else 0.4), 0.08)
        if k == 11:
            keys(t + 0.75 * B, notes[1:], B * 0.4, 0.03)
    if x > 0.2 and k in (2, 10):  # a siren a semitone off, tucked behind
        bell(t, notes[3] + 13, 0.07 * x, 0.6 * (-1) ** (k // 8), 0.4)
    for p, m, dd, v in HOOK:
        if p == q:
            g = hook(b)
            vox(t, m, dd * B / 4, 0.17 * g, v, "o" if v != "o" else "a", 0.1)
            vox(t + 0.75 * B, m, dd * B / 4 * 0.6, (0.045 + 0.05 * float(9 < b < 15)) * g, v, None, 0.7 * (-1) ** p)
def sing(t0, first, last, g, up=0, shift=0):
    for p, m, dd, v in HOOK:
        if first <= p < last:
            vox(t0 + sw(p - first), m + up, dd * B / 4, 0.17 * g, v, "o" if v != "o" else "a", 0.1)


# 24-26: the pressure climbs: B flat, D flat, E flat, F
climb(24 * BAR, 8, (34, 37, 39, 41), ((61, 65, 68, 70), (61, 65, 68, 73), (63, 66, 70, 75), (63, 69, 72, 75)), 0.95)
sing(24 * BAR, 0, 24, 0.8)
# 26-29: nowhere left to go, in the home key: the hook an octave up over a bass that grinds
for s in range(26 * 16, 29 * 16):
    k, t, bar = s % 16, s * B / 4, s // 16 - 26
    if k in (0, 3, 6, 8, 11, 14):
        kick(t, 1.12)
    if k in (4, 12):
        snare(t, 0.6), clap(t, 0.4)
    hat(t, 0.2)
    root = (34, 30, 39)[bar]
    if k % 2 == 0:
        reese(t, root + (0, 0, 1, 0, 3, 0, 7, 6)[k // 2], B * 0.46, 0.6, 1100 + 900 * (k % 4 == 0))
    if k % 4 == 0:
        growl(t, root + (12 if root < 32 else 0), B * 0.95, (3, 6, 4, 8)[k // 4], 0.32)
    strings(t, (82, 85, 89, 88)[s % 4], B / 4 * 0.6, 0.052, 6000)
    if k % 8 == 0:
        strings(t, CH[bar][1][2] + 12, 2 * B * 0.95, 0.06, 3600), strings(t, CH[bar][1][0] + 12, 2 * B * 0.95, 0.05, 3600)
sing(26 * BAR, 0, 48, 0.8, 12)
# 29-29.5: down the stairs on F, and home; half a bar to breathe before the tune goes on
tumble(29 * BAR, (89, 87, 85, 84, 82, 80, 77, 75), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.06, 4200), reese(t, 29, B / 4 * 0.9, 0.45, 900)))
kick(29.5 * BAR, 0.8), snap(29.5 * BAR + B, 0.35), snare(29.5 * BAR + B, 0.25), round_bass(29.5 * BAR, 34, 1.8 * B, 0.48), keys(29.5 * BAR, CH[0][1], 1.8 * B, 0.09), sing(29.5 * BAR, 0, 8, 0.45)
for k in range(8):
    hat(29.5 * BAR + sw(k), 0.1 if k % 4 == 2 else 0.05), shaker(29.5 * BAR + sw(k), 0.05)
# what happens on top
at = lambda b: b * BAR
sniff(at(2) + 0.75), sniff(at(15) + 0.5), sniff(at(19) - 0.1, 0.22), sniff(at(20) - 0.1, 0.22)
for i in range(12):
    bell(at(3.5) + i * B / 2, CH[PLACE[3 + (i + 4) // 8]][1][i % 4] + 24, 0.055, 0.6 * (-1) ** i)
for i in range(10):  # the gates plug, one by one, each a little duller
    bell(at(7) + i * B / 2, CH[(7 + i // 8) % 4][1][3 - i % 4] + 24, 0.08, 0.5 * (-1) ** i)
pad(at(11), 4 * BAR, (58, 65, 68), 0.016, 1500), pad(at(21), 8.5 * BAR, (46, 53, 58), 0.016, 800), pad(at(29.5), 2.5 * BAR, (46, 53, 61), 0.018, 1000)
for i in range(16):  # what goes in has to come out
    drip(at(16) + i * 0.75 * B, 0.1, 82 + i % 5)
riser(at(8), BAR, 0.4), boom(at(9), 0.5), riser(at(12), BAR, 0.4), boom(at(13), 0.9), riser(at(14), BAR, 0.5), boom(at(15), 0.5), boom(at(19), 0.5), boom(at(21), 0.8), boom(at(26), 1.1), boom(at(29.5), 0.9)
for q in range(44, 60):
    lubdub(q * B, 0.45 * float(curve((11, 0.2), (12, 1), (14, 1), (15, 0.1))(q / 4)))
for q in range(94, 127):
    lubdub(q * B, 0.5 * float(curve((23.5, 0.3), (25, 0.9), (30, 1), (31.8, 0.1))(q / 4)))
n = tt(2.8 * BAR)
put("fx", at(29.3), fade(flt(rnd.standard_normal(len(n)), "band", [900, 5000]), 0.6, 0.6), 0.04)
sweep(curve((0, 11000), (7, 11000), (9.5, 6000), (11.5, 2600), (13.2, 800), (14, 800), (15, 9000), (18, 11000), (21, 7000), (24, 8000), (25.9, 15000), (29.2, 15000), (29.7, 1300), (30.8, 1200), (32, 11000), (34, 11000)), "synth", "bass")
seasick(curve((0, 0), (8, 0), (10.5, 0.25), (13.5, 0.7), (15, 0.05), (18, 0), (22, 0.15), (28, 0.35), (30.5, 0.25), (32, 0), (34, 0)), "synth")
ride(curve((0, 0.92), (24, 0.92), (26, 1.05), (29.3, 1.05), (29.7, 0.92), (34, 0.92)), "synth", "bass")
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



master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.36))
