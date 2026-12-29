"""Soundtrack for the ADHD episode: a clock that never stops, a riff that keeps losing its place, and one thing that finally holds it.

F minor, dark. The band changes channel whenever attention does; it only plays together when something interesting lands."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, clap, ducking, fade, flt, growl, hat, hz, kick, master, pad, pluck, put, reese, riser, roll, snare, stab, sub, tt

DUR = 128 * B
synth.start(DUR, 41)
rnd = synth.rnd
BAR = 4 * B
CH = {41: (53, 56, 60), 37: (49, 53, 56), 34: (53, 58, 61), 36: (52, 55, 60)}  # Fm, Db, Bbm, C
ROOTS = [41, 41, 37, 36]
HOOK = {  # sixteenth step, note, length: it circles, like rereading a line
    41: [(0, 72, 1), (2, 72, 1), (3, 75, 1), (5, 72, 1), (6, 77, 2), (9, 75, 1), (11, 72, 1), (12, 73, 2), (14, 68, 2)],
    37: [(0, 73, 1), (2, 73, 1), (3, 77, 1), (5, 73, 1), (6, 80, 2), (9, 77, 1), (11, 73, 1), (12, 72, 2), (14, 68, 2)],
    34: [(0, 73, 1), (2, 73, 1), (3, 77, 1), (5, 73, 1), (6, 77, 2), (9, 75, 1), (11, 73, 1), (12, 72, 2), (14, 70, 2)],
    36: [(0, 72, 1), (2, 72, 1), (3, 76, 1), (5, 72, 1), (6, 79, 2), (9, 76, 1), (11, 72, 1), (12, 73, 1), (13, 72, 1), (14, 67, 2)],
}


def tock(t0, g, high):
    d = tt(0.06)
    put("fx", t0, np.sin(2 * np.pi * (2300 if high else 1650) * d) * np.exp(-d * 110) + 0.4 * flt(rnd.standard_normal(len(d)), "high", 5000) * np.exp(-d * 260), g, 0.35 if high else -0.35)


def wood(t0, m, g, pan=0.0):
    """Hollow mallet: the thought itself."""
    d = tt(0.4)
    f = hz(m)
    put("synth", t0, fade((np.sin(2 * np.pi * f * d) + 0.5 * np.sin(2 * np.pi * 4 * f * d) * np.exp(-d * 30) + 0.35 * np.sin(2 * np.pi * f / 2 * d)) * np.exp(-d * 11), 0.001, 0.03), g, pan)


def buzzlead(t0, m, d, g, cut):
    x = tt(d)
    p = np.cumsum(hz(m) * (1 + 0.04 * np.exp(-x * 50))) / SR
    y = np.sign(np.sin(2 * np.pi * p)) + 0.9 * synth.saw(1, p * 1.006) + 0.9 * synth.saw(1, p * 0.5)
    put("synth", t0, fade(np.tanh(0.9 * flt(y, "low", cut)) * np.minimum(1, np.exp(-(x - d * 0.8) * 14)), 0.004, 0.02), g)


def dream(t0, bars, g):
    """The daydream: soft glassy notes in threes, floating free of the beat."""
    for i in range(int(bars * 16 / 3)):
        m = (80, 84, 87, 92, 87, 84, 85, 91)[i % 8]
        d = tt(1.1)
        f = hz(m)
        put("synth", t0 + i * 0.75 * B, fade((np.sin(2 * np.pi * f * d) + 0.3 * np.sin(2 * np.pi * 2.76 * f * d) * np.exp(-d * 8)) * np.exp(-d * 4), 0.004, 0.2), g, 0.8 * np.sin(i * 0.9))


def hook(t0, root, play, keep=lambda s: True):
    for s, m, n in HOOK[root]:
        if keep(s):
            play(t0 + s * B / 4, m, n * B / 4 * 0.95)


def groove(t0, root, lift, steps=range(16), cut=600):
    """Kick, off-beat rolling bass, broken hats."""
    for s in steps:
        t = t0 + s * B / 4
        if s % 4 == 0:
            kick(t, 0.75 + 0.5 * lift)
        elif s % 4 != 3 or lift > 0.6:
            reese(t, root, B / 4 * 0.95, 0.42 + 0.36 * lift, cut)
        hat(t, (0.05, 0.07, 0.16, 0.1)[s % 4] * (0.6 + 0.6 * lift))
        if s in (4, 12):
            snare(t, 0.3 + 0.4 * lift)


def drop(t0, root, frm=0, to=16, wub=False):
    """Everything in step: hook on the lead, stabs, sub."""
    st = range(frm, to)
    groove(t0, root, 1.0, st, 850)
    hook(t0, root, lambda t, m, d: (buzzlead(t, m - 12, d, 0.15, 2600), wood(t, m, 0.16)), lambda s: frm <= s < to)
    for s in (0, 3, 6, 10, 13):
        if s in st:
            stab(t0 + s * B / 4, B * 0.4, CH[root], 0.045, 1700)
    if frm == 0:
        sub(t0, root - 12, B * 1.8, 0.7)
    if wub:
        growl(t0 + 2 * B, root, 2 * B * 0.96, 2, 0.5)


mallet = lambda g, pan=0.0: lambda t, m, d: wood(t, m, g, pan)
for i in range(128):  # the clock: the one thing that never stops
    tock(i * B, 0.2 if i < 16 or i >= 122 else 0.1, i % 2 == 0)
for bar in range(32):
    r, t0 = ROOTS[bar % 4], bar * BAR
    if bar < 4:  # one page to read
        hook(t0, r, mallet(0.3)), pad(t0, BAR, CH[r], 0.022, 700 + 150 * bar)
        if bar >= 2:
            for k in (0, 2):
                kick(t0 + k * B, 0.7)
    elif bar < 8:  # brain: groove, then the daydream leaks in
        groove(t0, r, 0.45), hook(t0, r, mallet(0.24 if bar < 6 else 0.14)), pad(t0, BAR, CH[r], 0.02, 1100)
    elif bar < 11:  # synapse: the signal thins out
        k = (0.55, 0.3, 0.0)[bar - 8]
        groove(t0, r, k, cut=560 - 160 * (bar - 8)), hook(t0, r, mallet(0.24 - 0.06 * (bar - 8)), lambda s: rnd.random() < 1 - 0.3 * (bar - 8)), pad(t0, BAR, CH[r], 0.02, 1000 - 250 * (bar - 8))
    elif bar < 14:  # network: one clean thought, then everyone talks at once
        groove(t0, r, 0.5 if bar < 13 else 0.2)
        if bar == 11:
            hook(t0, r, mallet(0.32))
        elif bar == 12:
            for s, m, n in HOOK[r]:
                if rnd.random() < 0.65:
                    wood(t0 + (s + rnd.uniform(-0.7, 0.7)) * B / 4, m + rnd.choice((0, 0, 1, -1)), 0.24, rnd.uniform(-0.8, 0.8))
        pad(t0, BAR, CH[r], 0.022, 900)
    elif 16 <= bar < 18:  # the far-off reward, almost nothing
        st = range(16) if bar == 16 else range(8)
        for s in st:
            if s % 8 == 0:
                kick(t0 + s * B / 4, 0.55)
        pad(t0, BAR if bar == 16 else 2 * B, CH[r], 0.022, 600)
        if bar == 17:
            drop(t0, r, 8, 16)
    elif bar == 18:
        drop(t0, r, wub=True)
    elif bar < 21:  # the leg: sixteenths that will not sit down
        groove(t0, r, 0.75)
        for s in range(16):
            pluck(t0 + s * B / 4, CH[r][s % 3] + 12, 0.17 if s % 4 == 0 else 0.11, 0.6 * (-1) ** s, 2300, 0.12)
    elif bar < 23:  # channel one: drifting
        groove(t0, r, 0.25), hook(t0, r, mallet(0.18), lambda s: s < (9 if bar == 21 else 4))
    elif bar < 25:  # channel two: fidgeting
        for s in (0, 3, 6, 10, 11, 14):
            kick(t0 + s * B / 4, 1.0), reese(t0 + s * B / 4, r, B / 4 * 0.9, 0.6, 700)
        for s in range(32):
            hat(t0 + s * B / 8, 0.12 if s % 4 else 0.2)
        snare(t0 + B, 0.6), snare(t0 + 3 * B, 0.6)
        for s in range(16):
            pluck(t0 + s * B / 4, CH[r][s % 3] + 12, 0.14, 0.6 * (-1) ** s, 2000, 0.12)
    elif bar < 27:  # channel three: the phone wins
        drop(t0, r, to=16 if bar == 25 else 12)
    elif bar < 30:  # locked in: for once the whole band is on the same line
        drop(t0, r, wub=bar == 28)
        for s in range(16):
            pluck(t0 + s * B / 4, (CH[r][0], CH[r][2], CH[r][1] + 12, CH[r][2])[s % 4] + 12, 0.08, 0.6 * (-1) ** s, 3000, 0.2)
    elif bar == 30:
        drop(t0, r, to=12)
    else:  # still on page one
        hook(t0, 41, mallet(0.36), lambda s: s < 7)
dream(6.2 * BAR, 1.8, 0.085), dream(21 * BAR, 2, 0.1)
for bar, g in ((4, 0.6), (17.5, 1.0), (25, 0.5), (27, 0.9)):
    boom(bar * BAR, g)
for a, b in ((12, 14.2),):  # every other cell
    for x in np.arange(a * BAR + 0.5, b * BAR, 0.055):
        d = tt(0.05)
        put("fx", x + rnd.uniform(0, 0.04), np.sin(2 * np.pi * rnd.uniform(400, 1700) * d) * np.exp(-d * 90), 0.1, rnd.uniform(-0.9, 0.9))
d = tt(1.1)  # thought lost: the tape runs down
put("synth", 13.4 * BAR, fade(flt(synth.saw(1, np.cumsum(hz(72) * 2 ** (-2.4 * d)) / SR), "low", 1500) * np.exp(-d * 1.6), 0.01, 0.2), 0.16)
for i in range(3):  # the phone, on the desk
    d = tt(0.24)
    put("fx", 14.5 * BAR + 0.42 + 0.34 * i, fade(flt(np.sign(np.sin(2 * np.pi * 155 * d)), "low", 900)), 0.42)
for x, f in ((15.2, 1318), (15.27, 1760)):
    d = tt(0.7)
    put("fx", x * BAR, np.sin(2 * np.pi * f * d) * np.exp(-d * 7), 0.16)
riser(16.4 * BAR, 1.1 * BAR, 0.9), roll(16.75 * BAR, 3, 0.7), riser(26.5 * BAR, 0.5 * BAR, 0.6)
loud = lambda s: 70 <= s < 84 or 100 <= s < 123
master(sys.argv[1], ducking([s for s in range(128) if not 56 <= s < 64 and s < 123], lambda s: 0.72 if loud(s) else 0.4))
