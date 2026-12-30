"""Soundtrack for the New Year's Eve alcohol short: a disco house party that goes out of tune with her, loses midnight, comes back every night a little faster and darker, and breaks. A minor."""
import sys

import numpy as np

import synth
from synth import JERSEY, climb, tumble, strings, curve, ride, seasick, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 39
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 57)
rnd = synth.rnd
def bell(t0, m, g, pan=0.0):
    x = tt(1.4)
    f = hz(m)
    put("synth", t0, fade((np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x * 5) + 0.25 * np.sin(2 * np.pi * 5.4 * f * x) * np.exp(-x * 12)) * np.exp(-x * 2.6), 0.001, 0.1), g, pan)


def fizz(t0, n=26, d=1.2, g=0.05):
    for _ in range(n):
        x = tt(0.03)
        put("fx", t0 + d * rnd.random(), np.sin(2 * np.pi * rnd.uniform(3000, 7500) * x) * np.exp(-x * 150), g * rnd.uniform(0.5, 1.4), rnd.uniform(-0.7, 0.7))


def cheer(t0, d, g):
    x = tt(d)
    e = np.minimum(1, x * 5) * np.minimum(1, (d - x) * 1.5)
    n = sum(flt(rnd.standard_normal(len(x)), "band", [f, f * 1.35]) * (0.7 + 0.3 * np.sin(2 * np.pi * r * x + f)) for f, r in ((700, 3.1), (1100, 4.3), (1900, 5.7)))
    put("fx", t0, fade(n * e, 0.05, 0.2), g)


def crack(t0, g):
    """A firework: the thump, then the sparks."""
    x = tt(0.5)
    put("fx", t0, fade(np.sin(2 * np.pi * np.cumsum(40 + 90 * np.exp(-x * 18)) / SR) * np.exp(-x * 8)), g)
    for _ in range(22):
        c = tt(0.03)
        put("fx", t0 + 0.12 + 0.6 * rnd.random(), flt(rnd.standard_normal(len(c)), "high", 2500) * np.exp(-c * 170), g * 0.35, rnd.uniform(-0.8, 0.8))


# The good part of the night: a warm bounce with a sung hook. Fmaj9 G6 Em7 Am9, one bar each.
VIBE = [(29, (57, 60, 64, 67)), (31, (57, 59, 62, 64)), (28, (55, 59, 62, 67)), (33, (55, 60, 64, 71))]
HOOK = [(0, 72, 2, "o"), (3, 76, 2, "a"), (6, 74, 1, "o"), (8, 72, 3, "a"), (14, 69, 2, "u"), (16, 71, 2, "o"), (19, 74, 2, "a"), (22, 71, 1, "o"), (24, 67, 5, "a"),
        (32, 71, 2, "o"), (35, 74, 2, "a"), (38, 76, 1, "e"), (40, 79, 3, "a"), (46, 76, 2, "o"), (48, 76, 3, "a"), (52, 74, 2, "o"), (55, 72, 5, "a"), (62, 69, 2, "u")]
BASSLINE = ((0, 0, 3), (4, 0, 2), (8, 0, 2), (11, 12, 1), (12, 7, 1), (14, 0, 2))


