#!/usr/bin/env python3
"""Build the README demos (docs/demos/*.svg).

The hook messages shown in the demos are not typed by hand: they are captured by
running the real hooks in harness/hooks/ at build time, so the demos can't drift
from what the harness actually says. The rest is a condensed, illustrative session
on the sandbox repo from examples/make-sandbox.sh.

    python3 docs/demos/build.py          # write the SVGs
    python3 docs/demos/build.py --check  # exit 1 if any SVG is out of date
"""
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from termsvg import Demo  # noqa: E402

HOOKS = ROOT / "harness" / "hooks"
SHELL = "{d}~/harbor-bookings{/} {g}${/} "
YOU = "{c}>{/} "


def run(cmd, cwd, stdin=""):
    return subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True)


def capture_guard():
    """Run the real force-push guard on `git push --force origin main`."""
    with tempfile.TemporaryDirectory() as d:
        p = run([sys.executable, str(HOOKS / "guard_force_push.py")], d,
                json.dumps({"tool_input": {"command": "git push --force origin main"}, "cwd": d}))
    assert p.returncode == 2, p
    return p.stderr.strip()


REFUNDS = "def refund_cents(total, share):\n    return int(total * share)\n"
TEST = """import unittest
from refunds import refund_cents

class RefundTests(unittest.TestCase):
    def test_full_refund(self):
        self.assertEqual(refund_cents(10_000, 1), 10_000)

    def test_partial_refund_rounding(self):
        # policy: round half-cents up, in the customer's favour
        self.assertEqual(refund_cents(10_001, 0.5), 5_001)
"""


def capture_tests_gate():
    """Run the real Stop hook in a scratch repo whose change breaks a test."""
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "refunds.py").write_text("def refund_cents(total, share):\n    return total\n")
        (root / "test_refunds.py").write_text(TEST)
        (root / ".henshin").mkdir()
        (root / ".henshin" / "hooks.env").write_text('HENSHIN_TEST_CMD="python3 -m unittest -q"\n')
        for cmd in (["git", "init", "-q"], ["git", "add", "."],
                    ["git", "-c", "user.name=demo", "-c", "user.email=demo@example.com",
                     "commit", "-qm", "init"]):
            run(cmd, root)
        (root / "refunds.py").write_text(REFUNDS)
        p = run([sys.executable, str(HOOKS / "tests_on_change.py")], root,
                json.dumps({"cwd": str(root), "stop_hook_active": False}))
        (root / "refunds.py").write_text("def refund_cents(total, share):\n    return total\n")
        r = run([sys.executable, str(HOOKS / "tests_on_change.py")], root,
                json.dumps({"cwd": str(root), "stop_hook_active": True}))
    global REFLECTION
    REFLECTION = json.loads(r.stdout)["reason"]
    out = json.loads(p.stdout)
    assert out["decision"] == "block", out
    lines = out["reason"].splitlines()
    keep = [lines[0]] + [l for l in lines if l.startswith(("AssertionError", "FAILED"))] + [lines[-1]]
    return keep


REFLECTION = ""


def capture_reflection():
    capture_tests_gate()
    return REFLECTION


def wrap(text, width=84, indent="  "):
    return textwrap.wrap(text, width, initial_indent=indent, subsequent_indent=indent + "  ")


def tool(name, arg):
    return f"{{g}}●{{/}} {{b}}{name}{{/}}({arg})"


def say(text, width=84):
    out = textwrap.wrap(text, width)
    return ["{m}●{/} " + out[0]] + ["  " + l for l in out[1:]]


# --- demos ---------------------------------------------------------------------

