"""Molly short at 112.5 BPM (retime/molly.json): an original, warm amapiano instrumental with Afrobeats percussion. A major, and the same tune over the minor chords once the good nights are spent.

The tune is the love she feels: whole when the serotonin pours out, grey on Tuesday, and torn by the heat at the end."""
import sys

import synth

if synth.BPM != 112.5: sys.exit("run with BPM=112.5")
from floor import *
from synth import boom, dirt, double, lubdub, riser, seasick, sub, sweep

CUES = dict(eve=0, take=2, gut=3.5, blood=5, pump=6, love=9, hug=10.5, eye=12, jaw=13, heat=14, tue=15.5, empty=17, m0=18, m2=19, m4=20, again=21, vessels=22.5, muscle=24, seizure=25.5, collapse=27, organs=29, stop=31, back=32)
BARS = 34
DUR = BARS * BAR
synth.start(DUR, 707)
TUNE = [(0, 73, 3), (3, 76, 3), (6, 78, 4), (12, 76, 2), (14, 73, 2), (16, 71, 3), (19, 73, 3), (22, 69, 6), (30, 71, 2), (32, 73, 3), (35, 76, 3), (38, 81, 4), (44, 78, 2), (46, 76, 2), (48, 78, 3), (51, 76, 3), (54, 71, 6), (62, 71, 2)]
LOVE = [(33, (57, 61, 64, 71)), (42, (57, 61, 64, 68)), (38, (57, 61, 64, 66)), (40, (56, 59, 64, 66))]  # A add9, F#m9, Dmaj9, E6
GREY = [(42, (57, 61, 64, 68)), (38, (57, 61, 62, 66)), (35, (57, 62, 66, 69)), (37, (56, 61, 64, 68))]  # F#m9, D, Bm7, C#m7
PLAN = [(0, 0), (6, 1), (24, 2.5), (32, 2)]
tr, grey = Track(LOVE, TUNE, PLAN, 0.14), Track(GREY, TUNE, PLAN, 0.14)
LOGS = {0: (0, 2, 0), 3: (0, 3, 0), 6: (7, 2, 0), 8: (12, 3, -2), 11: (7, 2, 0), 14: (0, 2, 2), 16: (0, 2, 0), 19: (0, 2, 0), 22: (12, 3, 0), 25: (10, 2, -3), 27: (7, 3, -7), 30: (4, 2, 3)}
SPARSE = {0: (0, 5, 0), 6: (7, 4, -7), 16: (0, 5, 0), 22: (12, 5, -12)}


def sung(g=1.0, up=0, long=1.0, scoop=1.2, late=0.0):
    def v(t, m, d, s):
        reed(t + late, m + up, d * long + 0.05, 0.15 * g, scoop, 0.08), pulse(t + late, m + up, d * long, 0.06 * g, 0.5, -0.15, 0.004, scoop, 2.4, 3800)
    return v


def third(g=1.0):
    """A second pipe under the first, in the scale."""
    def v(t, m, d, s):
        q = next(m - k for k in (3, 4, 5) if (m - k) % 12 in (9, 11, 1, 4, 6, 8, 2))
        reed(t, q, d, 0.09 * g, 1.0, -0.5)
    return v


def music_box(g=1.0, up=12):
    def v(t, m, d, s):
        pulse(t, m + up, B * 0.7, 0.07 * g, 0.25, 0.35, 0, 0, 6), pulse(t + 3 * Q, m + up, B * 0.5, 0.028 * g, 0.125, -0.6, 0, 0, 6)
    return v


def wide(g=1.0, up=0, vib=0.006, scoop=0.5):
    def v(t, m, d, s):
        pulse(t, m + up, d, 0.12 * g, 0.5, -0.3, vib, scoop, 2), pulse(t, m + up + 0.1, d, 0.1 * g, 0.25, 0.3, vib, scoop, 2), strings(t, m + up, d, 0.03 * g, 3600)
    return v


