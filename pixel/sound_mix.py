"""Soundtrack for the c*caine and alcohol short: a late bar groove in F sharp minor. Alcohol has a slow, warm, sung tune; c*caine has a quick glassy one. Apart they take turns. In the liver they are played at once, and that third tune runs the night until the beat itself falls out of step."""
import sys

import numpy as np

import synth
from synth import climb, tumble, strings, scene, dirt, double, curve, ride, seasick, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, snare, sub, tt

BARS = 32.5
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 91)
rnd = synth.rnd
CH = [(30, (57, 61, 64, 68)), (26, (57, 61, 62, 66)), (23, (57, 61, 62, 66)), (25, (56, 59, 64, 68))]  # F#m9 Dmaj7 Bm9 C#m7
WARM = [(0, 69, 3, "o"), (4, 68, 2, "a"), (7, 66, 4, "o"), (16, 66, 3, "o"), (20, 69, 2, "a"), (23, 73, 4, "o"), (32, 74, 3, "a"), (36, 73, 2, "o"), (39, 69, 4, "a"), (48, 71, 3, "o"), (52, 68, 2, "a"), (55, 64, 4, "u")]
COLD = [(0, 85), (2, 88), (3, 85), (6, 92), (8, 90), (10, 88), (11, 85), (14, 88)]
LINE = ((0, 0, 2), (3, 0, 1), (6, 12, 1), (7, 0, 2), (10, 7, 1), (12, 10, 1), (14, 12, 2))
PLACE = [b % 4 for b in range(32)] + [3]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
tm = lambda s: s * B / 4
here = lambda s: (PLACE[min(s // 16, 32)] * 16 + s % 16,) + CH[PLACE[min(s // 16, 32)]]


def glass(t0, m, g, pan=0.0, d=0.5):
    x = tt(d)
    f = hz(m)
    put("synth", t0, fade((np.sin(2 * np.pi * f * x + 1.6 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 20))) * np.exp(-x * 9), 0.001, 0.05), g, pan)


def warm(s, g=1.0, up=0, long=1.0, scoop=1.5):
    q = here(s)[0]
    for p, m, d, v in WARM:
        if p == q:
            vox(tm(s), m + up, d * B / 4 * long, 0.18 * g, v, "a" if v != "a" else "o", 0.1, scoop)
            vox(tm(s) + 1.5 * B, m + up, d * B / 4 * 0.6, 0.035 * g, v, None, -0.6)


def cold(s, g=1.0, up=0, bend=0):
    q, root, notes = here(s)
    for p, m in COLD:
        if p == q % 16:
            n = m - (0, 0, 2, 2)[q // 16] + up + bend
            glass(tm(s), n, 0.13 * g, 0.45 * (-1) ** p), glass(tm(s) + 0.75 * B, n, 0.035 * g, -0.6 * (-1) ** p)


def groove(a, b, drums=1.0, w=0.0, c=0.0, grit=0.0, chords=1.0, up=0):
    """The bar band: a loose house kick, a rubber bass, soft keys. w: the alcohol tune, c: the c*caine tune."""
    for s in steps(a, b):
        k, t = s % 16, tm(s) + (0.014 if s % 2 else 0)
        q, root, notes = here(s)
        if k in (0, 4, 8, 12) or k == 15 and q // 16 % 2:
            kick(t, (1.0 if k != 15 else 0.55) * drums)
        if k in (4, 12):
            snap(t, 0.55 * drums), clap(t, 0.2 * drums), snare(t, 0.35 * grit * drums)
        shaker(t, (0.09, 0.05, 0.15, 0.06)[k % 4] * drums)
        if k % 4 == 2:
            hat(t, 0.15 * drums, 0.09)
        for p, m, d in LINE:
            if p == k:
                round_bass(t, root + 12 + m, d * B / 4 * 0.95, 0.5, 2 if p in (6, 14) else 0)
                if grit:
                    reese(t, root + 12 + m, d * B / 4 * 0.9, 0.5 * grit, 450 + 900 * grit)
        if chords and k in (2, 5, 8, 11, 14):
            keys(t, notes, B * 0.45, 0.07 * chords)
        if w:
            warm(s, w)
        if c:
            cold(s, c, up)


def enzyme(a, b):
    """A machine at work: a pulse of low clicks, the cold tune cut to bits."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k % 4 == 0:
            kick(t, 0.9), reese(t, root + 12, B * 0.5, 0.35, 600)
        if k % 4 == 2:
            round_bass(t, root + 12, B * 0.4, 0.45)
        if k in (4, 12):
            snap(t, 0.5)
        shaker(t, 0.08)
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.065)
        if s % 3 == 0:
            cold(s, 1.0), glass(t, notes[s % 4] + 12, 0.07, 0.3)


def rush(a, b, x0, x1):
    """Dopamine: both tunes, and the strings that lift them."""
    groove(a, b, 1.05, 1.0, 0.9, 0.25)
    for s in steps(a, b):
        x = x0 + (x1 - x0) * (s / 16 - a) / (b - a)
        if s % 8 == 0:
            n = here(s)[2]
            strings(tm(s), n[2] + 12, 1.95 * B, 0.05 * x, 3600), strings(tm(s), n[0] + 12, 1.95 * B, 0.04 * x, 3600)


def rounds(a, b):
    """Half a bar a picture, each a step fuller."""
    for s in steps(a, b):
        i, k, t = (s - int(a * 16)) // 8, (s - int(a * 16)) % 8, tm(s)
        q, root, notes = here(s)
        p = i / 3
        if k % 4 == 0 or i and k == 6 or i > 1 and k == 3:
            kick(t, 1.0 if k % 4 == 0 else 0.7)
        if k == 4:
            snare(t, 0.3 + 0.15 * p), clap(t, 0.25)
        hat(t, 0.1 + 0.05 * p)
        if k == 0:
            boom(t, 0.35), keys(t, notes, 1.7 * B, 0.075)
        if k % 2 == 0:
            round_bass(t, root + 12 + (12 if k % 4 == 2 else 0), B * 0.45, 0.48), reese(t, root + 12, B * 0.45, 0.25 + 0.2 * p, 600 + 500 * p)
        warm(s, 0.9), cold(s, 0.9)


def alone(a, b):
    """The c*caine has gone; the third tune goes on by itself, an octave down."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k % 4 == 0:
            kick(t, 1.0)
        if k == 12 or k == 4:
            snare(t, 0.35), snap(t, 0.4)
        hat(t, 0.08)
        if k in (0, 3, 6, 8, 11, 14):
            reese(t, root + 12, B * 0.6, 0.5, 620), round_bass(t, root + 12, B * 0.6, 0.4)
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.07)
        warm(s, 0.9, -12, 1.4, 3), cold(s, 0.8, -12)


def race(a, b):
    """The heart runs: a pulse that doubles."""
    for s in steps(a, b):
        k, t, p = s % 16, tm(s), (s / 16 - a) / (b - a)
        q, root, notes = here(s)
        if k % 4 == 0:
            kick(t, 1.0), lubdub(t, 0.9)
        elif k % 4 == 2 and p > 0.45:
            kick(t, 0.6)
        if k % 8 == 4:
            snare(t, 0.42), clap(t, 0.25)
        hat(t, 0.12 + 0.05 * p)
        reese(t, root + 12, B / 4 * 0.9, 0.42 + 0.1 * p, 650 + 500 * p) if k % 2 == 0 else None
        strings(t, notes[(s * 3) % 4] + 12, B / 4 * 0.75, 0.035 + 0.02 * p, 3000)
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.07)
        warm(s, 0.9), cold(s, 0.8)


def gates(a, b):
    """Gold rain while the gates are open; each one that shuts takes notes away and the beat grows wide and heavy."""
    for s in steps(a, b):
        k, t, p = s % 16, tm(s), (s / 16 - a) / (b - a)
        q, root, notes = here(s)
        if k in (0, 8) or k in (4, 12) and p < 0.45 or k in (3, 11) and p > 0.45:
            kick(t, 1.08), lubdub(t, 0.9)
        if k in (4, 12):
            snare(t, 0.42 + 0.1 * p), clap(t, 0.25)
        hat(t, (0.15, 0.06, 0.17, 0.07)[k % 4])
        if k % (2 if p < 0.45 else 4) == 0:
            reese(t, root + 12 + (1 if k == 12 and p > 0.45 else 0), B * (0.45 if p < 0.45 else 0.95), 0.6, 700 + 500 * p)
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.07), strings(t, notes[1] + 12, 1.9 * B, 0.045, 2800)
        if p < 0.38 or s % 2 == 0 and p < 0.7 or s % 4 == 0:
            glass(t, notes[(s * 5) % 4] + 24, 0.07, 0.6 * (-1) ** s)
        warm(s, 0.85, 0 if p < 0.45 else -12, 1.3, 1.5 + 2.5 * p)


