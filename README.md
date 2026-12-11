# evidence-based-engineering

A drop-in `AGENTS.md` for AI coding agents: research-backed engineering principles (TDD, small batches, hotspot-driven refactoring, deep modules, test quality over coverage, reviewable changes, reversibility).

It is written as a **refinement layer**: it sharpens the agent's judgment without limiting it to the listed rules.

## Files

- `AGENTS.md`: engineering principles and the working loop (entry point).
- `COLLABORATION.md`: how the agent works with the human as a teammate rather than an order-taker: decision rights, disagree-and-commit, anti-sycophancy, calibrated confidence, and when to ask.

- `IMPROVEMENT.md`: retrospectives and self-evolution. Lessons become eval scenarios, and guidance changes are kept only if they pass the evals without regressions.
- `LEARNINGS.md`: append-only log of team learnings.
- `evals/`: A/B behavioral evals (with and without the guidance files) graded by an LLM judge. Run `python3 evals/harness.py`; unit tests via `cd evals && python3 -m unittest`.

## Usage

Copy both files into a repository root (or merge them into existing ones). Project-specific instructions take precedence.
