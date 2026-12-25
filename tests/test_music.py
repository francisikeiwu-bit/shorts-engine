import json
from pathlib import Path

import numpy as np

from engine import music

PILOT = Path(__file__).resolve().parents[1] / "videos" / "pilot01-lies-make-a-sound" / "script.json"


def load():
    s = json.loads(PILOT.read_text())
    tl = {"beats": [{"start": b["t"][0], "end": b["t"][1], "lines": []} for b in s["beats"]]}
    return s, tl, s["beats"][-1]["t"][1]


def rms(y, a, z):
    return float(np.sqrt(np.mean(y[int(a * music.SR):int(z * music.SR)] ** 2)))


def test_layers_build_with_the_stamps_and_drop_to_dead_air():
    s, tl, dur = load()
    plan = music.plan(s, tl)
    assert plan[0]["level"] == 0  # hook: drone only
    stamps = [p["level"] for p, b in zip(plan, s["beats"]) if b.get("stamp") and not b.get("music")]
    assert stamps == sorted(stamps)  # each stamp adds layers
    y = music.track("theme", dur, s, tl)
    drop = next(b for b in s["beats"] if b.get("music") == "drop")
    busy = next(b for b in s["beats"] if b.get("music") == "hit")
    assert rms(y, *drop["t"]) < rms(y, *busy["t"]) / 20  # dead air is really quiet
    assert np.max(np.abs(y)) <= 0.91


def test_story_motif_speaks_the_hook():
    s, _, _ = load()
    motif = music.hook_motif(s)
    # "Is Santa real?" climbs (4 syllables); "Of course he is!" falls, and being a lie it lands on a sour note
    assert [m[1] for m in motif[:8]] == [5, 7, 10, 12, 17, 15, 14, 8]
    assert motif[-1][1] == 11  # the second time it stops on the leading tone: unresolved
    assert all(st < 16 for st, _, _ in motif[:8]) and all(16 <= st < 32 for st, _, _ in motif[8:])  # one bar each


def test_a_long_hook_keeps_its_sour_note():
    s = {"beats": [{"section": "hook", "say": [{"text": "Like it?"}, {"text": "Mmm! Delicious!", "lie": True}]}]}
    assert [m[1] for m in music.hook_motif(s)[:6]] == [7, 12, 17, 15, 14, 8]  # fits in a bar: unchanged
    s["beats"][0]["say"][0]["text"] = "Did you like the dinner?"
    motif = music.hook_motif(s)
    assert motif[len([m for m in motif if m[0] < 16]) - 1][1] == 8  # still lands on the sour note
