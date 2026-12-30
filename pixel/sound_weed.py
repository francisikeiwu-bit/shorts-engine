"""Soundtrack for the magic brownie short: slow, fat, funky E dorian at half time, wah guitar and electric piano. It gets stoned with him, gets stuck on repeat, and then something else is playing."""
import sys

import numpy as np

import synth
from synth import balance, climb, tumble, strings, B, SR, curve, ride, seasick, sweep, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 35.5
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 420)
rnd = synth.rnd
CH = [(28, (55, 59, 62, 66)), (33, (55, 59, 61, 66))]  # Em9, A13


at = lambda s: s * B / 4 + (0.028 if s % 2 else 0)


def slap(t0, m, d, g, pop=False):
    x = tt(d)
    f = hz(m)
    o = synth.saw(f, x) * 0.6 + np.sin(2 * np.pi * f * x) + 0.5 * np.sign(np.sin(2 * np.pi * f * x))
    cut = flt(o, "low", 2600 if pop else 900) * np.exp(-x * (9 if pop else 4.5))
    env = flt(o, "band", [500, 1500]) * np.exp(-x * 16)
    put("bass", t0, fade(np.tanh(cut + 0.9 * env), 0.002, 0.02), g)


def rhodes(t0, notes, d, g):
    x = tt(d)
    trem = 1 + 0.28 * np.sin(2 * np.pi * 4.3 * x)
    for i, m in enumerate(notes):
        f = hz(m)
        o = np.sin(2 * np.pi * f * x + 1.3 * np.exp(-x * 5) * np.sin(2 * np.pi * f * x)) + 0.22 * np.sin(2 * np.pi * f * 7.02 * x) * np.exp(-x * 22)
        put("synth", t0 + 0.006 * i, fade(o * np.exp(-x * 1.7) * trem, 0.002, 0.06), g, 0.35 * (-1) ** i)


def wah(t0, notes, g, up=True, d=0.12):
    x = tt(d)
    k = x / d if up else 1 - x / d
    o = sum(synth.saw(hz(m + 12), x) for m in notes)
    y = flt(o, "band", [420, 900]) * (1 - k) + flt(o, "band", [1000, 2100]) * k
    put("synth", t0, fade(y * np.exp(-x * 12), 0.002, 0.02), g, -0.45)


def talk(t0, m, d, g):
    """Talk box lead."""
    x = tt(d)
    f = hz(m) * (1 + 0.008 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x * 5)) * (1 - 0.06 * np.exp(-x * 26))
    p = np.cumsum(f) / SR
    o = 2 * (p % 1) - 1
    v = 0.5 - 0.5 * np.cos(2 * np.pi * np.minimum(1, x / d * 1.4))
    y = flt(o, "band", [500, 850]) * (1 - v) + flt(o, "band", [850, 1300]) * v + 0.6 * flt(o, "band", [2200, 2900]) * v
    put("synth", t0, fade(y * np.minimum(1, x * 40), 0.005, 0.05), g, 0.1)


BASS = [(0, 0, 3), (4, 12, 1), (6, 10, 1), (7, 12, 1), (10, 0, 2), (12, 7, 1), (14, 10, 1), (15, 11, 1), (16, 0, 3), (20, 12, 1), (22, 10, 2), (26, 7, 1), (27, 9, 1), (28, 10, 2), (30, 9, 1), (31, 7, 1)]
LEAD = [(0, 71, 3), (4, 74, 2), (7, 76, 5), (14, 74, 1), (15, 71, 1), (16, 73, 4), (22, 71, 2), (24, 69, 2), (27, 66, 5)]


def crackle(a, b, g=0.05):
    for _ in range(int((b - a) * BAR * 9)):
        x = tt(0.004)
        put("fx", (a + (b - a) * rnd.random()) * BAR, rnd.standard_normal(len(x)) * np.exp(-x * 900), g * rnd.uniform(0.3, 1.6), rnd.uniform(-0.5, 0.5))


def twinkle(t0, n=10, g=0.06):
    for i in range(n):
        x = tt(0.5)
        f = hz((88, 90, 95, 97, 100)[i % 5] + 12 * (i > 6))
        put("synth", t0 + i * 0.055, fade(np.sin(2 * np.pi * f * x) * np.exp(-x * 9)), g, 0.6 * (-1) ** i)


def whisper(t0, d, g, pan):
    """Breath shaped like words."""
    x = tt(d)
    n = rnd.standard_normal(len(x))
    syl = np.clip(np.sin(2 * np.pi * rnd.uniform(3.2, 5) * x + rnd.random() * 6), 0, 1) ** 0.7
    m = 0.5 + 0.5 * np.sin(2 * np.pi * rnd.uniform(1.5, 3) * x + rnd.random() * 6)
    put("fx", t0, fade((flt(n, "band", [700, 1500]) * m + flt(n, "band", [2200, 4200]) * (1 - m) * 0.8) * syl * np.sin(np.pi * x / d), 0.03, 0.05), g, pan)