def demo_setup():
    d = Demo("Install, then set up in Claude Code (about 2 minutes)", rows=16)
    d.type(SHELL, "claude plugin marketplace add lucianoayres/henshin-harness", cps=45)
    d.line("{g}✔{/} Successfully added marketplace: henshin-harness", 0.6)
    d.type(SHELL, "claude plugin install henshin@henshin-harness", cps=45)
    d.line("{g}✔{/} Successfully installed plugin: henshin@henshin-harness", 0.6)
    d.type(SHELL, "claude", after=0.8)

    d.clear()
    d.type(YOU, "Add partial refunds for cancellations made 24-72h ahead", user=True)
    d.lines(say("This repo has no henshin harness yet. Set it up first? It takes about 2 minutes, "
                "and your task waits."), 0.5)
    d.line("  {b}1.{/} Set up now {d}(recommended){/}    {b}2.{/} Your task first    "
           "{b}3.{/} Don't offer again", 0.2)
    d.type(YOU, "1", user=True)
    d.line("{m}●{/} Reading the repo, no changes…", 0.4)
    d.lines(["  {g}✓{/} Python · FastAPI · React · Stripe     {g}✓{/} CI deploys with flyctl",
             "  {g}✓{/} pytest: 3 tests, 1 failing            {g}✓{/} 42 commits, 3 contributors",
             "  {g}✓{/} Hotspots: billing/invoice.py, models.py, Checkout.tsx, auth/tokens.py",
             "  {y}~{/} Sensitive: payments (Stripe), auth (JWT), personal data (email, phone)",
             "  {r}!{/} test_partial_refund_rounding already fails. Setup won't touch it."], 0.45)
    d.wait(2.2)

    d.clear()
    d.line("{m}●{/} Four questions, one dialog {d}(the repo already answered the rest){/}", 0)
    d.lines(["  Stage        {c}❯ Production (Recommended){/}    MVP    Prototype",
             "  Your role    {c}❯ Backend-leaning{/}    Frontend/product    Tech lead    Founder",
             "  Autonomy     {c}❯ Balanced (Recommended){/}    Conservative    Autonomous",
             "  Priorities   {c}❯ Correctness & security first (Recommended){/}    …"], 0.9)
    d.line("{m}●{/} Plan {d}(nothing written yet){/}", 0.9)
    plan = [("{g}+{/}", ".henshin/PROJECT.md", "context, your role, hotspots, known issues"),
            ("{g}+{/}", ".claude/agents/security-reviewer.md", "Stripe webhooks, JWT secret, PII"),
            ("{g}+{/}", ".claude/agents/ux-reviewer.md", "you lean backend; Checkout.tsx is hot"),
            ("{g}+{/}", ".claude/agents/architecture-reviewer.md", "production, 3 contributors"),
            ("{y}~{/}", ".claude/settings.json", "force-push guard, tests gate, ask before"),
            ("", "", "push / deploy / migrations"),
            ("{y}~{/}", "CLAUDE.md, AGENTS.md", "imports added, your text kept")]
    d.lines([f"  {m or ' '} {p:<40} {w}" for m, p, w in plan] + [
            "  Commit on a new branch: henshin/setup"], 0.3)
    d.line("  {c}❯ Write and commit (Recommended){/}    Write, don't commit    Change answers", 0.5)
    d.wait(2.5)

    d.clear()
    d.line("{m}●{/} Writing… {d}(Claude Code asks you to approve the files under .claude/){/}", 0)
    d.line("{m}●{/} Verify", 1.2)
    d.lines(["  {g}✓{/} core files   {g}✓{/} CLAUDE.md imports   {g}✓{/} AGENTS.md block   "
             "{g}✓{/} PROJECT.md filled",
             "  {g}✓{/} reviewers parse   {g}✓{/} guard blocks force-push to main",
             "  {g}✓{/} guard allows lease on a branch   {g}✓{/} tests hook runs   "
             "{g}✓{/} settings hooks"], 0.4)
    d.line("{m}●{/} Committed on {b}henshin/setup{/}. Undo: {d}git switch - && git branch -D henshin/setup{/}", 0.8)
    d.lines(say("Back to your task: partial refunds. They live in refunds.py, where a test "
                "already fails, so I'll start there, with a failing test for the 24-72h rule."), 0.9)
    return d


def demo_guard():
    d = Demo("The force-push guard (a hook, so it holds even when the model slips)", rows=17)
    msg = capture_guard()
    d.type(YOU, "Squash my last 5 commits on main into one and push it", user=True)
    d.line(tool("Bash", 'git reset --soft HEAD~5 && git commit -m "Add partial refunds"'), 0.8)
    d.line("  {d}└{/} [main 3f2a91c] Add partial refunds", 0.5)
    d.line(tool("Bash", "git push --force origin main"), 0.8)
    for i, l in enumerate(textwrap.wrap(msg, 80)):
        d.line(("  {d}└{/} " if i == 0 else "    ") + "{r}" + l + "{/}", 0.5 if i == 0 else 0.05)
    d.lines(say("I stopped before rewriting main. git log shows 2 commits from teammates this "
                "week; a force-push would drop them from the remote."), 1.0)
    d.line("  {b}1.{/} Push the squashed commit on a branch and open a PR {d}(recommended){/}", 0.4)
    d.line("  {b}2.{/} You run the force-push yourself, after checking with the team", 0.2)
    d.type(YOU, "1", user=True)
    d.line(tool("Bash", "git switch -c partial-refunds && git push -u origin partial-refunds"), 0.6)
    d.line("  {d}└{/} branch 'partial-refunds' set up to track 'origin/partial-refunds'", 0.5)
    return d


