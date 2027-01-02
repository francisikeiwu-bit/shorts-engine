"""Soundtrack of the pink c*ke short (picture: pink.mjs): one piece that changes when her body does, and only then.

The tune is the Dance of the Sugar Plum Fairy (Tchaikovsky, The Nutcracker, 1892; he died in 1893, so it is free to use), written out here as a pixel club track at 128 BPM: no recording, sample or later arrangement is used.

The plan. Every change, the event in her body that causes it, and how long it is heard coming (bars):
  0 to 7     PLAYFUL. Booth, lines, nose and blood are one groove: nothing has happened in her yet. The tune runs through once.
  7 to 9     WOOZY: k*tamine shuts the gates. The tune begins to lean from bar 5.5 and is furthest gone at 8.5. Same groove, same tune.
  10 to 15   THE HIGH: serotonin pours out, then caffeine, then she dances. Comes in from bar 8.5 (warm voice), 10 (chords), 11 (hats, arpeggio); whole at 12.5.
  14.5       HER HEART RUNS: the kick between the beats fades in from 13 and is full at 15, and stays.
  15.5       IT FADES: the warm layers sink over two bars, 15 to 17; she takes more.
  18.5 to 25 TOO MUCH SEROTONIN: a second, sour chord fades in from 17; the tune starts to shake from 19.5; fast falling notes from 21; everything leans toward bar 25.
  25 to 27   SEROTONIN SYNDROME: the tune at double speed, which the falling notes have been hinting at for four bars.
  27         SHE COLLAPSES: the one sudden event. The tune falls, and over two bars the sound goes under water and the heart slows.
  29 to 33   COOLED: the sourness has gone, the tune is a hum, then a music box; the groove returns on tiptoe over four bars.
  33 to 35   The booth again, with the last line of the tune; the title card leads round to the first.
Notes on top, on the beat and on the frame: three for the three drugs in her blood, nine falling for the nine receptors that shut, four rising for the four pumps that turn round."""
import sys

import numpy as np

import synth
from console import bell, pulse, tri
from flow import play
from synth import B, SR, balance, boom, bus, clap, curve, dirt, double, ducking, fade, flt, kick, lubdub, master, put, ride, riser, round_bass, seasick, shaker, snap, sweep, tt, tumble, strings, reese, vox

BARS, BAR = 35, 4 * B
DUR = BARS * BAR
synth.start(DUR, 1892)
rnd = synth.rnd
at = lambda b: b * BAR

# the tune, eight bars: (eighth in the bar, note, length)
T = [[(2, 79, 1), (3, 76, 1), (4, 79, 2), (6, 78, 2)], [(0, 75, 2), (2, 76, 2), (4, 74, 1), (5, 74, 1), (6, 74, 2)], [(0, 73, 1), (1, 73, 1), (2, 73, 2), (4, 72, 1), (5, 72, 1), (6, 72, 2)], [(0, 71, 1), (1, 76, 1), (2, 72, 1), (3, 76, 1), (4, 71, 4)],
     [(2, 67, 1), (3, 64, 1), (4, 67, 2), (6, 66, 2)], [(0, 72, 2), (2, 71, 2), (4, 79, 1), (5, 79, 1), (6, 79, 2)], [(0, 78, 1), (1, 78, 1), (2, 78, 2), (4, 76, 1), (5, 76, 1), (6, 76, 2)], [(0, 75, 1), (1, 78, 1), (2, 76, 1), (3, 78, 1), (4, 76, 4)]]
TUNE = [(b * 16 + e * 2, m, d * 2) for b, r in enumerate(T) for e, m, d in r]
CH = [(40, (52, 55, 59)), (40, (52, 55, 59)), (45, (52, 57, 60)), (47, (51, 54, 57)), (40, (52, 55, 59)), (43, (50, 55, 59)), (47, (54, 57, 63)), (40, (52, 55, 59))]
# where the tune is: (from bar, bar of the tune, speed). It runs on through every cut; it doubles in the crisis and halves while she is cooled.
ROAD = [(0, 0, 1), (8, 0, 1), (16, 0, 1), (24, 3, 1), (25, 0, 2), (27, 4, 0), (29, 4, 0.5), (33, 6, 1)]


def spot(s):
    b = s / 16
    a, src, rate = [r for r in ROAD if b >= r[0]][-1]
    return (src + (b - a) * rate) % 8


def notes():
    for (a, src, rate), (z, _, _) in zip(ROAD, ROAD[1:] + [(BARS, 0, 0)]):
        for s, m, d in TUNE:
            p = a * 16 + (s - src * 16) / rate if rate else -1
            if a * 16 <= p < z * 16: yield round(p), m + (12 if 29 <= a < 33 else 0), d / rate


