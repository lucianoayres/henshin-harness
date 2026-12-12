# How henshin works

henshin has three layers, and each one does only what it is reliable at.

```mermaid
flowchart TB
  subgraph G["Guidance: shapes judgment"]
    CORE["CORE.md<br/>8 principles + evidence<br/>operating loop"]
    COLLAB["COLLABORATION.md<br/>decision rights, pushback"]
    IMP["IMPROVEMENT.md<br/>retros, self-evolution"]
    PROJ[".henshin/PROJECT.md<br/>your repo, your role, your rules"]
  end
  subgraph L["Lenses: fresh-context review"]
    SEC["security-reviewer"]
    UX["ux-reviewer"]
    ARCH["architecture-reviewer"]
    TEST["testing-reviewer"]
  end
  subgraph H["Hooks: guarantees"]
    GUARD["force-push guard<br/>(before every Bash call)"]
    GATE["tests gate<br/>(before the agent stops)"]
    ASK["ask-first rules<br/>(push, deploy, migrations)"]
  end
  G --> AGENT(("your agent"))
  AGENT -- "delegates review" --> L
  AGENT -- "every tool call / stop" --> H
```

| Layer | What it's for | Why there |
|---|---|---|
| **Guidance** | How to think: what evidence says, when to push back, when to stop and reflect | Models follow guidance well when it's short and explains *why*. It refines judgment rather than replacing it. |
| **Lenses** | Reviews from a specific angle, in a fresh context | A reviewer that didn't write the code doesn't share its blind spots. Setup creates only the lenses your repo needs, with 3–5 checks specific to it. |
| **Hooks** | Things that must hold every time | A model forgets or gets talked out of a rule now and then. A hook doesn't. |

## The guidance

