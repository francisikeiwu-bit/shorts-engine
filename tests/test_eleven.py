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
