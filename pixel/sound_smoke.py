"""Soundtrack for the nicotine short: smoky half-time trip-hop in C minor. Lazy drums, a round bass, electric piano, a low sung hook. It tightens every time he needs another one, and when the clot lands one side of the sound goes dead."""
import sys

import numpy as np

import synth
from synth import B, SR, climb, tumble, strings, scene, dirt, double, curve, ride, seasick, sweep, balance, boom, bus, clap, ducking, fade, flt, hat, hz, keys, kick, lubdub, master, pad, put, reese, riser, roll, round_bass, saw, shaker, snap, snare, sub, tt, vox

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
# One slow round of four chords, two bars each, and one drum pattern all the way. The last round holds its final chord one bar less, so that it falls back into the roof.
PLACE = [b % 8 for b in range(24)] + [0, 1, 2, 3, 4, 5, 7] + [0, 1]
drums = curve((0, 1), (6, 0.95), (9, 1.05), (12, 0.8), (14, 0.9), (22, 1.1), (24, 1.1), (27, 0.95), (28.5, 0.6), (30, 0.6), (31, 1), (33, 1))
hook = curve((0, 1), (3.5, 0.9), (5.5, 0.5), (8, 0.8), (9, 1.1), (11, 0.7), (12, 1), (13.5, 0.9), (16, 0.4), (17, 0.7), (20, 0.5), (22, 0.3), (25, 0.55), (27, 0.35), (29, 0.4), (31, 1), (33, 1))
busy = curve((0, 0), (4.5, 0.2), (7, 0.8), (10, 1), (12, 0.3), (14, 0.7), (17, 1), (24, 1), (26, 0.3), (28, 0), (33, 0))
dark = curve((0, 0), (13.5, 0), (16.5, 0.45), (20, 0.6), (22.5, 1), (24.5, 0.9), (26.5, 0.8), (28.5, 0.25), (30.5, 0), (33, 0))
for s in range(33 * 16):
    b, k, t = s / 16, s % 16, sw(s)
    if 13.5 <= b < 31:  # from the first craving to the rain every part has its own sound, written out below
        continue
    q = PLACE[s // 16] * 16 + k
    h, d, u, x = q % 32, drums(b), busy(b), dark(b)
    root, notes = CH[q // 32]
    if h in (0, 6, 10, 19, 22):
        kick(t, (1.0 if h in (0, 10) else 0.75) * d)
    elif h in (13, 28) and u > 0.1:
        kick(t, 0.75 * u * d)
    elif k % 4 == 0 and x > 0.3 and h not in (8, 24):
        kick(t, 0.7 * x * d)
    if h in (8, 24):
        snare(t, 0.5 * d), snap(t, 0.5 * d)
    if h in (15, 30, 31):
        snare(t, 0.09 * d)
    if h % 2 == 0:
        hat(t, (0.15, 0.08)[(h // 2) % 2] * d, 0.09 if h in (14, 26) else 0.04)
    else:
        shaker(t, 0.1 * u * d)
    for p, m, dd in LINE:
        if p == h:
            round_bass(t, root + m, dd * B / 4 * 0.95, 0.52, 2 if p in (10, 27) else 0)
            if x > 0.1:
                reese(t, root + m + (12 if root + m < 30 else 0), dd * B / 4 * 0.9, 0.42 * x, 400 + 700 * x)
    if h in (0, 7, 12, 20, 26):
        keys(t, notes, B * (1.7 if h in (0, 12) else 0.8), 0.08)
    if x > 0.2 and k % 4 == 2:  # the itch: a small cold note a semitone above the chord
        keys(t, (notes[3] + 1, notes[3] + 13), 0.16, 0.05 * x)
    for p, m, dd, v in HOOK:
        if p == q % 64:
            vox(t, m, dd * B / 4, 0.17 * hook(b), v, "o" if v != "o" else "a", 0.1)
            vox(t + 1.5 * B, m, dd * B / 4 * 0.7, 0.035 * hook(b), v, None, 0.7 * (-1) ** p)
# 13.5-24.5: twenty years, one long climb. Each picture has its own band; a line of strings that only ever goes up, and a heart that keeps getting closer, tie them together.
here = lambda s: (PLACE[s // 16] * 16 + s % 16,) + CH[(PLACE[s // 16] * 16 + s % 16) // 32]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
RISE = (60, 62, 65, 67, 70, 72, 75, 77, 80, 83, 86, 86)  # one note of the chord for every bar from 13 on


def tune(s, g, up=0, long=1.0, scoop=1.5, to=None):
    q = here(s)[0]
    for p, m, dd, v in HOOK:
        if p == q % 64:
            vox(sw(s), m + up, dd * B / 4 * long, 0.17 * g, v, to or ("o" if v != "o" else "a"), 0.1, scoop)


def wanting(a, b):
    """More receptors, more hunger: the roof again with an itch in it."""
    for s in steps(a, b):
        q, root, notes = here(s)
        h, k, t = q % 32, s % 16, sw(s)
        if h in (0, 6, 10, 19, 22, 28):
            kick(t, 0.95 if h in (0, 10) else 0.72)
        if h in (8, 24):
            snare(t, 0.48), snap(t, 0.5)
        hat(t, 0.14 if k % 2 == 0 else 0.07)
        for p, m, dd in LINE:
            if p == h:
                round_bass(t, root + m, dd * B / 4 * 0.95, 0.52, 2)
        if h in (0, 7, 12, 20, 26):
            keys(t, notes, B * 0.8, 0.075)
        if k % 4 == 2:
            keys(t, (notes[3] + 13,), 0.16, 0.05)
        tune(s, 0.8)


def craving(a, b):
    """Nothing but the want: a clock, two notes that rub, a heart."""
    for s in steps(a, b):
        q, root, notes = here(s)
        k, t = s % 16, sw(s)
        hat(t, 0.17 if k % 2 == 0 else 0.08)
        if k % 8 == 0:
            kick(t, 0.95), snap(t + B, 0.45)
        if k % 4 == 0:
            round_bass(t, root + (12 if root < 32 else 0) + (k % 8 == 4), B * 0.9, 0.5), reese(t, root + (12 if root < 32 else 0) + (k % 8 == 4), B * 0.9, 0.3, 500)
        if k % 4 == 2:
            keys(t, (notes[2], notes[2] + 1, notes[2] + 6), 0.2, 0.085)
        tune(s, 0.6, -12, 1.3, 2.5, "u")
        if s >= b * 16 - 8 and k % 2 == 0:
            snare(t, 0.2 + 0.03 * (k % 8))


def years(a, b):
    """A year, ten, twenty: a lighter, a breath, and more of everything each time."""
    for s in steps(a, b):
        i, k, t = (s - int(a * 16)) // 8, (s - int(a * 16)) % 8, sw(s)
        q, root, notes = here(s)
        p = i / 5
        low = root + (12 if root < 32 else 0)
        if k in (0, 3) or i > 1 and k == 6 or i > 3 and k % 2 == 0:
            kick(t, 1.0 if k == 0 else 0.75)
        if k == 4 or i > 2 and k == 7:
            snare(t, 0.42 + 0.12 * p), snap(t, 0.4), clap(t, 0.2 * p)
        hat(t, 0.11 + 0.07 * p)
        if k % 2 == 0:
            round_bass(t, low, B * 0.45, 0.45), reese(t, low, B * 0.45, 0.2 + 0.35 * p, 480 + 600 * p)
        if k == 0:
            boom(t, 0.25 + 0.06 * i), keys(t, notes, 1.7 * B, 0.08)
        if k % 4 == 2:
            keys(t, (notes[3] + 1, notes[3] + 13), 0.16, 0.05 + 0.02 * p)
        tune(s, 1.0 - 0.25 * p, 0, 1 + 0.3 * p, 1.5 + 2 * p)


def badblood(a, b):
    """Thick blood: half the speed, twice the weight."""
    for s in steps(a, b):
        q, root, notes = here(s)
        k, t = s % 16, sw(s)
        if k in (0, 3, 8, 11):
            kick(t, 1.05)
        if k in (4, 12):
            snare(t, 0.5), clap(t, 0.25)
        hat(t, 0.16 if k % 2 == 0 else 0.1)
        if k % 4 == 0:
            reese(t, root + 12 + (k == 12), B * 0.95, 0.62, 800 + 300 * (s / 16 - a))
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.075)
        tune(s, 0.7, -12, 1.4, 3.5, "u"), tune(s, 0.4, 0, 1.2, 3)


def rupture(a, b):
    """The plaque swells, gives, and the clot grows: the bass keeps shifting its weight, the feet double when it bursts."""
    for s in steps(a, b):
        q, root, notes = here(s)
        k, t, p = s % 16, s * B / 4, (s / 16 - a) / (b - a)
        burst = s >= 22.5 * 16
        if k % 4 == 0 or burst and k % 2 == 0 or not burst and k == 14:
            kick(t, 1.05 if k % 4 == 0 else 0.75)
        if k % 8 == 4:
            snare(t, 0.55), clap(t, 0.25 + 0.15 * p)
        hat(t, 0.15 + 0.05 * p)
        if k % 2 == 0:
            reese(t, root + (12 if root < 30 else 0) + (0, 0, 1, 0, 3, 0, 4, 1)[k // 2], B * 0.46, 0.62 + 0.06 * p, 700 + 900 * p)
        if k % 8 == 0:
            keys(t, notes, 1.6 * B, 0.06)
        tune(s, 0.7, 0, 1.3, 3)


scene(13.5, 15.5, wanting), scene(15.5, 17, craving, lead=0.25), scene(17, 20, years), scene(20, 21.5, badblood, lead=0.5), scene(21.5, 24.5, rupture)
for s in steps(13.5, 24.5):  # the line that only goes up
    p, t = (s / 16 - 13.5) / 11, s * B / 4
    m = RISE[s // 16 - 13]
    if s % 16 == 0 or s == int(13.5 * 16):
        strings(t, m, (BAR if s % 16 == 0 else BAR / 2) * 0.97, 0.02 + 0.05 * p, 1600 + 2600 * p)
    if p > 0.32 and s % 2 == 0 or p > 0.72:
        strings(t, m + (s % 4 == 2) * (p > 0.72), B / 4 * 0.6, 0.02 + 0.04 * p, 2000 + 4000 * p)
# 24-24.5: half a bar on G that leans into what follows
def lean(b0):
    for k in range(8):
        t = b0 * BAR + sw(k)
        if k in (0, 3, 6):
            kick(t, 0.95), round_bass(t, (31, 0, 0, 34, 0, 0, 35, 0)[k], B * 0.7, 0.52)
        if k in (4, 6, 7):
            snare(t, 0.3 + 0.05 * k), snap(t, 0.3)
        hat(t, 0.1 + 0.01 * k)
    keys(b0 * BAR, CH[3][1], 1.8 * B, 0.08)


def sing(a, b, g, up=0, slur=0.0, first=0):
    for i, (p, m, dd, v) in enumerate(HOOK):
        if first <= p < first + (b - a) * 16:
            t = a * BAR + sw(p - first)
            vox(t, m + up - slur * i, dd * B / 4 * (1 + slur), 0.17 * g, "u" if slur and i > 3 else v, "o" if v != "o" else "a", 0.1)


# 24.5-26.5: the words come out wrong, and the bass climbs a step at a time to G
climb(24.5 * BAR, 8, (36, 37, 39, 31), ((60, 63, 67, 70), (61, 65, 68, 72), (63, 67, 70, 74), (59, 65, 68, 74)), 0.9)
sing(24.5, 26.5, 0.8, 0, 0.12)
for q in range(98, 106):  # the feet do not let go while it climbs
    kick((q + 0.5) * B, 0.7), clap((q + (q % 2 == 0) * 0) * B, 0.25 if q % 2 else 0)
# 26.5-28: the stroke, in the home key, everything at once
RIFF = (36, 36, 39, 36, 41, 36, 42, 43)
for s in range(int(26.5 * 16), 28 * 16):
    k = (s - 8) % 16
    t = s * B / 4
    if k in (0, 3, 6, 8, 11, 14):
        kick(t, 1.12)
    if k in (4, 12):
        snare(t, 0.62), clap(t, 0.4)
    hat(t, 0.2)
    if k % 2 == 0:
        reese(t, RIFF[k // 2], B * 0.46, 0.62, 1100 + 900 * (k % 4 == 0)), sub(t, RIFF[k // 2] - 12, B * 0.45, 0.3)
    strings(t, (84, 87, 91, 90)[s % 4], B / 4 * 0.6, 0.055, 6000)
    if k % 8 == 0:
        strings(t, 72, 2 * B * 0.95, 0.07, 3600), strings(t, (79, 78)[k // 8], 2 * B * 0.95, 0.06, 3600)
boom(26.5 * BAR, 1.0), sing(26.5, 28, 0.9, 12)
tumble(28 * BAR, (87, 84, 82, 80, 79, 75, 74, 71), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.06, 4200), reese(t, 31, B / 4 * 0.9, 0.42, 900)))
# 28.5-30.5: rain: the same tune, low and slow, and it finishes its line; 30.5-31 leans back into the roof
for i, (bar, root, notes) in enumerate(((28.5, 36, CH[0][1]), (29, 32, CH[1][1]), (29.5, 29, CH[2][1]), (30, 31, CH[3][1]))):
    t = bar * BAR
    kick(t, 0.75), snare(t + B, 0.22), snap(t + B, 0.3), round_bass(t, root, 1.8 * B, 0.5), keys(t, notes, 1.8 * B, 0.08)
    for k in range(0, 8, 2):
        hat(t + sw(k), 0.07 + 0.01 * i)
sing(28.5, 30.5, 0.6, -12, 0, 32)
lean(30.5)
# what happens on top
at = lambda b: b * BAR
spark(0.25), spark(at(31) + 0.25)
breath(at(2) + 0.4, 1.3, 0.2), breath(at(2) + 1.95, 0.9, 0.2, True), breath(at(12) + 0.2, 1.2, 0.15, True)
for i in range(9):  # molecules clicking in, on the beat
    x = tt(0.3)
    put("synth", at(7.25) + i * B / 2, fade(np.sin(2 * np.pi * hz((72, 75, 79, 82, 84, 87, 91, 94, 96)[i]) * x) * np.exp(-x * 12)), 0.1, 0.5 * (-1) ** i)
for i in range(3):  # a year, ten, twenty
    spark(at(17 + i) + 0.05), breath(at(17 + i) + 0.25, 0.6, 0.16)
riser(at(8), BAR, 0.4), boom(at(9), 0.6), riser(at(21.5), BAR, 0.7), boom(at(22.5), 0.7), boom(at(28.5), 0.8)
for q in range(54, 124):  # a heart, further off or nearer, from the first craving to the fall
    lubdub(q * B, 0.6 * float(curve((13.5, 0.05), (15.6, 0.6), (17, 0.35), (20, 0.8), (24, 1), (26.5, 1), (28, 0.5), (28.6, 0.9), (31, 0.15))(q / 4)))
pad(at(9), 3 * BAR, (68, 72, 75), 0.014, 2400), pad(at(22), 6.5 * BAR, (48, 55, 60), 0.018, 800)
n = tt(2.8 * BAR)
put("fx", at(28.3), fade(flt(rnd.standard_normal(len(n)), "band", [900, 5200]), 0.6, 0.6), 0.045)  # rain
sweep(curve((0, 11000), (13.5, 11000), (15.4, 5000), (17, 3800), (20, 6000), (21.5, 6500), (24.5, 8000), (26.3, 9000), (26.5, 16000), (28.2, 15000), (28.7, 1800), (29.8, 1800), (31, 11000), (33, 11000)), "synth", "bass")
seasick(curve((0, 0), (9, 0), (11, 0.15), (12, 0), (14, 0), (17, 0.2), (20, 0.35), (24.5, 0.5), (26.5, 0.7), (28.2, 0.7), (29, 0.3), (30.8, 0), (33, 0)), "synth", "bass")
double(curve((0, 0), (15, 0), (17, 0.1), (20, 0.3), (24.5, 0.45), (26.3, 0.55), (26.5, 0.85), (28.2, 0.85), (29, 0.4), (31, 0), (33, 0)), "synth")
dirt(curve((0, 0), (13.5, 0), (17, 0.12), (20, 0.32), (24.5, 0.55), (26.3, 0.65), (26.5, 1), (28.4, 0.95), (28.8, 0.05), (33, 0)), "synth", "bass")
ride(curve((0, 0.84), (13.5, 0.82), (17, 0.76), (18.5, 0.6), (19.9, 0.52), (20.2, 0.76), (21.5, 0.74), (22.6, 0.58), (24.4, 0.6), (24.7, 0.74), (26.3, 0.78), (26.5, 1.16), (28.4, 1.16), (28.8, 0.98), (33, 0.84)), "kick", "synth", "bass")
left = curve((0, 1), (26.5, 1), (28.3, 0.7), (28.8, 0.35), (30, 0.35), (31, 1), (33, 1))(np.arange(synth.N) / SR / BAR)
for name in ("synth", "fx"):  # one side of the sound goes quiet, slowly
    bus[name][:, 0] *= left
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



master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.38))
