"""Loads the machine-readable series bible and the mutable state files."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BIBLE_DIR = ROOT / "bible"
STATE_DIR = ROOT / "state"
SHORTS_DIR = ROOT / "shorts"
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@dataclass
class Bible:
    patterns: dict
    scenes: dict
    good_pairs: set
    registers: dict
    register_order: list
    visual: dict
    voice: dict
    guardrails: dict
    hooks: dict

    @classmethod
    def load(cls, bible_dir: Path = BIBLE_DIR) -> "Bible":
        scenes = _load(bible_dir / "scenes.yaml")
        registers = _load(bible_dir / "registers.yaml")
        return cls(
            patterns=_load(bible_dir / "patterns.yaml")["patterns"],
            scenes=scenes["scenes"],
            good_pairs={tuple(p) for p in scenes.get("good_pairs", [])},
            registers=registers["registers"],
            register_order=registers["order"],
            visual=_load(bible_dir / "visual.yaml"),
            voice=_load(bible_dir / "voice.yaml"),
            guardrails=_load(bible_dir / "guardrails.yaml"),
            hooks=_load(bible_dir / "hooks.yaml"),
        )


def load_history(state_dir: Path = STATE_DIR) -> list[dict]:
    return _load(state_dir / "history.yaml").get("shorts") or []


def save_history(shorts: list[dict], state_dir: Path = STATE_DIR) -> None:
    path = state_dir / "history.yaml"
    header = "# Every approved Short, oldest first. The slate rotates registers, presets and hooks from this log.\n"
    path.write_text(header + yaml.safe_dump({"shorts": shorts}, sort_keys=False, allow_unicode=True), encoding="utf-8")


def load_props(state_dir: Path = STATE_DIR) -> dict:
    return _load(state_dir / "props.yaml")["props"]


def save_props(props: dict, state_dir: Path = STATE_DIR) -> None:
    path = state_dir / "props.yaml"
    header = (
        "# Signature prop library. The slate picks one prop per Short from the scheduled category,\n"
        "# and `engine approve` advances the prop's stage so the gag escalates over time.\n"
    )
    path.write_text(header + yaml.safe_dump({"props": props}, sort_keys=False, allow_unicode=True), encoding="utf-8")
