"""The soundtrack maker's own rules, without models or network."""
import sys
from pathlib import Path

import numpy as np
import pytest

KIT = Path(__file__).parents[1] / "pixel" / "songkit"
sys.path.insert(0, str(KIT))
librosa = pytest.importorskip("librosa")

import arrange  # noqa: E402
import hook  # noqa: E402
import library  # noqa: E402
import midi  # noqa: E402


def test_cuts_land_within_half_a_beat():
    rng = np.random.default_rng(0)
    for bpm in (87, 102, 128, 150):
        cuts = np.sort(rng.uniform(4, 60, 6))
        scenes = [dict(at=0, mood="groove")] + [dict(at=float(c), mood="drop") for c in cuts]
        p = arrange.plan(dict(bpm=bpm), [dict(place=dict(bars=4))], scenes, 66)
        assert max(map(abs, p["miss"])) / p["beat"] <= 0.5 + 1e-6
        assert 0.95 < p["ratio"] < 1.05
        assert sum(s["beats"] for s in p["sections"]) * p["beat"] >= 66


def test_tune_keeps_held_notes_whole():
    E, O = np.zeros((32, 49)), np.zeros((32, 49))
    for s, p, d in ((0, 64, 8), (8, 67, 4), (12, 69, 4), (16, 64, 16)):
        E[s:s + d, p - 40], O[s, p - 40] = 0.8, 0.9
    got = [n[:3] for n in hook.tune(E, O, [0, 2, 4, 5, 7, 9, 11])]
    assert got == [[0, 64, 8], [8, 67, 4], [12, 69, 4], [16, 64, 16]]


def test_stray_octave_comes_back():
    n = [[0, 64, 2, 1], [2, 65, 2, 1], [4, 41, 2, 1], [6, 67, 2, 1], [8, 65, 2, 1]]
    assert hook.tidy(n, np.ones((16, 49)), 0)[2][1] == 65


@pytest.mark.parametrize("url,ok", [("http://creativecommons.org/licenses/by/3.0/", 1), ("https://creativecommons.org/licenses/by/4.0/", 1), ("https://creativecommons.org/publicdomain/zero/1.0/", 1),
                                    ("http://creativecommons.org/licenses/by-nc/3.0/", 0), ("http://creativecommons.org/licenses/by-nd/3.0/", 0), ("http://creativecommons.org/licenses/by-sa/3.0/", 0), ("", 0)])
def test_only_licences_that_allow_remixing_and_earning(url, ok):
    assert bool(library.OPEN.search(url)) == bool(ok)


def test_a_used_song_never_comes_back(tmp_path, monkeypatch):
    monkeypatch.setattr(library, "LOG", tmp_path / "used.json")
    monkeypatch.setattr(library, "incompetech", lambda: iter(()))
    b = dict(mood="club", energy=0.8, credit_room=60)
    first = library.choose(b)[0]
    library.log(first, "one")
    again = library.choose(b)
    assert first["id"] not in [s["id"] for s in again] and all(len(s["credit"]) <= 60 for s in again)


def test_midi_opens_with_the_same_notes(tmp_path):
    mido = pytest.importorskip("mido")
    notes = [[0, 64, 4, 1.0], [4, 67, 2, 1.0], [8, 69, 8, 1.0]]
    midi.save(tmp_path / "a.mid", dict(hook=notes), 120)
    assert mido and [n[:3] for n in midi.load(tmp_path / "a.mid")["hook"]] == [n[:3] for n in notes]


@pytest.mark.parametrize("passes,want", [({"8bit"}, ("8bit", "one")), ({"original"}, ("original", "one")), (set(), None)])
def test_mix_falls_back_to_the_recording_then_to_the_usual_way(tmp_path, monkeypatch, passes, want):
    pytest.importorskip("soundfile")
    autoscore = pytest.importorskip("autoscore")
    songs = [dict(id=i, title=i) for i in ("one", "two")]

    def fake(s, brief, out, style):
        out.mkdir(exist_ok=True)
        (out / "sound.wav").write_text(style)
        return dict(song=s["title"], style=style, ok=style in passes, why=[]), dict(section_s=1, tempo_used=120)
    monkeypatch.setattr(autoscore, "attempt", fake)
    monkeypatch.setattr(autoscore.library, "choose", lambda b: songs)
    got = autoscore.score(dict(short="x"), tmp_path, "mix")
    assert (got and (got["style"], got["song"]["title"])) == want
    assert (tmp_path / "sound.wav").exists() == bool(want)
    if want:
        assert (tmp_path / "sound.wav").read_text() == want[0]


def test_fight_tunes_only_for_a_showdown(monkeypatch, tmp_path):
    monkeypatch.setattr(library, "LOG", tmp_path / "used.json")
    monkeypatch.setattr(library, "incompetech", lambda: iter(()))
    b = dict(energy=0.8, credit_room=70)
    assert all(library.boss(s) for s in library.choose(dict(b, mood="showdown")))
    for mood in ("calm", "sad", "club", "tense"):
        assert not any(library.boss(s) or library.COVER.search(s["title"]) for s in library.choose(dict(b, mood=mood)))
