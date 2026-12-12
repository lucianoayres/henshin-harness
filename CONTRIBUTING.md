# Contributing

## Develop

```bash
python3 -m unittest discover tests && (cd evals && python3 -m unittest test_harness)
```

```bash
claude plugin validate .
```

For the Docker integration, with `claude-code-docker` cloned beside this repository:

```bash
./scripts/docker-build.sh
./scripts/docker-test.sh
```

Try your changes on the sandbox without installing:

```bash
examples/make-sandbox.sh && cd ~/henshin-sandbox/harbor-bookings && claude --plugin-dir ~/henshin-harness
```

After changing a hook or a demo script, rebuild the demos (a test fails if they're stale). After changing the logo or diagram scripts, rebuild them (it needs the Lato and Noto Sans CJK fonts).

```bash
python3 docs/demos/build.py
```

```bash
python3 docs/assets/build_logo.py && python3 docs/assets/build_diagram.py
```

## Repository map

| Path | What it is |
|---|---|
| `AGENTS.md`, `COLLABORATION.md`, `IMPROVEMENT.md` | The guidance (installed into projects as `.henshin/core/`) |
| `skills/setup/` | The `/henshin:setup` process, for existing and new projects |
| `hooks/hooks.json` | The plugin's SessionStart hook |
| `harness/hooks/` | The session hook, force-push guard, tests gate and event log |
| `harness/detect.py`, `install.py`, `verify.py` | The mechanical parts of setup: classify the repo, install files, check the result |
| `harness/roles/`, `harness/templates/` | Reviewer lenses, plus templates for PROJECT, ADR, plan and reviewers |
| `evals/` | A/B behavioral evals of the guidance |
| `docs/` | Docs, the demo generator and the logo |
| `LEARNINGS.md` | Clean starter explaining where project learnings belong |
| `docs/development-learnings.md` | This harness's development history (never copied into projects) |
| `docker/`, `scripts/docker-*.sh` | Claude Code Docker image, launch helpers, and integration smoke test |

## Changing the guidance

Treat it like code: reproduce the problem with an eval scenario, change the guidance, run every scenario, and record the result in [docs/development-learnings.md](docs/development-learnings.md). This is the maintainers' log; keep the starter and project template free of Henshin's development history. See [IMPROVEMENT.md](IMPROVEMENT.md).