# One slow funk loop, two chords of two bars each, from the first bite to the first bite again. The last round holds its second chord a bar longer, and a half bar of pickup, the same one as under the title card, turns it back to the top.
PLACE = [b % 4 for b in range(32)] + [3]
drums = curve((0, 0.92), (6, 1), (9.5, 1.08), (14, 1), (16, 1), (21, 0.95), (24, 0.8), (26, 0.95), (30.5, 0.55), (32, 0.6), (33, 0.8), (33.5, 1), (36, 1))
lead = curve((0, 0.11), (3, 0.09), (5, 0.03), (7, 0.09), (9.5, 0.13), (12, 0.08), (13.5, 0.13), (16, 0.1), (20, 0.08), (24, 0.05), (27.5, 0.09), (30, 0.1), (32, 0.05), (33.5, 0.11), (36, 0.11))
wahs = curve((0, 0.6), (3, 1), (5, 0.6), (9.5, 1.2), (13.5, 1.3), (17, 0.7), (22, 0.4), (27, 0.3), (32, 0.3), (33.5, 0.7), (36, 0.7))
dark = curve((0, 0), (17, 0), (20, 0.35), (23.5, 0.5), (26, 0.7), (30.4, 0), (33, 0), (36, 0))


def bar_of(s, q, t):
    """One sixteenth of the loop: s where we are, q where that is in the four-bar round, t when it sounds."""
    b, h = s / 16, q % 32
    d, x = drums(b), dark(b)
    root, notes = CH[(q // 32) % 2]
    if h in (0, 7, 10, 18, 23, 26):
        kick(t, 1.15 * d)
    elif h in (4, 12, 20, 28) and x > 0.2:
        kick(t, 0.8 * x * d)
    if h in (8, 24):
        snare(t, 0.62 * d), clap(t, 0.32 * d)
    elif h in (5, 13, 21, 29, 31):
        snare(t, 0.1 * d)
    hat(t, (0.17, 0.05, 0.13, 0.08)[h % 4] * d, 0.12 if h in (14, 30) else 0.04)
    for p, m, dd in BASS:
        if p == h:
            slap(t, root + m, dd * B / 4 * 0.95, 0.55, m > 9)
            if x > 0.1:
                reese(t, root + m, dd * B / 4 * 0.9, 0.5 * x, 450 + 1100 * x)
    if h in (0, 11, 22):
        rhodes(t, notes, 1.1, 0.075)
    if h % 16 in (2, 3, 6, 8, 11, 12, 14, 15):
        wah(t, notes[1:], 0.05 * wahs(b), up=h % 2 == 0)
    if x > 0.25 and h % 8 == 6:  # sparks that should not mean anything
        y = tt(0.25)
        put("synth", t, np.sin(2 * np.pi * hz((83, 88, 90, 95)[h // 8]) * y) * np.exp(-y * 16), 0.12 * x, 0.7 * (-1) ** (h // 8))
    for p, m, dd in LEAD:
        if p == h:
            talk(t, m, dd * B / 4, float(lead(b)))
            if x > 0.4:  # the tune answers itself from the other side
                talk(t + B, m - 12, dd * B / 4, 0.05 * x)


for s in range(26 * 16):  # the psychosis and the quiet room are written out below
    bar_of(s, PLACE[s // 16] * 16 + s % 16, at(s))
for s in range(32):
    bar_of(int(33.5 * 16) + s, s, 33.5 * BAR + at(s))


def pickup(t0):
    """Half a bar that turns the loop round."""
    for k in range(8):
        t = t0 + at(k)
        hat(t, 0.13)
        if k in (0, 5):
            kick(t, 1.05)
        if k == 4:
            snare(t, 0.55)
        if k in (0, 3, 5, 6, 7):
            slap(t, (33, 0, 0, 45, 0, 43, 40, 39)[k], B / 4 * 0.95, 0.5)
        if k in (2, 3, 6):
            wah(t, (61, 64, 67), 0.05, k % 2 == 0)


pickup(33 * BAR), rhodes(33 * BAR, (57, 61, 64, 67), 0.9, 0.075)
# 26-27.5: the way up: A, B flat, B, a step at a time towards E
climb(26 * BAR, 6, (33, 34, 35), ((57, 61, 64, 67), (58, 62, 65, 70), (59, 63, 66, 69)), 0.95)
for p, m, dd in LEAD:
    if p < 24:
        talk(26 * BAR + at(p), m, dd * B / 4, 0.1)
# 27.5-30: psychosis, on E: his own tune, too high and answered from the other side
for s in range(int(27.5 * 16), 30 * 16):
    k, t, p = (s - 8) % 16, s * B / 4, (s / 16 - 27.5) / 2.5
    if k in (0, 3, 6, 8, 11, 14):
        kick(t, 1.08)
    if k in (4, 12):
        snare(t, 0.65), clap(t, 0.4)
    hat(t, 0.2)
    if k % 2 == 0:
        reese(t, (28, 28, 34, 28, 29, 28, 27, 35)[k // 2], B * 0.46, 0.62, 900 + 1300 * p)
        reese(t, (28, 28, 34, 28, 29, 28, 27, 35)[k // 2] + 12, B * 0.46, 0.25, 2400)
    strings(t, (88, 83, 89, 82)[s % 4], B / 4 * 0.6, 0.04 + 0.02 * p, 6000)
    if k % 8 == 0:
        strings(t, 76 + (k == 8), 2 * B * 0.95, 0.055, 3600), strings(t, 71 - (k == 8), 2 * B * 0.95, 0.05, 3600)
    for q, m, dd in LEAD:
        if q == (s - 440) % 32:
            talk(t, m + 12, dd * B / 4, 0.1), talk(t + B / 2, m, dd * B / 4, 0.07)
# 30-30.5: down the stairs into E, and a quiet room: the same funk, small, for one whole phrase
tumble(30 * BAR, (88, 86, 83, 81, 79, 76, 74, 71), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.06, 4200), reese(t, 35, B / 4 * 0.9, 0.45, 900)))
for s in range(40):
    bar_of(int(30.5 * 16) + s, s, 30.5 * BAR + at(s))
# what happens on top
ba = lambda b: b * BAR
crackle(0, 35.5), twinkle(0.3), twinkle(ba(2) + 0.5, 14, 0.08), twinkle(ba(5) + 0.9, 10, 0.06), twinkle(ba(16) + 0.4, 10, 0.06), twinkle(ba(33.5) + 0.3)
for i in range(6):  # down to the liver
    x = tt(0.2)
    put("fx", ba(3.5) + i * B, fade(np.sin(2 * np.pi * np.cumsum(520 - 50 * i - 500 * x) / SR) * np.exp(-x * 14)), 0.2, 0.4 * (-1) ** i)
for i in range(26):  # laughing
    x = tt(0.1)
    f = (300, 210, 260)[i % 3] * (1 - 0.03 * (i % 6))
    put("fx", ba(9.5) + 0.2 + 0.1 * i + 0.25 * (i // 6), fade(flt(synth.saw(f, x), "band", [700, 2400]) * np.sin(np.pi * x / 0.1)), 0.09, (-0.5, 0.4, 0)[i % 3])
for i in range(7):  # munching, on the beat
    x = tt(0.05)
    put("fx", ba(13.5) + (i + 0.5) * B / 2, flt(rnd.standard_normal(len(x)), "high", 1800) * np.exp(-x * 70), 0.2, 0.3)
riser(ba(5), BAR, 0.4), boom(ba(6), 0.7), boom(ba(9.5), 0.5), boom(ba(18.5), 0.4), riser(ba(21), BAR, 0.5), boom(ba(22), 0.6), boom(ba(27.5), 1.1), boom(ba(30.5), 0.8), boom(ba(33.5), 0.5)
for q in range(94, 132):
    lubdub(q * B, 0.55 * float(curve((23.5, 0.3), (25, 1), (31, 1), (33, 0.2))(q / 4)))
n = tt(4 * BAR)
put("fx", ba(23.5), fade(flt(rnd.standard_normal(len(n)), "band", [1800, 6000]) * np.sin(np.pi * n / n[-1]), 0.3, 0.3), 0.03, 0.3)  # television with nothing on
for i in range(38):  # voices, closer and closer, then gone
    whisper(ba(25.4) + i * 0.25, rnd.uniform(0.5, 1.0), 0.3 * float(curve((25.4, 0.3), (28, 1), (30, 1), (30.6, 0))((ba(25.4) + i * 0.25) / BAR)), 0.88 * (-1) ** i)
pad(ba(22), 8.5 * BAR, (40, 47, 52), 0.02, 900)
sweep(curve((0, 11000), (8, 11000), (9, 6000), (10, 11000), (13.8, 11000), (15.2, 3500), (16.5, 9000), (20, 5000), (24, 4000), (26, 7000), (27.4, 15000), (30.2, 15000), (30.8, 1600), (32, 2600), (33.5, 11000), (36, 11000)), "synth", "bass")
seasick(curve((0, 0), (6.5, 0), (10, 0.3), (14, 0.35), (17, 0.1), (24, 0.1), (26, 0.15), (30, 0.6), (30.6, 0.1), (33, 0), (36, 0)), "synth")
ride(curve((0, 0.92), (24, 0.9), (27.5, 0.95), (30.3, 0.95), (30.7, 0.92), (36, 0.92)), "synth", "bass")


def card(L, S0, C):
    """Sparkles, and the pickup into the groove."""
    twinkle(L, 9, 0.09), boom(L, 0.5), rhodes(L, (57, 61, 64, 67), 0.9, 0.08), pickup(S0)
    balance(**LEVEL)


LEVEL = dict(kick=0.62, bass=1.3, synth=1.75)
balance(**LEVEL)

master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.4))
