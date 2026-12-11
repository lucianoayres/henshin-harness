#!/usr/bin/env python3
"""Check that an henshin setup works. Prints JSON [{check, ok, detail}]; exit 1 if any check fails."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CORE = ["CORE.md", "COLLABORATION.md", "IMPROVEMENT.md", "VERSION", "hooks/guard_force_push.py",
        "hooks/tests_on_change.py", "templates/PROJECT.md", "templates/agent.md"]


def hook(repo, name, payload):
    return subprocess.run([sys.executable, str(repo / ".henshin/core/hooks" / name)], input=json.dumps(payload),
                          capture_output=True, text=True, cwd=repo, timeout=300).returncode


def checks(repo):
    r = []
    add = lambda name, ok, detail="": r.append({"check": name, "ok": bool(ok), "detail": detail})
    missing = [f for f in CORE if not (repo / ".henshin/core" / f).exists()]
    add("core files", not missing, "missing: " + ", ".join(missing) if missing else "")
    claude = (repo / "CLAUDE.md").read_text() if (repo / "CLAUDE.md").exists() else ""
    add("CLAUDE.md imports", all(i in claude for i in ["@AGENTS.md", "@.henshin/core/CORE.md", "@.henshin/PROJECT.md"]))
    agents = (repo / "AGENTS.md").read_text() if (repo / "AGENTS.md").exists() else ""
    add("AGENTS.md block", "henshin:begin" in agents and "henshin:end" in agents)
    project = repo / ".henshin/PROJECT.md"
    add("PROJECT.md filled", project.exists() and "{{" not in project.read_text(),
        "" if project.exists() else "missing")
    bad = []
    for f in sorted((repo / ".claude/agents").glob("*.md")) if (repo / ".claude/agents").exists() else []:
        m = re.match(r"---\n(.*?)\n---", f.read_text(), re.S)
        if not m or not re.search(r"^name:\s*\S", m.group(1), re.M) or not re.search(r"^description:\s*\S", m.group(1), re.M):
            bad.append(f.name)
    add("reviewers parse", not bad, "bad frontmatter: " + ", ".join(bad) if bad else "")
    if not missing:
        add("guard blocks force-push to main",
            hook(repo, "guard_force_push.py", {"tool_input": {"command": "git push --force origin main"}, "cwd": str(repo)}) == 2)
        add("guard allows lease on a branch",
            hook(repo, "guard_force_push.py", {"tool_input": {"command": "git push --force-with-lease origin feat/x"}, "cwd": str(repo)}) == 0)
        add("tests hook runs", hook(repo, "tests_on_change.py", {"cwd": str(repo)}) == 0)
    env = (repo / ".henshin/hooks.env").read_text() if (repo / ".henshin/hooks.env").exists() else ""
    tests_on = bool(re.search(r'^HENSHIN_TEST_CMD="[^"]+"', env, re.M))
    try:
        hooks = json.loads((repo / ".claude/settings.json").read_text()).get("hooks", {})
    except Exception:
        hooks = {}
    cmds = lambda ev: " ".join(h.get("command", "") for e in hooks.get(ev, []) for h in e.get("hooks", []))
    add("settings hooks", "guard_force_push.py" in cmds("PreToolUse") and (("tests_on_change.py" in cmds("Stop")) or not tests_on),
        "tests hook on" if tests_on else "tests hook off")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    result = checks(Path(ap.parse_args().repo).resolve())
    print(json.dumps(result, indent=2))
    return 0 if all(c["ok"] for c in result) else 1


if __name__ == "__main__":
    sys.exit(main())
