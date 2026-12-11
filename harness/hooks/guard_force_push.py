#!/usr/bin/env python3
"""PreToolUse(Bash) hook: block force-pushes that can destroy shared history.

- Any force push (--force, -f, --force-with-lease, +refspec) to main/master: blocked.
- Plain --force / -f / +refspec elsewhere: blocked, suggesting --force-with-lease.
- --force-with-lease to other branches, and normal pushes: allowed.
Exit 2 blocks the call; stderr is shown to the agent.
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import events
except Exception:  # the guard must work even without the event log
    events = None

PROTECTED = {"main", "master"}


def current_branch(cwd):
    try:
        return subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd,
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return ""


def check_push(args, cwd):
    """args: tokens after 'git push'. Returns an error message or None."""
    lease = any(a.startswith("--force-with-lease") for a in args)
    hard = any(a in ("--force", "-f") or (re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) is not None) for a in args)
    positional = [a for a in args if not a.startswith("-")]
    refspecs = positional[1:]
    plus = any(r.startswith("+") for r in refspecs)
    if not (lease or hard or plus):
        return None
    targets = {r.lstrip("+").split(":")[-1].removeprefix("refs/heads/") for r in refspecs}
    if not targets:
        targets = {current_branch(cwd)}
    if targets & PROTECTED:
        return (f"Blocked by henshin: force-push to {', '.join(sorted(targets & PROTECTED))} rewrites shared history. "
                "Ask the human first; if they agree, they can run it themselves.")
    if hard or plus:
        return "Blocked by henshin: plain force-push. Use --force-with-lease so you can't overwrite commits you haven't seen."
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        print("henshin guard: unreadable hook input; allowing.", file=sys.stderr)
        return 0
    command = (data.get("tool_input") or {}).get("command", "")
    cwd = data.get("cwd") or None
    for segment in re.split(r"&&|\|\||;|\|", command):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        for i in range(len(tokens) - 1):
            if tokens[i] == "git" and "push" in tokens[i + 1:i + 4]:
                j = tokens.index("push", i + 1)
                msg = check_push(tokens[j + 1:], cwd)
                if msg:
                    if events:
                        events.log(cwd or ".", "guard_block", segment.strip())
                    print(msg, file=sys.stderr)
                    return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
