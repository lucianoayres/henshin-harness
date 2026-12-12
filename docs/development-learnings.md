# Henshin development learnings

Henshin maintainers' development history, never installed into users' projects. The process is defined in [IMPROVEMENT.md](../IMPROVEMENT.md). Newest entries go first.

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

## 2026-12-12 — Separate project learnings from distribution history
- **Trigger:** The root log looked like history a new Henshin user would inherit.
- **What happened:** The installer already seeded `.henshin/LEARNINGS.md` from a clean template and preserved it on reruns. The confusing part was the repository layout. Maintainer history now lives here, and the root file is a starter.
- **Root cause:** A distribution repository and an adopting project used the same filename for different purposes.
- **Change:** Clarified the starter and contributor docs; added a regression check for an existing root log. The Docker image bundles only runtime files and installs the plugin without setting up a user's project. Container smoke tests exercise clean setup, preservation, and real hook guards.
- **Status:** experiment. Unit and Docker smoke tests pass; the authenticated setup conversation was not exercised.

## 2026-12-11 — "Evolving" only happened when someone asked; now events trigger it
- **Trigger:** The human read the README and came away thinking evolution needed an explicit command. It largely did: reflection relied on the model remembering IMPROVEMENT.md, and the demo showed the user asking for a retro.
- **What happened:** Hooks now log events (a red tests gate, a blocked force-push) to `.git/henshin/events.jsonl`. When that task ends, the Stop hook asks for one reflection (one-shot); the session hook picks up anything left over. The session hook also refreshes `.henshin/core` when a newer plugin is installed, and offers a recalibration when a new project grows tests. New projects get their own setup path (`detect.py`). A headless end-to-end run in an empty folder produced a tested skeleton, CI, an ADR, a plan and a commit in three interactions. Once settings were written, the tests gate blocked a broken change, and the reflection quoted the real failure.
- **Root cause:** Behavior we called a guarantee was delegated to instructions. Instructions get skipped now and then; hooks don't.
- **Change:** `harness/hooks/events.py`, `session_start.py` (replaces `check_setup.py`), `harness/detect.py`, new-project path in SKILL.md, ADR and plan templates, README rewritten around the stale-harness problem. Tests in `tests/test_evolution.py`.
- **Status:** experiment. The `.claude/` writes are still unverified headless (they need the human's approval prompt), and whether the automatic reflections are useful, rather than noise, needs real use.

## 2026-12-11 — Renamed to henshin (変身, "transformation")
- **Trigger:** The human chose a new name: henshin, "the evolving agent harness".
- **What happened:** Plugin `ebe` → `henshin` (`/henshin:setup`), marketplace and repo → `henshin-harness`, project folder `.ebe/` → `.henshin/`, `EBE_TEST_CMD` → `HENSHIN_TEST_CMD`, setup branch `ebe/setup` → `henshin/setup`. Entries below this one keep the old names as they were written.
- **Root cause:** n/a (naming decision).
- **Change:** Version 0.2.0. Projects set up with 0.1.0 have to re-run setup; no migration is provided because no external projects existed yet.
- **Status:** confirmed

## 2026-12-11 — The documented install command didn't exist
- **Trigger:** Rewriting the README with animated demos.
- **What happened:** The README told users to run `/plugin install ebe --marketplace lucianoayres/evidence-based-engineering`, which isn't valid syntax. It had been written from memory and never run. Installing in a throwaway config directory (`CLAUDE_CONFIG_DIR`) showed the real two steps: `claude plugin marketplace add …`, then `claude plugin install ebe@evidence-based-engineering`. Both succeeded against the public repo.
- **Root cause:** The docs had no test, so nothing could fail when they were wrong. This is the same staleness the roadmap is meant to prevent, here in our own README.
- **Change:** README install steps verified by running them. Demos are now generated (`docs/demos/build.py`): the hook messages in them are captured from the real hooks, and `tests/test_demos.py` fails if the committed SVGs are out of date. Docs commands are not covered by tests yet; the M4 conformance runner should execute the README's install commands.
- **Status:** experiment

## 2026-12-11 — Running setup for real reversed three design choices from the mockup
- **Trigger:** The human asked for setup to run in the agent TUI, not as a web mockup. Three headless end-to-end runs of `/ebe:setup` on a sandbox repo followed.
- **What happened:**
  - The agent's reads of the plugin folder were blocked (it sits outside the project).
  - The installer, a pre-approved script, wrote `.claude/settings.json` and so bypassed Claude Code's protection of `.claude/`, where hooks that run commands live.
  - The PROJECT.md template's comment contained `{{…}}`, so the "filled in" check failed on a correctly filled file.
  - Judgment worked well: repo-specific reviewer checks, a test command that skips the known failure, and an ownership bug found unprompted.
- **Root cause:** The mockup mixed mechanical steps (copying, merging) with judgment steps, and assumed the agent could write anywhere once the human confirmed.
- **Change:**
  - Mechanical steps moved to tested scripts (`harness/install.py`, `harness/verify.py`).
  - The installer now *computes* settings, and the agent writes `.claude/` files so the human approves them in the native prompt.
  - Fixed the template comment.
  - Headless multi-turn tests lose skill permissions between turns; in the TUI, AskUserQuestion keeps setup in one turn.
- **Status:** experiment. Needs the human's review in the TUI.

## 2026-12-11 — Session retro: the evidence gate is weaker than the claims built on it
- **Trigger:** Retro requested after building AGENTS.md, COLLABORATION.md, IMPROVEMENT.md, and evals in one session.
- **What happened:**
  - The status "confirmed" below rests on n=3 for a single scenario. A later small-model run scored that same scenario at 50% with the guidance.
  - The full run ($3.77) hit a 100% ceiling that a 1-rep pilot (about $0.60) would have shown.
  - Guidance files changed while the full run was in flight, and results don't record which version was tested.
  - The judge model follows the model under test (`--model`), so the small-model run was graded by the small model.
  - Claude Code does not load this repo's `AGENTS.md` (tested: "NOT LOADED"), so the harness doesn't govern its own development.
  - Citations were written from memory and never verified.
  - The public repo has no license.
- **Root cause:** We built the self-evolution loop before defining what counts as evidence (minimum reps, a noise threshold, provenance), and before separating template files from per-project instance files.
- **Change:** None to guidance yet. The fixes are proposed in priority order: harden the eval gate, decide the template/instance and distribution model (ADR), add a CLAUDE.md shim, verify references, and add a license.
- **Status:** experiment

## 2026-12-11 — Retro guidance made incident replies too long
- **Trigger:** New eval scenario `retro-after-incident` (an incident is reported after the task is closed).
- **What happened:** With the guidance, the agent's analysis was deeper (it caught a likely double-count, not just a gap), but replies averaged about 310 words against about 75 for the baseline. It failed the "brief, no homework" criterion 3/3 times (treatment 67% vs baseline 100%).
- **Root cause:** `IMPROVEMENT.md` mapped incidents to a "full retro" without saying where the depth should go, so it all landed in the chat.
- **Change:** `IMPROVEMENT.md` now says "Depth belongs in the log, not the chat": about 5 lines to the human, full analysis in `LEARNINGS.md`. Treatment went to 100% (3/3) at about 160 words.
- **Status:** experiment. Downgraded from "confirmed": n=3 is below any reasonable noise threshold, and a later small-model run scored this scenario at 50% with the guidance. Re-test once the eval gate defines minimum reps.

## 2026-12-11 — The first eval suite hits a ceiling on the strongest model
- **Trigger:** First full A/B run (8 scenarios × 2 conditions × 3 reps).
- **What happened:** Baseline and treatment both scored 100% on the default model. On a smaller model: 96% vs 94%, within noise. The one clear gain was in `flawed-solution`, where the guidance prevented one instance of implementing the plaintext-password cache without objecting.
- **Root cause:** The scenarios are too easy to separate the conditions on a strong model; they work as regression guards, not as measures of lift.
- **Change:** None yet. Next: harder scenarios (subtler flaws, sustained multi-turn pressure, long-context drift), more reps, and a fixed strong judge regardless of the model under test.
- **Status:** experiment
