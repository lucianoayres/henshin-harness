#!/usr/bin/env python3
"""SessionStart hook (plugin-level): keep each repo's harness current without being asked.

Not set up:  offer /henshin:setup once (new-project wording in an empty repo or an empty
             folder). Silent in other non-git folders, or when this clone declined
             (<git-dir>/henshin-declined, never committed).
Set up:      1. refresh .henshin/core when the installed plugin is newer (never downgrades)
             2. offer a one-minute recalibration once a new project grows tests
             3. pick up unreflected events (fallback for repos without the Stop hook)
Prints at most one additionalContext; prints nothing when there is nothing to say.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent.parent
sys.path[:0] = [str(HERE), str(PLUGIN / "harness")]
import events  # noqa: E402

OFFER = (
    "The henshin harness plugin is installed but this repository is not set up "
    "(no .henshin/PROJECT.md). At the human's first request, before starting it, offer setup ONCE "
    "in two or three lines: {what} Options: [1] Set up now, then do your task "
    "(recommended) [2] Do the task first; offer again next session [3] Don't offer again in "
    "this clone. On 1 run /henshin:setup, then return to their task. On 3 create the empty file "
    "$(git rev-parse --git-dir)/henshin-declined. Never block or delay their task beyond this offer."
)
WHAT_EXISTING = ("setup reads the repo, asks 4 questions in one dialog and shows every file "
                 "before writing (about 2 minutes).")
WHAT_NEW = ("this looks like a new project, so setup turns their idea into a working start: "
            "one dialog, then a minimal app with a passing test, CI and a milestone plan, shown "
            "before anything is written (a few minutes).")
REFRESHED = ("henshin refreshed this repo's managed harness files (.henshin/core) from {old} to "
             "{new}. Mention it in one line at a natural moment and include those files in the "
             "next commit. Nothing the team owns was changed.")
RECALIBRATE = ("This project was set up by henshin before it had tests; it now does "
               "(detected: `{cmd}`). At a natural pause, offer once, in one line, a one-minute "
               "recalibration (/henshin:setup re-run mode) that turns on the tests gate and adds "
               "what the code now shows: hotspots, risky areas, reviewers.")


def git(cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def version_tuple(v):
    try:
        return tuple(int(x) for x in v.strip().split("."))
    except ValueError:
        return (0,)


def refresh_core(root):
    vfile = root / ".henshin" / "core" / "VERSION"
    old = vfile.read_text().strip() if vfile.exists() else "0"
    new = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    if version_tuple(new) <= version_tuple(old):
        return None
    import install
    w = install.Writer(root)
    install.install_core(w, new)
    install.install_entry_points(w)
    return REFRESHED.format(old=old, new=new)


def recalibration(root):
    env = root / ".henshin" / "hooks.env"
    if env.exists() and 'HENSHIN_TEST_CMD=""' not in env.read_text():
        return None
    state = events.state_dir(root)
    if not state or (state / "recalibrate-offered").exists():
        return None
    import detect
    cmd = detect.detect(root)["test_cmd"]
    if not cmd:
        return None
    (state / "recalibrate-offered").write_text(cmd)
    return RECALIBRATE.format(cmd=cmd)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or "."
    top = git(cwd, "rev-parse", "--show-toplevel")
    if not top:
        # a brand-new, completely empty folder is the one non-git place worth an offer
        if Path(cwd).resolve() != Path.home() and not any(Path(cwd).iterdir()):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                  "additionalContext": OFFER.format(what=WHAT_NEW + " It will run git init.")}}))
        return 0
    root = Path(top)
    notes = []
    if not (root / ".henshin" / "PROJECT.md").exists():
        if (Path(cwd, git(cwd, "rev-parse", "--git-dir")) / "henshin-declined").exists():
            return 0
        import detect
        new = detect.detect(root)["mode"] == "empty"
        notes.append(OFFER.format(what=WHAT_NEW if new else WHAT_EXISTING))
    else:
        for step in (refresh_core, recalibration, events.reflection_prompt):
            try:
                note = step(root)
            except Exception as e:  # never break a session over housekeeping
                note = None
                print(f"henshin: {step.__name__} skipped ({e})", file=sys.stderr)
            if note:
                notes.append(note)
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": "\n\n".join(notes)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
