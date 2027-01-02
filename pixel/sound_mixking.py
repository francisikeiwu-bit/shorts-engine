"""Second soundtrack for the c*caine and alcohol short (picture: mix.mjs): a tune everybody knows, as a pixel club track that the night takes apart.

The tune is Edvard Grieg's "In the Hall of the Mountain King" (Peer Gynt, 1875; suite op. 46, 1888). Grieg died in 1907, so the tune is free to use. It is written out below from the tune itself: no recording, sample or later arrangement is used.
One band of old game-console voices (square waves, a stepped triangle, arpeggios) over the club drums of synth.py. Every scene plays the same tune, in B minor, at 128 BPM."""
import sys

import numpy as np

import synth
from synth import climb, tumble, strings, scene, dirt, double, curve, ride, seasick, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, put, reese, riser, snare, sub, tt

BARS = 32.5
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 1875)
rnd = synth.rnd

# the tune: (eighth, note, length in eighths), four bars at home and four a fifth higher
HOME = [(0, 59, 1), (1, 61, 1), (2, 62, 1), (3, 64, 1), (4, 66, 1), (5, 62, 1), (6, 66, 2), (8, 65, 1), (9, 61, 1), (10, 65, 2), (12, 64, 1), (13, 60, 1), (14, 64, 2),
        (16, 59, 1), (17, 61, 1), (18, 62, 1), (19, 64, 1), (20, 66, 1), (21, 62, 1), (22, 66, 1), (23, 71, 1), (24, 69, 1), (25, 66, 1), (26, 62, 1), (27, 66, 1), (28, 69, 4)]
AWAY = [(0, 66, 1), (1, 68, 1), (2, 70, 1), (3, 71, 1), (4, 73, 1), (5, 70, 1), (6, 73, 2), (8, 74, 1), (9, 70, 1), (10, 74, 2), (12, 73, 1), (13, 70, 1), (14, 73, 2),
        (16, 66, 1), (17, 68, 1), (18, 70, 1), (19, 71, 1), (20, 73, 1), (21, 70, 1), (22, 73, 2), (24, 74, 1), (25, 70, 1), (26, 74, 2), (28, 73, 4)]
# one chord a half bar: root for the bass, notes for the chords
BM, CS, C, D, FS, FSB = (35, (59, 62, 66)), (37, (61, 65, 68)), (36, (60, 64, 67)), (38, (57, 62, 66)), (30, (58, 61, 66)), (30, (58, 62, 66))
CH_HOME, CH_AWAY = (BM, BM, CS, C, BM, BM, D, D), (FS, FS, FSB, FS, FS, FS, FSB, FS)
# which part of the tune each stretch of the film plays: (from bar, tune, first bar of it)
PLAN = [(0, "h", 0), (4, "a", 0), (8, "a", 2), (10, "h", 0), (14, "a", 0), (17, "h", 0), (21, "h", 0), (24.5, "a", 2), (25.5, "h", 0), (28.5, "h", 0), (30.5, "h", 2), (32.5, "h", 0)]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
tm = lambda s: s * B / 4


def where(s):
    """Which tune, and how many sixteenths into it."""
    for a, w, o in reversed(PLAN):
        if s >= round(a * 16):
            return w, int((s - round(a * 16) + o * 16) % 64)


def chord(s):
    w, p = where(s)
    return (CH_HOME if w == "h" else CH_AWAY)[p // 8]


def notes(s):
    """The notes of the tune that start on this sixteenth."""
    w, p = where(s)
    return [(m, d) for e, m, d in (HOME if w == "h" else AWAY) if e * 2 == p]


# ---- the console ----
def pulse(t0, m, d, g, duty=0.5, pan=0.0, vib=0.0, scoop=0.0, fall=3.0, top=9000):
    """Square wave of a given width, its loudness in sixteen steps like the old chips. Built from its overtones, so it never whistles."""
    t = tt(d)
    f = hz(m - scoop * np.exp(-t * 26)) * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.clip(t * 8 - 0.8, 0, 1))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(np.pi * n * duty) / n * np.cos(n * p) for n in range(1, max(2, min(36, int(top / hz(m))))))
    e = np.ceil(np.exp(-t * fall) * 15) / 15
    put("synth", t0, fade(x * e, 0.002, 0.012), g, pan)


