"""Soundtrack for the Sunday night short: a sleepy half-time lo-fi beat in C sharp minor and E major, with a music-box lullaby and a bedside clock. The alarm in the brain turns the lullaby into a pulse, the clock doubles its ticks as the hours go, and one long breath out lets the same tune come home in E major."""
import sys

import numpy as np

import synth
from synth import climb, strings, scene, seasick, curve, ride, sweep, balance, keys, round_bass, shaker, snap, vox, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, snare, sub, tt

BARS = 18
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 47)
rnd = synth.rnd
CH = [(25, (56, 59, 63, 64)), (33, (56, 59, 61, 64)), (28, (56, 59, 63, 66)), (35, (57, 59, 63, 66))]  # C#m9 Amaj9 Emaj9 B7
TUNE = [(0, 80, 4), (4, 83, 2), (6, 80, 4), (12, 75, 4), (16, 76, 4), (20, 80, 2), (22, 78, 6), (30, 76, 2), (32, 75, 4), (36, 78, 2), (38, 83, 6), (46, 80, 2), (48, 78, 4), (52, 75, 2), (54, 71, 6), (60, 75, 4)]
PLACE = [b % 4 for b in range(14)] + [2, 3, 2, 3]
steps = lambda a, b: range(int(round(a * 16)), int(round(b * 16)))
tm = lambda s: s * B / 4 + (0.02 if s % 2 else 0)
here = lambda s: (PLACE[s // 16] * 16 + s % 16,) + CH[PLACE[s // 16]]


def box(t0, m, g, pan=0.0, d=1.1):
    x = tt(d)
    f = hz(m)
    put("synth", t0, fade((np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 4.0 * f * x) * np.exp(-x * 14)) * np.exp(-x * 4), 0.001, 0.08), g, pan)


def tick(t0, g, hi=1):
    x = tt(0.03)
    put("fx", t0, fade(np.sin(2 * np.pi * (2900 if hi else 2100) * x) * np.exp(-x * 190) + 0.4 * flt(rnd.standard_normal(len(x)), "high", 4000) * np.exp(-x * 260), 0.0005, 0.005), g, 0.35 if hi else -0.35)


def tune(s, g=1.0, up=0, echo=1.0):
    q = here(s)[0]
    for p, m, d in TUNE:
        if p == q:
            box(tm(s), m + up, 0.2 * g, 0.2), box(tm(s) + 0.75 * B, m + up, 0.06 * g * echo, -0.6), box(tm(s) + 1.5 * B, m + up, 0.03 * g * echo, 0.6)


def lofi(a, b, g=1.0, drums=1.0, low=1.0, clock=1.0, hum=0.0):
    """Half-time: a soft kick, a brushed snare on three, warm chords."""
    for s in steps(a, b):
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k in (0, 6, 10):
            kick(t, (1.0, 0.7, 0.8)[(0, 6, 10).index(k)] * drums)
        if k == 8:
            snare(t, 0.3 * drums), snap(t, 0.55 * drums)
        shaker(t, (0.07, 0.04, 0.11, 0.05)[k % 4] * drums)
        if k % 4 == 0 and clock:
            tick(t, 0.2 * clock, k % 8 == 0)
        if k in (0, 6, 10):
            round_bass(t, root + 12, B * (1.3, 0.9, 1.3)[(0, 6, 10).index(k)], 0.52 * low, 2 if k == 6 else 0)
        if k in (0, 7, 11):
            keys(t, notes, B * (1.6 if k == 0 else 0.8), 0.085)
        tune(s, g)
        if hum:
            for p, m, d in TUNE:
                if p == q:
                    vox(t, m - 12, d * B / 4 * 0.95, 0.12 * hum, "u", "o", 0.1, 1)


def alarm(a, b, x0, x1, clock=2):
    """Awake: the lullaby turned into a pulse that will not sit down, over the same chords."""
    for s in steps(a, b):
        x = x0 + (x1 - x0) * (s / 16 - a) / (b - a)
        k, t = s % 16, tm(s)
        q, root, notes = here(s)
        if k % 4 == 0 or k in (6, 14) and x > 0.5:
            kick(t, 1.0 if k % 4 == 0 else 0.65)
        if k in (4, 12):
            snare(t, 0.3 + 0.15 * x), snap(t, 0.4)
        hat(t, (0.07 + 0.07 * x) * (1 if k % 2 == 0 else 0.5))
        if k % 2 == 0:
            reese(t, root + (12 if root < 30 else 0), B * 0.42, 0.3 + 0.25 * x, 500 + 800 * x), round_bass(t, root + (12 if root < 30 else 0), B * 0.42, 0.35)
        strings(t, notes[(s * 3) % 4] + 12 + (1 if x > 0.6 and k == 15 else 0), B / 4 * 0.7, 0.03 + 0.035 * x, 2400 + 2600 * x)
        if k % 8 == 0:
            keys(t, notes, 1.7 * B, 0.07)
        if k % (4 // clock) == 0:
            tick(t, 0.2 + 0.08 * x, k % 4 == 0)
        if k % 4 == 0 and x > 0.35:
            lubdub(t, 0.7 * x)
        tune(s, 0.9, 0, 0.5)


def stuck(a, b):
    """The switch tries to turn and cannot: a click on every beat, two notes a semitone apart."""
    alarm(a, b, 0.85, 1.0, 4)
    for s in steps(a, b):
        if s % 4 == 0:
            snare(tm(s), 0.3)
        if s % 8 == 0:
            strings(tm(s), 76 + (s // 8) % 2, 1.9 * B, 0.06, 3600), strings(tm(s), 71, 1.9 * B, 0.05, 3600)


scene(0, 1.5, lofi)
scene(1.5, 3.5, lambda a, b: alarm(a, b, 0.1, 0.3, 1))
scene(3.5, 5.5, lambda a, b: alarm(a, b, 0.35, 0.5))
scene(5.5, 7, lambda a, b: alarm(a, b, 0.5, 0.6))
scene(7, 8.5, lambda a, b: alarm(a, b, 0.45, 0.65, 2))
scene(8.5, 10.5, lambda a, b: alarm(a, b, 0.7, 0.85, 4))
scene(10.5, 12.5, stuck)
scene(12.5, 14, lambda a, b: lofi(a, b, 0.8, 0.75, 1.0, 1.0, 0.6), lead=0.25)
scene(14, 16, lambda a, b: lofi(a, b, 1.0, 0.9, 1.0, 0.7, 1.0))
scene(16, 18, lambda a, b: lofi(a, b, 1.0, 0.9, 1.0, 1.0, 0.4), 2.0)
at = lambda b: b * BAR
boom(at(1.5), 0.5), riser(at(2.75), 0.75 * BAR, 0.35), boom(at(3.5), 0.5), boom(at(5.5), 0.4), boom(at(8.5), 0.4), riser(at(9.75), 0.75 * BAR, 0.45), boom(at(10.5), 0.9)
n = tt(1.4 * BAR)  # the breath out
put("fx", at(12.5), fade(flt(rnd.standard_normal(len(n)), "band", [300, 1500]) * np.sin(np.pi * np.clip(n / n[-1], 0, 1) ** 0.6), 0.1, 0.4), 0.16)
S = at(15) - 0.1  # the switch flips
tick(S, 0.7), boom(S, 0.5)
for i, m in enumerate((76, 80, 83, 88)):
    box(S + 0.09 * i, m, 0.16, 0.4 * (-1) ** i)
pad(at(12.5), 5 * BAR, (52, 59, 64), 0.016, 1500)
sweep(curve((0, 9000), (1.5, 9000), (10.5, 14000), (12.4, 14000), (13, 2600), (14.5, 5000), (16, 9000), (18, 9000)), "synth")
seasick(curve((0, 0.06), (6, 0.1), (10.5, 0.25), (12.4, 0.35), (13.5, 0.06), (18, 0.06)), "synth")
ride(curve((0, 0.95), (10.4, 0.86), (10.6, 1.02), (12.4, 1.02), (12.8, 0.95), (18, 0.95)), "kick", "synth", "bass")
LEVEL = dict(kick=0.62, bass=1.3, synth=1.7, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    for k in range(2):
        tick(S0 + k * B, 0.3, k == 0)
    boom(L, 0.4), kick(S0, 0.9), snap(S0 + B, 0.5), kick(S0 + 1.5 * B, 0.7)
    round_bass(S0, 35, B * 1.3, 0.5), keys(S0, CH[3][1], 1.8 * B, 0.085)
    for i, m in enumerate((75, 78, 83, 78)):
        box(S0 + i * B / 2, m, 0.17, 0.3 * (-1) ** i)
    for k in bus:
        bus[k] *= LEVEL[k]


master(sys.argv[1], ducking(range(0, BARS * 4, 2), lambda s: 0.3))
