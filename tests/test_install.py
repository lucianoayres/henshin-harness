"""Behavior tests for harness/install.py: the mechanical half of /henshin:setup."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALL = ROOT / "harness" / "install.py"


def install(repo, *args):
    p = subprocess.run([sys.executable, str(INSTALL), "--repo", repo, *args],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise AssertionError(p.stderr)
    return json.loads(p.stdout)


class Install(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="henshin-install-")
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.p = lambda *parts: Path(self.repo, *parts)

    def test_installs_managed_core_with_version_and_executable_hooks(self):
        install(self.repo, "--test-cmd", "pytest -q")
        self.assertEqual(self.p(".henshin/core/CORE.md").read_text(), (ROOT / "AGENTS.md").read_text())
        for f in ["COLLABORATION.md", "IMPROVEMENT.md", "roles/security.md", "roles/testing.md",
                  "templates/PROJECT.md", "templates/agent.md"]:
            self.assertTrue(self.p(".henshin/core", f).exists(), f)
        version = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
        self.assertEqual(self.p(".henshin/core/VERSION").read_text().strip(), version)
        self.assertTrue(os.access(self.p(".henshin/core/hooks/guard_force_push.py"), os.X_OK))
        self.assertIn('HENSHIN_TEST_CMD="pytest -q"', self.p(".henshin/hooks.env").read_text())

    def test_project_files_come_from_templates_not_the_harness_history(self):
        install(self.repo)
        self.assertEqual(self.p(".henshin/LEARNINGS.md").read_text(),
                         (ROOT / "harness/templates/LEARNINGS.md").read_text())
        self.assertEqual(json.loads(self.p(".henshin/evals/scenarios.local.json").read_text()), [])

    def test_rerun_never_overwrites_project_files(self):
        install(self.repo)
        self.p(".henshin/LEARNINGS.md").write_text("ours\n")
        install(self.repo)
        self.assertEqual(self.p(".henshin/LEARNINGS.md").read_text(), "ours\n")

    def test_existing_root_learnings_stay_separate_from_henshin_log(self):
        self.p("LEARNINGS.md").write_text("Our existing project history\n")
        install(self.repo)
        self.assertEqual(self.p("LEARNINGS.md").read_text(), "Our existing project history\n")
        log = self.p(".henshin/LEARNINGS.md").read_text()
        self.assertNotIn("Our existing project history", log)
        self.assertNotRegex(log, r"(?m)^## \d{4}-\d{2}-\d{2}")

    def test_claude_md_is_preserved_and_imports_added_once(self):
        self.p("CLAUDE.md").write_text("# Team notes\n- keep me\n")
        install(self.repo)
        install(self.repo)
        text = self.p("CLAUDE.md").read_text()
        self.assertTrue(text.startswith("# Team notes\n- keep me\n"))
        self.assertEqual(text.count("# Harness (managed by henshin)"), 1)
        for imp in ["@AGENTS.md", "@.henshin/core/CORE.md", "@.henshin/PROJECT.md"]:
            self.assertIn(imp, text)

    def test_agents_md_block_is_replaced_not_duplicated(self):
        self.p("AGENTS.md").write_text("# Ours\nkeep\n")
        install(self.repo)
        install(self.repo)
        text = self.p("AGENTS.md").read_text()
        self.assertTrue(text.startswith("# Ours\nkeep\n"))
        self.assertEqual(text.count("henshin:begin"), 1)

    def test_settings_are_computed_not_written(self):
        out = install(self.repo, "--ask", "Bash(git push:*)")
        self.assertFalse(self.p(".claude/settings.json").exists())  # .claude/ writes need the human's own approval
        self.assertEqual(out["settings_path"], ".claude/settings.json")
        self.assertIn("Bash(git push:*)", out["settings"]["permissions"]["ask"])

    def test_settings_merge_keeps_existing_keys_and_is_idempotent(self):
        self.p(".claude").mkdir()
        self.p(".claude/settings.json").write_text(json.dumps(
            {"model": "x", "permissions": {"ask": ["Bash(make deploy:*)"]},
             "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command",
                       "command": 'python3 "$CLAUDE_PROJECT_DIR/.henshin/core/hooks/guard_force_push.py"'}]}]}}))
        s = install(self.repo, "--ask", "Bash(git push:*)", "--ask", "Bash(rm -rf:*)")["settings"]
        self.assertEqual(s["model"], "x")
        self.assertEqual(s["permissions"]["ask"], ["Bash(make deploy:*)", "Bash(git push:*)", "Bash(rm -rf:*)"])
        self.assertEqual(len(s["hooks"]["PreToolUse"]), 1)
        self.assertEqual(len(s["hooks"]["Stop"]), 1)
        self.assertTrue(s["enabledPlugins"]["henshin@henshin-harness"])
        self.assertIn("henshin-harness", s["extraKnownMarketplaces"])

    def test_tests_hook_can_be_turned_off(self):
        s = install(self.repo, "--no-tests-hook")["settings"]
        self.assertNotIn("Stop", s["hooks"])
        self.assertEqual(len(s["hooks"]["PreToolUse"]), 1)

    def test_reports_what_it_created_and_changed(self):
        self.p("CLAUDE.md").write_text("x\n")
        out = install(self.repo)
        self.assertIn("CLAUDE.md", out["changed"])
        self.assertIn(".henshin/core/CORE.md", out["created"])


if __name__ == "__main__":
    unittest.main()
