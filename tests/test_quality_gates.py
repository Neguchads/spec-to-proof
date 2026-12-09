"""Synthetic policy cases, not actual software or agent verification."""
import copy
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from scripts.validate_evidence import main, validate


def record():
    return {
        "mode": "standard", "artifact_id": "build-a", "builder": "builder-a",
        "required_reviews": [],
        "criteria": [{
            "id": "C01", "required": True, "status": "passed",
            "artifact_id": "build-a", "expected": "works",
            "observed": "synthetic output", "evidence": ["fixture.txt"]
        }],
        "reviews": [], "findings": []
    }


def review(kind):
    return {"kind": kind, "status": "approved", "artifact_id": "build-a",
            "reviewer": "reviewer-" + kind, "independent": True,
            "evidence": ["synthetic-review.txt"]}


class GateTests(unittest.TestCase):
    def test_valid_standard_and_lite(self):
        r = record()
        self.assertEqual(validate(r), [])
        r["mode"] = "lite"
        self.assertEqual(validate(r), [])

    def test_missing_required_evidence(self):
        r = record()
        r["criteria"][0]["evidence"] = []
        self.assertTrue(validate(r))

    def test_failed_or_unverified_required(self):
        for state in ("failed", "unverified"):
            with self.subTest(state=state):
                r = record()
                r["criteria"][0]["status"] = state
                self.assertTrue(validate(r))

    def test_stale_criterion(self):
        r = record()
        r["criteria"][0]["artifact_id"] = "old-build"
        self.assertTrue(validate(r))

    def test_duplicate_criterion(self):
        r = record()
        r["criteria"].append(copy.deepcopy(r["criteria"][0]))
        self.assertTrue(validate(r))

    def test_empty_or_optional_only_criteria(self):
        r = record()
        r["criteria"][0]["required"] = False
        self.assertTrue(validate(r))
        r["criteria"] = []
        self.assertTrue(validate(r))

    def test_strict_review_gate(self):
        r = record()
        r["mode"] = "strict"
        self.assertTrue(validate(r))
        r["reviews"] = [review("artifact"), review("technical")]
        self.assertEqual(validate(r), [])

    def test_project_human_gate(self):
        r = record()
        r["required_reviews"] = ["human"]
        self.assertTrue(validate(r))
        r["reviews"] = [review("human")]
        self.assertEqual(validate(r), [])

    def test_stale_self_or_unverified_review(self):
        for change in ({"artifact_id": "old"}, {"reviewer": "builder-a"}, {"reviewer": " BUILDER-A "},
                       {"independent": False}, {"status": "unverified"},
                       {"evidence": []}):
            with self.subTest(change=change):
                r = record()
                r["required_reviews"] = ["artifact"]
                r["reviews"] = [dict(review("artifact"), **change)]
                self.assertTrue(validate(r))

    def test_optional_rejection_blocks(self):
        r = record()
        r["reviews"] = [dict(review("artifact"), status="rejected")]
        self.assertTrue(validate(r))

    def test_duplicate_review_blocks(self):
        r = record()
        r["reviews"] = [review("artifact"), review("artifact")]
        self.assertTrue(validate(r))

    def test_blocking_defect_and_rerun(self):
        r = record()
        finding = {"id": "F01", "severity": "moderate", "status": "deferred",
                   "evidence": ["failure.txt"], "disposition": "later"}
        r["findings"] = [finding]
        self.assertTrue(validate(r))
        finding.update(status="fixed", disposition="corrected", artifact_id="build-a")
        self.assertTrue(validate(r))
        finding["rerun_evidence"] = ["rerun.txt"]
        self.assertEqual(validate(r), [])
        finding["artifact_id"] = "old"
        self.assertTrue(validate(r))

    def test_minor_deferral_requires_disposition(self):
        r = record()
        r["findings"] = [{"id": "F01", "severity": "minor", "status": "deferred",
                          "evidence": ["fixture"], "disposition": "accepted cosmetic issue"}]
        self.assertEqual(validate(r), [])
        r["findings"][0]["disposition"] = ""
        self.assertTrue(validate(r))

    def test_malformed_records_fail_closed(self):
        for bad in (None, [], {}, dict(record(), mode=[]),
                    dict(record(), required_reviews=[{}]),
                    dict(record(), criteria=[None]),
                    dict(record(), reviews=[{"kind": []}]),
                    dict(record(), findings=[{"severity": []}])):
            with self.subTest(bad=bad):
                self.assertTrue(validate(bad))

    def test_cli_exit_codes_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(path)]), 2)
                path.write_text('{"mode":"lite","mode":"strict"}', encoding="utf-8")
                self.assertEqual(main([str(path)]), 2)
                path.write_text(json.dumps({}), encoding="utf-8")
                self.assertEqual(main([str(path)]), 1)
                path.write_text(json.dumps(record()), encoding="utf-8")
                self.assertEqual(main([str(path)]), 0)

    def test_duplicate_required_reviews_rejected(self):
        r = record()
        r["required_reviews"] = ["human", "human"]
        r["reviews"] = [review("human")]
        self.assertIn("duplicate required review kind", validate(r))

    def test_noncanonical_criterion_id_rejected(self):
        r = record()
        r["criteria"][0]["id"] = " C01 "
        self.assertTrue(validate(r))

    def test_noncanonical_finding_id_rejected(self):
        r = record()
        r["findings"] = [{"id": " F01 ", "severity": "minor", "status": "deferred",
                          "evidence": ["fixture"], "disposition": "accepted"}]
        self.assertTrue(validate(r))


if __name__ == "__main__":
    unittest.main()
