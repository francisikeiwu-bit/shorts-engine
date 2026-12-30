"""Soundtrack for the coffee short: a lazy cafe jazz tune that gets caffeine, too much of it, and then the sleep it needed. F major, swung."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, bus, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, pluck, put, reese, riser, roll, snare, sub, tt

BARS = 36
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 41)
rnd = synth.rnd
# Gm9, C13, Fmaj9, D7b9: one bar each
CH = [(43, (58, 62, 65, 69)), (36, (58, 64, 69, 74)), (41, (57, 60, 64, 67)), (38, (60, 63, 66, 69))]
WALK = [(43, 46, 50, 52), (48, 46, 43, 40), (41, 45, 48, 52), (50, 48, 45, 42)]
# the tune, four bars: (swung eighth, note, length in eighths)
TUNE = [(0, 77, 2), (3, 74, 1), (4, 72, 1), (5, 70, 2), (8, 69, 1), (9, 70, 1), (10, 72, 3), (14, 74, 1), (15, 76, 1), (16, 77, 2), (19, 81, 1), (20, 79, 1), (21, 76, 2), (24, 75, 1), (25, 72, 1), (26, 69, 1), (27, 66, 1), (29, 69, 1), (30, 72, 1), (31, 74, 1)]
sw = lambda e: (e // 2 + (0.0 if e % 2 == 0 else 0.62)) * B


def keys(t0, m, d, g, pan=0.0):
    """Electric piano: a soft bell on a warm body, gently shaking left and right."""
    x = tt(d + 0.35)
    f = hz(m)
    e = np.exp(-x * 2.4) * np.where(x > d, np.exp(-(x - d) * 14), 1)
    put("synth", t0, fade(np.sin(2 * np.pi * f * x + 1.1 * np.exp(-x * 5) * np.sin(2 * np.pi * f * x) + 0.35 * np.exp(-x * 16) * np.sin(2 * np.pi * f * 14 * x)) * e, 0.002, 0.03), g, pan)


def brass(t0, m, d, g):
    """Muted horn section for the wide awake part."""
    x = tt(d)
    for j, det in enumerate((-0.006, 0.0, 0.006)):
        o = synth.saw(hz(m), x + 0.13 * j, det)
        put("synth", t0, fade(flt(o, "low", 1500) * 0.5 + flt(o, "band", [900, 3600]) * np.minimum(1, x * 30), 0.008, 0.04), g, 0.45 * (j - 1))


def upright(t0, m, g, d=0.42):
    x = tt(d)
    f = hz(m)
    put("bass", t0, fade(np.tanh(1.6 * (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(4 * np.pi * f * x) * np.exp(-x * 7) + 0.25 * np.sin(6 * np.pi * f * x) * np.exp(-x * 12))) * np.exp(-x * 4), 0.004, 0.05), g)


def shaker(t0, g):
    x = tt(0.07)
    put("fx", t0, flt(rnd.standard_normal(len(x)), "band", [5200, 11000]) * np.sin(np.pi * x / 0.07) ** 2, g, -0.3)


def cup(t0, g=0.3, f=2350):
    """A cup set down on its saucer."""
    x = tt(0.35)
    put("fx", t0, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (18 + 9 * k)) / (k + 1) for k, h in enumerate((1, 1.52, 2.31, 3.1))), g, 0.35)


def sip(t0):
    x = tt(0.55)
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 4200]) * np.sin(np.pi * x / 0.55) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * x))), 0.3)


def band(a, b, g=1.0, drums=1.0, comp=1.0, walk=1.0, tune=None, up=0, four=True, double=False):
    """The band from bar a to bar b (halves allowed)."""
    for e in range(int(a * 8), int(b * 8)):
        bar, k = e // 8, e % 8
        t = bar * BAR + sw(k)
        root, notes = CH[bar % 4]
        if k % 2 == 0:
            if walk:
                upright(t, WALK[bar % 4][k // 2] + up - 12 * 0, 0.8 * walk)
            if drums and (four or k in (0, 4)):
                kick(t, 1.05 * drums)
        if drums:
            hat(t, (0.16 if k % 2 else 0.09) * drums)
            shaker(t, 0.12 * drums)
            if k in (2, 6):
                snare(t, 0.5 * drums)
            if double:
                for q in range(2):
                    hat(t + (q + 0.5) * B / 4, 0.12 * drums, 0.03)
        if comp and k in (1, 4, 7):
            for i, m in enumerate(notes):
                keys(t, m + up, B * (0.3 if k != 4 else 0.7), 0.075 * comp, 0.3 * (i - 1.5))
        if tune:
            for s, m, d in TUNE:
                if s == (bar % 4) * 8 + k:
                    tune(t, m + up, d * B / 2 * 0.95)


ep = lambda g: lambda t, m, d: keys(t, m, d, g, 0.1)
horn = lambda g: lambda t, m, d: (brass(t, m, d, g), brass(t, m - 12, d, g * 0.7))
# 0-5: half asleep. Brushes, a slow bass, the tune yawns
band(0, 5, drums=0.42, comp=0.8, walk=0.75, tune=ep(0.17), four=False)
for bar in range(5):
    pad(bar * BAR, BAR, CH[bar % 4][1], 0.012, 900)
# 5-8.5: the first cup and its way in: the band sits up
band(5, 8, drums=0.8, comp=1.0, walk=0.95, tune=ep(0.22), four=True)
cup(5 * BAR + 0.1), sip(5 * BAR + 0.95), sip(5 * BAR + 1.7), cup(6.4 * BAR, 0.22, 2050)
riser(7.5 * BAR, BAR, 0.9), roll(7.5 * BAR, 4, 0.6)
# 8.5-11.5: caffeine takes the locks, one click each
band(8.5, 11, drums=0.85, comp=0.6, walk=1.0, tune=None)
for i in range(9):
    t = 8.5 * BAR + 0.75 + i * 0.235
    pluck(t, (65, 69, 72, 74, 77, 81, 84, 86, 89)[i], 0.24, 0.5 * (-1) ** i, 3800, 0.3)
    x = tt(0.05)
    put("fx", t, np.sin(2 * np.pi * 420 * x) * np.exp(-x * 90), 0.4)
riser(10.5 * BAR, BAR, 1.2), roll(10.5 * BAR, 4, 0.9)
# 11.5-15.5: wide awake: horns, everything on
boom(11.5 * BAR, 1.0)
band(11.5, 15.5, drums=1.15, comp=1.2, walk=1.1, tune=horn(0.1), double=False)
for e in range(int(11.5 * 16), int(15.5 * 16)):
    pluck(e * B / 4, CH[(e // 16) % 4][1][e % 4] + 12, 0.07, 0.6 * (-1) ** e, 3000, 0.15)
# 15.5-19.5: too much. Up a tone, double-time hats, strings of repeated notes
for i in range(6):
    cup(15.5 * BAR + i * B * 2 / 3, 0.34, 2100 + 130 * i)
band(15.5, 19.5, drums=1.15, comp=0.9, walk=1.0, tune=horn(0.085), up=2, double=True)
for e in range(int(16.5 * 16), int(19.5 * 16)):
    pluck(e * B / 4, 79 + (e // 16 % 2) + (12 if e % 3 == 0 else 0), 0.1, 0.7 * (-1) ** e, 4200, 0.09)
for i in range(16):
    lubdub(17.5 * BAR + i * B / 2, 0.8)
# 19.5-21.5: the climax: the tune jammed on two notes, climbing, until the cup goes over
for e in range(16 * 2):
    t = 19.5 * BAR + e * B / 4
    if t > 20.62 * BAR:
        break
    up = e // 4
    pluck(t, 77 + up + (e % 2), 0.2, 0.6 * (-1) ** e, 4200, 0.1), hat(t, 0.24), kick(t, 0.7 if e % 2 == 0 else 0.0)
    reese(t, 43 + up // 2, B / 4 * 0.9, 0.5, 500 + 90 * up)
riser(19.5 * BAR, 1.1 * BAR, 1.2)
S = 19.5 * BAR + 2.1
x = tt(0.5)
put("fx", S, fade(flt(rnd.standard_normal(len(x)), "band", [500, 3800]) * np.exp(-x * 7)), 0.55)  # splash
cup(S + 0.28, 0.6, 1700), cup(S + 0.4, 0.4, 2600)
for i in range(9):  # the laptop shorts out
    x = tt(0.05)
    put("fx", S + 0.5 + i * 0.11 + 0.03 * rnd.random(), flt(rnd.standard_normal(len(x)), "high", 3000) * np.exp(-x * 60), 0.35, rnd.uniform(-0.4, 0.8))
x = tt(1.1)  # the whole band slides off its chair
put("synth", S + 0.05, fade(sum(synth.saw(1, np.cumsum(hz(m) * np.exp(-x * 1.3)) / SR) for m in (65, 69, 74)) * np.exp(-x * 1.5), 0.005, 0.2), 0.07)
# 21.5-25: it was only hidden: same chords, low and wary, tiredness piling up underneath
boom(21.5 * BAR, 0.8)
band(21.5, 25, drums=0.75, comp=0.7, walk=0.95, tune=None, four=False)
for e in range(int(21.5 * 8), int(25 * 8)):
    k = (e / 8 - 21.5) / 3.5
    pluck((e // 8) * BAR + sw(e % 8), CH[(e // 8) % 4][1][e % 4], 0.13, 0.5 * (-1) ** e, 1600 + 900 * k, 0.4)
for bar in (22, 23, 24):
    pad(bar * BAR, BAR, [m - 12 for m in CH[bar % 4][1]], 0.024, 700)
riser(24 * BAR, BAR, 1.1), roll(24 * BAR, 4, 0.7)
# 25-29: it lands: half time, heavy, then slower and lower
boom(25 * BAR, 1.2)
for bar in (25, 26):
    for q in (0, 2):
        kick(bar * BAR + q * B, 1.2), sub(bar * BAR + q * B, CH[bar % 4][0] - 12, B * 1.8, 0.75)
        snare(bar * BAR + (q + 1) * B, 0.55)
    for e in range(8):
        hat(bar * BAR + sw(e), 0.12)
        reese(bar * BAR + sw(e), CH[bar % 4][0] - (e // 4), B * 0.4, 0.42, 420)
    for s, m, d in TUNE:
        if s // 8 == bar % 4:
            keys(bar * BAR + sw(s % 8), m - 12, d * B / 2, 0.24)
for bar in (27, 28):
    pad(bar * BAR, BAR, [m - 12 for m in CH[bar % 4][1]], 0.032, 650)
    lubdub(bar * BAR, 0.8), lubdub((bar + 0.5) * BAR, 0.65), upright(bar * BAR, CH[bar % 4][0], 0.8, 1.2)
    for i in range(3):
        keys((bar + i * 0.25 + 0.05 * i * (bar - 27)) * BAR, (72, 69, 65, 67, 64, 60)[(bar - 27) * 3 + i], 0.8, 0.2)
# 29-32: deep sleep: the tune as a lullaby, slow waves of water
for bar in (29, 30, 31):
    pad(bar * BAR, BAR * 1.02, [m for m in CH[(bar - 28) % 4][1]], 0.03, 800)
    for i, m in enumerate(((77, 74, 70, 72), (69, 72, 76, 72), (77, 81, 79, 76))[bar - 29]):
        keys((bar + i / 4) * BAR, m, 1.0, 0.17, 0.4 * (-1) ** i)
        kick((bar + i / 4) * BAR, 0.32 if i % 2 == 0 else 0.0)
        shaker((bar + i / 4 + 0.125) * BAR, 0.08)
x = tt(3 * BAR)
put("fx", 29 * BAR, fade(flt(rnd.standard_normal(len(x)), "band", [220, 1100]) * (0.5 - 0.5 * np.cos(2 * np.pi * x / BAR)), 0.3, 0.5), 0.13)
riser(31.25 * BAR, 0.75 * BAR, 0.7)
# 32-36: the morning after: the tune again, rested, all of it in place
boom(32 * BAR, 0.6)
band(32, 34, drums=0.7, comp=0.8, walk=0.95, tune=ep(0.22))
band(34, 36, drums=0.95, comp=1.0, walk=1.0, tune=lambda t, m, d: (keys(t, m, d, 0.22, 0.1), brass(t, m, d, 0.045)))
cup(34 * BAR + 0.2, 0.28)
for e in range(32 * 16, 36 * 16):
    pluck(e * B / 4, CH[(e // 16) % 4][1][e % 4] + 12, 0.05, 0.6 * (-1) ** e, 2800, 0.15)


def card(L, S0, C):
    """Two beats under the title: a cup goes down, the band turns round into the first bar."""
    cup(L, 0.4), riser(L - 0.5, 0.5, 0.8), boom(L, 0.5)
    for i, m in enumerate((60, 63, 66, 69, 72, 75)):
        keys(S0 + i * B / 3, m + 5 * 0, 0.4, 0.16, 0.4 * (-1) ** i)
    for k in (0, 1):
        kick(S0 + k * B, 0.9), upright(S0 + k * B, (38, 42)[k], 0.85), hat(S0 + (k + 0.62) * B, 0.16)


calm = lambda s: s < 20 or 108 <= s < 128
master(sys.argv[1], ducking([s for s in range(BARS * 4) if not (108 <= s < 128)], lambda s: 0.35 if calm(s) else 0.55))
