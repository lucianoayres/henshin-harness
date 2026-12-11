# evidence-based-engineering (ebe)

A harness for AI coding agents with four parts:
- **Engineering guidance:** research-backed principles (TDD, small batches, hotspots, deep modules, test quality, reviewable changes).
- **Collaboration rules:** the agent works as a teammate rather than an order-taker.
- **Eval-gated self-improvement:** retros turn into tested changes to the guidance.
- **First-run setup:** tailors reviewer agents and hooks to your project and to you.

The guidance is a **refinement layer**: it sharpens the agent's judgment without limiting it to the listed rules.

## Install (Claude Code)

```
/plugin install ebe --marketplace lucianoayres/evidence-based-engineering
```

Open Claude Code in your repo. At your first request it offers setup once; you can also run `/ebe:setup` directly. Setup takes about 2 minutes, in four steps:
1. Reads the repo without changing anything.
2. Asks 4 questions in one dialog.
3. Shows every file and hook before writing, and waits for one confirmation.
4. Checks its own work and commits on an `ebe/setup` branch.

Claude Code asks you to approve the writes under `.claude/` (hooks and reviewer agents) in its own prompt.

**Other agents** (Codex, Cursor and others that read `AGENTS.md`): copy `AGENTS.md`, `COLLABORATION.md`, `IMPROVEMENT.md` and `harness/` into your repo, then tell the agent: "Follow skills/setup/SKILL.md". Hooks are Claude Code-only.

## Try it without installing

```bash
examples/make-sandbox.sh
```

```bash
cd ~/ebe-sandbox/harbor-bookings && claude --plugin-dir ~/dev/evidence-based-engineering
```

The sandbox is a fictional repo (FastAPI, React, Stripe) with 14 months of history, hotspots and one failing test.

## What setup adds to a project

```
AGENTS.md                      managed block pointing to the harness
CLAUDE.md                      + imports (your content is kept)
.ebe/core/                     managed by the plugin; replaced on update
.ebe/PROJECT.md                yours: context, stage, your role, autonomy, hotspots, known issues
.ebe/LEARNINGS.md              yours: retro log
.ebe/evals/scenarios.local.json
.ebe/hooks.env                 fast test command for the Stop hook
.claude/agents/*-reviewer.md   read-only reviewers for the lenses your project needs
.claude/settings.json          force-push guard, tests-on-change hook, ask-first rules
```

## Repository layout

- `AGENTS.md`, `COLLABORATION.md`, `IMPROVEMENT.md`: the guidance (installed as `.ebe/core/`).
- `LEARNINGS.md`: this harness's own learnings (never copied into projects).
- `skills/setup/`: the `/ebe:setup` process. `hooks/`: the plugin's SessionStart offer.
- `harness/`: hooks, roles (lenses), templates, `install.py` (the mechanical part of setup) and `verify.py`.
- `evals/`: A/B behavioral evals of the guidance. `tests/`: unit tests for hooks, the installer and verify.

## Develop

```bash
python3 -m unittest discover tests && (cd evals && python3 -m unittest test_harness)
```

```bash
claude plugin validate .
```

MIT licensed.
