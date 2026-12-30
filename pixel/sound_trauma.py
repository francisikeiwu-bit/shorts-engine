"""Soundtrack for the trauma episode: a tune on the car radio, the moment it stops, and how it comes back.

D minor, dark. The radio tune is the memory: whole on the road, in pieces in the hippocampus, screaming in the flashback,
and only at the end played through to its last note. Two notes a semitone apart are the amygdala's alarm."""
import sys

import numpy as np

import synth
from synth import B, SR, balance, boom, curve, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, pluck, put, reese, riser, roll, round_bass, saw, seasick, snare, sweep, tt

BAR = 4 * B
DUR = 40 * BAR
EYE, B1, BODY, HEART, B2, SYN, B25, HIP, KIT, B3, STARTLE, CHEST, FLASH, NIGHT, B4, CALM, DRIVE = [b * BAR for b in (3, 4.5, 8, 10.5, 12, 13.5, 16.5, 17.75, 20, 22, 24.5, 26.5, 28.5, 30.5, 32.5, 35.5, 37.5)]
STOP, SQUEAL, AGAIN = 2.1 * BAR, KIT + BAR + 0.1, CALM + 1.0
synth.start(DUR, 77)
rnd = synth.rnd
TUNE = [(0, 69, 3), (3, 65, 1), (4, 64, 2), (6, 65, 2), (8, 62, 4), (13, 62, 1), (14, 64, 2),
        (16, 65, 3), (19, 64, 1), (20, 62, 2), (22, 60, 2), (24, 57, 6), (30, 60, 2)]  # two bars, sixteenth steps


def tine(t0, m, d, g, pan=0.0, det=0.0, dark=2600):
    """Electric piano: the tune."""
    t = tt(d + 0.5)
    f = hz(m + det)
    x = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 5) * np.sin(2 * np.pi * f * t)) + 0.22 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 16)
    put("synth", t0, fade(flt(x, "low", dark) * np.exp(-t * 2.6), 0.003, 0.15), g, pan)


def radio(t0, m, d, g, det=0.0):
    """The same tune through a small speaker."""
    t = tt(d)
    f = hz(m + det)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * t) + 0.5 * saw(f, t, 0.004)
    put("fx", t0, fade(flt(np.tanh(x), "band", [500, 2300]) * np.exp(-t * 1.6), 0.005, 0.04), g, -0.3)


def rain(t0, d, g, inside=True):
    n = rnd.standard_normal((int(d * SR), 2))
    x = flt(n, "band", [900, 5200] if inside else [1500, 9000]) * 0.5 + flt(n, "low", 320) * 0.9
    i = int(t0 * SR)
    x = x[: synth.N - i]
    e = np.minimum(1, np.minimum(np.arange(len(x)) / (0.15 * SR), np.arange(len(x))[::-1] / (0.12 * SR)))
    synth.bus["fx"][i:i + len(x)] += x * e[:, None] * g


def engine(t0, d, g, f=52):
    t = tt(d)
    x = np.tanh(1.5 * (saw(f, t) + 0.6 * np.sin(2 * np.pi * f / 2 * t))) * (0.85 + 0.15 * np.sin(2 * np.pi * 7 * t))
    put("fx", t0, fade(flt(x, "low", 260), 0.2, 0.05), g)


def squeal(t0, d, g, far=False):
    """Tyres on wet tarmac."""
    t = tt(d)
    f = 1500 - 420 * (t / d) ** 2 + 26 * np.sin(2 * np.pi * 31 * t)
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(p + 1.2 * np.sin(p * 1.51)) + 0.5 * np.sin(2.02 * p) + 0.5 * flt(rnd.standard_normal(len(t)), "band", [1200, 3400])
    x *= np.minimum(1, t / 0.07) * np.minimum(1, (d - t) / 0.1)
    put("fx", t0, flt(x, "low", 2100 if far else 6000), g, -0.5)


def horn(t0, d, g):
    t = tt(d)
    x = sum(np.sign(np.sin(2 * np.pi * f * (1 + 0.05 * t) * t)) for f in (392, 494))
    put("fx", t0, fade(flt(x, "band", [300, 2200]) * (t / d) ** 1.2, 0.02, 0.02), g, -0.6)


