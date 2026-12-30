"""Re-cuts the bedtime read from its raw chapters: night_cut.py read_dir out_dir. Free. Each cut goes at the quietest moment between two lines, with short fades."""
import json
import re
import sys

import numpy as np
import soundfile as sf


def main(src, out):
    import os
    os.makedirs(out, exist_ok=True)
    meta = json.load(open(f"{src}/lines.json"))
    rows, n, ch = meta["lines"], 0, 0
    while n < len(rows):
        x, sr = sf.read(f"{src}/raw-{ch:02d}.wav")
        info = json.load(open(f"{src}/raw-{ch:02d}.json"))
        said, inside = [], False
        for w in info["words"]:
            inside = inside or w["word"].startswith("[")
            if not inside:
                said.append(w)
            if w["word"].endswith("]"):
                inside = False
        count = len([t for t in re.split(r"\n+", info["text"].split("]", 1)[1]) if t.strip()])
        chapter, spans, i = rows[n:n + count], [], 0
        for r in chapter:
            k = len(r["text"].split())
            spans.append((said[i]["start"], said[i + k - 1]["end"]))
            i += k
        assert i == len(said), (ch, i, len(said))
        h = sr // 100
        e = np.sqrt(np.convolve(x ** 2, np.ones(3 * h) / (3 * h), "same"))[::h]
        cuts = [max(0.0, spans[0][0] - 0.25)]
        for (_, a), (b, _) in zip(spans, spans[1:]):
            lo, hi = int((a - 0.25) * 100), int((b + 0.25) * 100)
            q = e[lo:hi]
            low = np.flatnonzero(q <= max(q.min() * 1.5, 0.002))
            runs = np.split(low, np.flatnonzero(np.diff(low) > 1) + 1)
            best = max(runs, key=len)
            cuts.append((lo + (best[0] + best[-1]) / 2) / 100)
            print(chapter[len(cuts) - 1]["id"], f"gap {b - a:.2f}s quiet {len(best) * 10} ms floor {q.min():.4f}")
        cuts.append(len(x) / sr)
        for r, a, b in zip(chapter, cuts, cuts[1:]):
            y = x[int(a * sr):int(b * sr)].copy()
            g = np.sqrt(np.convolve(y ** 2, np.ones(h) / h, "same"))
            on = np.flatnonzero(g > 0.004)
            y = y[max(0, on[0] - 8 * h):on[-1] + 20 * h]
            f, t = 2 * h, min(len(y) // 4, 10 * h)
            y[:f] *= np.linspace(0, 1, f)
            y[-t:] *= np.linspace(1, 0, t) ** 0.7
            sf.write(f"{out}/{r['wav']}", y, sr)
            r["len"] = round(len(y) / sr, 3)
        n, ch = n + count, ch + 1
    json.dump(meta, open(f"{out}/lines.json", "w"), indent=0)


if __name__ == "__main__":
    main(*sys.argv[1:])
