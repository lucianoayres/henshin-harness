"""Behavior tests for harness/verify.py: setup proves itself."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALL, VERIFY = ROOT / "harness" / "install.py", ROOT / "harness" / "verify.py"


def run(script, repo, *args):
    return subprocess.run([sys.executable, str(script), "--repo", repo, *args], capture_output=True, text=True)


class Verify(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="henshin-verify-")
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.repo, check=True)
        out = json.loads(run(INSTALL, self.repo, "--test-cmd", "true").stdout)
        Path(self.repo, ".claude/agents").mkdir(parents=True)
        Path(self.repo, ".claude/settings.json").write_text(json.dumps(out["settings"]))
        Path(self.repo, ".claude/agents/security-reviewer.md").write_text(
            "---\nname: security-reviewer\ndescription: Read-only security review.\ntools: Read\n---\nbody\n")
        Path(self.repo, ".henshin/PROJECT.md").write_text("# PROJECT.md — x\n")

    def report(self):
        p = run(VERIFY, self.repo)
        return p.returncode, {c["check"]: c["ok"] for c in json.loads(p.stdout)}

    def test_complete_setup_passes_every_check(self):
        code, checks = self.report()
        self.assertEqual(code, 0, checks)
        self.assertTrue(all(checks.values()))
        for name in ["core files", "CLAUDE.md imports", "AGENTS.md block", "PROJECT.md filled",
                     "reviewers parse", "guard blocks force-push to main", "guard allows lease on a branch",
                     "settings hooks", "tests hook runs"]:
            self.assertIn(name, checks)

    def test_unfilled_project_md_fails(self):
        Path(self.repo, ".henshin/PROJECT.md").write_text("Purpose: {{purpose}}\n")
        code, checks = self.report()
        self.assertEqual(code, 1)
        self.assertFalse(checks["PROJECT.md filled"])

    def test_reviewer_without_description_fails(self):
        Path(self.repo, ".claude/agents/ux-reviewer.md").write_text("---\nname: ux-reviewer\n---\n")
        self.assertFalse(self.report()[1]["reviewers parse"])

    def test_missing_settings_hooks_fail(self):
        Path(self.repo, ".claude/settings.json").write_text("{}")
        self.assertFalse(self.report()[1]["settings hooks"])


if __name__ == "__main__":
    unittest.main()
