from engine.pings import ping_times


def beat(fx, hero=False, lines=None):
    shot = {"env": "town", "fx": fx}
    if hero:
        shot["hero"] = {"action": "talk"}
    return {"shot": shot}, {"start": 10.0, "end": 14.0, "lines": lines or []}


def test_lie_line_pings_after_it_ends():
    sb, tb = beat(["ping_many"], lines=[{"speaker": "hero", "start": 10.5, "duration": 1.0, "lie": True}])
    assert ping_times(sb, tb) == [{"at": 11.58, "who": "hero"}]


def test_ping_many_from_the_hero_runs_through_the_beat():
    out = ping_times(*beat(["ping_many"], hero=True))
    assert [e["who"] for e in out] == ["hero"] * 4
    assert out[-1]["at"] > 13.0


def test_ping_many_without_a_hero_is_a_crowd_burst_then_silence():
    out = ping_times(*beat(["ping_many"]))
    assert len(out) == 6 and all(e["who"] == "crowd" for e in out)
    assert max(e["at"] for e in out) <= 12.0  # the second half of the beat stays quiet


def words(text, start=10.0):
    return [{"word": w, "start": start + k * 0.3} for k, w in enumerate(text.split())]


def test_a_spoken_ping_sentence_pings_but_the_noun_does_not():
    sb, tb = beat([])
    tb["lines"] = [{"speaker": "narrator", "start": 10.0, "duration": 3.0, "words": words("Ping. I'm five minutes away. Ping.")}]
    assert [e["at"] for e in ping_times(sb, tb)] == [10.0, 11.5]
    for text in ("Then one candidate speaks up. You brace for the ping.", "The ping doesn't know what's true.", "Fourteen pings by lunch."):
        tb["lines"] = [{"speaker": "narrator", "start": 10.0, "duration": 3.0, "words": words(text)}]
        assert ping_times(sb, tb) == [], text
