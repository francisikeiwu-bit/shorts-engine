"""Alcohol short at 112.5 BPM (retime/nye.json): an original amapiano instrumental, dark and jealous in mood. G minor. Everything here was written for the picture; no other song's tune, riff, words or sound is in it.

One tune for the whole night: clean at nine, loose at ten, slurred by half past eleven, cut off at midnight, sober and sour in the morning, then a step heavier with every year until the liver fails."""
import sys

import synth

if synth.BPM != 112.5: sys.exit("run with BPM=112.5")
from floor import *
from synth import boom, dirt, double, lubdub, riser, seasick, sub, sweep

CUES = dict(eve=0, sip=1.5, gut=3, blood=4, glow=5, chat=6.5, gaba=8, pfc=10, purk=11.5, stagger=13, hippo=14, mid=15.5, rebound=18.5, hang=20, again=21, healthy=22, m0=23, fat=23.5, m1=24.5, hep=25, liver=26, ammonia=27.5, swell=28.5, crisis=30, fall=31.5, back=33)
BARS = 34.5
DUR = BARS * BAR
synth.start(DUR, 311)
rnd = synth.rnd
GM, EB, CM, D7 = (43, (58, 62, 65, 69)), (39, (58, 62, 67, 70)), (36, (58, 62, 63, 67)), (38, (57, 60, 63, 66))
TUNE = [(2, 74, 2), (4, 74, 2), (7, 72, 1), (8, 70, 4), (14, 67, 2), (18, 70, 2), (20, 70, 2), (23, 72, 1), (24, 74, 5), (30, 77, 2), (32, 75, 3), (35, 74, 3), (38, 72, 4), (44, 70, 2), (46, 72, 2), (50, 69, 2), (52, 72, 2), (55, 75, 1), (56, 74, 3), (60, 66, 3)]
tr = Track([GM, EB, CM, D7], TUNE, [(0, 0), (15.5, 2.5), (28.5, 2.5), (33, 2.5)], 0.12)
LOGS = {0: (0, 3, 0), 3: (0, 2, 0), 6: (12, 3, -5), 10: (7, 1, 0), 11: (10, 3, 2), 16: (0, 3, 0), 19: (12, 2, 0), 22: (10, 2, -3), 24: (7, 2, 0), 27: (0, 2, 0), 29: (3, 1, 0), 30: (5, 2, 2)}
LAZY = {0: (0, 6, 0), 6: (12, 5, -12), 12: (7, 4, -7), 18: (0, 6, 0), 24: (10, 6, -10)}
band = lambda a, b, logs=LOGS, **k: piano(tr, a, b, logs, **k)
c = lambda n: CUES[n]


def sung(g=1.0, up=0, long=1.0, scoop=1.5, late=0.0):
    def v(t, m, d, s):
        reed(t + late, m + up, d * long + 0.06, 0.15 * g, scoop, 0.1)
        reed(t + late, m + up - 12, d * long + 0.06, 0.06 * g, scoop, -0.2, 0.6)
        pulse(t + late, m + up, d * long, 0.085 * g, 0.5, -0.15, 0.004, scoop, 2.4, 4200)
    return v


def glass(g=1.0, up=12, fall=6):
    def v(t, m, d, s):
        pulse(t, m + up, B * 0.5, 0.08 * g, 0.25, 0.3, 0, 0, fall), pulse(t + 3 * Q, m + up, B * 0.4, 0.03 * g, 0.125, -0.6, 0, 0, fall)
    return v


def wide(g=1.0, up=0, vib=0.006, scoop=0.6):
    def v(t, m, d, s):
        pulse(t, m + up, d, 0.13 * g, 0.5, -0.3, vib, scoop, 2), pulse(t, m + up + 0.1, d, 0.1 * g, 0.25, 0.3, vib, scoop, 2), strings(t, m + up, d, 0.03 * g, 3600)
    return v


