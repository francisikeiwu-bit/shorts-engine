from engine import slate
from engine.bible import Bible, load_props

BIBLE = Bible.load()


def simulate(n):
    props = load_props()
    history = []
    for _ in range(n):
        b = slate.next_brief(BIBLE, history, props)
        history.append({k: b[k] for k in ["pattern", "scene", "register", "preset", "hook_category", "prop"]})
        props[b["prop"]]["stage"] = props[b["prop"]].get("stage", 0) + 1
    return history


def test_registers_rotate_and_never_repeat():
    h = simulate(24)
    assert [s["register"] for s in h[:4]] == ["comedy", "tension", "reveal", "relief"]
    assert all(a["register"] != b["register"] for a, b in zip(h, h[1:]))


def test_presets_never_repeat_back_to_back():
    h = simulate(24)
    assert all(a["preset"] != b["preset"] for a, b in zip(h, h[1:]))


def test_register_preset_pairing_cycles_every_12():
    h = simulate(24)
    pairs = [(s["register"], s["preset"]) for s in h]
    assert len(set(pairs[:12])) == 12
    assert pairs[:12] == pairs[12:24]


def test_hook_category_does_not_lock_to_register():
    h = simulate(16)
    combos = {(s["register"], s["hook_category"]) for s in h}
    assert len(combos) == 16


def test_pairs_respect_cooldown_and_no_back_to_back():
    h = simulate(40)
    for i, s in enumerate(h):
        recent = {(x["pattern"], x["scene"]) for x in h[max(0, i - 8):i]}
        assert (s["pattern"], s["scene"]) not in recent
        if i:
            assert s["pattern"] != h[i - 1]["pattern"]
            assert s["scene"] != h[i - 1]["scene"]


def test_props_escalate_and_rotate_within_category():
    h = simulate(16)
    gags = [s["prop"] for s in h if s["hook_category"] == "series_gag"]
    assert set(gags) == {"gerald", "tally"}
