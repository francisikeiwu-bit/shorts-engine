"""C*caine and alcohol short at 92.3 BPM (retime/mix.json): an original, hard New York style instrumental in E minor. Dry drums, a grinding two-bar loop, brass stabs and a low bass that only speaks when it has to.

Alcohol is the low horn-like pipe, c*caine the thin fast square. In the liver they become one riff, and that riff runs the night until the beat itself trips."""
import sys

import synth

if abs(synth.BPM - 3600 / 39) > 0.01: sys.exit("run with BPM=92.3076923")
from floor import *
from synth import boom, dirt, double, lubdub, riser, seasick, sub, sweep

CUES = dict(eve=0, blood=1.5, bump=2.5, nose=4, meet=5, join=6.5, jam=9, party=11.5, m0=13, m1=13.5, m2=14, m3=14.5, last=15, race=16.5, gates=18, clutch=21, vf=22, fall=24, back=26)
BARS = 27.5
DUR = BARS * BAR
synth.start(DUR, 212)
EM, CJ, AM, BD = (28, (59, 64, 67)), (24, (60, 64, 67)), (33, (60, 64, 69)), (35, (59, 63, 69))
TUNE = [(0, 64, 2), (3, 67, 2), (6, 71, 3), (10, 69, 1), (11, 67, 1), (12, 64, 3), (16, 64, 2), (19, 67, 2), (22, 72, 3), (26, 71, 1), (27, 67, 1), (28, 64, 3),
        (32, 69, 2), (35, 72, 2), (38, 76, 3), (42, 74, 1), (43, 72, 1), (44, 69, 3), (48, 71, 2), (51, 75, 2), (54, 78, 3), (58, 76, 1), (59, 75, 1), (60, 71, 3)]
tr = Track([EM, CJ, AM, BD], TUNE, [(0, 0), (6.5, 1.5), (9, 0), (13, 0), (16.5, 2.5), (22, 0), (26, 2.5)], 0.1)
KICKS = {0: 1, 5: 0.75, 10: 1, 13: 0.6, 16: 1, 18: 0.7, 23: 0.8, 26: 1}


def block(a, b, d=1.0, h=1.0, lo=1.0, st=1.0, bell=0.0, grit=0.0, late=0.0):
    """The band: kick and snare far out in front, a rattling hat, brass on the gaps, one long low note a bar."""
    for s in steps(a, b):
        k, t, p = s % 16, tr.t(s) + late * (0.5 - 0.5 * np.cos(s * 0.8)), tr.pos(s)
        root, ns = tr.chord(s)
        if d:
            if p % 32 in KICKS: kick(t, 1.05 * d * KICKS[p % 32])
            if k in (4, 12): snare(t, 0.62 * d), clap(t, 0.22 * d), snap(t, 0.3 * d)
            if p % 32 in (15, 31): snare(t, 0.16 * d)
        hat(t, (0.15, 0.05, 0.12, 0.07)[s % 4] * h, 0.05)
        if h and p % 32 == 30: [hat(t + i * Q / 2, 0.1 * h) for i in (1, 2, 3)]
        low = root + (12 if root < 31 else 0)
        if lo:
            for q, n, m, sl in ((0, 4, 0, 0), (5, 3, 0, 0), (10, 3, 0, 0), (13, 2, 7, -7)):
                if k == q:
                    boom808(t, low, n * Q * 1.05, 0.6 * lo, 0) if not m else boom808(t, low + m, n * Q, 0.45 * lo, sl)
                    if grit: reese(t, low, n * Q * 0.95, 0.5 * grit, 400 + 1200 * grit)
        if st and k in (2, 8, 9, 14): brass(t, ns, Q * (1.2 if k != 14 else 1.9), 0.062 * st * (0.6 if k == 9 else 1))
        if bell: pulse(t, (ns[0] + 24, ns[2] + 12, ns[1] + 24, ns[2] + 24)[s % 4], Q * 0.9, 0.04 * bell, 0.125, 0.6 * (-1) ** s, 0, 0, 9)


def booze(g=1.0, up=0, long=1.0, scoop=2.0, late=0.0):
    def v(t, m, d, s): reed(t + late, m + up, d * long + 0.05, 0.16 * g, scoop, 0.1), pulse(t + late, m + up - 12, d * long, 0.07 * g, 0.5, -0.1, 0, scoop, 2, 2600)
    return v


