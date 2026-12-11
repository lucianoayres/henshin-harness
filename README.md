<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <img src="docs/assets/logo-light.svg" alt="henshin harness" width="400">
  </picture>
</p>

<p align="center"><strong>The evolving agent harness.</strong><br>Adapt. Learn. Transform.</p>

**Turn your coding agent into a senior teammate who follows the research, tells you when you're wrong, and gets better every week.**

*Henshin* (変身) is Japanese for transformation. It's a harness for AI coding agents: one command reads your repo, asks you four questions, and sets up:
- **Guidance** that sharpens the agent's judgment with what software-engineering research actually supports (TDD, small batches, hotspots, deep modules) without limiting it to a checklist.
- **A teammate, not an order-taker.** The agent pushes back with evidence, offers options, and leaves the decisions that are yours to you.
- **Guarantees as hooks.** No force-pushes to `main`. The agent can't call a change "done" while tests fail.
- **A loop that learns.** Retros turn into project rules, and every change to the harness itself must pass its evals.

<p align="center"><img src="docs/demos/setup.svg" alt="Animated demo: installing henshin, then /henshin:setup reads the repo, asks four questions, shows a plan, writes, verifies and commits on a branch" width="100%"></p>

## Quick start

You need [Claude Code](https://claude.com/claude-code) and a git repository. No API keys, no accounts, nothing to configure.

```bash
claude plugin marketplace add lucianoayres/henshin-harness
```

```bash
claude plugin install henshin@henshin-harness
```

Open `claude` in your repo and ask for anything. henshin offers setup once, and your request waits. Or run `/henshin:setup` yourself.

Setup takes about two minutes and three interactions: your request, one dialog with four questions, and one "yes" to the plan. Nothing is written before that "yes", and everything lands on an `henshin/setup` branch you can delete.

**Not ready to touch a real repo?** Try it on a realistic sandbox (FastAPI, React, Stripe, 14 months of history, one failing test):

```bash
git clone https://github.com/lucianoayres/henshin-harness ~/henshin-harness
```

```bash
~/henshin-harness/examples/make-sandbox.sh
```

```bash
cd ~/henshin-sandbox/harbor-bookings && claude --plugin-dir ~/henshin-harness
```

## What changes, day to day

### It pushes back, and leaves your decisions to you
Ask it to cut a corner and it tells you what that costs, with evidence, then offers options. *What* to build and *when* to ship are yours. *How* is shared. Facts are settled by evidence, not by whoever sounds more confident.

<img src="docs/demos/teammate.svg" alt="Animated demo: asked to skip a failing test, the agent explains the real bug it catches and offers two options" width="100%">

### "Done" means the tests pass
A Stop hook runs your fast test command when code has changed. If the tests fail, the agent keeps working, or tells you why they should stay red. Docs-only changes skip it, and it never blocks twice in a row.

<img src="docs/demos/tests-gate.svg" alt="Animated demo: the agent says done, the Stop hook reports a failing test, the agent fixes the bug and the tests pass" width="100%">

### Some things are guaranteed, not just requested
Instructions are suggestions to a model. Hooks are not. Force-pushes to `main` are blocked, and plain `--force` elsewhere is redirected to `--force-with-lease`. Setup also adds ask-first rules for pushes, deploys and migrations.

<img src="docs/demos/guard.svg" alt="Animated demo: the agent tries git push --force origin main, the hook blocks it, and the agent offers a branch and PR instead" width="100%">

### Your team gets better every week
Ask for a retro after an incident or at the end of a sprint. The agent proposes concrete changes: project rules in `.henshin/PROJECT.md`, and evidence in `.henshin/LEARNINGS.md`. They apply only once you approve them, and every future session starts with them.

<img src="docs/demos/retro.svg" alt="Animated demo: a retro turns a rounding bug into a project rule and a learning entry" width="100%">

<sub>The demos are condensed sessions on the sandbox repo. The hook messages in them are captured from the real hooks each time the demos are built, and a test fails if the demos fall out of date.</sub>

## What setup adds to your repo

```
AGENTS.md                      + a short managed block (your text is kept)
CLAUDE.md                      + imports, because Claude Code doesn't read AGENTS.md
.henshin/core/                     the harness itself; replaced on update, don't edit
.henshin/PROJECT.md                yours: purpose, stage, your role, autonomy, hotspots, rules
.henshin/LEARNINGS.md              yours: what the team learned, with evidence
.henshin/hooks.env                 the fast test command the tests gate runs
.claude/agents/*-reviewer.md   read-only reviewers, only for the lenses your repo needs
.claude/settings.json          hooks and ask-first rules (Claude Code asks you to approve them)
```

Commit it, and your teammates get the same harness: `settings.json` pins the plugin for them.

## How it works, in one paragraph

The guidance is a **refinement layer**: it ranks sources (measured data from your repo, then peer-reviewed research, then industry practice, then taste), states eight principles with the evidence behind each, and lets the model use everything else it knows. Mechanical work lives in tested scripts and hooks. Judgment work (reading your repo, writing `PROJECT.md`, choosing reviewers) stays with the agent. Reviewers are *lenses* (security, UX, architecture, testing) run as read-only subagents with fresh context. More in [How it works](docs/how-it-works.md).

## Works with

| Agent | Today | Next |
|---|---|---|
| **Claude Code** | Full: setup, guidance, reviewers, hooks | |
| **Codex CLI** | Guidance: Codex reads `AGENTS.md` natively, so copy `AGENTS.md`, `COLLABORATION.md` and `IMPROVEMENT.md` into your repo | Setup and hooks through a Codex adapter |
| **Others that read `AGENTS.md`** | Guidance, as for Codex | When each passes the same live tests |

An agent is listed as supported only once it passes live tests against its latest release. When a promise works differently on one tool, the docs say how; it never silently disappears. See the [roadmap](docs/roadmap.md).

## FAQ

**Does it slow the agent down or cost much?** Before setup the plugin adds about 90 tokens per session. After setup, sessions load the core guidance and your `PROJECT.md`, roughly 1.5k tokens. Setup itself runs once.

**Does it restrict what the agent can do?** No. The guidance is meant to sharpen the agent's judgment, not replace it. The only hard limits are the ones you can see in `.claude/settings.json`, and you approve those.

**Does it send my code anywhere?** No. henshin has no server, no telemetry and no API keys. Everything runs in your agent, on your machine.

**How do I update or remove it?** Update with `claude plugin update henshin@henshin-harness`, then run `/henshin:setup` again: it shows only what would change and never overwrites your `PROJECT.md` or `LEARNINGS.md`. To remove it, delete the `henshin/setup` branch or the files listed above.

**What if my tests are slow or already failing?** Setup picks the fastest reliable test command and excludes failures that already exist, so they don't block unrelated work. On prototypes the tests gate is off.

**Why should I trust the "evidence"?** Every principle cites its sources in [AGENTS.md](AGENTS.md), and the harness's own changes go through A/B evals (`evals/`). When the evidence is weak, [LEARNINGS.md](LEARNINGS.md) says so: read it for the honest version, including what didn't work.

## Repository map

| Path | What it is |
|---|---|
| `AGENTS.md`, `COLLABORATION.md`, `IMPROVEMENT.md` | The guidance (installed into projects as `.henshin/core/`) |
| `skills/setup/` | The `/henshin:setup` process |
| `harness/` | Hooks, reviewer lenses, templates, `install.py` (mechanical setup), `verify.py` |
| `evals/` | A/B behavioral evals of the guidance |
| `docs/` | These docs, the demo generator (`docs/demos/`) and the logo (`docs/assets/`) |
| `examples/make-sandbox.sh` | Builds the sandbox repo |
| `LEARNINGS.md` | This harness's own learnings (never copied into projects) |

## Develop

```bash
python3 -m unittest discover tests && (cd evals && python3 -m unittest test_harness)
```

```bash
claude plugin validate .
```

After changing a hook or a demo script, rebuild the demos:

```bash
python3 docs/demos/build.py
```

## License

MIT
