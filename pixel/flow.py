"""One piece of music that changes the way a person does: nothing starts or stops at a scene change, every part of the band has a curve that says how much of it there is at each bar.

The rule (Francis, 2 Jan 2027): the music changes only when the body does (the heart runs, a synapse goes out of balance, she gets woozy), each change is heard coming for several bars, and a cut to another part of the body changes nothing. Single events on the picture (a drug is named, a receptor shuts) get one note on top, on the beat.

play(a, bars, notes, chords, L, unit) writes it. notes: (place, pitch, length) in units from bar a. chords(place) -> (bass note, chord notes). L: {part: [(bar, how much), ...]}; a part that is not named is silent. unit 4 cuts the beat in four, 3 in three (a waltz, two of its bars to one of ours)."""
import numpy as np

from console import bell, chip, full, numb, pulse, tri, warm
from synth import B, clap, curve, hat, keys, kick, lubdub, pad, reese, round_bass, shaker, snap, snare, stab, strings, sub, vox

FOUR = dict(kick={0, 4, 8, 12}, half={2, 6, 10, 14}, back={4, 12}, off={2, 6, 10, 14}, bass={0: (0, 2.7), 3: (12, 1.9), 6: (12, 1.9), 8: (0, 2.7), 11: (12, 2.7), 14: (12, 1.9)}, run=set(range(0, 16, 2)), chop={2, 7, 10, 15}, sand=(0.08, 0.05, 0.13, 0.06), long=8)
WALTZ = dict(kick={0, 3, 6, 9}, half={2, 5, 8, 11}, back=set(), off={2, 4, 8, 10}, bass={0: (0, 1.9), 2: (7, 1.6), 4: (7, 1.6), 6: (0, 1.9), 8: (7, 1.6), 10: (7, 1.6)}, run=set(range(12)), chop={2, 4, 8, 10}, sand=(0.12, 0.05, 0.1, 0.05, 0.1, 0.06), long=6)
PARTS = ("kick half back snare hat sand bass low grit chop stab keys pad strings arp rush sour heart tremble "
         "bell reed warm full numb hum box").split()


def breathing(t, m, d, g, pan=0.0):
    """A reed: soft, a little shaky."""
    pulse(t, m, d * 0.98, 0.2 * g, 0.25, -0.15, 0.008, 0.4, 0.9, 6000), pulse(t, m - 12, d * 0.98, 0.1 * g, 0.5, 0.2, 0.006, 0.3, 1.0, 3500), strings(t, m, d, 0.022 * g, 3200)


def hum(t, m, d, g):
    vox(t, m - 12, d * 1.05, 0.2 * g, "u", "o", 0, 2), pulse(t, m - 12, d, 0.06 * g, 0.5, 0, 0.01, 1, 1.2, 1600)


def box(t, m, d, g):
    bell(t, m, d, 1.1 * g, -0.1), keys(t, (m - 12,), d + 0.1, 0.1 * g), pulse(t, m, d * 0.9, 0.07 * g, 0.5, 0.1, 0.004, 0, 2.5)


SINGERS = dict(bell=lambda t, m, d, g: (bell(t, m, d, 1.25 * g), pulse(t, m - 12, d * 0.8, 0.08 * g, 0.5, 0, 0, 0, 2.5)), reed=breathing, warm=warm, full=full, numb=lambda t, m, d, g: numb(t, m + 12, d, g), hum=hum, box=box)


