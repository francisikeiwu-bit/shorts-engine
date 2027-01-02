"""Stage 4, find the hook, and stage 5, clean its notes.
The hook is the stretch of tune that comes back most, is heard most clearly, and moves. Because it comes back, its repeats vote on every note:
one wrong reading is outvoted by the others. What is left is pulled to the beat grid and the key."""
import numpy as np

from common import PITCHES

KNOBS = dict(floor=0.2, strike=0.3, need=0.35, brief=0.15, key=0.12, hop=0.012, over=0.0, odd=0.22)  # tuned on our own test song, checked on others


def tune(E, O, scale, k=KNOBS):
    """One line of notes out of the evidence. At every sixteenth the line may rest, hold its note, or strike a note.
    Holding is free. Striking has to be earned by a start that the readers saw, and striking again straight away costs extra,
    so chords and tuned drums ticking behind the tune do not chop it up."""
    n, P = E.shape
    out = k["key"] * np.array([p % 12 not in scale for p in PITCHES])
    same = np.eye(P)
    jump = k["hop"] * np.maximum(0, np.abs(np.subtract.outer(PITCHES, PITCHES)) - 4)
    fresh, held, R = np.full(P, -9.0), np.full(P, -9.0), 0.0  # best score ending in: just struck, holding, silence
    log = []
    for i in range(n):
        beat = k["odd"] * (0, 1, 0.3, 1)[i % 4]  # most tunes start their notes on the stronger sixteenths
        cut = k["over"] * np.maximum(0, E[i] - k["floor"])[:, None] * (1 - same)  # leaving a note that still sounds costs
        A, H = fresh[:, None] - jump - cut - k["brief"], held[:, None] - jump - cut
        gain = E[i] - k["floor"] - out + k["strike"] * (O[i] - k["need"]) - beat
        opts = np.stack([A.max(0), H.max(0), np.full(P, R)])
        w = opts.argmax(0)
        src = np.where(w == 0, A.argmax(0), np.where(w == 1, H.argmax(0), -1))
        hold = np.stack([fresh, held])
        hw = hold.argmax(0)
        rest = max((R, -1, 0), (float(held.max()), int(held.argmax()), 1), (float(fresh.max()), int(fresh.argmax()), 0))
        log.append((w, src, hw, rest))
        fresh, held, R = opts.max(0) + gain, hold.max(0) + E[i] - k["floor"] - out, rest[0]
    top = [(R, -1, 0), (float(held.max()), int(held.argmax()), 1), (float(fresh.max()), int(fresh.argmax()), 0)]
    _, p, h = max(top)
    got, end = [], n
    for i in range(n - 1, -1, -1):
        w, src, hw, rest = log[i]
        if p < 0:
            _, p, h = rest
            end = i
        elif h:
            h = int(hw[p])
        else:
            got.append([i, int(PITCHES[p]), end - i, round(float(E[i:end, p].mean()), 2)])
            end, h, p = i, int(w[p] == 1), int(src[p])
    return got[::-1]


def _sig(r, scale):
    """A quick tune sketch of a whole part, for comparing places: octave-free pitch weights and note starts."""
    E, O = r["E"], r["O"]
    top = np.where(E > 0.28, E, 0) * (E >= E.max(1, keepdims=True) * 0.8)
    c = np.zeros((len(E), 12))
    for k, p in enumerate(PITCHES):
        c[:, p % 12] += top[:, k]
    return np.hstack([c, 0.6 * np.minimum(1, O.max(1))[:, None] * (top.max(1) > 0)[:, None]])


def places(r, g, sizes=(8, 4, 2)):
    """Every candidate hook in one part: where it starts, its length in bars, and where it comes back."""
    X, bars, found = _sig(r, g["scale"]), g["bars"], []
    for w in sizes:
        if bars < 2 * w:
            continue
        F = np.array([X[b * 16:(b + w) * 16].ravel() for b in range(bars - w + 1)])
        size = np.linalg.norm(F, axis=1)
        sim = (F @ F.T) / (np.outer(size, size) + 1e-9)
        full = size / (np.percentile(size, 95) + 1e-9)
        for b in range(len(F)):
            if full[b] < 0.5:
                continue
            twin, taken = [b], [b]
            for o in np.argsort(-sim[b]):
                if sim[b, o] < 0.6 or len(twin) >= 10:
                    break
                if all(abs(o - t) >= w for t in taken):
                    twin.append(int(o))
                    taken.append(o)
            E = r["E"][b * 16:(b + w) * 16]
            clear = np.clip((E.max(1) - np.sort(E, 1)[:, -4]) * 1.5, 0, 1).mean()
            k = E.argmax(1)[E.max(1) > 0.28]
            moves = (np.diff(k) != 0).sum() / w if len(k) > 1 else 0
            kinds = len(set(k.tolist()))
            s = (np.mean(sim[b, twin[1:]]) if len(twin) > 1 else 0.3) * (1 + 0.35 * np.log2(len(twin))) * (0.3 + clear) * min(1, full[b]) * min(1, moves / 3) * min(1, kinds / 4) * {8: 1.0, 4: 1.0, 2: 0.75}[w]
            found.append(dict(score=float(s), bar=b, bars=w, again=sorted(twin), match=round(float(np.mean(sim[b, twin[1:]])) if len(twin) > 1 else 0, 2), clear=round(float(clear), 2)))
    return sorted(found, key=lambda f: -f["score"])


