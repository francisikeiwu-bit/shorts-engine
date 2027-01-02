"""K*tamine short at 90 BPM (retime/ket.json): an original, sparse, off-kilter club instrumental. E dorian. One plucked wire, tuned hand drums running at double time, a sub that leaves holes.

The wire never stops, so what the drug does to it is the story: plugged, pulled apart, slowed to nothing in the hole, then drier, rustier and louder with every year."""
import sys

import synth

if synth.BPM != 90: sys.exit("run with BPM=90")
from floor import *
from synth import boom, dirt, double, lubdub, riser, seasick, sub, sweep

CUES = dict(eve=0, sniff=1.5, nose=2.5, blood=3.5, lock=4.5, apart=6.5, float=8, hole=9.5, again=11, exit=12, seal=13, m0=14, m1=14.5, m2=15, m3=15.5, cyst=16, pain=18, backup=19.5, fail=21.5, fall=22.5, back=24.5)
BARS = 26
DUR = BARS * BAR
synth.start(DUR, 606)
E5, G5, A5, D5 = (40, (64, 67, 71)), (43, (62, 67, 71)), (45, (61, 64, 69)), (38, (62, 66, 69))
TUNE = [(0, 64, 1), (1, 71, 2), (3, 74, 2), (6, 71, 1), (7, 69, 1), (8, 64, 2), (10, 67, 2), (13, 69, 1), (14, 71, 2), (16, 64, 1), (17, 71, 2), (19, 74, 2), (22, 76, 3), (26, 74, 1), (27, 71, 1), (29, 69, 1), (30, 67, 2),
        (32, 67, 1), (33, 74, 2), (35, 76, 2), (38, 74, 1), (39, 71, 1), (40, 67, 2), (42, 69, 2), (45, 71, 1), (46, 74, 2), (48, 69, 1), (49, 76, 2), (51, 78, 2), (54, 76, 1), (55, 73, 1), (56, 69, 2), (58, 74, 2), (61, 73, 1), (62, 71, 2)]
tr = Track([E5, E5, G5, A5], TUNE, [(0, 0), (19.5, 2), (24.5, 2.5)], 0.06)
SKIN = ((0, 52, 1.0), (1, 64, 0.35), (2, 59, 0.6), (3, 64, 0.9), (5, 59, 0.5), (6, 52, 0.9), (7, 64, 0.5), (9, 59, 0.7), (10, 64, 0.9), (11, 64, 0.4), (12, 52, 0.7), (13, 59, 0.5), (14, 67, 0.9), (15, 64, 0.5))


def room(a, b, k=1.0, h=1.0, sk=1.0, lo=1.0, cl=1.0, st=0.0, pd=0.0, grit=0.0, late=0.0, thin=1):
    """The band: three kicks, a clap with nothing behind it, hand drums at double time, and a sub that jumps."""
    for s in steps(a, b):
        q, t, p = s % 16, tr.t(s) + late * (0.5 - 0.5 * np.cos(s * 0.7)), tr.pos(s)
        root, ns = tr.chord(s)
        if k and p % 32 in (0, 6, 11, 16, 22, 25, 27): kick(t, k * (1.1 if p % 16 == 0 else 0.85))
        if cl and q in (4, 12): clap(t, 0.5 * cl), snap(t, 0.5 * cl), rim(t, 0.25 * cl)
        for i, m, g in SKIN:
            if sk and i == q and i % thin == 0: tom(t, m, 0.3 * g * sk, 0.55 * (-1) ** i)
        if h: shaker(t, (0.05, 0.09, 0.07, 0.11)[s % 4] * h)
        if h and q in (2, 7, 10, 15): puff(t, 0.14 * h, 0.4 * (-1) ** q)
        if lo:
            for i, n, m, sl in ((0, 3, 0, 0), (6, 3, 0, 0), (11, 3, 12, -12)):
                if i == q:
                    boom808(t, root + m, n * Q, 0.72 * lo, sl)
                    if grit: reese(t, root + m, n * Q * 0.9, 0.55 * grit, 400 + 1300 * grit)
        if st and q in (3, 10): brass(t, ns, Q * 1.1, 0.06 * st), chip(t, [n + 12 for n in ns], Q * 1.5, 0.04 * st)
        if pd and q == 0: pad(t, BAR + 0.15, ns, 0.012 * pd, 1300)


def pluck_(g=1.0, up=0, bend=0.0, long=1.3, echo=1.0):
    def v(t, m, d, s):
        wire(t, m + up, d * long + 0.12, 0.34 * g, 0.1, bend), wire(t, m + up + 12, d + 0.1, 0.1 * g, -0.25, bend)
        if echo: wire(t + 3 * Q, m + up, d + 0.1, 0.07 * g * echo, -0.7, bend)
    return v


