import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

DEMOS = Path(__file__).resolve().parents[1] / "docs" / "demos"
sys.path.insert(0, str(DEMOS))
import build  # noqa: E402
from termsvg import Demo, parse, visible_len  # noqa: E402


class Markup(unittest.TestCase):
    def test_styles_and_reset(self):
        self.assertEqual(parse("{g}ok{/} done"), [("g", "ok"), (None, " done")])

    def test_literal_brace_and_unknown_tag(self):
        self.assertEqual(parse("{{x} {zz}"), [(None, "{x} {zz}")])
        self.assertEqual(visible_len("{r}ab{/}c"), 3)


class Render(unittest.TestCase):
    def render(self, demo):
        svg = demo.render()
        ET.fromstring(svg)  # well-formed
        return svg

    def test_escapes_xml(self):
        svg = self.render(Demo("a & b").line("<push> && rm"))
        self.assertIn("&lt;push&gt; &amp;&amp; rm", svg)

    def test_typed_text_reveals_in_steps(self):
        svg = self.render(Demo("t").type("$ ", "ls -la"))
        self.assertIn("steps(6,end)", svg)

    def test_overflow_scrolls(self):
        d = Demo("t", rows=2).lines(["a", "b", "c"])
        self.assertIn("translateY(-20px)", self.render(d))

    def test_every_demo_is_well_formed(self):
        for name, fn in build.DEMOS.items():
            with self.subTest(name):
                ET.fromstring(fn().render())

    def test_quotes_in_title_are_escaped(self):
        self.render(Demo('say "done"').line("x"))

    def test_reduced_motion_shows_final_scene_statically(self):
        svg = self.render(Demo("t").line("a").clear().type("$ ", "ls"))
        self.assertIn("prefers-reduced-motion", svg)
        self.assertEqual(svg.count('class="x '), 2)  # first scene + typing cover

    def test_deterministic(self):
        self.assertEqual(build.demo_setup().render(), build.demo_setup().render())


class Demos(unittest.TestCase):
    def test_guard_message_comes_from_the_real_hook(self):
        self.assertTrue(build.capture_guard().startswith("Blocked by henshin: force-push to main"))

    def test_tests_gate_message_comes_from_the_real_hook(self):
        reason = build.capture_tests_gate()
        self.assertTrue(reason[0].startswith("Tests fail after your changes"))
        self.assertTrue(any(l.startswith("AssertionError: 5000 != 5001") for l in reason))

    def test_committed_svgs_are_up_to_date(self):
        self.assertEqual(build.main(["--check"]), 0,
                         "Demos are stale; run python3 docs/demos/build.py")


if __name__ == "__main__":
    unittest.main()