L = dict(
    kick=[(0, 1), (7, 0.95), (12.5, 1.1), (16.5, 1.0), (24, 1.1), (25, 1.2), (26.9, 1.2), (27.1, 0), (30, 0), (31.5, 0.4), (33, 0.95), (35, 1)],
    half=[(13, 0), (15, 0.75), (17, 0.6), (21, 0.75), (24.5, 1), (26.9, 1.1), (27, 0)],
    heart=[(12.5, 0), (14.5, 0.85), (16, 0.6), (19, 0.5), (24.5, 0.9), (26.9, 0.9), (27, 0)],
    back=[(0, 1), (6, 1), (8, 0.7), (10.5, 1), (12.5, 1.25), (16.5, 0.9), (24, 1.3), (26.9, 1.4), (27, 0), (31, 0), (33, 0.9), (35, 1)],
    snare=[(18, 0), (22, 0.5), (25, 1.2), (26.9, 1.4), (27, 0)],
    hat=[(0, 0.8), (7, 0.6), (10, 0.6), (12.5, 1.15), (15, 1.0), (17, 0.7), (21, 0.9), (25, 1.5), (26.9, 1.5), (27, 0), (31.5, 0), (33, 0.7), (35, 0.8)],
    sand=[(0, 1), (8, 0.8), (12, 1.2), (17, 1), (25, 1.4), (26.9, 1.2), (27.2, 0.2), (29, 0.3), (33, 0.9), (35, 1)],
    bass=[(0, 1), (12.5, 1.1), (22, 0.9), (26.9, 0.8), (27.1, 0), (31, 0), (32.5, 0.8), (35, 1)],
    grit=[(11, 0), (13, 0.35), (16.5, 0.15), (19, 0.3), (23, 0.7), (25, 1.3), (26.9, 1.4), (27, 0)],
    low=[(6, 0), (8.3, 0.6), (11, 0), (26.9, 0), (27.2, 1), (31, 0.8), (33, 0)],
    chop=[(0, 0.9), (6, 0.9), (8.3, 0.45), (10.5, 0.7), (13, 0.3), (17, 0.5), (21, 0.3), (24, 0), (31.5, 0), (33.5, 0.9), (35, 0.9)],
    stab=[(9.5, 0), (12.5, 0.9), (14.8, 0.9), (17, 0.2), (21, 0.35), (25, 1.3), (26.9, 1.3), (27, 0)],
    strings=[(9, 0), (12.5, 0.6), (15, 0.6), (17, 0.3), (21, 0.7), (24.5, 1.2), (26.9, 1.4), (27, 0.2), (29, 0.3), (31.5, 0)],
    sour=[(17, 0), (20.5, 0.5), (23.5, 0.9), (25, 1.2), (26.9, 1.3), (28.5, 0.3), (29.3, 0)],
    pad=[(6, 0), (8.5, 0.6), (11, 0.3), (12.5, 0), (26.9, 0), (27.3, 1.1), (30, 1.1), (32.5, 0.3), (33.5, 0)],
    keys=[(0, 0.5), (12, 0.5), (14, 0.2), (17, 0.5), (22, 0), (28.5, 0), (30, 1), (32.5, 0.8), (35, 0.5)],
    arp=[(10.5, 0), (12.5, 0.8), (15, 0.8), (17, 0.25), (20, 0.5), (23, 0.9), (26.9, 1.2), (27, 0)],
    rush=[(20.5, 0), (23, 0.5), (25, 1), (26.9, 1.3), (27, 0)],
    tremble=[(19, 0), (21, 0.35), (23.5, 0.8), (24.9, 0.95), (25.1, 0.25), (27, 0.25), (27.1, 0)],
    bell=[(0, 1), (6, 1), (8.5, 0.5), (12.5, 0.6), (16, 0.6), (19, 0.5), (22, 0.25), (26.9, 0.3), (27, 0), (29.5, 0), (31.5, 0.9), (33, 1), (35, 1)],
    numb=[(5.5, 0), (8, 0.95), (9, 0.85), (11, 0)],
    warm=[(8.5, 0), (10.5, 0.75), (12.5, 0.8), (15, 0.75), (17, 0.5), (19, 0.3), (22, 0)],
    full=[(11, 0), (12.5, 0.75), (15, 0.75), (17, 0.5), (20, 0.85), (23, 0.8), (24.9, 1.1), (25.1, 2.1), (26.9, 2.3), (27, 0)],
    hum=[(26.9, 0), (28.8, 0.9), (30.5, 0.8), (32, 0)])
play(0, BARS, list(notes()), lambda s: CH[int(spot(s))], L)


# ---- what happens once ----
def falls(t, m, g):
    pulse(t, m, B / 4 * 0.95, 0.24, 0.5, 0, 0, 0, 3), strings(t, m, B / 4 * 0.9, 0.05, 4000), reese(t, 40, B / 4 * 0.9, 0.45 * g, 850)


