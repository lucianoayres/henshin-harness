#!/usr/bin/env python3
"""Stop hook: if code changed and tests fail, keep the agent working; then learn from it.

Reads HENSHIN_TEST_CMD (and optional HENSHIN_TEST_TIMEOUT, seconds) from .henshin/hooks.env.
Ignores docs and harness-only changes. Never re-runs tests while already continuing from a
stop hook (stop_hook_active). Failures are logged as events; once the work is green again,
it asks for one short reflection on what the gate caught (one-shot, so it can't loop).
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import events
except Exception:
    events = None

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
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")
    if data.get("stop_hook_active"):
        return reflect(root)
    env = load_env(root)
    cmd = env.get("HENSHIN_TEST_CMD", "")
    if not cmd or not code_changed(root):
        return reflect(root)
    try:
        p = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True,
                           timeout=int(env.get("HENSHIN_TEST_TIMEOUT", "180")))
    except subprocess.TimeoutExpired:
        print(f"henshin: tests timed out ({cmd}); not blocking.", file=sys.stderr)
        return 0
    if p.returncode != 0:
        lines = (p.stdout + p.stderr).strip().splitlines()
        tail = "\n".join(lines[-30:])
        if events:
            groups = ([l for l in lines if "Error" in l], [l for l in lines if "assert" in l.lower()],
                      [l for l in lines if "FAIL" in l], lines or [cmd])
            events.log(root, "tests_block", next(g for g in groups if g)[-1].strip())
        print(json.dumps({"decision": "block", "reason":
              f"Tests fail after your changes ({cmd}):\n{tail}\n"
              "Fix them before finishing, or tell the human why they should stay red."}))
        return 0
    return reflect(root)


def reflect(root):
    prompt = events.reflection_prompt(root) if events else None
    if prompt:
        print(json.dumps({"decision": "block", "reason": prompt}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