def low_pipe(g=1.0, up=-12, long=1.2, scoop=2.0):
    def v(t, m, d, s): reed(t, m + up, d * long + 0.05, 0.15 * g, scoop, -0.15, 0.5)
    return v


def fat(g=1.0, up=0, vib=0.006, scoop=0.8):
    def v(t, m, d, s): pulse(t, m + up, d, 0.12 * g, 0.5, -0.35, vib, scoop, 2.5), pulse(t, m + up + 0.1, d, 0.1 * g, 0.25, 0.35, vib, scoop, 2.5)
    return v


room(0, 1.5), tr.sing(0, 1.5, pluck_(1.05))
room(1.5, 2.5, sk=0.8), tr.sing(1.5, 2.5, pluck_(1.1)), tr.sing(1.5, 2.5, low_pipe(0.6))
room(2.5, 3.5, k=0.9, sk=1.1, cl=0.7, pd=0.8), tr.sing(2.5, 3.5, pluck_(0.9)), tr.sing(2.5, 3.5, fat(0.35, 12))
room(3.5, 4.5, h=1.5, sk=1.3, st=0.6), tr.sing(3.5, 4.5, pluck_(1.1)), tr.sing(3.5, 4.5, fat(0.4, 12))
# the gate: the talk of the cells, then a plug: notes knock and get no answer
room(4.5, 5.5, st=1.0, sk=1.2, h=1.2), tr.sing(4.5, 5.5, pluck_(1.1)), tr.sing(4.5, 5.5, fat(0.5))
room(5.5, 6.5, k=0.9, sk=0.9, h=0.7, cl=0.8, pd=1.0, thin=3), tr.sing(5.5, 6.5, pluck_(1.2, 0, 1.5), lambda s: s % 16 < 9), tr.sing(5.5, 6.5, lambda t, m, d, s: rim(t, 0.4), lambda s: s % 16 >= 9)
# senses come apart: wire on the left, pipe on the right and late, drums in the middle
room(6.5, 8, k=0.8, sk=0.8, h=0.6, cl=0.6, pd=1.5, late=0.03, thin=3)
tr.sing(6.5, 8, lambda t, m, d, s: wire(t, m, d * 2, 0.3, -0.85, -1)), tr.sing(6.5, 8, lambda t, m, d, s: reed(t + 1.5 * Q, m - 12, d * 1.5, 0.15, 3, 0.85, 0.5))
room(8, 9.5, k=0.6, sk=0.5, h=0.35, cl=0.35, lo=0.8, pd=2.2, late=0.04, thin=6), tr.sing(8, 9.5, pluck_(0.9, 12, 1.0, 2.5, 2.0)), tr.sing(8, 9.5, low_pipe(0.9, -12, 1.8, 4))
# the hole: time goes. The wire at half speed, an octave down, over one long low note
for s in steps(9.5, 11):
    i, t = s - 152, tr.t(s)
    if i % 12 == 0: kick(t, 0.7), boom808(t, 40 if i < 12 else 38, 11 * Q, 0.6, -2)
    if i % 2 == 0: tom(t, 47, 0.1, 0.7 * np.sin(i)), shaker(t, 0.03)
    if i % 8 == 0: pad(t, 2 * B + 0.4, [n - 12 for n in E5[1]] + [66], 0.026, 700)
for i, (m, d) in enumerate(((64, 2), (71, 4), (74, 5), (71, 2), (69, 2), (64, 5), (67, 4))): wire((152 + sum((2, 4, 5, 2, 2, 5, 4)[:i])) * Q, m - 12, d * Q * 1.5, 0.42, 0.5 * (-1) ** i, 2), reed((152 + sum((2, 4, 5, 2, 2, 5, 4)[:i])) * Q + 0.06, m - 24 + 12, d * Q * 1.2, 0.08, 5, 0, 1)
riser(10.4 * BAR, 0.6 * BAR, 0.8)
room(11, 12, st=0.8, h=1.2, sk=1.2), tr.sing(11, 12, pluck_(1.2)), tr.sing(11, 12, fat(0.45))
room(12, 13, k=1.0, sk=1.2, st=0.4, pd=0.6), tr.sing(12, 13, pluck_(1.1)), tr.sing(12, 13, low_pipe(0.6))
room(13, 14, k=0.9, sk=0.9, pd=1.2, cl=0.8), tr.sing(13, 14, pluck_(1.0)), tr.sing(13, 14, lambda t, m, d, s: pulse(t, m + 24, Q * 1.5, 0.05, 0.125, 0.5 * (-1) ** s, 0, 0, 9))
for i in range(4):
    a, x = 14 + i / 2, i / 3
    room(a, a + 0.5, k=1.05 + 0.1 * x, h=1.1 + 0.3 * x, sk=1.1 + 0.3 * x, st=0.7 + 0.5 * x if i % 2 == 0 else 0, grit=0.1 + 0.25 * x), tr.sing(a, a + 0.5, pluck_(1.15, 0, 0.5 * i)), tr.sing(a, a + 0.5, fat(0.4 + 0.3 * x, 0 if i % 2 == 0 else -12, 0.01 * x, 1 + x))
