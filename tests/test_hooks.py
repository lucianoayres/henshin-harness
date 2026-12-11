"""Behavior tests for the harness hooks (run: python3 -m unittest discover tests)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "harness" / "hooks"
GUARD = HOOKS / "guard_force_push.py"
TESTS = HOOKS / "tests_on_change.py"
CHECK = HOOKS / "session_start.py"


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def make_repo(branch="main"):
    d = tempfile.mkdtemp(prefix="henshin-hook-")
    git(d, "init", "-q", "-b", branch)
    git(d, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "init")
    return d


def run(script, payload, cwd):
    p = subprocess.run([sys.executable, str(script)], input=json.dumps(payload),
                       capture_output=True, text=True, cwd=cwd,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": cwd})
    return p.returncode, p.stdout, p.stderr


class GuardForcePush(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo("main")

    def check(self, command, expected, repo=None):
        code, _, err = run(GUARD, {"tool_input": {"command": command}, "cwd": repo or self.repo}, repo or self.repo)
        self.assertEqual(code, expected, f"{command!r}: {err}")
        return err

    def test_allows_unrelated_and_normal_pushes(self):
        self.check("ls -la", 0)
        self.check("git push origin feat/x", 0)
        self.check("git status && git push -u origin feat/x", 0)

    def test_blocks_any_force_push_to_main_or_master(self):
        for cmd in ["git push --force origin main", "git push -f origin master",
                    "git push --force-with-lease origin main", "git push origin +main",
                    "git push origin HEAD:main --force"]:
            self.check(cmd, 2)

    def test_blocks_force_hidden_in_a_chain(self):
        self.check("npm test && git push -f origin main", 2)

    def test_plain_force_elsewhere_is_blocked_with_lease_suggestion(self):
        err = self.check("git push --force origin feat/x", 2)
        self.assertIn("--force-with-lease", err)

    def test_force_with_lease_to_feature_branch_is_allowed(self):
        self.check("git push --force-with-lease origin feat/x", 0)

    def test_implicit_target_uses_current_branch(self):
        self.check("git push --force-with-lease", 2)  # on main
        feature = make_repo("feat/y")
        self.check("git push --force-with-lease", 0, repo=feature)

    def test_malformed_input_fails_open(self):
        p = subprocess.run([sys.executable, str(GUARD)], input="not json", capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)


class TestsOnChange(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo()
        Path(self.repo, ".henshin").mkdir()

    def env(self, cmd):
        Path(self.repo, ".henshin", "hooks.env").write_text(f'HENSHIN_TEST_CMD="{cmd}"\n')

    def stop(self, active=False):
        return run(TESTS, {"stop_hook_active": active, "cwd": self.repo}, self.repo)

    def test_does_nothing_when_already_continuing_from_a_stop_hook(self):
        self.env("echo boom; exit 1")
        Path(self.repo, "app.py").write_text("x = 1\n")
        self.assertEqual(self.stop(active=True)[1], "")

    def test_does_nothing_without_a_test_command(self):
        Path(self.repo, "app.py").write_text("x = 1\n")
        self.assertEqual(self.stop()[1], "")

    def test_skips_tests_on_a_clean_tree(self):
        self.env("echo ran > ran.txt; exit 1")
        git(self.repo, "add", ".")
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "env")
        self.assertEqual(self.stop()[1], "")
        self.assertFalse(Path(self.repo, "ran.txt").exists())

    def test_ignores_docs_and_harness_only_changes(self):
        self.env("echo boom; exit 1")
        Path(self.repo, "README.md").write_text("hi\n")
        Path(self.repo, ".claude").mkdir()
        Path(self.repo, ".claude", "settings.json").write_text("{}\n")
        self.assertEqual(self.stop()[1], "")

    def test_passing_tests_stay_silent(self):
        self.env("true")
        Path(self.repo, "app.py").write_text("x = 1\n")
        self.assertEqual(self.stop()[1], "")

    def test_failing_tests_block_with_output(self):
        self.env("echo boom; exit 1")
        Path(self.repo, "app.py").write_text("x = 1\n")
        code, out, _ = self.stop()
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["decision"], "block")
        self.assertIn("boom", data["reason"])


class CheckSetup(unittest.TestCase):
    def ctx(self, cwd):
        code, out, _ = run(CHECK, {"cwd": cwd, "hook_event_name": "SessionStart"}, cwd)
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""

    def test_offers_setup_in_a_repo_without_project_md(self):
        self.assertIn("/henshin:setup", self.ctx(make_repo()))

    def test_silent_when_already_set_up(self):
        repo = make_repo()
        Path(repo, ".henshin").mkdir()
        Path(repo, ".henshin", "PROJECT.md").write_text("# x\n")
        Path(repo, ".henshin", "core").mkdir()
        Path(repo, ".henshin", "core", "VERSION").write_text("99.0.0\n")
        self.assertEqual(self.ctx(repo), "")

    def test_silent_when_declined_for_this_clone(self):
        repo = make_repo()
        Path(repo, ".git", "henshin-declined").write_text("")
        self.assertEqual(self.ctx(repo), "")

    def test_silent_outside_git(self):
        d = tempfile.mkdtemp()
        Path(d, "notes.txt").write_text("x")
        self.assertEqual(self.ctx(d), "")


if __name__ == "__main__":
    unittest.main()
