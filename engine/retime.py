"""Sets each beat's planned time from its narration length so pacing stays voiceable.

  python -m engine retime videos/<id>      rewrites beat "t" values in script.json

A beat lasts (words / words-per-second) + a short breath, clamped to the bible's beat length.
Beats longer than the max are reported so the writer can split or trim them.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from engine.bible import Bible
from engine.gate import _words

BREATH = 0.2


def retime(script: dict, bible: Bible) -> list[str]:
    fmt = bible.format
    wps = fmt["words_per_minute"] / 60
    cps = fmt.get("character_words_per_minute", fmt["words_per_minute"]) / 60  # characters speak faster than the narrator
    lo, hi = fmt["beat_seconds"]["min"], fmt["beat_seconds"]["max"]
    t, problems = 0.0, []
    for i, b in enumerate(script["beats"]):
        said = " ".join(x["text"] for x in b.get("say", []))
        lies = sum(1 for x in b.get("say", []) if x.get("lie"))
        held = sum(float(x.get("hold", 0)) for x in b.get("say", []))  # dead air where a ping never comes
        need = _words(b["vo"]) / wps + _words(said) / cps + BREATH + 0.35 * lies + held
        if need > hi + 0.01:
            problems.append(f"Beat {i} needs {need:.1f}s for its words (max {hi}s): trim or split")
        d = round(min(hi, max(lo, need)) * 4) / 4  # quarter-second grid
        b["t"] = [round(t, 2), round(t + d, 2)]
        t += d
    return problems


if __name__ == "__main__":
    path = Path(sys.argv[1]) / "script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    problems = retime(script, Bible.load())
    path.write_text(json.dumps(script, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{script['id']}: {script['beats'][-1]['t'][1]}s")
    for p in problems:
        print("  " + p)
