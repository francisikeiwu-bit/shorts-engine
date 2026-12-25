"""Writes pilot02 'The Distance' (concept 21: you feel what the person beside you feels)."""
import json
from pathlib import Path

ROOT = Path("/home/user/shorts-engine/videos")
HOME = {"env": "dining", "time": "night"}
DAY = {"env": "dining", "time": "day"}
STAGE = {"env": "stage", "time": "night"}
CAST = [
    {"id": "narrator", "voice": "narrator"},
    {"id": "hero", "voice": "female_1", "model": 3},     # Maya
    {"id": "mum", "voice": "older_f", "model": 8},  # worried face: she is ill
    {"id": "dad", "voice": "male_2", "model": 1},
    {"id": "minister", "voice": "leader_1", "model": 9},
    {"id": "agent", "voice": "agent_1", "model": 9, "gear": "agent"},
    {"id": "lily", "voice": "kid_2", "model": 2},        # Maya's daughter
]
KID, TEEN = {"hero": "kid"}, {"hero": "teen"}
FAMILY7 = ["dad", "hero", None, "mum"]
MUM_ILL = ["mum", "hero", None, None]       # Dad gone: Maya beside Mum every night
AFTER = [None, "hero", None, None]
MAYA34 = [None, "hero", None, "lily"]       # Maya at 34, her daughter at the far side


def beat(section, vo, shot, **kw):
    return {"t": [0, 0], "section": section, "vo": vo, "shot": shot, **kw}


