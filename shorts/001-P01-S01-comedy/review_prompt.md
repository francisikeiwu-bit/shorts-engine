# Review Short 001-P01-S01-comedy

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/001-P01-S01-comedy/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern P01 (Over-explaining a simple "no"), scene S01 (Work), register **Absurd / Deadpan Comedy ("Look how ridiculous we are")**,
preset A (Text Autopsy), signature hook prop `mug` at stage "READ THE COMMENTS".

## Code-check report (layer 1)

```json
{
  "passed": true,
  "failures": [],
  "flags": [],
  "stats": {
    "duration_s": 84.0,
    "spoken_words": 210,
    "words_per_minute": 150
  }
}
```

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation. No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the comedy register (Wry, dry, self-deprecating. Zero gloom.).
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
  "id": "001-P01-S01-comedy",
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
  "id": "001-P01-S01-comedy",
  "brief": {
    "pattern": "P01",
    "scene": "S01",
    "register": "comedy",
    "preset": "A",
    "hook_category": "fourth_wall"
  },
  "titles": [
    "He Spent 25 Minutes Writing 'No' and Sent 'Sure!'",
    "The 7:48 PM Slack Message That Ate Dinner",
    "Why Your 'No' Keeps Turning Into an Essay"
  ],
  "cover_text": "The 25-Minute No",
  "description": "A 7:48 PM \"super quick favour\" and the 25-minute reply it caused.\n\nThis video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.\n\nMade with AI voices and animation. All characters and scenarios are fictional.",
  "comment_question": "Who made Thursday a problem: Dev or Priya?",
  "field_note": "The next time you say no this week, send one sentence with no backstory, like \"Can't tonight, happy to look first thing tomorrow.\" Count the seconds until they reply and notice whether anything bad actually happens.",
  "worksheet": {
    "pattern_recap": "The longer the no, the more it sounds like a maybe. The essay is an old habit trying to keep everyone calm.",
    "reflection_question": "Which day's one-sentence no felt easiest, and what was different about it?"
  },
  "cast": [
    {
      "id": "narrator",
      "voice": "narrator"
    },
    {
      "id": "dev",
      "name": "Dev",
      "voice": "male_1",
      "look": "late-20s, hoodie, tired eyes, expressive eyebrows"
    },
    {
      "id": "priya",
      "name": "Priya",
      "voice": "female_1",
      "look": "30s manager, cardigan, relaxed, phone in hand on a sofa"
    }
  ],
  "beats": [
    {
      "t": [
        0,
        4
      ],
      "part": "hook",
      "beat_type": "message_bubbles",
      "visual": "Phone fills the frame. Slack notification slides in at 7:48 PM from Priya, bubble bounces once.",
      "lines": [
        {
          "speaker": "priya",
          "text": "Hey, super quick favour before tomorrow morning?"
        }
      ],
      "caption": "super quick favour",
      "sfx": "slack knock"
    },
    {
      "t": [
        4,
        8
      ],
      "part": "hook",
      "beat_type": "character_action",
      "visual": "Dev at his kitchen table, fork frozen mid-air, steam still rising off the pasta. He hasn't touched the phone.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Dev has not opened the message. Dinner is already cancelled."
        }
      ],
      "caption": "dinner: cancelled",
      "sfx": "record scratch, soft"
    },
    {
      "t": [
        8,
        12.5
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Text Autopsy begins: Dev's reply box types itself, cursor blinking, the draft growing line by line.",
      "lines": [
        {
          "speaker": "dev",
          "text": "Hi! Totally happy to help, it's just that tonight I sort of—"
        }
      ],
      "caption": "Totally happy to help",
      "sfx": "keyboard clicks"
    },
    {
      "t": [
        12.5,
        17
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Split screen. Left panel labelled LITERAL TEXT: 'I'm busy.' Right panel labelled SUBTEXT HEARD: 'I am a bad person.' The right panel shakes slightly.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Literal text: I'm busy. What Dev hears: I am a bad person."
        }
      ],
      "caption": "HEARD: bad person",
      "sfx": ""
    },
    {
      "t": [
        17,
        21.5
      ],
      "part": "scene",
      "beat_type": "kinetic_text",
      "visual": "The draft balloons into a scrolling wall of text; the scrollbar shrinks to a sliver.",
      "lines": [
        {
          "speaker": "dev",
          "text": "...my cousin's flatmate's birthday, which I committed to in March, and I'd hate to—"
        }
      ],
      "caption": "committed to in March",
      "sfx": "paper rustle"
    },
    {
      "t": [
        21.5,
        26
      ],
      "part": "scene",
      "beat_type": "zoom",
      "visual": "Zoom into Dev's head: a tiny courtroom of Devs in wigs, a judge Dev bangs a gavel.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Inside, a full court is now in session. The charge: wanting to eat pasta."
        }
      ],
      "caption": "THE CHARGE: pasta",
      "sfx": "gavel"
    },
    {
      "t": [
        26,
        30.5
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "[SIGNATURE VISUAL HOOK] Back in the kitchen. Dev takes a long sip from his plain white mug, the front reading READ THE COMMENTS in big bold letters facing camera. He never looks at it.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Draft four is three paragraphs and includes a reference."
        }
      ],
      "caption": "draft four: has references",
      "sfx": "slurp"
    },
    {
      "t": [
        30.5,
        35
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Clock spins forward 25 minutes. Dev selects all, deletes, and sends a tiny bubble.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Twenty-five minutes later, he deletes everything:"
        },
        {
          "speaker": "dev",
          "text": "Sure! What do you need?"
        }
      ],
      "caption": "Sure! What do you need?",
      "sfx": "whoosh, send pop"
    },
    {
      "t": [
        35,
        39.5
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Priya's typing dots, then her reply lands instantly.",
      "lines": [
        {
          "speaker": "priya",
          "text": "Oh, no worries if you're busy! It can wait till Thursday."
        }
      ],
      "caption": "It can wait till Thursday",
      "sfx": "incoming pop"
    },
    {
      "t": [
        39.5,
        44
      ],
      "part": "scene",
      "beat_type": "camera_move",
      "visual": "Slow push in on Dev's face. The pasta in the foreground has visibly gone cold, steam gone.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "It could always wait till Thursday."
        }
      ],
      "caption": "",
      "sfx": ""
    },
    {
      "t": [
        44,
        48.5
      ],
      "part": "turn",
      "beat_type": "colour_shift",
      "visual": "Palette shifts from cool evening blue to warm faded sepia. A childhood dinner table appears.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Here's the thing. Over-explaining a no isn't a personality flaw."
        }
      ],
      "caption": "not a flaw",
      "sfx": "soft chime"
    },
    {
      "t": [
        48.5,
        53
      ],
      "part": "turn",
      "beat_type": "camera_move",
      "visual": "Small Dev at the table, eyes flicking between grown-ups' faces like a weather forecaster reading clouds.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "For a lot of people, it started somewhere where keeping everyone pleased kept things calm."
        }
      ],
      "caption": "keeping things calm",
      "sfx": ""
    },
    {
      "t": [
        53,
        57.5
      ],
      "part": "turn",
      "beat_type": "split_screen",
      "visual": "Back to the present, split screen: Priya on her sofa sending the message casually, then looking mildly surprised at 'Sure!'.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Meanwhile, Priya sent one casual message and accidentally got a yes she didn't need."
        }
      ],
      "caption": "a yes she didn't need",
      "sfx": ""
    },
    {
      "t": [
        57.5,
        62
      ],
      "part": "turn",
      "beat_type": "kinetic_text",
      "visual": "Text stacks up on screen: LONG EXCUSE = OPEN FOR NEGOTIATION, the last word wobbling.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "And the cost: the longer the excuse, the more it sounds open for negotiation."
        }
      ],
      "caption": "long excuse = negotiable",
      "sfx": ""
    },
    {
      "t": [
        62,
        66.5
      ],
      "part": "turn",
      "beat_type": "zoom",
      "visual": "Zoom into the sent 'Sure!' bubble until it fills the screen and cracks gently.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "The essay wasn't protecting Dev's evening. It was protecting an old rule."
        }
      ],
      "caption": "protecting an old rule",
      "sfx": "glass tink"
    },
    {
      "t": [
        66.5,
        71
      ],
      "part": "takeaway",
      "beat_type": "kinetic_text",
      "visual": "Clean title card slides in: 7-DAY FIELD NOTE, with a small notebook icon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So, one experiment for the next seven days."
        }
      ],
      "caption": "7-day field note",
      "sfx": "page flip"
    },
    {
      "t": [
        71,
        75.5
      ],
      "part": "takeaway",
      "beat_type": "message_bubbles",
      "visual": "A single short bubble types and sends: 'Can't tonight, happy to look first thing tomorrow.' A stopwatch starts beside it.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Next time you say no, send one sentence. No story. Then count the seconds."
        }
      ],
      "caption": "one sentence. no story.",
      "sfx": "stopwatch tick"
    },
    {
      "t": [
        75.5,
        80
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "Dev puts his phone face down and finally eats the pasta. Nothing explodes. A tiny 'nothing exploded' checkmark pops.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Notice whether anything actually explodes."
        }
      ],
      "caption": "nothing exploded",
      "sfx": "tiny ding"
    },
    {
      "t": [
        80,
        84
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "Final split: Dev on the left, Priya on the right, a big question mark between them.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Be honest: who made Thursday a problem, Dev or Priya?"
        }
      ],
      "caption": "Dev or Priya?",
      "sfx": ""
    }
  ],
  "signature_hook": {
    "prop": "mug",
    "stage_text": "READ THE COMMENTS",
    "beat": 6,
    "staging": "Mug in Dev's hand, lower-centre frame, text facing camera for the full 4.5 s beat, at least 1/6 of frame width."
  }
}
```
