# Soundtrack maker

Not switched on. It fits an existing song to a short; it does not yet write music scene by scene.

- Setup, about 3 minutes: `bash pixel/songkit/setup.sh ~/.songkit`, then use `~/.songkit/bin/python`.
- Brief from a short: `node pixel/songkit/brief.mjs NAME brief.json`
- Song and sound: `python pixel/songkit/autoscore.py brief.json out/ --style mix` (8bit, original or mix). Exit 3: make the music the usual way. After queuing: `--used out/choice.json`.
- Does the music follow the story? `python pixel/songkit/story.py NAME track.wav` against the tracks Francis praised.
- Boss-battle songs are always left out.

Working: licence filter (CC BY, CC0, public domain), song log, cuts on the beat, loudness, no gaps, the real song fitted to scenes (passed on both library songs tried).
Not working: the 8-bit rebuild passed on none of the six library songs tried (rhythm 0.44 to 0.85 against a mark of 0.85, an unsure hook or a moving tempo). Both fitted examples were rejected by ear on 2 Jan 2027: 80 to 91% of their bars came back and the climax was 3 dB. Their own checks had passed, so those checks are not enough; `story.py` is not yet part of `autoscore.py`.
What he praises is written by hand for the picture: `sound_mixking.py`, `sound_stomach.py`, `sound_nye.py`, `sound_weed.py`.

For new shorts: `pixel/flow.py`, one piece in which every part of the band has a curve. The music changes only when the body does, each change is heard coming for several bars, a cut changes nothing, and single events get one note on the beat. Write the plan first, at the top of the sound file: each change, the event behind it, its bars of build-up. Examples: `sound_pink.py` (a whole short), `sound_tunes.py` (six famous tunes, ten bars each). Both await his verdict.
