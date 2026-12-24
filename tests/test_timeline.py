import json
from pathlib import Path

from engine.voice import build_timeline, normalise

FIX = Path(__file__).parent / "fixtures"


def test_timeline_beats_follow_the_voice():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    durs = {(bi, li): 1.0 for bi, b in enumerate(s["beats"]) for li, _ in enumerate(b["lines"])}
    tl = build_timeline(s, durs)
    assert all(abs((b["end"] - b["start"]) - max(1.5, 0.15 + 1.0 + 0.15)) < 1e-6 for b in tl["beats"])


def test_timeline_stretches_beat_when_audio_runs_long():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    durs = {(bi, li): 1.0 for bi, b in enumerate(s["beats"]) for li, _ in enumerate(b["lines"])}
    durs[(0, 0)] = 6.0
    tl = build_timeline(s, durs)
    assert tl["beats"][0]["stretched"] > 0
    assert tl["beats"][1]["start"] == tl["beats"][0]["end"]
    assert tl["beats"][0]["lines"][0]["start"] == 0.15


def test_characters_speak_in_their_own_lines():
    script = {"id": "x", "cast": [{"id": "hero", "voice": "female_1"}],
              "beats": [{"t": [0, 3], "vo": "Day one.", "say": [{"who": "hero", "text": "I love the haircut.", "lie": True}]}]}
    out = normalise(script)
    assert out["cast"][0]["id"] == "narrator"
    assert out["beats"][0]["lines"] == [{"speaker": "narrator", "text": "Day one."},
                                        {"speaker": "hero", "text": "I love the haircut.", "lie": True}]
