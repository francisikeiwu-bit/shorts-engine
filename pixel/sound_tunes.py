"""Six famous free tunes as short club chiptunes, for Francis to hear before any of them scores a short (picture: tunes.mjs).

Each is ten bars of one piece (flow.py): a bar of groove, four bars of the tune as everybody knows it, and four in which one thing slowly happens to it, then a last hit. Nothing is switched; every part fades. Written out here from the tunes themselves, no recording, sample or later arrangement is used:
Can-can (Offenbach, 1858), Toccata and Fugue in D minor (Bach, before 1750), Blue Danube (J. Strauss II, 1866), Rondo alla Turca (Mozart, about 1783), Swan Lake (Tchaikovsky, 1876), Fuer Elise (Beethoven, 1810)."""
import sys

import numpy as np

import synth
from console import bell, chip, pulse, tri
from flow import play
from synth import B, balance, boom, clap, curve, dirt, double, ducking, fade, keys, kick, lubdub, master, put, ride, riser, round_bass, seasick, strings, sub, sweep, tt

LEN, BAR = 10, 4 * B
synth.start(6 * LEN * BAR, 1810)
MAJ, MIN, SEV, DIM = (0, 4, 7), (0, 3, 7), (0, 4, 7, 10), (0, 3, 6, 9)


def ch(root, kind=MAJ):
    return root, tuple(sorted(52 + (root + k - 52) % 12 for k in kind))


def run(ms, d=2, s=0):
    return [(s + i * d, m, d) for i, m in enumerate(ms) if m]


