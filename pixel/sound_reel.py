"""Sample: an old reel as a fight tune over the crisis of the pink c*ke short (bars 17 to 29 of pink.mjs). python pixel/sound_reel.py out.wav

The tune is Drowsy Maggie, a traditional reel printed in 1858 (P. M. Haverty, One Hundred Irish Airs, vol. 2), no composer known. Notes written out here; no recording or later arrangement is used. Two bars of the reel fill one bar at 128 BPM."""
import sys

import synth
from console import pulse, tri
from synth import B, balance, boom, clap, curve, dirt, ducking, hat, kick, lubdub, master, pad, reese, ride, riser, round_bass, scene, seasick, shaker, snap, snare, stab, strings, sub, sweep, tumble, vox

BARS, BAR = 12, 4 * B
synth.start(BARS * BAR, 1858)
N = dict(D=62, E=64, F=66, A=69, B=71, c=73, d=74, e=76, f=78, g=79, a=81)
FIRST, SECOND = "E-BEdEBE E-BEAFDF E-BEdEBE BABcdAFD", "d-fdc-ec defgafge d-fdc-ec BABcdAFA"


def tune(part, i, key=0):
    """The note that starts on sixteenth i of a part, and its length in sixteenths."""
    p = part.replace(" ", "")
    i %= len(p)
    return None if p[i] == "-" else (N[p[i]] + key, 2 if p[(i + 1) % len(p)] == "-" else 1)


def go(a, b):
    n = round(a * 16)
    for s in range(n, round(b * 16)):
        yield s - n, s * B / 4, (s - n) / (round(b * 16) - n)


def fiddle(t, m, d, g=1.0, wide=0.3):
    d *= B / 4
    pulse(t, m, d * 0.95, 0.2 * g, 0.5, -wide, 0, 0.5, 4), pulse(t, m + 0.08, d * 0.95, 0.15 * g, 0.25, wide, 0, 0.5, 4), pulse(t, m + 12, d * 0.8, 0.06 * g, 0.125, 0, 0, 0, 6)


def bed(i, t, root, foot=1.0, g=1.0):
    if i % 4 == 0: kick(t, foot)
    if i % 8 == 4: snap(t, 0.5), clap(t, 0.22 * g)
    shaker(t, (0.13, 0.05, 0.1, 0.07)[i % 4])
    if i % 8 in (0, 3, 6): round_bass(t, root + 12 * (i % 8 == 3), B * 0.4, 0.45 * g), tri(t, root + 12 * (i % 8 == 3), B * 0.4, 0.22 * g)


def alone(a, b):
    for i, t, p in go(a, b):
        root = 38 if i % 32 in range(12, 16) else 40
        bed(i, t, root, 0.9, 0.8)
        if i % 16 == 0: pad(t, BAR, (52, 59), 0.05, 900)
        n = tune(FIRST, i)
        if n: fiddle(t, *n, 1.0, 0.1)