def snow(g=1.0, up=12):
    def v(t, m, d, s):
        n = int(d / Q + 0.5)
        for i in range(n): pulse(t + i * Q, m + up + (0, 12, 7)[i % 3], Q * 0.7, (0.13 if i == 0 else 0.06) * g, 0.125, 0.45 * (-1) ** i, 0, 0, 7)
    return v


def riff(g=1.0, up=0, vib=0.004, scoop=0.6):
    """Both drugs in one: the hook at full size."""
    def v(t, m, d, s):
        pulse(t, m + up, d, 0.15 * g, 0.5, -0.35, vib, scoop, 2.2), pulse(t, m + up + 0.1, d, 0.12 * g, 0.25, 0.35, vib, scoop, 2.2), brass(t, (m + up - 12,), d, 0.07 * g, 2200)
    return v


def coin(t0, g=0.13, m=83): pulse(t0, m, 0.07, g, 0.25, -0.2, 0, 0, 2), pulse(t0 + 0.07, m + 5, 0.5, g, 0.25, 0.2, 0, 0, 7)


def sniff(t0, g=0.28):
    x = tt(0.55); k = x / 0.55
    put("fx", t0, fade(flt(synth.rnd.standard_normal(len(x)), "band", [1400, 5200]) * k ** 1.5 * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


def rattle(b, g=1.0, n=6):
    """Snare roll into a line."""
    for i in range(n): snare(b * BAR - (n - i) * Q / 2, (0.14 + 0.05 * i) * g)


block(0, 2.5), tr.sing(0, 2.5, booze(1.15))
block(2.5, 5, h=1.4, bell=0.7), tr.sing(2.5, 5, snow(1.5)), tr.sing(2.5, 5, booze(0.45))
block(5, 6.5, bell=0.5), tr.sing(5, 6.5, booze(1.0)), tr.sing(5, 6.5, snow(0.8))
# the enzyme: the beat becomes a machine, and every time it shuts the riff gains a voice
block(6.5, 7.5, d=0.8, h=0.7, st=0.4, lo=0.8), tr.sing(6.5, 7.5, snow(1.3), lambda s: s % 4 < 3)
block(7.5, 8.5, d=0.9, st=0.7, bell=0.8), tr.sing(7.5, 8.5, booze(1.0)), tr.sing(7.5, 8.5, snow(1.1))
for s in steps(8.5, 9):
    i, t, ns = s - 136, tr.t(s), tr.chord(s)[1]
    kick(t, 0.9) if i % 2 == 0 else None
    snare(t, 0.2 + 0.05 * i), brass(t, ns, Q * 0.8, 0.04 + 0.006 * i, 1500 + 400 * i), boom808(t, 35, Q * 0.9, 0.4 + 0.03 * i) if i % 2 == 0 else None
tr.sing(8.5, 9, riff(0.8))
riser(8 * BAR, BAR, 1.0), boom(9 * BAR, 0.8)
for n in range(3):
    t0 = (6.875 + 0.75 * n) * BAR
    boom(t0, 0.35)
    for i, m in enumerate((76, 64) if n == 0 else (64, 71, 76, 83)): pulse(t0 + 0.05 * i, m, 0.25, 0.1, 0.25, 0.3 * (-1) ** i, 0, 0, 7)
# the rush: the whole hook
block(9, 11.5, d=1.15, h=1.3, lo=1.1, st=1.3, bell=1.1, grit=0.15), tr.sing(9, 11.5, riff(1.1)), tr.sing(9, 11.5, snow(0.7))
for s in steps(9, 11.5):
    if s % 8 == 0: [strings(tr.t(s), m + 12, 1.95 * B, 0.03 + 0.0004 * (s - 144), 3400) for m in tr.chord(s)[1][1:]]
block(11.5, 13, d=1.1, st=1.2, bell=0.5, grit=0.25, late=0.03), tr.sing(11.5, 13, booze(1.1, 0, 1.15, 3, 0.03)), tr.sing(11.5, 13, riff(0.6))
for i in range(4):
    a = 13 + i / 2
    block(a, a + 0.5, d=1.05 + 0.05 * i, h=1 + 0.15 * i, st=0.9 + 0.15 * i, bell=0.3 * i, grit=0.25 + 0.05 * i), tr.sing(a, a + 0.5, (booze(1.2), riff(0.8), snow(1.7), riff(1.05))[i])
    if i: boom(a * BAR, 0.3)
# the c*caine fades; the third drug keeps the riff, an octave down
block(15, 16.5, d=1.05, h=0.6, st=0.5, lo=1.2, grit=0.45), tr.sing(15, 16.5, riff(1.1, -12, 0.01, 1.5)), tr.sing(15, 16.5, booze(0.6, 0, 1.2, 3, 0.03))
block(16.5, 18, d=1.1, h=1.5, st=0.8, bell=1.0, grit=0.45), tr.sing(16.5, 18, lambda t, m, d, s: [pulse(t + i * Q, m, Q * 0.6, 0.2 - 0.05 * (i % 2), 0.25, 0.25 * (-1) ** i, 0, 0, 5) for i in range(int(d / Q + 0.5))]), tr.sing(16.5, 18, riff(0.5))
for s in steps(16.5, 18):
    if s % (4 if s < 276 else 2) == 0: lubdub(tr.t(s), 0.7), kick(tr.t(s), 0.5)
# the gates: open, then four of them shut and the bar grows holes
block(18, 19.3, d=1.1, h=1.4, st=1.0, bell=1.5, grit=0.5), tr.sing(18, 19.3, riff(1.1))
for s in steps(19.3125, 21):
    i, t, p = s - 309, tr.t(s), (s - 309) / 27
    root, ns = tr.chord(s)
    k = s % 16
    if k in (0, 3, 8, 11): kick(t, 1.1), lubdub(t, 0.6)
    if k in (4, 12): snare(t, 0.7), clap(t, 0.3)
    hat(t, 0.1)
    if k in (0, 6, 8, 14): reese(t, root + (12 if root < 31 else 0), Q * (5 if k in (0, 8) else 2), 0.6, 800 + 600 * p), boom808(t, root + (12 if root < 31 else 0), Q * 2.5, 0.4, -1)
    if k in (2, 10): brass(t, ns, Q * 3, 0.07)
tr.sing(19.3125, 21, lambda t, m, d, s: riff(1.15, 0, 0.02, 2.5)(t, m, Q * 3.5, s), lambda s: s % 16 in (0, 6, 12))
for i in range(4): boom((19.25 + 0.3 * i) * BAR, 0.3), pulse((19.25 + 0.3 * i) * BAR, 64 - 3 * i, 0.5, 0.11, 0.5, 0.4 * (-1) ** i, 0, -3, 5)
for s in steps(21, 22):  # his chest flutters: everything climbs
    i, t, p = s - 336, tr.t(s), (s - 336) / 16
    if i % 4 == 0 or p >= 0.5 and i % 2 == 0: kick(t, 0.85 + 0.3 * p), lubdub(t, 0.5)
    if i % 8 == 4 or p >= 0.5: snare(t, 0.2 + 0.35 * p)
    hat(t, 0.1 + 0.08 * p), pulse(t, BD[1][i % 3] + 12 * (1 + (p > 0.5)), Q * 0.9, 0.06 + 0.08 * p, 0.25, 0.5 * (-1) ** i, 0, 0, 6)
    if i % 2 == 0: reese(t, 35 + (p > 0.5), Q * 1.8, 0.35 + 0.35 * p, 500 + 1500 * p), brass(t, [n + (p > 0.5) for n in BD[1]], Q * 1.5, 0.04 + 0.04 * p, 1500 + 2500 * p)
tr.sing(21, 22, riff(0.7, 0, 0.02, 2)), riser(21.05 * BAR, 0.95 * BAR, 1.3)
# the arrhythmia: the loop is cut in the wrong places
boom(22 * BAR, 1.2)
HITS = {0, 2, 5, 7, 8, 11, 13, 14, 16, 17, 20, 23, 25, 26, 28, 29, 30, 31}
for s in steps(22, 24):
    i, t = s - 352, tr.t(s)
    root, ns = tr.chord(s)
    low = root + (12 if root < 31 else 0)
    if i in HITS: kick(t, 1.2), lubdub(t, 0.5), reese(t, low + (0, 0, 1, 0, 6)[i % 5], Q * 1.6, 0.8, 1700), boom808(t, low, Q * 1.4, 0.4)
    if i % 8 == 4 or i in (10, 19, 27): snare(t, 0.85), clap(t, 0.4)
    hat(t, 0.2)
    if i in HITS and i % 3 != 1: brass(t, [n + (i % 5 == 4) for n in ns], Q * 1.3, 0.1, 4200)
    strings(t, (83, 84, 88, 82, 86)[i % 5], Q * 0.7, 0.06, 6000)
tr.sing(22, 24, riff(1.5, 12, 0.02, 2)), tr.sing(22, 24, lambda t, m, d, s: pulse(t + 1.5 * Q, m + 1, d, 0.13, 0.125, 0.7, 0.03, 4, 3)), tr.sing(22, 24, snow(1.1))
for i, m in enumerate((88, 83, 79, 76, 71, 67, 64, 59)):  # he falls
    t = (24 * 16 + i) * Q
    pulse(t, m, Q * 1.6, 0.18 - 0.008 * i, 0.5, 0.2 * (-1) ** i, 0, 1, 4), tom(t, m - 24, 0.34 - 0.02 * i), reese(t, 28 + 12, Q * 0.9, 0.5 - 0.05 * i, 800)
for i, g in ((0, 1.0), (6, 0.95), (14, 0.85)): lubdub((24.5 * 16 + i) * Q, g)
for b, c in ((24.5, AM), (25.25, CJ)): keys(b * BAR, c[1], 2.9 * B, 0.1), pad(b * BAR, 0.8 * BAR, c[1], 0.016, 900), sub(b * BAR, c[0] + (12 if c[0] < 31 else 0), 2.9 * B, 0.3)
for i, (m, d) in enumerate(((64, 3), (67, 3), (71, 5), (69, 2), (67, 2), (64, 7))): reed((24.6 * 16 + sum((3, 3, 5, 2, 2, 7)[:i])) * Q, m - 12, d * Q, 0.17, 2.5, 0.1, 0.8)
for s in steps(24.5, 26): hat(tr.t(s), 0.03 + 0.001 * (s - 392))
block(26, 27.5), tr.sing(26, 27.5, booze(1.15))
coin(0.3), sniff(2.5 * BAR + 0.75), coin(13 * BAR + 0.25), sniff(14 * BAR + 0.3, 0.24), coin(26 * BAR + 0.3)
for b, g in ((2.5, 0.7), (5, 0.6), (6.5, 0.5), (11.5, 0.9), (13, 1.0), (15, 0.9), (16.5, 0.9), (18, 1.1), (26, 0.8)): rattle(b, g)
for b, g in ((5, 0.35), (6.5, 0.3), (11.5, 0.45), (13, 0.4), (15, 0.5), (18, 0.55)): boom(b * BAR, g)
levels(cuts(CUES.values(), BARS), (-3, -3, -2.8, -3, -2.6, -3, -0.8, -1.6, -2.2, -2, -1.9, -1.7, -1.9, -1.6, -1.2, -0.8, 5.2, -4.5, -3))
LEVEL = dict(kick=1.1, bass=1.1, synth=1.45, fx=0.9)
WAVY = ((0, 0), (9, 0), (11.5, 0.15), (13, 0.25), (15, 0.35), (16.5, 0.2), (19, 0.3), (21.9, 0.5), (22.05, 0.7), (24, 0.7), (25, 0.3), (26, 0), (BARS, 0))


def card(L, S0, C):
    """A coin, then two beats of drums that fall into the riff."""
    coin(L, 0.16), riser(L - 0.6, 0.6, 0.8), boom(L, 0.6)
    for k in range(8):
        t = S0 + k * Q
        if k in (0, 5): kick(t, 1.0)
        if k == 4 or k >= 6: snare(t, 0.6 if k == 4 else 0.3)
        hat(t, (0.15, 0.05, 0.12, 0.07)[k % 4])
        if k in (0, 5): boom808(t, 35, Q * 2.8, 0.55)
        if k in (2, 6): brass(t, BD[1], Q * 1.2, 0.062)
    for k in bus: bus[k] *= LEVEL[k] * 0.72


finish([(sweep, ((0, 10000), (6.5, 7000), (8.8, 11000), (9, 15000), (14.8, 12000), (15.2, 4200), (16.5, 8000), (21, 11000), (22, 15000), (24, 13000), (24.6, 1900), (25.7, 2000), (26.1, 10000), (BARS, 10000)), ("synth",)),
        (seasick, WAVY, ("synth",)), (double, WAVY, ("synth",)),
        (dirt, ((0, 0), (9, 0), (13, 0.15), (16.5, 0.3), (19, 0.4), (21.9, 0.55), (22.05, 0.9), (24, 0.85), (24.6, 0.1), (26, 0), (BARS, 0)), ("synth", "bass"))], LEVEL, sys.argv[1], depth=0.18)