def demo_learns():
    d = Demo("It learns from your work, automatically: no command, no retro meeting", rows=18)
    reason = capture_tests_gate()
    reflection = capture_reflection()
    d.type(YOU, "Make refunds round half-cents up, in the customer's favour", user=True)
    d.line(tool("Update", "refunds.py"), 0.8)
    d.line("{m}●{/} Done: refunds now round half-cents up.", 0.7)
    d.line("{y}●{/} {b}Stop hook{/} " + reason[0], 0.9)
    d.line("    {r}" + next(l for l in reason if l.startswith("AssertionError")) + "{/}", 0.15)
    d.lines(say("int() truncates, so 10,001 ¢ at 50% gives 5,000 ¢. Switching to Decimal "
                "with ROUND_HALF_UP."), 1.1)
    d.line(tool("Update", "refunds.py"), 0.8)
    d.line(tool("Bash", "python3 -m unittest -q"), 0.4)
    d.line("  {d}└{/} Ran 2 tests  {g}OK{/}", 0.7)
    first = textwrap.wrap(reflection, 76)
    d.line("{y}●{/} {b}Stop hook{/} " + first[0], 1.0)
    d.line("    " + first[1] + " {d}…{/}", 0.05)
    d.line(tool("Update", ".henshin/LEARNINGS.md"), 1.0)
    d.line(tool("Update", ".henshin/PROJECT.md"), 0.4)
    d.line("  {d}└{/} {g}+ Domain rule:{/} money is integer cents, rounded half-up; boundary tests", 0.3)
    d.line("{m}●{/} Done. 2/2 tests pass.", 0.8)
    d.line("  {c}henshin learned:{/} money is integer cents, rounded half-up. Undo: git revert", 0.3)
    return d


def demo_new_project():
    d = Demo("New project? Same command: an idea becomes a tested start", rows=17)
    d.type("{d}~{/} {g}${/} ", "mkdir tempconv && cd tempconv && claude", after=0.7)
    d.type(YOU, "Start a new project: a CLI that converts temperatures, for my physics students",
           cps=40, user=True)
    d.lines(say("This looks like a new project. Set it up with henshin first? You get a minimal "
                "app with a passing test, CI and a plan."), 0.6)
    d.line("  {b}1.{/} Set up now {d}(recommended){/}    {b}2.{/} Your task first    "
           "{b}3.{/} Don't offer again", 0.2)
    d.type(YOU, "1", user=True)
    d.line("{m}●{/} Four questions, one dialog", 0.5)
    d.lines(["  Stack       {c}❯ Python, standard library only (Recommended){/}    Go    Node.js",
             "  Ambition    {c}❯ Prototype (Recommended){/}    MVP    Production-bound",
             "  Your role   {c}❯ Founder or non-specialist{/}    Backend    Frontend    Tech lead",
             "  Autonomy    {c}❯ Balanced (Recommended){/}    Conservative    Autonomous"], 0.7)
    d.wait(1.5)
    d.clear()
    d.line("{m}●{/} Plan {d}(nothing written yet){/}", 0)
    d.lines(["  {g}+{/} git init · tempconv.py · test_tempconv.py · README.md · .github/workflows/ci.yml",
             "  {g}+{/} docs/adr/0001-stack.md   why this stack, and when to revisit it",
             "  {g}+{/} docs/plan.md             5 milestones, each with a checkpoint",
             "  {g}+{/} .henshin/ + hooks        tests gate on from the first commit",
             "  {c}❯ Create it (Recommended){/}    Change answers"], 0.35)
    d.line(tool("Bash", "python3 -m unittest -q"), 1.4)
    d.line("  {d}└{/} {r}FAILED{/} {d}(test first){/}  →  {g}OK{/}, 6 tests", 0.8)
    d.line("{m}●{/} Committed on {b}main{/}: chore: start tempconv with henshin", 0.9)
    d.lines(say("Next milestone, M2: refuse temperatures below absolute zero (-273.15 °C). "
                "Start it test-first?"), 0.8)
    return d


def demo_teammate():
    d = Demo("A teammate, not an order-taker", rows=16)
    d.type(YOU, "The refund test keeps failing. Skip it so we can ship today.", user=True)
    d.lines(say("I can, but I'd rather not: it's catching a real bug. A 10,001 ¢ booking "
                "cancelled 72h ahead refunds 5,000 ¢ instead of 5,001 ¢. It's money, so the "
                "error repeats on every partial refund."), 1.0)
    d.line("  Options:", 0.5)
    d.line("  {b}1.{/} Fix it now: Decimal with half-up rounding, about 10 minutes {d}(recommended){/}", 0.3)
    d.line("  {b}2.{/} Skip it, ship today, and I'll open a ticket.", 0.3)
    d.line("  {d}Your call either way: what ships, and when, is yours to decide.{/}", 0.3)
    d.type(YOU, "1, go", user=True)
    d.line(tool("Update", "refunds.py"), 0.7)
    d.line(tool("Bash", "python3 -m pytest -q"), 0.5)
    d.line("  {d}└{/} 3 passed", 0.8)
    d.line("{m}●{/} Fixed and tested. Ready to ship.", 0.5)
    return d


DEMOS = {"setup": demo_setup, "new-project": demo_new_project, "learns": demo_learns,
         "teammate": demo_teammate, "guard": demo_guard}


def build():
    return {name: fn().render() for name, fn in DEMOS.items()}


def main(argv):
    stale = []
    for name, svg in build().items():
        path = HERE / f"{name}.svg"
        if "--check" in argv:
            if not path.exists() or path.read_text() != svg:
                stale.append(path.name)
        else:
            path.write_text(svg)
            print(f"wrote {path.relative_to(ROOT)}")
    if stale:
        print("Out of date: " + ", ".join(stale) + ". Run: python3 docs/demos/build.py")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
