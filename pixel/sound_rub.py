"""Soundtrack for the knee short: a sunny hand-clap shuffle in G major with a whistled tune. Pain is a hot, buzzing string that cuts in on the tune; touch is a warm rubbed bass; when the gate shuts the buzz goes behind a door and the tune has the room to itself."""
import sys

import numpy as np

import synth
from synth import strings, scene, curve, ride, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, snare, tt

BARS = 17
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 33)
rnd = synth.rnd
CH = [(31, (59, 62, 66, 69)), (28, (59, 62, 66, 67)), (24, (60, 62, 64, 67)), (26, (57, 60, 62, 66))]  # Gmaj9 Em9 Cadd9 D7
TUNE = [(0, 86, 2), (3, 83, 1), (4, 86, 2), (7, 88, 1), (8, 91, 4), (14, 88, 2), (16, 86, 2), (19, 83, 1), (20, 79, 4), (26, 81, 2), (28, 83, 3), (32, 84, 2), (35, 88, 1), (36, 86, 2), (39, 84, 1), (40, 83, 4), (46, 79, 2), (48, 81, 2), (51, 84, 1), (52, 83, 2), (55, 81, 1), (56, 78, 3), (60, 81, 3)]
LINE = ((0, 0, 3), (3, 12, 1), (6, 7, 2), (8, 0, 2), (11, 12, 1), (14, 10, 2))
PLACE = [b % 4 for b in range(16)] + [3]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
tm = lambda s: s * B / 4 + (0.02 if s % 2 else 0)
here = lambda s: (PLACE[s // 16] * 16 + s % 16,) + CH[PLACE[s // 16]]


def whistle(t0, m, d, g, pan=0.15):
    x = tt(d + 0.05)
    f = hz(m) * (1 - 0.03 * np.exp(-x * 40)) * (1 + 0.006 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, x * 6))
    p = 2 * np.pi * np.cumsum(f) / SR
    put("synth", t0, fade(np.sin(p) + 0.14 * np.sin(2 * p) + 0.05 * flt(rnd.standard_normal(len(x)), "band", [1500, 5000]), 0.02, 0.05), g, pan)


def tune(s, g=1.0, up=0):
    q = here(s)[0]
    for p, m, d in TUNE:
        if p == q:
            whistle(tm(s), m + up, d * B / 4 * 0.95, 0.15 * g), whistle(tm(s) + 1.5 * B, m + up, d * B / 4 * 0.6, 0.03 * g, -0.6)


def band(a, b, whis=1.0, pain=0.0, touch=0.0, drums=1.0, cut=2600):
    """The same shuffle all the way. pain: the buzzing string; touch: a rubbed bass and brushes."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k in (0, 4, 8, 11, 14):
            kick(t, (1.0 if k % 8 == 0 else 0.75) * drums)
        if k in (4, 12):
            clap(t, 0.3 * drums), snap(t, 0.5 * drums)
        shaker(t, (0.1, 0.05, 0.16, 0.07)[k % 4] * drums)
        if k % 4 == 2:
            hat(t, 0.1 * drums, 0.06)
        for p, m, d in LINE:
            if p == k:
                round_bass(t, root + 12 + m - (12 if root > 29 and m == 12 else 0), d * B / 4 * 0.95, 0.5, 2 if p in (3, 14) else 0)
        if k in (2, 6, 10, 14):
            keys(t, notes, B * 0.4, 0.08)
        if whis:
            tune(s, whis)
        if pain:
            strings(t, (67, 68)[s // 2 % 2] + 12 * (k % 4 == 0), B / 4 * 0.7, 0.085 * pain, cut)
            if k % 4 == 0:
                reese(t, root + 12, B * 0.8, 0.4 * pain, 900)
        if touch:
            x = tt(B / 2)
            if k % 2 == 0:
                put("fx", t, fade(flt(rnd.standard_normal(len(x)), "band", [500, 2200]) * np.sin(np.pi * x / (B / 2)) ** 2, 0.02, 0.02), 0.2 * touch, 0.5 * (-1) ** (k // 2))
            if k % 4 == 0:
                vox(t, notes[(k // 4) % 4], B * 0.85, 0.09 * touch, "u", "o", -0.2, 1)


scene(0, 0.5, lambda a, b: band(a, b))
scene(0.5, 1.5, lambda a, b: band(a, b, 0.6, 0.6))
scene(1.5, 4, lambda a, b: band(a, b, 0, 1.0))
scene(4, 7, lambda a, b: band(a, b, 0.25, 1.15, 0, 1.05, 3600))
scene(7, 8.5, lambda a, b: band(a, b, 0.5, 0.6, 0.8))
scene(8.5, 11.25, lambda a, b: band(a, b, 0.75, 0.75, 1.2, 1.05, 3000))
scene(11.25, 13, lambda a, b: band(a, b, 1.0, 0.25, 1.0, 1.0, 700))
scene(13, 16, lambda a, b: band(a, b, 1.15, 0, 0.7, 1.05), lead=0.25)
scene(16, 17, lambda a, b: band(a, b), 2.0)
at = lambda b: b * BAR
boom(0.94, 0.9), snare(0.94, 0.7), lubdub(0.98, 0.9)  # the knee meets the table
riser(at(3), BAR, 0.3), boom(at(4), 0.4), riser(at(10.25), BAR, 0.45)
D = at(11.25) + 0.12  # the door
kick(D, 1.1), boom(D, 0.75), snare(D, 0.45)
for i, m in enumerate((79, 83, 86, 91)):
    whistle(D + 0.06 * i, m, 0.5, 0.07, 0.4 * (-1) ** i)
pad(at(11.25), 4.75 * BAR, (55, 59, 62), 0.012, 1800)
sweep(curve((0, 12000), (17, 12000)), "synth")
ride(curve((0, 0.9), (4, 0.94), (7, 0.9), (11, 0.96), (11.4, 1.04), (13, 0.95), (17, 0.9)), "kick", "synth", "bass")
LEVEL = dict(kick=0.62, bass=1.35, synth=1.6, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    boom(L, 0.4)
    for i, m in enumerate((74, 78, 81, 84)):
        whistle(S0 + i * B / 2, m, B * 0.4, 0.13)
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 4):
            kick(t, 0.9), keys(t, CH[3][1], B * 0.5, 0.08), round_bass(t, 38, B * 0.8, 0.5)
        if k == 4:
            clap(t, 0.3), snap(t, 0.5)
        shaker(t, (0.1, 0.05, 0.16, 0.07)[k % 4])
    for k in bus:
        bus[k] *= LEVEL[k]


master(sys.argv[1], ducking(range(BARS * 4), lambda s: 0.36))