def tri(t0, m, d, g):
    """The console's bass: a triangle drawn in sixteen steps."""
    t = tt(d)
    p = (hz(m) * t) % 1
    x = np.round((4 * np.abs(p - 0.5) - 1) * 7.5) / 7.5
    put("bass", t0, fade(flt(x, "low", 3800), 0.003, 0.012), g)


def chip(t0, ns, d, g, duty=0.25, pan=0.0):
    """A chord the way a console plays one: its notes one after another, far too fast to count."""
    n = max(1, int(round(d / (1 / 48))))
    t = tt(d)
    f = hz(np.array([ns[i % len(ns)] for i in range(n + 1)])[np.minimum((t * 48).astype(int), n)])
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(np.pi * k * duty) / k * np.cos(k * p) for k in range(1, 13))
    put("synth", t0, fade(x * np.ceil(np.exp(-t * 7) * 15) / 15, 0.002, 0.012), g, pan)


def drunk(s, g=1.0, up=0, long=0.95, scoop=1.2, late=0.0):
    """Alcohol's voice: sung, round, sliding into every note."""
    for m, d in notes(s):
        t, d = tm(s) + late, d * B / 2 * long
        vox(t, m + up, d + 0.03, 0.2 * g, "o" if d < 0.4 else "a", "a", 0.1, scoop)
        pulse(t, m + up, d, 0.15 * g, 0.5, -0.12, 0.004, scoop, 2.2, 3800), pulse(t, m + up + 12, d, 0.045 * g, 0.25, 0.12, 0.004, scoop, 2.6)


def wired(s, g=1.0, up=12, echo=1.0):
    """C*caine's voice: a needle-thin square an octave up, every note repeated before it has died."""
    for m, d in notes(s):
        pulse(tm(s), m + up, B * 0.3, 0.17 * g, 0.125, 0.2, 0, 0, 6)
        for i in range(1, d * 2 if d > 1 else 2):
            pulse(tm(s + i), m + up + (12 if i % 2 else 0), B * 0.18, 0.06 * g * echo, 0.125, -0.5 * (-1) ** i, 0, 0, 9)


def lead(s, g=1.0, up=0, fall=2.0, vib=0.006):
    """Both at once: the tune at full width."""
    for m, d in notes(s):
        d = d * B / 2 * 0.95
        pulse(tm(s), m + up, d, 0.17 * g, 0.5, -0.3, vib, 0.5, fall), pulse(tm(s), m + up + 0.09, d, 0.14 * g, 0.25, 0.3, vib, 0.5, fall)
        pulse(tm(s), m + up + 12, d, 0.06 * g, 0.125, 0, vib, 0, fall)


