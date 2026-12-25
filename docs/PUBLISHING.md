# Publishing and feedback loop

One video a day, posted to YouTube Shorts, TikTok and Instagram Reels from the same 9:16 file.

## Metadata template (per video, from script.json)
| Field | YouTube Shorts | TikTok | Reels |
|---|---|---|---|
| Title | `titles[0]` (A/B `titles[1]` after 48 h if views stall) | first line of caption = `titles[0]` | first line of caption |
| Caption / description | `description` + Francis's disclaimer + `#whatif #psychology #shorts` | hook line + question + 3-5 hashtags | same as TikTok |
| Cover | frame with the hook title overlay, `cover_text` | same | same |
| Pinned comment | the ending question (comment-prompt endings) or "Would you want this?" | same | same |
| Sound | original mix (theme or story beat), never a licensed track | same | same |

Disclaimer (Francis adds his own wording): a short note that the video is a thought experiment.

## Weekly rhythm
- Launch order alternates the 4 pillars so every pillar gets two videos in the first 8 days (docs/BRAND.md top 10).
- Series repeat at most every 3 days; the narrator voice (Liam), sign-off and theme stay constant.

## What gets measured (log per video in `state/log.yaml`)
`views_48h`, `avg_view_pct` (retention), `rewatch_rate` (YouTube "viewed vs swiped away"), `comments_per_1k`,
`shares_per_1k`, `follows_per_1k`, plus the trial labels: `look` (A/B/C), `soundtrack` (theme/story), `ending` (question/comment).

## Ranking scripts by retention
Score = 0.5 × avg_view_pct + 0.2 × swipe-away avoidance + 0.15 × comments_per_1k (normalised) + 0.15 × shares_per_1k (normalised).
Every 10 videos: keep the top-scoring series/pillar/ending combination as the default, drop the bottom one,
and feed the 3 best hooks into the writer brief as examples.