# the evening
band(0, 3), tr.sing(0, 3, sung(1.05)), tr.sing(1.5, 3, glass(0.7))
band(3, 5, ky=0.7, rm=0.6, arp=0.8), tr.sing(3, 5, glass(1.3))
band(5, 6.5, arp=1.0, air=0.9), tr.sing(5, 6.5, sung(0.9)), tr.sing(5, 6.5, glass(0.9))
band(6.5, 8, arp=0.7, air=1.0, rm=1.2), tr.sing(6.5, 8, sung(1.1)), tr.sing(6.5, 8, lambda t, m, d, s: reed(t, m - 9 if (m - 9) % 12 in (0, 2, 3, 5, 7, 10) else m - 8, d, 0.08, 1.0, -0.5))
# the brake: everything gets slower to answer
band(8, 9, kicks=0.9, arp=0.5), tr.sing(8, 9, sung(0.9))
band(9, 10, LAZY, kicks=0.85, shk=0.8, rm=0.6), tr.sing(9, 10, sung(1.0, 0, 1.3, 3, 0.03))
band(10, 11.5, LAZY, kicks=0.8, shk=0.6, rm=0.4, ky=0.9, pd=1.6), tr.sing(10, 11.5, sung(1.0, 0, 1.4, 3, 0.05))
band(11.5, 14, LAZY, kicks=0.9, shk=0.8, rm=0.9, late=0.03, pd=1.3), tr.sing(11.5, 14, sung(1.1, 0, 1.5, 4, 0.08)), tr.sing(13, 14, glass(0.7, 0))
band(14, 15.5, kicks=0.8, shk=0.8, rm=0.5, ky=0.8, pd=1.2), tr.sing(14, 15.5, glass(1.5), lambda s: s < 236 or s % 3 == 0)  # notes stop being saved
# ten seconds to midnight, and the biggest minute of the party
for s in steps(15.5, 17):
    t, i = tr.t(s), s - 248
    root, ns = tr.chord(s)
    if i % 4 == 0: kick(t, 0.8 + i * 0.015), rim(t, 0.3)
    shaker(t, 0.08 + 0.004 * i)
    if i >= 12 and i % 2 == 0 or i >= 20: clap(t, 0.08 + 0.014 * (i - 8))
    pulse(t, ns[i % 4] + (0 if i < 12 else 12), Q * 0.9, 0.05 + 0.003 * i, 0.25, 0.5 * (-1) ** i, 0, 0, 7)
    if i % 8 == 0: keys(t, ns, 1.8 * B, 0.07), pad(t, 2 * B + 0.1, ns, 0.014 + 0.0004 * i, 1200 + 60 * i), log(t, 38, B * 1.6, 0.5, 2)
tr.sing(15.5, 17, sung(0.9)), riser(15.6 * BAR, 1.4 * BAR, 1.1), boom(17 * BAR, 0.8)
band(17, 18.5, kicks=1.25, lg=1.15, rm=1.4, arp=1.3, air=1.5), tr.sing(17, 18.5, wide(1.0)), tr.sing(17, 18.5, sung(1.0))
# the morning
band(18.5, 20, kicks=0.9, shk=1.3, rm=0.7, ky=0.5, lg=0.8, grit=0.15, arp=1.2), tr.sing(18.5, 20, lambda t, m, d, s: [pulse(t + i * Q / 2, m + 12 * (i % 2), Q * 0.4, 0.13, 0.125, 0.5 * (-1) ** i, 0, 0, 8) for i in range(max(2, int(d / Q * 2)))])
band(20, 21, LAZY, kicks=0.7, shk=0.5, rm=0.2, ky=1.1, lg=0.8, pd=1.8), tr.sing(20, 21, sung(0.9, 0, 1.3, 2.5, 0.03))
# the years: every cut a step more
YEARS = (21, 22, 23, 23.5, 24.5, 25, 26, 27.5, 28.5)
for i, (a, b) in enumerate(cuts(YEARS, 30)):
    x = i / 8
    if b > 28.5: break
    band(a, b, kicks=0.95 + 0.25 * x, shk=0.9 + 0.4 * x, rm=0.8 + 0.5 * x, grit=0.05 + 0.4 * x, arp=0.3 + 0.9 * x, air=0.3 + 0.9 * x, ky=0.9)
    tr.sing(a, b, sung(1.0 - 0.2 * x, 0, 1.1, 1.5 + 2 * x)), tr.sing(a, b, glass(0.5 + 0.5 * x) if i % 2 else wide(0.3 + 0.5 * x))
