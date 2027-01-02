"""Soundtrack of the pink c*ke short (picture: pink.mjs), written shot by shot as one piece.

The tune is the Dance of the Sugar Plum Fairy (Tchaikovsky, The Nutcracker, 1892; he died in 1893, so it is free to use), written out here as a pixel club track: no recording, sample or later arrangement is used. One bar of the score is one bar here, at 128 BPM.
The shape: an opening that is fun (0 to 5), three drugs with three voices (5 to 12.5), the good hour (12.5 to 15.5), a climb that goes up a key with every picture (15.5 to 25), the crisis (25 to 27), a fall, a slow mending, and the last line of the tune back in the booth (33 to 35), which the title card leads round to the first.
The tune is never looped: each scene takes the next stretch of it, or the same stretch changed in speed, key and voice."""
import sys

import numpy as np

import synth
from console import chip, pulse, tri
from synth import B, SR, balance, boom, bus, clap, climb, curve, dirt, double, ducking, fade, flt, hat, hz, keys, kick, lubdub, master, pad, put, reese, ride, riser, round_bass, scene, seasick, shaker, snap, snare, stab, strings, sub, sweep, tt, tumble, vox

BARS, BAR = 35, 4 * B
DUR = BARS * BAR
synth.start(DUR, 1892)
rnd = synth.rnd
tm, at = (lambda s: s * B / 4), (lambda b: b * BAR)

# the tune, eight bars: (eighth in the bar, note, length)
T = [[(2, 79, 1), (3, 76, 1), (4, 79, 2), (6, 78, 2)], [(0, 75, 2), (2, 76, 2), (4, 74, 1), (5, 74, 1), (6, 74, 2)], [(0, 73, 1), (1, 73, 1), (2, 73, 2), (4, 72, 1), (5, 72, 1), (6, 72, 2)], [(0, 71, 1), (1, 76, 1), (2, 72, 1), (3, 76, 1), (4, 71, 4)],
     [(2, 67, 1), (3, 64, 1), (4, 67, 2), (6, 66, 2)], [(0, 72, 2), (2, 71, 2), (4, 79, 1), (5, 79, 1), (6, 79, 2)], [(0, 78, 1), (1, 78, 1), (2, 78, 2), (4, 76, 1), (5, 76, 1), (6, 76, 2)], [(0, 75, 1), (1, 78, 1), (2, 76, 1), (3, 78, 1), (4, 76, 4)]]
AT = {b * 16 + e * 2: (m, d) for b, r in enumerate(T) for e, m, d in r}
CH = [(40, (52, 55, 59)), (40, (52, 55, 59)), (45, (52, 57, 60)), (47, (51, 54, 57)), (40, (52, 55, 59)), (43, (50, 55, 59)), (47, (54, 57, 63)), (40, (52, 55, 59))]