- **`CORE.md`** (this repo's `AGENTS.md`). Eight principles, each with the research behind it: TDD, small batches, modularity follows communication, hotspots first, deep modules, test quality over coverage, reviewable changes, simplicity and reversibility. Then an operating loop: understand → plan → build → verify → improve → reflect.
- **`COLLABORATION.md`.** Who decides what. *What* and *why* belong to the human, *how* is shared, and facts are settled by evidence. It also covers how to push back in proportion to the stakes, and the anti-patterns to avoid (agreeing in order to please, silent scope changes, false confidence).
- **`IMPROVEMENT.md`.** When to reflect (after incidents, at milestones, or when you ask), where each lesson goes, and how the harness changes itself: red → green → no regressions → record.
- **`.henshin/PROJECT.md`.** Written by setup from what it found in your repo and your four answers. It's yours: edit it, and retros update it.

Precedence: the core principles are defaults. Your explicit requests, project-specific instructions such as `PROJECT.md`, and evidence measured in your codebase all override them.

## Setup, step by step

```mermaid
sequenceDiagram
  actor You
  participant A as Agent
  participant I as install.py
  participant V as verify.py
  You->>A: any request (or /henshin:setup)
  A->>You: offer setup once (your request waits)
  A->>A: read the repo: stack, tests, CI, history, hotspots, sensitive code
  A->>You: one dialog, four questions
  A->>You: the plan: every file, every hook, the commit
  You->>A: yes
  A->>I: copy the managed core, compute settings
  A->>A: write PROJECT.md, the reviewers and settings (you approve .claude/ writes)
  A->>V: check everything, including that the hooks really block
  A->>You: committed on henshin/setup, plus the undo command; back to your request
```

Mechanical steps (copying files, merging settings, checking hooks) run in tested scripts, so they work the same every time. Judgment steps (what the repo is, which risks matter, which checks each reviewer runs) stay with the agent.

**Existing, young or new.** Setup first runs `detect.py`, which classifies the folder. An *existing* repo gets the full read: history, hotspots, tests and sensitive code. A *young* one skips hotspots, because there isn't enough history yet. An *empty* folder becomes a **new project**:
- Setup asks about stack, ambition, your role and autonomy.
- It builds a walking skeleton test-first (red → green), with CI, `docs/adr/0001-stack.md` and `docs/plan.md` (milestones, each with a checkpoint).
- It makes the initial commit on `main`, with the tests gate already on.

**What setup adds:**

```
AGENTS.md                      + a short managed block (your text is kept)
CLAUDE.md                      + imports, because Claude Code doesn't read AGENTS.md
.henshin/core/                 the harness itself; replaced on update, don't edit
.henshin/PROJECT.md            yours: purpose, stage, your role, autonomy, hotspots, rules
.henshin/LEARNINGS.md          yours: what the team learned, with evidence
.henshin/hooks.env             the fast test command the tests gate runs
.claude/agents/*-reviewer.md   read-only reviewers, only for the lenses your repo needs
.claude/settings.json          hooks and ask-first rules (Claude Code asks you to approve them)
```

Commit it, and your teammates get the same harness: `settings.json` pins the plugin for them.

**Re-running setup** reads your existing `PROJECT.md`, uses it as the defaults, and shows only what would change. It replaces `.henshin/core/` and never overwrites the files you own.

## Hooks in detail

| Hook | Runs | Blocks when | Allows |
|---|---|---|---|
| Force-push guard | Before every Bash call | Any force-push to `main`/`master`, including `--force-with-lease` and `+refspec`; plain `--force` anywhere | `--force-with-lease` on other branches; normal pushes |
| Tests gate | When the agent is about to stop | Code changed and the fast test command fails; once green again, it asks for one reflection if something was caught | Docs- and harness-only changes; a test command that times out (it doesn't block) |
| Session start | When a session starts | Never blocks | Offers setup if needed; otherwise refreshes `.henshin/core`, offers a recalibration, or picks up an unreflected event. Silent when there's nothing to say. |

The test command lives in `.henshin/hooks.env` (`HENSHIN_TEST_CMD`, `HENSHIN_TEST_TIMEOUT`), so you can change it without touching settings.

## Ownership: what updates, what's yours

| Path | Owner | On update |
|---|---|---|
| `.henshin/core/` | henshin | Replaced |
| `AGENTS.md` block between `henshin:begin` / `henshin:end` | henshin | Replaced; text outside the block is kept |
| `.henshin/PROJECT.md`, `.henshin/LEARNINGS.md`, `.henshin/evals/scenarios.local.json` | You | Never overwritten |
| `.claude/agents/*-reviewer.md`, `.claude/settings.json` | You (written by setup with your approval) | Merged; your entries are kept |

## How it evolves without being asked

Evolution is triggered by events in your normal workflow, not by commands:

```mermaid
flowchart LR
  W["you work with the agent"] --> E{"a hook catches something<br/>(tests red, risky command)"}
  E -- logged --> L[("event log<br/>in .git/, never committed")]
  L --> R["when that task ends:<br/>one short reflection"]
  R --> P["LEARNINGS.md entry<br/>+ PROJECT.md rule if it prevents a repeat"]
  P --> N["next session starts<br/>with the rule loaded"]
  N --> W
```

- **One-shot.** Each batch of events triggers one reflection, so it can't loop or nag. If the Stop hook isn't installed (prototypes), the next session start picks the events up instead.
- **Automatic, not silent.** The agent applies the lesson itself and tells you in one line; `git revert` undoes it. Changes that would weaken a safety hook or your decision rights wait for your yes.
- **Per clone.** The event log lives in `.git/henshin/`, so it's never committed and teammates don't share noise. The lessons themselves are committed with the code.

The same session hook keeps each repo current: when a newer henshin is installed, it refreshes `.henshin/core` (never downgrading). When a project that started empty grows real tests, it offers a recalibration once.

## How the guidance itself improves

Every proposed change to the guidance is treated like a code change with a test:
1. **Red.** Write an eval scenario where the current guidance does worse than it should.
2. **Green.** Change the guidance until the scenario passes.
3. **No regressions.** Re-run all scenarios against a no-guidance baseline.
4. **Record.** Log the evidence in `LEARNINGS.md`, including how strong it is.

The harness's [development learnings](development-learnings.md) are public, failures included, and stay separate from your project's empty `.henshin/LEARNINGS.md`. One early lesson: today's models already pass many collaboration scenarios without any guidance. Rules that no longer make a measurable difference get pruned, so the guidance stays short.
