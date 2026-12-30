"""Soundtrack for the New Year's Eve alcohol short: a disco house party that goes out of tune with her, loses midnight, comes back every night a little faster and darker, and breaks. A minor."""
import sys

import numpy as np

import synth
from synth import JERSEY, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 39
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 57)
rnd = synth.rnd
# Am7 Dm7 G7 Cmaj7, one bar each
CH = [(33, (57, 60, 64, 67)), (38, (57, 60, 62, 65)), (31, (55, 59, 62, 65)), (36, (55, 59, 60, 64))]
# string riff in sixteenths, two bars
RIFF = [(0, 76, 3), (3, 74, 3), (6, 72, 2), (8, 76, 2), (10, 79, 4), (14, 76, 2), (16, 77, 3), (19, 76, 3), (22, 74, 2), (24, 72, 2), (26, 69, 4), (30, 71, 2)]


def drift(t):
    """How far out of tune the room is, in semitones, at time t: nothing at nine, seasick by half past eleven."""
    k = np.clip((t / BAR - 11) / 6, 0, 1) * (t / BAR < 21.5)
    return k * 0.55 * np.sin(2 * np.pi * t / (BAR * 0.8))


def bassline(t0, m, d, g):
    x = tt(d)
    f = hz(m + drift(t0))
    o = synth.saw(f, x) + 0.8 * np.sign(np.sin(2 * np.pi * f * x)) * 0.5
    put("bass", t0, fade(np.tanh(1.4 * flt(o, "low", 620)) * np.exp(-x * 5) + 0.5 * np.sin(2 * np.pi * f * x) * np.exp(-x * 4), 0.003, 0.02), g)


def strings(t0, m, d, g, cut=3600):
    x = tt(d + 0.08)
    f = hz(m + drift(t0))
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, x * 4)
    ph = np.cumsum(f * vib) / SR
    for j, det in enumerate((0.994, 1.0, 1.006)):
        o = 2 * ((ph * det + 0.3 * j) % 1) - 1
        put("synth", t0, fade(flt(o, "low", cut) * np.minimum(1, x * 28), 0.006, 0.07), g, 0.6 * (j - 1))


def guitar(t0, notes, g, mute=False):
    """A clipped disco chord."""
    x = tt(0.05 if mute else 0.13)
    for i, m in enumerate(notes):
        f = hz(m + 12 + drift(t0))
        put("synth", t0 + i * 0.004, fade(flt(synth.saw(f, x) + 0.6 * synth.saw(f, x, 0.004), "band", [700, 4800]) * np.exp(-x * (60 if mute else 22)), 0.001, 0.01), g, 0.45)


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


def groove(a, b, g=1.0, riff=0.0, chop=1.0, drums=1.0, low=1.0, cut=3600, lazy=0.0):
    """The party from bar a to bar b. lazy pushes the off-beats late, like her feet."""
    for s in range(int(a * 16), int(b * 16)):
        bar, k = s // 16, s % 16
        t = s * B / 4 + (lazy * 0.045 * (k % 4 != 0) * (1 + (k % 3) * 0.5))
        root, notes = CH[bar % 4]
        if drums:
            if k % 4 == 0:
                kick(t, 1.15 * g * drums)
            hat(t, (0.05, 0.08, 0.26, 0.08)[k % 4] * g * drums, 0.09 if k % 4 == 2 else 0.05)
            if k % 8 == 4:
                clap(t, 0.3 * g * drums), snare(t, 0.3 * g * drums)
        if low and k % 2 == 0:
            bassline(t, root + (12 if k % 4 == 2 else 0) + (7 if k == 14 else 0), B / 2 * 0.85, 0.62 * g * low)
        if chop and k in (2, 3, 6, 7, 10, 11, 14, 15):
            guitar(t, notes, 0.085 * g * chop, mute=k % 2 == 1)
        if riff:
            for q, m, d in RIFF:
                if q == s % 32:
                    strings(t, m, d * B / 4 * 0.9, riff, cut)