# ---- the scenes ----
def house(a, b, d=1.0, hats=1.0, bounce=1.0, stabs=1.0, grit=0.0, arp=0.0):
    """The dance floor: four on the floor, an off-beat bass that jumps an octave, chopped chords."""
    for s in steps(a, b):
        k, t, (root, ns) = s % 8, tm(s) + (0.01 if s % 2 else 0), chord(s)
        if k % 4 == 0:
            kick(t, d)
        if k == 4:
            clap(t, 0.3 * d), snap(t, 0.45 * d)
        if s % 4 == 2:
            hat(t, 0.17 * hats, 0.09)
        shaker(t, (0.08, 0.05, 0.13, 0.06)[s % 4] * hats)
        low = root + (12 if root < 34 else 0)
        for p, up, n in ((0, 0, 1), (2, 12, 2), (5, 0, 1), (6, 12, 2)):
            if p == k:
                round_bass(t, low + up, n * B / 4 * 0.9, 0.44 * bounce), tri(t, low + up, n * B / 4 * 0.9, 0.2 * bounce)
                if grit:
                    reese(t, low + up, n * B / 4 * 0.9, 0.5 * grit, 450 + 900 * grit)
        if stabs and k in (3, 6):
            keys(t, ns, B * 0.42, 0.05 * stabs), chip(t, [n + 12 for n in ns], B * 0.4, 0.035 * stabs, 0.25, 0.35 * (-1) ** (s // 8))
        if arp:
            pulse(t, (ns + (ns[0] + 12,))[s % 4] + 12, B * 0.2, 0.05 * arp, 0.25, 0.6 * (-1) ** s, 0, 0, 9)


def with_(band, *voices):
    """A band and its singers as one scene."""
    def play(a, b):
        band(a, b)
        for s in steps(a, b):
            for v in voices:
                v(s)
    return play


def enzyme(a, b):
    """The liver at work: the drums thin out to a machine, and only every other note of the tune gets through."""
    for s in steps(a, b):
        k, t, (root, ns) = s % 8, tm(s), chord(s)
        if k % 4 == 0:
            kick(t, 0.9), tri(t, root + 12, B * 0.4, 0.45), round_bass(t, root + 12, B * 0.4, 0.4)
        if k == 4:
            snap(t, 0.5)
        if k % 2 == 0:
            pulse(t, ns[(s // 2) % 3] + 24, B * 0.12, 0.05, 0.125, 0.5 * (-1) ** (s // 2), 0, 0, 12)
        shaker(t, 0.08)
        if k == 0:
            keys(t, ns, 1.8 * B, 0.07)
        if s % 4 == 0:
            drunk(s, 0.9, 0, 0.8), wired(s, 0.9, 12, 1.0)


def fuse(a, b):
    """The third drug is made: the two voices answer each other half a bar apart, then close in, over drums that climb to the drop."""
    n = int(round(a * 16))
    for s in steps(a, b):
        i, t, (root, ns) = s - n, tm(s), chord(s)
        p = i / ((b - a) * 16)
        if s % 4 == 0 and p < 0.9:
            kick(t, 1.0)
        if s % 8 == 4 and p < 0.6:
            clap(t, 0.3), snap(t, 0.4)
        if p >= 0.6 and (s % 2 == 0 or p > 0.8):
            clap(t, 0.1 + 0.35 * (p - 0.6) / 0.4)
        hat(t, 0.07 + 0.07 * p)
        if s % 2 == 0:
            round_bass(t, 42 - (12 if s % 4 == 0 else 0), B * 0.42, 0.42), tri(t, 42, B * 0.42, 0.2 + 0.15 * p)
        pulse(t, (58, 61, 66, 70)[s % 4] + 12 * int(p * 1.99), B * 0.2, 0.03 + 0.06 * p, 0.25, 0.6 * (-1) ** s, 0, 0, 8)
        if s % 8 == 0:
            keys(t, ns, 1.7 * B, 0.07)
        if (i // 8) % 2 == 0 or p > 0.55:
            drunk(s, 1.0)
        if (i // 8) % 2 == 1 or p > 0.55:
            wired(s, 1.0, 12)


def drop(a, b):
    """Dopamine: the whole floor at once. Full tune, rolling bass, arpeggios, and strings that keep rising."""
    house(a, b, 1.1, 1.15, 1.05, 1.15, 0.2, 1.0)
    for s in steps(a, b):
        lead(s, 1.1), wired(s, 0.55, 12)
        x = 0.5 + 0.5 * (s / 16 - a) / (b - a)
        if s % 8 == 0:
            ns = chord(s)[1]
            strings(tm(s), ns[2] + 12, 1.95 * B, 0.045 * x, 3600), strings(tm(s), ns[0] + 12, 1.95 * B, 0.035 * x, 3600)


def rounds(a, b):
    """Half a bar a picture: drink, liver, bump, liver. The singer changes with the picture, and every step has more in it."""
    for s in steps(a, b):
        i, k, t, (root, ns) = (s - int(a * 16)) // 8, s % 8, tm(s), chord(s)
        p = i / 3
        if k % 4 == 0 or i and k == 6 or i > 1 and k == 3:
            kick(t, 1.0 if k % 4 == 0 else 0.7)
        if k == 4:
            snare(t, 0.3 + 0.15 * p), clap(t, 0.25)
        hat(t, 0.1 + 0.05 * p)
        if k == 0:
            boom(t, 0.35), keys(t, ns, 1.7 * B, 0.07)
        if k % 2 == 0:
            round_bass(t, root + 12 + (12 if k % 4 == 2 else 0), B * 0.45, 0.45), reese(t, root + 12, B * 0.45, 0.25 + 0.2 * p, 600 + 500 * p)
        pulse(t, ns[s % 3] + 12, B * 0.2, 0.03 + 0.03 * p, 0.25, 0.6 * (-1) ** s, 0, 0, 9)
        (drunk(s, 1.1) if i == 0 else wired(s, 1.15, 12) if i == 2 else lead(s, 0.95))


def alone(a, b):
    """The c*caine has gone and the third drug stays: the tune crawls along the floor, two octaves below the needle."""
    for s in steps(a, b):
        k, t, (root, ns) = s % 8, tm(s), chord(s)
        if k % 4 == 0:
            kick(t, 1.0)
        if k == 4:
            snare(t, 0.35), snap(t, 0.35)
        hat(t, 0.08)
        if k in (0, 3, 6):
            reese(t, root + 12, B * 0.6, 0.5, 620), tri(t, root + 12, B * 0.6, 0.3)
        if k == 0:
            keys(t, [n - 12 for n in ns[1:]] + [ns[0]], 1.8 * B, 0.07)
        lead(s, 1.0, -12, 1.5, 0.012), drunk(s, 0.7, -12, 1.2, 3)


def race(a, b):
    """The heart runs: the tune stutters, two knocks to every note, and the kick doubles."""
    for s in steps(a, b):
        k, t, p, (root, ns) = s % 8, tm(s), (s / 16 - a) / (b - a), chord(s)
        if k % 4 == 0:
            kick(t, 1.0), lubdub(t, 0.8)
        elif k % 4 == 2 and p > 0.45:
            kick(t, 0.6)
        if k == 4:
            snare(t, 0.42), clap(t, 0.25)
        hat(t, 0.12 + 0.05 * p)
        if s % 2 == 0:
            reese(t, root + 12, B / 4 * 0.9, 0.42 + 0.1 * p, 650 + 500 * p), tri(t, root + 12, B / 4, 0.25)
        for m, d in notes(s):
            for i in range(d * 2):
                pulse(tm(s + i), m, B * 0.22, 0.2 - 0.05 * (i % 2), 0.25, 0.25 * (-1) ** i, 0, 0, 5), pulse(tm(s + i), m + 12, B * 0.2, (0.06 + 0.05 * p), 0.125, -0.25 * (-1) ** i, 0, 0, 7)
        if k == 0:
            strings(t, ns[0], 1.9 * B, 0.03 + 0.025 * p, 2600)


def gates(a, b):
    """Gold rain while the gates are open. As they shut, notes fall out of the tune and the beat grows wide and heavy."""
    for s in steps(a, b):
        k, t, p, (root, ns) = s % 16, tm(s), (s / 16 - a) / (b - a), chord(s)
        shut = p > 0.45
        if k in (0, 8) or k in (4, 12) and not shut or k in (3, 11) and shut:
            kick(t, 1.08), lubdub(t, 0.9)
        if k in (4, 12):
            snare(t, 0.42 + 0.1 * p), clap(t, 0.25)
        hat(t, (0.15, 0.06, 0.17, 0.07)[k % 4])
        if k % (4 if shut else 2) == 0:
            reese(t, root + 12 + (1 if k == 12 and shut else 0), B * (0.95 if shut else 0.45), 0.6, 700 + 500 * p)
        if k % 8 == 0:
            keys(t, ns, 1.8 * B, 0.06), strings(t, ns[1] + 12, 1.9 * B, 0.045, 2800)
        if p < 0.38 or s % 2 == 0 and p < 0.7 or s % 4 == 0:
            pulse(t, ns[(s * 5) % 3] + 24, B * 0.2, 0.055, 0.125, 0.6 * (-1) ** s, 0, 0, 8)
        if not shut:
            lead(s, 1.05)
        else:  # only the notes on the beat are left, and they drag
            for m, d in notes(s):
                if s % 4 == 0:
                    pulse(t, m, B * 1.05, 0.2, 0.5, -0.2, 0.02, 2.5, 1.2), pulse(t, m - 11.85, B * 1.05, 0.15, 0.25, 0.2, 0.02, 2.5, 1.2)


def swell(a, b):
    climb(a * BAR, (b - a) * 4, (30, 42), ((58, 61, 66), (61, 66, 70)), 0.9)
    for s in steps(a, b):
        if s % 4 == 0:
            lubdub(tm(s), 0.9)
        lead(s, 0.85, 0, 1.5, 0.02)


def storm(a, b):
    """The arrhythmia: the tune at double speed, as the orchestra ends it, but the kicks land where no beat should be and a second copy limps behind, half a tone off."""
    n = int(round(a * 16))
    hits = {0, 3, 5, 8, 10, 13, 14, 16, 19, 22, 23, 26, 28, 30, 31, 32, 35, 37, 38, 39}
    fast = {e: (m, d) for e, m, d in HOME}
    for s in steps(a, b):
        i, t = s - n, tm(s)
        if i in hits:
            kick(t, 1.12), lubdub(t, 0.6)
        if i % 8 == 4:
            snare(t, 0.6), clap(t, 0.4)
        hat(t, 0.2)
        root = (CH_HOME[min(i, 31) // 4] if i < 32 else BM)[0]
        if i % 2 == 0:
            reese(t, root + (0, 0, 1, 0)[(i // 2) % 4], B * 0.46, 0.72, 1100 + 900 * (i % 4 == 0)), reese(t, root + 12, B * 0.46, 0.25, 2400)
        if i in fast:
            m, d = fast[i]
            d = d * B / 4
            pulse(t, m + 12, d * 0.95, 0.25, 0.5, -0.25, 0, 0, 2), pulse(t, m, d * 0.95, 0.2, 0.25, 0.25, 0, 0, 2), strings(t, m + 12, d * 0.8, 0.07, 5200)
            pulse(t + 1.5 * B / 2, m + 13, d * 0.8, 0.07, 0.125, 0.7, 0, 0, 5)
        if i >= 32:  # stuck on the last hit
            m = (71, 66, 72, 66, 71, 65, 72, 66)[i - 32]
            pulse(t, m + 12, B * 0.2, 0.24, 0.5, -0.25, 0, 0, 4), pulse(t, m, B * 0.2, 0.2, 0.25, 0.25, 0, 0, 4), strings(t, m + 12, B * 0.2, 0.07, 5200)
        if i % 8 == 0:
            strings(t, 71 + (i // 8) % 2, 1.95 * B, 0.06, 3800), strings(t, 66 - (i // 8) % 2, 1.95 * B, 0.05, 3800)


def down(a, b):
    def play(t, m, g):
        pulse(t, m, B / 4 * 0.95, 0.22, 0.5, 0, 0, 0, 3), strings(t, m, B / 4 * 0.9, 0.05, 4000), reese(t, 35, B / 4 * 0.9, 0.45, 850)
    tumble(a * BAR, (83, 78, 74, 78, 71, 66, 62, 66), play)


def still(a, b):
    """After he falls: heartbeats further and further apart, and the first notes of the tune at half speed, as a hum."""
    for s in steps(a, b):
        t, i = tm(s), s - int(a * 16)
        if i in (0, 5, 12):
            lubdub(t, 1.0 - i * 0.03)
        if i % 8 == 0:
            keys(t, (47, 54, 59), 1.9 * B, 0.085), sub(t, 35, 1.9 * B, 0.34)
        if i % 4 == 0:
            kick(t, 0.45)
        shaker(t, 0.05)
        if i % 4 == 0 and i < 32:
            m = (59, 61, 62, 64, 66, 62, 66, None)[i // 4]
            if m:
                long = B * (1.95 if i == 24 else 1.02)
                vox(t, m, long, 0.15, "o", "u", 0.1, 2.5), pulse(t, m, long, 0.07, 0.5, -0.1, 0.01, 2.0, 1.4, 2400)


scene(0, 2.5, with_(house, lambda s: drunk(s, 1.1)))
scene(2.5, 5, with_(lambda a, b: house(a, b, 1.0, 1.3, 1.0, 0.8, 0, 0.5), lambda s: wired(s, 1.3, 12)))
scene(5, 6.5, with_(house, lambda s: drunk(s, 0.85), lambda s: wired(s, 0.75, 12)))
scene(6.5, 7.5, enzyme)
scene(7.5, 10, fuse)
scene(10, 13, drop)
scene(13, 15, with_(lambda a, b: house(a, b, 1.05, 1.0, 1.05, 1.1, 0.35, 0.4), lambda s: drunk(s, 1.0, 0, 1.1, 2.0, 0.02), lambda s: lead(s, 0.5)))
scene(15, 17, rounds)
scene(17, 19, alone, lead=0.25)
scene(19, 21, race)
scene(21, 24.5, gates)
scene(24.5, 25.5, swell)
scene(25.5, 28, storm)
scene(28, 28.5, down)
scene(28.5, 30.5, still)
scene(30.5, 32.5, with_(house, lambda s: drunk(s, 1.1)), 2.0, lead=0.25)

# what happens on top
at = lambda b: b * BAR


def coin(t0, g=0.13, m=83):
    """Two glasses, as a console would do it."""
    pulse(t0, m, 0.07, g, 0.25, -0.2, 0, 0, 2), pulse(t0 + 0.07, m + 7, 0.5, g, 0.25, 0.2, 0, 0, 7)


def sniff(t0, g=0.28):
    x = tt(0.55)
    k = x / 0.55
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 5200]) * k ** 1.5 * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


coin(at(0) + 0.45), sniff(at(2.5) + 0.75), coin(at(15) + 0.3), sniff(at(16) + 0.25, 0.24), coin(at(30.5) + 0.3)
for u in (0, 1, 2, 3):  # the enzyme closes: one cut, then three joins
    t0 = at(6.5 + u) + 0.94
    boom(t0, 0.3)
    for i, m in enumerate((78, 66) if u == 0 else (66, 70, 73, 78)):
        pulse(t0 + 0.05 * i, m + 12, 0.25, 0.09, 0.25, 0.3 * (-1) ** i, 0, 0, 7)
riser(at(7), 0.5 * BAR, 0.3), riser(at(8.75), 1.25 * BAR, 0.5), boom(at(10), 0.8), boom(at(13), 0.5), boom(at(17), 0.5), boom(at(21), 0.5), boom(at(25.5), 1.1), boom(at(28.5), 0.9), riser(at(29.75), 0.75 * BAR, 0.45)
for i in range(4):  # the four gates shut
    boom(at(22.3 + 0.36 * i), 0.28), pulse(at(22.3 + 0.36 * i), 59 - i * 3, 0.5, 0.11, 0.5, 0.4 * (-1) ** i, 0, -3, 5)
sweep(curve((0, 11000), (16, 12000), (17.2, 5000), (19, 8000), (24, 11000), (25.4, 15000), (28.1, 15000), (28.7, 1700), (29.8, 1600), (30.6, 11000), (32.5, 11000)), "synth", "bass")
seasick(curve((0, 0), (10, 0), (13, 0.1), (15, 0.22), (17, 0.3), (19, 0.2), (22, 0.3), (25.4, 0.5), (25.6, 0.8), (28, 0.8), (29, 0.3), (30.5, 0), (32.5, 0)), "synth")
double(curve((0, 0), (12, 0), (14, 0.25), (17, 0.35), (21, 0.3), (25.4, 0.5), (25.6, 0.6), (28, 0.6), (29, 0.35), (30.5, 0), (32.5, 0)), "synth")
dirt(curve((0, 0), (9, 0), (13, 0.1), (17, 0.22), (21, 0.3), (24.5, 0.45), (25.4, 0.55), (25.6, 0.9), (28.1, 0.9), (28.7, 0.1), (30.5, 0), (32.5, 0)), "synth", "bass")
ride(curve((0, 0.84), (2.4, 0.84), (2.6, 0.95), (6.5, 0.92), (9.9, 0.84), (10.05, 0.76), (13, 0.8), (17, 0.76), (21, 0.75), (25.3, 0.76), (25.55, 1.14), (28.1, 1.14), (28.7, 0.84), (32.5, 0.84)), "kick", "synth", "bass", "fx")
LEVEL = dict(kick=0.8, bass=1.3, synth=1.45, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    """A coin, a riser, and two beats that run up to the first note."""
    coin(L, 0.18), riser(L - 0.6, 0.6, 0.9), boom(L, 0.6)
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 4):
            kick(t, 0.95)
        if k == 4:
            snap(t, 0.5), clap(t, 0.3)
        shaker(t, (0.08, 0.05, 0.13, 0.06)[k % 4])
        if k in (0, 2, 5, 6):
            round_bass(t, 30 + 12 * (k in (2, 6)), B / 4 * 0.9, 0.44), tri(t, 42, B / 4 * 0.9, 0.2)
        pulse(t, (66, 70, 73, 78, 73, 70, 66, 61)[k], B * 0.22, 0.09, 0.25, 0.4 * (-1) ** k, 0, 0, 6)
    for k in bus:
        bus[k] *= LEVEL[k]


master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.4))
