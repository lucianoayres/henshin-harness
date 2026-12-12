"""Exercise the installed plugin in a disposable bind-mounted project; no model or login."""
import json
import os
import re
import subprocess
from pathlib import Path


def run(*args, payload=None, code=0):
    result = subprocess.run(args, input=json.dumps(payload) if payload is not None else None,
                            text=True, capture_output=True, check=False)
    assert result.returncode == code, (args, result.returncode, result.stdout, result.stderr)
    return result.stdout


assert os.getuid() == int(os.environ["EXPECT_UID"]) != 0
project = Path("/workspace")
assert not list(project.iterdir()), "The image must not populate a user's project."
plugins = json.loads(run("claude", "plugin", "list", "--json"))
plugin = next(p for p in plugins if p["id"] == "henshin@henshin-harness")
assert plugin["enabled"], plugin
installed = Path(plugin["installPath"])
run("claude", "plugin", "validate", str(installed))
assert (installed / "skills/setup/SKILL.md").is_file()
assert not (installed / "docs/development-learnings.md").exists()
assert not (installed / "LEARNINGS.md").exists()
assert not (installed / ".git").exists()
hooks = installed / "harness/hooks"
run("git", "init", "-q", "-b", "main")
offer = json.loads(run("python3", str(hooks / "session_start.py"), payload={"cwd": str(project)}))
assert "/henshin:setup" in offer["hookSpecificOutput"]["additionalContext"]

def install():
    return json.loads(run("python3", str(installed / "harness/install.py"),
                          "--repo", str(project), "--test-cmd", "python3 -m unittest -q"))

settings = install()
learnings = project / ".henshin/LEARNINGS.md"
assert not re.search(r"^## \d{4}-\d{2}-\d{2}", learnings.read_text(), re.M)
assert not (project / "LEARNINGS.md").exists()
assert not (project / ".claude/settings.json").exists(), "Installer must only propose settings."

# Disposable fixture: emulate the files the user approves during interactive setup.
(project / ".claude").mkdir()
(project / ".claude/settings.json").write_text(json.dumps(settings["settings"]))
(project / ".henshin/PROJECT.md").write_text("# Smoke project\nTemporary integration fixture.\n")
(project / "app.py").write_text("VALUE = 42\n")
(project / "test_app.py").write_text(
    "import unittest\nfrom app import VALUE\n"
    "class App(unittest.TestCase):\n    def test_value(self): self.assertEqual(VALUE, 42)\n")
run("git", "add", ".")
run("git", "-c", "user.name=Smoke", "-c", "user.email=smoke@example.invalid",
    "commit", "-qm", "Smoke fixture")
run("python3", str(installed / "harness/verify.py"), "--repo", str(project))
guard = project / ".henshin/core/hooks/guard_force_push.py"
run("python3", str(guard), payload={"cwd": str(project),
    "tool_input": {"command": "git push --force origin main"}}, code=2)
run("python3", str(guard), payload={"cwd": str(project),
    "tool_input": {"command": "git push --force-with-lease origin feature/example"}})

# The Stop gate must actually execute tests and reject a broken change.
(project / "app.py").write_text("VALUE = 0\n")
stop = project / ".henshin/core/hooks/tests_on_change.py"
blocked = json.loads(run("python3", str(stop), payload={"cwd": str(project)}))
assert blocked["decision"] == "block", blocked
(project / "app.py").write_text("VALUE = 42\n")
run("python3", str(stop), payload={"cwd": str(project), "stop_hook_active": True})
learnings.write_text(learnings.read_text() + "\n## Project lesson\nKeep our own history.\n")
install()
assert "Keep our own history." in learnings.read_text()
print("PASS: installed plugin loads, setup is clean, guard/tests gate work, and user learnings survive reruns.")
