# Runbook: making one REALITY, REWRITTEN video

1. **Pick a concept** from docs/BRAND.md (top 10 first; alternate pillars).
2. **Writer brief:** `python -m engine writer-prompt "<what-if>" --series <s> --pillar <p> [--ending comment]`.
   Write `videos/<id>/script.json` following it (cold open inside the world, one character followed through their life with rising AGE stamps, real stakes, 3 tiers, unsettling end).
3. **Time it:** `python -m engine.retime videos/<id>`; trim any beat it reports as too long.
4. **Gate:** `python -m engine gate videos/<id>`; fix every failure. Read the flags.
5. **Review:** `python -m engine review-prompt videos/<id>`; run it as an independent pass; apply fixes.
6. **Approve:** `python -m engine export videos/<id>` and send script.md to Francis with a free-voice preview
   (Actions → trial, narrator=narrator_preview: Kokoro, no credits). Never voice with ElevenLabs until Francis
   says go ahead on the story and the visuals; then `python -m engine approve videos/<id>`.
7. **Render:** Actions → render (video id + look A/B/C). It voices (ElevenLabs if the key is set, else Kokoro),
   mixes the theme soundtrack and sound effects, renders the 3D picture and publishes the mp4 to the `previews` release.
   For comparisons use Actions → trial (all looks × both soundtracks × both endings).
8. **Publish** with docs/PUBLISHING.md and log the numbers in state/log.yaml.