def vote(r, place):
    """Lay the repeats on top of each other. A start seen one sixteenth early or late in one repeat still counts, less."""
    w = place["bars"] * 16
    at = [b for b in place["again"] if (b * 16 + w) <= len(r["E"])]
    me = at.index(place["bar"])
    Es, Os = (np.array([r[k][b * 16:b * 16 + w] for b in at]) for k in "EO")
    if len(at) > 2:
        return Es, Os, 0.7 * np.median(Es, 0) + 0.3 * Es[me], 0.7 * np.median(Os, 0) + 0.3 * Os[me]
    return Es, Os, Es.mean(0), Os.mean(0)


def scale_of(E, first):
    """The key of the whole song can be off by a neighbour. The hook itself has the last word."""
    top = np.where(E >= E.max(1, keepdims=True) * 0.9, E, 0) * (E > 0.35)
    h = np.zeros(12)
    for k, p in enumerate(PITCHES):
        h[p % 12] += top[:, k].sum()
    h /= h.sum() + 1e-9
    fit = {r: h[[(r + d) % 12 for d in (0, 2, 4, 5, 7, 9, 11)]].sum() + 0.02 * len({(r + d) % 12 for d in (0, 2, 4, 5, 7, 9, 11)} & set(first)) for r in range(12)}
    r = max(fit, key=fit.get)
    return [(r + d) % 12 for d in (0, 2, 4, 5, 7, 9, 11)]


def tidy(n, O, lone):
    """A note more than a sixth away from the line around it is the bass or an overtone showing through: bring it back into the line's octave.
    In a sung line, the same pitch again without a new start is one long note."""
    out = []
    for i, (s, p, d, q) in enumerate(n):
        near = np.median([v[1] for v in n[max(0, i - 4):i + 5]])
        while p - near > 9:
            p -= 12
        while near - p > 9:
            p += 12
        if out and lone > 0.45 and out[-1][1] == p and out[-1][0] + out[-1][2] == s and O[s, p - PITCHES[0]] < 0.45:
            out[-1][2] += d
        else:
            out.append([s, p, d, q])
    return out


def inner(r, place, tune_, most=2):
    """The quieter notes around the tune: what a second and third console voice can play, so that the song keeps its body."""
    _, _, E, O = vote(r, place)
    w, out, busy = len(E), [], {}
    lead = {}
    for s, p, d, _ in tune_:
        for i in range(s, s + d):
            lead[i] = p % 12
    for i in range(w):
        busy = {p: e for p, e in busy.items() if e > i}
        for k in np.argsort(-(E[i] * O[i]))[:5]:
            p = int(PITCHES[k])
            if len(busy) >= most or O[i, k] < 0.25 or E[i, k] < 0.3 or p % 12 == lead.get(i) or p in busy or p < 48:
                continue
            e = i + 1
            while e < w and e - i < 8 and E[e, k] > 0.28 and O[e, k] < 0.3:
                e += 1
            out.append([i, p, e - i, round(float(E[i:e, k].mean()), 2)])
            busy[p] = e
    return out


def clean(r, g, place, k=KNOBS):
    """The hook's notes, agreed between its repeats. agree = how many of them each repeat shows when read alone."""
    Es, Os, E, O = vote(r, place)
    g = dict(g, scale=scale_of(E, g["scale"]))
    n = tune(E, O, g["scale"], k)
    n = tidy(n, O, r.get("lone", 0))
    alone = [{(i + o, m) for i, m, *_ in tune(e, v, g["scale"], k) for o in (-1, 0, 1)} for e, v in zip(Es, Os)]
    agree = float(np.mean([np.mean([(i, m) in a for i, m, *_ in n]) for a in alone])) if n else 0
    return dict(notes=n, agree=round(agree, 2), sure=round(float(np.mean([v[3] for v in n])), 2) if n else 0)
