#!/usr/bin/env python3
"""Stop hook: if code changed and tests fail, keep the agent working.

Reads HENSHIN_TEST_CMD (and optional HENSHIN_TEST_TIMEOUT, seconds) from .henshin/hooks.env.
Ignores docs and harness-only changes. Never blocks twice in a row (stop_hook_active).
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = (".henshin/", ".claude/", "docs/")
SKIP_EXT = (".md", ".txt", ".rst")


def load_env(root):
    env = {}
    f = root / ".henshin" / "hooks.env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = " ".join(shlex.split(v)) if v.strip() else ""
    return env


def code_changed(root):
    out = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=root,
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        path = line[3:].split(" -> ")[-1].strip('"')
        if not path.startswith(SKIP_DIRS) and not path.endswith(SKIP_EXT):
            return True
    return False


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get("stop_hook_active"):
        return 0
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")
    env = load_env(root)
    cmd = env.get("HENSHIN_TEST_CMD", "")
    if not cmd or not code_changed(root):
        return 0
    try:
        p = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True,
                           timeout=int(env.get("HENSHIN_TEST_TIMEOUT", "180")))
    except subprocess.TimeoutExpired:
        print(f"henshin: tests timed out ({cmd}); not blocking.", file=sys.stderr)
        return 0
    if p.returncode != 0:
        tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-30:])
        print(json.dumps({"decision": "block", "reason":
              f"Tests fail after your changes ({cmd}):\n{tail}\n"
              "Fix them before finishing, or tell the human why they should stay red."}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