def sniff(t0, d, g=0.3):
    x = tt(d)
    k = x / d
    put("fx", t0, fade(flt(rnd.standard_normal(len(x)), "band", [1400, 5400]) * (0.35 + 0.65 * k) * np.minimum(1, (1 - k) * 12), 0.05, 0.04), g)


tumble(at(27), (88, 83, 79, 76, 75, 71, 67, 64), falls), boom(at(27.5), 0.8)
for b0, g in ((27.5, 1.0), (28.0, 0.9), (28.55, 0.8), (29.2, 0.65), (30, 0.5), (30.75, 0.45), (31.5, 0.35)): lubdub(at(b0), g)  # slower and slower
for q, m, d in ((0, 67, 4), (4, 66, 4), (8, 64, 6)):  # the first line of the tune, as if somebody hummed it far away
    t = at(28) + q * B / 4
    vox(t, m, d * B / 4 * 1.05, 0.19, "u", "o", 0, 2), pulse(t, m, d * B / 4, 0.06, 0.5, 0, 0.01, 1, 1.2, 1600)
for a0, d in ((1.5 * BAR + 1.5 * B, 0.82), (1.5 * BAR + 4 * B, 0.82), (15.5 * BAR + B, 0.6), (15.5 * BAR + 2.5 * B, 0.6)): sniff(a0, d)
beat = lambda b, k: at(b) + k * B
ping = lambda t, m, g=1.0, pan=0.0: (bell(t, m, 0.5, 1.5 * g, pan), pulse(t, m - 12, 0.18, 0.13 * g, 0.5, pan, 0, 1, 7))
ping(beat(5, 1), 71, 1, -0.5), ping(beat(5, 2), 76, 1, 0), ping(beat(5, 3), 83, 1, 0.5)  # k*tamine, M*MA, caffeine
for i, m in enumerate((83, 81, 79, 78, 76, 74, 72, 71, 67)): ping(beat(7, 1 + i / 2), m, 0.85, 0.5 * (-1) ** i), tri(beat(7, 1 + i / 2), m - 36, 0.12, 0.2)  # nine receptors shut
for i, m in enumerate((67, 71, 76, 79)): ping(beat(9, 1 + i), m, 1.0, 0.4 * (-1) ** i)  # four pumps turn round
riser(at(10.5), 2 * BAR, 0.45), boom(at(12.5), 0.45), riser(at(22), 3 * BAR, 0.85), boom(at(25), 1.0), riser(at(32), BAR, 0.3)

sweep(curve((0, 12000), (5.5, 12000), (8, 5500), (9, 5500), (12, 13500), (15, 13000), (17, 9000), (20, 11000), (25, 16000), (27, 16000), (28.3, 2600), (29.5, 3200), (32.5, 11000), (35, 12000)), "synth", "bass")
seasick(curve((0, 0), (5.5, 0), (8, 0.28), (9, 0.26), (11, 0.03), (13, 0), (17, 0.05), (21, 0.2), (25, 0.5), (27, 0.5), (29, 0.2), (30.5, 0), (35, 0)), "synth")
double(curve((0, 0), (5.5, 0), (8.2, 0.3), (11, 0), (18, 0), (22, 0.25), (25, 0.4), (27, 0.5), (29, 0.2), (30.5, 0), (35, 0)), "synth")
dirt(curve((0, 0), (17, 0), (21, 0.15), (24, 0.45), (25.2, 0.75), (27, 0.75), (28, 0.05), (29, 0), (35, 0)), "synth", "bass")
ride(curve((0, 0.95), (6, 0.9), (8, 0.8), (9.5, 0.78), (12.5, 0.86), (14.8, 0.84), (17, 0.76), (21, 0.7), (24, 0.74), (25.1, 0.92), (26.9, 0.94), (28, 0.95), (30, 1.0), (32, 1.05), (33, 0.95), (35, 0.95)), "kick", "synth", "bass", "fx")
LEVEL = dict(kick=0.8, bass=1.25, synth=1.45, fx=1.0)
balance(**LEVEL)


def card(L, S0, C):
    """Two beats that lean on the chord before home and run up into the first note."""
    riser(L - 0.6, 0.6, 0.6), boom(L, 0.35)
    for k in range(8):
        t = S0 + k * B / 4
        if k in (0, 4): kick(t, 0.95)
        if k == 4: snap(t, 0.5), clap(t, 0.3)
        shaker(t, (0.08, 0.05, 0.13, 0.06)[k % 4])
        if k in (0, 3, 6): round_bass(t, 35 + 12 * (k > 0), B * 0.4, 0.44), tri(t, 47, B * 0.4, 0.2)
        bell(t, (66, 69, 71, 75, 78, 75, 81, 83)[k], B * 0.3, 0.7, 0.4 * (-1) ** k)
    for k in bus: bus[k] *= LEVEL[k]


if __name__ in ("__main__", "episode"):
    master(sys.argv[1], ducking(range(int(BARS * 4)), lambda s: 0.1 if 110 <= s < 126 else 0.4))
