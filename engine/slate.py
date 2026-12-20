"""Picks what the next Short is made of: pattern, scene, register, preset and signature hook.

Rotation rules:
- Registers run in fixed order (comedy, tension, reveal, relief), never the same twice in a row.
- Visual Grammar presets run A, B, C. Against the 4-step register cycle the same
  register+preset pairing returns only every 12 Shorts.
- Hook categories run in a 4-step cycle that shifts one step each round, so a hook
  category does not lock to one register.
- A pattern+scene pair is never reused within the last 8 Shorts, and neither the pattern
  nor the scene repeats back to back. Natural pairings (scenes.yaml good_pairs) are preferred.
"""
from __future__ import annotations

from engine.bible import Bible

PAIR_COOLDOWN = 8


def register_for(n: int, bible: Bible) -> str:
    order = bible.register_order
    return order[n % len(order)]


def preset_for(n: int, bible: Bible) -> str:
    order = bible.visual["presets_order"]
    return order[n % len(order)]


def hook_category_for(n: int, bible: Bible) -> str:
    order = bible.hooks["categories_order"]
    k = len(order)
    return order[(n + n // k) % k]


def _last_used(history: list[dict], key: str) -> dict:
    """Map value -> index of the most recent Short that used it."""
    seen: dict = {}
    for i, short in enumerate(history):
        seen[short.get(key)] = i
    return seen


def pick_prop(category: str, props: dict, history: list[dict]) -> str:
    candidates = sorted(pid for pid, p in props.items() if p["category"] == category)
    if not candidates:
        raise ValueError(f"No prop in the library for hook category '{category}'")
    last = _last_used(history, "prop")
    return min(candidates, key=lambda pid: (last.get(pid, -1), pid))


def pick_pair(bible: Bible, history: list[dict], pattern: str | None = None, scene: str | None = None) -> tuple[str, str]:
    recent_pairs = {(s["pattern"], s["scene"]) for s in history[-PAIR_COOLDOWN:]}
    last = history[-1] if history else {}
    p_last = _last_used(history, "pattern")
    s_last = _last_used(history, "scene")

    best = None
    for p in sorted(bible.patterns):
        if pattern and p != pattern:
            continue
        for s in sorted(bible.scenes):
            if scene and s != scene:
                continue
            if (p, s) in recent_pairs and not (pattern and scene):
                continue
            if not (pattern or scene) and (p == last.get("pattern") or s == last.get("scene")):
                continue
            # Lower is better: least recently used pattern and scene, natural pairs first.
            score = (
                0 if (p, s) in bible.good_pairs else 1,
                p_last.get(p, -1) + s_last.get(s, -1),
                p,
                s,
            )
            if best is None or score < best[0]:
                best = (score, p, s)
    if best is None:
        raise ValueError("No pattern+scene pair available under the cooldown rules")
    return best[1], best[2]


def next_brief(bible: Bible, history: list[dict], props: dict, pattern: str | None = None, scene: str | None = None) -> dict:
    n = len(history)
    register = register_for(n, bible)
    preset = preset_for(n, bible)
    hook_category = hook_category_for(n, bible)
    prop_id = pick_prop(hook_category, props, history)
    prop = props[prop_id]
    stage = prop.get("stage", 0)
    stage_text = prop["stages"][stage % len(prop["stages"])]
    p, s = pick_pair(bible, history, pattern, scene)
    return {
        "id": f"{n + 1:03d}-{p}-{s}-{register}",
        "number": n + 1,
        "pattern": p,
        "scene": s,
        "register": register,
        "preset": preset,
        "hook_category": hook_category,
        "prop": prop_id,
        "prop_stage": stage,
        "prop_stage_text": stage_text,
        "previous": {
            "register": history[-1]["register"] if history else None,
            "preset": history[-1]["preset"] if history else None,
        },
        "recent_titles": [s.get("title", "") for s in history[-10:]],
    }
