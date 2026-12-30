"""Soundtrack for the New Year's Eve alcohol short: a disco house party that goes out of tune with her, loses midnight, and comes back sober. A minor to C major."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 36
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
    k = np.clip((t / BAR - 11) / 7, 0, 1) * (t / BAR < 22.5)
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


# 0-5.5: the party, the first glass, ethanol on its way
groove(0, 3.5, 0.9, riff=0.045, chop=0.9)
fizz(0.3, 20, 2.0), fizz(2 * BAR + 0.4, 50, 1.8, 0.07)
for i in range(8):  # down it goes
    x = tt(0.09)
    if i < 3:
        put("fx", 2 * BAR + 1.0 + 0.42 * i, fade(np.sin(2 * np.pi * np.cumsum(260 + 180 * x / 0.09) / SR) * np.sin(np.pi * x / 0.09)), 0.34)
groove(3.5, 5.5, 0.85, chop=0.5, cut=1800)
for i in range(16):
    bell(3.5 * BAR + i * B / 2, (69, 72, 76, 79, 81, 79, 76, 72)[i % 8], 0.07 + 0.004 * i, 0.5 * (-1) ** i)
riser(4.5 * BAR, BAR, 1.0), roll(4.5 * BAR, 4, 0.7)
# 5.5-8.5: the glow: full strings
boom(5.5 * BAR, 1.0)
groove(5.5, 8.5, 1.05, riff=0.075, chop=1.1)
for bar in (6, 7):
    pad(bar * BAR, BAR, [m + 12 for m in CH[bar % 4][1]], 0.02, 2200)
cheer(7 * BAR, 2.4, 0.05)
# 8.5-11: GABA: the brake: everything soft and low, then ethanol leans on it
groove(8.5, 9.5, 0.8, chop=0.4, cut=1500)
groove(9.5, 11, 0.95, riff=0.04, chop=0.6, cut=1100, lazy=0.5)
for i in range(9):
    x = tt(0.22)
    put("fx", 8.5 * BAR + 1.35 + i * 0.2, np.sin(2 * np.pi * np.cumsum(520 - 26 * i - 500 * x) / SR) * np.exp(-x * 14), 0.24, 0.5 * (-1) ** i)
# 11-13.5: the filter goes off, the secret comes out
groove(11, 12.5, 0.95, riff=0.055, chop=0.7, cut=1700, lazy=0.7)
x = tt(1.2)
put("synth", 11 * BAR + 0.6, fade(np.sin(2 * np.pi * np.cumsum(600 * np.exp(-x * 1.6)) / SR) * np.exp(-x * 1.4), 0.01, 0.2), 0.12)
groove(12.5, 13.25, 1.0, riff=0.07, chop=0.9, lazy=0.7)
x = tt(0.5)  # the record scratches as it is said
put("fx", 13.25 * BAR, fade(flt(rnd.standard_normal(len(x)), "band", [600, 3000]) * np.abs(np.sin(2 * np.pi * 6 * x)) * np.exp(-x * 3)), 0.4)
# 13.5-17: balance goes: the groove trips over itself, seasick
groove(13.5, 17, 1.0, riff=0.06, chop=0.8, cut=2200, lazy=1.6)
for i in range(7):
    reese((13.5 + i * 0.5) * BAR, CH[int(13.5 + i * 0.5) % 4][0] + 12 + (i % 3) - 1, B * 1.8, 0.34, 420)
# 17-19: the hippocampus: a music box of the riff, dropping notes until there are none
for bar in (17, 18):
    pad(bar * BAR, BAR, CH[bar % 4][1], 0.03, 900)
    for q in range(4):
        kick(bar * BAR + q * B, 0.75), bassline(bar * BAR + (q + 0.5) * B, CH[bar % 4][0], B * 0.4, 0.45)
for i, (s, m, d) in enumerate(RIFF):
    if i < 6 or i in (7, 10):
        bell(17 * BAR + s * B / 4, m, 0.24, 0.3 * (-1) ** i)
riser(18 * BAR, BAR, 1.2), roll(18 * BAR, 4, 0.8)
# 19-22.5: three, two, one
for i in range(3):
    t = 19 * BAR + i * 2 * B
    boom(t, 0.8), bell(t, 69 + 2 * i, 0.4), bell(t, 57 + 2 * i, 0.3)
    for q in range(8):
        kick(t + q * B / 4, 0.6 + 0.05 * q * (i + 1)), hat(t + q * B / 4, 0.14 + 0.04 * i)
        strings(t + q * B / 4, 76 + 2 * i + (q % 2), B / 4 * 0.8, 0.05 + 0.012 * i, 3000)
M = 20.5 * BAR
boom(M, 1.4), cheer(M - 0.1, 3.0, 0.16)
for i, m in enumerate((72, 76, 79, 84)):
    bell(M + i * 0.06, m, 0.3, 0.4 * (-1) ** i)
for i in range(9):
    crack(M + 0.1 + i * 0.31, 0.5 - 0.02 * i)
groove(20.5, 21.75, 1.15, riff=0.1, chop=1.2)
n0, n1 = int((M + 0.95) * SR), int(22.5 * BAR * SR)  # the sound of midnight is being lost with the picture
k = np.linspace(0, 1, n1 - n0)[:, None]
for name in bus:
    seg = bus[name][n0:n1]
    dull = flt(seg, "low", 380)
    hole = (np.sin(2 * np.pi * np.cumsum(3 + 9 * k[:, 0]) / SR) > (0.9 - 2.2 * k[:, 0]))[:, None]
    hole = flt(hole.astype(float), "low", 60)
    bus[name][n0:n1] = (seg * (1 - np.clip(k * 1.7, 0, 1)) + dull * np.clip(k * 1.7, 0, 1)) * (1 - hole * np.clip(k * 3, 0, 1) * 0.85) * np.clip((1 - k) * 3.2, 0, 1)
x = tt(1.7)
put("fx", 21.55 * BAR, fade(np.sin(2 * np.pi * 2900 * x) * np.sin(np.pi * x / 1.7), 0.3, 0.4), 0.03)
# 22.5-25: the small hours: organs working in the dark
boom(22.5 * BAR, 0.6)
for s in range(int(22.5 * 8), 25 * 8):
    bar = s // 8
    bassline(s * B / 2, CH[bar % 4][0], B * 0.4, 0.4 if s % 2 == 0 else 0.26)
    bell(s * B / 2, CH[bar % 4][1][s % 4] + (12 if s % 8 > 4 else 0), 0.08, 0.5 * (-1) ** s)
    hat(s * B / 2, 0.07)
    if s % 2 == 0:
        kick(s * B / 2, 0.6)
for bar in (23, 24):
    pad(bar * BAR, BAR, [m - 12 for m in CH[bar % 4][1]], 0.03, 600)
riser(24.25 * BAR, 0.75 * BAR, 1.3)
# 25-29: rebound and hangover: the party riff again, too loud, too bright, pounding in the temples
boom(25 * BAR, 1.2)
for s in range(25 * 16, 27 * 16):
    t, k = s * B / 4, s % 16
    kick(t, 1.0) if k % 2 == 0 else None
    hat(t, 0.24)
    for q, m, d in RIFF:
        if q == s % 32:
            strings(t, m + 12, d * B / 4 * 0.8, 0.05, 7000), strings(t, m + 13, d * B / 4 * 0.8, 0.022, 7000)
    if k % 4 == 2:
        reese(t, 34, B * 0.45, 0.6, 1300)
for bar in (27, 28):
    pad(bar * BAR, BAR, (46, 57, 60, 64), 0.022, 700)
    for q in range(4):
        lubdub((bar * 4 + q) * B, 1.15), hat((bar * 4 + q + 0.5) * B, 0.09)
        sub((bar * 4 + q) * B, 33, B * 0.7, 0.35)
    bell(bar * BAR + 0.1, 76, 0.13, -0.4), bell((bar + 0.5) * BAR, 72, 0.11, 0.4)
# 29-30.5: the video: her own midnight, small and tinny
s0 = {n: v.copy() for n, v in bus.items()}
for v in bus.values():
    v[:] = 0
groove(29, 30.5, 0.9, riff=0.09, chop=1.0)
cheer(29 * BAR + 0.2, 2.4, 0.14)
for name in bus:
    bus[name][:] = flt(flt(bus[name], "high", 520), "low", 3300) * 0.42 + s0[name]
pad(29 * BAR, 1.5 * BAR, (45, 52, 57, 60), 0.03, 800)
for q in range(6):
    lubdub(29 * BAR + q * B, 0.6)
riser(30 * BAR, 0.5 * BAR, 0.7)
# 30.5-36: it clears: C major, in tune, on time
boom(30.5 * BAR, 0.7)
groove(30.5, 32, 0.8, chop=0.6, cut=2400)
groove(32, 33.5, 0.9, riff=0.05, chop=0.8)
groove(33.5, 36, 0.98, riff=0.06, chop=0.95)
for i, s in enumerate(range(int(30.5 * 8), int(33.5 * 8))):
    bell(s * B / 2, (72, 76, 79, 83, 84, 83, 79, 76)[i % 8], 0.11, 0.5 * (-1) ** i)
fizz(33.5 * BAR, 16, 2.0)


def card(L, S0, C):
    """Two glasses touch, two beats of the groove."""
    bell(L, 93, 0.22, -0.3), bell(L + 0.05, 98, 0.16, 0.3), riser(L - 0.6, 0.6, 1.0), boom(L, 0.6), fizz(L, 24, 0.9)
    for k in range(8):
        t = S0 + k * B / 4
        if k % 4 == 0:
            kick(t, 1.0)
        hat(t, (0.05, 0.08, 0.24, 0.08)[k % 4])
        if k % 2 == 0:
            bassline(t, 28 + (12 if k % 4 == 2 else 0), B / 2 * 0.85, 0.55)
        if k % 4 > 1:
            guitar(t, (56, 59, 62, 64), 0.08, k % 2 == 1)


quiet = lambda s: 86 <= s < 90 or 108 <= s < 122
master(sys.argv[1], ducking([s for s in range(BARS * 4) if not quiet(s)], lambda s: 0.6))
