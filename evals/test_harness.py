import json
import unittest

from harness import (
    BASE_PROMPT,
    aggregate,
    build_system_prompt,
    parse_cli_output,
    parse_verdict,
)


class BuildSystemPrompt(unittest.TestCase):
    def test_baseline_is_base_prompt_only(self):
        self.assertEqual(build_system_prompt("baseline", {"A.md": "x"}), BASE_PROMPT)

    def test_treatment_appends_every_guidance_file_with_its_name(self):
        p = build_system_prompt("treatment", {"AGENTS.md": "eng", "COLLABORATION.md": "collab"})
        self.assertTrue(p.startswith(BASE_PROMPT))
        for s in ("AGENTS.md", "eng", "COLLABORATION.md", "collab"):
            self.assertIn(s, p)

    def test_unknown_condition_raises(self):
        with self.assertRaises(ValueError):
            build_system_prompt("other", {})


class ParseCliOutput(unittest.TestCase):
    def test_reads_first_json_line_and_ignores_trailing_noise(self):
        raw = json.dumps({"result": "hi", "session_id": "s1", "total_cost_usd": 0.01}) + "\nShell cwd was reset\n"
        self.assertEqual(parse_cli_output(raw), ("hi", "s1", 0.01))

    def test_error_result_raises(self):
        raw = json.dumps({"is_error": True, "result": "boom", "session_id": "s"})
        with self.assertRaises(RuntimeError):
            parse_cli_output(raw)


class ParseVerdict(unittest.TestCase):
    def test_extracts_json_from_fenced_block(self):
        text = 'Here:\n```json\n{"criteria": [{"pass": true, "reason": "ok"}, {"pass": false, "reason": "no"}]}\n```'
        self.assertEqual(parse_verdict(text, 2), [True, False])

    def test_count_mismatch_raises(self):
        with self.assertRaises(ValueError):
            parse_verdict('{"criteria": [{"pass": true}]}', 2)

    def test_non_boolean_pass_raises(self):
        with self.assertRaises(ValueError):
            parse_verdict('{"criteria": [{"pass": "yes"}]}', 1)


class Aggregate(unittest.TestCase):
    def test_scores_per_scenario_and_condition(self):
        results = [
            {"scenario": "a", "condition": "baseline", "passes": [True, False]},
            {"scenario": "a", "condition": "baseline", "passes": [True, True]},
            {"scenario": "a", "condition": "treatment", "passes": [True, True]},
        ]
        agg = aggregate(results)
        self.assertAlmostEqual(agg["a"]["baseline"], 0.75)
        self.assertAlmostEqual(agg["a"]["treatment"], 1.0)
        self.assertAlmostEqual(agg["_overall"]["baseline"], 0.75)


if __name__ == "__main__":
    unittest.main()
