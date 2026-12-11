#!/usr/bin/env python3
"""Mechanical half of /ebe:setup (and later /ebe:update): idempotent file installs and merges.

Managed (always replaced): .ebe/core/**, the ebe block in AGENTS.md, ebe hook entries.
Project-owned (created once, never overwritten): .ebe/LEARNINGS.md, .ebe/evals/scenarios.local.json.
Judgment files (.ebe/PROJECT.md, .claude/agents/*) are written by the agent, not here.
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
GUARD_CMD = 'python3 "$CLAUDE_PROJECT_DIR/.ebe/core/hooks/guard_force_push.py"'
TESTS_CMD = 'python3 "$CLAUDE_PROJECT_DIR/.ebe/core/hooks/tests_on_change.py"'
CLAUDE_HEADING = "# Harness (managed by ebe)"
BLOCK_RE = re.compile(r"<!-- ebe:begin.*?<!-- ebe:end -->\n?", re.S)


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
    w.write(".ebe/core/CORE.md", (PLUGIN / "AGENTS.md").read_text())
    for name in ("COLLABORATION.md", "IMPROVEMENT.md"):
        w.write(f".ebe/core/{name}", (PLUGIN / name).read_text())
    for role in sorted((PLUGIN / "harness" / "roles").glob("*.md")):
        w.write(f".ebe/core/roles/{role.name}", role.read_text())
    for hook in ("guard_force_push.py", "tests_on_change.py"):
        w.write(f".ebe/core/hooks/{hook}", (PLUGIN / "harness" / "hooks" / hook).read_text(), 0o755)
    for tpl in ("PROJECT.md", "agent.md"):
        w.write(f".ebe/core/templates/{tpl}", (TPL / tpl).read_text())
    w.write(".ebe/core/VERSION", version + "\n")


def install_project_files(w, test_cmd):
    w.write_once(".ebe/LEARNINGS.md", (TPL / "LEARNINGS.md").read_text())
    w.write_once(".ebe/evals/scenarios.local.json", "[]\n")
    env = w.repo / ".ebe" / "hooks.env"
    lines = [l for l in (env.read_text().splitlines() if env.exists() else []) if not l.startswith("EBE_TEST_CMD=")]
    w.write(".ebe/hooks.env", "\n".join([f'EBE_TEST_CMD="{test_cmd}"', *lines]) + "\n")


def install_entry_points(w):
    block = (TPL / "AGENTS.block.md").read_text()
    agents = w.repo / "AGENTS.md"
    if not agents.exists():
        w.write("AGENTS.md", "# AGENTS.md\n\n" + block)
    else:
        text = agents.read_text()
        new = BLOCK_RE.sub(lambda _: block, text) if BLOCK_RE.search(text) else text.rstrip("\n") + "\n\n" + block
        w.write("AGENTS.md", new)
    imports = f"{CLAUDE_HEADING}\n@AGENTS.md\n@.ebe/core/CORE.md\n@.ebe/PROJECT.md\n"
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
    s.setdefault("enabledPlugins", {})["ebe@evidence-based-engineering"] = True
    s.setdefault("extraKnownMarketplaces", {})["evidence-based-engineering"] = {
        "source": {"source": "github", "repo": "lucianoayres/evidence-based-engineering"}}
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