# One round of four chords, one bounce and one sung hook all the way. The last round holds its final chord a bar longer.
PLACE = [b % 4 for b in range(36)] + [3] + [0, 1]
drums = curve((0, 1), (4.5, 0.9), (6, 1), (8.7, 0.7), (11, 0.85), (13, 1), (16.5, 0.8), (18, 0.95), (19.5, 1.15), (21, 0.6), (22.5, 0.75), (24.5, 1), (30, 1.15), (36, 0.6), (37, 1), (39, 1))
hook = curve((0, 1), (3, 0.95), (4.4, 0.5), (5.7, 1.1), (8.5, 0.8), (10, 0.8), (12.5, 0.9), (15, 0.75), (17.5, 0.45), (19.5, 1.1), (20.8, 0.6), (23, 0.4), (24.7, 0.9), (29, 0.8), (31, 0.45), (33, 0.6), (35.3, 0.7), (36.3, 0.35), (37, 1), (39, 1))
glitter = curve((0, 0), (3, 0.3), (4.2, 1.4), (6, 1), (9, 1.2), (12, 0.6), (16.5, 1.4), (18, 0.8), (21, 0.8), (24, 0.3), (27, 0), (39, 0))
storm = curve((0, 0), (12, 0), (15, 0.25), (17, 0.1), (21, 0.2), (24, 0.15), (27, 0.5), (29.9, 0.9), (30, 0), (39, 0))
for s in range(39 * 16):
    b, k, bar, t = s / 16, s % 16, s // 16, s * B / 4 + (0.016 if s % 2 else 0)
    if 30 <= bar < 36:  # the liver, the way up and the storm are written out below
        continue
    q = PLACE[bar] * 16 + k
    d, x, h = drums(b), storm(b), hook(b)
    root, notes = VIBE[PLACE[bar]]
    if k in JERSEY:
        kick(t, (1.0, 0, 0, 0, 1.0, 0, 0, 0, 0.95, 0, 0, 0.8, 0, 0, 0.85)[k] * d)
    elif k == 12 or k == 6 and x > 0.5:
        kick(t, 0.8 * x * d)
    if k in (4, 12):
        snap(t, 0.55 * d), clap(t, 0.2 * d), snare(t, 0.4 * x * d)
    shaker(t, (0.1, 0.05, 0.16, 0.06)[k % 4] * d)
    if k % 4 == 2:
        hat(t, 0.1 * d, 0.07)
    for p, m, dd in BASSLINE:
        if p == k:
            round_bass(t, root + 12 + m, dd * B / 4 * 0.96, 0.5, 2 if p in (11, 14) else 0)
            if x > 0.05:
                reese(t, root + 12 + m, dd * B / 4 * 0.9, 0.5 * x, 450 + 1300 * x)
    if k in (0, 3, 6, 10, 13):
        keys(t, notes, B * (0.9 if k in (0, 10) else 0.45), 0.075)
    if glitter(b) > 0.05 and k % 2 == 0:
        bell(t, notes[(q // 2) % 4] + 24, 0.03 * glitter(b), 0.6 * (-1) ** (q // 2))
    if x > 0.55:  # everything the brake used to hold: strings that will not sit still, in the chord of the bar
        strings(t, (notes[3] + 12, notes[3] + 11, notes[2] + 24, notes[0] + 24)[s % 4], B / 4 * 0.6, 0.07 * (x - 0.5), 5500)
    for p, m, dd, v in HOOK:
        if p == q:
            vox(t, m, dd * B / 4 * 0.98, 0.17 * h, v, "a" if v != "a" else "o", 0.12)
            vox(t + 1.5 * B, m, dd * B / 4 * 0.6, 0.035 * h, v, None, 0.7 * (-1) ** p)
            if 5.5 <= b < 8.5 or 19.5 <= b < 20.5:  # a third above, quieter
                vox(t, m + (4 if m % 12 in (0, 5, 7) else 3), dd * B / 4 * 0.95, 0.06, v, None, -0.5)
# 30-32: the liver: the same tune at half time, heavy, two bars to a chord change that leads on
def sing(a, b, q0, g, up=0, dirt=0.0):
    """The hook from bar a to bar b, starting at sixteenth q0 of its four bars."""
    for p, m, dd, v in HOOK:
        if q0 <= p < q0 + (b - a) * 16:
            t = a * BAR + (p - q0) * B / 4
            vox(t, m + up, dd * B / 4 * 0.98, 0.17 * g, v, "a" if v != "a" else "o", 0.12)
            if dirt:
                strings(t, m + 12, dd * B / 4 * 0.9, 0.05 * dirt, 4200)


for bar, (root, notes) in ((30, VIBE[2]), (31, VIBE[3])):
    for k in range(16):
        t = (bar * 16 + k) * B / 4
        if k in (0, 10) or bar == 31 and k in (6, 14):
            kick(t, 1.1)
        if k == 8:
            snare(t, 0.6), clap(t, 0.25)
        hat(t, (0.1, 0.04, 0.12, 0.05)[k % 4] * (1 + 0.5 * (bar == 31)))
        if k in (0, 6, 10, 14):
            round_bass(t, root + 12, B * 0.9, 0.5), reese(t, root + (12 if root < 30 else 0), B * 0.9, 0.5 + 0.1 * (bar == 31), 600 + 300 * (bar - 30))
        if k in (0, 8):
            keys(t, notes, 1.8 * B, 0.085)
sing(30, 32, 32, 0.8)
# 32-34: the way up: F, G, and a bass that climbs into E
climb(32 * BAR, 8, (29, 29, 31, 32), ((57, 60, 65, 69), (57, 60, 65, 72), (59, 62, 67, 74), (59, 62, 68, 74)))
sing(32, 34, 0, 1.0, 0, 0.8)
# 34-35.5: the storm, everything the brake used to hold, over E: it wants to go home to A
RAGE = (28, 28, 29, 28, 31, 28, 34, 33)
for s in range(34 * 16, int(35.5 * 16)):
    t, k = s * B / 4, s % 16
    if k % 4 in (0, 3) or k % 8 == 6:
        kick(t, 1.12)
    if k % 8 == 4:
        snare(t, 0.6), clap(t, 0.4)
    if k % 2 == 0:
        reese(t, RAGE[k // 2], B * 0.46, 0.68, 1100 + 900 * (k % 4 == 0))
        reese(t, RAGE[k // 2] + 12, B * 0.46, 0.22, 2400)
    strings(t, (88, 87, 91, 82)[s % 4], B / 4 * 0.6, 0.062, 6500)
    if k % 8 == 0:
        strings(t, 76 + (k // 8), 2 * B * 0.95, 0.07, 3800), strings(t, 80 - (k // 8), 2 * B * 0.95, 0.06, 3800)
    hat(t, 0.22)
sing(34, 35.5, 0, 0.9, 4, 0.0)
# 35.5-36: down the stairs, and home
tumble(35.5 * BAR, (88, 86, 84, 83, 81, 80, 77, 76), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.07, 4500), reese(t, 28, B / 4 * 0.9, 0.5, 900)))
boom(36 * BAR, 0.9), sub(36 * BAR, 33, 3 * B, 0.5)
# what happens on top
at = lambda b: b * BAR
fizz(0.3, 14, 2.0, 0.035), fizz(at(2) + 0.4, 40, 1.8, 0.06), fizz(at(24.5) + 0.3, 30, 1.2, 0.06), fizz(at(37) + 0.3, 14, 2.0, 0.035)
for i in range(3):  # down it goes
    x = tt(0.09)
    put("fx", at(2) + 1.0 + 0.42 * i, fade(np.sin(2 * np.pi * np.cumsum(260 + 180 * x / 0.09) / SR) * np.sin(np.pi * x / 0.09)), 0.3)
pad(at(5.5), 3 * BAR, (69, 72, 76), 0.014, 2400), cheer(at(7), 2.4, 0.04)
for i in range(9):
    x = tt(0.22)
    put("fx", at(9) + i * B / 2, np.sin(2 * np.pi * np.cumsum(520 - 26 * i - 500 * x) / SR) * np.exp(-x * 14), 0.12, 0.5 * (-1) ** i)
riser(at(4.5), BAR, 0.4), boom(at(5.5), 0.6), riser(at(17), BAR, 0.6)
for i in range(3):  # three, two, one
    bell(at(18 + i / 2), 69 + 2 * i, 0.34), bell(at(18 + i / 2), 57 + 2 * i, 0.24), boom(at(18 + i / 2), 0.35)
roll(at(18.5), 4, 0.5)
M = at(19.5)
boom(M, 0.8), cheer(M - 0.1, 3.0, 0.1)
for i, m in enumerate((72, 76, 79, 84)):
    bell(M + i * 0.06, m, 0.26, 0.4 * (-1) ** i)
for i in range(9):
    crack(M + 0.1 + i * 0.31, 0.3 - 0.02 * i)
for i in range(6):  # the liver's drops
    x = tt(0.24)
    put("fx", at(25.5) + i * B / 2, fade(np.sin(2 * np.pi * np.cumsum(620 - 60 * i - 700 * x) / SR) * np.exp(-x * 12)), 0.2, 0.5 * (-1) ** i)
for q in range(91, 98):
    lubdub(q * B, 0.5)
for q in range(144, 148):
    lubdub(q * B, 0.55 - 0.1 * (q - 144))
boom(at(21.5), 0.5), boom(at(24.5), 0.5), riser(at(26), BAR, 0.5), boom(at(27), 0.6), boom(at(30), 0.7), boom(at(34), 1.1)
G = at(35.5) + 0.42
for i in range(30):  # the glass
    x = tt(0.5)
    put("fx", G + 0.25 * rnd.random() ** 2, fade(np.sin(2 * np.pi * rnd.uniform(2500, 8500) * x) * np.exp(-x * rnd.uniform(12, 40)), 0.001, 0.05), 0.08, rnd.uniform(-0.7, 0.7))
riser(at(36.25), 0.75 * BAR, 0.5)
# midnight sinks out of memory and comes back up; the fall does the same, faster
sweep(curve((0, 11000), (8, 11000), (9.5, 5000), (12, 11000), (16.5, 5500), (19.3, 11000), (20, 9000), (21.2, 1200), (22.5, 3000), (24.5, 9000), (30, 11000), (32, 9000), (33.8, 15000), (35.6, 15000), (36.2, 2200), (37, 11000), (39, 11000)), "synth", "bass")
seasick(curve((0, 0), (10.5, 0), (15, 0.5), (17.5, 0.3), (19.5, 0.1), (21, 0.4), (24.5, 0.05), (30, 0.15), (32, 0.1), (34, 0.35), (35.5, 0.5), (36, 0), (39, 0)), "synth")
ride(curve((0, 1), (17, 0.95), (19.5, 0.9), (21.5, 0.92), (24.5, 0.95), (32, 0.95), (34, 1), (35.5, 1), (36.2, 1), (39, 1)), "kick", "synth", "bass", "fx")
LEVEL = dict(kick=0.62, bass=1.25, synth=1.7, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    """Two glasses touch, two beats of the groove."""
    bell(L, 93, 0.22, -0.3), bell(L + 0.05, 98, 0.16, 0.3), riser(L - 0.6, 0.6, 1.0), boom(L, 0.6), fizz(L, 24, 0.9)
    root, notes = VIBE[3]
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 3, 6):
            kick(t, 0.9), keys(t, notes, B * 0.6, 0.075)
        if k == 4:
            snap(t, 0.55), clap(t, 0.2)
        shaker(t, (0.1, 0.05, 0.16, 0.06)[k % 4])
        if k in (0, 3, 6):
            round_bass(t, root + 12, B / 2 * 0.95, 0.5)
        if k in (4, 6):
            vox(t, (67, 69)[k // 6], B / 2 * 0.95, 0.17, "u", "a", 0.12)
    for k in bus:
        bus[k] *= LEVEL[k]


master(sys.argv[1], ducking(range(BARS * 4), lambda s: 0.42))
