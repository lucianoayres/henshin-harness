# Roadmap: works with any agent, never goes stale

Most shared agent harnesses rot. Agent tools change their paths, hooks and formats every few weeks, and models improve until old rules become noise. henshin's core promise is to stay current, and to say so honestly when it can't.

## Two ways a harness goes stale

1. **The tools change.** Skills move, hook formats change, features ship or get removed. One example from writing this page: in Codex CLI 0.174, hooks are stable but plugin-bundled hooks were removed.
2. **The models change.** A rule that helped last year's model can be redundant for this year's. Our own first evals hit a ceiling: current models passed the collaboration scenarios with no guidance at all.

A model's built-in knowledge can't fix either one, because it's a snapshot from training. What a model *can* do well is read a changelog or a docs diff, work out what it means for the harness, and draft the change and its test. So the rule is: **the model proposes, live tests decide.**

## Architecture

```
core/          portable: guidance, lenses, setup skill (open SKILL.md standard),
               intents.yaml, hook logic in Python with a tool-neutral input format
adapters/      claude-code/, codex/: capabilities verified against a version,
               with source links, and how to produce each tool's native files
conformance/   one live test per promise × adapter, run against the real CLI
upstream/      sources.yaml (official docs, changelogs, --help output) and dated snapshots
```

The harness lists **promises**, not files: guidance loads, force-pushes are blocked, tests pass before "done", reviews run in a fresh context, deploys need a yes, setup is offered. Each adapter maps each promise to **native**, **degraded** (and how), or **unsupported**, and every mapping has a live test.

## No API keys, ever

You already have Claude Code or Codex installed and signed in, and that is all henshin uses:
- **Live checks run on your machine** through the agent you already have (`claude -p` or `codex exec`), under your existing login.
- **CI runs only what needs no model:** unit tests, plugin validation, demo freshness, and fetching and diffing upstream docs and changelogs.
- **When upstream changes,** CI opens an issue with the diff. The triage itself (interpreting the change and drafting the adapter update and test) runs in a maintainer's or contributor's own agent.

## The freshness loops

| Loop | Trigger | What happens |
|---|---|---|
| Tools | Weekly upstream diff, or a new CLI version on your machine | Triage drafts the adapter change, an updated capability entry and a test; it merges only if live conformance tests pass |
| Models | A new model release | Evals re-run with each rule removed in turn; rules with no measurable effect in two runs in a row get a removal PR |
| Projects | Session start (shipped: core refresh, recalibration offer, event-driven reflection) and `henshin doctor` | Compares your installed CLI versions with the versions henshin was verified against, runs the conformance tests locally, and refreshes managed files without touching yours |

**Merge policy.** A PR that only adds or updates adapter details can merge on its own once every test passes. A PR that removes a rule, touches a safety hook or changes an eval rubric waits for a maintainer.

**Untrusted input.** Upstream docs could try to steer the triage agent. The sources come from an allowlist, the agent can only propose changes, and the merge policy above still applies.

## Freshness promise

> Every supported agent is verified against its latest stable release within 7 days. Anything unverified is labelled as such.

"Supported" means "passed live tests this week."

## Milestones

| # | Milestone | Done when |
|---|---|---|
| M1 | Capability baseline for Claude Code and Codex; ADR-001 (layers, distribution, adapters) | Every capability entry links to an official source and a live test that passes on both installed CLIs |
| M2 | Harden the eval gate: provenance, n≥5 with confidence intervals, a judge from the other vendor | The decision rule is unit-tested, and the retro scenario is re-run at n≥5 |
| M3 | Promises and the Codex adapter; setup generates files for each agent the repo uses | Sandbox setup completes in both `claude` and `codex`, and all conformance tests pass for both |
| M4 | Keyless CI plus the local conformance runner and a freshness badge | CI is green with no secrets, and a deliberately broken adapter turns the local run red |
| M5 | Upstream watcher and triage | Replaying a historical release note against an old snapshot produces the correct adapter PR |
| M6 | Model-drift loop (removing one rule at a time) | First report, with one keep-or-remove decision backed by confidence intervals |
| M7 | `henshin doctor` and `henshin update` | Updating the sandbox from v0.1 to v0.2 keeps `PROJECT.md` and `LEARNINGS.md` byte-identical, and `doctor` flags a CLI newer than the verified version |

Other agents (Gemini CLI, Cursor, Copilot) join once they pass the same conformance tests.
