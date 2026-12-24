# Review Short 002-P02-S02-tension

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/002-P02-S02-tension/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern P02 (Withdrawing right after closeness), scene S02 (Dating), register **Tension ("Wait, who was wrong?")**,
preset B (Two-POV Split), signature hook prop `bookshelf` at stage "How to Argue in the Shower".

## Code-check report (layer 1)

```json
{
  "passed": true,
  "failures": [],
  "flags": [],
  "stats": {
    "duration_s": 80.0,
    "spoken_words": 206,
    "words_per_minute": 154
  }
}
```

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation. No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the tension register (Sharp, grounded, mildly uncomfortable. Classic social friction.).
5. `preset_fit`: visually follows preset B (Plays the same short interaction twice: first from Person A's internal monologue, then from Person B's.).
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
  "id": "002-P02-S02-tension",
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
  "id": "002-P02-S02-tension",
  "brief": {
    "pattern": "P02",
    "scene": "S02",
    "register": "tension",
    "preset": "B",
    "hook_category": "poster"
  },
  "titles": [
    "She Said 'I Like You.' He Replied 14 Hours Later.",
    "Why a Nice Text Can Feel Like a Trap",
    "The Joke That Means 'Please Don't Get Closer'"
  ],
  "cover_text": "14 Hours Later",
  "description": "Three great dates, one sincere text, and a reply that took fourteen hours.\n\nThis video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.\n\nMade with AI voices and animation. All characters and scenarios are fictional.",
  "comment_question": "Too much too soon, or not enough, too late?",
  "field_note": "This week, the next time you feel the urge to pull away right after a nice moment, name the urge to yourself silently and stay in the room or chat for ten extra minutes without shutting down. Note what happens.",
  "worksheet": {
    "pattern_recap": "Pulling away right after closeness can be an old safety setting, not a lack of feeling. The cost is that nice moments get shorter for everyone involved.",
    "reflection_question": "Which of your ten extra minutes felt hardest, and what were you afraid would happen?"
  },
  "cast": [
    {
      "id": "narrator",
      "voice": "narrator"
    },
    {
      "id": "maya",
      "name": "Maya",
      "voice": "female_1",
      "look": "late-20s, curly hair, oversized cardigan, expressive face"
    },
    {
      "id": "sam",
      "name": "Sam",
      "voice": "male_1",
      "look": "30, beanie, calm face that hides a lot"
    }
  ],
  "beats": [
    {
      "t": [
        0.0,
        4.0
      ],
      "part": "hook",
      "beat_type": "message_bubbles",
      "visual": "Maya's phone, late evening. She types and sends a bubble, which pops with a soft glow.",
      "lines": [
        {
          "speaker": "maya",
          "text": "I really like spending time with you."
        }
      ],
      "caption": "I really like spending time with you",
      "sfx": "send pop"
    },
    {
      "t": [
        4.0,
        8.5
      ],
      "part": "hook",
      "beat_type": "message_bubbles",
      "visual": "'Read 10:14 PM' appears. A clock races through the night. A reply finally lands at 12:20 PM the next day.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Fourteen hours later, Sam replies."
        },
        {
          "speaker": "sam",
          "text": "Who let you be this sincere on a Tuesday?"
        }
      ],
      "caption": "14 hours later",
      "sfx": "clock whir, pop"
    },
    {
      "t": [
        8.5,
        12.5
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Screen splits; the left half brightens with a title card: TAKE ONE: MAYA.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Take one. Maya's side."
        }
      ],
      "caption": "TAKE ONE: MAYA",
      "sfx": "whoosh"
    },
    {
      "t": [
        12.5,
        17.5
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "Maya on her bed, rereading her own text, slowly pulling a pillow over her face.",
      "lines": [
        {
          "speaker": "maya",
          "text": "Too much. That was too much. Three dates and I've basically proposed."
        }
      ],
      "caption": "basically proposed",
      "sfx": ""
    },
    {
      "t": [
        17.5,
        23.0
      ],
      "part": "scene",
      "beat_type": "message_bubbles",
      "visual": "Her screen-time counter climbs; the chat opens and closes again and again. At hour three a lone '?' bubble sends. Much later the joke arrives and a tiny door swings politely shut.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "She checks the chat forty times. At hour three, she sends a single question mark."
        }
      ],
      "caption": "hour three: '?'",
      "sfx": "door click"
    },
    {
      "t": [
        23.0,
        27.5
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Rewind effect scrubs the scene backwards. Title card: TAKE TWO: SAM.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Take two. Same text. Sam's side."
        }
      ],
      "caption": "TAKE TWO: SAM",
      "sfx": "tape rewind"
    },
    {
      "t": [
        27.5,
        32.5
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "[SIGNATURE VISUAL HOOK] Sam on his sofa as the phone lights up. In the foreground, a coffee-table book lies face up, its cover reading How to Argue in the Shower in big clear type. He never looks at it.",
      "lines": [
        {
          "speaker": "sam",
          "text": "She likes me. Great. Great. Why does the room feel smaller?"
        }
      ],
      "caption": "why does the room feel smaller?",
      "sfx": ""
    },
    {
      "t": [
        32.5,
        37.5
      ],
      "part": "scene",
      "beat_type": "camera_move",
      "visual": "The flat's walls slide inward a little, the ceiling lowers, the lamp light tightens around Sam.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Nothing was wrong. The date was lovely. And yet his chest says: exit, now."
        }
      ],
      "caption": "exit, now",
      "sfx": "low rumble"
    },
    {
      "t": [
        37.5,
        42.0
      ],
      "part": "scene",
      "beat_type": "kinetic_text",
      "visual": "Sam types 'I like you too', the words fade out letter by letter, replaced by the joke.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "He drafts 'I like you too.' Deletes it. Sends a joke instead."
        }
      ],
      "caption": "deletes it",
      "sfx": ""
    },
    {
      "t": [
        42.0,
        47.5
      ],
      "part": "turn",
      "beat_type": "colour_shift",
      "visual": "Palette shifts to warm faded sepia: a child's bedroom with a door that won't stay shut. A tiny scroll of small print unrolls beside it.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Here's the old logic. For some people, closeness used to come with a catch. Terms and conditions apply."
        }
      ],
      "caption": "terms and conditions apply",
      "sfx": "soft chime"
    },
    {
      "t": [
        47.5,
        52.5
      ],
      "part": "turn",
      "beat_type": "camera_move",
      "visual": "Young Sam reaches for a grown-up's hand; it pulls away, then a different grown-up crowds in too close. He steps back to the middle of the room.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Lean on someone, and they'd let you down, or take over. Distance was the safe setting."
        }
      ],
      "caption": "distance was the safe setting",
      "sfx": ""
    },
    {
      "t": [
        52.5,
        57.5
      ],
      "part": "turn",
      "beat_type": "split_screen",
      "visual": "Present day. Both phones side by side: Maya's screen glows red with 'rejected', Sam's glows green with 'safe'.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So Maya hears rejection. Sam feels relief. Both are protecting themselves from the same scary sentence."
        }
      ],
      "caption": "same scary sentence",
      "sfx": ""
    },
    {
      "t": [
        57.5,
        62.0
      ],
      "part": "turn",
      "beat_type": "zoom",
      "visual": "Zoom into Maya's original bubble until it fills the screen.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "The cost? The nicer the moment, the faster someone leaves. Both end up lonelier."
        }
      ],
      "caption": "both end up lonelier",
      "sfx": ""
    },
    {
      "t": [
        62.0,
        66.0
      ],
      "part": "takeaway",
      "beat_type": "kinetic_text",
      "visual": "Title card slides in: 7-DAY FIELD NOTE, with a small notebook icon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So, this week's experiment."
        }
      ],
      "caption": "7-day field note",
      "sfx": "page flip"
    },
    {
      "t": [
        66.0,
        71.0
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "Sam in the chat; a tiny EXIT sign flickers above his head. A ten-minute timer starts and he stays put.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Next time you feel the urge to pull away after a nice moment, stay ten more minutes."
        }
      ],
      "caption": "stay ten more minutes",
      "sfx": "timer tick"
    },
    {
      "t": [
        71.0,
        75.5
      ],
      "part": "takeaway",
      "beat_type": "message_bubbles",
      "visual": "Sam types a plain, warm reply and the EXIT sign quietly switches off.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Don't fix it. Don't explain it. Just notice the urge, and stay."
        }
      ],
      "caption": "notice it. stay.",
      "sfx": "soft click"
    },
    {
      "t": [
        75.5,
        80.0
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "Final split: Maya on the left, Sam on the right, a big question mark between them.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "So which was it: too much, too soon, or not enough, too late?"
        }
      ],
      "caption": "too soon or too late?",
      "sfx": ""
    }
  ],
  "signature_hook": {
    "prop": "bookshelf",
    "stage_text": "How to Argue in the Shower",
    "beat": 6,
    "staging": "Book on the coffee table, lower third, cover square to camera for the full 5 s beat, at least 1/5 of frame width."
  }
}
```
