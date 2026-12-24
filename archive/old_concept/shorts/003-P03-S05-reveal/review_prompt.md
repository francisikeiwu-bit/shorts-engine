# Review Short 003-P03-S05-reveal

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/003-P03-S05-reveal/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern P03 (Boom-bust sprint and crash), scene S05 (Ambition), register **Sharp "Aha" / Pattern Reveal ("Once you see it, you can't unsee it")**,
preset C (Timeline Reversal), signature hook prop `gerald` at stage "tiny sprout in a mug".

## Code-check report (layer 1)

```json
{
  "passed": true,
  "failures": [],
  "flags": [],
  "stats": {
    "duration_s": 75.5,
    "spoken_words": 197,
    "words_per_minute": 157
  }
}
```

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation. No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the reveal register (Curious, observant, slightly mind-bending. Intellectual fun.).
5. `preset_fit`: visually follows preset C (Starts at the awkward blow-up or ghosting, then rewinds 72 hours to find the tiny unvoiced moment that caused it.).
6. `visual_scriptability`: every beat changes the picture and could be animated as written.
7. `micro_shift`: ends with ONE concrete, observable 7-day experiment, not a platitude.
8. `no_expert_persona`: no narrator or character framed as a therapist, doctor, psychologist or coach giving advice.
9. `no_diagnosis`: no claim that anyone has a condition; observation, not diagnosis.
10. `no_invented_facts`: no statistics, studies or authority claims.
11. `satire_only`: any pop-psych buzzword is used as satire of the word or culture, never as a label on a character or as advice. Pass if none are used.
12. `hook_silent`: the signature hook is overt on screen and never mentioned or acknowledged in words.
13. `voice_fit`: wry, calm, concrete props, dry self-implicating humour, no moralising.
14. `originality`: distinct from these recent titles: (none yet)

## Output JSON

```json
{
  "id": "003-P03-S05-reveal",
  "verdict": "pass | fail",
  "criteria": {"concrete_entry": {"pass": true, "reason": "...", "quote": "..."}},
  "satire_uses": [{"word": "...", "quote": "...", "ok": true}],
  "rewrite_instructions": "Specific fixes if verdict is fail, else empty",
  "notes_for_francis": "Anything Francis should look at during approval"
}
```

`verdict` is "pass" only if every criterion passes.

## Script

