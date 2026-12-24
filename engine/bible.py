"""Loads the REALITY, REWRITTEN bible (bible/*.yaml) and the video log."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BIBLE_DIR = ROOT / "bible"
STATE_DIR = ROOT / "state"
VIDEOS_DIR = ROOT / "videos"
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@dataclass
class Bible:
    brand: dict
    format: dict
    honesty: dict
    visual: dict

    @classmethod
    def load(cls, bible_dir: Path = BIBLE_DIR) -> "Bible":
        return cls(
            brand=_load(bible_dir / "brand.yaml"),
            format=_load(bible_dir / "format.yaml"),
            honesty=_load(bible_dir / "honesty.yaml"),
            visual=_load(bible_dir / "visual3d.yaml"),
        )


def load_log(state_dir: Path = STATE_DIR) -> list[dict]:
    path = state_dir / "log.yaml"
    return (_load(path).get("videos") or []) if path.exists() else []


def save_log(videos: list[dict], state_dir: Path = STATE_DIR) -> None:
    state_dir.mkdir(exist_ok=True)
    header = "# Every approved/published video, oldest first, with its pillar, series and performance.\n"
    (state_dir / "log.yaml").write_text(header + yaml.safe_dump({"videos": videos}, sort_keys=False, allow_unicode=True), encoding="utf-8")
