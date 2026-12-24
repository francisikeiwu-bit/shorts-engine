import json
from pathlib import Path

from engine.voice import build_timeline, normalise

FIX = Path(__file__).parent / "fixtures"


def test_timeline_keeps_planned_length_when_audio_fits():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    durs = {(bi, li): 1.0 for bi, b in enumerate(s["beats"]) for li, _ in enumerate(b["lines"])}
    tl = build_timeline(s, durs)
    assert tl["duration"] == s["beats"][-1]["t"][1]
    assert all(b["stretched"] == 0 for b in tl["beats"])


def test_timeline_stretches_beat_when_audio_runs_long():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    durs = {(bi, li): 1.0 for bi, b in enumerate(s["beats"]) for li, _ in enumerate(b["lines"])}
    durs[(0, 0)] = 6.0
    tl = build_timeline(s, durs)
    assert tl["beats"][0]["stretched"] > 0
    assert tl["beats"][1]["start"] == tl["beats"][0]["end"]
    assert tl["beats"][0]["lines"][0]["start"] == 0.15