```json
{
  "id": "003-P03-S05-reveal",
  "brief": {
    "pattern": "P03",
    "scene": "S05",
    "register": "reveal",
    "preset": "C",
    "hook_category": "series_gag"
  },
  "titles": [
    "Why You Crash the Moment Something Goes Well",
    "The Compliment That Cost Him His Whole Weekend",
    "He Got Praised on Thursday. By Sunday He Was Wrecked."
  ],
  "cover_text": "Praised Thursday. Wrecked Sunday.",
  "description": "A glowing Thursday compliment, a frantic weekend, and a Sunday crash. They're connected.\n\nThis video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.\n\nMade with AI voices and animation. All characters and scenarios are fictional.",
  "comment_question": "Be honest: was Lena's message a gift or a new deadline?",
  "field_note": "Once this week, set a timer for one work block and stop when it rings, even mid-slide. The next day, write two lines about how you feel in your body and mood, not about the work.",
  "worksheet": {
    "pattern_recap": "Good news can quietly raise the bar, so a win turns into a sprint, and the sprint turns into a crash. The crash isn't laziness, it's the bill.",
    "reflection_question": "On the day after your timer-capped block, what did you notice that a full sprint usually hides?"
  },
  "cast": [
    {
      "id": "narrator",
      "voice": "narrator"
    },
    {
      "id": "ade",
      "name": "Ade",
      "voice": "male_1",
      "look": "early 30s, round glasses, neat shirt that gets messier each beat"
    },
    {
      "id": "lena",
      "name": "Lena",
      "voice": "female_2",
      "look": "40s team lead, warm smile, headset around her neck"
    }
  ],
  "beats": [
    {
      "t": [
        0.0,
        4.0
      ],
      "part": "hook",
      "beat_type": "character_action",
      "visual": "Sunday, 4 PM. Ade face-down on the sofa, laptop shut, a show paused on the TV, phone buzzing unanswered on his chest.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Sunday, 4 PM. Ade can't answer a single text."
        }
      ],
      "caption": "Sunday, 4 PM",
      "sfx": "buzz, buzz"
    },
    {
      "t": [
        4.0,
        8.5
      ],
      "part": "hook",
      "beat_type": "kinetic_text",
      "visual": "The word DONE stamps across the frame, then slowly deflates like a balloon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Not sad. Not tired exactly. Just completely, mysteriously off."
        }
      ],
      "caption": "mysteriously off",
      "sfx": "deflate"
    },
    {
      "t": [
        8.5,
        13.0
      ],
      "part": "scene",
      "beat_type": "camera_move",
      "visual": "Timeline Reversal: the clock spins backwards to SATURDAY, 2 AM. Ade hunched over a laptop, rebuilding slides by lamplight.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Rewind. Saturday, 2 AM. Rebuilding a deck nobody asked him to rebuild."
        }
      ],
      "caption": "SATURDAY 2 AM",
      "sfx": "tape rewind"
    },
    {
      "t": [
        13.0,
        17.5
      ],
      "part": "scene",
      "beat_type": "camera_move",
      "visual": "[SIGNATURE VISUAL HOOK] Rewind again to FRIDAY. Ade at his desk with eleven browser tabs open. On the desk right beside his laptop, big in the foreground under its own tiny spotlight, a tiny sprout grows out of a mug, a little DO NOT DISTURB sign stuck in its soil. Nobody looks at it.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Friday. Eleven tabs open, all titled some version of 'what I got wrong.'"
        }
      ],
      "caption": "11 tabs: what I got wrong",
      "sfx": "tab clicks"
    },
    {
      "t": [
        17.5,
        22.5
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Rewind to THURSDAY, 4:52 PM. A message bubble from Lena slides in with a party emoji.",
      "lines": [
        {
          "speaker": "lena",
          "text": "This is genuinely brilliant. The exec team loved it."
        }
      ],
      "caption": "genuinely brilliant",
      "sfx": "incoming pop"
    },
    {
      "t": [
        22.5,
        27.0
      ],
      "part": "scene",
      "beat_type": "zoom",
      "visual": "Slow zoom on Ade's eyes reading the message. No smile. A new tab opens with a click.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "He reads it once. And within ninety seconds, he's opened a new tab."
        }
      ],
      "caption": "within ninety seconds",
      "sfx": "click"
    },
    {
      "t": [
        27.0,
        32.0
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Split screen: Lena happily closing her laptop and grabbing her coat; Ade leaning closer to his screen, hunting.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Lena logged off feeling great about her team. Ade logged on to find the catch."
        }
      ],
      "caption": "logged on to find the catch",
      "sfx": ""
    },
    {
      "t": [
        32.0,
        36.5
      ],
      "part": "turn",
      "beat_type": "kinetic_text",
      "visual": "Three words connect with drawn arrows: PRAISE → SPRINT → CRASH. The arrows pulse.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Once you see it, you can't unsee it. The crash didn't start Sunday."
        }
      ],
      "caption": "PRAISE → SPRINT → CRASH",
      "sfx": "whoosh"
    },
    {
      "t": [
        36.5,
        41.5
      ],
      "part": "turn",
      "beat_type": "kinetic_text",
      "visual": "The arrow loops back from CRASH to PRAISE, and a high-jump bar rises above the word PRAISE.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "It started the second something good happened, because good news raises the bar."
        }
      ],
      "caption": "good news raises the bar",
      "sfx": ""
    },
    {
      "t": [
        41.5,
        47.0
      ],
      "part": "turn",
      "beat_type": "colour_shift",
      "visual": "Palette shifts to warm sepia: a school report card with a gold star, and a hand drawing an even higher star above it.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "For a lot of people, being great once just meant being expected to be great forever."
        }
      ],
      "caption": "great forever",
      "sfx": "soft chime"
    },
    {
      "t": [
        47.0,
        52.0
      ],
      "part": "turn",
      "beat_type": "camera_move",
      "visual": "Young Ade at a desk at dusk, lamp on, while other kids play outside the window.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So rest felt risky. Output bought a little relief. Stopping felt like falling behind."
        }
      ],
      "caption": "rest felt risky",
      "sfx": ""
    },
    {
      "t": [
        52.0,
        57.0
      ],
      "part": "turn",
      "beat_type": "character_action",
      "visual": "Back to present-day Sunday: Ade on the sofa, an invoice slides under the door stamped THE BILL.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "The sprint protected him. The crash is the bill. Sunday is just when it arrives."
        }
      ],
      "caption": "the crash is the bill",
      "sfx": "paper slide"
    },
    {
      "t": [
        57.0,
        61.0
      ],
      "part": "takeaway",
      "beat_type": "kinetic_text",
      "visual": "Title card slides in: 7-DAY FIELD NOTE, with a small notebook icon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "One experiment for the next seven days."
        }
      ],
      "caption": "7-day field note",
      "sfx": "page flip"
    },
    {
      "t": [
        61.0,
        66.0
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "A kitchen timer on Ade's desk rings; he lifts his hands off the keyboard mid-slide, the half-finished slide glowing calmly.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Set a timer for one work block. When it rings, stop. Even mid-slide."
        }
      ],
      "caption": "when it rings, stop",
      "sfx": "timer ring"
    },
    {
      "t": [
        66.0,
        71.0
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "Next morning, Ade fills in a small card: 'Day after: ____'. He looks almost rested.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Then write down how the next day feels. Not the work. You."
        }
      ],
      "caption": "not the work. you.",
      "sfx": "pencil scratch"
    },
    {
      "t": [
        71.0,
        75.5
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "Final split: Lena on the left, Ade on the right, a big question mark between them.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So be honest: was Lena's message a gift or a new deadline?"
        }
      ],
      "caption": "gift or deadline?",
      "sfx": ""
    }
  ],
  "signature_hook": {
    "prop": "gerald",
    "stage_text": "tiny sprout in a mug",
    "beat": 3,
    "staging": "Sprout-in-a-mug in the foreground beside the laptop, at least 1/5 of frame width, lit by its own tiny spotlight, DO NOT DISTURB sign readable, for the full 4.5 s beat."
  }
}
```
