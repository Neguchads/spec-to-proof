"""Error memory deduplication and review-state fixtures."""
import copy
import unittest
from scripts.validate_error_memory import fingerprint, validate_memory


def lesson(lid="E01", status="proposed"):
    item = {
        "id": lid, "status": status, "mechanism": "JSON parser",
        "root_cause": "No explicit depth limit",
        "prevention": "Check depth before parsing",
        "regression_check": "Reject depth 65",
        "artifact_id": "fixture-commit", "evidence": ["fixture.log"],
        "review": {"status": "pending"}
    }
    item["fingerprint"] = fingerprint(item["mechanism"], item["root_cause"])
    if status in ("active", "superseded"):
        item["review"] = {"status": "approved", "reviewer": "fixture-reviewer",
                          "evidence": "review.log"}
    return item


class ErrorMemoryTests(unittest.TestCase):
    def validate(self, *items):
        return validate_memory({"version": 1, "lessons": list(items)})

    def test_empty_and_proposed(self):
        self.assertEqual(self.validate(), [])
        self.assertEqual(self.validate(lesson()), [])

    def test_active_requires_review(self):
        item = lesson(status="active")
        self.assertEqual(self.validate(item), [])
        item["review"] = {"status": "pending"}
        self.assertTrue(self.validate(item))

    def test_duplicate_normalized_cause(self):
        item = lesson("E02")
        item["root_cause"] = " NO  explicit depth LIMIT "
        self.assertTrue(self.validate(lesson(), item))

    def test_duplicate_id(self):
        self.assertTrue(self.validate(lesson(), lesson()))

    def test_fingerprint_change(self):
        item = lesson()
        item["fingerprint"] = "0" * 64
        self.assertTrue(self.validate(item))

    def test_evidence_and_regression_required(self):
        item = lesson()
        item["evidence"] = []
        item["regression_check"] = ""
        self.assertTrue(self.validate(item))

    def test_supersession_keeps_history(self):
        old = lesson(status="superseded")
        old["superseded_by"] = "E02"
        new = lesson("E02", status="active")
        self.assertEqual(self.validate(old, new), [])

    def test_invalid_successor_and_cycle(self):
        old = lesson(status="superseded")
        old["superseded_by"] = "E02"
        self.assertTrue(self.validate(old))
        other = lesson("E02", status="superseded")
        other["superseded_by"] = "E01"
        self.assertTrue(self.validate(old, other))

    def test_pending_successor_not_accepted(self):
        old = lesson(status="superseded")
        old["superseded_by"] = "E02"
        self.assertTrue(self.validate(old, lesson("E02")))

    def test_malformed_inputs(self):
        for data in (None, [], {}, {"version": True, "lessons": []},
                     {"version": 1, "lessons": [None]},
                     {"version": 1, "lessons": [dict(lesson(), status=[])]}):
            with self.subTest(data=data):
                self.assertTrue(validate_memory(data))

    def test_no_mutation(self):
        item = lesson()
        before = copy.deepcopy(item)
        self.validate(item)
        self.assertEqual(item, before)
