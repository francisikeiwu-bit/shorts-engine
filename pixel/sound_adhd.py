"""Soundtrack for the ADHD episode: a riff that can never finish its own line, until something lets it.

G minor at night: the tune breaks off before its last notes every time and the cuts close in on it. By day the same tune, in B flat, gets
to the end of the line and lands. At night it breaks off again."""
import sys

import numpy as np

import synth
from synth import B, SR, boom, clap, ducking, fade, flt, growl, hat, hz, kick, master, pad, pluck, put, reese, riser, roll, snare, stab, sub, tt

DUR = 148 * B
synth.start(DUR, 52)
rnd = synth.rnd
BAR = 4 * B
CH = {43: (55, 58, 62), 39: (55, 58, 63), 36: (55, 60, 63), 38: (54, 57, 62), 34: (53, 58, 62), 41: (53, 57, 60)}  # Gm, Eb, Cm, D, Bb, F
NIGHT, DAY = [43, 39, 36, 38], [34, 41, 39, 34]
HOOK = {  # sixteenth step, note, length: a run up that has to come down again to make sense
    43: [(0, 67, 1), (1, 70, 1), (2, 74, 2), (5, 74, 1), (6, 72, 2), (8, 70, 1), (10, 72, 2), (12, 74, 1), (13, 72, 1), (14, 67, 2)],
    39: [(0, 67, 1), (1, 70, 1), (2, 75, 2), (5, 75, 1), (6, 74, 2), (8, 70, 1), (10, 72, 2), (12, 74, 1), (13, 70, 1), (14, 67, 2)],
    36: [(0, 67, 1), (1, 72, 1), (2, 75, 2), (5, 75, 1), (6, 74, 2), (8, 72, 1), (10, 70, 2), (12, 72, 1), (13, 70, 1), (14, 67, 2)],
    38: [(0, 66, 1), (1, 69, 1), (2, 74, 2), (5, 74, 1), (6, 72, 2), (8, 69, 1), (10, 70, 2), (12, 72, 1), (13, 69, 1), (14, 66, 2)],
    34: [(0, 70, 1), (1, 74, 1), (2, 77, 2), (5, 77, 1), (6, 75, 2), (8, 74, 1), (10, 75, 2), (12, 77, 1), (13, 74, 1), (14, 70, 2)],
    41: [(0, 69, 1), (1, 72, 1), (2, 77, 2), (5, 77, 1), (6, 75, 2), (8, 74, 1), (10, 72, 2), (12, 74, 1), (13, 72, 1), (14, 69, 2)],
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
NIGHTLY = lambda s: s < 11  # the line always breaks off here


def chime(t0, m, g, pan=0.0):
    d = tt(1.6)
    put("synth", t0, fade((np.sin(2 * np.pi * hz(m) * d) + 0.4 * np.sin(2 * np.pi * 3 * hz(m) * d) * np.exp(-d * 6)) * np.exp(-d * 3.2), 0.003, 0.3), g, pan)


def arp(t0, root, g, n=16, cut=2600):
    for s in range(n):
        pluck(t0 + s * B / 4, (CH[root][0], CH[root][2], CH[root][1] + 12, CH[root][2])[s % 4] + 12, g, 0.6 * (-1) ** s, cut, 0.2)


def buzz(t0):
    for i in range(3):
        d = tt(0.24)
        put("fx", t0 + 0.34 * i, fade(flt(np.sign(np.sin(2 * np.pi * 155 * d)), "low", 900)), 0.42)


for i in range(148):  # the clock never stops, except when everything does
    if not 60 <= i < 64:
        tock(i * B, 0.2 if i < 8 or 64 <= i < 72 or i >= 140 else 0.09, i % 2 == 0)
for bar in range(37):
    t0, r = bar * BAR, (NIGHT if bar < 17 or bar >= 35 else DAY)[(bar if bar < 17 else bar - 17) % 4]
    if bar < 2:  # one page to read
        hook(t0, r, mallet(0.34), NIGHTLY), pad(t0, BAR, CH[r], 0.022, 800 + 200 * bar)
        for k in (0, 2) if bar == 0 else (0, 1, 2, 3):
            kick(t0 + k * B, 0.7)
    elif bar < 5:  # brain: the groove, then the daydream leaks in
        groove(t0, r, 0.6, cut=680), hook(t0, r, mallet(0.28 if bar < 4 else 0.12), NIGHTLY), pad(t0, BAR, CH[r], 0.02, 1100)
    elif bar < 8:  # network: a clean thought, then everyone talks at once
        groove(t0, r, 0.65 if bar < 7 else 0.35)
        if bar == 5:
            hook(t0, r, mallet(0.36), NIGHTLY)
        elif bar == 6:
            for s, m, n in HOOK[r]:
                wood(t0 + (s + rnd.uniform(-0.7, 0.7)) * B / 4, m + rnd.choice((0, 0, 1, -1)), 0.24, rnd.uniform(-0.8, 0.8))
        pad(t0, BAR, CH[r], 0.022, 900)
    elif bar == 8:
        groove(t0, r, 0.3)
    elif bar == 9:
        groove(t0, r, 0.3, range(8)), drop(t0, r, 8, 16)
    elif bar == 10:  # the phone wins
        drop(t0, r, wub=True)
    elif bar == 11:  # 12 AM: the line again
        groove(t0, r, 0.8), hook(t0, r, mallet(0.3), lambda s: s < 9)
    elif bar == 12:  # 1 AM: the leg
        groove(t0, r, 1.0)
        for s in range(32):
            hat(t0 + s * B / 8, 0.12 if s % 4 else 0.2)
        for s in range(16):
            pluck(t0 + s * B / 4, CH[r][s % 3] + 12, 0.15, 0.6 * (-1) ** s, 2300, 0.12)
    elif bar == 13:  # rounds get shorter
        drop(t0, r), roll(t0 + 3 * B, 4, 0.4)
    elif 14 <= bar < 16:  # everything at full volume, climbing
        drop(t0, r + 0, 0, 16 if bar == 14 else 12, wub=bar == 14), arp(t0, r, 0.12, 16 if bar == 14 else 12, 3400)
    if 11 <= bar < 14:
        stab(t0, B * 0.5, CH[r], 0.05, 2000)
    if bar == 16:  # head on the book: only the clock, far away
        pad(t0 + B, 3 * B, CH[43], 0.016, 420)
    if 17 <= bar < 19:  # 8 AM
        pad(t0, BAR, CH[r], 0.03, 1300)
        for i, m in enumerate((70, 74, 77, 82)):
            chime(t0 + i * B, m if bar == 17 else m - 1 if i == 0 else m, 0.13, 0.4 * (-1) ** i)
        if bar == 18:
            for k in range(4):
                kick(t0 + k * B, 0.45 + 0.1 * k)
    elif 19 <= bar < 21:  # down, and into the blood
        groove(t0, r, 0.4, cut=460), pad(t0, BAR, CH[r], 0.022, 1000), arp(t0, r, 0.06, cut=1500)
    elif 21 <= bar < 23:  # the enzyme cuts: snips on the off-beats
        groove(t0, r, 0.6, cut=600), arp(t0, r, 0.09, cut=2000), pad(t0, BAR, CH[r], 0.02, 1200)
    elif 23 <= bar < 26:  # synapse: it fills up
        k = bar - 23
        groove(t0, r, 0.6 + 0.15 * k, cut=560 + 160 * k), arp(t0, r, 0.09 + 0.02 * k, cut=1800 + 600 * k), hook(t0, r, mallet(0.16 + 0.07 * k), lambda s: s < (6, 11, 13)[k]), pad(t0, BAR, CH[r], 0.022, 1100 + 300 * k)
    elif 26 <= bar < 29:  # the thought holds: the whole line, for the first time
        drop(t0, r, wub=bar == 28), arp(t0, r, 0.08, cut=3000)
    elif 29 <= bar < 34:  # 10 AM: easy, on the beat, every line finished
        groove(t0, r, 0.75, cut=760), hook(t0, r, mallet(0.34)), pad(t0, BAR, CH[r], 0.026, 1700)
        if bar != 31:
            arp(t0, r, 0.07, cut=2600)
        if bar in (31, 32):
            stab(t0 + 1.5 * B, B * 0.4, CH[r], 0.04, 1700), stab(t0 + 3 * B, B * 0.4, CH[r], 0.04, 1700)
    elif bar == 34:  # last page
        drop(t0, 34, to=12), [chime(t0 + (3 + i / 4) * B, m, 0.13, 0.5 * (-1) ** i) for i, m in enumerate((74, 77, 82, 86))]
    elif bar == 35:  # it wears off
        groove(t0, 43, 0.3), hook(t0, 43, mallet(0.26), lambda s: s < 9), pad(t0, BAR, CH[43], 0.024, 900)
    elif bar == 36:
        hook(t0, 43, mallet(0.32), lambda s: s < 6), pad(t0, 2 * B, CH[43], 0.02, 600)
        for k in (0, 2):
            kick(t0 + k * B, 0.55)
dream(4.1 * BAR, 0.95, 0.1), dream(11 * BAR, 1, 0.09)
for bar, g in ((2, 0.6), (9.5, 1.0), (11, 0.7), (14.5, 1.0), (19, 0.5), (20.5, 0.6), (26, 1.0), (29, 0.6), (34, 0.7)):
    boom(bar * BAR, g)
for a, b, g in ((6, 7.9, 0.1), (13.9, 16.1, 0.15)):  # every other cell
    for x in np.arange(a * BAR, b * BAR, 0.05):
        d = tt(0.05)
        put("fx", x + rnd.uniform(0, 0.04), np.sin(2 * np.pi * rnd.uniform(400, 1900) * d) * np.exp(-d * 90), g, rnd.uniform(-0.9, 0.9))
for bar, m, g in ((7.0, 74, 0.16), (15.75 + 0.0, 79, 0.24)):  # the tape runs down: thought lost, and later the whole night
    d = tt(1.2)
    put("synth", bar * BAR, fade(flt(synth.saw(1, np.cumsum(hz(m) * 2 ** (-2.6 * d)) / SR), "low", 1700) * np.exp(-d * 1.5), 0.01, 0.2), g)
boom(16.0 * BAR, 1.0)
buzz(8 * BAR + 0.36), buzz(31 * BAR + 0.16)
for k in range(6):  # jaws closing, one molecule at a time
    d = tt(0.05)
    put("fx", 20.5 * BAR + 1.42 + 0.42 * k, flt(rnd.standard_normal(len(d)), "high", 3500) * np.exp(-d * 120), 0.3, 0.3 * (-1) ** k), chime(20.5 * BAR + 1.45 + 0.42 * k, (82, 86, 89, 94, 89, 86)[k], 0.07)
riser(8.8 * BAR, 0.7 * BAR, 0.8), riser(13 * BAR, 1.5 * BAR, 0.9), riser(25 * BAR, BAR, 1.0), roll(25.5 * BAR, 2, 0.6)
quiet = set(range(63, 69)) | set(range(88, 92)) | set(range(145, 148))
loud = lambda s: 38 <= s < 63 or 104 <= s < 139
master(sys.argv[1], ducking([s for s in range(148) if s not in quiet], lambda s: 0.7 if loud(s) else 0.42))
