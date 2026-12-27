"""pilot02 'Zero': everyone sees how many days everyone else has left. One afternoon to midnight, a countdown thriller."""
import json
from pathlib import Path

ROOT = Path("/home/user/shorts-engine/videos")
CAST = [
    {"id": "narrator", "voice": "narrator"},
    {"id": "hero", "voice": "male_3", "model": 7},     # Leo
    {"id": "girl", "voice": "female_1", "model": 8},   # the stranger who sees his zero
]
PROM = {"env": "promenade"}


def beat(section, vo, shot, **kw):
    return {"t": [0, 0], "section": section, "vo": vo, "shot": shot, **kw}


def beats(ending_vo, ending_overlay):
    return [
        beat("hook", "", {**PROM, "time": "golden", "camera": "push_in", "hero": {"action": "idle"}, "cast": ["girl"], "focus": "hero",
                          "acts": {"girl": "point"}, "crowd": {"count": 40, "behaviour": "turn"},
                          "counts": {"hero": "zero", "girl": "random", "crowd": "random"},
                          "notes": "A packed seaside promenade. A number floats over every head. A girl stares at the space over Leo's head and points. His says 0. The whole promenade turns."},
             say=[{"who": "girl", "text": "Your number... it's zero!"}, {"who": "hero", "text": "What?"}], sfx="crowd_gasp"),
        beat("premise", "Everyone can see how many days you've got left. Everyone except you.",
             {**PROM, "time": "golden", "camera": "push_in", "hero": {"action": "look_camera"}, "crowd": {"count": 40, "behaviour": "freeze"},
              "counts": {"hero": "zero", "crowd": "random"}, "overlay": {"kind": "stamp", "text": "4:12 PM", "sub": "0 DAYS LEFT"},
              "notes": "Push in on Leo, the red 0 pulsing over him, a sea of big numbers all around."},
             stamp="4:12 PM", tier="micro"),
        beat("premise", "And when you hit zero, people run.",
             {**PROM, "time": "golden", "camera": "top_down", "hero": {"action": "idle"}, "crowd": {"count": 60, "behaviour": "scatter"},
              "counts": {"hero": "zero", "crowd": "random"},
              "notes": "From above: the crowd bursts away from Leo in every direction, leaving him alone in a widening circle."},
             stamp="4:12 PM", tier="micro", music="build"),
        beat("timeline", "Because zeros crash cars. Fall off roofs. Take people with them.",
             {"env": "town", "time": "dusk", "camera": "orbit", "hero": {"action": "walk"}, "crowd": {"count": 45, "behaviour": "apart"},
              "counts": {"hero": "zero", "crowd": "random"}, "overlay": {"kind": "stamp", "text": "7:30 PM", "sub": "0 DAYS LEFT"},
              "notes": "Leo walks through town. Everyone backs off, arms crossed, keeping well clear of the red zero."},
             stamp="7:30 PM", tier="niche"),
        beat("timeline", "Nobody has ever lived past midnight on a zero. Not once.",
             {"env": "town", "time": "night", "camera": "orbit", "hero": {"action": "slump"}, "crowd": {"count": 30, "behaviour": "apart"},
              "counts": {"hero": "zero", "crowd": "random"},
              "notes": "Low angle on Leo, alone under a streetlight, the zero glowing."},
             stamp="7:30 PM", tier="societal", music="thin"),
        beat("timeline", "So Leo does what no zero has ever done.",
             {"env": "coast", "time": "night", "camera": "push_in", "hero": {"action": "think"},
              "counts": {"hero": "zero"}, "overlay": {"kind": "stamp", "text": "11:58 PM", "sub": "0 DAYS LEFT"},
              "notes": "The empty seafront at night. Leo, alone, makes a decision."},
             stamp="11:58 PM", tier="micro", music="build", amb="night_sea"),
        beat("timeline", "He stops.",
             {"env": "coast", "time": "night", "camera": "push_in", "hero": {"action": "freeze"}, "counts": {"hero": "zero"},
              "notes": "He stands completely still. Waves. A distant siren."},
             stamp="11:58 PM", tier="micro", music="drop", amb="night_sea",
             say=[{"who": "hero", "text": "Don't move. Don't move.", "hold": 0.8}]),
        beat("twist", "Midnight.",
             {"env": "coast", "time": "night", "camera": "push_in", "hero": {"action": "freeze"}, "counts": {"hero": "rise"},
              "overlay": {"kind": "stamp", "text": "12:00 AM", "sub": "DAYS LEFT"},
              "notes": "The zero flickers... and spins up to a huge number. Leo breathes out."},
             stamp="12:00 AM", tier="micro", music="hit", amb="night_sea"),
        beat("twist", "Zero was never a warning. It was a push.",
             {"env": "coast", "time": "night", "camera": "pull_out", "hero": {"action": "slump"}, "counts": {"hero": 21344},
              "notes": "Pull out: Leo alone on the beach under his new number."},
             stamp="12:00 AM", tier="societal", amb="night_sea"),
        beat("twist", "Every zero before him died running from it.",
             {"env": "town", "time": "night", "camera": "wide", "crowd": {"count": 40, "behaviour": "scatter"},
              "counts": {"crowd": "random"}, "notes": "A street in panic, people running in every direction."},
             stamp="12:00 AM", tier="societal", music="build"),
        beat("twist", "Across town, the girl who ran from him hits zero.",
             {"env": "town", "time": "night", "camera": "push_in", "cast": ["girl"], "focus": "girl", "acts": {"girl": "cover_mouth"},
              "crowd": {"count": 30, "behaviour": "turn"}, "counts": {"girl": "drop", "crowd": "random"},
              "notes": "The girl from the promenade, frozen in the street, as her number ticks down to a red 0 and everyone turns to her."},
             stamp="12:00 AM", tier="micro", music="hit", sfx="crowd_gasp"),
        beat("ending", ending_vo,
             {"env": "town", "time": "night", "camera": "close", "cast": ["girl"], "focus": "girl", "acts": {"girl": "freeze"},
              "crowd": {"count": 30, "behaviour": "scatter"}, "counts": {"girl": "zero", "crowd": "random"},
              "notes": "Close on her, the red 0 pulsing, the crowd starting to run.", **({"overlay": ending_overlay} if ending_overlay else {})}),
        beat("ending", "Reality... rewritten.",
             {"env": "promenade", "time": "dusk", "camera": "pull_out", "crowd": {"count": 50, "behaviour": "walk"}, "counts": {"crowd": "random"},
              "overlay": {"kind": "logo", "text": "REALITY, REWRITTEN"}, "notes": "The promenade at dusk, a sea of floating numbers."},
             amb="none"),
    ]


def script(id_, ending_type, ending_vo, ending_overlay=None):
    return {
        "id": id_, "concept": 31, "series": "alternate_realities", "pillar": "alternate_realities", "trial": False,
        "titles": ["What If Everyone Could See How Many Days You Have Left?", "His Number Hit Zero. So He Did the One Thing Nobody Tries.",
                   "Nobody Survives a Zero"],
        "cover_text": "HIS NUMBER HIT ZERO",
        "description": "In Leo's world everyone can see how many days you have left, except you. Today, his number hit zero.\n\nA work of fiction.",
        "ending_type": ending_type, "cast": CAST, "beats": beats(ending_vo, ending_overlay),
    }


id_ = "pilot02-zero"
(ROOT / id_).mkdir(exist_ok=True)
(ROOT / id_ / "script.json").write_text(json.dumps(script(id_, "lingering_question", "So... would you run?"), indent=2, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
print("wrote", id_)
