#!/usr/bin/env python3
"""SessionStart hook (plugin-level): offer /henshin:setup once in repos that aren't set up.

Silent outside git, when .henshin/PROJECT.md exists, or when this clone declined
(<git-dir>/henshin-declined, which is never committed).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

OFFER = (
    "The henshin harness plugin is installed but this repository is not set up "
    "(no .henshin/PROJECT.md). At the human's first request, before starting it, offer setup ONCE "
    "in two or three lines: setup reads the repo, asks 4 questions in one dialog and shows "
    "every file before writing (about 2 minutes). Options: [1] Set up now, then do your task "
    "(recommended) [2] Do the task first; offer again next session [3] Don't offer again in "
    "this clone. On 1 run /henshin:setup, then return to their task. On 3 create the empty file "
    "$(git rev-parse --git-dir)/henshin-declined. Never block or delay their task beyond this offer."
)


def git(cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or "."
    root = git(cwd, "rev-parse", "--show-toplevel")
    if not root or (Path(root) / ".henshin" / "PROJECT.md").exists():
        return 0
    gitdir = Path(cwd, git(cwd, "rev-parse", "--git-dir"))
    if (gitdir / "henshin-declined").exists():
        return 0
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": OFFER}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