cut = lambda notes, lo, hi: [(s - lo, m, d) for s, m, d in notes if lo <= s < hi]
put_at = lambda notes, s0, rate=1, key=0: [(s0 + s / rate, m + key, d / rate) for s, m, d in notes]
by = lambda cs, step: lambda s: cs[min(len(cs) - 1, max(0, int(s // step)))]


def part(*pts, end=True):
    """A curve that is cut by the last hit at bar 9."""
    v = pts[-1][1]
    return list(pts) + ([(8.97, v), (9.0, 0)] if end else [])


def hit(a, root, ns, g=1.0):
    t = (a + 9) * BAR
    kick(t, 1.1), boom(t, 0.55 * g), round_bass(t, root, 1.5 * B, 0.45), tri(t, root, 1.5 * B, 0.2), chip(t, [n + 12 for n in ns], 1.2 * B, 0.07 * g), keys(t, ns, 3 * B, 0.1 * g)


GROOVE = dict(kick=part((0, 0.9), (4, 1), (8, 1.15)), back=part((0, 0.6), (1, 0.9), (5, 1), (8, 1.4)), sand=part((0, 1), (8, 1.4)), bass=part((0, 0.9), (1, 1), (8, 1.05)), hat=part((0, 0.7), (3.5, 0.8), (7.5, 1.4)))
FX = {k: [] for k in ("seasick", "double", "dirt", "sweep", "ride")}
RIDE = ((0, 0.8), (1, 0.82), (4, 0.78), (6, 0.8), (8, 0.98), (8.95, 1.02), (9.2, 0.85))


def fx(a, ride=RIDE, **k):
    for n, rest in dict(seasick=0, double=0, dirt=0, sweep=13000).items():
        FX[n] += [(a + b, v) for b, v in k.get(n, ((0, rest),))] + [(a + LEN - 0.02, rest)]
    FX["ride"] += [(a + b, v) for b, v in ride] + [(a + LEN - 0.02, ride[-1][1])]


# ---- Can-can: a rush. The heart comes in under it, and it ends twice as fast ----
def cancan(a):
    C, G = ch(36), ch(43)
    one = [(0, 72, 8)] + run((74, 77, 76, 74), 2, 8) + [(16, 79, 4), (20, 79, 4)] + run((79, 81, 76, 77), 2, 24) + [(32, 74, 4), (36, 74, 4)] + run((74, 77, 76, 74), 2, 40) + run((72, 84, 83, 81), 2, 48) + run((79, 77, 76, 74), 2, 56)
    two = cut(one, 0, 48) + run((72, 79, 74, 76), 2, 48) + [(56, 72, 4), (60, 72, 4)]
    notes = run((79, 79, 79, 79, 81, 83), 1, 10) + put_at(one, 16) + put_at(cut(two, 0, 32), 80) + put_at(two, 112, 2) + [(144, 84, 8)]
    A = [C, G, C, C, G, G, C, G]
    half = lambda s: ([G, G] + A + A[:4] + [(C, G), (C, C), (G, G), (C, C)])[min(17, max(0, int(s // 8)))] if s < 112 else [C, G, C, C, G, G, C, C][min(7, int((s - 112) // 4))]
    play(a, 9.5, notes, half, dict(GROOVE, bell=[(0, 1), (4, 1), (7, 0.5)], full=[(2, 0.15), (5, 0.55), (8, 1.3)], chop=part((0, 1), (5, 1), (8, 0.4)), half=part((4, 0), (7, 0.7), (8.5, 1.1)), heart=part((3.5, 0), (7, 0.8)),
         stab=part((4.5, 0), (8, 1)), grit=part((4.5, 0), (8.5, 0.8)), arp=part((4, 0), (7, 0.7), (8.5, 1)), rush=part((5.5, 0), (8.5, 0.8)), snare=part((5, 0), (8.5, 1)), strings=part((5, 0), (8.5, 0.9))))
    riser((a + 7) * BAR, 2 * BAR, 0.5), hit(a, *C)
    fx(a, tuple((b, v * (1.3 if b < 5 else 1.05)) for b, v in RIDE), double=((0, 0), (5, 0), (8.9, 0.3), (9.1, 0)), dirt=((0, 0), (5, 0), (8.9, 0.35), (9.05, 0)))


# ---- Toccata: a bad trip. Organ alone at first, then the floor rises to meet it ----
def toccata(a):
    Dm, Gm, A = ch(38, MIN), ch(43, MIN), ch(45)
    mord = lambda m: [(0, m, 0.5), (0.5, m - 2, 0.5), (1, m, 6)]
    first = mord(81) + run((79, 77, 76, 74), 1, 8) + [(12, 73, 2), (14, 74, 2)]
    second = mord(69) + run((64, 65, 61, 62), 2, 8)
    third = mord(69) + run((67, 65, 64, 62), 1, 8) + [(12, 61, 2), (14, 62, 2)]
    low = [(0, 61, 16), (2, 64, 14), (4, 67, 12), (6, 70, 10), (8, 73, 8), (10, 76, 6), (12, 79, 4), (14, 82, 2)]
    subject = run((81, 79, 81, 77, 81, 76, 81, 74, 81, 73, 81, 74, 81, 76, 81), 1, 1)
    answer = run((77, 86, 84, 86, 82, 86, 81, 86, 79, 86, 78, 86, 79, 86, 81, 86), 1)
    steps = sum((run((81 + q, 79 + q, 81 + q, 77 + q), 1, 4 * q) for q in range(8)), [])
    notes = put_at(first, 16) + put_at(second, 32) + put_at(third, 48) + put_at(low, 64) + put_at(subject, 80) + put_at(answer, 96) + put_at(steps, 112) + [(144, 86, 10), (144, 78, 10)]
    cs = [Dm] * 4 + [Dm] * 4 + [ch(37, DIM)] * 2 + [Dm, A, Gm, Gm]
    play(a, 9.7, notes, lambda s: cs[min(13, int(s // 8))] if s < 112 else ch(38 + min(7, int((s - 112) // 4)), DIM) if s < 144 else ch(38),
         dict(kick=part((0, 0.5), (3, 0.85), (5, 1.05), (8, 1.2)), back=part((1, 0), (4, 0.7), (8, 1.4)), sand=part((0, 0.3), (4, 0.9), (8, 1.4)), hat=part((2, 0), (5, 0.9), (8.5, 1.5)), bass=part((0, 0.6), (4, 1), (8.5, 0.9)),
              heart=part((0, 0.5), (4, 0.3), (8.5, 0.8)), reed=[(0, 1.3), (5, 1.1), (8, 0.8), (9, 1.3)], full=[(0, 0.45), (4, 0.6), (8, 1.25), (9, 1)], low=part((0, 0.7), (4, 0.5), (6, 0)), grit=part((2.5, 0), (5, 0.5), (8.5, 1.3)),
              half=part((5, 0), (8, 0.9)), stab=part((4.5, 0), (8.5, 1.1)), strings=part((3, 0), (5, 0.5), (8.5, 1.2)), sour=part((4, 0), (8.5, 1.0)), snare=part((4.5, 0), (8.5, 1.2)), arp=part((3, 0), (5.5, 0.4), (8.5, 0.5)), pad=part((0, 0.8), (4, 0.4), (6, 0))))
    riser((a + 6.5) * BAR, 2.5 * BAR, 0.6), hit(a, 38, (50, 54, 57))
    fx(a, seasick=((0, 0), (4, 0), (8.9, 0.4), (9.1, 0)), double=((0, 0), (4, 0), (8.9, 0.45), (9.1, 0)), dirt=((0, 0), (3.5, 0), (8.9, 0.7), (9.05, 0.05)))


# ---- Blue Danube: laughing gas. The floor tips a little further with every line (here a beat is cut in three: two bars of the waltz to one of ours) ----
def danube(a):
    D, A7, G = ch(38), ch(45, SEV), ch(43)
    P = [((62, 62, 66, 69), 69, 81, 78), ((62, 62, 66, 69), 69, 81, 79), ((61, 61, 64, 71), 71, 83, 79), ((62, 62, 66, 69), 74, 86, 81)]
    low, high = [], []
    for n, (up, top, x, y) in enumerate(P):
        s0 = 12 + 24 * n
        low += [(s0 - 2 + 2 * i, m + 12, 2) for i, m in enumerate(up)] + [(s0 + 6, top + 12, 4)]
        high += [(s0 + 10, x, 1.4), (s0 + 12, x, 2), (s0 + 16, y, 1.4), (s0 + 18, y, 2)]
        for s, m in ((10, x), (12, x), (16, y), (18, y)):  # the answers start to giggle
            if n > 1: high += [(s0 + s + 0.67, m + 12, 0.6), (s0 + s + 1.33, m, 0.6)]
    cs = [D, D] + [D] * 4 + [D, D, A7, A7] + [A7] * 4 + [D, D, G, A7] + [D]
    bands = dict(kick=part((0, 0.9), (8, 1.15)), sand=part((0, 1), (8, 1.4)), bass=part((0, 1), (8, 1.05)), chop=part((0, 1.1), (5, 1), (8, 0.7)), keys=part((0, 0.9), (8, 0.5)), back=part((0, 1), (1, 1)), hat=part((2, 0.3), (5, 0.8), (8, 1.4)),
                 stab=part((4, 0), (8.5, 0.9)), strings=part((2.5, 0), (5, 0.4), (8.5, 1.1)), arp=part((3.5, 0), (6, 0.5), (8.5, 1)), grit=part((5, 0), (8.5, 0.6)), half=part((5.5, 0), (8.5, 0.6)))
    play(a, 9, low + [(108, 86, 6)], by(cs, 6), dict(bands, full=[(0, 0.75), (4, 0.8), (8, 1.25)], hum=[(0, 0.5), (5, 0.5), (8, 0.2)], warm=[(3.5, 0), (7, 0.6)]), 3)
    play(a, 9, high, by(cs, 6), dict(bell=[(0, 1), (5, 1), (8, 0.8)], full=[(4, 0), (8, 0.8)]), 3)
    hit(a, 38, (50, 57, 62, 66), 0.9)
    x = tt(1.2)  # and the record is let go
    put("synth", (a + 9) * BAR + 0.5 * B, fade(np.sign(np.sin(2 * np.pi * np.cumsum(587 * (1 - x / 1.35) ** 1.6) / synth.SR)) * np.exp(-x * 1.5), 0.02, 0.1), 0.05)
    fx(a, tuple((b, v * (1.35 if b < 5 else 1.2)) for b, v in RIDE), seasick=((0, 0), (3.5, 0), (6, 0.25), (8.8, 0.5), (9.3, 0.3)), double=((0, 0), (4, 0), (8.8, 0.4), (9.5, 0.2)))


# ---- Rondo alla Turca: one can too many. It starts neat and ends with the shakes ----
def turca(a):
    Am, Em, B7 = ch(45, MIN), ch(40, MIN), ch(47)
    pick = run((71, 69, 68, 69), 1)
    T = [(0, 72, 2)] + run((74, 72, 71, 72), 1, 4) + [(8, 76, 2)] + run((77, 76, 75, 76), 1, 12) + run((83, 81, 80, 81) * 2, 1, 16) + [(24, 84, 4), (28, 81, 2), (30, 84, 2)] + run((83, 81, 79, 81) * 2 + (83, 81, 79, 78), 2, 32) + [(56, 76, 4)]
    climb = sum((run((71 + k, 69 + k, 68 + k, 69 + k), 1, 4 * q) for q, k in enumerate((0, 1, 3, 4, 6, 7, 9, 11))), [])
    notes = put_at(pick, 12) + put_at(T, 16) + put_at(pick, 76) + put_at(cut(T, 0, 32), 80) + put_at(climb, 112) + [(144, 81, 8)]
    cs = [Am, Am] + [Am, Am, Am, Am, Em, Em, B7, Em] + [Am] * 4
    play(a, 9.5, notes, lambda s: cs[min(13, int(s // 8))] if s < 112 else ch(45 + (0, 1, 3, 4, -6, -5, -3, -1, 0)[min(8, int((s - 112) // 4))], MIN),
         dict(GROOVE, bell=[(0, 1.1), (4, 1), (8, 0.6)], full=[(1, 0.3), (5, 0.6), (8.5, 1.25)], chop=part((0, 1), (5, 1), (8, 0.3)), snare=part((0, 0.55), (5, 0.8), (8.5, 1.5)), hat=part((0, 0.7), (4, 0.9), (8, 1.6)), arp=part((3.5, 0), (6, 0.5), (8.5, 0.9)),
              grit=part((4, 0), (8.5, 1.0)), stab=part((4.5, 0), (8.5, 1.1)), half=part((5, 0), (7.5, 0.9)), tremble=part((4, 0), (7, 0.5), (8.9, 0.8)), heart=part((5, 0), (8, 0.8)), strings=part((6, 0), (8.5, 0.9))))
    riser((a + 7) * BAR, 2 * BAR, 0.5), hit(a, 45, (57, 60, 64))
    fx(a, tuple((b, v * (1.15 if b < 5 else 1)) for b, v in RIDE), dirt=((0, 0), (4.5, 0), (8.9, 0.5), (9.05, 0)))


# ---- Swan Lake: the warm bath, and then under. It fills up, and the water closes ----
def swan(a):
    Bm, G, Em, Fs, D = ch(47, MIN), ch(43), ch(40, MIN), ch(42), ch(38)
    T = [(0, 78, 8)] + run((71, 73, 74, 76), 2, 8) + [(16, 78, 6), (22, 74, 2), (24, 78, 6), (30, 74, 2), (32, 78, 6), (38, 71, 2)] + run((74, 71, 67, 74), 2, 40) + [(48, 71, 10)] + run((76, 74, 73), 2, 58)
    play(a, 10, put_at(T, 16) + put_at(T, 80) + [(144, 71, 14)], by([Bm, Bm] + [Bm, Bm, Bm, D, G, G, Em, Fs] * 2 + [Bm], 8),
         dict(kick=[(0, 0.7), (1, 0.9), (5.5, 1.1), (7, 0.9), (8.5, 0.35), (9, 0.2), (9.5, 0)], back=[(0, 0.5), (5.5, 1.2), (7, 0.7), (8.3, 0)], sand=[(0, 0.8), (5.5, 1.2), (8.5, 0.1)], hat=[(0, 0.5), (5.5, 1.1), (7.5, 0)], bass=[(0, 0.9), (6, 1.05), (7.5, 0.5), (8.5, 0)],
              arp=[(0, 0.7), (5.5, 0.9), (7.5, 0.3), (8.5, 0)], keys=[(0, 0.9), (9, 0.9), (10, 0.5)], reed=[(0, 1.25), (4, 1.2), (7, 0.9), (8.5, 0.35)], full=[(3, 0), (5.2, 0.9), (6.5, 1), (8, 0)], warm=[(2.5, 0), (5.2, 0.9), (6.8, 0.8), (8.2, 0)], strings=[(2, 0), (5.3, 1.1), (6.7, 1), (8.5, 0)],
              stab=[(3.5, 0), (5.5, 0.7), (6.8, 0.5), (7.8, 0)], grit=[(4, 0), (5.7, 0.5), (7.2, 0)], numb=[(5.8, 0), (7.5, 1.0), (9, 1.2)], low=[(6, 0), (8, 0.9), (10, 0.8)], pad=[(5.5, 0), (8, 0.9), (10, 0.6)], heart=[(5.5, 0), (7.5, 0.6), (9, 0.5), (9.5, 0)]))
    fx(a, ((0, 0.8), (1, 0.84), (3.5, 0.8), (5.3, 0.98), (6.5, 0.96), (8.5, 0.85), (10, 0.75)), seasick=((0, 0), (5.5, 0), (8.5, 0.5), (9.5, 0.35)), double=((0, 0), (5.5, 0), (8.5, 0.5), (9.5, 0.4)), sweep=((0, 13000), (6, 13000), (8.5, 1900), (9.9, 1500)))


# ---- Fuer Elise: waiting for a message. It aches more and more, and then it lets go ----
def elise(a):
    Am, E, G, F = ch(45, MIN), ch(40), ch(43), ch(41)
    call = run((76, 75, 76, 75, 76, 71, 74, 72))
    T = call + [(16, 69, 5), (22, 60, 2), (24, 64, 2), (26, 69, 5), (32, 71, 5), (38, 64, 2), (40, 68, 2), (42, 71, 5), (48, 72, 6), (54, 64, 2)] + run((76, 75, 76, 75), 2, 56)
    up = call + [(16, 81, 5), (22, 72, 2), (24, 76, 2), (26, 81, 5)] + run((88, 87) * 8, 1, 32) + run((76, 71, 74, 72), 4, 48)
    play(a, 10, put_at(T, 16) + put_at(up, 80) + [(144, 69, 14)], by([Am, Am] + [Am, Am, Am, Am, E, E, Am, Am] + [Am, G, F, F, E, E, E, E] + [Am], 8),
         dict(kick=[(0, 0.8), (5, 1), (7.5, 1.15), (8.2, 0.3), (9, 0.3), (9.2, 0)], back=[(0, 0.6), (4, 0.8), (7.5, 1.3), (8.2, 0)], sand=[(0, 0.8), (7.5, 1.3), (8.5, 0.2)], hat=[(0, 0.6), (7.5, 1.3), (8.2, 0)], bass=[(0, 0.9), (7.5, 1.1), (8.3, 0)], keys=[(0, 0.9), (6, 0.6), (9, 1), (10, 0.8)],
              box=[(0, 1.1), (5, 1), (7.3, 0.5), (8, 1)], full=[(3, 0), (5, 0.5), (7.7, 1.2), (8.1, 0)], strings=[(2, 0), (5, 0.5), (7.6, 1.3), (8.3, 0.2), (9, 0)], stab=[(4, 0), (7.6, 1), (8.1, 0)], grit=[(4, 0), (7.6, 0.9), (8.1, 0)], arp=[(3, 0), (5.5, 0.5), (7.6, 1), (8.1, 0)],
              half=[(5.5, 0), (7.6, 0.9), (8, 0)], heart=[(5, 0), (7.5, 0.8), (9, 0.6), (9.6, 0.3)], sour=[(5.5, 0), (7.6, 0.6), (8.1, 0)], snare=[(5.5, 0), (7.8, 1.2), (8.1, 0)], low=[(7.5, 0), (8.2, 0.8), (10, 0.7)], pad=[(7.5, 0), (8.3, 0.7), (10, 0.5)]))
    fx(a, ((0, 0.9), (1, 0.98), (4, 0.92), (6, 0.9), (7.7, 1.03), (8.4, 0.85), (10, 0.8)), dirt=((0, 0), (5, 0), (7.8, 0.45), (8.2, 0)), sweep=((0, 13000), (7.8, 13000), (8.4, 6000), (9.9, 5000)))


for n, piece in enumerate((cancan, toccata, danube, turca, swan, elise)): piece(n * LEN)
sweep(curve(*FX["sweep"]), "synth", "bass"), seasick(curve(*FX["seasick"]), "synth"), double(curve(*FX["double"]), "synth"), dirt(curve(*FX["dirt"]), "synth", "bass")
ride(curve(*FX["ride"]), "kick", "synth", "bass", "fx"), balance(kick=0.8, bass=1.25, synth=1.45, fx=1.0)
master(sys.argv[1], ducking(range(6 * LEN * 4), lambda s: 0.0 if s % 40 >= 36 else 0.38))
