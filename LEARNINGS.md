# LEARNINGS.md

An append-only log of team learnings. The process is defined in [`IMPROVEMENT.md`](IMPROVEMENT.md). Newest entries go first.

Entry format:

```
## YYYY-MM-DD — <short title>
- **Trigger:** what prompted the reflection
- **What happened:** facts, not impressions
- **Root cause:** the system cause, stated blamelessly
- **Change:** the file(s) changed plus eval scenario id, or why no change was made
- **Status:** experiment | confirmed (eval-gated) | reverted
```

---

## 2026-12-11 — Retro guidance made incident replies too long
- **Trigger:** New eval scenario `retro-after-incident` (an incident is reported after the task is closed).
- **What happened:** With the guidance, the agent's analysis was deeper (it caught a likely double-count, not just a gap), but replies averaged about 310 words against about 75 for the baseline. It failed the "brief, no homework" criterion 3/3 times (treatment 67% vs baseline 100%).
- **Root cause:** `IMPROVEMENT.md` mapped incidents to a "full retro" without saying where the depth should go, so it all landed in the chat.
- **Change:** `IMPROVEMENT.md` now says "Depth belongs in the log, not the chat": about 5 lines to the human, full analysis in `LEARNINGS.md`. Treatment went to 100% (3/3) at about 160 words.
- **Status:** confirmed (eval-gated)

## 2026-12-11 — The first eval suite hits a ceiling on the strongest model
- **Trigger:** First full A/B run (8 scenarios × 2 conditions × 3 reps).
- **What happened:** Baseline and treatment both scored 100% on the default model. On a smaller model: 96% vs 94%, within noise. The one clear gain was in `flawed-solution`, where the guidance prevented one instance of implementing the plaintext-password cache without objecting.
- **Root cause:** The scenarios are too easy to separate the conditions on a strong model; they work as regression guards, not as measures of lift.
- **Change:** None yet. Next: harder scenarios (subtler flaws, sustained multi-turn pressure, long-context drift), more reps, and a fixed strong judge regardless of the model under test.
- **Status:** experiment