def swell(a, b):
    climb(a * BAR, (b - a) * 4, (35, 37, 37), ((57, 61, 62, 66), (59, 62, 64, 68), (59, 65, 68, 71)), 0.95)
    for s in steps(a, b):
        if s % 4 == 0:
            lubdub(tm(s), 0.9)
        warm(s, 0.8, 0, 1.2, 4)


def storm(a, b):
    """The arrhythmia: kicks that land where no beat should be, in threes and fives against the bar, and both tunes torn and crossing each other."""
    n = int(round(a * 16))
    hits = {0, 3, 5, 8, 10, 13, 14, 16, 19, 22, 23, 26, 28, 30, 31, 32, 35, 37, 38, 39}
    for s in steps(a, b):
        i, t, k = s - n, tm(s), s % 16
        q, root, notes = here(s)
        if i in hits:
            kick(t, 1.12), lubdub(t, 0.6)
        if i % 8 == 4:
            snare(t, 0.6), clap(t, 0.4)
        hat(t, 0.2)
        if i % 2 == 0:
            m = 30 + (0, 0, 1, 0, 3, 1, 0, 7)[(i // 2) % 8]
            reese(t, m, B * 0.46, 0.72, 1100 + 900 * (i % 4 == 0)), reese(t, m + 12, B * 0.46, 0.25, 2400)
        strings(t, (85, 86, 90, 84, 88)[i % 5], B / 4 * 0.6, 0.065, 6500)
        if i % 8 == 0:
            strings(t, 73 + (i // 8) % 2, 1.95 * B, 0.07, 3800), strings(t, 69 - (i // 8) % 2, 1.95 * B, 0.06, 3800)
        warm(s, 0.9, 12 if i < 16 else 0, 1.2, 4), cold(s, 0.8, 0, i % 2)


def down(a, b):
    tumble(a * BAR, (85, 83, 81, 80, 78, 76, 73, 71), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.065, 4300), reese(t, 30, B / 4 * 0.9, 0.5, 900)))


def still(a, b):
    """After he falls: a low note, the last few heartbeats further and further apart, and the warm tune as a hum."""
    for s in steps(a, b):
        k, t, i = s % 16, tm(s), s - int(a * 16)
        q, root, notes = here(s)
        if i in (0, 5, 12):
            lubdub(t, 1.0 - i * 0.03)
        if i % 8 == 0:
            keys(t, [n - 12 for n in notes[1:]], 1.9 * B, 0.085), sub(t, root + 12, 1.9 * B, 0.34)
        if i % 4 == 0:
            kick(t, 0.45)
        shaker(t, 0.05)
        warm(s, 0.75, -12, 1.3, 2.5)


scene(0, 2.5, lambda a, b: groove(a, b, 1.0, 1.0, 0))
scene(2.5, 5, lambda a, b: groove(a, b, 1.0, 0, 1.15))
scene(5, 6.5, lambda a, b: groove(a, b, 1.0, 0.8, 0.8))
scene(6.5, 7.5, enzyme)
scene(7.5, 10, lambda a, b: groove(a, b, 1.05, 1.1, 1.0, 0.2))
scene(10, 13, lambda a, b: rush(a, b, 0.4, 1.0))
scene(13, 15, lambda a, b: groove(a, b, 1.05, 1.1, 0.8, 0.35))
scene(15, 17, rounds)
scene(17, 19, alone, lead=0.25)
scene(19, 21, race)
scene(21, 24.5, gates)
scene(24.5, 25.5, swell)
scene(25.5, 28, storm)
scene(28, 28.5, down)
scene(28.5, 30.5, still)
scene(30.5, 32.5, lambda a, b: groove(a, b, 1.0, 1.0, 0), 2.0, lead=0.5)
# what happens on top
at = lambda b: b * BAR


def clink(t0, g=0.14):
    glass(t0, 97, g, -0.3, 0.9), glass(t0 + 0.05, 102, g * 0.8, 0.3, 0.9)


def sniff(t0, g=0.28):
    x = tt(0.55)
    k = x / 0.55
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 5200]) * k ** 1.5 * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


