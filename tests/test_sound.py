import numpy as np

from engine.sound import SR, cues, sfx


def test_a_knock_is_three_raps():
    x = sfx("knock", np.random.default_rng(3))
    assert abs(len(x) / SR - 0.62) < 0.01
    env = np.abs(x)
    hits = [int(np.argmax(env[int(a * SR):int((a + 0.12) * SR)])) / SR + a for a in (0.0, 0.17, 0.34)]
    assert all(env[int(h * SR)] > 0.3 for h in hits)  # each rap is loud
    assert env[int(0.13 * SR):int(0.16 * SR)].max() < env.max() / 3  # and they're separate
    assert cues("a knock at the door") == ["knock"]


def test_every_set_bed_and_named_effect_is_in_the_sound_plan():
    from engine.sound import _sound_plan

    plan = _sound_plan()
    for env, name in plan["beds"].items():
        assert name in plan["sounds"], env


def test_a_paid_narrator_brings_real_character_voices():
    import yaml
    from engine.voice import line_role

    casting = yaml.safe_load(open("bible/casting.yaml"))
    line = {"speaker": "mum", "text": "Of course he is!"}
    free = line_role(line, {"narrator": "narrator_preview", "mum": "older_f"}, casting)
    paid = line_role(line, {"narrator": "narrator_liam", "mum": "older_f"}, casting)
    assert free.get("engine") != "elevenlabs"
    assert paid["engine"] == "elevenlabs" and paid["voice_id"] != casting["roles"]["narrator_liam"]["voice_id"]


def test_the_score_plan_tiles_the_cut_in_sections_the_music_api_accepts():
    import json
    from engine.sounds import MIN_SECTION_MS, score_plan

    script = json.load(open("tests/fixtures/pilot.json"))
    beats, t = [], 0.0
    for i, _ in enumerate(script["beats"]):
        d = 1.2 if i % 3 == 0 else 3.4  # some beats far shorter than a section may be
        beats.append({"start": t, "end": t + d})
        t += d
    plan = score_plan(script, {"beats": beats, "duration": t})
    ms = [s["duration_ms"] for s in plan["sections"]]
    assert min(ms) >= MIN_SECTION_MS
    assert sum(ms) == round(t * 1000)


def test_the_upload_pack_credits_every_downloaded_model():
    from pathlib import Path
    from engine.publish import credits, pack

    text = Path("render/public/models/cast/CREDITS.md").read_text(encoding="utf-8")
    assert len(credits()) == text.count("\n## ")
    assert "CC BY 4.0" in pack(Path("videos/pilot01-lies-make-a-sound"))