def hands(a, b, g=1.0):
    """Afrobeats hand drums that talk around the log drum."""
    for s in steps(a, b):
        k = s % 16
        for p, m, h in ((2, 62, 0.8), (3, 62, 0.5), (6, 57, 1.0), (9, 64, 0.6), (11, 57, 0.8), (13, 62, 0.7), (14, 64, 0.9), (15, 67, 0.5)):
            if k == p: tom(tr.t(s), m, 0.17 * h * g, 0.5 * (-1) ** p)


L, G = lambda a, b, logs=LOGS, **k: piano(tr, a, b, logs, **k), lambda a, b, logs=LOGS, **k: piano(grey, a, b, logs, **k)
L(0, 2), hands(0, 2, 0.8), tr.sing(0, 2, sung(1.05)), tr.sing(0, 2, music_box(0.5))
L(2, 3.5, ky=1.1), hands(2, 3.5, 0.6), tr.sing(2, 3.5, sung(0.9)), tr.sing(2, 3.5, music_box(0.9))
L(3.5, 5, rm=0.7, arp=0.6), hands(3.5, 5), tr.sing(3.5, 5, music_box(1.4))
L(5, 6, arp=1.0, air=0.7), hands(5, 6), tr.sing(5, 6, sung(0.8)), tr.sing(5, 6, music_box(0.9))
# the pumps: tidy at first, then they turn round and everything pours out
L(6, 7.33, SPARSE, kicks=0.8, rm=0.5, arp=0.6, pd=1.4), tr.sing(6, 7.33, music_box(1.2, 0), lambda s: s % 2 == 0)
L(7.33, 9, kicks=1.05, arp=1.3, air=1.2, rm=1.1), hands(7.33, 9), tr.sing(7.33, 9, sung(1.0)), tr.sing(7.33, 9, wide(0.6)), riser(6.6 * BAR, 0.73 * BAR, 0.8), boom(7.33 * BAR, 0.6)
for s in steps(7.33, 9): pulse(tr.t(s), (73, 76, 81, 85, 88)[s % 5], Q * 2, 0.035, 0.125, 0.7 * (-1) ** s, 0, 0, 8)
# everybody is loved: the full tune in two parts
L(9, 12, kicks=1.1, lg=1.1, arp=1.1, air=1.5, rm=1.2), hands(9, 12, 1.1), tr.sing(9, 12, sung(1.1)), tr.sing(9, 12, third(1.0)), tr.sing(9, 12, wide(0.55)), tr.sing(10.5, 12, music_box(0.8))
L(12, 13, kicks=1.0, arp=1.4, air=1.5), hands(12, 13), tr.sing(12, 13, music_box(1.6)), tr.sing(12, 13, sung(0.6))
L(13, 14, kicks=1.1, rm=1.9, arp=0.8, grit=0.15), hands(13, 14, 1.2), tr.sing(13, 14, lambda t, m, d, s: [pulse(t + i * Q, m, Q * 0.5, 0.15, 0.25, 0.3 * (-1) ** i, 0, 0, 7) for i in range(int(d / Q + 0.5))])  # the jaw: every note ground into sixteenths
L(14, 15.5, kicks=1.0, arp=0.9, air=1.0, grit=0.25), hands(14, 15.5), tr.sing(14, 15.5, wide(0.9, 0, 0.015, 1.5)), tr.sing(14, 15.5, sung(0.7, 0, 1.2, 2.5))
# Tuesday: the same tune over the grey chords, nearly no drums
G(15.5, 17, SPARSE, kicks=0.55, shk=0.45, rm=0.15, ky=1.1, pd=1.9, lg=0.8), grey.sing(15.5, 17, sung(0.95, 0, 1.2, 2.5, 0.02))
G(17, 18, SPARSE, kicks=0.5, shk=0.4, rm=0.1, ky=0.8, pd=1.8, lg=0.7), grey.sing(17, 18, music_box(1.5, 0), lambda s: s % 16 in (0, 6, 12))
# a year of weekends: up, down, up, down, each one heavier
for i in range(6):
    a = 18 + i / 2
    x = i / 5
    if i % 2 == 0: G(a, a + 0.5, kicks=1.0 + 0.1 * x, rm=1 + 0.4 * x, arp=0.9 + 0.4 * x, air=0.8, grit=0.1 + 0.2 * x), hands(a, a + 0.5), grey.sing(a, a + 0.5, wide(0.9 + 0.2 * x)), grey.sing(a, a + 0.5, sung(0.8))
    else: G(a, a + 0.5, SPARSE, kicks=0.8 + 0.2 * x, shk=0.8, rm=0.5 + 0.4 * x, pd=1.6, ky=1.0, grit=0.1 + 0.2 * x), grey.sing(a, a + 0.5, sung(1.0, 0, 1.2, 2.5))