def alarm(t0, g, bright=2600):
    """The amygdala: E flat against D."""
    for q, m in ((0, 75), (1, 74)):
        t = tt(B / 4)
        f = hz(m)
        x = np.sign(np.sin(2 * np.pi * f * t)) + saw(f, t, 0.008) + saw(f / 2, t)
        put("synth", t0 + q * B / 4, fade(flt(x, "low", bright) * np.exp(-t * 14), 0.002, 0.02), g, 0.35 * (-1) ** q)


def smash(t0):
    for i in range(26):
        t = tt(0.35)
        put("fx", t0 + abs(rnd.normal(0, 0.05)), np.sin(2 * np.pi * rnd.uniform(2200, 7200) * t) * np.exp(-t * rnd.uniform(18, 45)), 0.12, rnd.uniform(-0.6, 0.3))
    t = tt(0.12)
    put("fx", t0, flt(rnd.standard_normal(len(t)), "band", [900, 6000]) * np.exp(-t * 40), 0.8, -0.2)


def ring(t0, d, g):
    """What is left in the ears."""
    t = tt(d)
    put("fx", t0, fade((np.sin(2 * np.pi * 3150 * t) + 0.6 * np.sin(2 * np.pi * 3163 * t)) * np.exp(-t * 0.9), 0.05, 0.3), g)


def tune(t0, play, upto=32, step=B / 4, frm=0):
    for s, m, n in TUNE:
        if frm <= s < upto:
            play(t0 + (s - frm) * step, m, n * step)


