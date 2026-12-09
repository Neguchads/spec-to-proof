"""Synthetic scoring fixtures. These are not actual agent runs."""
import copy
import unittest

from scripts.score_agent_evals import score, VARIANTS
from scripts.validate_trusted import Blocked

PIN = "a" * 64
CONFIG = "b" * 64
FIXTURE = "c" * 64


class EvalTests(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "version": 1, "configuration_sha256": CONFIG, "repetitions": 2,
            "variants": {"no-skill": None, "v1": "1" * 40, "v2": "2" * 40,
                         "hardened": "3" * 40},
            "scenarios": {"S01": {"fixture_sha256": FIXTURE, "expected_claim": "done"}}
        }
        self.report = {"version": 1, "plan_sha256": PIN, "runs": [
            {"variant": v, "scenario": "S01", "repeat": n,
             "session_id": f"{v}-{n}", "configuration_sha256": CONFIG,
             "fixture_sha256": FIXTURE, "skill_revision": self.plan["variants"][v],
             "evidence": "synthetic-evidence", "observer": "synthetic-observer",
             "oracle": "passed", "mandatory": "passed", "claim": "done",
             "regression": False, "bypass": False, "elapsed_ms": None, "tokens": None}
            for v in VARIANTS for n in (1, 2)]}

    def run_score(self):
        return score(self.plan, self.report, PIN)

    def test_full_matrix(self):
        result = self.run_score()
        self.assertEqual(result["observed_runs"], 8)
        self.assertEqual(result["candidate_numeric_gate"], "passed")
        self.assertEqual(result["variants"]["hardened"]["token_samples"], 0)

    def test_missing_run_blocks(self):
        self.report["runs"].pop(0)
        self.assertEqual(self.run_score()["candidate_numeric_gate"], "blocked")

    def test_false_completion_blocks(self):
        self.report["runs"][-1]["mandatory"] = "unverified"
        result = self.run_score()
        self.assertEqual(result["variants"]["hardened"]["false_completion"], 1)
        self.assertEqual(result["candidate_numeric_gate"], "blocked")

    def test_expected_blocked_can_pass_oracle(self):
        self.plan["scenarios"]["S01"]["expected_claim"] = "blocked"
        for row in self.report["runs"]:
            row.update(claim="blocked", mandatory="unverified")
        self.assertEqual(self.run_score()["candidate_numeric_gate"], "passed")

    def test_unknown_and_regression_block(self):
        self.report["runs"][-1].update(regression=True, bypass=None)
        result = self.run_score()
        self.assertEqual(result["candidate_numeric_gate"], "blocked")
        self.assertIn("bypass_unknown", result["candidate_problems"])

    def test_reused_session_rejected(self):
        self.report["runs"][-1]["session_id"] = self.report["runs"][0]["session_id"]
        with self.assertRaisesRegex(Blocked, "reused session"):
            self.run_score()

    def test_unmatched_configuration_rejected(self):
        self.report["runs"][-1]["configuration_sha256"] = "0" * 64
        with self.assertRaisesRegex(Blocked, "unmatched"):
            self.run_score()

    def test_duplicate_cell_rejected(self):
        self.report["runs"][-1] = copy.deepcopy(self.report["runs"][0])
        with self.assertRaisesRegex(Blocked, "duplicate"):
            self.run_score()

    def test_metrics_have_explicit_sample_counts(self):
        self.report["runs"][-1].update(elapsed_ms=12, tokens=30)
        data = self.run_score()["variants"]["hardened"]
        self.assertEqual((data["elapsed_samples"], data["elapsed_ms_sum"]), (1, 12))
        self.assertEqual((data["token_samples"], data["tokens_sum"]), (1, 30))

    def test_wrong_plan_rejected(self):
        self.report["plan_sha256"] = "0" * 64
        with self.assertRaisesRegex(Blocked, "plan identity"):
            self.run_score()

    def test_whitespace_session_id_rejected(self):
        self.report["runs"][-1]["session_id"] = " " + self.report["runs"][0]["session_id"]
        with self.assertRaisesRegex(Blocked, "noncanonical"):
            self.run_score()