def beats(ending_vo, ending_overlay):
    return [
        beat("hook", "", {**HOME, "camera": "close", "hero": {"action": "sit"}, "seats": FAMILY7, "ages": KID, "focus": "dad",
                          "acts": {"dad": "sit_shock"},
                          "notes": "Family dinner. Dad slices bread and cuts his finger. He yells, and at the same instant Mum and seven-year-old Maya yell too, clutching their own hands."},
             say=[{"who": "dad", "text": "Ow!"}, {"who": "mum", "text": "Ow!"}, {"who": "hero", "voice": "kid_1", "text": "Ow!"}],
             sfx="crowd_gasp"),
        beat("premise", "In Maya's world, you feel whatever the person next to you feels.",
             {**HOME, "camera": "push_in", "hero": {"action": "sit_cover"}, "seats": FAMILY7, "ages": KID,
              "acts": {"mum": "sit_cover", "dad": "sit_shock"}, "overlay": {"kind": "stamp", "text": "AGE 7", "sub": "DINNER"},
              "notes": "All three of them nursing the same invisible cut."},
             stamp="AGE 7", tier="micro"),
        beat("premise", "Every cut. Every heartbreak. So people keep their distance.",
             {"env": "town", "time": "day", "camera": "orbit", "crowd": {"count": 45, "behaviour": "apart"},
              "notes": "A busy street where everyone walks a careful arm's length from everyone else. Nobody touches."}),
        beat("timeline", "When Mum got sick, nobody would come near her. Not even the doctors.",
             {**HOME, "camera": "close", "hero": {"action": "sit"}, "seats": MUM_ILL, "ages": KID, "acts": {"mum": "sit_sad"}, "focus": "mum",
              "overlay": {"kind": "stamp", "text": "AGE 9", "sub": "THE DIAGNOSIS"},
              "notes": "Dad's chair is empty now. Mum hunched over the table, Maya beside her."},
             stamp="AGE 9", tier="niche", music="thin", amb="dinner_tense"),
        beat("timeline", "Maya sat beside her anyway. Every night. She felt all of it.",
             {**HOME, "camera": "push_in", "hero": {"action": "sit_sad"}, "seats": MUM_ILL, "ages": TEEN, "acts": {"mum": "sit_sad"},
              "notes": "Years pass in one push-in: the girl becomes a teenager, still in the same seat, bent with the same pain as her mother."},
             stamp="AGE 9", tier="micro", music="build", amb="dinner_tense"),
        beat("timeline", "Then a minister made the country a promise.",
             {**STAGE, "camera": "low", "crowd": {"count": 60, "behaviour": "freeze"}, "hero": {"action": "sit"}, "ages": TEEN,
              "cast": ["minister"], "focus": "minister", "acts": {"minister": "point"},
              "overlay": {"kind": "stamp", "text": "AGE 17", "sub": "THE DISTANCE"},
              "notes": "A packed hall. The minister at the podium."},
             stamp="AGE 17", tier="societal", music="build"),
        beat("timeline", "",
             {**STAGE, "camera": "close", "crowd": {"count": 60, "behaviour": "freeze"}, "cast": ["minister"], "focus": "minister",
              "acts": {"minister": "point"}, "notes": "Close on him as he says it, calm and certain."},
             stamp="AGE 17", tier="societal", music="drop", amb="hall_hush",
             say=[{"who": "minister", "text": "The sick will go somewhere far away. You will never have to feel them again.", "hold": 0.4}]),
        beat("timeline", "The whole country cheered.",
             {**STAGE, "camera": "pull_out", "crowd": {"count": 60, "behaviour": "cheer"}, "hero": {"action": "sit_sad"}, "ages": TEEN,
              "cast": ["minister"], "focus": "hero", "acts": {"minister": "wave"},
              "notes": "The hall on its feet. Teenage Maya in the front row, the only one not cheering."},
             stamp="AGE 17", tier="societal", music="hit", sfx="crowd_cheer"),
        beat("timeline", "",
             {**HOME, "camera": "close", "hero": {"action": "sit_shock"}, "seats": MUM_ILL, "ages": TEEN, "standing": ["agent"], "focus": "mum",
              "acts": {"mum": "sit_sad"},
              "notes": "Home. An agent in black stands at the end of the table. Mum doesn't fight."},
             stamp="AGE 17", tier="micro", amb="dinner_tense",
             say=[{"who": "agent", "text": "It's time."}, {"who": "mum", "text": "Don't follow me, Maya.", "hold": 0.3}]),
        beat("timeline", "For the first time in years, nothing hurt.",
             {**HOME, "camera": "pull_out", "hero": {"action": "sit_sad"}, "seats": AFTER, "ages": TEEN,
              "notes": "The same table. Mum's chair is empty. Maya alone."},
             stamp="AGE 17", tier="micro", music="thin", amb="dinner_tense", sfx="boots_door"),
        beat("twist", "Seventeen years later, Maya feels it too.",
             {**DAY, "camera": "wide", "hero": {"action": "sit_sad"}, "seats": MAYA34, "ages": {"lily": "kid"}, "acts": {"lily": "sit"},
              "overlay": {"kind": "stamp", "text": "AGE 34", "sub": "THE DIAGNOSIS"},
              "notes": "The same room, years on. Maya, grown up and ill, at her mother's old table. Her little daughter Lily at the far end."},
             stamp="AGE 34", tier="micro", music="build"),
        beat("twist", "",
             {**DAY, "camera": "close", "hero": {"action": "sit"}, "seats": MAYA34, "ages": {"lily": "kid"}, "focus": "hero",
              "acts": {"lily": "sit_cheer"},
              "notes": "Lily wants to come and sit by her mum. Maya keeps her away, smiling hard."},
             stamp="AGE 34", tier="micro", music="drop",
             say=[{"who": "lily", "text": "Mummy, can I sit next to you?"}, {"who": "hero", "text": "Not today, sweetheart.", "hold": 0.8}],
             sfx="door_knock", sfx_at="end"),
        beat("twist", "",
             {**DAY, "camera": "close", "hero": {"action": "sit"}, "seats": MAYA34, "ages": {"lily": "kid"}, "standing": ["agent"], "focus": "hero",
              "acts": {"lily": "sit_shock"},
              "notes": "The agent at the end of the table. Lily stares at him, then at her mum."},
             stamp="AGE 34", tier="micro", music="thin",
             say=[{"who": "agent", "text": "You called us?"}, {"who": "hero", "text": "I'm ready.", "hold": 0.6}]),
        beat("twist", "She sat beside her mother for eight years.",
             {**DAY, "camera": "wide", "hero": {"action": "sit_sad"}, "seats": MAYA34, "ages": {"lily": "kid"}, "standing": ["agent"],
              "acts": {"lily": "sit_sad"},
              "notes": "Wide: Maya, her daughter, the agent waiting. Nobody moves closer."},
             stamp="AGE 34", tier="micro", music="thin"),
        beat("twist", "Nobody will sit beside her.",
             {**DAY, "camera": "push_in", "hero": {"action": "sit_sad"}, "seats": MAYA34, "ages": {"lily": "kid"}, "focus": "hero",
              "acts": {"lily": "sit_sad"}, "notes": "Push in on Maya, alone with it."},
             stamp="AGE 34", tier="micro", music="hit"),
        beat("ending", ending_vo,
             {**DAY, "camera": "push_in", "hero": {"action": "sit_sad"}, "seats": MAYA34, "ages": {"lily": "kid"}, "focus": "hero",
              "acts": {"lily": "sit_sad"}, "notes": "Push in on Maya, her daughter out of reach at the end of the table. Hold.",
              **({"overlay": ending_overlay} if ending_overlay else {})}),
        beat("ending", "Reality... rewritten.",
             {"env": "town", "time": "dusk", "camera": "pull_out", "crowd": {"count": 50, "behaviour": "apart"},
              "overlay": {"kind": "logo", "text": "REALITY, REWRITTEN"}, "notes": "Wide street at dusk, everyone an arm's length apart."},
             amb="none"),
    ]


def script(id_, ending_type, ending_vo, ending_overlay=None):
    return {
        "id": id_, "concept": 21, "series": "day1_year1", "pillar": "being_human", "trial": False,
        "titles": ["What If You Felt Everything the Person Next to You Feels?", "She Felt All of Her Mum's Pain. Then the Government Stepped In.",
                   "Nobody Will Sit Beside Her"],
        "cover_text": "YOU FEEL THEIR PAIN",
        "description": "In Maya's world you feel whatever the person beside you feels. So what happens to the people who are in pain?\n\nA work of fiction.",
        "ending_type": ending_type, "cast": CAST, "beats": beats(ending_vo, ending_overlay),
    }


id_ = "pilot02-the-distance"
(ROOT / id_).mkdir(exist_ok=True)
(ROOT / id_ / "script.json").write_text(json.dumps(script(id_, "lingering_question", "Would you sit beside them... if you had to feel it?"),
                                                   indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", id_)
