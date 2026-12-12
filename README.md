<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <img src="docs/assets/logo-light.svg" alt="henshin harness" width="400">
  </picture>
</p>

<p align="center"><strong>The evolving agent harness.</strong><br>Adapt. Learn. Transform.</p>

## The teammate you wish you'd always had

Think of the best engineer you've worked with.

They questioned your shortcuts, fixed problems for good, and got sharper every month.

*Henshin* (変身) means transformation, and that's what it does to your coding agent:
- **It challenges your assumptions.** When there's a better way or a hidden risk, it says so before building, backs it with evidence, and leaves the decision to you.
- **It learns as you work.** When a hook catches a mistake, the agent turns the lesson into a project rule. No commands needed.
- **It grows with your project.** New or existing code, and it refreshes itself when henshin updates.

A list of rules is frozen on the day it's written. henshin is built to change, so you can focus on what matters.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/how-it-works-dark.svg">
    <img src="docs/assets/how-it-works-light.svg" alt="How henshin works: you ask, it challenges, it builds test-first with hooks on guard, it learns, and each loop starts smarter. What you gain: better solutions, code that works, fewer repeat mistakes, no babysitting." width="100%">
  </picture>
</p>

## Start in two minutes

henshin is a [Claude Code](https://claude.com/claude-code) plugin.

```bash
claude plugin marketplace add lucianoayres/henshin-harness
```

```bash
claude plugin install henshin@henshin-harness
```

Open `claude` in any project and ask for anything. henshin offers to set itself up: it reads your code, asks four questions in one dialog, and shows the plan before writing a file.

<img src="docs/demos/setup.svg" alt="Animated demo: setup in an existing repo reads the code, asks four questions, shows a plan, verifies and commits" width="100%">

<details>
<summary><b>Starting from scratch?</b> The same command in an empty folder turns your idea into a tested start.</summary>
<br>
<img src="docs/demos/new-project.svg" alt="Animated demo: in an empty folder, setup asks four questions and creates a tested skeleton, CI and a plan" width="100%">
</details>

## Prefer Docker?

Run Claude Code with Henshin already installed, using [Claude Code Docker](https://github.com/lucianoayres/claude-code-docker). You need Docker and Git on your Linux machine; Python, Node.js, and the other development tools run inside the container.

Clone both repositories side by side, then build and launch:

```bash
git clone https://github.com/lucianoayres/claude-code-docker.git
git clone https://github.com/lucianoayres/henshin-harness.git
cd henshin-harness
./scripts/docker-build.sh
./scripts/docker-run.sh /absolute/path/to/your-project
```

Replace the path with your project directory. Sign in to Claude Code, then run `/henshin:setup` and follow the setup prompts. If the browser cannot open, use the login URL and paste the returned code into the terminal.

Your project is mounted at `/workspace`, so edits appear on your machine. Exit Claude and run the same command again to keep using the container with its saved login. For another project, choose a separate name:

```bash
HENSHIN_DOCKER_CONTAINER=henshin-myapp ./scripts/docker-run.sh /path/to/myapp
```

The image contains the plugin, not Henshin's development history. Your project's `.henshin/LEARNINGS.md` starts empty and is preserved on reruns. [Validation and image updates →](docs/docker.md)

## What it builds for your project

- **Specialist reviewers.** Security, UX, architecture or testing agents, created only when your project needs them, with checks written for *your* code. They review in a fresh context, so they don't share the author's blind spots.
- **A project brief.** What the project is, its hotspots, risky areas and rules, loaded into every session.
- **A partner that fits you.** Tell it your strengths: it defers where you're strong and leads where you're not.
- **Guarantees, not reminders.** Hooks block force-pushes to `main` and any "done" while tests fail.
- **Shared with your team.** Commit it, and everyone works with the same harness.

For example, the checks setup wrote into the security reviewer for a bookings app:

```markdown
- app/bookings/routes.py: every booking route checks the booking belongs to the caller
- app/auth/tokens.py: no "dev-secret" fallback for JWT_SECRET outside local dev
- app/billing/: amounts are integer cents and never trusted from the client
```

## It evolves on its own

You never run a command for any of this. It happens in your normal workflow:
- **When a hook catches a mistake,** the agent reflects once the task ends, and turns the lesson into a project rule. You get one line; `git revert` undoes it.
- **When henshin updates,** every repo refreshes its harness files at the next session. Yours are never touched.
- **When a new project grows real tests,** it offers a one-minute recalibration.

<img src="docs/demos/learns.svg" alt="Animated demo: the tests gate catches a bad fix, the agent fixes it, then henshin asks for a reflection and the agent adds a project rule, with no command from the user" width="100%">

## It challenges you, then respects your call

Ask for a shortcut and it tells you what it costs, offers better options, and leaves *what* and *when* to you.

<img src="docs/demos/teammate.svg" alt="Animated demo: asked to skip a failing test, the agent explains the real bug and offers two options" width="100%">

<details>
<summary><b>See a guarantee in action:</b> the force-push guard.</summary>
<br>
<img src="docs/demos/guard.svg" alt="Animated demo: the hook blocks git push --force origin main and the agent offers a branch and PR instead" width="100%">
</details>

<sub>Demos are condensed sessions. The hook messages in them are captured from the real hooks each time the demos are built.</sub>

## FAQ

**Does it cost much?** About 90 tokens per session before setup, and roughly 1.5k after it (the core guidance plus your project file).

**Does it send my code anywhere?** No. There's no server, no telemetry and no API keys. Everything runs in your agent, on your machine.

**Will it fight my existing setup?** No. Your `CLAUDE.md` and `AGENTS.md` are kept, everything henshin adds is listed before it's written, and Claude Code asks you to approve the hooks.

**How do I remove it?** Delete the setup branch, or the files it listed.

## Learn more

- [How it works](docs/how-it-works.md): the layers, what setup adds, the hooks, the event loop
- [AGENTS.md](AGENTS.md): the principles and the research behind them
- [Development learnings](docs/development-learnings.md): what we learned building henshin, including what didn't work
- [LEARNINGS.md](LEARNINGS.md): the clean starter and where your project's lessons belong
- [Contributing](CONTRIBUTING.md)

MIT licensed.
