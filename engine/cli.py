"""Command line for the Shorts engine.

  python -m engine slate [--pattern P01 --scene S07]   plan the next Short and write its writer prompt
  python -m engine gate shorts/<id>                     layer 1 code checks on script.json
  python -m engine review-prompt shorts/<id>            write the layer 2 reviewer prompt
  python -m engine finalize shorts/<id>                 combine gate + review into the Short's status
  python -m engine export shorts/<id>                   write a readable dual-column script.md for approval
  python -m engine approve shorts/<id>                  Francis approved the script: log it, escalate the prop
  python -m engine reject shorts/<id> [--reason ...]   drop a Short; it stops counting toward rotation
  python -m engine status                               list every Short and where it stands
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from engine import export, gate, prompts, slate
from engine.bible import SHORTS_DIR, Bible, load_history, load_props, save_history, save_props

MAX_REWRITES = 2


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _set_status(d: Path, status: str, **extra) -> dict:
    path = d / "status.json"
    current = _read(path) if path.exists() else {"attempts": 0}
    current.update(extra, status=status, updated=_now())
    _write(path, current)
    return current


def cmd_slate(args) -> int:
    bible, history, props = Bible.load(), load_history(), load_props()
    pending = [p for p in SHORTS_DIR.glob("*/status.json") if _read(p)["status"] not in ("approved", "published", "rejected")]
    if pending and not args.force:
        print("A Short is still in progress; finish or reject it first (or pass --force to queue another):")
        for p in pending:
            print(f"  {p.parent.name}: {_read(p)['status']}")
        return 1
    # Shorts already slated but not yet approved count toward rotation, so several can be queued.
    queued = sorted((_read(p.parent / "brief.json") for p in pending), key=lambda b: b["number"])
    for b in queued:
        history.append({k: b[k] for k in ["id", "pattern", "scene", "register", "preset", "hook_category", "prop"]})
        props[b["prop"]]["stage"] = max(props[b["prop"]].get("stage", 0), b["prop_stage"] + 1)
    brief = slate.next_brief(bible, history, props, args.pattern, args.scene)
    d = SHORTS_DIR / brief["id"]
    d.mkdir(parents=True, exist_ok=True)
    _write(d / "brief.json", brief)
    (d / "writer_prompt.md").write_text(prompts.writer_prompt(brief, bible, props), encoding="utf-8")
    _set_status(d, "slated", attempts=0)
    print(json.dumps(brief, indent=2))
    print(f"\nWriter prompt: {d / 'writer_prompt.md'}")
    return 0


def _load_short(path: str):
    d = Path(path)
    return d, _read(d / "brief.json")


def cmd_gate(args) -> int:
    d, brief = _load_short(args.short)
    bible, history, props = Bible.load(), load_history(), load_props()
    report = gate.check(_read(d / "script.json"), brief, history, bible, props).as_dict()
    _write(d / "gate.json", report)
    print(json.dumps(report, indent=2))
    print("\nLAYER 1: " + ("PASS" if report["passed"] else f"FAIL ({len(report['failures'])} failures)"))
    return 0 if report["passed"] else 1


def cmd_review_prompt(args) -> int:
    d, brief = _load_short(args.short)
    if not (d / "gate.json").exists():
        print("Run the gate first.")
        return 1
    text = prompts.reviewer_prompt(brief, _read(d / "script.json"), _read(d / "gate.json"), Bible.load(), load_props())
    (d / "review_prompt.md").write_text(text, encoding="utf-8")
    print(f"Reviewer prompt: {d / 'review_prompt.md'}")
    return 0


def cmd_finalize(args) -> int:
    d, _ = _load_short(args.short)
    report = _read(d / "gate.json")
    review = _read(d / "review.json") if (d / "review.json").exists() else None
    status = _read(d / "status.json")
    ok = report["passed"] and review is not None and review.get("verdict") == "pass"
    if ok:
        flags = report["flags"] + ([review["notes_for_francis"]] if review.get("notes_for_francis") else [])
        _write(d / "signoff.json", {
            "id": d.name,
            "signed_off": _now(),
            "policy": "No fake-expert framing, no diagnostic claim, distinct narrative variation (register, preset, scene, hook).",
            "layer1": "pass",
            "layer2": "pass",
            "flags_for_francis": flags,
        })
        s = _set_status(d, "awaiting_script_approval")
    else:
        attempts = status.get("attempts", 0) + 1
        s = _set_status(d, "needs_francis" if attempts > MAX_REWRITES else "needs_rewrite", attempts=attempts)
    print(json.dumps(s, indent=2))
    return 0 if ok else 1


def cmd_approve(args) -> int:
    d, brief = _load_short(args.short)
    status = _read(d / "status.json")
    if status["status"] != "awaiting_script_approval" and not args.force:
        print(f"Short is '{status['status']}', not awaiting approval.")
        return 1
    script = _read(d / "script.json")
    history, props = load_history(), load_props()
    history.append({
        "id": brief["id"],
        "title": script["titles"][0],
        "pattern": brief["pattern"],
        "scene": brief["scene"],
        "register": brief["register"],
        "preset": brief["preset"],
        "hook_category": brief["hook_category"],
        "prop": brief["prop"],
        "prop_stage": brief["prop_stage"],
        "approved": _now(),
    })
    props[brief["prop"]]["stage"] = max(props[brief["prop"]].get("stage", 0), brief["prop_stage"] + 1)
    save_history(history)
    save_props(props)
    _set_status(d, "approved")
    print(f"Approved {brief['id']}. Prop '{brief['prop']}' escalates to stage {brief['prop_stage'] + 1}.")
    return 0


def cmd_export(args) -> int:
    d, brief = _load_short(args.short)
    signoff = _read(d / "signoff.json") if (d / "signoff.json").exists() else None
    (d / "script.md").write_text(export.to_markdown(_read(d / "script.json"), brief, signoff), encoding="utf-8")
    print(f"Wrote {d / 'script.md'}")
    return 0


def cmd_reject(args) -> int:
    d, _ = _load_short(args.short)
    _set_status(d, "rejected", reason=args.reason or "")
    print(f"Rejected {d.name}. It no longer counts toward rotation.")
    return 0


def cmd_status(args) -> int:
    rows = sorted(SHORTS_DIR.glob("*/status.json"))
    if not rows:
        print("No Shorts yet.")
    for p in rows:
        s = _read(p)
        print(f"{p.parent.name:40} {s['status']:28} attempts={s.get('attempts', 0)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="engine", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("slate")
    p.add_argument("--pattern")
    p.add_argument("--scene")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_slate)
    for name, fn in [("gate", cmd_gate), ("review-prompt", cmd_review_prompt), ("finalize", cmd_finalize), ("export", cmd_export)]:
        p = sub.add_parser(name)
        p.add_argument("short")
        p.set_defaults(fn=fn)
    p = sub.add_parser("approve")
    p.add_argument("short")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_approve)
    p = sub.add_parser("reject")
    p.add_argument("short")
    p.add_argument("--reason")
    p.set_defaults(fn=cmd_reject)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