for s in steps(28.5, 30):  # the brain swells
    t, i = tr.t(s), s - 456
    root, ns = tr.chord(s)
    p = i / 24
    if i % 4 == 0 or p > 0.6 and i % 2 == 0: kick(t, 0.9 + 0.2 * p)
    if i % 4 == 0: lubdub(t, 0.5)
    shaker(t, 0.1 + 0.08 * p), pulse(t, ns[i % 4] + 12, Q * 0.9, 0.06 + 0.06 * p, 0.25, 0.5 * (-1) ** i, 0, 0, 6)
    if i % 8 == 4 or i >= 16: clap(t, 0.14 + 0.3 * p)
    if i % 3 == 0: log(t, 38 + (0, 3, 7, 10, 12, 10, 12, 15)[i // 3], Q * 2.6, 0.5 + 0.12 * p, 1), reese(t, 38, Q * 2.6, 0.2 + 0.3 * p, 500 + 900 * p)
    if i % 8 == 0: pad(t, 2 * B + 0.1, ns, 0.016 + 0.016 * p, 1200 + 2000 * p)
tr.sing(28.5, 30, wide(0.8, 0, 0.015)), tr.sing(28.5, 30, sung(0.7, 0, 1.2, 4)), riser(28.7 * BAR, 1.3 * BAR, 1.2)
# lost at home: the log drum answers itself out of step, two tunes that do not agree
boom(30 * BAR, 1.1)
CRISIS = {**LOGS, 2: (13, 1, -12), 8: (0, 2, 6), 13: (12, 2, -11), 18: (6, 1, 0), 21: (13, 1, 0), 26: (1, 1, 11)}
band(30, 31.5, CRISIS, kicks=1.3, lg=1.1, shk=1.5, rm=1.6, grit=0.85, arp=1.5, air=1.8), tr.sing(30, 31.5, wide(1.3, 0, 0.03, 3)), tr.sing(30, 31.5, lambda t, m, d, s: pulse(t + 1.5 * Q, m + 13, d, 0.09, 0.125, 0.7, 0.03, 4, 3)), tr.sing(30, 31.5, sung(1.0, 0, 1.4, 6, 0.09))
for s in steps(30, 31.5):
    if (s - 480) in (0, 3, 7, 10, 12, 15, 17, 18, 21, 23): lubdub(tr.t(s), 0.8), snare(tr.t(s), 0.25)
# she falls: the tune runs down the stairs, and what is left is a hum and a heart
for i, m in enumerate((79, 77, 74, 72, 70, 67, 65, 62)):
    t = (31.5 * 16 + i) * Q
    pulse(t, m, Q * 1.6, 0.17 - 0.008 * i, 0.5, 0.2 * (-1) ** i, 0, 1, 4), log(t, m - 24, Q * 1.5, 0.5 - 0.03 * i, -1), tom(t, m - 12, 0.25 - 0.02 * i)
for i, g in ((0, 1.0), (6, 0.9), (13, 0.7)): lubdub((32 * 16 + i) * Q, g)
for s in steps(32, 33): shaker(tr.t(s), 0.045)
sub(32 * BAR, 36, 3.6 * B, 0.3), keys(32 * BAR, CM[1], 3.8 * B, 0.1), pad(31.9 * BAR, 1.2 * BAR, CM[1], 0.014, 900)
tr.sing(32, 33, lambda t, m, d, s: reed(t, m - 12, d * 1.4, 0.16, 2.5, 0.1, 0.8))
band(33, 34.5), tr.sing(33, 34.5, sung(1.05))
# a run into every cut that turns a corner
for b, r, g in ((1.5, 39, 0.7), (5, 39, 0.9), (8, 43, 0.9), (11.5, 38, 0.6), (18.5, 39, 0.9), (21, 43, 0.9), (23.5, 36, 0.9), (25, 43, 1.0), (27.5, 36, 1.1), (33, 36, 0.8)): roll_in(b, r, g)
for b, g in ((5, 0.35), (8, 0.4), (21, 0.4), (23.5, 0.4), (25, 0.5), (26, 0.5), (27.5, 0.55)): boom(b * BAR, g)
levels(cuts(CUES.values(), BARS), (-3, -3, -3, -3, -2.2, -2, -2.5, -2.6, -2.4, -2.2, -2.8, -0.9, -2.2, -3.6, -3.2, -3, -2.6, -2.3, -2, -1.7, -1.3, -1, -1.0, 5.0, -4.5, -3))
WAVY = ((0, 0), (8, 0), (10, 0.18), (13, 0.5), (15.5, 0.3), (17, 0.3), (18.4, 0.6), (18.7, 0.1), (21, 0.05), (26, 0.2), (29.5, 0.45), (30, 0.9), (31.5, 0.9), (32.5, 0.3), (33, 0), (BARS, 0))


def card(L, S0, C):
    """Two beats on the chord that wants to go home."""
    pulse(L, 86, 0.07, 0.1, 0.25), pulse(L + 0.07, 93, 0.5, 0.1, 0.25, 0.2, 0, 0, 7), riser(L - 0.6, 0.6, 0.8), boom(L, 0.5)
    for k in range(8):
        t = S0 + k * Q
        if k % 4 == 0: kick(t, 0.75)
        shaker(t, (0.1, 0.055, 0.17, 0.075)[k % 4])
        if k in (0, 3, 5, 6, 7): log(t, 38 + (0, 0, 0, 12, 0, 7, 10, 12)[k], Q * 1.3, 0.5)
        if k in (2, 5): keys(t, D7[1], B * 0.6, 0.055)
        if k in (1, 3): rim(t, 0.16)
    for k in bus: bus[k] *= LEVEL[k] * 0.72


LEVEL = dict(kick=1.35, bass=1.15, synth=1.2, fx=0.9)
finish([(sweep, ((0, 9000), (3, 7000), (5, 12000), (8, 11000), (10, 3600), (11.5, 5200), (14, 4200), (15.5, 5000), (17, 14000), (17.6, 9000), (18.3, 900), (18.6, 9000), (20, 2600), (21, 7000), (28.5, 10000), (30, 15000), (31.5, 12000), (32, 2000), (32.9, 2200), (33.3, 9000), (BARS, 9000)), ("synth",)),
        (seasick, WAVY, ("synth",)), (double, [(x, min(1, 1.1 * y)) for x, y in WAVY], ("synth",)),
        (dirt, ((0, 0), (21, 0), (25, 0.2), (28.5, 0.4), (29.9, 0.5), (30.05, 0.9), (31.5, 0.8), (32, 0.1), (33, 0), (BARS, 0)), ("synth", "bass"))], LEVEL, sys.argv[1])
