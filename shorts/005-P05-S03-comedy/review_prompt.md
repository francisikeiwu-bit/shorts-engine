# Review Short 005-P05-S03-comedy

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/005-P05-S03-comedy/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern P05 (Taking over when someone struggles), scene S03 (Friendship), register **Absurd / Deadpan Comedy ("Look how ridiculous we are")**,
preset B (Two-POV Split), signature hook prop `bookshelf` at stage "Sounds Good! A Memoir".

## Code-check report (layer 1)

```json
{
  "passed": true,
  "failures": [],
  "flags": [],
  "stats": {
    "duration_s": 79.0,
    "spoken_words": 186,
    "words_per_minute": 141
  }
}
```

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation. No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the comedy register (Wry, dry, self-deprecating. Zero gloom.).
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
  "id": "005-P05-S03-comedy",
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
  "id": "005-P05-S03-comedy",
  "brief": {
    "pattern": "P05",
    "scene": "S03",
    "register": "comedy",
    "preset": "B",
    "hook_category": "poster"
  },
  "titles": [
    "She Can't Watch Anyone Split a Bill",
    "The Friend Who Always Pays (and Keeps Receipts)",
    "Why Watching Someone Struggle Feels Unbearable"
  ],
  "cover_text": "Just Let Him Split",
  "description": "One friend dividing up a bill slowly, one friend who physically cannot watch.\n\nThis video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.\n\nMade with AI voices and animation. All characters and scenarios are fictional.",
  "comment_question": "Who's the problem here: Kemi for paying, or Jo for letting her?",
  "field_note": "Once this week, when someone is slowly doing something you could do faster, let them finish without touching it, and count how long it actually took.",
  "worksheet": {
    "pattern_recap": "Jumping in to fix things can be an old role that once kept chaos down. Now it means carrying everyone's weight, and quietly keeping score.",
    "reflection_question": "How long did it actually take, and what did you feel while you waited?"
  },
  "cast": [
    {
      "id": "narrator",
      "voice": "narrator"
    },
    {
      "id": "kemi",
      "name": "Kemi",
      "voice": "female_1",
      "look": "late 20s, braids, blazer, posture of a project manager at all times"
    },
    {
      "id": "jo",
      "name": "Jo",
      "voice": "male_2",
      "look": "late 20s, mustard jumper, unbothered, squints at phone"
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
      "visual": "A restaurant table. The bill lands with a thud. Jo opens a bill-splitting app and squints.",
      "lines": [
        {
          "speaker": "jo",
          "text": "Okay, so who had the extra garlic bread?"
        }
      ],
      "caption": "who had the garlic bread?",
      "sfx": "thud"
    },
    {
      "t": [
        4.0,
        8.5
      ],
      "part": "hook",
      "beat_type": "character_action",
      "visual": "Kemi's hand twitches toward her card like a gunslinger at high noon.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Kemi has lasted eleven seconds. This is a personal best."
        }
      ],
      "caption": "11 seconds: personal best",
      "sfx": "western twang"
    },
    {
      "t": [
        8.5,
        12.5
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Screen splits; title card on the left: TAKE ONE: KEMI.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Take one. Inside Kemi's head."
        }
      ],
      "caption": "TAKE ONE: KEMI",
      "sfx": "whoosh"
    },
    {
      "t": [
        12.5,
        17.5
      ],
      "part": "scene",
      "beat_type": "zoom",
      "visual": "Zoom into Kemi's head: an emergency control room, red lights spinning, tiny Kemis running with clipboards.",
      "lines": [
        {
          "speaker": "kemi",
          "text": "He's doing maths. Out loud. In public. Someone has to stop this."
        }
      ],
      "caption": "someone has to stop this",
      "sfx": "alarm"
    },
    {
      "t": [
        17.5,
        22.0
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "Kemi slaps her card on the tray with a flourish.",
      "lines": [
        {
          "speaker": "kemi",
          "text": "Honestly, give it here, I'll just get it. Simpler."
        }
      ],
      "caption": "Simpler.",
      "sfx": "card slap"
    },
    {
      "t": [
        22.0,
        27.0
      ],
      "part": "scene",
      "beat_type": "kinetic_text",
      "visual": "A parchment ledger unrolls inside her head: 'Jo: 3 dinners. Priya: 1 brunch. Tom: 1 taxi (2019).'",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Then, silently, she opens the ledger. Tom still owes her a taxi from 2019."
        }
      ],
      "caption": "the ledger",
      "sfx": "scroll unroll"
    },
    {
      "t": [
        27.0,
        31.5
      ],
      "part": "scene",
      "beat_type": "split_screen",
      "visual": "Rewind effect. Title card: TAKE TWO: JO.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Take two. Same bill. Jo's side."
        }
      ],
      "caption": "TAKE TWO: JO",
      "sfx": "tape rewind"
    },
    {
      "t": [
        31.5,
        36.5
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "[SIGNATURE VISUAL HOOK] Jo calmly tapping the app. On the chair beside him, a tote bag with a book sticking out, cover facing camera in big clear type: Sounds Good! A Memoir. Nobody looks at it.",
      "lines": [
        {
          "speaker": "jo",
          "text": "I've got this. Thirty seconds, tops. I actually like doing the split."
        }
      ],
      "caption": "thirty seconds, tops",
      "sfx": ""
    },
    {
      "t": [
        36.5,
        41.0
      ],
      "part": "scene",
      "beat_type": "character_action",
      "visual": "Kemi's card lands on the tray. Jo's face falls, just slightly.",
      "lines": [
        {
          "speaker": "jo",
          "text": "Oh. Again. I never get to pay her back. Ever."
        }
      ],
      "caption": "I never get to pay her back",
      "sfx": ""
    },
    {
      "t": [
        41.0,
        46.0
      ],
      "part": "turn",
      "beat_type": "kinetic_text",
      "visual": "Two words appear: HELP and CONTROL, with a wobbly equals sign between them that keeps changing its mind.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Here's the funny part. Kemi thinks she's being generous. Jo feels a bit managed."
        }
      ],
      "caption": "generous? managed?",
      "sfx": ""
    },
    {
      "t": [
        46.0,
        51.0
      ],
      "part": "turn",
      "beat_type": "colour_shift",
      "visual": "Palette shifts to warm sepia: young Kemi in the back seat of a family car holding a giant unfolded map while every grown-up points in a different direction.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "For a lot of fixers, jumping in early once kept the chaos down."
        }
      ],
      "caption": "kept the chaos down",
      "sfx": "soft chime"
    },
    {
      "t": [
        51.0,
        56.0
      ],
      "part": "turn",
      "beat_type": "camera_move",
      "visual": "Young Kemi receives a gold sticker that reads THE SENSIBLE ONE, and stands a little taller.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Being the competent one was a role. A safe one. Also, she was nine."
        }
      ],
      "caption": "the competent one",
      "sfx": ""
    },
    {
      "t": [
        56.0,
        61.0
      ],
      "part": "turn",
      "beat_type": "split_screen",
      "visual": "Present day: Kemi carries a towering stack of everyone's coats and bags; Jo walks beside her empty-handed and confused.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "The cost: she carries everyone's weight, and still keeps the receipts."
        }
      ],
      "caption": "still keeps the receipts",
      "sfx": ""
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
          "text": "So, one experiment for this week."
        }
      ],
      "caption": "7-day field note",
      "sfx": "page flip"
    },
    {
      "t": [
        65.0,
        70.0
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "Jo slowly working through the app; Kemi's hand hovers, then retreats. A stopwatch appears in the corner.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Next time someone's slowly doing something you could do faster, let them finish. Don't touch it."
        }
      ],
      "caption": "don't touch it",
      "sfx": "stopwatch click"
    },
    {
      "t": [
        70.0,
        74.5
      ],
      "part": "takeaway",
      "beat_type": "character_action",
      "visual": "Kemi sits on her hands, visibly vibrating, as the stopwatch stops at 0:41. Jo finishes the split. Nothing explodes.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Count how long it actually took. Nobody has ever died of slow maths."
        }
      ],
      "caption": "nobody died of slow maths",
      "sfx": "tiny ding"
    },
    {
      "t": [
        74.5,
        79.0
      ],
      "part": "takeaway",
      "beat_type": "split_screen",
      "visual": "Final split: Kemi on the left, Jo on the right, a big question mark between them.",
      "lines": [
        {
          "speaker": "narrator",
          "text": "Okay, who's the problem here: Kemi for paying, or Jo for letting her?"
        }
      ],
      "caption": "Kemi or Jo?",
      "sfx": ""
    }
  ],
  "signature_hook": {
    "prop": "bookshelf",
    "stage_text": "Sounds Good! A Memoir",
    "beat": 7,
    "staging": "Tote bag on the chair, lower-right third, book cover square to camera for the full 5 s beat, at least 1/5 of frame width."
  }
}
```
