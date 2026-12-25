import copy
import json
from pathlib import Path

import pytest

from engine import gate, retime
from engine.bible import Bible

BIBLE = Bible.load()
FIX = Path(__file__).parent / "fixtures" / "pilot.json"


@pytest.fixture
def s():
    return json.loads(FIX.read_text())


def run(s):
    return gate.check(s, BIBLE)


def test_pilot_passes(s):
    r = run(s)
    assert r.passed, r.failures


def test_needs_four_escalating_stamps(s):
    for b in s["beats"]:
        if b.get("stamp") in ("WEEK 1", "MONTH 1"):
            b.pop("stamp")
    assert any("timeline stamps" in f for f in run(s).failures)


def test_stamps_must_escalate(s):
    for b in s["beats"]:
        if b.get("stamp") == "DAY 1":
            b["stamp"] = "YEAR 0"
    assert any("escalate" in f for f in run(s).failures)


def test_all_three_tiers_required(s):
    for b in s["beats"]:
        if b.get("tier") == "niche":
            b.pop("tier")
    assert any("'niche' tier" in f for f in run(s).failures)


def test_evidence_language_is_flagged_for_a_human(s):
    s["beats"][1]["vo"] = "Studies show the ping is louder at night."
    r = run(s)
    assert any("evidence language" in f for f in r.flags)


def test_clinical_framing_fails(s):
    s["beats"][2]["vo"] = "Liars could get a diagnosis."
    assert any("Clinical" in f for f in run(s).failures)


def test_tidy_moral_ending_fails(s):
    s["beats"][-1]["vo"] = "So remember: honesty is the best policy."
    assert any("Tidy" in f for f in run(s).failures)


def test_hook_must_land_fast(s):
    s["beats"][0]["t"] = [0, 5]
    assert not run(s).passed


def test_retime_keeps_beats_contiguous_and_in_range(s):
    s2 = copy.deepcopy(s)
    retime.retime(s2, BIBLE)
    prev = 0
    for b in s2["beats"]:
        assert b["t"][0] == prev
        assert 1.5 <= b["t"][1] - b["t"][0] <= 4.5
        prev = b["t"][1]



def test_character_cannot_share_the_narrators_voice(s):
    s["cast"] = [{"id": "narrator", "voice": "narrator"}, {"id": "hero", "voice": "narrator"}]
    s["beats"][4]["say"] = [{"who": "hero", "text": "I love the haircut.", "lie": True}]
    assert any("narrator's voice" in f for f in run(s).failures)


def test_character_line_needs_a_cast_entry(s):
    s["beats"][4]["say"] = [{"who": "stranger", "text": "Hi."}]
    assert any("no cast entry" in f for f in run(s).failures)


def test_unknown_music_cue_fails(s):
    s["beats"][3]["music"] = "explode"
    assert any("music cue" in f for f in run(s).failures)


def test_known_music_cues_pass(s):
    for i, cue in zip((2, 3, 4), ("thin", "build", "drop")):
        s["beats"][i]["music"] = cue
    assert run(s).passed
