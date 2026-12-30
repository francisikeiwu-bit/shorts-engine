"""Soundtrack for "why stress hits your stomach": a sneaking comedy funk in E minor that ties itself in knots, stops dead for one growl, breathes, and struts out in G major."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 36
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 88)
rnd = synth.rnd
SW = 0.16 * B / 2  # swung sixteenths
at = lambda s: s * B / 4 + (SW if s % 2 else 0)
MIN = [40, 40, 45, 47]
MAJ = [43, 48, 45, 50]
# the tiptoe: sixteenth, note
TOE = [(0, 64), (3, 67), (4, 66), (6, 64), (8, 71), (11, 70), (12, 69), (14, 67), (16, 64), (19, 67), (20, 66), (22, 64), (24, 63), (26, 66), (28, 59), (30, 63)]
STRUT = [(0, 67), (2, 71), (3, 74), (6, 72), (8, 71), (10, 67), (12, 69), (14, 71), (16, 74), (18, 74), (19, 76), (22, 74), (24, 72), (27, 69), (28, 67)]


def pizz(t0, m, g, pan=0.0):
    x = tt(0.32)
    f = hz(m)
    o = sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (11 + 7 * h)) / h for h in (1, 2, 3, 4))
    put("synth", t0, fade(o + 0.4 * flt(rnd.standard_normal(len(x)), "band", [900, 2600]) * np.exp(-x * 160), 0.001, 0.03), g, pan)


def bassoon(t0, m, d, g):
    x = tt(d)
    f = hz(m) * (1 + 0.006 * np.sin(2 * np.pi * 5 * x))
    p = 2 * np.pi * np.cumsum(f) / SR
    o = np.sin(p) + 0.9 * np.sin(2 * p) + 0.75 * np.sin(3 * p) + 0.3 * np.sin(4 * p) + 0.25 * np.sin(5 * p)
    put("bass", t0, fade(np.tanh(o * 0.7) * np.minimum(1, x * 45) * np.exp(-x * 2.2), 0.004, 0.03), g)


def brass(t0, m, d, g):
    x = tt(d)
    f = hz(m) * (1 - 0.05 * np.exp(-x * 40))
    p = np.cumsum(f) / SR
    o = sum(2 * ((p * k) % 1) - 1 for k in (1, 1.005, 0.995))
    env = np.minimum(1, x * 40)
    put("synth", t0, fade((flt(o, "low", 1500) + 0.8 * flt(o, "low", 4200) * np.exp(-x * 9)) * env, 0.004, 0.05), g, 0.15)


def wah(t0, m, d, g):
    x = tt(d)
    o = synth.saw(hz(m), x) + synth.saw(hz(m + 7), x)
    k = 0.5 - 0.5 * np.cos(2 * np.pi * x / d)
    put("synth", t0, fade((flt(o, "band", [350, 900]) * (1 - k) + flt(o, "band", [1100, 2600]) * k) * np.exp(-x * 5), 0.003, 0.02), g, -0.4)


def growl_gut(t0, d, g):
    """A stomach through a microphone: gas pushed past fluid."""
    x = tt(d)
    f = 74 + 26 * np.sin(2 * np.pi * 0.9 * x + 1) + 16 * np.sin(2 * np.pi * 3.1 * x)
    p = np.cumsum(f) / SR
    rate = np.cumsum(17 + 9 * np.sin(2 * np.pi * 0.7 * x)) / SR
    o = (2 * (p % 1) - 1) * (0.35 + 0.65 * np.abs(np.sin(np.pi * rate)) ** 3)
    o = np.tanh(2.4 * (flt(o, "band", [90, 420]) + 0.7 * flt(o, "band", [420, 1300]) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.3 * x))))
    env = np.minimum(1, x * 9) * np.minimum(1, (d - x) * 3)
    put("fx", t0, fade(o * env, 0.02, 0.1), g), put("fx", t0 + 0.13, fade(flt(o * env, "band", [300, 1800]), 0.02, 0.1), g * 0.35)  # the room gives it back
    for i in range(12):
        y = tt(0.07)
        k = rnd.uniform(140, 380)
        put("fx", t0 + d * rnd.random(), np.sin(2 * np.pi * np.cumsum(k + 900 * y) / SR) * np.sin(np.pi * y / 0.07), 0.2 * g)


def laugh(t0, d, g):
    for _ in range(int(d * 26)):
        s = t0 + d * rnd.random() ** 1.3
        f, r = rnd.uniform(170, 420), rnd.uniform(4.5, 7)
        for h in range(rnd.integers(2, 6)):
            x = tt(0.11)
            put("fx", s + h / r, fade(flt(synth.saw(f * (1 - 0.04 * h), x), "band", [600, 2400]) * np.sin(np.pi * x / 0.11), 0.01, 0.02), g * rnd.uniform(0.3, 1), rnd.uniform(-0.8, 0.8))


def applause(t0, d, g):
    n = tt(d)
    put("fx", t0, fade(flt(rnd.standard_normal(len(n)), "band", [900, 5200]) * (0.6 + 0.4 * flt(rnd.random(len(n)), "low", 30) / 0.5) * np.minimum(1, n * 4) * np.minimum(1, (d - n) * 1.2), 0.05, 0.3), g)


def funk(a, b, roots, g=1.0, tune=None, tg=0.2, up=0, busy=0, wahs=1.0, drums=1.0):
    for s in range(int(a * 16), int(b * 16)):
        bar, k, t = s // 16, s % 16, at(s)
        r = roots[bar % 4] + up
        if drums:
            if k in (0, 6, 10) or busy and k in (3, 8, 13):
                kick(t, 1.1 * g * drums)
            if k in (4, 12):
                snare(t, 0.5 * g * drums), clap(t, 0.25 * g * drums)
            elif k in (7, 9, 15):
                snare(t, 0.09 * g * drums)
            hat(t, (0.17, 0.06, 0.12, 0.07)[k % 4] * g * drums, 0.09 if k == 14 else 0.04)
        m = {0: 0, 3: 12, 4: 10, 6: 7, 8: 0, 10: 3 if roots is MIN else 4, 11: 5, 14: 7}.get(k)
        if m is not None:
            bassoon(t, r + m - 0, B / 4 * 1.7, 0.4 * g)
        if wahs and k in (2, 6, 11, 14):
            wah(t, r + 24, 0.17, 0.09 * g * wahs)
        if tune:
            for q, n in tune:
                if q == s % 32:
                    pizz(t, n + up, tg, 0.35 * (-1) ** (q // 2))


# 0-5: backstage, on tiptoe; the alarm
funk(0, 2, MIN, 0.85, TOE, 0.3, wahs=0.5)
boom(2 * BAR, 0.8)
funk(2, 5, MIN, 0.95, TOE, 0.3)
for i in range(8):
    x = tt(0.12)
    put("fx", 2 * BAR + 0.3 + i * B / 2, np.sin(2 * np.pi * (1300 if i % 2 else 980) * x) * np.exp(-x * 22), 0.07, 0.4)
riser(4.5 * BAR, 0.5 * BAR, 1.0)
# 5-10: adrenaline: everything a step higher and busier
boom(5 * BAR, 1.0)
funk(5, 7.5, MIN, 1.05, TOE, 0.32, up=2, busy=1)
funk(7.5, 9, MIN, 0.8, None, busy=0, wahs=0.4)
for i in range(12):
    pizz(7.5 * BAR + i * B / 2, 76 - 2 * i, 0.24, 0.4 * (-1) ** i)
for i in range(32):  # butterflies
    x = tt(0.05)
    put("synth", 9 * BAR + i * B / 8, np.sin(2 * np.pi * hz(83 + (0, 3, 1, 4)[i % 4]) * x) * np.exp(-x * 60), 0.15, 0.6 * np.sin(i))
funk(9, 10, MIN, 0.8, None, wahs=0.3)
# 10-14: the second brain has its own groove; the muscle squeezes in twos
boom(10 * BAR, 1.0)
funk(10, 12.5, MIN, 1.0, None, busy=1)
for s in range(160, 200):
    pizz(at(s), (76, 71, 79, 71, 78, 71, 74, 75)[s % 8], 0.13 + 0.05 * (s % 4 == 0), 0.6 * (-1) ** s)
for i in range(6):
    t = 12.5 * BAR + i * B
    reese(t, 28 + i % 2, B * 0.9, 0.7, 500 + 160 * i), kick(t, 1.1), snare(t + B / 2, 0.4), hat(t + B / 4, 0.12), hat(t + 3 * B / 4, 0.12)
    x = tt(B * 0.8)
    put("fx", t, fade(np.sin(2 * np.pi * np.cumsum(150 + 180 * np.sin(np.pi * x / (B * 0.8))) / SR) * np.sin(np.pi * x / (B * 0.8)), 0.01, 0.02), 0.2)
# 14-15: the run
for s in range(14 * 16, 15 * 16):
    t = s * B / 4
    kick(t, 0.9) if s % 2 == 0 else snare(t, 0.35)
    pizz(t, 64 + (s % 16) + (s % 2) * 3, 0.32), hat(t, 0.16)
    if s % 2 == 0:
        bassoon(t, 40 + (s % 16) // 2, B / 4, 0.42)
# 15-20.5: serotonin, the nerve, the loop
boom(15 * BAR, 1.0)
funk(15, 18.5, MIN, 1.0, TOE, 0.3, up=3, busy=1)
for i in range(28):
    pizz(15 * BAR + i * B / 4, 83 + (0, 4, 7, 11)[i % 4], 0.1, 0.7 * (-1) ** i)
x = tt(1.4 * BAR)
put("fx", 17 * BAR, fade(np.sin(2 * np.pi * np.cumsum(200 * 2 ** (x / (1.4 * BAR) * 2.4)) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x)), 0.05, 0.05), 0.09)
for s in range(int(18.5 * 16), int(20.5 * 16)):
    t = s * B / 4
    if s % 4 == 0 or s >= 312 and s % 2 == 0:
        kick(t, 1.1)
    hat(t, 0.17), reese(t, 31 + (s - 296) // 8, B / 4 * 0.9, 0.5, 800 + 30 * (s - 296)) if s % 2 == 0 else None
    pizz(t, 76 + (s % 3) + (s - 296) // 8, 0.24, 0.5 * (-1) ** s)
    if s % 8 == 4:
        snare(t, 0.5)
for q in range(4):
    lubdub(19.5 * BAR + q * B, 1.3), lubdub(19.5 * BAR + (q + 0.5) * B, 0.9)
riser(19.5 * BAR, BAR, 1.4), roll(20 * BAR, 2, 0.9)
# 20.5-22: footsteps into the light, one clap
boom(20.5 * BAR, 0.9), applause(20.5 * BAR, 1.7, 0.05)
for i in range(5):
    x = tt(0.09)
    put("fx", 20.5 * BAR + 0.15 + i * 0.36, fade(flt(rnd.standard_normal(len(x)), "low", 420) * np.exp(-x * 50)), 0.9)
bassoon(21.25 * BAR, 40, 1.0, 0.3), pad(20.5 * BAR, 1.5 * BAR, (52, 58, 63), 0.02, 900)
x = tt(0.9)
put("fx", 21.4 * BAR, fade(np.sin(2 * np.pi * 1760 * x) * np.minimum(1, x * 5), 0.05, 0.2), 0.05)  # the mic squeals
# 22-24.5: the growl, and nothing
growl_gut(22 * BAR + 0.45, 2.2, 0.62)
sub(22 * BAR + 0.45, 28, 2.0, 0.35)
for i in range(3):  # crickets
    for j in range(7):
        x = tt(0.03)
        put("fx", 23.6 * BAR + i * 0.52 + j * 0.036, np.sin(2 * np.pi * 4300 * x) * np.sin(np.pi * x / 0.03), 0.1, 0.5)
# 24.5-28: breathe out; the calm goes down
for t0, d, hi in ((24.5 * BAR, 1.5, 0), (24.5 * BAR + 1.5, 2.2, 1)):
    x = tt(d)
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [300, 900] if hi else [900, 2200]) * np.sin(np.pi * x / d) ** 1.4, 0.05, 0.1), 0.22)
for bar, ch in ((24.5, (52, 59, 64, 67)), (25.5, (48, 55, 64, 67)), (26.5, (50, 57, 62, 66)), (27.5, (43, 55, 62, 67))):
    pad(bar * BAR, BAR * 1.05, ch, 0.05, 1500), sub(bar * BAR, ch[0] - 12, BAR * 0.95, 0.35)
for i in range(16):
    pizz(24.5 * BAR + 0.94 + i * B, (71, 74, 76, 79, 78, 74, 76, 71)[i % 8], 0.2, 0.4 * (-1) ** i)
for i in range(4):
    lubdub(24.5 * BAR + i * (B * (1.5 + i * 0.25)), 0.9 - 0.1 * i)
# 28-31: the heart slows, the groove comes back underneath, in G
for i in range(3):
    lubdub(28 * BAR + i * 2 * B, 1.1)
funk(28, 29.5, MAJ, 0.6, None, wahs=0.5, drums=0.7)
funk(29.5, 31, MAJ, 0.9, STRUT, 0.28)
# 31-33: the punchline: drum fill, stop, brass
for s in (0, 3, 6, 8, 10):
    snare(31 * BAR + s * B / 4, 0.3), pizz(31 * BAR + s * B / 4, 67 + s // 2, 0.25)
J = 31.5 * BAR + 0.1
kick(J, 1.2), snare(J, 0.6), clap(J, 0.6), snare(J - B / 2, 0.4)
laugh(J, 2.4, 0.13), applause(J + 0.2, 3.4, 0.13)
boom(31.75 * BAR, 1.1)
for s in range(int(31.75 * 16), 33 * 16):
    for q, n in STRUT:
        if q == s % 32:
            brass(at(s), n, B * 0.42, 0.075), brass(at(s), n - 5, B * 0.42, 0.05)
funk(31.75, 33, MAJ, 1.1, None, busy=1)
# 33-36: hungry again
boom(33 * BAR, 0.8), applause(33 * BAR, 2.0, 0.035)
funk(33, 35, MAJ, 1.0, STRUT, 0.3)
for q, n in STRUT:
    brass(at(34 * 16 + q), n, B * 0.4, 0.05) if q < 16 else None
funk(35, 36, MIN, 0.85, TOE, 0.3, wahs=0.5)


def card(L, S0, C):
    """A gurgle and the tiptoe."""
    growl_gut(L - 0.1, 0.8, 0.22), boom(L, 0.5)
    for k in range(8):
        t = S0 + at(k)
        hat(t, 0.1), pizz(t, (59, 63, 66, 71, 70, 69, 66, 63)[k], 0.28, 0.3 * (-1) ** k)
        if k in (0, 6):
            kick(t, 1.0)
        if k == 4:
            snare(t, 0.45)
        if k in (0, 3):
            bassoon(t, 35 + 12 * (k == 3), B / 4 * 1.7, 0.36)


quiet = lambda s: 82 <= s < 112 or 124 <= s < 127
master(sys.argv[1], ducking([s for s in range(BARS * 4) if not quiet(s)], lambda s: 0.45))
