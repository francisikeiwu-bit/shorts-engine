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
        if b.get("stamp") in ("AGE 16", "AGE 18"):
            b.pop("stamp")
    assert any("timeline stamps" in f for f in run(s).failures)


def test_ages_must_rise(s):
    for b in s["beats"]:
        if b.get("stamp") == "AGE 16":
            b["stamp"] = "AGE 3"
    assert any("Ages must rise" in f for f in run(s).failures)


def _restamp(s, mapping):
    for b in s["beats"]:
        if b.get("stamp") in mapping:
            if b["shot"].get("overlay", {}).get("kind") == "stamp":
                b["shot"]["overlay"]["text"] = mapping[b["stamp"]]
            b["stamp"] = mapping[b["stamp"]]


def test_time_since_the_change_still_works(s):
    _restamp(s, {"AGE 5": "DAY 1", "AGE 16": "WEEK 1", "AGE 18": "MONTH 1", "AGE 36": "YEAR 1"})
    assert run(s).passed


def test_stamps_must_escalate(s):
    _restamp(s, {"AGE 5": "YEAR 1", "AGE 16": "WEEK 1", "AGE 18": "MONTH 1", "AGE 36": "DECADE 1"})
    assert any("escalate" in f for f in run(s).failures)


def test_ages_and_time_units_dont_mix(s):
    _restamp(s, {"AGE 18": "YEAR 1"})
    assert any("Unrecognised stamp" in f for f in run(s).failures)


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


def test_a_younger_self_can_borrow_a_child_voice(s):
    line = s["beats"][0]["say"][0]
    assert line["who"] == "hero" and line["voice"] == "kid_1"
    assert run(s).passed
    line["voice"] = "nobody"
    assert any("not a role" in f for f in run(s).failures)
    line["voice"] = "narrator_liam"
    assert any("narrator voice" in f for f in run(s).failures)


def test_unknown_music_cue_fails(s):
    s["beats"][3]["music"] = "explode"
    assert any("music cue" in f for f in run(s).failures)


def test_known_music_cues_pass(s):
    for i, cue in zip((2, 3, 4), ("thin", "build", "drop")):
        s["beats"][i]["music"] = cue
    assert run(s).passed


def test_a_held_silence_is_planned_into_the_beat(s):
    # Sam's "Yes." to the agent holds dead air where the audience waits for a ping that never comes
    i = max(range(len(s["beats"])), key=lambda k: sum(x.get("hold", 0) for x in s["beats"][k].get("say", [])))
    hold = sum(x.get("hold", 0) for x in s["beats"][i]["say"])
    assert hold >= 1.0
    s2 = copy.deepcopy(s)
    retime.retime(s2, BIBLE)
    held = s2["beats"][i]["t"][1] - s2["beats"][i]["t"][0]
    for x in s["beats"][i]["say"]:
        x.pop("hold", None)
    retime.retime(s, BIBLE)
    assert held >= s["beats"][i]["t"][1] - s["beats"][i]["t"][0] + hold - 0.25  # planned on a quarter-second grid


def _clock_script(stamps):
    import json
    s = json.load(open("tests/fixtures/pilot.json"))
    seen = []
    for b in s["beats"]:
        if b.get("stamp"):
            if b["stamp"] not in seen:
                seen.append(b["stamp"])
            b["stamp"] = stamps[min(seen.index(b["stamp"]), len(stamps) - 1)]
    return s


def test_a_story_in_real_time_can_be_stamped_with_clock_times():
    s = _clock_script(["4:12 PM", "7:30 PM", "11:58 PM", "12:00 AM"])
    assert not [f for f in run(s).failures if "stamp" in f.lower()]


def test_clock_stamps_must_move_forward():
    s = _clock_script(["7:30 PM", "4:12 PM", "11:58 PM", "12:00 AM"])
    assert [f for f in run(s).failures if "forward" in f]
