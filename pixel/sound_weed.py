"""Soundtrack for the magic brownie short: slow, fat, funky E dorian at half time, wah guitar and electric piano. It gets stoned with him, gets stuck on repeat, and then something else is playing."""
import sys

import numpy as np

import synth
from synth import balance, climb, tumble, strings, scene, dirt, double, vox, B, SR, curve, ride, seasick, sweep, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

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


for s in range(int(8.5 * 16)):  # once he is high every part has its own sound, written out below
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
# 8.5-26: every picture has its own band on the same two chords and the same tune. The high bends them, every week bends them further, and by the last night they are talking.
here = lambda s: (s % 32,) + CH[(s % 64) // 32]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))


def tune(s, g, up=0, long=1.0, echo=0.0):
    for p, m, dd in LEAD:
        if p == s % 32:
            talk(at(s), m + up, dd * B / 4 * long, g)
            for e in range(3 if echo else 0):  # the note goes on without him
                talk(at(s) + (e + 1) * 0.75 * B, m + up, dd * B / 4 * long, g * echo * 0.6 ** e)


def high(a, b, x0, x1, giggle=False):
    """Stoned: half the drums, twice the space. The bass melts from note to note, the guitar becomes one slow wave, and the tune echoes behind itself."""
    for s in steps(a, b):
        x = x0 + (x1 - x0) * (s / 16 - a) / (b - a)
        h, root, notes = here(s)
        t = at(s) + 0.035 * x * (s % 4 != 0)
        if h in (0, 10, 16, 26):
            kick(t, 1.05)
        if h in (8, 24):
            snare(t + 0.02 * x, 0.55), clap(t + 0.05 * x, 0.3)
        hat(t, (0.15, 0.04, 0.12, 0.06)[h % 4], 0.12 if h % 8 == 6 else 0.04)
        if h in (0, 6, 12, 16, 22, 28):
            slap(t, root + (0, 12, 7, 0, 10, 7)[(0, 6, 12, 16, 22, 28).index(h)], B * 1.4, 0.5), sub(t, root + (12 if root < 30 else 0), B * 1.4, 0.25 * x)
        if h % 8 == 0:
            rhodes(t, notes, 1.9 * B, 0.075), wah(t, notes[1:], 0.045 + 0.02 * x, up=h % 16 == 0, d=1.8 * B)
        if h % 8 == 4:
            wah(t, notes[1:], 0.04, up=False, d=0.9 * B)
        tune(s, 0.11, 0, 1.3, 0.5 * x)


def skips(a, b):
    """The memory skips: the same two beats again, and again, each time a little more worn."""
    n = int(a * 16)
    for s in steps(a, b):
        i, k = (s - n) // 8, (s - n) % 8
        h, root, notes = here(n + k)
        t = at(s)
        if k in (0, 3):
            kick(t, 1.05)
        if k == 4:
            snare(t, 0.55), clap(t, 0.3)
        hat(t, 0.13)
        if k in (0, 3, 6):
            slap(t, 28 + (0, 12, 10)[(0, 3, 6).index(k)], B * 0.6, 0.52)
        if k == 0:
            rhodes(t, CH[0][1], 1.6 * B, 0.085)
        if k in (1, 3, 4):
            talk(t, (71, 74, 76)[(1, 3, 4).index(k)] - 0.35 * i, B / 3, 0.12)
        if k == 7:
            x = tt(0.09)
            put("fx", t, rnd.standard_normal(len(x)) * np.exp(-x * 60), 0.09)


def worn(a, b, x, drums=1.0):
    """The funk again, with something growling underneath."""
    for s in steps(a, b):
        h, root, notes = here(s)
        t = at(s)
        if h in (0, 7, 10, 18, 23, 26):
            kick(t, 1.1 * drums)
        if h in (8, 24):
            snare(t, 0.6 * drums), clap(t, 0.32 * drums)
        elif h in (5, 13, 21, 29, 31):
            snare(t, 0.1 * drums)
        hat(t, (0.17, 0.05, 0.13, 0.08)[h % 4] * drums, 0.12 if h in (14, 30) else 0.04)
        for p, m, dd in BASS:
            if p == h:
                slap(t, root + m, dd * B / 4 * 0.95, 0.52, m > 9), reese(t, root + m, dd * B / 4 * 0.9, 0.5 * x, 420 + 600 * x)
        if h in (0, 11, 22):
            rhodes(t, notes, 1.1, 0.07)
        if h % 16 in (2, 3, 6, 11, 14):
            wah(t, notes[1:], 0.045 * (1 - 0.5 * x), up=h % 2 == 0)
        tune(s, 0.1, 0, 1 + 0.4 * x, 0.4 * x)


def weeks(a, b):
    """Weeks, months, years, half a bar each: more feet, more growl, and between the pictures the first voice."""
    n = int(a * 16)
    for s in steps(a, b):
        i, k = (s - n) // 8, (s - n) % 8
        h, root, notes = here(s)
        t, p = at(s), i / 5
        if k in (0, 5) or i > 1 and k == 3 or i > 3 and k % 2 == 0:
            kick(t, 1.1 if k == 0 else 0.75)
        if k == 4 or i > 2 and k == 7:
            snare(t, 0.5 + 0.1 * p), clap(t, 0.3)
        hat(t, 0.12 + 0.07 * p)
        if k in (0, 3, 5, 6):
            slap(t, root + (0, 12, 10, 7)[(0, 3, 5, 6).index(k)], B / 3, 0.5)
        if k % 2 == 0:
            reese(t, root + (12 if root < 30 else 0), B * 0.46, 0.15 + 0.4 * p, 420 + 600 * p)
        if k == 0:
            boom(t, 0.3 + 0.05 * i), rhodes(t, [m + (0, 0, 0, 1)[j] * (i > 2) for j, m in enumerate(notes)], 0.8, 0.075)
        tune(s, 0.1, 0, 1 + 0.5 * p, 0.6 * p)


def sparks(a, b):
    """Dopamine: everything lights up as if it meant something."""
    for s in steps(a, b):
        h, root, notes = here(s)
        t, p = at(s), (s / 16 - a) / (b - a)
        if h % 8 in (0, 3, 6):
            kick(t, 1.0)
        if h % 16 == 8:
            snare(t, 0.6), clap(t, 0.3)
        hat(t, 0.13 + 0.05 * (rnd.random() > 0.6))
        if h % 4 == 0:
            slap(t, root + (0, 1, 0, 6)[(h // 4) % 4], B * 0.8, 0.5), reese(t, root + (12 if root < 30 else 0) + (0, 1, 0, 6)[(h // 4) % 4], B * 0.8, 0.45, 700 + 300 * p)
        if h % 16 == 0:
            rhodes(t, notes, 1.8 * B, 0.07)
        if rnd.random() < 0.3 + 0.5 * p:
            y = tt(0.25)
            put("synth", t, np.sin(2 * np.pi * hz(rnd.choice([76, 83, 88, 90, 95])) * y) * np.exp(-y * 16), 0.12, rnd.uniform(-0.8, 0.8))
        tune(s, 0.09, 0, 1.4, 0.5)


def telly(a, b):
    """A dark room: his own tune through the wall, a heart, and a bass that will not settle."""
    for s in steps(a, b):
        h, root, notes = here(s)
        t, p = at(s), (s / 16 - a) / (b - a)
        if h % 4 == 0:
            kick(t, 0.75 + 0.2 * p), lubdub(t, 0.8)
            reese(t, root + (12 if root < 30 else 0) + (h % 8 == 4), B * 0.9, 0.5 + 0.1 * p, 420 + 500 * p)
        if h % 16 == 8:
            snare(t, 0.45 + 0.1 * p)
        hat(t, 0.08 + 0.06 * p)
        if h % 16 == 0:
            rhodes(t, [m - 12 for m in notes[1:]], 1.8 * B, 0.08)
        tune(s, 0.08, -12, 1.4, 0.7)


scene(8.5, 9.5, lambda a, b: high(a, b, 0.15, 0.45), lead=0.25), scene(9.5, 12, lambda a, b: high(a, b, 0.6, 0.9)), scene(12, 14.5, lambda a, b: high(a, b, 0.9, 1.0))
scene(14.5, 16, skips), scene(16, 17, lambda a, b: worn(a, b, 0.25)), scene(17, 18.5, lambda a, b: worn(a, b, 0.6, 0.95))
scene(18.5, 21.5, weeks), scene(21.5, 23.5, sparks), scene(23.5, 26, telly, lead=0.5)


def mutter(t0, g, pan, n=5, m=47):
    """Somebody talking, close, in no language: breath and a low voice together."""
    whisper(t0, 0.2 * n, g, pan)
    for i in range(n):
        x = tt(0.17)
        f = hz(m + (0, 1, -1, 0, -2, 1)[i % 6] + rnd.uniform(-0.4, 0.4)) * (1 - 0.05 * x / 0.17)
        o = 2 * (np.cumsum(f * np.ones(len(x))) / SR % 1) - 1
        lo, hi = ((700, 1150), (420, 900), (350, 1900), (500, 1500))[rnd.integers(4)]
        y = flt(o, "band", [lo * 0.85, lo * 1.15]) + 0.7 * flt(o, "band", [hi * 0.88, hi * 1.12])
        put("fx", t0 + i * 0.2 + rnd.uniform(0, 0.03), fade(y * np.sin(np.pi * x / 0.17) ** 0.6, 0.01, 0.03), g * 1.3, pan)


# The voices: one in the months, two in the years, a room full on the last night, one left over in the quiet.
for b0, g, pan, n, m in ((19.1, 0.12, 0.8, 3, 45), (20.1, 0.17, -0.8, 4, 49), (20.85, 0.22, 0.8, 4, 45), (21.35, 0.2, -0.85, 3, 50), (22.2, 0.24, 0.85, 4, 46), (23.1, 0.27, -0.85, 5, 50), (31.4, 0.2, 0.9, 4, 45)):
    mutter(b0 * BAR, g * (2.4 if b0 < 24 else 1.2), pan, n, m)
VOICES = curve((23.6, 0.42), (25.5, 0.6), (27.5, 0.72), (30, 0.85), (30.4, 0.2))
b0, i = 23.75, 0
while b0 < 30.1:  # closer and closer together
    mutter(b0 * BAR, float(VOICES(b0)), 0.9 * (-1) ** i, 4 + i % 3, (45, 50, 43, 52)[i % 4])
    b0, i = b0 + max(0.2, 0.6 - 0.075 * i * 0.6), i + 1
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
for q in range(104, 132):
    lubdub(q * B, 0.55 * float(curve((25.9, 0.8), (27, 1), (31, 1), (33, 0.2))(q / 4)))
n = tt(4 * BAR)
put("fx", ba(23.5), fade(flt(rnd.standard_normal(len(n)), "band", [1800, 6000]) * np.sin(np.pi * n / n[-1]), 0.3, 0.3), 0.03, 0.3)  # television with nothing on
pad(ba(22), 8.5 * BAR, (40, 47, 52), 0.02, 900)
sweep(curve((0, 11000), (6, 11000), (8.5, 7000), (9.5, 4200), (11, 6500), (12.5, 3200), (14.4, 5000), (15.9, 2600), (16.3, 10000), (18.5, 6000), (21.5, 9000), (23.3, 11000), (23.8, 2400), (25.6, 4000), (27.4, 15000), (30.2, 15000), (30.8, 1600), (32, 2600), (33.5, 11000), (36, 11000)), "synth", "bass")
seasick(curve((0, 0), (6.5, 0), (8.5, 0.3), (9.7, 0.8), (13, 1.1), (15.8, 1.0), (16.2, 0.15), (18.5, 0.3), (21.5, 0.6), (25.5, 0.8), (27.5, 0.9), (30.3, 0.9), (30.8, 0.2), (33, 0), (36, 0)), "synth", "bass")
double(curve((0, 0), (7.5, 0), (9.7, 0.6), (13, 0.9), (15.8, 0.8), (16.2, 0.05), (18.5, 0.2), (21.5, 0.5), (25.5, 0.6), (27.5, 0.85), (30.3, 0.85), (31, 0.2), (33, 0), (36, 0)), "synth")
dirt(curve((0, 0), (16, 0), (18.5, 0.2), (21.5, 0.5), (23.5, 0.55), (25.5, 0.65), (27.5, 0.95), (30.3, 0.95), (30.7, 0.05), (36, 0)), "synth", "bass")
ride(curve((0, 0.86), (16, 0.84), (18.5, 0.82), (19.5, 0.8), (21.4, 0.72), (22.5, 0.82), (23.6, 0.95), (25.5, 0.92), (27.5, 1.02), (30.3, 1.02), (30.7, 0.86), (36, 0.86)), "kick", "synth", "bass")


def card(L, S0, C):
    """Sparkles, and the pickup into the groove."""
    twinkle(L, 9, 0.09), boom(L, 0.5), rhodes(L, (57, 61, 64, 67), 0.9, 0.08), pickup(S0)
    balance(**LEVEL)


LEVEL = dict(kick=0.62, bass=1.3, synth=1.75)
balance(**LEVEL)

master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.4))
