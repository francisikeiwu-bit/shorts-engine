from engine.eleven import words_from_alignment


def test_alignment_groups_words_and_punctuation():
    text = "Okay, so - yes."
    al = {"characters": list(text),
          "character_start_times_seconds": [i * 0.1 for i in range(len(text))],
          "character_end_times_seconds": [i * 0.1 + 0.09 for i in range(len(text))]}
    w = words_from_alignment(al)
    assert [x["word"] for x in w] == ["Okay,", "so-", "yes."]
    assert w[0]["start"] == 0.0 and w[-1]["end"] == round(14 * 0.1 + 0.09, 3)


def test_even_words_cover_the_clip():
    from engine.eleven import even_words

    w = even_words("Not loud. A soft, clear ping.", 3.0)
    assert [x["word"] for x in w] == ["Not", "loud.", "A", "soft,", "clear", "ping."]
    assert w[0]["start"] == 0 and all(a["end"] <= b["start"] for a, b in zip(w, w[1:])) and w[-1]["end"] <= 3.0


def test_eleven_chars_counts_only_elevenlabs_lines(monkeypatch):
    from engine.voice import eleven_chars

    script = {"cast": [{"id": "narrator", "voice": "narrator"}, {"id": "sam", "voice": "male_1"}],
              "beats": [{"lines": [{"speaker": "narrator", "text": "Rewrite one rule."},
                                   {"speaker": "sam", "text": "Ping."}]}]}
    casting = {"roles": {"narrator": {"voice": "bm_george"}, "male_1": {"voice": "am_puck"},
                         "narrator_el_harry": {"engine": "elevenlabs", "voice_id": "x"}}}
    assert eleven_chars(script, casting) == 0
    monkeypatch.setenv("NARRATOR_ROLE", "narrator_el_harry")
    assert eleven_chars(script, casting) == len("Rewrite one rule.")