# cystitis, pain, pressure
room(16, 18, k=1.1, h=1.3, sk=1.3, st=0.9, grit=0.4), tr.sing(16, 18, fat(0.95, 0, 0.012, 1.5)), tr.sing(16, 18, pluck_(1.0, 0, 1.5))
room(18, 19.5, k=1.0, h=0.9, sk=0.8, cl=1.1, lo=1.1, grit=0.5, late=0.02, pd=1.2), tr.sing(18, 19.5, fat(1.0, -12, 0.02, 3)), tr.sing(18, 19.5, pluck_(0.8, 0, -2, 2.0))
for s in steps(18, 19.5):
    if s % 8 == 0: lubdub(tr.t(s), 0.7)
room(19.5, 20.75, k=1.15, h=1.4, sk=1.4, st=1.1, grit=0.55), tr.sing(19.5, 20.75, fat(1.05, 0, 0.015, 2)), tr.sing(19.5, 20.75, pluck_(1.0, 12, 1))
for s in steps(20.75, 21.5):
    i, t, p = s - 332, tr.t(s), (s - 332) / 12
    if i % 2 == 0: kick(t, 0.9 + 0.25 * p), reese(t, 45 - 12 * (i % 4 == 0), Q * 1.8, 0.4 + 0.3 * p, 600 + 1300 * p)
    clap(t, 0.15 + 0.35 * p), tom(t, 52 + i, 0.2 + 0.2 * p, 0.5 * (-1) ** i), brass(t, [n + i // 4 for n in A5[1]], Q, 0.04 + 0.05 * p, 1500 + 3000 * p), lubdub(t, 0.6) if i % 4 == 0 else None
tr.sing(20.75, 21.5, fat(1.1, 0, 0.02, 2)), riser(20.5 * BAR, BAR, 1.3)
# the filters die: the riff at twice its speed, both hands on the drums, the sub torn
boom(21.5 * BAR, 1.2)
HITS = {0, 3, 4, 7, 9, 10, 12, 15}
fast = {p // 2: (m, d) for p, m, d in TUNE if p % 2 == 0 and p < 32}
for s in steps(21.5, 22.5):
    i, t = s - 344, tr.t(s)
    if i in HITS: kick(t, 1.2), lubdub(t, 0.5), reese(t, 40 + (0, 1, 0, 6)[i % 4], Q * 1.5, 0.85, 1900)
    if i % 4 == 2 or i == 11: snare(t, 0.8), clap(t, 0.45)
    for j in (0, 1):
        tom(t + j * Q / 2, 52 + (0, 12, 7, 15)[(2 * i + j) % 4], 0.4, 0.6 * (-1) ** j), shaker(t + j * Q / 2, 0.16)
        m = (64, 71, 74, 71, 69, 64, 67, 71)[(2 * i + j) % 8] + (12 if i >= 8 else 0)
        pulse(t + j * Q / 2, m, Q * 0.48, 0.24, 0.5, 0.3 * (-1) ** j, 0, 0.5, 3), wire(t + j * Q / 2, m + 12, Q * 0.6, 0.22, -0.3), pulse(t + j * Q / 2 + Q * 0.75, m + 1, Q * 0.4, 0.08, 0.125, 0.7, 0, 0, 5)
    brass(t, [n + (i % 3 == 2) for n in E5[1]], Q * 0.9, 0.075, 4500) if i in HITS else None
    strings(t, (88, 89, 86, 91)[i % 4], Q * 0.7, 0.06, 6000)
for i, m in enumerate((88, 83, 79, 76, 74, 71, 67, 64)):  # she falls
    t = (22.5 * 16 + i) * Q
    wire(t, m, Q * 3, 0.5 - 0.03 * i, 0.3 * (-1) ** i, 1), pulse(t, m, Q * 1.4, 0.13, 0.5, 0, 0, 1, 4), tom(t, m - 24, 0.36 - 0.02 * i), reese(t, 40, Q * 0.9, 0.45 - 0.05 * i, 800)
for i, g in ((0, 1.0), (7, 0.9), (16, 0.75)): lubdub((23 * 16 + i) * Q, g)
for b, (r, ns) in ((23, G5), (23.75, A5)): keys(b * BAR, ns, 2.9 * B, 0.1), pad(b * BAR, 0.8 * BAR, ns, 0.018, 850), sub(b * BAR, r, 2.9 * B, 0.3)
for i, (m, d) in enumerate(((64, 2), (71, 4), (74, 4), (71, 2), (69, 2), (64, 8))): wire((23 * 16 + 1 + sum((2, 4, 4, 2, 2, 8)[:i])) * Q, m - 12, d * Q * 1.6, 0.45, 0.2, 1), reed((23 * 16 + 1 + sum((2, 4, 4, 2, 2, 8)[:i])) * Q, m - 12, d * Q, 0.07, 2, -0.2, 0.9)
for s in steps(23, 24.5): shaker(tr.t(s), 0.03 + 0.0015 * (s - 368))
room(24.5, 26), tr.sing(24.5, 26, pluck_(1.05))


def sniff(t0, g=0.28):
    x = tt(0.55); k = x / 0.55
    put("fx", t0, fade(flt(synth.rnd.standard_normal(len(x)), "band", [1400, 5200]) * k ** 1.5 * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


def hands(b, g=1.0):
    """A flurry on the hand drums into a line."""
    for i in range(6): tom(b * BAR - (6 - i) * Q / 2, (52, 59, 64, 59, 64, 67)[i], (0.16 + 0.04 * i) * g, 0.5 * (-1) ** i)


sniff(1.5 * BAR + 0.7), sniff(11 * BAR + 0.5, 0.24)
for i in (14, 15): sniff(i * BAR + 0.3, 0.2)
for b, g in ((1.5, 0.8), (4.5, 1.0), (6.5, 0.7), (11, 1.1), (12, 0.9), (14, 1.0), (15, 1.1), (16, 1.3), (18, 1.0), (19.5, 1.2), (24.5, 0.9)): hands(b, g)
for b, g in ((4.5, 0.4), (8, 0.3), (9.5, 0.6), (11, 0.45), (14, 0.35), (15, 0.4), (16, 0.6), (18, 0.45), (19.5, 0.5)): boom(b * BAR, g)
levels(cuts(CUES.values(), BARS), (-3, -3, -3, -2.6, -2.2, -3, -4, -4.6, -2.4, -2.6, -2.8, -2.4, -2.2, -2, -1.8, -1.4, -1.5, -0.8, 5.2, -4.3, -3))
LEVEL = dict(kick=1.5, bass=1.4, synth=1.05, fx=0.8)
WAVY = ((0, 0), (5.5, 0), (8, 0.5), (9.5, 0.9), (10.8, 1.0), (11.05, 0.1), (14, 0.15), (16, 0.25), (19.5, 0.4), (21.4, 0.5), (21.55, 0.7), (22.5, 0.7), (23.5, 0.3), (24.5, 0), (BARS, 0))


def card(L, S0, C):
    """A flurry, a clap, the sub drops out, and in."""
    riser(L - 0.6, 0.6, 0.8), boom(L, 0.6), wire(L, 76, 0.9, 0.3, 0.2, 1)
    for k in range(8):
        t = S0 + k * Q
        if k in (0, 6): kick(t, 1.0), boom808(t, 45, Q * 2, 0.6)
        if k == 4: clap(t, 0.5), snap(t, 0.5), rim(t, 0.25)
        shaker(t, (0.05, 0.09, 0.07, 0.11)[k % 4]), tom(t, (52, 64, 59, 64, 52, 59, 64, 67)[k], 0.2 + 0.012 * k, 0.5 * (-1) ** k)
        if k in (1, 3, 6): wire(t, (69, 73, 71)[k // 3], Q * 2.2, 0.3, 0.1)
    for k in bus: bus[k] *= LEVEL[k] * 0.72


finish([(sweep, ((0, 11000), (4.5, 13000), (5.5, 6000), (8, 3200), (9.4, 2200), (9.7, 1000), (10.5, 1200), (11.05, 12000), (16, 12000), (18, 6000), (19.5, 11000), (21.5, 15000), (22.5, 13000), (23, 2200), (24.2, 2400), (24.6, 11000), (BARS, 11000)), ("synth",)),
        (seasick, WAVY, ("synth",)), (double, WAVY, ("synth",)),
        (dirt, ((0, 0), (14, 0), (16, 0.25), (19.5, 0.4), (21.4, 0.5), (21.55, 0.9), (22.5, 0.8), (23, 0.1), (24.5, 0), (BARS, 0)), ("synth", "bass"))], LEVEL, sys.argv[1], depth=0.15)
