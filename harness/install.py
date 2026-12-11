#!/usr/bin/env python3
"""Mechanical half of /henshin:setup (and later /henshin:update): idempotent file installs and merges.

Managed (always replaced): .henshin/core/**, the henshin block in AGENTS.md, henshin hook entries.
Project-owned (created once, never overwritten): .henshin/LEARNINGS.md, .henshin/evals/scenarios.local.json.
Judgment files (.henshin/PROJECT.md, .claude/agents/*) are written by the agent, not here.
.claude/settings.json is merged here but NOT written: the agent writes it with its normal tools,
so Claude Code asks the human to approve hooks in its own prompt.
Prints JSON: {"version", "created", "changed", "settings_path", "settings"}.
"""
import argparse
import json
import re
import shutil
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
TPL = PLUGIN / "harness" / "templates"
GUARD_CMD = 'python3 "$CLAUDE_PROJECT_DIR/.henshin/core/hooks/guard_force_push.py"'
TESTS_CMD = 'python3 "$CLAUDE_PROJECT_DIR/.henshin/core/hooks/tests_on_change.py"'
CLAUDE_HEADING = "# Harness (managed by henshin)"
BLOCK_RE = re.compile(r"<!-- henshin:begin.*?<!-- henshin:end -->\n?", re.S)


class Writer:
    def __init__(self, repo):
        self.repo, self.created, self.changed = repo, [], []

    def write(self, rel, text, mode=None):
        path = self.repo / rel
        before = path.read_text() if path.exists() else None
        if before == text:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        if mode:
            path.chmod(mode)
        (self.changed if before is not None else self.created).append(rel)

    def write_once(self, rel, text):
        if not (self.repo / rel).exists():
            self.write(rel, text)


def install_core(w, version):
    w.write(".henshin/core/CORE.md", (PLUGIN / "AGENTS.md").read_text())
    for name in ("COLLABORATION.md", "IMPROVEMENT.md"):
        w.write(f".henshin/core/{name}", (PLUGIN / name).read_text())
    for role in sorted((PLUGIN / "harness" / "roles").glob("*.md")):
        w.write(f".henshin/core/roles/{role.name}", role.read_text())
    for hook in ("guard_force_push.py", "tests_on_change.py", "events.py"):
        w.write(f".henshin/core/hooks/{hook}", (PLUGIN / "harness" / "hooks" / hook).read_text(), 0o755)
    for tpl in ("PROJECT.md", "agent.md", "adr.md", "plan.md"):
        w.write(f".henshin/core/templates/{tpl}", (TPL / tpl).read_text())
    w.write(".henshin/core/VERSION", version + "\n")


def install_project_files(w, test_cmd):
    w.write_once(".henshin/LEARNINGS.md", (TPL / "LEARNINGS.md").read_text())
    w.write_once(".henshin/evals/scenarios.local.json", "[]\n")
    env = w.repo / ".henshin" / "hooks.env"
    lines = [l for l in (env.read_text().splitlines() if env.exists() else []) if not l.startswith("HENSHIN_TEST_CMD=")]
    w.write(".henshin/hooks.env", "\n".join([f'HENSHIN_TEST_CMD="{test_cmd}"', *lines]) + "\n")


def install_entry_points(w):
    block = (TPL / "AGENTS.block.md").read_text()
    agents = w.repo / "AGENTS.md"
    if not agents.exists():
        w.write("AGENTS.md", "# AGENTS.md\n\n" + block)
    else:
        text = agents.read_text()
        new = BLOCK_RE.sub(lambda _: block, text) if BLOCK_RE.search(text) else text.rstrip("\n") + "\n\n" + block
        w.write("AGENTS.md", new)
    imports = f"{CLAUDE_HEADING}\n@AGENTS.md\n@.henshin/core/CORE.md\n@.henshin/PROJECT.md\n"
    claude = w.repo / "CLAUDE.md"
    text = claude.read_text() if claude.exists() else ""
    if CLAUDE_HEADING not in text:
        w.write("CLAUDE.md", (text.rstrip("\n") + "\n\n" if text else "") + imports)


def merge_settings(repo, ask, allow, tests_hook):
    path = repo / ".claude" / "settings.json"
    s = json.loads(path.read_text()) if path.exists() else {}
    perms = s.setdefault("permissions", {})
    for key, items in (("ask", ask), ("allow", allow)):
        if items:
            cur = perms.setdefault(key, [])
            cur += [i for i in items if i not in cur]
    hooks = s.setdefault("hooks", {})

    def set_hook(event, cmd, on, matcher=None):
        entries = [e for e in hooks.get(event, []) if not any(h.get("command") == cmd for h in e.get("hooks", []))]
        if on:
            entry = {"hooks": [{"type": "command", "command": cmd}]}
            if matcher:
                entry = {"matcher": matcher, **entry}
            entries.append(entry)
        if entries:
            hooks[event] = entries
        else:
            hooks.pop(event, None)

    set_hook("PreToolUse", GUARD_CMD, True, matcher="Bash")
    set_hook("Stop", TESTS_CMD, tests_hook)
    s.setdefault("enabledPlugins", {})["henshin@henshin-harness"] = True
    s.setdefault("extraKnownMarketplaces", {})["henshin-harness"] = {
        "source": {"source": "github", "repo": "lucianoayres/henshin-harness"}}
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--test-cmd", default="", help="fast test command for the Stop hook; empty disables it")
    ap.add_argument("--ask", action="append", default=[], help="permission rule to require asking (repeatable)")
    ap.add_argument("--allow", action="append", default=[], help="permission rule to allow (repeatable)")
    ap.add_argument("--no-tests-hook", action="store_true")
    a = ap.parse_args()
    version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    w = Writer(Path(a.repo).resolve())
    install_core(w, version)
    install_project_files(w, a.test_cmd)
    install_entry_points(w)
    settings = merge_settings(w.repo, a.ask, a.allow, not a.no_tests_hook)
    print(json.dumps({"version": version, "created": w.created, "changed": w.changed,
                      "settings_path": ".claude/settings.json", "settings": settings}, indent=2))


if __name__ == "__main__":
    main()
