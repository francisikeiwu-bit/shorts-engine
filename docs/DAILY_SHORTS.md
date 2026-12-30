# Daily BrainXplain shorts: make, check, queue

At least three shorts a day, every day (12 PM, 3 PM and 6 PM UK time; Francis 2026-12-30: "Keep 3 a day minimum"), on YouTube
and TikTok, through Buffer. Francis does not review them first
(2026-12-30), so the checks below stand in for that review. If a short fails any of them, leave its slot empty.

## 1. Before drawing
- Project memory: `posting.md` (status, IDs), `shorts-log.md` (topics, people, places and soundtracks already used),
  `body-brain-template.md`, `body-brain-format.md`, `title-cards.md`. Read the newest messages from Francis in the thread.
- `list_posts` in Buffer: what is out, what is queued. Never post a video twice on one platform.
- Pick topics from the backlog in `shorts-log.md`. Look up the biology (PubMed or PMC reviews) and note the sources in the log.

## 2. Make it
- Story, scenes and sound as in `pixel/README.md`. New person (age, build, hair, skin, clothes), new place, new tune.
- First and last shot in the same place, so the ending can run back into the title card. Add the episode to `EP` in
  `pixel/loopcard.mjs`, its cover to `pixel/cover.mjs` and its length to `FRAMES` in `pixel/sound_card.py`.
- Length: a minute, meaning 61 to 75 seconds with the title card (Francis 2026-12-30; TikTok's rewards programme needs more than 60).
- A follow-up to an earlier video (repeated use, part two) recaps the first one in about 15 seconds at most.
- Drug videos: show the act of taking it, but obscured and stylised (weed: a visibly "magic" brownie). Labels name the active
  chemical, censored where needed but still recognisable (C*CAINE). Same spelling in the caption and title.
- Lay labels out in the 360 x 640 picture; `stage.mjs` adds the margin that tall phones crop.
- `python pixel/sound_card.py NAME sound.wav`, then `pixel/short.sh NAME sound.wav out.mp4` (about 88 MB; Buffer takes up to 100). If the last shot's scenery scrolls (a drive, clouds), set `TAIL=` to just before that shot starts, or the scenery jumps where the pieces join.

## 3. Check every one of these on the finished file
1. Soundtrack: its own tune, not a re-key of an earlier one, and it follows the story.
2. Dynamic and upbeat: something new on screen every few seconds, movement on the beat, no dead stretch.
3. Annotated: anatomy and events labelled; every label finishes typing and stays long enough to read; none overlap or sit
   on the wrong part. Look at stills from every shot, full size.
4. Understandable without sound or background knowledge. Never says whether something is a theory or a fact.
5. Title card moves at the start, and the last frame runs into the first in picture and sound.
6. Drug words censored; act obscured. No injury, self-harm or graphic distress shown.
7. 1080 x 1920, 30 fps, under 100 MB, 61 to 75 seconds, peaks below -1 dBFS; nothing important within 5% of the sides.
8. Biology matches the sources.
9. Bodies are drawn correctly in every shot: one neck, two arms, joined limbs. Look at each person at full size (the first
   ADHD short went out with two necks).
10. The everyday scene builds to a real climax, the moment where it goes wrong or peaks for that person.
11. It ends with a biological resolution: what settles, wears off, repairs or treats it, seen in the body, then the person.

12. Eating, drinking, smoking, sniffing: the item touches the lips (or nostrils) and the fingers hold it, in every shot, and it
    changes (a bite is missing, the glass empties, the sweet is gone). Use `holding` from `pixel/props.mjs`; look at the moment
    of contact full size.
13. Those items are drawn like the people: same pixel size, dark outline and shading (`item` in `pixel/props.mjs`).
14. No cut without context. `tale.mjs` dives into the part of the body that comes next and back out, and shows a small body map;
    give a shot without a `where` an `area`. Read the labels alone, in order: they must tell the whole story, and each new
    place, time or organ must follow from the one before.
15. The person is visible to the very end. The opening music is enjoyable in its own right (see `shorts-music.md` in memory).
16. Shorts about drugs or things that go wrong end in a specific, named pathology, with each organ stage explained on the way.
    Other shorts need not.
17. The sound was made for this version of the picture (`short.sh` refuses a different length).
18. The soundtrack builds to a real climax, and every change on the way is seamless (Francis 2026-12-30, 16:13 and 17:09).
    The build: the first two thirds sit a little lower, then 1.5 to 2 bars climb (`climb`), then the climax is its own section
    with its own drums, bass and high strings, in the home key and the loudest, busiest part of the short.
    The seams: the music may change a lot, but the old part stops where the new one starts (skip its bars in the loop, never
    play over it). A change comes at the end of a phrase, on a downbeat, after a build, a half bar of pickup or a run down
    (`tumble`). The bass walks up into the new key note. No gaps, no slowing beats, no cut in the middle of the tune.
    The ending: after the climax the tune comes back low, finishes its phrase, and leads into the loop.
    Run `python pixel/joins.py sound.wav`: the peak must be on the climax scene and at least 1.8 times the usual energy; no HOLE,
    no LEVEL jump over 6 dB. GROOVE flags are fine only where a planned section starts. A swung beat shows GRID flags all through.
    Copy `sound_nye.py` or `sound_smoke.py`. The one Francis loved for following its story is `sound_stomach.py`.

## 4. Queue it
- `upload_asset` with the exact file size, `curl -X PUT --data-binary @file URL`, then `create_post` with `customScheduled`.
- TikTok: `schedulingType: automatic`, `thumbnailOffset: 200` (the title card).
- YouTube: `schedulingType: notification` (the free plan refuses automatic): type `short`, `categoryId` 27, title = caption.
- Caption under 100 characters with three hashtags, no claims of treatment or diagnosis.
- Free plan: 10 queued posts per channel.

## 5. Afterwards
Update `shorts-log.md` and `posting.md`, commit and push the episode code, and tell Francis in one or two lines what is queued.
Check that the previous day's posts went out; report failures.

Storage (Francis said yes to this, 2026-12-30 14:54 UTC): delete the project copy of a short (`body-brain/NAME-post.mp4`) once it has
been live for a week on BOTH TikTok and YouTube. Check both first: a YouTube post only goes live when Francis taps it, so a sent
reminder is not proof. Its code must be committed and pushed before the copy goes. This never covers films, drafts (the ADHD
remake) or anything else.
 If a plan limit stops the run, queue what passed and stop.

## Shorts that lead to an hour-long film (one a week, in place of a normal short)
- Made from clips of the film: 61 to 75 seconds, reframed to 9:16 with labels redrawn or kept whole, its own upbeat cut of the
  sound, a title card and a loop. All the checks in part 3 apply. End on an open question that the film answers.
- Francis uploads the films himself. Queue the short only once `posting.md` or a message from him says the film is public, and
  name the film in the caption ("Full hour on the channel"). First one: "A whole life in one brain" version 2.
- No film published: make a normal short instead.

## Weekly numbers (Sunday evening)
- Views, likes, comments and shares for each short on each app from Buffer. Compare shorts of similar age. Say what is missing.
- Best and worst on each app, a guess at why, and the new order of the backlog in `shorts-log.md`.