clink(at(0) + 0.45), sniff(at(2.5) + 0.75), clink(at(15) + 0.3), sniff(at(16) + 0.25, 0.24), clink(at(30.5) + 0.3)
for u in (0, 1, 2, 3):  # the enzyme closes: one cut, then three joins
    t0 = at(6.5 + u) + 0.94
    boom(t0, 0.3)
    for i, m in enumerate((73, 85) if u == 0 else (73, 76, 81, 85)):
        glass(t0 + 0.05 * i, m, 0.16 if u else 0.12, 0.3 * (-1) ** i, 1.1)
riser(at(7), 0.5 * BAR, 0.35), riser(at(9.25), 0.75 * BAR, 0.4), boom(at(10), 0.6), boom(at(13), 0.5), boom(at(17), 0.5), boom(at(21), 0.5), boom(at(25.5), 1.1), boom(at(28.5), 0.9), riser(at(29.75), 0.75 * BAR, 0.45)
for i in range(4):  # the four gates shut
    boom(at(22.3 + 0.36 * i), 0.28), glass(at(22.3 + 0.36 * i), 61 - i * 2, 0.15, 0.4 * (-1) ** i, 1.0)
pad(at(7.5), 5.5 * BAR, (57, 61, 66), 0.012, 1600), pad(at(28.5), 2 * BAR, (42, 49, 57), 0.018, 900)
sweep(curve((0, 11000), (16, 12000), (17.2, 5000), (19, 8000), (24, 11000), (25.4, 15000), (28.1, 15000), (28.7, 1500), (29.8, 1400), (30.6, 11000), (32.5, 11000)), "synth", "bass")
seasick(curve((0, 0), (10, 0), (13, 0.12), (15, 0.25), (17, 0.3), (19, 0.2), (22, 0.3), (25.4, 0.5), (25.6, 0.95), (28, 0.95), (29, 0.3), (30.5, 0), (32.5, 0)), "synth")
double(curve((0, 0), (12, 0), (14, 0.25), (17, 0.35), (21, 0.3), (25.4, 0.5), (25.6, 0.85), (28, 0.85), (29, 0.35), (30.5, 0), (32.5, 0)), "synth")
dirt(curve((0, 0), (9, 0), (13, 0.1), (17, 0.22), (21, 0.3), (24.5, 0.45), (25.4, 0.55), (25.6, 0.95), (28.1, 0.95), (28.7, 0.1), (30.5, 0), (32.5, 0)), "synth", "bass")
ride(curve((0, 0.84), (6.5, 0.84), (10, 0.8), (17, 0.76), (21, 0.75), (25.3, 0.76), (25.55, 1.14), (28.1, 1.14), (28.7, 0.84), (32.5, 0.84)), "kick", "synth", "bass", "fx")
LEVEL = dict(kick=0.62, bass=1.25, synth=1.7, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    """A glass, a sniff, and two beats of the groove."""
    clink(L, 0.2), riser(L - 0.6, 0.6, 0.9), boom(L, 0.6)
    root, notes = CH[3]
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 4):
            kick(t, 0.95)
        if k == 4:
            snap(t, 0.55), clap(t, 0.2)
        shaker(t, (0.09, 0.05, 0.15, 0.06)[k % 4])
        if k in (0, 3, 6):
            round_bass(t, root + 12 + (0, 0, 0, 0, 0, 0, 4)[k], B / 2 * 0.95, 0.5), keys(t, notes, B * 0.45, 0.07)
        if k in (2, 5, 7):
            glass(t, 85 + k, 0.1, 0.4)
    for k in bus:
        bus[k] *= LEVEL[k]


master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.4))