def band(a, b):
    for i, t, p in go(a, b):
        h = (38, 45, 38, 43, 38, 45, 47, 45)[i // 4 % 8]
        bed(i, t, h)
        if i % 4 == 2: stab(t, B * 0.35, [h + 24, h + 28, h + 31] if h != 47 else [71, 74, 78], 0.07, 3600), hat(t, 0.18, 0.08)
        n = tune(SECOND, i)
        if n: fiddle(t, *n, 1.15), pulse(t, n[0] - 12, n[1] * B / 4, 0.09, 0.5, 0, 0, 0, 3)


def shaking(a, b):
    for i, t, p in go(a, b):
        bed(i, t, 42 if i % 16 < 12 else 40)
        if i % 3 == 2: kick(t, 0.6)
        if i % 8 == 4: snare(t, 0.4)
        if i % 8 == 0: strings(t, 66 + i // 8, 1.9 * B, 0.05, 3200)
        n = tune(FIRST, i, 2)
        if n:
            for q in range(2 * n[1]): pulse(t + q * B / 8, n[0] + (0.4 if q % 2 else -0.2), B * 0.11, 0.24, 0.5 if q % 2 else 0.25, 0.4 * (-1) ** q, 0, 0, 4)


def running(a, b):
    for i, t, p in go(a, b):
        h = (41, 48, 41, 46, 41, 48)[i // 4 % 6]
        bed(i, t, h, 1.05)
        snare(t, (0.3 if i % 4 == 0 else 0.1) + 0.12 * p), reese(t, h, B / 4 * 0.9, 0.3 + 0.15 * p, 700 + 600 * p)
        n = tune(SECOND, i, 3)
        if n: fiddle(t, *n, 1.25), strings(t, n[0], n[1] * B / 4, 0.03 + 0.02 * p, 4200)


def stuck(a, b):
    """The head of the reel, caught, a half-step higher every half bar."""
    for i, t, p in go(a, b):
        st = i // 8
        kick(t, 1.0) if i % 4 == 0 or i >= 16 and i % 2 == 0 else None
        snare(t, 0.15 + 0.4 * p), hat(t, 0.1 + 0.08 * p)
        reese(t, 43 + st, B / 4 * 0.9, 0.45, 900 + 900 * p)
        n = tune("E-BEdEBE", i, 3 + st)
        if n: fiddle(t, *n, 1.3), stab(t, B * 0.2, [n[0], n[0] + 7], 0.06 + 0.03 * p, 4200)
        if i % 8 == 0: strings(t, 79 + st, 1.95 * B, 0.06, 4200), strings(t, 73 + st, 1.95 * B, 0.05, 4200)


def fight(a, b):
    """The crisis: the first part home again an octave up, everything at once, and a second player half a beat behind."""
    for i, t, p in go(a, b):
        h = (40, 40, 40, 38, 40, 40, 47, 38)[i // 4 % 8]
        if i % 8 in (0, 3, 4, 6) or i > 27: kick(t, 1.15)
        if i % 8 == 4 or i > 27: snare(t, 0.65), clap(t, 0.45)
        hat(t, 0.22, 0.06), reese(t, h, B / 4 * 0.9, 0.75, 1500)
        if i % 4 == 0: stab(t, B * 0.8, [h + 12, h + 19, h + 24], 0.11, 5000), lubdub(t, 0.6)
        n, m = tune(FIRST, i), tune(FIRST, i - 2)
        if n: fiddle(t, n[0] + 12, n[1], 1.7), fiddle(t, n[0], n[1], 1.5), strings(t, n[0] + 12, n[1] * B / 4, 0.07, 5600)
        if m: pulse(t, m[0] + 19, B / 4 * 0.8, 0.07, 0.125, 0.8, 0, 0, 6)


def after(a, b):
    def play(t, m, g):
        pulse(t, m, B / 4 * 0.95, 0.22, 0.5, 0, 0, 0, 3), reese(t, 40, B / 4 * 0.9, 0.4, 800)
    tumble(a * BAR, (88, 86, 83, 81, 78, 76, 71, 64), play)
    for k, v in ((8, 1.0), (16, 0.9), (26, 0.75)): lubdub(a * BAR + k * B / 4, v), sub(a * BAR + k * B / 4, 40, 1.9 * B, 0.4)
    pad(a * BAR + 2 * B, 5.8 * B, (40, 47, 55, 59), 0.06, 700)
    for k, m, d in ((9, 64, 4), (13, 71, 3), (16, 64, 3), (19, 74, 5), (24, 71, 3), (27, 64, 5)): vox(a * BAR + k * B / 4, m, d * B / 4, 0.2, "u", "o", 0, 2)


for x in ((0, 1.5, alone), (1.5, 3.5, band), (3.5, 5, shaking), (5, 6.5, running), (6.5, 8, stuck), (8, 10, fight), (10, 12, after)): scene(*x)
riser(6.5 * BAR, 1.5 * BAR, 0.8), boom(8 * BAR, 1.2), boom(9 * BAR, 0.6), boom(10.5 * BAR, 0.8), boom(1.5 * BAR, 0.4)
sweep(curve((0, 6000), (1.4, 9000), (1.6, 13000), (8, 16000), (10, 16000), (10.7, 1700), (12, 1900)), "synth", "bass")
seasick(curve((0, 0), (3.5, 0.1), (8, 0.25), (10, 0.35), (12, 0.2)), "synth")
dirt(curve((0, 0), (3.5, 0.05), (7.9, 0.4), (8.05, 0.65), (10.2, 0.65), (10.7, 0.05), (12, 0)), "synth", "bass")
ride(curve((0, 0.85), (1.5, 0.8), (5, 0.74), (7.9, 0.72), (8.05, 0.95), (10.2, 0.95), (10.7, 1), (12, 1)), "kick", "synth", "bass", "fx")
balance(kick=0.8, bass=1.25, synth=1.45, fx=1.0)
master(sys.argv[1], ducking(range(48), lambda s: 0.35))
