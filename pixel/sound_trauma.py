"""Soundtrack for the trauma episode: a tune on the car radio, the moment it stops, and how it comes back.

D minor, dark. The radio tune is the memory: whole on the road, in pieces in the hippocampus, screaming in the flashback,
and only at the end played through to its last note. Two notes a semitone apart are the amygdala's alarm."""
import sys

import numpy as np

import synth
from synth import B, SR, arp, boom, clap, drone, ducking, fade, flt, growl, hat, hz, kick, lubdub, master, pad, pluck, put, reese, riser, roll, saw, snare, stab, sub, tt

BAR = 4 * B
DUR = 40 * BAR
EYE, B1, BODY, HEART, B2, SYN, B25, HIP, KIT, B3, STARTLE, CHEST, FLASH, NIGHT, B4, CALM, DRIVE = [b * BAR for b in (3, 4.5, 8, 10.5, 12, 13.5, 16.5, 17.75, 20, 22, 24.5, 26.5, 28.5, 30.5, 32.5, 35.5, 37.5)]
STOP, SQUEAL, AGAIN = 2.1 * BAR, KIT + BAR + 0.1, CALM + 1.0
synth.start(DUR, 77)
rnd = synth.rnd
TUNE = [(0, 69, 3), (3, 65, 1), (4, 64, 2), (6, 65, 2), (8, 62, 4), (13, 62, 1), (14, 64, 2),
        (16, 65, 3), (19, 64, 1), (20, 62, 2), (22, 60, 2), (24, 57, 6), (30, 60, 2)]  # two bars, sixteenth steps
MINOR = {38: (50, 53, 57), 43: (55, 58, 62), 45: (52, 57, 60)}  # Dm, Gm, Am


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


def groove(t0, root, lift, steps=range(16), half=True, cut=600):
    for s in steps:
        t = t0 + s * B / 4
        if (s in (0, 6, 10) if half else s % 4 == 0):
            kick(t, 0.9 + 0.4 * lift)
        elif s % 4 != 0 and lift > 0.25:
            reese(t, root, B / 4 * 0.95, 0.35 + 0.4 * lift, cut)
        hat(t, (0.05, 0.05, 0.13, 0.08)[s % 4] * (0.5 + 0.7 * lift))
        if s == 8 if half else s in (4, 12):
            snare(t, 0.35 + 0.45 * lift)


def drop(t0, root, wub=False, steps=range(16)):
    groove(t0, root, 1.0, steps, half=False, cut=820)
    for s in (0, 3, 6, 8, 11, 14):
        if s in steps:
            alarm(t0 + s * B / 4, 0.16)
            stab(t0 + s * B / 4, B * 0.35, synth.CHORDS[root], 0.045, 1700)
    if 0 in steps:
        sub(t0, root - 12, B * 1.8, 0.75)
    if wub:
        growl(t0 + 2 * B, root, 2 * B * 0.96, 2, 0.55)


def tune(t0, play, upto=32, step=B / 4, frm=0):
    for s, m, n in TUNE:
        if frm <= s < upto:
            play(t0 + (s - frm) * step, m, n * step)


bar = lambda b: b * BAR
# the road
rain(0, STOP, 0.16), engine(0, STOP, 0.32), drone(0, STOP, 0.018, 500)
tune(0, lambda t, m, d: radio(t, m, d, 0.5))
for k in range(8):
    hat(k * B, 0.05)
for k in range(5):  # wipers
    t = tt(0.3)
    put("fx", 0.15 + k * 0.6 * 1.3, fade(flt(rnd.standard_normal(len(t)), "band", [500, 1400]) * np.sin(np.pi * t / 0.3), 0.01, 0.01), 0.1, -0.7)
horn(STOP - 1.3, 1.3, 0.34), squeal(STOP - 0.75, 0.75, 0.42), riser(STOP - 1.5, 1.5, 0.8)
boom(STOP, 1.25), ring(STOP, 3.4, 0.05)
# time stops: one heartbeat
for t0, g in ((2.5, 0.8), (3.0, 1.0), (3.5, 1.05), (4.0, 1.1)):
    lubdub(bar(t0), g)
