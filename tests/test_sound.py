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
