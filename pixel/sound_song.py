"""Soundtrack for the short "What your brain keeps for 80 years": grandmother's song from the hour film, as a dance track that grows up with the listener.

D major. Heard through a wall before birth, bright in childhood, driven at thirteen, warm at seventeen, gone at thirty-one, hummed alone, then everything at once."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, bus, clap, ducking, fade, flt, growl, hat, hz, kick, lubdub, master, pad, pluck, put, reese, riser, roll, snare, stab, sub, tt

BARS = 38
BAR = 4 * B
synth.start(BARS * BAR, 80)
rnd = synth.rnd
# the song, in half beats: four bars
TUNE = [(0, 66, 2), (2, 69, 2), (4, 71, 2), (6, 69, 1), (7, 66, 1), (8, 67, 2), (10, 71, 2), (12, 69, 4), (16, 66, 2), (18, 69, 2), (20, 74, 2), (22, 73, 1), (23, 71, 1), (24, 69, 1), (25, 67, 1), (26, 66, 1), (27, 64, 1), (28, 62, 4)]
MAJ = [(50, 57, 66), (47, 54, 62), (43, 55, 62), (45, 57, 64), (50, 57, 66), (47, 54, 62), (52, 55, 59), (50, 57, 62)]  # two beats each
MIN = [(50, 57, 65), (46, 53, 62), (43, 55, 58), (45, 57, 64), (50, 57, 65), (46, 53, 62), (52, 55, 58), (50, 57, 62)]
minor = lambda m: m - 1 if m % 12 in (6, 11, 1) else m


def box(t0, m, g, pan=0.0):
    """Music box: grandmother's own voice in this."""
    d = tt(0.9)
    f = hz(m)
    put("synth", t0, fade((np.sin(2 * np.pi * f * d) + 0.4 * np.sin(2 * np.pi * 3.01 * f * d) * np.exp(-d * 9) + 0.16 * np.sin(2 * np.pi * 6.1 * f * d) * np.exp(-d * 22)) * np.exp(-d * 4.6), 0.001, 0.1), g, pan)


def hum(t0, m, d, g):
    """A closed-mouth hum: soft, a little unsteady."""
    x = tt(d)
    p = 2 * np.pi * np.cumsum(hz(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x * 3))) / SR
    put("synth", t0, fade((np.sin(p) + 0.42 * np.sin(2 * p) + 0.16 * np.sin(3 * p)) * np.minimum(1, x * 14), 0.02, 0.09), g)


def lead(t0, m, d, g):
    """The song at full height: wide bright saws."""
    x = tt(d)
    for j, det in enumerate((-0.008, 0.0, 0.007)):
        put("synth", t0, fade(flt(synth.saw(hz(m), x + 0.2 * j, det) + 0.5 * synth.saw(hz(m + 12), x + 0.1 * j, det), "low", 4200) * np.minimum(1, np.exp(-(x - d * 0.8) * 14)), 0.004, 0.03), g, 0.5 * (j - 1))


def song(bar, play, n=1.0, dark=False, keep=lambda i: True, up=0):
    """The part of the tune that belongs to this bar (n bars long)."""
    a = (bar % 4) * 8
    for i, (s, m, d) in enumerate(TUNE):
        if a <= s < a + 8 * n and keep(i):
            play((bar - bar % 4) * BAR + s * B / 2, (minor(m) if dark else m) + up, d * B / 2 * 0.95)


