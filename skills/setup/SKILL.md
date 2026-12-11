---
name: setup
description: First-run setup (or reconfiguration) of the henshin harness. In an existing repo it reads the code and history; in an empty folder it starts a new project (walking skeleton with a passing test, CI, stack decision, milestone plan). Asks one dialog, writes after one confirmation. Use when the user runs /henshin:setup, accepts the henshin setup offer, asks to set up, reconfigure or re-run henshin, or asks henshin to start a new project.
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git:*), Bash(wc:*), Bash(ls:*), Bash(find:*), Bash(grep:*), Bash(head:*), Bash(sort:*), Bash(uniq:*), Bash(mkdir:*), Bash(cp:*), Bash(chmod:*), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/harness/install.py:*), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/harness/detect.py:*), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/harness/verify.py:*), Bash(python3 -m pytest:*), Bash(pytest:*), Bash(npm test:*), Bash(npx vitest run:*), Bash(go test:*), Bash(cargo test:*), Bash(echo:*), Bash(test:*), Bash(cat:*)
---

# henshin setup

You are setting up the henshin harness for this repository and its human. The human's time is the scarce resource. Aim for **3 interactions in total** (their request, one answer batch, one confirmation) and about 2 minutes. Read, infer and propose; don't interview.

**Paths.** `PLUGIN` = `${CLAUDE_PLUGIN_ROOT}`. If that appears unexpanded, `PLUGIN` is two directories above this skill's base directory. Only `install.py`, `verify.py` and `detect.py` run from `PLUGIN`. Everything else you read is inside the repo once the installer has run. `REPO` = the git root of the current working directory.

## 0. Detect, then pick the path
Run `python3 "PLUGIN/harness/detect.py" --repo .` once. It prints `mode`, `git`, `commits`, `source_files` and a guessed `test_cmd`.
- **`empty`** (no code yet): follow **New project** below, then steps 4b–6. If it isn't a git repo, `git init` is part of the plan; don't stop to ask.
- **`young` or `existing`:** follow steps 1–6. For `young`, skip hotspots (too little history) and say so.
- Not a git repo but it has code: say so in one line, offer `git init`, and wait.
- If `REPO/.henshin/PROJECT.md` exists, this is a **re-run**. Read it and use its values as the defaults in step 2. In step 3, show only what would change. Never overwrite `PROJECT.md`, `LEARNINGS.md` or local scenarios wholesale: edit them in place. A re-run of a project that started empty is a **recalibration**: now that the code exists, add hotspots, sensitive surfaces, reviewers and the tests gate.

## New project (mode `empty`)
The human brings an idea, not a codebase. The goal is the same three interactions, ending in a project that runs, has one real passing test, CI, and a plan, so test-driven work and the tests gate are live from the first commit.

**N1. Intent.** Take what they're building and for whom from their request (and the README, if there is one). Write one line: "Building (from your request): …".

**N2. Ask once** with AskUserQuestion, at most 4 questions, recommended option first:
1. **Stack.** Recommend the one that best fits the intent and the human's apparent skills, with a one-line reason, plus 1–2 real alternatives. They can type their own.
2. **Ambition:** Prototype (prove the idea) / MVP (real users soon) / Production-bound.
3. **Your role and strengths**, with the same options as step 2 below.
4. **Autonomy**, with the same options as step 2 below. If the intent is unclear, ask "What are you building, and for whom?" here instead and default autonomy to Balanced.

Priorities follow from the intent: correctness and security first if it handles money, accounts or personal data. Otherwise they follow from the ambition. State the choice in the plan.