def play(a, bars, notes, chords, L, unit=4):
    bad = set(L) - set(PARTS)
    if bad: raise ValueError(f"no such part: {bad}")
    P, n, u = FOUR if unit == 4 else WALTZ, unit * 4, B / unit
    C = {k: curve(*([(-1, v[0][1])] + list(v) + [(bars + 9, v[-1][1])])) for k, v in L.items()}
    amount = lambda k, s: float(C[k](s / n)) if k in C else 0.0
    T = lambda s: a * 4 * B + s * u
    for s in range(int(round(bars * n))):
        t, k = T(s), s % n
        g = {p: amount(p, s) for p in C}
        on = lambda p, least=0.04: g.get(p, 0) if g.get(p, 0) > least else 0
        root, ns = chords(s)
        low = root - 12 if root > 47 else root
        if k in P["kick"] and on("kick"): kick(t, g["kick"])
        if k in P["half"] and on("half"): kick(t, 0.75 * g["half"])
        if k in P["kick"] and on("heart"): lubdub(t, g["heart"])
        if k in P["half"] and on("heart") and on("half"): lubdub(t, 0.7 * g["heart"] * min(1, g["half"]))
        if k in P["back"] and on("back"): clap(t, 0.3 * g["back"]), snap(t, 0.45 * g["back"])
        if k in P["back"] and on("snare"): snare(t, 0.5 * g["snare"])
        if k not in P["back"] and on("snare", 0.5): snare(t, 0.2 * (g["snare"] - 0.5) * (1 if k % 2 else 1.5))
        if k in P["off"] and on("hat"): hat(t, 0.18 * g["hat"], 0.08)
        if k not in P["off"] and on("hat", 0.5): hat(t, 0.16 * (g["hat"] - 0.5), 0.04)
        if on("sand"): shaker(t, P["sand"][k % len(P["sand"])] * g["sand"])
        if on("bass") and k in P["bass"]:
            up, d = P["bass"][k]
            round_bass(t, low + up, d * u, 0.42 * g["bass"]), tri(t, low + up, d * u, 0.19 * g["bass"])
        if on("grit") and k in P["run"]: reese(t, low + (12 if low < 31 else 0), 1.8 * u if unit == 4 else 0.9 * u, 0.5 * g["grit"], 450 + 900 * g["grit"])
        if on("low") and k % P["long"] == 0: sub(t, low, P["long"] * u * 0.97, 0.38 * g["low"])
        if on("chop") and k in P["chop"]: chip(t, [m + 12 for m in ns], 1.4 * u, 0.05 * g["chop"], 0.25, 0.35 * (-1) ** s)
        if on("stab") and k in P["chop"]: stab(t, 1.7 * u, [m + 12 for m in ns], 0.065 * g["stab"], 2000 + 2600 * min(1, g["stab"]))
        if k % P["long"] == 0:
            d = P["long"] * u
            if on("keys"): keys(t, ns, 0.97 * d, 0.07 * g["keys"])
            if on("pad"): pad(t, 1.02 * d, ns, 0.05 * g["pad"], 1300)
            if on("strings"):
                for m in (ns[0] + 12, ns[-1] + 12): strings(t, m, 0.98 * d, 0.05 * g["strings"], 2400 + 2200 * min(1, g["strings"]))
            if on("sour"):  # the chord's own shadow, half a step off
                for m in (ns[0] + 1, ns[-1] + 13): strings(t, m, 0.98 * d, 0.05 * g["sour"], 1500 + 2000 * g["sour"])
        if on("arp"): pulse(t, (ns + (ns[0] + 12,))[s % (len(ns) + 1)] + 12, 0.8 * u, 0.06 * g["arp"], 0.25, 0.6 * (-1) ** s, 0, 0, 9)
        if on("rush"):  # the same chord twice as fast, falling
            for q in (0, 1): pulse(t + q * u / 2, ns[(-2 * s - q) % len(ns)] + 24 + 12 * ((2 * s + q) // 3 % 2), 0.45 * u, 0.07 * g["rush"], 0.125, 0.8 * (-1) ** (s + q), 0, 0, 9)
    for s, m, d in notes:
        t, d = T(s), d * u
        shake = amount("tremble", s)
        for v, f in SINGERS.items():
            g = amount(v, s)
            if g > 0.04: f(t, m, d, g * (1 - 0.6 * shake))
        if shake > 0.05:  # the note will not hold still
            for q in range(max(2, round(d / (B / 8)))): pulse(t + q * B / 8, m + (0.5 if q % 2 else -0.3) * shake, B * 0.11, 0.25 * shake, 0.5 if q % 2 else 0.25, 0.5 * (-1) ** q, 0, 0, 4), pulse(t + q * B / 8, m - 12, B * 0.1, 0.1 * shake, 0.5, 0, 0, 0, 4)
