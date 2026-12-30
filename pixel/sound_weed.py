"""Soundtrack for the magic brownie short: slow, fat, funky E dorian at half time, wah guitar and electric piano. It gets stoned with him, gets stuck on repeat, and then something else is playing."""
import sys

import numpy as np

import synth
from synth import balance, B, SR, boom, bus, clap, ducking, fade, flt, hat, hz, kick, lubdub, master, pad, put, reese, riser, roll, snare, sub, tt

BARS = 35.5
BAR = 4 * B
DUR = BARS * BAR
synth.start(DUR, 420)
rnd = synth.rnd
CH = [(28, (55, 59, 62, 66)), (33, (55, 59, 61, 66))]  # Em9, A13


def wob(t):
    """The record slows and sways once it reaches him."""
    k = np.clip((t / BAR - 6.5) / 4, 0, 1) * (t / BAR < 16)
    return 0.38 * k * np.sin(2 * np.pi * t / 3.1) - 0.15 * k


at = lambda s: s * B / 4 + (0.028 if s % 2 else 0)


def slap(t0, m, d, g, pop=False):
    x = tt(d)
    f = hz(m + wob(t0))
    o = synth.saw(f, x) * 0.6 + np.sin(2 * np.pi * f * x) + 0.5 * np.sign(np.sin(2 * np.pi * f * x))
    cut = flt(o, "low", 2600 if pop else 900) * np.exp(-x * (9 if pop else 4.5))
    env = flt(o, "band", [500, 1500]) * np.exp(-x * 16)
    put("bass", t0, fade(np.tanh(cut + 0.9 * env), 0.002, 0.02), g)


def rhodes(t0, notes, d, g):
    x = tt(d)
    trem = 1 + 0.28 * np.sin(2 * np.pi * 4.3 * x)
    for i, m in enumerate(notes):
        f = hz(m + wob(t0))
        o = np.sin(2 * np.pi * f * x + 1.3 * np.exp(-x * 5) * np.sin(2 * np.pi * f * x)) + 0.22 * np.sin(2 * np.pi * f * 7.02 * x) * np.exp(-x * 22)
        put("synth", t0 + 0.006 * i, fade(o * np.exp(-x * 1.7) * trem, 0.002, 0.06), g, 0.35 * (-1) ** i)


def wah(t0, notes, g, up=True, d=0.12):
    x = tt(d)
    k = x / d if up else 1 - x / d
    o = sum(synth.saw(hz(m + 12 + wob(t0)), x) for m in notes)
    y = flt(o, "band", [420, 900]) * (1 - k) + flt(o, "band", [1000, 2100]) * k
    put("synth", t0, fade(y * np.exp(-x * 12), 0.002, 0.02), g, -0.45)


def talk(t0, m, d, g):
    """Talk box lead."""
    x = tt(d)
    f = hz(m + wob(t0)) * (1 + 0.008 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x * 5)) * (1 - 0.06 * np.exp(-x * 26))
    p = np.cumsum(f) / SR
    o = 2 * (p % 1) - 1
    v = 0.5 - 0.5 * np.cos(2 * np.pi * np.minimum(1, x / d * 1.4))
    y = flt(o, "band", [500, 850]) * (1 - v) + flt(o, "band", [850, 1300]) * v + 0.6 * flt(o, "band", [2200, 2900]) * v
    put("synth", t0, fade(y * np.minimum(1, x * 40), 0.005, 0.05), g, 0.1)


BASS = [(0, 0, 3), (4, 12, 1), (6, 10, 1), (7, 12, 1), (10, 0, 2), (12, 7, 1), (14, 10, 1), (15, 11, 1), (16, 0, 3), (20, 12, 1), (22, 10, 2), (26, 7, 1), (27, 9, 1), (28, 10, 2), (30, 9, 1), (31, 7, 1)]
LEAD = [(0, 71, 3), (4, 74, 2), (7, 76, 5), (14, 74, 1), (15, 71, 1), (16, 73, 4), (22, 71, 2), (24, 69, 2), (27, 66, 5)]


