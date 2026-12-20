import copy
import json
from pathlib import Path

import pytest

from engine import gate
from engine.bible import Bible, load_props

FIX = Path(__file__).parent / "fixtures"
BIBLE = Bible.load()
PROPS = load_props()
PROPS["mug"]["stage"] = 0


@pytest.fixture
def good():
    return json.loads((FIX / "good_script.json").read_text()), json.loads((FIX / "good_brief.json").read_text())


def run(script, brief, history=None):
    return gate.check(script, brief, history or [], BIBLE, PROPS)


def test_good_script_passes(good):
    r = run(*good)
    assert r.passed, r.failures


def test_banned_structure_fails(good):
    s, b = good
    s["beats"][0]["lines"][0]["text"] = "Here are 5 signs you over-explain."
    assert not run(s, b).passed


def test_expert_persona_fails(good):
    s, b = good
    s["beats"][10]["lines"][0]["text"] = "As a therapist, I see this every day."
    assert any("Clinical" in f for f in run(s, b).failures)


def test_diagnosis_fails(good):
    s, b = good
    s["beats"][11]["lines"][0]["text"] = "Dev, you probably have anxiety."
    assert not run(s, b).passed


def test_research_claim_fails(good):
    s, b = good
    s["beats"][12]["lines"][0]["text"] = "Studies show most people do this."
    assert not run(s, b).passed


def test_satire_buzzword_flags_not_fails(good):
    s, b = good
    s["beats"][5]["lines"][0]["text"] = "The internet would call his pasta toxic. Court is in session."
    r = run(s, b)
    assert r.passed
    assert any("Satire-only" in f for f in r.flags)


def test_label_buzzword_fails(good):
    s, b = good
    s["beats"][12]["lines"][0]["text"] = "Priya, you're a narcissist."
    assert not run(s, b).passed


def test_concept_named_too_early_fails(good):
    s, b = good
    s["beats"][1]["lines"][0]["text"] = "Classic people-pleasing. Dinner is cancelled."
    assert any("before 0:30" in f for f in run(s, b).failures)


def test_missing_disclaimer_fails(good):
    s, b = good
    s["description"] = "Just a video."
    assert any("disclaimer" in f for f in run(s, b).failures)


def test_hook_mentioned_fails(good):
    s, b = good
    s["beats"][7]["caption"] = "read the comments"
    assert any("must stay silent" in f for f in run(s, b).failures)


def test_hook_missing_tag_fails(good):
    s, b = good
    s["beats"][6]["visual"] = s["beats"][6]["visual"].replace("[SIGNATURE VISUAL HOOK]", "")
    assert not run(s, b).passed


def test_long_beat_fails(good):
    s, b = good
    s["beats"][0]["t"] = [0, 7]
    s["beats"][1]["t"] = [7, 8]
    assert any("at least every" in f for f in run(s, b).failures)


def test_too_short_fails(good):
    s, b = good
    s["beats"] = s["beats"][:8] + s["beats"][-3:]
    assert not run(s, b).passed


def test_platitude_field_note_fails(good):
    s, b = good
    s["field_note"] = "Remember to set boundaries and practise self-care this week."
    assert any("platitude" in f for f in run(s, b).failures)


def test_same_register_as_previous_fails(good):
    s, b = good
    history = [{"pattern": "P05", "scene": "S03", "register": "comedy", "preset": "C"}]
    assert any("register" in f for f in run(s, b, history).failures)