**N3. Plan, confirm once.** Show every file and command, then ask "Create it (Recommended)" / "Change answers":
- `git init` if needed.
- **Walking skeleton:** the smallest runnable app for the stack, one test of a real (tiny) behavior from the intent, a fast test command, `.gitignore`, and a README covering what it is, how to run it and how to test it. Write files by hand when that's small; use the stack's standard generator only if that is the norm, non-interactively.
- **CI:** `.github/workflows/ci.yml` running the tests on push and PR. No deploy step.
- **Decisions:** `docs/adr/0001-stack.md`, from `.henshin/core/templates/adr.md`.
- **Plan:** `docs/plan.md`, from `.henshin/core/templates/plan.md`. It has 3–6 milestones, each with a verifiable checkpoint, the last one included. M1 is the skeleton, and setup completes it.
- **Harness:** as in step 3 below, with reviewers chosen from the intent rather than from code, and the tests gate on with the skeleton's test command.
- **Commit:** the initial commit on `main` (there's no history to protect): `chore: start <name> with henshin <version>`.

**N4. Build it.**
1. Scaffold.
2. Write the test first and run it to see it fail, then make it pass. Say "red → green" in one line.
3. Run the installer (step 4a) with that test command; this also puts the templates in `.henshin/core/templates/`.
4. Write `PROJECT.md` from the intent and answers. Hotspots: "none yet; recalibrate after ~30 commits". Known issues: "none".
5. Write the ADR, the plan, the reviewers and the settings (step 4b).
6. Continue with step 5 (verify) and step 6. In the hand-off, name the next milestone and offer to start it test-first. If their request was "build X", that *is* the next step.

## 1. Read the repo (no changes)
Say one line ("Reading the repo, no changes…"), then gather the following. Mark each finding **✓ verified** (seen directly) or **~ inferred**.
- **Stack:** manifests (`package.json`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `Gemfile`, …) and frameworks with their versions.
- **Tests:** the test command, the framework, and an approximate test count from grepping test files. Run the suite **once** only if a test command exists and it needs no services that aren't running (look for `DATABASE_URL`, docker-compose and similar). Time-box it to 3 minutes. Record pass/fail counts and any failing test ids.
- **CI and deploys:** `.github/workflows/*`, other CI configs, deploy targets.
- **History:** `git log` for commit count, first commit date, contributors (`git shortlog -sn --all | wc -l`), and commits in the last 90 days.
- **Hotspots:** the top 3–5 source files by number of changes in the last 12 months (`git log --since=12.months --name-only --format= | grep -v '^$' | sort | uniq -c | sort -rn`), with their current line counts. Exclude lockfiles and generated files.
- **Sensitive surfaces:** grep for payments (stripe, paypal), auth (jwt, password, session, oauth), personal data (email, phone, address, ssn), and secrets handling.
- **Existing guidance:** `CLAUDE.md`, `AGENTS.md`, `.claude/agents/`, `.claude/settings.json`. Everything already there must be preserved.
- **Purpose and users:** infer from the README (~ inferred).

Present the findings as a compact block of at most 12 lines. List pre-existing failures under a `!` line and say you won't touch them during setup.

## 2. Ask once
Write one line with the inferred purpose, e.g. "Purpose (inferred): …. If that's wrong, say so in your answer." Then call **AskUserQuestion once** with these four questions. Put the option your findings support first and label it "(Recommended)".
1. **Stage:** Production / MVP / Prototype. Production means it deploys to real users.
2. **Your role and strengths:** Backend-leaning / Frontend or product-leaning / Tech lead or architect / Founder or non-specialist. Don't recommend an option here: the repo can't show this.
3. **Autonomy:** Balanced (edit, test and commit locally; ask before push, deploy, migrations and deletes) / Conservative (also ask before every commit) / Autonomous (also push feature branches and open PRs; still ask before main, deploys and migrations).
4. **When goals conflict:** Correctness and security first, then UX, then speed / Correctness, then UX polish, then speed / Speed, then UX, then correctness. Recommend the first when payments or personal data were found.

If the AskUserQuestion tool is unavailable, ask the same four questions as one numbered message with defaults, which the human can answer "ok".

## 3. Derive, then confirm once
Derive the following from the answers and findings:
- **Reviewers.** `security-reviewer` if any sensitive surface was found. `ux-reviewer` if there is a UI and the human is not frontend-leaning. `testing-reviewer` if the stage is Production and the test suite is thin or failing. `architecture-reviewer` if the stage is not Prototype, or the human is a founder.
- **Rigor.** Production: TDD for every behavior change, and every bug fix starts with a failing test. MVP: TDD for domain logic and bug fixes; UI spikes are allowed. Prototype: spikes allowed, and tests once code is kept.
- **Lead and defer.** The agent defers where the human is strong and leads where they're not. Write this as one sentence.
- **Permissions** (for `.claude/settings.json`). `ask`: `Bash(git push:*)`, deploy commands found in CI, migration commands, `Bash(rm -rf:*)`. Conservative adds `Bash(git commit:*)`. Autonomous moves `Bash(git push:*)` and `Bash(gh pr create:*)` to `allow`; the force-push guard still protects main.
- **Hooks.** The `guard-force-push` hook is always on. The `tests-on-change` hook is on unless the stage is Prototype, and it uses the fastest reliable test command found.

Show the plan: every file to create (`+`) or change (`~`), with a short reason for each; what each hook runs; and the commit plan. If the current branch is `main` or `master`, the commit goes on a new branch `henshin/setup`. Then call **AskUserQuestion once**: "Write and commit (Recommended)" / "Write, don't commit" / "Change answers". On "Change answers", go back to step 2.

## 4. Write
**a. Mechanical part: run the installer once.** It is idempotent and preserves existing content.

```
python3 "PLUGIN/harness/install.py" --repo . --test-cmd "<fast test command, or empty>" \
  --ask "<rule>" [--ask …] [--allow "<rule>" …] [--no-tests-hook]
```

The installer does the following:
- Installs the managed core in `.henshin/core/`: CORE, COLLABORATION, IMPROVEMENT, roles, hooks, templates and VERSION.
- Creates `.henshin/LEARNINGS.md` and `.henshin/evals/scenarios.local.json` if they're missing, and writes `.henshin/hooks.env`.
- Adds the managed block to `AGENTS.md` and the imports to `CLAUDE.md`, keeping existing text.
- Computes the merged `.claude/settings.json` (hooks, permissions, plugin pinned for teammates) but does **not** write it.

It prints JSON with what it created and changed, plus `settings`. If tests already fail, build the test command so those known failures don't block unrelated work (e.g. pytest `--deselect <id>`).

**b. Judgment part: write these yourself.**
- `.henshin/PROJECT.md` from `.henshin/core/templates/PROJECT.md`. Use real findings and answers, and leave no `{{…}}`.
- `.claude/agents/<lens>-reviewer.md` for each chosen reviewer, from `.henshin/core/templates/agent.md`. Each gets **3–5 checks specific to this repo**, taken from the findings (real paths, real surfaces), with no generic filler.
- `.claude/settings.json`: write the installer's `settings` object exactly as given.

Claude Code asks the human to approve writes under `.claude/`. That's intended: hooks that run commands are configured there, and the human should approve them in Claude Code's own prompt. Before the first of these writes, say so in one line. Never write `.claude/` files through a script.

Never copy this plugin's own `LEARNINGS.md` or `evals/` into the project: those are the harness's history, not the project's.

## 5. Verify
Run `python3 "PLUGIN/harness/verify.py" --repo .` and report its checks, one line each (✓/✗). It checks that:
- the core files are present;
- the `CLAUDE.md` imports and the `AGENTS.md` block are there;
- `PROJECT.md` is filled in;
- the reviewer files parse;
- the guard blocks a force-push to main and allows `--force-with-lease` on a branch;
- the tests hook runs;
- the hooks are registered in settings.

Add "– baseline eval: skipped (optional; costs money)". Fix any ✗ and run it again. If you can't fix one, say so plainly.

## 6. Commit and hand off
- New project: the initial commit goes on `main`. Otherwise, on "Write and commit": if needed, `git switch -c henshin/setup`; `git add` only the files setup wrote; commit `chore: set up henshin harness <version>`.
- End with at most 4 lines: what was set up, the commit or the uncommitted state, and the one command to undo (`git switch - && git branch -D henshin/setup`, or `git checkout -- . && git clean` on the listed files).
- If the human had a task waiting when setup was offered, say "Back to your task: …" and continue with it, following `.henshin/core/CORE.md` from now on.
