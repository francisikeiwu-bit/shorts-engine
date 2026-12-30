"""Soundtrack for the New Year's Eve alcohol short: a disco house party that goes out of tune with her, loses midnight, comes back every night a little faster and darker, and breaks. A minor."""
import sys

import numpy as np

import synth
from synth import JERSEY, climb, tumble, strings, scene, dirt, double, curve, ride, seasick, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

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


# Every part of the night has its own band, and they all play the same four chords and the same tune, so each one hands over to the next.
# The distortion is the story: none at nine o'clock, a sway when the brake goes, a room that spins, and then more every night until the brain gives out.
PLACE = [b % 4 for b in range(36)] + [3] + [0, 1]
here = lambda s: (PLACE[s // 16] * 16 + s % 16,) + VIBE[PLACE[s // 16]]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
tm = lambda s: s * B / 4


def tune(s, g=1.0, up=0, long=1.0, play=None, late=0.0, scoop=1.5, to=None, skip=()):
    """The hook's note at sixteenth s, if there is one."""
    q = here(s)[0]
    for i, (p, m, dd, v) in enumerate(HOOK):
        if p == q and i not in skip:
            if play:
                play(tm(s) + late, m + up, dd * B / 4 * long)
            else:
                vox(tm(s) + late, m + up, dd * B / 4 * long, 0.17 * g, v, to or ("a" if v != "a" else "o"), 0.12, scoop)


def party(a, b, drums=1.0, hook=1.0, glitter=0.0, glow=False, low=1.0, floor=0.0, grit=0.0):
    """The bounce and the sung hook. floor: a kick on every beat; grit: a growl under the bass."""
    for s in steps(a, b):
        k, t = s % 16, tm(s) + (0.016 if s % 2 else 0)
        q, root, notes = here(s)
        if k in JERSEY:
            kick(t, (1.0, 0, 0, 0, 1.0, 0, 0, 0, 0.95, 0, 0, 0.8, 0, 0, 0.85)[k] * drums)
        elif k == 12 and floor:
            kick(t, floor * drums)
        if k in (4, 12):
            snap(t, 0.55 * drums), clap(t, 0.2 * drums), snare(t, 0.35 * grit * drums)
        shaker(t, (0.1, 0.05, 0.16, 0.06)[k % 4] * drums)
        if k % 4 == 2:
            hat(t, 0.1 * drums, 0.07)
        for p, m, dd in BASSLINE:
            if p == k:
                round_bass(t, root + 12 + m, dd * B / 4 * 0.96, 0.5 * low, 2 if p in (11, 14) else 0)
                if grit:
                    reese(t, root + 12 + m, dd * B / 4 * 0.9, 0.45 * grit, 450 + 900 * grit)
        if k in (0, 3, 6, 10, 13):
            keys(t, notes, B * (0.9 if k in (0, 10) else 0.45), 0.075)
        if glitter and k % 2 == 0:
            bell(t, notes[(q // 2) % 4] + 24, 0.03 * glitter, 0.6 * (-1) ** (q // 2))
        tune(s, hook)
        for p, m, dd, v in HOOK:
            if p == q:
                vox(t + 1.5 * B, m, dd * B / 4 * 0.6, 0.035 * hook, v, None, 0.7 * (-1) ** p)
                if glow:
                    vox(t, m + (4 if m % 12 in (0, 5, 7) else 3), dd * B / 4 * 0.95, 0.06, v, None, -0.5)


def drunk(a, b, x0, x1):
    """The same bounce with its feet tangled: the off-beats fall late, the bass slides, the singer slurs from note to note."""
    for s in steps(a, b):
        x = x0 + (x1 - x0) * (s / 16 - a) / (b - a)
        k = s % 16
        t = tm(s) + x * 0.045 * (k % 4 != 0) * (1 + 0.5 * (k % 3))
        q, root, notes = here(s)
        if k in (0, 4, 8, 11, 14):
            kick(t, 1.0 if k % 8 == 0 else 0.8)
        if k in (4, 12):
            snare(t + 0.02 * x, 0.35), clap(t + 0.05 * x, 0.25), snap(t, 0.4)
        shaker(t, (0.1, 0.05, 0.16, 0.06)[k % 4])
        if k in (0, 6, 10):
            round_bass(t, root + 12, B * 1.2, 0.5, 2 + 4 * x), reese(t, root + 12, B * 1.2, 0.35 * x, 420 + 300 * x)
        if k in (0, 6, 12):
            keys(t, notes, B * 1.3, 0.075)
        tune(s, 1.0, 0, 1 + 0.7 * x, None, 0.05 * x, 1.5 + 3.5 * x, "u")
        if k % 4 == 0:
            strings(t, notes[(q // 4) % 4] + 12, B * 1.1, 0.03 * x, 2200)


def box(a, b):
    """The memory of the tune: a music box that loses notes, over a far-off beat."""
    for s in steps(a, b):
        q, root, notes = here(s)
        k, t = s % 16, tm(s)
        if k % 4 == 0:
            kick(t, 0.7)
        if k % 4 == 2:
            round_bass(t, root + 12, B * 0.45, 0.42)
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.05)
        shaker(t, 0.05)
        tune(s, play=lambda u, m, d: bell(u, m, 0.24, 0.3 * (-1) ** m), skip=(3, 6, 7, 8) if s < 17 * 16 else (10, 12, 13))


def countdown(a, b):
    for s in steps(a, b):
        i, k, t = (s - int(a * 16)) // 8, (s - int(a * 16)) % 8, tm(s)
        q, root, notes = here(s)
        kick(t, 0.5 + 0.045 * k * (i + 1)) if k % 2 == 0 or i == 2 else None
        hat(t, 0.12 + 0.04 * i)
        if k % 2 == 0:
            round_bass(t, root + 12, B * 0.45, 0.5)
        strings(t, (76, 77, 79)[i] + (k % 2) * (0, 0, 2)[i], B / 4 * 0.8, 0.045 + 0.012 * i, 2600 + 700 * i)
        if k == 0:
            boom(t, 0.5), bell(t, (69, 71, 74)[i], 0.36), bell(t, (57, 59, 62)[i], 0.26)
        if i == 2 and k >= 4:
            snare(t, 0.12 * (k - 2))


def rebound(a, b):
    """The brake is off: the tune too high, too bright, rubbing against itself."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k % 2 == 0:
            kick(t, 0.95 if k % 4 == 0 else 0.55)
        if k % 8 == 4:
            snare(t, 0.4)
        hat(t, 0.2)
        tune(s, play=lambda u, m, d: (strings(u, m + 12, d * 0.85, 0.075, 7000), strings(u, m + 13, d * 0.85, 0.03, 7000)))
        if k % 4 == 2:
            reese(t, root + 12, B * 0.45, 0.55, 1300)
        if k % 8 == 0:
            keys(t, notes, 1.6 * B, 0.06)


def hangover(a, b):
    """A pulse in the temples, and the tune hummed an octave down."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k % 4 == 0:
            lubdub(t, 1.0), kick(t, 0.5), sub(t, root + (12 if root < 32 else 0), B * 0.7, 0.35)
        if k % 4 == 2:
            hat(t, 0.08)
        if k % 8 == 0:
            keys(t, [n - 12 for n in notes[1:]], 1.8 * B, 0.08)
        tune(s, 0.7, -12, 1.2, None, 0, 2.5, "u")
        if s >= int(b * 16) - 6:
            snare(t, 0.07 * (s - int(b * 16) + 7))


def years(a, b):
    """Half a bar a picture. Each one is the party again, with more feet and more dirt; the singer is slowly drowned by her own strings."""
    for s in steps(a, b):
        i, k, t = (s - int(a * 16)) // 8, (s - int(a * 16)) % 8, tm(s)
        q, root, notes = here(s)
        p = i / 5
        if k % 4 == 0 or i > 1 and k == 3 or i > 3 and k % 2 == 0:
            kick(t, 1.05 if k % 4 == 0 else 0.7)
        if k == 4 or k == 7 and i > 2:
            snare(t, 0.3 + 0.2 * p), clap(t, 0.25 + 0.15 * p)
        if k == 0:
            boom(t, 0.3 + 0.06 * i), keys(t, notes, 1.7 * B, 0.08)
        hat(t, 0.1 + 0.08 * p)
        if k % 2 == 0:
            round_bass(t, root + 12 + (12 if k % 4 == 2 else 0), B * 0.45, 0.45), reese(t, root + 12, B * 0.45, 0.25 + 0.4 * p, 500 + 700 * p)
        tune(s, 1.0 - 0.3 * p, 0, 1 + 0.3 * p, None, 0, 1.5 + 2 * p)
        strings(t, notes[(s * 3) % 4] + 12 + (1 if i > 2 and k % 4 == 3 else 0), B / 4 * 0.75, 0.03 + 0.03 * p, 2400 + 2600 * p)


def scar(a, b):
    """The liver turned to scar: half the speed, twice the weight."""
    for s in steps(a, b):
        k, t = (s - int(a * 16)) % 16, tm(s)
        q, root, notes = here(s)
        if k in (0, 6, 10):
            kick(t, 1.1)
        if k % 16 == 8:
            snare(t, 0.6), clap(t, 0.3)
        hat(t, (0.13, 0.05, 0.16, 0.06)[k % 4])
        if k % 4 == 0:
            reese(t, root + 12 + (1 if k == 12 else 0), B * 0.95, 0.72, 750 + 350 * (s / 16 - a))
        if k % 8 == 0:
            keys(t, notes, 1.8 * B, 0.075), strings(t, notes[1] + 12, 1.9 * B, 0.045, 2600)
        tune(s, 0.9, -12, 1.4, None, 0, 4, "u"), tune(s, 0.5, 0, 1.2, None, 0, 3)


def shaking(a, b):
    """Ammonia in the brain: two notes that cannot hold still, over a heart and a bass that keep climbing."""
    n = int(a * 16)
    for s in steps(a, b):
        i, t = s - n, tm(s)
        q, root, notes = here(s)
        p = i / 16
        if i % 4 == 0:
            kick(t, 1.0), lubdub(t, 0.8)
        elif i >= 8 and i % 2 == 0:
            kick(t, 0.7)
        if i % 8 == 4:
            snare(t, 0.5)
        hat(t, 0.16 + 0.05 * p)
        if i % 2 == 0:
            reese(t, (33, 33, 34, 33, 35, 34, 36, 35)[i // 2], B * 0.46, 0.68, 900 + 700 * p)
        for h in (0, 1):
            strings(t + h * B / 8, 88 + h, B / 8 * 0.8, 0.04 + 0.03 * p, 6000)
        tune(s, 0.8, 0, 1.3, None, 0, 4)
        if i % 8 == 0:
            strings(t, notes[2] + 12, 1.9 * B, 0.05, 3000)


def swell(a, b):
    climb(a * BAR, 6, (29, 31, 32), ((57, 60, 65, 72), (59, 62, 67, 74), (59, 62, 68, 76)), 1.0)
    for s in steps(a, b):
        i = s - int(a * 16)
        strings(tm(s), 72 + i * 0.7, B / 4 * 0.8, 0.045 + 0.0012 * i, 4500), strings(tm(s) + B / 8, 72 + i * 0.7, B / 8 * 0.7, 0.03, 4500)
        if i % 8 == 0:
            lubdub(tm(s), 0.9)
        tune(s, 0.8, 0, 1.2, None, 0, 4)


RAGE = (28, 28, 29, 28, 31, 28, 34, 33)


def storm(a, b):
    """Hepatic coma: everything the brake used to hold, over E: it wants to go home to A."""
    for s in steps(a, b):
        t, k = tm(s), s % 16
        if k % 4 in (0, 3) or k % 8 == 6:
            kick(t, 1.12)
        if k % 8 == 4:
            snare(t, 0.62), clap(t, 0.42)
        if k % 2 == 0:
            reese(t, RAGE[k // 2], B * 0.46, 0.72, 1100 + 900 * (k % 4 == 0)), reese(t, RAGE[k // 2] + 12, B * 0.46, 0.25, 2400)
        strings(t, (88, 87, 91, 82)[s % 4], B / 4 * 0.6, 0.07, 6500)
        if k % 8 == 0:
            strings(t, 76 + (k // 8), 2 * B * 0.95, 0.075, 3800), strings(t, 80 - (k // 8), 2 * B * 0.95, 0.065, 3800)
        hat(t, 0.22)
        tune(s, 0.9, 4, 1.3, None, 0, 4)


def after(a, b):
    tumble(a * BAR, (88, 86, 84, 83, 81, 80, 77, 76), lambda t, m, g: (strings(t, m, B / 4 * 0.9, 0.07, 4500), reese(t, 28, B / 4 * 0.9, 0.5, 900)))


scene(0, 3.5, party)
scene(3.5, 5.5, lambda a, b: party(a, b, 0.9, 0.6, 1.5))
scene(5.5, 8.5, lambda a, b: party(a, b, 1.0, 1.1, 1.0, True))
scene(8.5, 11, lambda a, b: drunk(a, b, 0.1, 0.35), lead=0.5)
scene(11, 12.5, lambda a, b: drunk(a, b, 0.4, 0.6))
scene(12.5, 16, lambda a, b: drunk(a, b, 0.7, 1.15))
scene(16, 18, box, lead=0.5)
scene(18, 19.5, countdown)
scene(19.5, 21.5, lambda a, b: party(a, b, 1.1, 1.1, 0.6, True, 1.0, 0.8))
scene(21.5, 23, rebound, lead=0.25)
scene(23, 24.5, hangover, lead=0.5)
scene(24.5, 25.5, lambda a, b: party(a, b, 1.0, 1.0, 0, False, 1.0, 0.8, 0.5), lead=0.25)
scene(25.5, 27, lambda a, b: party(a, b, 1.0, 0.8, 0, False, 1.0, 0.9, 0.9))
scene(27, 30, years)
scene(30, 31.5, scar)
scene(31.5, 32.5, shaking)
scene(32.5, 34, swell)
scene(34, 35.5, storm)
scene(35.5, 36, after)
scene(36, 37, hangover)
scene(37, 39, party, 2.0, lead=0.5)
boom(36 * BAR, 0.8)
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
M = at(19.5)
boom(M, 0.8), cheer(M - 0.1, 3.0, 0.1)
for i, m in enumerate((72, 76, 79, 84)):
    bell(M + i * 0.06, m, 0.26, 0.4 * (-1) ** i)
for i in range(9):
    crack(M + 0.1 + i * 0.31, 0.3 - 0.02 * i)
for i in range(6):  # the liver's drops
    x = tt(0.24)
    put("fx", at(25.5) + i * B / 2, fade(np.sin(2 * np.pi * np.cumsum(620 - 60 * i - 700 * x) / SR) * np.exp(-x * 12)), 0.2, 0.5 * (-1) ** i)
boom(at(21.5), 0.5), boom(at(24.5), 0.5), riser(at(26), BAR, 0.5), boom(at(27), 0.6), boom(at(30), 0.7), boom(at(34), 1.1)
G = at(35.5) + 0.42
for i in range(30):  # the glass
    x = tt(0.5)
    put("fx", G + 0.25 * rnd.random() ** 2, fade(np.sin(2 * np.pi * rnd.uniform(2500, 8500) * x) * np.exp(-x * rnd.uniform(12, 40)), 0.001, 0.05), 0.08, rnd.uniform(-0.7, 0.7))
riser(at(36.25), 0.75 * BAR, 0.5)
# midnight sinks out of memory and comes back up; the fall does the same, faster
sweep(curve((0, 11000), (8, 11000), (9.5, 6000), (12, 9000), (12.6, 5000), (15.8, 3200), (17.4, 3000), (18.2, 8000), (19.3, 13000), (20.2, 11000), (21.1, 1100), (21.45, 9000), (22.8, 13000), (23.3, 1800), (24.2, 2200), (24.6, 9000), (27, 8000), (30, 11000), (32.5, 8000), (33.8, 9000), (34, 16000), (35.6, 16000), (36.2, 1500), (36.7, 2500), (37, 11000), (39, 11000)), "synth", "bass")
# how far the room leans, how double she hears it, how torn it is
seasick(curve((0, 0), (8.5, 0), (10, 0.3), (12.5, 0.6), (15, 1.25), (17, 0.9), (18, 0.25), (19.5, 0.1), (20.6, 0.7), (21.5, 0.3), (24, 0.15), (25.5, 0.15), (27, 0.4), (30, 0.65), (33.8, 0.75), (34, 1.05), (35.5, 1.05), (36.5, 0.4), (37, 0), (39, 0)), "synth", "bass")
double(curve((0, 0), (8.5, 0), (11, 0.25), (12.5, 0.6), (15, 1), (17, 0.8), (18, 0.2), (19.5, 0), (21, 0.7), (21.5, 0.2), (24, 0.05), (25.5, 0.1), (27, 0.3), (30, 0.55), (33.8, 0.65), (34, 0.9), (35.5, 0.9), (36.5, 0.5), (37, 0), (39, 0)), "synth")
dirt(curve((0, 0), (11, 0), (15, 0.3), (17, 0.1), (19.5, 0), (21.5, 0.3), (23, 0.1), (24.5, 0.2), (27, 0.32), (30, 0.5), (32.5, 0.6), (33.8, 0.68), (34, 1), (35.6, 1), (36.2, 0.1), (37, 0), (39, 0)), "synth", "bass")
ride(curve((0, 0.86), (17.5, 0.78), (19.3, 0.78), (19.6, 0.92), (21.5, 0.82), (23, 0.84), (24.5, 0.78), (27, 0.7), (30, 0.72), (32.5, 0.78), (33.8, 0.76), (34, 1.16), (35.6, 1.16), (36.2, 0.84), (39, 0.84)), "kick", "synth", "bass", "fx")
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
