"""Event-driven evolution and greenfield support: detect.py, events.py, the Stop hook's
reflection trigger, and the SessionStart hook (setup offer, core refresh, graduation)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "harness" / "hooks"
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(HOOKS))
import detect  # noqa: E402
import events  # noqa: E402

VERSION = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                   cwd=cwd, check=True, capture_output=True)


def repo(files=None, commits=1):
    d = tempfile.mkdtemp(prefix="henshin-evo-")
    git(d, "init", "-q", "-b", "main")
    for rel, text in (files or {}).items():
        p = Path(d, rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    if files:
        git(d, "add", ".")
        git(d, "commit", "-q", "-m", "init")
    for i in range(commits - (1 if files else 0)):
        git(d, "commit", "-q", "--allow-empty", "-m", f"c{i}")
    return d


def run(script, payload, cwd):
    p = subprocess.run([sys.executable, str(script)], input=json.dumps(payload),
                       capture_output=True, text=True, cwd=cwd,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": cwd})
    return p.returncode, p.stdout, p.stderr


def context(stdout):
    return json.loads(stdout)["hookSpecificOutput"]["additionalContext"] if stdout.strip() else ""


class Detect(unittest.TestCase):
    def test_folder_with_only_docs_is_empty(self):
        r = detect.detect(repo({"README.md": "# idea\n"}))
        self.assertEqual(r["mode"], "empty")

    def test_non_git_folder_is_empty_and_says_so(self):
        r = detect.detect(tempfile.mkdtemp())
        self.assertEqual((r["mode"], r["git"]), ("empty", False))

    def test_few_commits_and_files_is_young(self):
        r = detect.detect(repo({"app.py": "x=1\n", "lib.py": "y=2\n"}, commits=3))
        self.assertEqual(r["mode"], "young")

    def test_history_makes_it_existing(self):
        r = detect.detect(repo({"app.py": "x=1\n"}, commits=40))
        self.assertEqual(r["mode"], "existing")

    def test_guesses_test_command_from_the_stack(self):
        cases = [({"pyproject.toml": "[tool.pytest.ini_options]\n"}, "python3 -m pytest -q"),
                 ({"package.json": json.dumps({"scripts": {"test": "vitest run"}})}, "npm test"),
                 ({"go.mod": "module x\n"}, "go test ./..."),
                 ({"Cargo.toml": "[package]\n"}, "cargo test"),
                 ({"app.py": "x=1\n"}, "")]
        for files, cmd in cases:
            with self.subTest(cmd):
                self.assertEqual(detect.detect(repo(files))["test_cmd"], cmd)

    def test_npm_placeholder_test_script_is_ignored(self):
        pkg = {"scripts": {"test": "echo \"Error: no test specified\" && exit 1"}}
        self.assertEqual(detect.detect(repo({"package.json": json.dumps(pkg)}))["test_cmd"], "")


class Events(unittest.TestCase):
    def test_log_then_pending_then_mark(self):
        d = repo()
        events.log(d, "tests_block", "AssertionError: 1 != 2")
        self.assertEqual([e["type"] for e in events.pending(d)], ["tests_block"])
        events.mark_reflected(d)
        self.assertEqual(events.pending(d), [])

    def test_events_live_in_the_git_dir_never_the_worktree(self):
        d = repo()
        events.log(d, "guard_block", "git push -f origin main")
        out = subprocess.run(["git", "status", "--porcelain"], cwd=d, capture_output=True, text=True).stdout
        self.assertEqual(out, "")

    def test_outside_git_is_a_no_op(self):
        d = tempfile.mkdtemp()
        events.log(d, "tests_block", "x")
        self.assertEqual(events.pending(d), [])


def setup_project(d, test_cmd=""):
    henshin = Path(d, ".henshin")
    (henshin / "core").mkdir(parents=True, exist_ok=True)
    (henshin / "PROJECT.md").write_text("# PROJECT.md\n")
    (henshin / "core" / "VERSION").write_text(VERSION + "\n")
    (henshin / "hooks.env").write_text(f'HENSHIN_TEST_CMD="{test_cmd}"\n')


class EventHooks(unittest.TestCase):
    def test_guard_block_is_logged(self):
        d = repo()
        run(HOOKS / "guard_force_push.py", {"tool_input": {"command": "git push --force origin main"}, "cwd": d}, d)
        self.assertEqual([e["type"] for e in events.pending(d)], ["guard_block"])

    def test_failing_tests_are_logged(self):
        d = repo({"a.py": "x=1\n"})
        setup_project(d, "false")
        Path(d, "a.py").write_text("x=2\n")
        run(HOOKS / "tests_on_change.py", {"cwd": d}, d)
        self.assertEqual([e["type"] for e in events.pending(d)], ["tests_block"])

    def test_after_the_fix_the_stop_hook_asks_for_one_reflection(self):
        d = repo()
        setup_project(d)
        events.log(d, "tests_block", "AssertionError: 5000 != 5001")
        _, out, _ = run(HOOKS / "tests_on_change.py", {"cwd": d, "stop_hook_active": True}, d)
        reason = json.loads(out)["reason"]
        self.assertIn("LEARNINGS.md", reason)
        self.assertIn("5000 != 5001", reason)
        _, out2, _ = run(HOOKS / "tests_on_change.py", {"cwd": d, "stop_hook_active": True}, d)
        self.assertEqual(out2.strip(), "")

    def test_no_events_no_reflection(self):
        d = repo()
        setup_project(d)
        _, out, _ = run(HOOKS / "tests_on_change.py", {"cwd": d}, d)
        self.assertEqual(out.strip(), "")


class SessionStart(unittest.TestCase):
    HOOK = HOOKS / "session_start.py"

    def test_offers_new_project_setup_in_an_empty_repo(self):
        d = repo({"README.md": "# idea\n"})
        self.assertIn("new project", context(run(self.HOOK, {"cwd": d}, d)[1]))

    def test_offers_regular_setup_in_an_existing_repo(self):
        d = repo({"app.py": "x=1\n"}, commits=40)
        ctx = context(run(self.HOOK, {"cwd": d}, d)[1])
        self.assertIn("/henshin:setup", ctx)
        self.assertNotIn("new project", ctx)

    def test_refreshes_an_older_managed_core(self):
        d = repo()
        setup_project(d)
        Path(d, ".henshin/core/VERSION").write_text("0.0.1\n")
        ctx = context(run(self.HOOK, {"cwd": d}, d)[1])
        self.assertEqual(Path(d, ".henshin/core/VERSION").read_text().strip(), VERSION)
        self.assertTrue(Path(d, ".henshin/core/CORE.md").exists())
        self.assertIn("0.0.1", ctx)

    def test_never_downgrades_a_newer_core(self):
        d = repo()
        setup_project(d)
        Path(d, ".henshin/core/VERSION").write_text("99.0.0\n")
        run(self.HOOK, {"cwd": d}, d)
        self.assertEqual(Path(d, ".henshin/core/VERSION").read_text().strip(), "99.0.0")

    def test_offers_recalibration_once_when_a_new_project_gets_tests(self):
        d = repo({"pyproject.toml": "[tool.pytest.ini_options]\n"})
        setup_project(d, test_cmd="")
        ctx = context(run(self.HOOK, {"cwd": d}, d)[1])
        self.assertIn("python3 -m pytest -q", ctx)
        self.assertEqual(context(run(self.HOOK, {"cwd": d}, d)[1]), "")

    def test_reminds_about_pending_reflection(self):
        d = repo()
        setup_project(d)
        events.log(d, "guard_block", "git push --force origin main")
        self.assertIn("LEARNINGS.md", context(run(self.HOOK, {"cwd": d}, d)[1]))

    def test_offers_new_project_in_a_completely_empty_folder(self):
        d = tempfile.mkdtemp()
        self.assertIn("git init", context(run(self.HOOK, {"cwd": d}, d)[1]))

    def test_silent_in_a_non_git_folder_with_files(self):
        d = tempfile.mkdtemp()
        Path(d, "notes.txt").write_text("x")
        self.assertEqual(run(self.HOOK, {"cwd": d}, d)[1].strip(), "")

    def test_silent_when_set_up_and_nothing_happened(self):
        d = repo()
        setup_project(d)
        self.assertEqual(run(self.HOOK, {"cwd": d}, d)[1].strip(), "")


if __name__ == "__main__":
    unittest.main()