def groove(a, b, g=1.0, lead=0.0, wahs=1.0, keys=1.0, drums=1.0, bassg=1.0, crackle=True):
    for s in range(int(a * 16), int(b * 16)):
        t, k, bar = at(s), s % 32, s // 16
        root, notes = CH[(s // 32) % 2]
        if drums:
            if k in (0, 7, 10, 18, 23, 26):
                kick(t, 1.15 * g * drums)
            if k in (8, 24):
                snare(t, 0.62 * g * drums), clap(t, 0.32 * g * drums)
            elif k in (5, 13, 21, 29, 31):
                snare(t, 0.1 * g * drums)
            hat(t, (0.17, 0.05, 0.13, 0.08)[k % 4] * g * drums, 0.12 if k in (14, 30) else 0.04)
        for q, m, d in BASS:
            if q == k and bassg:
                slap(t, root + m, d * B / 4 * 0.95, 0.55 * g * bassg, m > 9)
        if keys and k in (0, 11, 22):
            rhodes(t, notes, 1.1, 0.075 * g * keys)
        if wahs and k % 16 in (2, 3, 6, 8, 11, 12, 14, 15):
            wah(t, notes[1:], 0.05 * g * wahs, up=k % 2 == 0)
        if lead:
            for q, m, d in LEAD:
                if q == k:
                    talk(t, m, d * B / 4, lead)


def crackle(a, b, g=0.05):
    for _ in range(int((b - a) * BAR * 9)):
        x = tt(0.004)
        put("fx", (a + (b - a) * rnd.random()) * BAR, rnd.standard_normal(len(x)) * np.exp(-x * 900), g * rnd.uniform(0.3, 1.6), rnd.uniform(-0.5, 0.5))


def twinkle(t0, n=10, g=0.06):
    for i in range(n):
        x = tt(0.5)
        f = hz((88, 90, 95, 97, 100)[i % 5] + 12 * (i > 6))
        put("synth", t0 + i * 0.055, fade(np.sin(2 * np.pi * f * x) * np.exp(-x * 9)), g, 0.6 * (-1) ** i)


def whisper(t0, d, g, pan):
    """Breath shaped like words."""
    x = tt(d)
    n = rnd.standard_normal(len(x))
    syl = np.clip(np.sin(2 * np.pi * rnd.uniform(3.2, 5) * x + rnd.random() * 6), 0, 1) ** 0.7
    m = 0.5 + 0.5 * np.sin(2 * np.pi * rnd.uniform(1.5, 3) * x + rnd.random() * 6)
    put("fx", t0, fade((flt(n, "band", [700, 1500]) * m + flt(n, "band", [2200, 4200]) * (1 - m) * 0.8) * syl * np.sin(np.pi * x / d), 0.03, 0.05), g, pan)


crackle(0, 35.5)
# 0-6: the flat, the plate, the wait
twinkle(0.3), groove(0, 2, 0.9, lead=0.11, wahs=0.6)
twinkle(2 * BAR + 0.5, 14, 0.08), groove(2, 3.5, 0.95, wahs=1.0)
groove(3.5, 5, 0.9, wahs=0.4, keys=0.6)
for i in range(6):  # down to the liver
    x = tt(0.2)
    put("fx", 3.5 * BAR + 0.2 + i * 0.3, fade(np.sin(2 * np.pi * np.cumsum(520 - 50 * i - 500 * x) / SR) * np.exp(-x * 14)), 0.24, 0.4 * (-1) ** i)
groove(5, 6, 0.75, keys=0, wahs=0.8, lead=0), twinkle(5 * BAR + 0.9, 10, 0.07)
riser(5.5 * BAR, 0.5 * BAR, 0.8)
# 6-16: it arrives
boom(6 * BAR, 1.1), groove(6, 7, 1.0, wahs=0.8)
groove(7, 8.5, 0.95, lead=0.1)
x = tt(1.6)
put("synth", 8.6 * BAR, fade(np.sin(2 * np.pi * np.cumsum(880 * np.exp(-x * 1.1)) / SR) * np.exp(-x * 0.8), 0.02, 0.2), 0.12)  # the knob goes down
groove(8.5, 9.5, 0.85, wahs=0.3, keys=1.2)
boom(9.5 * BAR, 0.8), groove(9.5, 12, 1.08, lead=0.13, wahs=1.2)
for i in range(26):  # laughing
    x = tt(0.1)
    f = (300, 210, 260)[i % 3] * (1 - 0.03 * (i % 6))
    put("fx", 9.6 * BAR + 0.1 * i + 0.25 * (i // 6), fade(flt(synth.saw(f, x), "band", [700, 2400]) * np.sin(np.pi * x / 0.1)), 0.1, (-0.5, 0.4, 0)[i % 3])
groove(12, 13.5, 1.0, wahs=0.5)
for i in range(4):  # a stomach that is told it is empty
    x = tt(0.4)
    put("fx", 12 * BAR + 0.3 + i * 0.6, fade(flt(synth.saw(70 + 20 * np.sin(1.7 * i), x), "low", 420) * np.abs(np.sin(2 * np.pi * 11 * x)), 0.02, 0.1), 0.26)
groove(13.5, 14.5, 1.1, lead=0.13, wahs=1.3)
for i in range(7):
    x = tt(0.05)
    put("fx", 13.5 * BAR + 0.15 + i * 0.24, flt(rnd.standard_normal(len(x)), "high", 1800) * np.exp(-x * 70), 0.25, 0.3)
for h in range(6):  # memory skips: the same beat again and again
    n = 14.5 * BAR + h * B
    if h % 2 == 0:
        kick(n, 1.1), rhodes(n, CH[0][1], 0.4, 0.09), slap(n, 28, 0.2, 0.55), talk(n + B / 4, 71, B / 4, 0.12)
    x = tt(0.05)
    put("fx", n + B * 0.92, rnd.standard_normal(len(x)) * np.exp(-x * 80), 0.12)
# 16-21.5: every day: the loop gets shorter and duller
twinkle(16 * BAR + 0.4, 10, 0.07), groove(16, 17, 1.0, wahs=0.8, lead=0.1)
groove(17, 18.5, 0.95, wahs=0.2, keys=0.4)
for i in range(3):
    x = tt(0.5)
    put("fx", 17.3 * BAR + i * 0.55, fade(np.sin(2 * np.pi * np.cumsum(420 - 70 * i - 260 * x) / SR) * np.exp(-x * 7)), 0.26, 0.4 * (-1) ** i)
for i in range(6):
    t = (18.5 + i / 2) * BAR
    kick(t, 1.2), boom(t, 0.4 + 0.05 * i), snare(t + B, 0.55), clap(t + B, 0.3), hat(t + B / 2, 0.14), hat(t + 1.5 * B, 0.14), kick(t + 1.25 * B, 0.9)
    for q, m in ((0, 0), (3, 12), (5, 10), (6, 7)):
        slap(t + q * B / 4, 28 - i // 2 + m, B / 4, 0.55)
    rhodes(t, [n - i // 2 + (0, 0, 0, 1)[j] * (i > 2) for j, n in enumerate(CH[0][1])], 0.8, 0.075)
    if i % 2 == 0:
        twinkle(t + 0.2, 5, 0.05)
    if i > 2:
        reese(t, 28 - i // 2 + 12, 1.8 * B, 0.3, 420)
# 21.5-27.5: the brain starts to mean something by everything
boom(21.5 * BAR, 1.2), riser(22.5 * BAR, BAR, 1.2)
for s in range(int(21.5 * 16), int(23.5 * 16)):
    t, k = s * B / 4, s % 16
    if k % 8 in (0, 3, 6):
        kick(t, 1.0)
    if k == 8:
        snare(t, 0.6)
    hat(t, 0.1 + 0.05 * (rnd.random() > 0.6))
    if rnd.random() < 0.25 + 0.5 * (s - 344) / 32:  # sparks at random moments
        x = tt(0.25)
        put("synth", t, np.sin(2 * np.pi * hz(rnd.choice([76, 83, 88, 89, 94, 95])) * x) * np.exp(-x * 16), 0.14, rnd.uniform(-0.8, 0.8))
    if k % 4 == 0:
        slap(t, (28, 29, 28, 34)[k // 4], B * 0.8, 0.55)
pad(21.5 * BAR, 6 * BAR, (40, 46, 47, 53), 0.028, 900)
for q in range(int(23.5 * 4), int(27.5 * 4)):
    t = q * B
    lubdub(t, 0.9 + 0.02 * (q - 94))
    if q >= 102:
        kick(t, 0.8), reese(t, (28, 29)[q % 2], B * 0.9, 0.4, 380 + 40 * (q - 102))
n = tt(4 * BAR)
put("fx", 23.5 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [1800, 6000]) * (0.3 + 0.2 * np.sign(np.sin(2 * np.pi * 7 * n))), 0.05, 0.3), 0.05, 0.3)  # television with nothing on
for i in range(5):  # his own tune, from another room, a semitone off
    talk(23.9 * BAR + i * 0.62, (71, 74, 76, 74, 70)[i] - 13, 0.5, 0.05)
for i in range(16):
    whisper(25.4 * BAR + i * 0.24, rnd.uniform(0.5, 1.0), 0.3, 0.85 * (-1) ** i)
# 27.5-30.5: psychosis
boom(27.5 * BAR, 1.5)
for s in range(int(27.5 * 16), int(30.5 * 16)):
    t, k, p = s * B / 4, s % 16, (s - 440) / 48
    if k % 4 == 0 or k in (3, 11, 14) or p > 0.66 and k % 2 == 0:
        kick(t, 1.2)
    if k % 8 == 4:
        snare(t, 0.65), clap(t, 0.4)
    hat(t, 0.14 + 0.1 * p)
    if k % 2 == 0:
        reese(t, (28, 28, 34, 28, 29, 28, 27, 35)[k // 2], B * 0.47, 0.8, 700 + 1500 * p)
    if s % 3 == 0:  # the lead comes back in pieces, each at its own speed
        talk(t, (71, 74, 76, 77, 70, 73)[(s // 3) % 6] + rnd.uniform(-1, 1) + 5 * p, B / 2, 0.1 + 0.05 * p)
for i in range(34):
    whisper(27.5 * BAR + i * 0.16, rnd.uniform(0.4, 0.9), 0.32 + 0.004 * i, 0.9 * (-1) ** i)
riser(28.5 * BAR, 2 * BAR, 1.6), roll(30 * BAR, 2, 1.0)
x = tt(2.9 * BAR)
put("synth", 27.6 * BAR, fade(sum(np.sin(2 * np.pi * np.cumsum(hz(m) * 2 ** (x / (2.9 * BAR) * u)) / SR) for m, u in ((76, 0.5), (77, 0.2), (82, -0.3))) * (x / x[-1]), 0.1, 0.01), 0.05)
# 30.5-33.5: a quiet room
n = tt(1.5 * BAR)
put("fx", 30.5 * BAR, fade(flt(rnd.standard_normal(len(n)), "band", [1800, 6000]), 0.01, 0.4), 0.035, 0.3), boom(30.5 * BAR, 0.7)
for i, g in enumerate((0.9, 0.7, 0.55, 0.45)):
    lubdub(30.5 * BAR + 0.2 + i * 0.72, g)
rhodes(31.3 * BAR, (52, 59, 62), 2.0, 0.07)
for i, (m, c) in enumerate(((28, (55, 59, 62, 66)), (27, (54, 57, 63)), (28, (55, 59, 64)))):
    t = (32 + i / 2) * BAR
    sub(t, m, 1.8 * B, 0.45), rhodes(t, c, 1.0, 0.085), lubdub(t, 0.8), kick(t, 0.7), snare(t + B, 0.25)
# 33.5-35.5: Friday, eight o'clock
x = tt(0.4)
put("fx", 33.5 * BAR - 0.4, fade(synth.saw(180 + 2400 * (x / 0.4) ** 2, x) * x / 0.4, 0.02, 0.01), 0.1)
boom(33.5 * BAR, 0.7), twinkle(33.5 * BAR + 0.3)
shift = 33.5 * BAR
for s in range(32):
    t = shift + at(s)
    root, notes = CH[0]
    if s in (0, 7, 10, 18, 23, 26):
        kick(t, 1.05)
    if s in (8, 24):
        snare(t, 0.56), clap(t, 0.3)
    hat(t, (0.16, 0.05, 0.12, 0.07)[s % 4])
    for q, m, d in BASS:
        if q == s:
            slap(t, root + m, d * B / 4 * 0.95, 0.5, m > 9)
    if s in (0, 11, 22):
        rhodes(t, notes, 1.1, 0.07)
    if s % 16 in (2, 3, 6, 8, 11, 12, 14, 15):
        wah(t, notes[1:], 0.035, s % 2 == 0)
    for q, m, d in LEAD:
        if q == s:
            talk(t, m, d * B / 4, 0.11)


def card(L, S0, C):
    """Sparkles, and the pickup into the groove."""
    twinkle(L, 9, 0.09), boom(L, 0.6), rhodes(L, (57, 61, 64, 67), 0.9, 0.08)
    for k in range(8):
        t = S0 + at(k)
        hat(t, 0.13)
        if k in (0, 5):
            kick(t, 1.05)
        if k == 4:
            snare(t, 0.55)
        if k in (0, 3, 5, 6, 7):
            slap(t, (33, 0, 0, 45, 0, 43, 40, 39)[k], B / 4 * 0.95, 0.5)
        if k in (2, 3, 6):
            wah(t, (61, 64, 67), 0.05, k % 2 == 0)
    balance(**LEVEL)


LEVEL = dict(kick=0.62, bass=1.3, synth=1.75)
balance(**LEVEL)
quiet = lambda s: 94 <= s < 102 or 122 <= s < 134
master(sys.argv[1], ducking([s for s in range(int(BARS * 4)) if not quiet(s)], lambda s: 0.4))
