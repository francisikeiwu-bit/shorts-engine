# Runbook: one scheduled run

A scheduled Claude session runs this once per Short (daily once the first 10 are approved).
Scripts are written by Claude inside the project, on the owner's Claude plan, so there is no API bill.

1. `git pull`, then `python -m engine status`.
   - If a Short is `awaiting_script_approval`, check the Slate for Francis's tick. If ticked,
     `python -m engine approve shorts/<id>` and commit. If not, stop: do not slate another.
   - If a Short is `needs_francis`, stop and tell Francis what failed.
2. `python -m engine slate`.
3. Read `shorts/<id>/writer_prompt.md` and write `shorts/<id>/script.json` exactly as it says.
4. `python -m engine gate shorts/<id>`. Fix every failure and re-run until layer 1 passes.
   Read every flag and fix the ones that are real problems.
5. `python -m engine review-prompt shorts/<id>`. Review the script as a fresh, strict reviewer
   (ideally a separate subagent that has not seen the writing), following `review_prompt.md`, and
   save `review.json`.
6. `python -m engine finalize shorts/<id>`.
   - `needs_rewrite`: apply `rewrite_instructions`, go back to step 4.
   - `needs_francis` (third failure): stop and report.
   - `awaiting_script_approval`: commit and push, then tell Francis the Short is ready, listing
     the three titles, the field note and any flags from `signoff.json`.

## After script approval: make the video

7. Write `shorts/<id>/shots.json` following `engine/prompts/shots.md`.
8. Commit, push, then run the `render` workflow on GitHub with the Short's id (voice on).
9. Download the MP4 artifact and send it to Francis for the final-video approval tap.

Rules that never bend: no expert persona, no diagnosis, no invented facts, the signature hook is never
mentioned in words, and buzzwords appear only as satire of pop-psychology.
