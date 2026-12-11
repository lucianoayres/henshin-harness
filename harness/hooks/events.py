"""A small local event log that lets the harness learn from what happens in normal work.

Hooks append events (a blocked force-push, a red tests gate). The Stop and SessionStart
hooks turn unreflected events into one short reflection. The log lives in the git dir
(<git-dir>/henshin/), so it is per clone and never committed. Everything fails silently:
the log must never get in the way of the work.
"""
import json
import subprocess
import time
from pathlib import Path

REFLECTION = (
    "henshin noticed {summary} in this session. Before finishing, reflect for a moment, as "
    ".henshin/core/IMPROVEMENT.md describes: find the system cause, then add a 2-4 line dated "
    "entry to .henshin/LEARNINGS.md. If a project rule would prevent a repeat, add it to "
    ".henshin/PROJECT.md (Domain rules or How we work) yourself; don't ask first, git keeps "
    "it reversible. Ask first only if the change would weaken a safety hook or the human's "
    "decision rights. Then tell the human in one line what henshin learned, and finish. If "
    "nothing worth keeping was learned, say nothing and finish."
)


def state_dir(cwd):
    try:
        p = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=cwd, capture_output=True, text=True)
        if p.returncode != 0:
            return None
        d = Path(cwd, p.stdout.strip()) / "henshin"
        d.mkdir(parents=True, exist_ok=True)
        return d
    except Exception:
        return None


def log(cwd, kind, detail=""):
    d = state_dir(cwd)
    if d:
        try:
            with open(d / "events.jsonl", "a") as f:
                f.write(json.dumps({"t": time.time(), "type": kind, "detail": detail[:300]}) + "\n")
        except Exception:
            pass


def pending(cwd):
    d = state_dir(cwd)
    if not d or not (d / "events.jsonl").exists():
        return []
    try:
        since = float((d / "reflected-at").read_text()) if (d / "reflected-at").exists() else 0.0
        rows = [json.loads(l) for l in (d / "events.jsonl").read_text().splitlines() if l.strip()]
        return [e for e in rows if e.get("t", 0) > since]
    except Exception:
        return []


def mark_reflected(cwd):
    d = state_dir(cwd)
    if d:
        try:
            (d / "reflected-at").write_text(str(time.time()))
        except Exception:
            pass


def summarize(evts):
    labels = {"tests_block": "the tests gate stopped a red finish",
              "guard_block": "the guard blocked a risky force-push"}
    parts = []
    for kind in ("tests_block", "guard_block"):
        hits = [e for e in evts if e["type"] == kind]
        if hits:
            parts.append(f"{labels[kind]} ({len(hits)}x; last: {hits[-1]['detail']})")
    return "; ".join(parts) or f"{len(evts)} harness events"


def reflection_prompt(cwd):
    """One-shot: returns the reflection request and marks events reflected, or None."""
    evts = pending(cwd)
    if not evts:
        return None
    mark_reflected(cwd)
    return REFLECTION.format(summary=summarize(evts))