class Line:
    """A stretch of the tune for one scene: from bar `src` of it, `rate` times as fast, moved by `key` semitones."""
    def __init__(self, a, src, rate=1, key=0):
        self.a, self.src, self.rate, self.key = round(a * 16), src * 16, rate, key

    def where(self, s):
        return (self.src + (s - self.a) * self.rate) % 128

    def note(self, s):
        n = AT.get(self.where(s))
        return n and (n[0] + self.key, n[1] * B / 2 / self.rate)

    def chord(self, s):
        root, ns = CH[int(self.where(s) // 16)]
        return root + self.key, tuple(n + self.key for n in ns)


def go(a, b):
    """Every sixteenth of a scene: (count from its start, place in the bar, time, how far through 0..1)."""
    n = round(a * 16)
    for s in range(n, round(b * 16)):
        yield s, s - n, (s - n) % 16, tm(s), (s - n) / (round(b * 16) - n)


# ---- voices for the tune ----
def bell(t, m, d, g=1.0, pan=0.0):
    """A music box out of a console: a thin square with a glass ring above it."""
    pulse(t, m, min(d, 0.5), 0.17 * g, 0.25, pan, 0, 0, 5), pulse(t, m + 12, min(d, 0.4), 0.09 * g, 0.125, -pan, 0, 0, 7)
    x = tt(0.9)
    put("synth", t, fade(np.sin(2 * np.pi * hz(m + 12) * x) * np.exp(-x * 5) + 0.4 * np.sin(2 * np.pi * hz(m + 12) * 2.76 * x) * np.exp(-x * 11)), 0.07 * g, pan)


def numb(t, m, d, g=1.0):
    """K*tamine: low, round, late, and it slides into every note."""
    vox(t + 0.03, m - 24, d * 1.05, 0.26 * g, "o", "u", -0.1, 4), pulse(t + 0.03, m - 24, d, 0.15 * g, 0.5, 0.1, 0.012, 4, 1.2, 1500), pulse(t + 0.03, m - 12, d, 0.06 * g, 0.5, 0.2, 0.012, 4, 1.4, 1800)


def warm(t, m, d, g=1.0):
    """M*MA: wide, in thirds, everything glowing."""
    for dm, pan, k in ((0, -0.35, 1), (0.08, 0.35, 1), (-4, 0.5, 0.55), (-12, 0, 0.5)):
        pulse(t, m + dm, d * 0.98, 0.14 * g * k, 0.5, pan, 0.007, 0.6, 1.3, 5200)
    vox(t, m - 12, d, 0.12 * g, "a", "o", 0, 1)


def tick(t, m, d, g=1.0, n=None):
    """Caffeine: every note is hammered in sixteenths."""
    for i in range(n or max(1, round(d / (B / 4)))):
        pulse(t + i * B / 4, m + 12 * (i % 2), B * 0.16, (0.19 - 0.05 * (i % 2)) * g, 0.125, 0.45 * (-1) ** i, 0, 0, 8)


def full(t, m, d, g=1.0):
    pulse(t, m, d * 0.95, 0.18 * g, 0.5, -0.3, 0.005, 0.4, 2), pulse(t, m + 0.09, d * 0.95, 0.15 * g, 0.25, 0.3, 0.005, 0.4, 2), pulse(t, m + 12, d * 0.9, 0.07 * g, 0.125, 0, 0, 0, 3), strings(t, m, d, 0.03 * g, 4200)


FLOOR = []


def bed(s, i, k, t, root, g=1.0, foot=1.0, low=1.0, sand=1.0):
    """What every scene up to the crisis stands on, so that the night is one piece: the same kick, the same rocking bass, the same shaker."""
    FLOOR.append((s, k, t, root - 12 if root > 47 else root, foot, low, sand))


def lay_floor():
    """All of it in one go, over the scene lines: the bass note that starts before a line is still sounding after it, and the last one before a line walks to the next root."""
    for (s, k, t, root, foot, low, sand), nxt in zip(FLOOR, FLOOR[1:] + [None]):
        near = next((v for v in FLOOR if 0 < v[0] - s <= 2 and v[3] != root), None)
        one_bed(s, k, t, root, foot, low, sand)
        if near and (near[0] - s) == 1 and low: round_bass(t, near[3] - 1 if near[3] > root else near[3] + 1, B * 0.27, 0.34 * low)


def one_bed(s, k, t, root, foot, low, sand):
    if foot and k % 4 == 0: kick(t, foot)
    shaker(t, (0.08, 0.05, 0.13, 0.06)[k % 4] * sand)
    if low and k in (0, 3, 6, 8, 11, 14):
        r, d = root + (12 if k in (3, 6, 11, 14) else 0), B * (0.72 if k in (0, 3, 8, 11) else 0.48)
        round_bass(t, r, d, 0.42 * low), tri(t, r, d, 0.19 * low)


# ---- the scenes ----
def booth(src, tired=0.0, out=False):
    """The club booth: a bouncing bass, claps, a music box. tired: the second visit, lower and duller. out: the last line, ends at home."""
    def play(a, b):
        L = Line(a, src)
        for s, i, k, t, p in go(a, b):
            root, ns = L.chord(s)
            bed(s, i, k, t, root, foot=1 - 0.15 * tired, sand=1 - 0.5 * tired)
            if k % 8 == 4: clap(t, 0.3), snap(t, 0.45 * (1 - tired))
            if k % 4 == 2: hat(t, 0.16 * (1 - 0.6 * tired), 0.08)
            if k in (2, 7, 10, 15) and not tired: chip(t, [n + 12 for n in ns], B * 0.35, 0.045, 0.25, 0.35 * (-1) ** i)
            if tired and k in (0, 8): keys(t, ns, 1.8 * B, 0.08)
            n = L.note(s)
            if n: (warm(t, n[0] - 12, n[1], 0.8), bell(t, n[0], n[1], 0.55)) if tired else bell(t, *n, 1.25)
    return play


def lines(a, b):
    """She bends down. The floor goes quiet round each line: the tune runs up with the powder, then the beat answers."""
    L = Line(a, 1.5)
    for s, i, k, t, p in go(a, b):
        u = i * B / 4
        pull = 0.7 < u < 1.6 or 1.85 < u < 2.65
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=0.4 if pull else 1.0, low=0.75 if pull else 1)
        if not pull:
            if i % 8 == 4: snap(t, 0.5), clap(t, 0.3)
        if pull:  # the powder on its way up
            pulse(t, 64 + 3 * (i % 8) + (4 if u > 1.8 else 0), B * 0.2, 0.05 + 0.02 * (i % 8), 0.125, 0.5 * (-1) ** i, 0, -2, 6)
        else: hat(t, 0.09, 0.05)
        n = L.note(s)
        if n: bell(t, n[0], n[1], 1.15), pulse(t, n[0] - 12, n[1] * 0.9, 0.08, 0.5, 0, 0, 0, 2.5)


def dye(a, b):
    """In the nose: every drop of pink rings twice, off a wet wall. No drum but a soft foot, a bass that drips."""
    L = Line(a, 3.5)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=0.85, low=0.8, sand=0.7)
        if k % 8 == 4: snap(t, 0.45)
        if i % 3 == 0: pulse(t, ns[(i // 3) % 3] + 24, B * 0.18, 0.055, 0.125, 0.7 * (-1) ** i, 0, 3, 9)
        if i % 8 == 0: pad(t, 1.9 * B, [n + 12 for n in ns], 0.03, 1600)
        n = L.note(s)
        if n:
            m = n[0] + (12 if n[0] < 74 else 0)
            for e in range(3): bell(t + e * 0.75 * B / 2, m, 0.3, 1.1 * 0.5 ** e, 0.6 * (-1) ** e)


def three(a, b):
    """Three strangers in the blood: the tune is passed from voice to voice, half a bar each, over a broken beat."""
    L = Line(a, 5)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=1.0)
        if k % 8 == 4: snare(t, 0.2), snap(t, 0.45)
        if k in (0, 3, 8, 11): reese(t, root, B * 0.6, 0.22, 500)
        if k == 0: keys(t, ns, 3.5 * B, 0.06)
        n = L.note(s)
        if n: [lambda: numb(t, n[0] + 12, n[1], 1.0), lambda: warm(t, n[0], n[1], 0.9), lambda: tick(t, n[0], n[1], 1.0), lambda: full(t, n[0], n[1], 0.8)][i // 8]()


def gates(a, b):
    """K*tamine: half speed, half the beat, and the tune sinks two octaves. Each plug lands with a thud."""
    L = Line(a, 0.125, 0.5)
    for s, i, k, t, p in go(a, b):
        root, ns = 40, (52, 55, 59) if i < 16 else (52, 57, 60)
        bed(s, i, k, t, root, foot=(1.0 if k % 8 == 0 else 0.35 * (i < 8)), low=0.55, sand=0.6)
        if k % 8 == 4: snap(t, 0.3)
        if k % 8 == 0: sub(t, root - 1 * (i >= 24), 1.9 * B, 0.3), pad(t, 1.95 * B, [n - 0.15 * (i // 8) for n in ns], 0.05, 700)
        if k in (3, 11): chip(t, ns, B * 0.5, 0.03, 0.5, 0.5)
        n = L.note(s)
        if n: numb(t, n[0], n[1], 1.25)


def pour(a, b):
    """M*MA: the light comes on. Wide chords in the major, pushed along by the off-beat, the tune in thirds, and more of everything each half bar."""
    L = Line(a, 4)
    chords = ((43, (55, 59, 62)), (50, (54, 57, 62)), (48, (55, 60, 64)), (43, (55, 59, 62)))
    for s, i, k, t, p in go(a, b):
        root, ns = chords[i // 8]
        bed(s, i, k, t, root, foot=0.9 + 0.15 * p)
        if i % 8 == 4: clap(t, 0.15 + 0.2 * p), snap(t, 0.4)
        if i % 4 == 2: stab(t, B * 0.55, [n + 12 for n in ns], 0.05 + 0.03 * p, 2200 + 2600 * p), hat(t, 0.1 + 0.1 * p, 0.1)
        if i % 8 == 0: strings(t, ns[2] + 12, 1.95 * B, 0.03 + 0.03 * p, 3600), strings(t, ns[0] + 12, 1.95 * B, 0.025, 3600)
        if i >= 16: pulse(t, ns[i % 3] + 24, B * 0.2, 0.05 * p, 0.25, 0.6 * (-1) ** i, 0, 0, 8)
        n = L.note(s)
        if n: warm(t, n[0], n[1], 1.05)


def awake(a, b):
    """Caffeine: a clock. Dry sixteenths, no chords at all, the tune hammered out like a typewriter."""
    L = Line(a, 2, 1, 0)
    for s, i, k, t, p in go(a, b):
        root, _ = L.chord(s)
        bed(s, i, k, t, root, foot=1.0, low=0.9)
        if i % 8 == 4: snap(t, 0.45)
        hat(t, 0.13 if i % 2 else 0.08, 0.03)
        tri(t, root + 12 * (i % 2), B * 0.16, 0.22)
        n = L.note(s)
        if n: tick(t, n[0], n[1], 1.75)
        elif i % 2 == 0: pulse(t, 88, 0.03, 0.06, 0.125, 0.5 * (-1) ** (i // 2), 0, 0, 30)


def floor_(a, b):
    """The good hour: the whole floor. Everyone sings the opening line at once, but two hands pull at it: the low voice drags while the high one rushes."""
    L = Line(a, 0)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=1.1, low=1.1, sand=1.2)
        if i % 8 == 4: clap(t, 0.4), snare(t, 0.3)
        if i % 4 == 2: hat(t, 0.2, 0.08)
        if k in (0, 3, 6, 8, 11, 14): reese(t, root, B * 0.4, 0.3, 900)
        if k in (0, 3, 6, 10, 12): stab(t, B * 0.4, [n + 12 for n in ns], 0.07, 4200)
        pulse(t, (ns + (ns[0] + 12,))[i % 4] + 12, B * 0.2, 0.05, 0.25, 0.6 * (-1) ** i, 0, 0, 9)
        n = L.note(s)
        if n: full(t, *n, 1.15), numb(t + 0.03, n[0], n[1], 0.6), tick(t, n[0], n[1], 0.4)


def racing(a, b):
    """The heart: nothing but its own beat, doubled, and a tune short of breath."""
    L = Line(a, 2)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=1.05)
        if i % 4 == 0: lubdub(t, 1.0)
        if i % 8 == 4: snap(t, 0.45)
        if i % 4 == 2: kick(t, 0.55), lubdub(t, 0.6)
        if i % 4 == 3: shaker(t, 0.15)
        if i % 2 == 0: reese(t, root, B * 0.4, 0.4, 600 + 500 * p)
        n = L.note(s)
        if n: pulse(t, n[0], B * 0.2, 0.22, 0.25, 0, 0, 0, 6), pulse(t, n[0] - 12, B * 0.2, 0.16, 0.5, 0, 0, 0, 6)


def climbing(a, b):
    """A new bag: one short turn of the tune goes up a step every half bar, and the kick leaves the room so the climb can be heard."""
    for s, i, k, t, p in go(a, b):
        st = i // 8
        j = i % 8
        bed(s, i, k, t, 41 + st, foot=0.95)
        if i % 8 == 4: snap(t, 0.45)
        if p > 0.3: clap(t, 0.06 + 0.16 * p * (i % 2 == 0))
        if i % 2 == 0: reese(t, 41 + st, B * 0.42, 0.2 + 0.2 * p, 500 + 700 * p)
        if j == 0: pad(t, 1.95 * B, [n + st for n in (53, 56, 60, 65)], 0.05, 1200 + 1500 * p)
        m = (68, None, 65, None, 68, None, 67, 68)[j]
        if m: warm(t, m + st, B * 0.48, 1.0), pulse(t, m + st + 12, B * 0.3, 0.07, 0.125, 0.3, 0, 0, 5)


def flooding(a, b):
    """Serotonin pours and does not stop: falling water in sixteenths, string chords that keep rising, the tune wide over the top, a key higher."""
    L = Line(a, 4.125, 1, 3)
    top = (58, 62, 67, 70)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=1.0, low=0.8, sand=1.2)
        if i >= 16 and i % 4 == 2: kick(t, 0.6)
        if i % 8 == 4: snare(t, 0.35 + 0.15 * p), clap(t, 0.25)
        for q in (0, 1): pulse(t + q * B / 8, top[(-i * 2 - q) % 4] + 12 * (2 - ((i * 2 + q) // 4) % 3) + (i // 8), B * 0.12, 0.045 + 0.05 * p, 0.125, 0.8 * (-1) ** (i + q), 0, 0, 9)
        if i % 8 == 0:
            for n in (43, 55, 62, 67): strings(t, n + (i // 8), 1.97 * B, 0.03 + 0.035 * p, 2200 + 2600 * p)
        n = L.note(s)
        if n: full(t, n[0] + (12 if n[0] < 73 else 0), n[1], 0.9 + 0.3 * p)


def trembling(a, b):
    """She cannot stop shaking: no note holds still, and the kick trips in threes."""
    L = Line(a, 2, 1, 4)
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        bed(s, i, k, t, root, foot=1.0, low=0.7)
        if i % 3 == 2: kick(t, 0.6)
        if i % 8 == 4: snare(t, 0.45)
        for q in range(3): shaker(t + q * B / 12, 0.1 + 0.08 * p)
        if i % 3 == 0: reese(t, root - 12 if root > 47 else root, B * 0.55, 0.45, 800)
        n = L.note(s)
        if n:
            for q in range(max(2, round(n[1] / (B / 8)))): pulse(t + q * B / 8, n[0] + (0.5 if q % 2 else -0.3), B * 0.11, 0.24, 0.5 if q % 2 else 0.25, 0.5 * (-1) ** q, 0, 0, 4), pulse(t + q * B / 8, n[0] - 12, B * 0.1, 0.1, 0.5, 0, 0, 0, 4)


def nerves(a, b):
    """Down the spine: runs that start higher every half bar and arrive faster, over a marching snare."""
    for s, i, k, t, p in go(a, b):
        st = i // 8
        if i % 4 == 0: kick(t, 1.05)
        snare(t, (0.34 if i % 4 == 0 else 0.13) + 0.14 * p)
        if i % 4 == 0: reese(t, 45 + st, B * 0.9, 0.5, 700 + 700 * p), stab(t, B * 0.5, [57 + st, 60 + st, 64 + st], 0.06 + 0.03 * p, 3000)
        for q in (0, 1):
            j = (i % 8) * 2 + q
            pulse(t + q * B / 8, (93, 91, 88, 87, 84, 81, 80, 76, 75, 72, 69, 68, 64, 63, 60, 57)[j] + st, B * 0.13, 0.17 + 0.04 * p, 0.25, 0.8 * (1 - j / 8), 0, 0, 6)


def locked(a, b):
    """Stiff: the whole band clenched on the one chord that wants to go home (B seventh), harder and closer together, while a siren of strings is wound up under it. The last beat is all roll."""
    n = round((b - a) * 16)
    hits = {0, 4, 7, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23}
    for s, i, k, t, p in go(a, b):
        if i in hits: kick(t, 1.1), stab(t, B * 0.22, [59, 63, 66, 69], 0.1 + 0.05 * p, 2600 + 3000 * p), reese(t, 47, B * 0.24, 0.65, 1100), snare(t, 0.3 + 0.25 * p)
        if i >= 16: hat(t, 0.15)
        if i >= n - 4: snare(t + B / 8, 0.5)
        if i % 4 == 0: strings(t, (71, 72, 74, 75, 77, 78)[i // 4], 1.02 * B, 0.05 + 0.04 * p, 3600), strings(t, (63, 64, 66, 66, 69, 71)[i // 4], 1.02 * B, 0.05 + 0.03 * p, 3600)
        if i in (2, 5, 8, 11, 13, 15): tick(t, 83, B * 0.25, 1.2, 1)


def syndrome(a, b):
    """The crisis: the whole tune at double speed, in full, torn and wide, every part of the band at once, and a second copy half a tone off chasing it."""
    L = Line(a, 0, 2, 0)
    hits = {0, 3, 4, 6, 8, 11, 12, 14, 15}
    for s, i, k, t, p in go(a, b):
        root, ns = L.chord(s)
        if k in hits or i > 23: kick(t, 1.15)
        if i % 8 == 4 or i > 27: snare(t, 0.65), clap(t, 0.45)
        hat(t, 0.24, 0.07)
        r = root - 12 if root > 46 else root
        reese(t, r + (1 if k in (6, 14) else 0), B * 0.24, 0.8, 1300 + 900 * (i % 4 == 0))
        if i % 4 == 0: stab(t, B * 0.8, ns, 0.1, 5000), strings(t, ns[2] + 24, 0.98 * B, 0.07, 5200), strings(t, ns[0] + 24, 0.98 * B, 0.06, 5200), lubdub(t, 0.7)
        for q in (0, 1): pulse(t + q * B / 8, ns[(i * 2 + q) % 3] + 24 + 12 * (q & i & 1), B * 0.11, 0.08, 0.125, 0.8 * (-1) ** (i + q), 0, 0, 8)
        n = L.note(s)
        if n:
            full(t, n[0], n[1], 2.1), full(t, n[0] + 12, n[1], 0.9)
            pulse(t + B * 0.375, n[0] + 1, n[1] * 0.8, 0.09, 0.25, 0.8, 0, 0, 4)


def down(a, b):
    def play(t, m, g):
        pulse(t, m, B / 4 * 0.95, 0.24, 0.5, 0, 0, 0, 3), strings(t, m, B / 4 * 0.9, 0.05, 4000), reese(t, 40, B / 4 * 0.9, 0.45, 850)
    tumble(a * BAR, (88, 83, 79, 76, 75, 71, 67, 64), play)


def floorboards(a, b):
    """On the floor: a slow heart, a low chord, and the first four notes of the tune as somebody humming far away."""
    for s, i, k, t, p in go(a, b):
        if i in (0, 9, 18): lubdub(t, 1.1 - 0.02 * i), sub(t, 40, 1.9 * B, 0.4)
        if i == 0: pad(t, (b - a) * BAR * 0.98, (40, 47, 55, 59), 0.06, 600)
    for q, m, d in ((4, 67, 2), (6, 64, 2), (8, 67, 4), (12, 66, 4), (16, 63, 6)):
        t = at(a) + q * B / 4
        vox(t, m, d * B / 4 * 1.05, 0.2, "u", "o", 0, 2), pulse(t, m, d * B / 4, 0.06, 0.5, 0, 0.01, 1, 1.2, 1600)


def cooling(a, b):
    """Cold water: long open chords in the major, slow drops falling one by one, the heart evening out."""
    for s, i, k, t, p in go(a, b):
        if i % 8 == 0:
            root, ns = ((43, (55, 59, 62, 66)), (48, (55, 59, 64, 67)), (45, (55, 60, 64, 67)), (47, (54, 57, 64, 66)))[i // 8]
            pad(t, 2 * B, [n + 12 for n in ns], 0.05, 1500), keys(t, ns, 1.95 * B, 0.1), sub(t, root, 1.9 * B, 0.34), lubdub(t, 0.55)
            for q, n in enumerate(reversed(ns)): bell(t + (2 * q + 1) * B / 4 * 1.0, n + 24, 0.5, 0.42, 0.6 * (-1) ** q)
        if i % 4 == 0: shaker(t, 0.05)


def clearing(a, b):
    """Next day: a music box on its own, half speed, clean; the beat comes back in on tiptoe."""
    L = Line(a, 4.125, 0.5)
    for s, i, k, t, p in go(a, b):
        root, ns = CH[4] if i < 16 else CH[3]
        if i % 16 == 0: keys(t, ns, 3.9 * B, 0.09), round_bass(t, root, 3 * B, 0.3)
        if i >= 8 and i % 4 == 0: kick(t, 0.3 + 0.5 * p)
        if i >= 16 and i % 4 == 2: hat(t, 0.1 * p, 0.05)
        if i >= 16: shaker(t, 0.1 * p)
        if i >= 20 and i % 4 == 0: snap(t, 0.35 * p)
        if i >= 24: pulse(t, (59, 63, 66, 69, 71, 75, 78, 81)[i - 24], B * 0.2, 0.1, 0.25, 0.4 * (-1) ** i, 0, 0, 6)
        n = L.note(s)
        if n: bell(t, n[0] + 12, n[1], 1.3), pulse(t, n[0], n[1], 0.05, 0.5, 0, 0.004, 0, 1.4, 2400)


# ---- the joins: nothing stops at a line ----
def swell(b, ns, g=1.0, before=0.5, after=0.6):
    """A chord both sides share, breathing in before the line and out after it."""
    d = (before + after) * BAR
    x = tt(d)
    k = x / d
    top = before / (before + after)
    e = np.where(k < top, np.sin(np.pi / 2 * k / top) ** 2, np.maximum(0, np.cos(np.pi / 2 * (k - top) / (1 - top))) ** 1.5)
    for n, m in enumerate(ns):
        p = 2 * np.pi * hz(m) * x
        v = sum(np.sin(q * p * (1 + 0.0015 * w) + w) / q for q in range(1, 9) for w in (-1, 1))
        put("synth", at(b) - before * BAR, v * np.clip(e, 0, 1), 0.021 * g, 0.5 * (-1) ** n)


def run_in(b, ms, voice, g=0.6):
    """The next scene's own voice comes in early and walks up to its first note."""
    for q, m in enumerate(ms):
        voice(at(b) - (len(ms) - q) * B / 4, m, B / 4, g * (0.55 + 0.45 * (q + 1) / len(ms)))


def brush(b, g=1.0):
    """A breath drawn in and let go: no hole above the drums."""
    for t0, d, e in ((at(b) - B, B, lambda k: k ** 2), (at(b), 1.6 * B, lambda k: (1 - k) ** 2.5)):
        x = tt(d)
        put("fx", t0, flt(rnd.standard_normal(len(x)), "band", [2500, 9000]) * e(x / d), 0.05 * g)


thin = lambda t, m, d, g: pulse(t, m, d * 0.95, 0.17 * g, 0.25, 0.15, 0, 0, 4)
JOINS = [  # (bar, the chord both sides share, the walk into the next scene, its voice, how strong)
    (1.5, (64, 67, 71), (67, 69, 71, 74), bell, 1.0), (3.5, (59, 64, 67), (76, 79, 81, 83), bell, 1.2), (5, (59, 64, 67), (67, 69, 71, 74), full, 1.0),
    (7, (52, 59, 64), (71, 69, 67, 66), numb, 1.7), (9, (55, 59, 64), (55, 59, 62, 66), thin, 1.7), (11, (59, 64, 67), (76, 74, 76, 74), tick, 1.5),
    (12.5, (59, 64, 67), (71, 74, 75, 78), full, 1.8), (14.5, (57, 60, 64), (76, 75, 74, 73), thin, 1.2), (15.5, (55, 59, 64), (71, 69, 67, 66), warm, 1.4),
    (17, (53, 60, 65), (62, 64, 65, 67), warm, 1.2), (18.5, (55, 62, 67), (68, 69, 70, 72), full, 1.7), (20.5, (56, 63, 68), (74, 75, 76, 77), thin, 1.0),
    (22, (57, 64, 69), (84, 86, 88, 91), thin, 1.0), (23.5, (59, 66, 71), (71, 74, 78, 81), thin, 1.7), (25, (59, 63, 69), (75, 78, 81, 83), full, 1.0)]
scene(0, 1.5, booth(0), 0.3)
for a_, b_, part in ((1.5, 3.5, lines), (3.5, 5, dye), (5, 7, three), (7, 9, gates), (9, 11, pour), (11, 12.5, awake), (12.5, 14.5, floor_), (14.5, 15.5, racing), (15.5, 17, booth(4, 0.9)), (17, 18.5, climbing),
                     (18.5, 20.5, flooding), (20.5, 22, trembling), (22, 23.5, nerves), (23.5, 25, locked), (25, 27, syndrome), (27, 27.5, down), (27.5, 29, floorboards), (29, 31, cooling), (31, 33, clearing), (33, 35, booth(6))):
    scene(a_, b_, part, 0.35)
for b_, ns_, walk, voice_, g_ in JOINS:
    swell(b_, ns_, g_), run_in(b_, walk, voice_), brush(b_, 0.8)
swell(27, (64, 67, 71), 1.4, 0.3, 0.9), swell(27.5, (52, 59, 64), 1.6, 0.4, 1.2)
swell(29, (55, 59, 62, 66), 2.2, 0.9, 1.0), run_in(29, (62, 66, 67, 71, 74, 78), bell, 0.45), swell(31, (59, 64, 67), 1.8, 0.7, 0.9), swell(33, (59, 63, 66), 1.4, 0.7, 0.5)
lay_floor()


# ---- what happens on top ----
def sniff(t0, d, g=0.3):
    x = tt(d)
    k = x / d
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 5400]) * (0.35 + 0.65 * k) * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


sniff(at(1.5) + 0.75, 0.85), sniff(at(1.5) + 1.85, 0.8), sniff(at(15.5) + 0.45, 0.6, 0.26), sniff(at(15.5) + 1.15, 0.6, 0.3)
for i, b0 in enumerate((0.55, 0.9, 1.25, 1.6)): boom(at(7) + b0, 0.25)  # the plugs land
riser(at(12), 0.5 * BAR, 0.45), boom(at(12.5), 0.7), riser(at(17.5), BAR, 0.35), boom(at(18.5), 0.5), riser(at(23.5), 1.5 * BAR, 0.8), boom(at(25), 1.2), boom(at(26), 0.6), boom(at(27.5), 0.9), riser(at(32.25), 0.75 * BAR, 0.4), boom(at(33), 0.4)
LOUD = [(0, 1.0), (1.2, 1.0), (1.8, 0.9), (3.3, 0.9), (3.8, 1.3), (4.9, 1.2), (5.5, 0.85), (9, 0.85), (10, 0.72), (10.9, 0.72), (11.3, 1.15), (12.2, 1.05), (12.8, 0.72), (14.2, 0.75), (14.8, 1.15), (15.6, 1.0), (17, 0.85), (18.5, 0.75), (22, 0.75), (23.5, 0.72), (24.9, 0.74), (25.05, 0.88), (27.2, 0.9), (28, 1.05), (29, 1.15), (31, 1.15), (33, 1.0), (35, 1.0)]
sweep(curve((0, 12000), (2.5, 12000), (4.5, 9000), (6, 9000), (7.8, 3200), (8.4, 3200), (9.8, 9000), (12.5, 14000), (14.5, 13000), (16.2, 7500), (17, 8000), (19, 12000), (22, 14000), (25, 16000), (27, 16000), (28.1, 2600), (29, 3600), (31, 9000), (33, 12000), (35, 12000)), "synth", "bass")
seasick(curve((0, 0), (5, 0), (7, 0.05), (7.5, 0.3), (8.8, 0.3), (9.2, 0), (12.5, 0), (14.5, 0.12), (17, 0.15), (20.5, 0.2), (23.5, 0.3), (25, 0.5), (27, 0.5), (28, 0.3), (29.5, 0), (35, 0)), "synth")
dirt(curve((0, 0), (12.5, 0), (14.5, 0.1), (15.5, 0.05), (18.5, 0.12), (22, 0.3), (24.9, 0.5), (25.05, 0.75), (27.2, 0.75), (27.7, 0.05), (29, 0), (35, 0)), "synth", "bass")
ride(curve(*LOUD), "kick", "synth", "bass", "fx")
LEVEL = dict(kick=0.8, bass=1.25, synth=1.45, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    """Two beats that lean on the chord before home and run up into the first note."""
    riser(L - 0.6, 0.6, 0.8), boom(L, 0.5)
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 4): kick(t, 0.95)
        if k == 4: snap(t, 0.5), clap(t, 0.3)
        shaker(t, (0.08, 0.05, 0.13, 0.06)[k % 4])
        if k in (0, 3, 6): round_bass(t, 35 + 12 * (k > 0), B * 0.4, 0.44), tri(t, 47, B * 0.4, 0.2)
        bell(t, (66, 69, 71, 75, 78, 75, 81, 83)[k], B * 0.3, 0.7, 0.4 * (-1) ** k)
    for k in bus: bus[k] *= LEVEL[k]


if __name__ in ("__main__", "episode"):
    master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.1 if 110 <= s < 130 else 0.4))
