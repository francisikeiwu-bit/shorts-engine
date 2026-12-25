import json
from pathlib import Path

from engine.voice import BEAT_PAD, LINE_GAP, MIN_BEAT, build_timeline, normalise

FIX = Path(__file__).parent / "fixtures"


def test_timeline_beats_follow_the_voice():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    durs = {(bi, li): 1.0 for bi, b in enumerate(s["beats"]) for li, _ in enumerate(b["lines"])}
    tl = build_timeline(s, durs)
    for b, tb in zip(s["beats"], tl["beats"]):
        # every line takes its second plus a gap, a lie leaves room for its ping, a held line its silence, then a breath
        said = 0.15 + sum(1.0 + LINE_GAP + (0.35 if line.get("lie") else 0) + line.get("hold", 0) for line in b["lines"])
        assert abs((tb["end"] - tb["start"]) - max(MIN_BEAT, said - LINE_GAP + BEAT_PAD)) < 1e-6


def test_a_younger_self_keeps_the_borrowed_voice():
    s = normalise(json.loads((FIX / "pilot.json").read_text()))
    first = s["beats"][0]["lines"][0]
    assert first["speaker"] == "hero" and first["voice"] == "kid_1"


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


def test_a_held_line_leaves_dead_air_before_the_next():
    script = {"id": "x", "cast": [{"id": "agent", "voice": "agent_1"}, {"id": "hero", "voice": "male_1"}],
              "beats": [{"t": [0, 3], "vo": "", "say": [{"who": "agent", "text": "Are you loyal?"},
                                                        {"who": "hero", "text": "Yes.", "hold": 1.2},
                                                        {"who": "agent", "text": "Thank you."}]}]}
    s = normalise(script)
    assert s["beats"][0]["lines"][1]["hold"] == 1.2
    tl = build_timeline(s, {(0, 0): 1.0, (0, 1): 0.5, (0, 2): 1.0})
    a, b = tl["beats"][0]["lines"][1:]
    assert abs(b["start"] - (a["start"] + 0.5 + LINE_GAP + 1.2)) < 1e-6