pad(STOP, B1 - STOP, (38, 45, 51), 0.02, 520), riser(bar(3.6), 0.9 * BAR, 0.7)
# brain
for b in range(4):  # 4.5 to 8
    t0 = B1 + b * BAR
    st = range(16) if b < 3 else range(8)
    if t0 + 0.1 < BODY:
        groove(t0, (38, 39, 38, 37)[b], 0.35 + 0.15 * b, st), pad(t0, len(st) * B / 4, synth.CHORDS[(38, 39, 38, 37)[b]], 0.02, 900 + 200 * b)
for s in range(int((BODY - B1 - 1.9) / (B / 2))):
    alarm(B1 + 4 * B + s * B / 2, 0.1 + 0.004 * s, 1800 + 90 * s)
arp(B1 + 2 * BAR, 38, 0.09), arp(B1 + 3 * BAR, 37, 0.1, steps=range(8)), roll(BODY - 2 * B, 2, 0.7), riser(BODY - 1.4 * BAR, 1.4 * BAR, 0.9)
# body and heart
boom(BODY, 1.0), drop(BODY, 38), drop(BODY + BAR, 39, wub=True), drop(BODY + 2 * BAR, 38, steps=range(8))
for s in range(6):
    lubdub(HEART + s * B, 1.35), reese(HEART + (s + 0.5) * B, 38, B / 4, 0.6, 700)
    alarm(HEART + (s + 0.5) * B, 0.13)
pad(HEART, B2 - HEART, synth.CHORDS[37], 0.026, 1200)
# that night: it is written in
drone(B2, SYN - B2, 0.03, 600)
for s in range(6):
    lubdub(B2 + s * B, 0.8 - 0.05 * s)
    alarm(B2 + s * B, 0.08, 1500)
for b, r in enumerate((38, 39, 37)):
    t0 = SYN + b * BAR
    groove(t0, r, 0.4 + 0.2 * b), pad(t0, BAR, synth.CHORDS[r], 0.022, 900 + 300 * b), arp(t0, r, 0.08 + 0.02 * b)
for i in range(5):  # receptors arriving, each a step higher
    pluck(SYN + 2.3 + i * 0.24, (62, 65, 69, 74, 75)[i], 0.4, 0.5 * (-1) ** i, 4200, 0.9), kick(SYN + 2.3 + i * 0.24, 0.5)
drone(B25, KIT - B25, 0.028, 520)
tune(B25, lambda t, m, d: tine(t, m, d, 0.2), 16)
for s, m, n in TUNE:  # the tune falls to pieces
    if s < 26 and rnd.random() < 0.75:
        tine(HIP + 0.9 + (s + rnd.uniform(-1, 1)) * B / 4 * 1.05, m + 12 * int(rnd.integers(0, 2)), n * B / 5, 0.15, rnd.uniform(-0.9, 0.9), rnd.uniform(-0.45, 0.45), 1700)
for k in range(5):
    lubdub(B25 + (1 + 2 * k) * B, 0.45)
# three months later
pad(KIT, SQUEAL - KIT, (50, 57, 60), 0.016, 900)
tune(KIT, lambda t, m, d: tine(t, m, d, 0.2, 0.2), 16)
for k in range(5):
    t = tt(0.05)
    put("fx", KIT + k * B, np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120), 0.12, 0.5)
squeal(SQUEAL, 0.9, 0.3, True), ring(SQUEAL + 0.3, 2.0, 0.03), riser(B3 - 0.9, 0.9, 0.8)
boom(B3, 0.7)
for b in range(3):
    st = range(16) if b < 2 else range(8)
    groove(B3 + b * BAR, (38, 39, 37)[b], 0.6 + 0.15 * b, st, half=b == 0, cut=700)
    for s in st:
        if s % 2 == 0:
            alarm(B3 + b * BAR + s * B / 4, 0.1 + 0.02 * b, 1900 + 300 * b)