# The good part of the night: a warm bounce with a sung hook. Fmaj9 G6 Em7 Am9, one bar each.
VIBE = [(29, (57, 60, 64, 67)), (31, (57, 59, 62, 64)), (28, (55, 59, 62, 67)), (33, (55, 60, 64, 71))]
HOOK = [(0, 72, 2, "o"), (3, 76, 2, "a"), (6, 74, 1, "o"), (8, 72, 3, "a"), (14, 69, 2, "u"), (16, 71, 2, "o"), (19, 74, 2, "a"), (22, 71, 1, "o"), (24, 67, 5, "a"),
        (32, 71, 2, "o"), (35, 74, 2, "a"), (38, 76, 1, "e"), (40, 79, 3, "a"), (46, 76, 2, "o"), (48, 76, 3, "a"), (52, 74, 2, "o"), (55, 72, 5, "a"), (62, 69, 2, "u")]
BASSLINE = ((0, 0, 3), (4, 0, 2), (8, 0, 2), (11, 12, 1), (12, 7, 1), (14, 0, 2))


def vibe(a, b, g=1.0, hook=0.0, chords=1.0, drums=1.0, low=1.0, sparkle=0.0, shift=0.0, start=0):
    """shift: bars to move it by; start: which bar of the phrase it opens on."""
    for s in range(int(round(a * 16)), int(round(b * 16))):
        q = s - int(round(a * 16)) + start * 16
        k = q % 16
        t = s * B / 4 + shift * BAR + (0.016 if k % 2 else 0)
        root, notes = VIBE[(q // 16) % 4]
        if drums:
            if k in JERSEY:
                kick(t, (1.0, 0, 0, 0, 1.0, 0, 0, 0, 0.95, 0, 0, 0.8, 0, 0, 0.85)[k] * drums)
            if k in (4, 12):
                snap(t, 0.55 * drums), clap(t, 0.2 * drums)
            shaker(t, (0.1, 0.05, 0.16, 0.06)[k % 4] * drums)
            if k % 4 == 2:
                hat(t, 0.1 * drums, 0.07)
        if low:
            for p, m, d in BASSLINE:
                if p == k:
                    round_bass(t, root + 12 + m, d * B / 4 * 0.96, 0.5 * low, 2 if p in (11, 14) else 0)
        if chords and k in (0, 3, 6, 10, 13):
            keys(t, notes, B * (0.9 if k in (0, 10) else 0.45), 0.075 * chords * g)
        if sparkle and k % 2 == 0:
            bell(t, (notes[(q // 2) % 4]) + 24, 0.03 * sparkle, 0.6 * (-1) ** (q // 2))
        if hook:
            for p, m, d, v in HOOK:
                if p == q % 64:
                    vox(t, m, d * B / 4 * 0.98, 0.17 * hook, v, "a" if v != "a" else "o", 0.12)
                    vox(t + 1.5 * B, m, d * B / 4 * 0.6, 0.035 * hook, v, None, 0.7 * (-1) ** p)


# 0-5.5: the party, the first glass, ethanol on its way: the hook is there from the first beat
vibe(0, 3.5, hook=1.0)
fizz(0.3, 14, 2.0, 0.035), fizz(2 * BAR + 0.4, 40, 1.8, 0.06)
for i in range(3):  # down it goes
    x = tt(0.09)
    put("fx", 2 * BAR + 1.0 + 0.42 * i, fade(np.sin(2 * np.pi * np.cumsum(260 + 180 * x / 0.09) / SR) * np.sin(np.pi * x / 0.09)), 0.3)
vibe(3.5, 5, start=3, chords=0.9, sparkle=1.6, hook=0)
vibe(5, 5.5, drums=0, low=0.6, chords=1.0, sparkle=1.0), riser(4.75 * BAR, 0.75 * BAR, 0.7)
# 5.5-8.5: the glow: the hook in two voices over wide chords
boom(5.5 * BAR, 0.8)
vibe(5.5, 8.5, hook=1.1, chords=1.1, sparkle=1.0)
for i in range(3):
    pad((5.5 + i) * BAR, BAR, [m + 12 for m in VIBE[i][1]], 0.02, 2400)
    for p, m, d, v in HOOK:  # a third above, quieter
        if i * 16 <= p < (i + 1) * 16:
            vox(5.5 * BAR + p * B / 4, m + (4 if m % 12 in (0, 5, 7) else 3), d * B / 4 * 0.95, 0.06, v, None, -0.5)
cheer(7 * BAR, 2.4, 0.04)
# 8.5-11: GABA: the brake: half the drums, then ethanol leans on it and it all goes warm and slow
vibe(8.5, 9.5, start=3, chords=0.8, sparkle=1.2)
vibe(9.5, 11, hook=0.7, chords=1.0, drums=0.75)
for i in range(9):
    x = tt(0.22)
    put("fx", 8.5 * BAR + 1.35 + i * 0.2, np.sin(2 * np.pi * np.cumsum(520 - 26 * i - 500 * x) / SR) * np.exp(-x * 14), 0.14, 0.5 * (-1) ** i)
# 11-13.5: the filter goes off, the secret comes out
vibe(11, 12.5, hook=0.85, chords=0.9, start=1)
x = tt(1.2)
put("synth", 11 * BAR + 0.6, fade(np.sin(2 * np.pi * np.cumsum(600 * np.exp(-x * 1.6)) / SR) * np.exp(-x * 1.4), 0.01, 0.2), 0.12)
first = {k: v.copy() for k, v in bus.items()}
for v in bus.values():
    v[:] = 0
# 13.5-17: balance goes: the groove trips over itself, seasick
groove(12.5, 16, 1.0, riff=0.06, chop=0.8, cut=2200, lazy=1.6)
for i in range(7):
    reese((12.5 + i * 0.5) * BAR, CH[int(12.5 + i * 0.5) % 4][0] + 12 + (i % 3) - 1, B * 1.8, 0.34, 420)
# 17-19: the hippocampus: a music box of the riff, dropping notes until there are none
for bar in (16, 17):
    pad(bar * BAR, BAR, CH[bar % 4][1], 0.03, 900)
    for q in range(4):
        kick(bar * BAR + q * B, 0.75), bassline(bar * BAR + (q + 0.5) * B, CH[bar % 4][0], B * 0.4, 0.45)
for i, (s, m, d) in enumerate(RIFF):
    if i < 6 or i in (7, 10):
        bell(16 * BAR + s * B / 4, m, 0.24, 0.3 * (-1) ** i)
riser(17 * BAR, BAR, 1.2), roll(17 * BAR, 4, 0.8)
# 19-22.5: three, two, one
for i in range(3):
    t = 18 * BAR + i * 2 * B
    boom(t, 0.8), bell(t, 69 + 2 * i, 0.4), bell(t, 57 + 2 * i, 0.3)
    for q in range(8):
        kick(t + q * B / 4, 0.6 + 0.05 * q * (i + 1)), hat(t + q * B / 4, 0.14 + 0.04 * i)
        strings(t + q * B / 4, 76 + 2 * i + (q % 2), B / 4 * 0.8, 0.05 + 0.012 * i, 3000)
M = 19.5 * BAR
boom(M, 1.4), cheer(M - 0.1, 3.0, 0.16)
for i, m in enumerate((72, 76, 79, 84)):
    bell(M + i * 0.06, m, 0.3, 0.4 * (-1) ** i)
for i in range(9):
    crack(M + 0.1 + i * 0.31, 0.5 - 0.02 * i)
groove(19.5, 20.75, 1.15, riff=0.1, chop=1.2)
n0, n1 = int((M + 0.95) * SR), int(21.5 * BAR * SR)  # the sound of midnight is being lost with the picture
k = np.linspace(0, 1, n1 - n0)[:, None]
for name in bus:
    seg = bus[name][n0:n1]
    dull = flt(seg, "low", 380)
    hole = (np.sin(2 * np.pi * np.cumsum(3 + 9 * k[:, 0]) / SR) > (0.9 - 2.2 * k[:, 0]))[:, None]
    hole = flt(hole.astype(float), "low", 60)
    bus[name][n0:n1] = (seg * (1 - np.clip(k * 1.7, 0, 1)) + dull * np.clip(k * 1.7, 0, 1)) * (1 - hole * np.clip(k * 3, 0, 1) * 0.85) * np.clip((1 - k) * 3.2, 0, 1)
x = tt(1.7)
put("fx", 20.55 * BAR, fade(np.sin(2 * np.pi * 2900 * x) * np.sin(np.pi * x / 1.7), 0.3, 0.4), 0.03)
# 21.5-24.5: rebound and hangover: the riff again, too bright, then the pulse in her temples
boom(21.5 * BAR, 1.2)
for s in range(int(21.5 * 16), 23 * 16):
    t, k = s * B / 4, s % 16
    if k % 2 == 0:
        kick(t, 0.95)
    hat(t, 0.22)
    for q, m, d in RIFF:
        if q == s % 32:
            strings(t, m + 12, d * B / 4 * 0.8, 0.05, 7000), strings(t, m + 13, d * B / 4 * 0.8, 0.02, 7000)
    if k % 4 == 2:
        reese(t, 34, B * 0.45, 0.55, 1300)
for q in range(23 * 4, int(24.5 * 4)):
    lubdub(q * B, 1.15), hat((q + 0.5) * B, 0.09), sub(q * B, 33, B * 0.7, 0.35)
pad(23 * BAR, 1.5 * BAR, (46, 57, 60, 64), 0.022, 700)
bell(23 * BAR + 0.1, 76, 0.13, -0.4), bell(23.5 * BAR, 72, 0.11, 0.4)
riser(24 * BAR, 0.5 * BAR, 0.8)
# 24.5-30: every night: the same party tune, each time shorter, louder, more worn
boom(24.5 * BAR, 0.8), fizz(24.5 * BAR + 0.3, 30, 1.2, 0.07)
groove(24.5, 25.5, 0.95, riff=0.06, chop=0.9)
groove(25.5, 27, 1.0, riff=0.05, chop=0.7, cut=1500)
for i in range(6):
    x = tt(0.24)
    put("fx", 25.5 * BAR + 0.3 + i / 3, fade(np.sin(2 * np.pi * np.cumsum(620 - 60 * i - 700 * x) / SR) * np.exp(-x * 12)), 0.26, 0.5 * (-1) ** i)
for i in range(6):  # half a bar each
    t = (27 + i / 2) * BAR
    boom(t, 0.45 + 0.07 * i), clap(t, 0.4), riser(t + B, B, 0.5 + 0.1 * i)
    root = (33, 38, 31, 32, 34, 28)[i]
    for s in range(8):
        u = t + s * B / 4
        if s % 4 == 0 or i > 3 and s % 2 == 0:
            kick(u, 1.05)
        hat(u, 0.14 + 0.02 * i), bassline(u, root + (12 if s % 4 == 2 else 0), B / 4 * 0.85, 0.5)
        strings(u, (76, 76, 74, 72, 76, 79, 76, 72)[s] + (0, 0, 1, 1, 2, 3)[i], B / 4 * 0.8, 0.055 + 0.008 * i, 2600 + 500 * i)
    if i % 3 == 0:
        bell(t + 0.3, 93, 0.14, 0.3)
    if i > 2:
        reese(t, root + 12, B * 1.8, 0.3 + 0.06 * i, 700)
# 30-31.5: the liver: half time, heavy
boom(30 * BAR, 1.2)
for q in range(6):
    t = 30 * BAR + q * B
    if q % 2 == 0:
        kick(t, 1.1), reese(t, (28, 28, 27)[q // 2], 1.8 * B, 0.62, 520)
    else:
        snare(t, 0.45)
    hat(t + B / 2, 0.1)
for i, (s, m, d) in enumerate(RIFF[:6]):
    bell(30 * BAR + s * B / 2, m - 12 - (i > 3), 0.14, 0.3 * (-1) ** i)
# 31.5-32.5: one day without: no beat, just the shaking
for i in range(30):
    x = tt(0.05)
    put("synth", 31.5 * BAR + i * B / 8, fade(np.sin(2 * np.pi * hz(88 + (i % 2)) * x) * np.exp(-x * 60)), 0.05 + 0.004 * i, 0.4 * (-1) ** i)
for q in range(4):
    lubdub((31.5 * 4 + q) * B, 0.8 + 0.1 * q)
pad(31.5 * BAR, BAR, (45, 46, 57), 0.03, 900)
riser(31.5 * BAR, BAR, 1.4), roll(32 * BAR, 2, 0.9)
# 32.5-35.5: the storm: everything the brake used to hold
boom(32.5 * BAR, 1.3)
for s in range(int(32.5 * 16), int(35.5 * 16)):
    t, k = s * B / 4, s % 16
    if s >= 34 * 16:
        if k % 4 in (0, 3) or k % 8 == 6:
            kick(t, 1.2)
        if k % 8 == 4:
            snare(t, 0.6), clap(t, 0.4)
        if k % 2 == 0:
            reese(t, (28, 28, 29, 28, 31, 28, 34, 33)[k // 2], B * 0.46, 0.85, 1100 + 900 * (k % 4 == 0))
        strings(t, (88, 87, 91, 82)[s % 4], B / 4 * 0.6, 0.05, 6500)
    else:
        if k % 2 == 0:
            kick(t, 0.9)
        strings(t, 64 + (s - 520) * 0.75, B / 4 * 0.8, 0.05, 4500), bassline(t, 28, B / 4 * 0.85, 0.55)
    hat(t, 0.2)
riser(33.25 * BAR, 0.75 * BAR, 1.5), roll(33.5 * BAR, 2, 0.9)
boom(34 * BAR, 1.5)
# 35.5-37: the glass, the ringing, a pulse that slows
G = 35.5 * BAR + 0.42
for i in range(30):
    x = tt(0.5)
    put("fx", G + 0.25 * rnd.random() ** 2, fade(np.sin(2 * np.pi * rnd.uniform(2500, 8500) * x) * np.exp(-x * rnd.uniform(12, 40)), 0.001, 0.05), 0.09, rnd.uniform(-0.7, 0.7))
boom(G, 0.9)
x = tt(2.0)
put("fx", G + 0.1, fade(np.sin(2 * np.pi * 3100 * x) * np.exp(-x * 1.6), 0.02, 0.4), 0.05)
for t, g in ((0.9, 0.8), (1.6, 0.55), (2.35, 0.3)):
    lubdub(35.5 * BAR + t, g)
x = tt(0.42)  # and the tape runs back
put("fx", 37 * BAR - 0.42, fade(synth.saw(180 + 2600 * (x / 0.42) ** 2, x) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * x)) * x / 0.42, 0.02, 0.01), 0.12)
# 37-39: nine o'clock again
boom(37 * BAR, 0.6)
last = {k: v.copy() for k, v in bus.items()}
for v in bus.values():
    v[:] = 0
vibe(0, 2, hook=1.0, shift=37)
fizz(37 * BAR + 0.3, 14, 2.0, 0.035)
LEVEL = dict(kick=0.62, bass=1.25, synth=1.7, fx=1.0)
for k in bus:
    bus[k] = (bus[k] + first[k]) * LEVEL[k] + last[k] * dict(kick=0.85, bass=1.0, synth=1.25, fx=1.0)[k]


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


quiet = lambda s: 82 <= s < 86 or 126 <= s < 130 or 142 <= s < 148
master(sys.argv[1], ducking([s for s in range(BARS * 4) if not quiet(s)], lambda s: 0.42 if s < 50 or s >= 148 else 0.6))
