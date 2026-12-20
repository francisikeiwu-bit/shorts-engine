"""Renders the writer and reviewer prompts from the bible and a slate brief."""
from __future__ import annotations

import json
import re

from engine.bible import PROMPTS_DIR, Bible


def _fill(template: str, values: dict) -> str:
    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key not in values:
            raise KeyError(f"Prompt placeholder '{key}' has no value")
        return str(values[key])

    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def _values(brief: dict, bible: Bible, props: dict) -> dict:
    p = bible.patterns[brief["pattern"]]
    s = bible.scenes[brief["scene"]]
    r = bible.registers[brief["register"]]
    v = bible.visual["presets"][brief["preset"]]
    prop = props[brief["prop"]]
    recent = [t for t in brief.get("recent_titles", []) if t]
    return {
        "id": brief["id"],
        "persona_is": bible.voice["persona"]["is"],
        "persona_is_not": bible.voice["persona"]["is_not"],
        "cadence": "\n".join(f"- {c}" for c in bible.voice["cadence"]),
        "pattern": brief["pattern"],
        "p_behaviour": p["behaviour"],
        "p_feels": p["feels_like"],
        "p_logic": p["adaptive_logic"],
        "p_cost": p["adult_cost"],
        "p_note": p["field_note"],
        "scene": brief["scene"],
        "s_area": s["area"],
        "s_seed": s["seed"],
        "register": brief["register"],
        "r_name": r["name"],
        "r_vibe": r["vibe"],
        "r_method": r["method"],
        "r_goal": r["goal"],
        "preset": brief["preset"],
        "v_name": v["name"],
        "v_desc": v["description"],
        "hook_category": brief["hook_category"],
        "hook_cat_desc": bible.hooks["categories"][brief["hook_category"]],
        "prop": brief["prop"],
        "prop_desc": prop["description"],
        "prop_stage_text": brief["prop_stage_text"],
        "beat_types": ", ".join(bible.visual["beat_types"]),
        "style": bible.visual["style"],
        "buzzwords": ", ".join(bible.voice["satire_only_buzzwords"]),
        "recent_titles": "\n".join(f"- {t}" for t in recent) if recent else "- (none yet)",
        "disclaimer": bible.guardrails["disclaimer"],
        "ai_note": bible.guardrails["ai_note"],
    }


def writer_prompt(brief: dict, bible: Bible, props: dict) -> str:
    return _fill((PROMPTS_DIR / "writer.md").read_text(encoding="utf-8"), _values(brief, bible, props))


def reviewer_prompt(brief: dict, script: dict, gate_report: dict, bible: Bible, props: dict) -> str:
    values = _values(brief, bible, props)
    values["recent_titles"] = "; ".join(t for t in brief.get("recent_titles", []) if t) or "(none yet)"
    values["gate_report"] = "```json\n" + json.dumps(gate_report, indent=2) + "\n```"
    values["script"] = json.dumps(script, indent=2, ensure_ascii=False)
    return _fill((PROMPTS_DIR / "reviewer.md").read_text(encoding="utf-8"), values)