roll(STARTLE - 2 * B, 2, 0.8)
smash(STARTLE + 0.47), boom(STARTLE, 1.1)
drop(STARTLE, 38), drop(STARTLE + BAR, 39, wub=True)
for b in (0, 1):
    drop(CHEST + b * BAR, (38, 37)[b], wub=b == 1)
    for s in range(4):
        lubdub(CHEST + b * BAR + s * B, 0.9)
# the road comes back
rain(FLASH, NIGHT - FLASH, 0.24, False), horn(FLASH + 0.5, NIGHT - FLASH - 0.6, 0.26), boom(FLASH + 0.2, 1.0)
tune(FLASH, lambda t, m, d: radio(t, m, d, 0.75, -0.35), 32)
for b in (0, 1):
    groove(FLASH + b * BAR, 38, 0.9, half=False), growl(FLASH + b * BAR, 38 + b, BAR * 0.97, 3, 0.6), pad(FLASH + b * BAR, BAR, (50, 51, 57, 62), 0.028, 1500)
# 3 AM
drone(NIGHT, B4 - NIGHT, 0.024, 380)
for k in range(8):
    t = tt(0.05)
    put("fx", NIGHT + k * B, np.sin(2 * np.pi * (1900 if k % 2 else 2400) * t) * np.exp(-t * 110), 0.16, 0.5)
for k in range(4):
    lubdub(NIGHT + 2 * k * B, 0.55), alarm(NIGHT + (2 * k + 1.5) * B, 0.045, 1000)
# therapy: the tune finds its place again over a slow beat
for b, r in enumerate((38, 43, 45)):
    t0 = B4 + b * BAR
    pad(t0, BAR, MINOR[r], 0.026, 900 + 250 * b), sub(t0, r - 12, 1.7 * B, 0.6), groove(t0, r, 0.2 + 0.03 * b)
    for s in range(0, 16, 2):
        pluck(t0 + s * B / 4, MINOR[r][(s // 2) % 3] + 12, 0.1, 0.6 * (-1) ** (s // 2), 2200, 0.5)
tune(B4, lambda t, m, d: tine(t, m, d, 0.26), 32), tune(B4 + 2 * BAR, lambda t, m, d: tine(t, m, d, 0.26), 16)
alarm(B4 + B, 0.06, 1100), alarm(B4 + BAR + B, 0.035, 900)
# another morning, the same sound
pad(CALM, DRIVE - CALM, (50, 57, 60, 65), 0.02, 1000), squeal(AGAIN, 0.8, 0.2, True), alarm(AGAIN + 0.15, 0.06, 1300)
tune(CALM, lambda t, m, d: tine(t, m, d, 0.22, 0.2), 32)
for k in (0, 2, 4, 6):
    sub(CALM + k * B, (26, 26, 31, 33)[k // 2], 1.5 * B, 0.45)
# the road again, and the tune goes all the way through
engine(DRIVE, DUR - DRIVE, 0.26)
for b, r in enumerate((38, 43, 38)):
    t0 = DRIVE + b * BAR
    d = min(BAR, DUR - t0)
    pad(t0, d, MINOR[r], 0.03, 1500), sub(t0, r - 12, 1.7 * B, 0.65)
    groove(t0, r, 0.3, range(16 if b < 2 else 4))
tune(DRIVE, lambda t, m, d: (tine(t, m, d, 0.27), radio(t, m, d, 0.22)), 32)
tine(DRIVE + 2 * BAR, 62, 1.0, 0.3), rain(DUR - 0.9, 0.9, 0.16)
loud = lambda s: BODY <= s * B < B2 or STARTLE <= s * B < NIGHT
quiet = lambda s: s * B < B1 or B25 <= s * B < B3 or NIGHT <= s * B < B4 or s * B >= CALM
master(sys.argv[1], ducking([s for s in range(160) if not quiet(s)], lambda s: 0.7 if loud(s) else 0.4))