bar = lambda b: b * BAR
# One round of four chords, one drum pattern and one tune run from the first bar to the last. The curves say how much of each is heard.
CH = [(38, (50, 53, 57, 62)), (41, (48, 53, 57, 60)), (34, (50, 53, 58, 62)), (33, (48, 52, 57, 60))]  # Dm F Bb Am
drums = curve((0, 0.5), (1.6, 0.6), (4.2, 0.72), (8, 1), (12, 0.95), (13.5, 0.75), (16.5, 0.6), (20, 0.5), (21.5, 0.6), (24.5, 1), (28.5, 1), (30.5, 0.75), (32.5, 0.6), (37.5, 0.75), (40, 0.6))
lift = curve((0, 0), (4.5, 0.1), (8, 1), (11.5, 1), (13.5, 0.4), (16.5, 0.1), (21.5, 0.15), (24.5, 1), (28.5, 1), (31, 0.2), (33, 0), (40, 0))  # extra kicks and the growl, on top of the same pattern
melody = curve((0, 0), (2, 0), (15, 0), (17, 0.9), (20, 0.8), (22, 0.6), (24, 0.25), (28, 0.3), (32, 0.9), (34, 1.1), (40, 1.1))
speaker = curve((0, 1), (2, 1), (2.6, 0.25), (6, 0), (26, 0), (28, 1), (30.4, 0.8), (32, 0), (37, 0), (38, 0.5), (40, 1))  # the tune through the radio
fear = curve((0, 0), (2, 0.1), (5, 0.35), (8, 1), (11, 0.9), (14, 0.35), (17, 0.1), (21, 0.15), (24.5, 1), (28.5, 0.8), (32, 0.12), (34, 0), (40, 0))
warm = curve((0, 0.8), (3, 0.7), (8, 0.8), (13, 0.8), (17, 1), (24, 0.9), (32, 1), (40, 1.1))
for s in range(40 * 16):
    b, k, t = s / 16, s % 16, s * B / 4
    root, notes = CH[(s // 16) % 4]
    d, u, f = drums(b), lift(b), fear(b)
    if k in (0, 6, 10):
        kick(t, (1.0 if k == 0 else 0.8) * d)
    elif k in (4, 12, 14) and u > 0.15:
        kick(t, 0.8 * u * d)
    if k == 8:
        snare(t, 0.6 * d)
    hat(t, (0.06, 0.05, 0.13, 0.08)[k % 4] * (0.6 + 0.6 * d))
    if k in (0, 6, 10):
        round_bass(t, root, (5, 3, 5)[(0, 6, 10).index(k)] * B / 4 * 0.95, 0.42 * warm(b))
    if u > 0.1 and k % 4 == 2:
        reese(t, root, B / 4 * 1.8, 0.5 * u, 500 + 500 * u)
    if k == 0:
        pad(t, BAR + 0.15, notes, 0.024 * warm(b), 1300)
    if k % 2 == 0:
        pluck(t, notes[(0, 2, 1, 3, 2, 1, 3, 2)[k // 2]] + 12, 0.085, 0.55 * (-1) ** (k // 2), 2200, 0.5)
    if f > 0.12 and k in (0, 6, 10):
        alarm(t, 0.13 * f, 1200 + 1200 * f)
    if f > 0.6 and k % 4 == 0:
        lubdub(t, 0.7 * f)
    for p, m, n in TUNE:
        if p == s % 32:
            if melody(b) > 0.05:
                tine(t, m, n * B / 4, 0.24 * melody(b))
            if speaker(b) > 0.05:
                radio(t, m, n * B / 4, 0.5 * speaker(b))
# the road
rain(0, STOP + 0.4, 0.14), engine(0, STOP + 0.2, 0.26)
horn(STOP - 1.3, 1.3, 0.3), squeal(STOP - 0.75, 0.75, 0.36), riser(STOP - 1.5, 1.5, 0.6)
boom(STOP, 1.1), ring(STOP, 3.4, 0.04)
riser(BODY - BAR, BAR, 0.7), roll(BODY - 2 * B, 2, 0.45), boom(BODY, 0.9), boom(bar(12), 0.5)
for i in range(5):  # receptors arriving, each a step higher
    pluck(bar(15) + i * B / 2, (62, 65, 69, 74, 77)[i], 0.3, 0.5 * (-1) ** i, 4200, 0.9)
squeal(SQUEAL, 0.9, 0.26, True), ring(SQUEAL + 0.3, 2.0, 0.025), boom(B3, 0.6)
riser(STARTLE - BAR, BAR, 0.7), roll(STARTLE - 2 * B, 2, 0.45), smash(STARTLE + 0.47), boom(STARTLE, 0.9)
rain(FLASH - 0.4, NIGHT - FLASH + 0.8, 0.2, False), horn(FLASH + 0.5, NIGHT - FLASH - 0.6, 0.2), boom(FLASH, 0.8)
squeal(AGAIN, 0.8, 0.18, True)
engine(DRIVE, DUR - DRIVE, 0.22), rain(DUR - 0.9, 0.9, 0.14)
# the crash and the flashback put the music under water; it comes back up without losing a beat
sweep(curve((0, 9000), (2.08, 9000), (2.3, 1500), (3.2, 1700), (5, 5000), (8, 12000), (12, 7000), (17, 5000), (22, 6000), (24.5, 12000), (28.5, 9000), (30.5, 1700), (32.5, 3500), (35, 9000), (40, 9000)), "synth", "bass")
seasick(curve((0, 0), (8, 0), (17.5, 0.05), (19.5, 0.35), (21, 0.12), (27, 0.1), (29, 0.45), (30.5, 0.3), (32.5, 0), (40, 0)), "synth")
LEVEL = dict(kick=0.75, bass=1.7, synth=1.35)
balance(**LEVEL)


def card(L, S0, C):
    """The round's last chord holds, and the tune's pickup leads back into its first note."""
    rain(L - 0.12, C + 0.25, 0.14), engine(L - 0.1, C + 0.22, 0.24), boom(L, 0.4)
    tune(S0, lambda t, m, d: radio(t, m, d, 0.5), 32, frm=24)
    pad(S0, 2 * B, CH[3][1], 0.02, 1300)
    for k in range(8):
        t = S0 + k * B / 4
        hat(t, (0.06, 0.05, 0.13, 0.08)[k % 4])
        if k in (0, 6):
            kick(t, 0.5), round_bass(t, 33, (5, 2)[k // 6] * B / 4 * 0.95, 0.34)
        if k % 2 == 0:
            pluck(t, CH[3][1][(0, 2, 1, 3)[k // 2]] + 12, 0.085, 0.55 * (-1) ** (k // 2), 2200, 0.5)
    balance(**LEVEL)


master(sys.argv[1], ducking(range(160), lambda s: 0.34))
