# Review Short 004-P04-S04-relief

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/004-P04-S04-relief/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern P04 (Pre-emptive cynicism, expecting betrayal), scene S04 (Family), register **Quiet Relief / Optimistic Reframe ("You're not broken")**,
preset A (Text Autopsy), signature hook prop `trophy` at stage "2ND PLACE AT SAYING NO".

## Code-check report (layer 1)

```json
{
  "passed": true,
  "failures": [],
  "flags": [],
  "stats": {
    "duration_s": 79.5,
    "spoken_words": 197,
    "words_per_minute": 149
  }
}
```

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation. No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the relief register (Warm, grounding, genuinely hopeful, without forced positivity.).
5. `preset_fit`: visually follows preset A (Opens on an animated message thread; pauses and rewinds key lines with side-by-side "Literal Text" vs "Subtext Heard".).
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
  "id": "004-P04-S04-relief",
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
  "id": "004-P04-S04-relief",
  "brief": {
    "pattern": "P04",
    "scene": "S04",
    "register": "relief",
    "preset": "A",
    "hook_category": "environment_flip"
  },
  "titles": [
    "The Text From Mum She Almost Answered Wrong",
    "What If 'Are You Eating?' Means Something Else?",
    "She Didn't Snap This Time. Nothing Exploded."
  ],
  "cover_text": "Dig or Love?",
  "description": "A text from Mum, a reply already half-typed, and the one-second pause that changed it.\n\nThis video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.\n\nMade with AI voices and animation. All characters and scenarios are fictional.",
  "comment_question": "Was Mum's text a dig, or just a clumsy way of saying I love you?",
  "field_note": "Once this week, when you're sure you know why someone said something, pause before replying and write down one neutral alternative explanation. Reply as if that one might be true, and note what happens.",
  "worksheet": {
    "pattern_recap": "Expecting the worst once softened the blow when promises broke. Now it can turn kind messages into attacks before they finish loading.",
    "reflection_question": "When you tested a neutral reading, what actually happened next?"
  },
  "cast": [
    {
      "id": "narrator",
      "voice": "narrator"
    },
    {
      "id": "zara",
      "name": "Zara",
      "voice": "female_1",
      "look": "31, hoop earrings, big headphones around neck, sharp eyeliner"
    },
    {
      "id": "mum",
      "name": "Mum",
      "voice": "female_2",
      "look": "60s, reading glasses on a chain, cosy jumper"
    }
  ],
  "beats": [
    {
      "t": [
        0.0,
        4.5
      ],
      "part": "hook",
      "beat_type": "message_bubbles",
      "visual": "Sunday evening. A message from Mum pops onto Zara's screen with a heart emoji.",
      "lines": [
        {
          "speaker": "mum",
          "text": "You looked tired on the call. Are you sure you're eating properly?"
        }
      ],
      "caption": "are you eating properly?",
      "sfx": "incoming pop"
    },
    {
      "t": [
        4.5,
        8.5
      ],
      "part": "hook",
      "beat_type": "character_action",
      "visual": "Zara's thumbs are already flying, jaw set, eyes narrowed.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Zara's thumbs are already halfway to a reply."
        }
      ],
      "caption": "halfway to a reply",
      "sfx": "fast typing"
    },
    {
      "t": [
        8.5,
        13.0
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Text Autopsy: her draft appears in the reply box, letter by letter.",
      "lines": [
        {
          "speaker": "zara",
          "text": "I'm thirty-one, Mum. I can feed myself."
        }
      ],
      "caption": "I can feed myself",
      "sfx": ""
    },
    {
      "t": [
        13.0,
        18.0
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Split screen. Left panel LITERAL TEXT: 'Are you eating properly?' Right panel SUBTEXT HEARD: 'You're failing at being an adult.' The right panel glows red.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Literal text: are you eating? Subtext Zara hears: you're still failing at being an adult."
        }
      ],
      "caption": "HEARD: failing at adulthood",
      "sfx": ""
    },
    {
      "t": [
        18.0,
        22.5
      ],
      "part": "scene",
      "beat_type": "kinetic_text",
      "visual": "A big pause symbol freezes the scene. The draft hangs, cursor blinking.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Usually this is where she sends it, then goes quiet for a week."
        }
      ],
      "caption": "quiet for a week",
      "sfx": "pause click"
    },
    {
      "t": [
        22.5,
        27.5
      ],
      "part": "scene",
      "beat_type": "camera_move",
      "visual": "[SIGNATURE VISUAL HOOK] The camera drifts across Zara's desk past a small glowing trophy, its engraved plate reading 2ND PLACE AT SAYING NO in big clear letters, and lands on her hesitating thumb. Nobody looks at the trophy.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "But tonight, she does something tiny. She stops typing."
        }
      ],
      "caption": "she stops typing",
      "sfx": ""
    },
    {
      "t": [
        27.5,
        32.5
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "The text rewinds. Side by side: MY READ ('dig') and ONE OTHER READ ('I miss you, I worry'). The second panel slowly lights up.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "And she tries one other reading. What if it just means: I miss you, I worry?"
        }
      ],
      "caption": "I miss you, I worry",
      "sfx": "soft whoosh"
    },
    {
      "t": [
        32.5,
        37.0
      ],
      "part": "turn",
      "beat_type": "colour_shift",
      "visual": "Palette shifts to warm sepia: teenage Zara by a window, watching a driveway that stays empty.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Expecting the worst used to make sense. If promises broke, it hurt less."
        }
      ],
      "caption": "it hurt less",
      "sfx": "soft chime"
    },
    {
      "t": [
        37.0,
        42.0
      ],
      "part": "turn",
      "beat_type": "camera_move",
      "visual": "Teen Zara pulls her hood up; the hood becomes a stylised suit of cardboard armour.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Bracing for the jab felt smarter than being caught off guard."
        }
      ],
      "caption": "bracing for the jab",
      "sfx": ""
    },
    {
      "t": [
        42.0,
        47.0
      ],
      "part": "turn",
      "beat_type": "split_screen",
      "visual": "Present day: Mum alone at her kitchen table holding her phone; Zara on her sofa holding hers.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "The cost: Mum has to audition for trust every Sunday, and the kind version never lands."
        }
      ],
      "caption": "audition for trust",
      "sfx": ""
    },
    {
      "t": [
        47.0,
        52.0
      ],
      "part": "turn",
      "beat_type": "message_bubbles",
      "visual": "Zara deletes the draft and types a new one. It sends with a gentle pop.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So she sends this instead."
        },
        {
          "speaker": "zara",
          "text": "Bit tired, yeah. Had pasta. You okay?"
        }
      ],
      "caption": "Had pasta. You okay?",
      "sfx": "send pop"
    },
    {
      "t": [
        52.0,
        56.5
      ],
      "part": "turn",
      "beat_type": "message_bubbles",
      "visual": "Three dots, then Mum's reply with a little kiss.",
      "lines": [
        {
          "speaker": "mum",
          "text": "Good! I'm fine. Just missed your face."
        }
      ],
      "caption": "just missed your face",
      "sfx": "incoming pop"
    },
    {
      "t": [
        56.5,
        61.0
      ],
      "part": "turn",
      "beat_type": "character_action",
      "visual": "Zara exhales. The room stays perfectly calm. A tiny confetti puff pops beside her.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Nothing exploded. No lecture. Just a mum who missed her."
        }
      ],
      "caption": "nothing exploded",
      "sfx": "tiny confetti"
    },
    {
      "t": [
        61.0,
        65.0
      ],
      "part": "takeaway",
      "beat_type": "kinetic_text",
      "visual": "Title card slides in: 7-DAY FIELD NOTE, with a small notebook icon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So here's one thing to try this week."
        }
      ],
      "caption": "7-day field note",
      "sfx": "page flip"
    },
    {
      "t": [
        65.0,
        70.5
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "A note card with two columns: MY READ and ONE OTHER READ, the second being filled in by hand.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Catch one moment where you're sure you know someone's motive. Then write down one neutral alternative."
        }
      ],
      "caption": "one neutral alternative",
      "sfx": "pencil scratch"
    },
    {
      "t": [
        70.5,
        75.0
      ],
      "part": "takeaway",
      "beat_type": "kinetic_text",
      "visual": "The words TEST IT ONCE stamp onto the card.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "You don't have to believe it. Just test it once."
        }
      ],
      "caption": "test it once",
      "sfx": "stamp"
    },
    {
      "t": [
        75.0,
        79.5
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "Final split: Mum on the left, Zara on the right, a big question mark between them.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Was Mum's text a dig, or just bad at saying I love you?"
        }
      ],
      "caption": "dig or love?",
      "sfx": ""
    }
  ],
  "signature_hook": {
    "prop": "trophy",
    "stage_text": "2ND PLACE AT SAYING NO",
    "beat": 5,
    "staging": "Trophy on the desk, centre-left, plate square to camera during the drift, readable for at least 3 s of the 5 s beat."
  }
}
```