def chord(beat, dark=False):
    return (MIN if dark else MAJ)[int(beat // 2) % 8]


def groove(a, b, g=1.0, dark=False, cut=700, hats=True, stabs=True, back=True):
    """House kick, off-beat bass and chords, from beat a to beat b."""
    for s in range(int(a * 4), int(b * 4)):
        t, k, c = s * B / 4, s % 4, chord(s / 4, dark)
        root = c[0] - 12
        if k == 0:
            kick(t, 1.2 * g)
        elif k == 2 or (k == 3 and s % 16 in (7, 15)):
            reese(t, root + (12 if k == 3 else 0), B / 4 * 1.3, 0.62 * g, cut)
        if hats:
            hat(t, (0.05, 0.07, 0.2, 0.09)[k] * g)
        if back and s % 8 == 4:
            snare(t, 0.6 * g)
        if stabs and s % 16 in (3, 6, 11, 14):
            stab(t, B * 0.36, [m + 12 for m in c], 0.04 * g, 2200 if not dark else 1500)


def sparkle(a, b, g, dark=False):
    for s in range(int(a * 4), int(b * 4)):
        c = chord(s / 4, dark)
        pluck(s * B / 4, (c[0], c[1], c[2], c[1])[s % 4] + 24, g * (1 if s % 4 == 0 else 0.65), 0.6 * (-1) ** s, 3200, 0.2)


mb = lambda g, up=12: lambda t, m, d: (box(t, m + up, g, 0.15), box(t + 0.012, m, g * 0.5, -0.2))
# before birth: the whole band, through a wall
groove(0, 24, 0.9)
for bar in range(6):
    song(bar, mb(0.34)), song(bar, lambda t, m, d: lead(t, m, d, 0.035))
for i in range(0, 16):
    lubdub(i * B, 0.45)
sparkle(16, 24, 0.09)
n4, x = int(4 * BAR * SR), np.arange(synth.N) / SR
wall = np.clip((x - 3.75 * BAR) / (0.25 * BAR), 0, 1)[:, None]
for k, f in (("synth", 1500), ("fx", 1800), ("bass", 900), ("kick", 700)):
    bus[k][:] = flt(bus[k], "low", f) * (1 - wall) * 1.15 + bus[k] * wall
riser(3.25 * BAR, 0.75 * BAR, 0.8), boom(4 * BAR, 0.8)
# day one to seven: bright and bouncing
for bar in range(6, 14):
    groove(bar * 4, bar * 4 + 4, 1.0), song(bar, mb(0.36))
    pad(bar * BAR, BAR, [m + 12 for m in chord(bar * 4)], 0.014, 1500)
    if bar >= 8:
        sparkle(bar * 4, bar * 4 + 4, 0.1)
    if bar >= 11:
        song(bar, lambda t, m, d: lead(t, m, d, 0.05))
for i in range(6):  # small feet
    pluck((30 + i * 0.5) * B, (62, 66, 69, 74, 69, 78)[i], 0.24, 0.3 * (-1) ** i, 3600, 0.15)
boom(6 * BAR, 0.7), riser(13.25 * BAR, 0.75 * BAR, 0.7), roll(13.5 * BAR, 2, 0.6)
# thirteen: the same tune, darker, with parts of it cut away until only the song is left
boom(14 * BAR, 1.0)
for bar in range(14, 17):
    groove(bar * 4, bar * 4 + 4, 1.05, True, 900), song(bar, mb(0.3), dark=True)
    growl((bar * 4 + 2) * B, chord(bar * 4 + 2, True)[0] - 12, 2 * B * 0.95, 2 if bar < 16 else 4, 0.42)
    sparkle(bar * 4, bar * 4 + 4, 0.07, True)
for s in np.arange(60, 64, 0.5):  # snip
    hat(s * B, 0.3, 0.03), hat((s + 0.1) * B, 0.22, 0.03)
# seventeen and twenty-six: warm, quick heart
for bar in range(17, 22):
    groove(bar * 4, bar * 4 + 4, 0.7 if bar < 19 else 1.05, cut=800, back=bar >= 18)
    song(bar, mb(0.3)), pad(bar * BAR, BAR, [m + 12 for m in chord(bar * 4)], 0.022, 1800)
    if bar >= 19:
        sparkle(bar * 4, bar * 4 + 4, 0.11), song(bar, lambda t, m, d: lead(t, m, d, 0.055))
boom(19 * BAR, 0.8)
for i in range(8):
    lubdub((80 + i * 0.5) * B, 0.7)
# thirty-one: the chair is empty. One clock, half a tune, no beat
boom(22 * BAR, 0.6)
for i in range(16):
    d = tt(0.06)
    put("fx", (88 + i) * B, np.sin(2 * np.pi * (1500 if i % 2 else 2000) * d) * np.exp(-d * 100), 0.2, 0.3 * (-1) ** i)
for bar in range(22, 26):  # the beat never stops: it walks more quietly under the clock
    groove(bar * 4, bar * 4 + 4, 0.55 - 0.03 * (bar - 22), True, 500, stabs=False)
    for h in (0, 2):
        pad((bar * 4 + h) * B, 2 * B, chord(bar * 4 + h, True), 0.034, 800)
    song(bar, mb(0.34, 0), dark=True, keep=lambda i: i % 3 != 2)
    lubdub(bar * BAR, 0.8), lubdub((bar * 4 + 2) * B, 0.6)
# thirty-four: humming, alone, then the room fills
for bar in (26, 27):
    groove(bar * 4, bar * 4 + 4, 0.5 + 0.2 * (bar - 26), cut=600, stabs=False)
    song(bar, lambda t, m, d: hum(t, m - 12, d * 1.1, 0.34)), song(bar, mb(0.16))
    pad(bar * BAR, BAR, chord(bar * 4), 0.024, 900)
    for h in range(4):
        hat((bar * 4 + h + 0.5) * B, 0.12)
riser(27 * BAR, BAR, 1.1), roll(27 * BAR, 4, 0.7)
# the song cells: everything at once
boom(28 * BAR, 1.2)
for bar in (28, 29):
    groove(bar * 4, bar * 4 + 4, 1.2, cut=1000), sparkle(bar * 4, bar * 4 + 4, 0.13)
    song(bar, lambda t, m, d: lead(t, m + 12, d, 0.085)), song(bar, mb(0.42))
    sub(bar * BAR, chord(bar * 4)[0] - 12, B * 1.7, 0.7)
# forty-seven and sixty-eight: strained, then thinner
groove(120, 124, 1.0, True, 900), growl(122 * B, 33, 2 * B * 0.95, 4, 0.5), song(30, mb(0.3), dark=True), sparkle(120, 124, 0.08, True)
groove(124, 128, 0.75, stabs=False), song(31, mb(0.34), keep=lambda i: i != 14)
# eighty: light on its feet, a note missing here and there
for bar in range(32, 35):
    groove(bar * 4, bar * 4 + 4, 0.8, cut=600, stabs=bar > 32), song(bar, mb(0.38), keep=lambda i: i not in (3, 9))
    pad(bar * BAR, BAR, [m + 12 for m in chord(bar * 4)], 0.018, 1200)
# the question: the tune starts, and waits
boom(35 * BAR, 0.6)
for bar in range(35, 38):
    groove(bar * 4, bar * 4 + (4 if bar < 37 else 3), 0.75, cut=600, stabs=bar < 37, back=bar < 37)
    pad(bar * BAR, BAR, [m + 12 for m in ((50, 57, 66), (47, 54, 62), (45, 57, 64))[bar - 35]], 0.026, 1300)
for s, m in ((140, 66), (141, 69), (142, 71), (143, 69), (143.5, 66), (144, 67), (145, 71), (146, 69), (148, 66), (149, 69), (150, 73)):
    box(s * B, m + 12, 0.42), box(s * B, m, 0.2)
roll(37.25 * BAR, 3, 0.5)
soft = lambda s: 88 <= s < 104
master(sys.argv[1], ducking([s for s in range(BARS * 4) if not soft(s)], lambda s: 0.7 if 112 <= s < 124 else 0.5))
