"""pilot02 'Out Loud' (concept 8): everyone's inner voice is audible. One job interview, in real time."""
import json
from pathlib import Path

ROOT = Path("/home/user/shorts-engine/videos")
CAST = [
    {"id": "narrator", "voice": "narrator"},
    {"id": "hero", "voice": "female_2", "model": 4},          # Nia, the candidate
    {"id": "interviewer", "voice": "leader_1", "model": 9},   # calm, blank, perfect suit
    {"id": "dater_m", "voice": "male_2", "model": 1},
]
OFFICE = {"env": "office", "time": "day"}


def beat(section, vo, shot, **kw):
    return {"t": [0, 0], "section": section, "vo": vo, "shot": shot, **kw}


def think(who, text, **kw):
    return {"who": who, "text": text, "think": True, **kw}


def beats(ending_vo, ending_overlay):
    return [
        beat("hook", "", {**OFFICE, "camera": "close", "hero": {"action": "sit"}, "focus": "hero",
                          "notes": "A job interview. Nia smiles and answers politely, and then her thought plays out loud for the whole room in a lilac thought bubble."},
             say=[{"who": "hero", "text": "I love logistics."}, think("hero", "I need rent money.")]),
        beat("premise", "In Nia's world, your thoughts come out loud.",
             {**OFFICE, "camera": "push_in", "hero": {"action": "sit"}, "focus": "hero",
              "notes": "Push in on Nia, mortified. The interviewer writes something down."}, tier="micro"),
        beat("premise", "First dates last four minutes.",
             {"env": "promenade", "time": "golden", "camera": "push_in", "hero": {"action": "idle"}, "cast": ["dater_m"],
              "crowd": {"count": 10, "behaviour": "walk"},
              "notes": "Nia's last first date. She compliments him; her thought does the real talking. He is already walking off."},
             tier="niche",
             say=[{"who": "hero", "text": "You look like your photos!"}, think("hero", "From 2015.")]),
        beat("timeline", "",
             {**OFFICE, "camera": "push_in", "hero": {"action": "sit"}, "overlay": {"kind": "stamp", "text": "9:03 AM", "sub": "THE INTERVIEW"},
              "notes": "Back in the interview."},
             stamp="9:03 AM", tier="micro",
             say=[{"who": "interviewer", "text": "Biggest weakness?"}, {"who": "hero", "text": "I work too hard."},
                  think("hero", "I've been fired six times.")]),
        beat("timeline", "Forty-one interviews, blown. One more and she loses her flat.",
             {**OFFICE, "camera": "low", "hero": {"action": "sit"}, "focus": "hero", "notes": "Low on Nia, bracing for the rejection."},
             stamp="9:03 AM", tier="niche", music="build"),
        beat("timeline", "But this interviewer is different.",
             {**OFFICE, "camera": "push_in", "hero": {"action": "sit"}, "focus": "interviewer",
              "overlay": {"kind": "stamp", "text": "9:05 AM", "sub": "THE INTERVIEW"},
              "notes": "Push in on the man in the perfect suit. Calm. Blank."},
             stamp="9:05 AM", tier="micro"),
        beat("timeline", "",
             {**OFFICE, "camera": "close", "hero": {"action": "sit"}, "focus": "interviewer",
              "notes": "He speaks. Then nothing: no thought bubble, no inner voice. Nia's own thought fills the silence."},
             stamp="9:05 AM", tier="micro", music="drop",
             say=[{"who": "interviewer", "text": "Tell me about yourself."}, think("hero", "Why can't I hear him?", hold=0.8)]),
        beat("twist", "He doesn't have an inner voice. Not one thought anyone can hear.",
             {**OFFICE, "camera": "close", "hero": {"action": "sit"}, "focus": "interviewer",
              "overlay": {"kind": "stamp", "text": "9:06 AM", "sub": "THE INTERVIEW"},
              "notes": "Close on his unreadable face."},
             stamp="9:06 AM", tier="micro", music="thin"),
        beat("twist", "People like him run everything now.",
             {"env": "town", "time": "dusk", "camera": "orbit", "crowd": {"count": 50, "behaviour": "silent"},
              "notes": "A city street where everyone stands perfectly still and silent: the quiet ones."},
             tier="societal", music="build"),
        beat("twist", "Banks. Courts. Governments. Nobody knows what they're thinking.",
             {"env": "stage", "time": "night", "camera": "close", "crowd": {"count": 60, "behaviour": "silent"}, "cast": ["interviewer"], "focus": "interviewer",
              "acts": {"interviewer": "idle"}, "notes": "A vast hall, a silent audience, a blank man at the podium."},
             tier="societal", music="build"),
        beat("twist", "",
             {**OFFICE, "camera": "push_in", "hero": {"action": "sit"}, "focus": "hero",
              "notes": "He slides a contract across. Nia's thought starts, and she swallows it."},
             stamp="9:06 AM", tier="micro",
             say=[{"who": "interviewer", "text": "We only hire people who think quietly."}, think("hero", "How do you think quiet-"),
                  {"who": "hero", "text": "I'll take it.", "hold": 1.0}]),
        beat("twist", "Nia got the job. Nobody has heard her think since.",
             {**OFFICE, "camera": "pull_out", "hero": {"action": "sit"}, "overlay": {"kind": "stamp", "text": "9:07 AM", "sub": "HIRED"},
              "notes": "Pull out on two silent people across a desk."},
             stamp="9:07 AM", tier="micro", music="hit"),
        beat("ending", ending_vo,
             {**OFFICE, "camera": "close", "hero": {"action": "sit"}, "focus": "hero", "notes": "Close on Nia: no bubble, no sound. Hold.",
              **({"overlay": ending_overlay} if ending_overlay else {})}),
        beat("ending", "Reality... rewritten.",
             {"env": "town", "time": "dusk", "camera": "pull_out", "crowd": {"count": 50, "behaviour": "silent"},
              "overlay": {"kind": "logo", "text": "REALITY, REWRITTEN"}, "notes": "The silent street."}, amb="none"),
    ]


def script(id_, ending_type, ending_vo, ending_overlay=None):
    return {
        "id": id_, "concept": 8, "series": "rewired", "pillar": "consciousness", "trial": False,
        "titles": ["What If Everyone Could Hear Your Thoughts?", "She Got the Job. She Hasn't Had a Thought Since.", "The Interviewer Had No Inner Voice"],
        "cover_text": "THOUGHTS OUT LOUD",
        "description": "In Nia's world every thought comes out loud. Then she meets an interviewer with no inner voice at all.\n\nA work of fiction.",
        "ending_type": ending_type, "cast": CAST, "beats": beats(ending_vo, ending_overlay),
    }


id_ = "pilot02-out-loud"
(ROOT / id_).mkdir(exist_ok=True)
(ROOT / id_ / "script.json").write_text(json.dumps(script(id_, "lingering_question", "What would you stop thinking... to get what you want?"),
                                                   indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote", id_)