# last night: hotter and hotter
for i, (a, b) in enumerate(((21, 22.5), (22.5, 24), (24, 25.5))):
    x = i / 2
    G(a, b, kicks=1.1 + 0.15 * x, shk=1.1 + 0.3 * x, rm=1.2 + 0.4 * x, arp=1.1 + 0.4 * x, air=0.9 + 0.5 * x, grit=0.3 + 0.25 * x), hands(a, b, 1.0 + 0.3 * x)
    grey.sing(a, b, wide(0.9 + 0.2 * x, 0, 0.008 + 0.008 * x, 1 + x)), grey.sing(a, b, sung(0.7, 0, 1.1, 2 + x))
    if i:
        for s in steps(a, b):
            if s % 4 == 0: lubdub(tr.t(s), 0.5 + 0.2 * x)
            if i == 2 and s % 2 == 0: strings(tr.t(s), grey.chord(s)[1][(s // 2) % 4] + 12, Q * 1.6, 0.04 + 0.0008 * (s - 384), 4200)
            if i == 2 and s >= 396: clap(tr.t(s), 0.1 + 0.03 * (s - 396))
riser(24.4 * BAR, 1.1 * BAR, 1.2), boom(25.5 * BAR, 1.1)
# the seizure: every drum fires at once, the tune jolts
JOLT = {**LOGS, 1: (1, 1, 0), 5: (13, 1, -6), 10: (0, 1, 0), 13: (12, 1, 5), 17: (13, 1, 0), 21: (0, 1, 11), 24: (1, 2, 0)}
G(25.5, 27, JOLT, kicks=1.35, lg=1.1, shk=1.6, rm=1.7, grit=0.85, arp=1.6, air=1.8), hands(25.5, 27, 1.8)
grey.sing(25.5, 27, lambda t, m, d, s: [(pulse(t + i * Q, m + 12 * (i % 2), Q * 0.9, 0.23, 0.5, 0.3 * (-1) ** i, 0.02, 0, 3), strings(t + i * Q, m, Q * 0.8, 0.07, 5200)) for i in range(int(d / Q + 0.5))]), grey.sing(25.5, 27, lambda t, m, d, s: pulse(t + 1.5 * Q, m + 1, d, 0.1, 0.125, 0.7, 0.03, 4, 3))
for s in steps(25.5, 27):
    if (s - 408) % 24 in (0, 1, 3, 6, 8, 9, 11, 14, 16, 17, 20, 22): kick(tr.t(s), 0.9), snare(tr.t(s), 0.3)
# she goes down with the tune, then the love theme once more, very far away
for i, m in enumerate((85, 81, 78, 76, 73, 69, 66, 64)):
    t = (27 * 16 + i) * Q
    pulse(t, m, Q * 1.6, 0.17 - 0.008 * i, 0.5, 0.2 * (-1) ** i, 0, 1, 4), log(t, m - 31, Q * 1.5, 0.5 - 0.03 * i, -1), tom(t, m - 12, 0.25 - 0.02 * i)
for s in steps(27.5, 31): shaker(tr.t(s), 0.05)
for b, (r, ns) in ((27.5, GREY[1]), (28.5, GREY[2]), (29.5, GREY[0]), (30.5, GREY[3])): keys(b * BAR, ns, 3.6 * B, 0.095), pad(b * BAR, BAR + 0.2, ns, 0.016, 1000), sub(b * BAR, r, 3.6 * B, 0.26)
for s in steps(27.5, 31):
    i = s - 440
    if i in (0, 6, 13, 21, 30, 40): lubdub(tr.t(s), 1.0 - 0.006 * i)
    if i % 8 == 0: kick(tr.t(s), 0.4)
for i, (m, d) in enumerate(((73, 3), (76, 3), (78, 6), (76, 2), (73, 2), (71, 4), (73, 4), (69, 8))):
    t = (28 * 16 + sum((3, 3, 6, 2, 2, 4, 4, 8)[:i]) * 1.5) * Q
    reed(t, m - 12, d * 1.5 * Q, 0.15, 2.2, 0.1, 0.8)
pad(31 * BAR, BAR + 0.2, LOVE[3][1], 0.018, 900), sub(31 * BAR, 40, 2.5 * B, 0.3), riser(31.4 * BAR, 0.6 * BAR, 0.6)
for i, m in enumerate((64, 68, 71, 76)): reed((31.5 * 16 + 2 * i) * Q, m, Q * 2, 0.09 + 0.015 * i, 1, 0.1, 0.5), shaker((31.5 * 16 + 2 * i) * Q, 0.06)
L(32, 34), hands(32, 34, 0.8), tr.sing(32, 34, sung(1.05)), tr.sing(32, 34, music_box(0.5))
for b, r, g in ((2, 38, 0.7), (6, 42, 0.9), (9, 40, 1.0), (12, 38, 0.8), (14, 42, 0.9), (15.5, 42, 0.6), (18, 42, 0.9), (21, 37, 1.1), (22.5, 38, 1.0), (24, 35, 1.1), (32, 40, 0.9)): roll_in(b, r, g, (0, 7, 7, 12))
for b, g in ((9, 0.6), (15.5, 0.35), (18, 0.4), (19, 0.4), (20, 0.45), (21, 0.5), (22.5, 0.5), (24, 0.6)): boom(b * BAR, g)
levels(cuts(CUES.values(), BARS), (-3, -3, -3, -2.8, -2.4, -1.2, -1.2, -1.8, -2, -2.2, -4.2, -4.6, -2.6, -2.2, -1.9, -1.9, -1.5, -0.9, 5.0, -4.5, -6, -5, -3))
LEVEL = dict(kick=1.35, bass=1.15, synth=1.15, fx=0.85)
WAVY = ((0, 0), (9, 0), (13, 0.12), (15.4, 0.25), (17, 0.15), (18, 0.12), (21, 0.2), (25.4, 0.45), (25.55, 0.8), (27, 0.8), (28.5, 0.25), (31.5, 0.05), (32, 0), (BARS, 0))


def card(L, S0, C):
    """Two beats on the chord that wants to go home."""
    pulse(L, 88, 0.07, 0.09, 0.25), pulse(L + 0.07, 93, 0.5, 0.09, 0.25, 0.2, 0, 0, 7), riser(L - 0.6, 0.6, 0.8), boom(L, 0.5)
    for k in range(8):
        t = S0 + k * Q
        if k % 4 == 0: kick(t, 0.75)
        shaker(t, (0.1, 0.055, 0.17, 0.075)[k % 4])
        if k in (0, 3, 5, 6, 7): log(t, 40 + (0, 0, 0, 7, 0, 7, 7, 12)[k], Q * 1.3, 0.5)
        if k in (2, 5): keys(t, LOVE[3][1], B * 0.6, 0.055)
        if k in (4, 6): reed(t, 71 + k - 4, Q * 2, 0.1, 1, 0.1)
    for k in bus: bus[k] *= LEVEL[k] * 0.72


finish([(sweep, ((0, 9000), (6, 6000), (7.2, 5000), (7.5, 13000), (13, 14000), (15.3, 9000), (15.7, 2600), (17.8, 2000), (18.1, 9000), (24, 11000), (25.5, 15000), (27, 12000), (27.7, 1900), (31.2, 2400), (32, 9000), (BARS, 9000)), ("synth",)),
        (seasick, WAVY, ("synth",)), (double, WAVY, ("synth",)),
        (dirt, ((0, 0), (18, 0), (21, 0.2), (24, 0.35), (25.4, 0.5), (25.55, 0.9), (27, 0.8), (27.6, 0.1), (31, 0), (BARS, 0)), ("synth", "bass"))], LEVEL, sys.argv[1])
