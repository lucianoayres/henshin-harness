<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <img src="docs/assets/logo-light.svg" alt="henshin harness" width="400">
  </picture>
</p>

<p align="center"><strong>The evolving agent harness.</strong><br>Adapt. Learn. Transform.</p>

## Why most agent harnesses stop working

You find a great `AGENTS.md`, a pack of skills, a "miracle" setup on GitHub. It works. Then, quietly, it doesn't:
- **The tools move on.** Paths change, hooks change, features ship and get removed.
- **The models move on.** Rules that helped last year's model are noise to this year's, and they crowd out what matters.
- **Your project moves on.** The harness never learns from the bugs you fixed, so the same mistakes come back.

Nobody tells you. You either babysit your harness or stop trusting it.

## henshin keeps itself current

*Henshin* (変身) means transformation. Install it once and it evolves in the background, while you work:
- **It learns from your work as it happens.** When a hook catches the agent (red tests, a risky command), the agent reflects for a moment and turns the lesson into a project rule. No commands, no retro meetings.
- **It's built to keep up with the tools and models.** Each repo refreshes itself when a new henshin version is installed. Live checks against the latest agents are rolling out, so support is verified, not guessed.
- **Meanwhile, the agent works like a senior teammate.** It follows what software research actually supports, pushes back with evidence, and some basics are guaranteed by hooks.

<p align="center"><img src="docs/demos/learns.svg" alt="Animated demo: the tests gate catches a bad fix, the agent fixes it, then henshin asks for a reflection and the agent adds a project rule, with no command from the user" width="100%"></p>

## Start in two minutes

You need [Claude Code](https://claude.com/claude-code). No API keys, no accounts.

```bash
claude plugin marketplace add lucianoayres/henshin-harness
```

```bash
claude plugin install henshin@henshin-harness
```

Then open `claude` in any project and ask for anything. henshin offers to set itself up, and your request waits.

**Existing project:** it reads your code and history, asks four questions in one dialog, shows the plan, and commits on a branch you can delete.

<img src="docs/demos/setup.svg" alt="Animated demo: setup in an existing repo reads the code, asks four questions, shows a plan, verifies and commits" width="100%">

**New project:** the same command in an empty folder turns your idea into a working start: an app with a passing test, CI, a stack decision and a milestone plan.

<img src="docs/demos/new-project.svg" alt="Animated demo: in an empty folder, setup asks four questions and creates a tested skeleton, CI and a plan" width="100%">

## What evolves, and when

All of this happens in your normal workflow. You never run a command for it.

| When… | henshin… |
|---|---|
| The tests gate catches a red "done", or the guard blocks a risky command | Asks the agent to reflect once, when that task ends. The lesson goes to `.henshin/LEARNINGS.md`, and to `.henshin/PROJECT.md` as a rule if it would prevent a repeat. You get one line, and `git revert` undoes it. |
| A new henshin version is installed | Refreshes each repo's harness files at its next session. Your files are never touched. |
| A new project grows real tests | Offers, once, a one-minute recalibration: hotspots, reviewers, the tests gate. |
| An agent CLI or model changes | *Rolling out:* live checks against the latest Claude Code and Codex, and pruning of rules that no longer make a measurable difference. See the [roadmap](docs/roadmap.md). |

Changes that would weaken a safety hook or take a decision away from you always wait for your yes.

## A teammate, not an order-taker

It tells you what a shortcut costs, offers options, and leaves *what* and *when* to you.

<img src="docs/demos/teammate.svg" alt="Animated demo: asked to skip a failing test, the agent explains the real bug and offers two options" width="100%">

Some rules shouldn't depend on the model remembering them, so they're hooks: no force-push to `main`, and no "done" while tests fail.

<img src="docs/demos/guard.svg" alt="Animated demo: the hook blocks git push --force origin main and the agent offers a branch and PR instead" width="100%">

<sub>Demos are condensed sessions. The hook messages in them are captured from the real hooks each time the demos are built.</sub>

## Works with

- **Claude Code:** everything above.
- **Codex CLI:** the guidance works today, since Codex reads `AGENTS.md`. Setup and hooks are coming through a Codex adapter.
- Other agents join once they pass the same live tests.

## FAQ

**Does it cost much?** About 90 tokens per session before setup, and roughly 1.5k after it (the core guidance plus your project file).

**Does it send my code anywhere?** No. There's no server, no telemetry and no API keys. Everything runs in your agent, on your machine.

**Will it fight my existing setup?** No. Your `CLAUDE.md` and `AGENTS.md` are kept, everything henshin adds is listed before it's written, and Claude Code asks you to approve the hooks.

**How do I remove it?** Delete the setup branch, or the files it listed.

## Learn more

- [How it works](docs/how-it-works.md): the layers, what setup adds, the hooks, the event loop
- [Roadmap](docs/roadmap.md): multi-agent support and freshness, with checkpoints
- [AGENTS.md](AGENTS.md): the principles and the research behind them
- [LEARNINGS.md](LEARNINGS.md): what we learned building henshin, including what didn't work
- [Contributing](CONTRIBUTING.md)

MIT licensed.
