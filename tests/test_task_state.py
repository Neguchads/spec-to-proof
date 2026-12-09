"""Synthetic state replay and executable transition-policy tests."""
import copy
import unittest

from scripts.validate_trusted import Blocked
from scripts.validate_task_state import replay

PIN = "a" * 64
CONTRACT = "b" * 64
RECEIPT = "c" * 64
FAILURE = "d" * 64
CANDIDATE = "1" * 40


class StateTests(unittest.TestCase):
    def setUp(self):
        spec = {"depends_on": [], "max_attempts": 3, "max_elapsed_ms": 1000,
                "max_same_failure": 2, "max_no_progress": 2,
                "contract_sha256": CONTRACT}
        self.policy = {"version": 1, "tasks": {"A": spec,
                       "B": dict(spec, depends_on=["A"])}}
        self.journal = {"version": 1, "policy_sha256": PIN, "events": []}

    def add(self, action, elapsed, task="A", **fields):
        self.journal["events"].append(dict(seq=len(self.journal["events"]) + 1,
                                          task=task, event=action,
                                          elapsed_ms=elapsed, **fields))

    def result(self):
        return replay(self.policy, self.journal, PIN)

    def submit(self, elapsed=0):
        self.add("start", elapsed)
        self.add("submit", elapsed + 1, candidate=CANDIDATE)

    def fail(self, elapsed=2, **fields):
        values = dict(candidate=CANDIDATE, fingerprint=FAILURE,
                      progress=False, regression=False)
        values.update(fields)
        self.add("failure", elapsed, **values)

    def verified(self, elapsed=2):
        self.add("verified", elapsed, candidate=CANDIDATE,
                 contract_sha256=CONTRACT, receipt_sha256=RECEIPT)

    def test_resume_deterministic(self):
        self.submit()
        first = self.result()
        self.assertEqual(first["A"]["status"], "verifying")
        self.assertEqual(first, self.result())
        self.verified()
        self.add("start", 0, task="B")
        self.assertEqual(self.result()["B"]["status"], "implementing")

    def test_dependency_not_verified(self):
        self.add("start", 0, task="B")
        with self.assertRaisesRegex(Blocked, "dependency"):
            self.result()

    def test_cycle_rejected(self):
        self.policy["tasks"]["A"]["depends_on"] = ["B"]
        with self.assertRaisesRegex(Blocked, "cycle"):
            self.result()

    def test_promotion_without_submit(self):
        self.verified()
        with self.assertRaisesRegex(Blocked, "out of order"):
            self.result()

    def test_stale_receipt_candidate(self):
        self.submit()
        self.verified()
        self.journal["events"][-1]["candidate"] = "2" * 40
        with self.assertRaisesRegex(Blocked, "stale verification"):
            self.result()

    def test_missing_receipt_pin(self):
        self.submit()
        self.verified()
        del self.journal["events"][-1]["receipt_sha256"]
        with self.assertRaisesRegex(Blocked, "missing receipt"):
            self.result()

    def test_wrong_contract(self):
        self.submit()
        self.verified()
        self.journal["events"][-1]["contract_sha256"] = "0" * 64
        with self.assertRaisesRegex(Blocked, "contract mismatch"):
            self.result()

    def test_repeated_failure(self):
        self.submit()
        self.fail(progress=True)
        self.submit(3)
        self.fail(5, progress=True)
        self.assertEqual(self.result()["A"]["reason"], "repeated failure")

    def test_no_progress(self):
        self.submit()
        self.fail()
        self.submit(3)
        self.fail(5, fingerprint="e" * 64)
        self.assertEqual(self.result()["A"]["reason"], "no measurable progress")

    def test_regression(self):
        self.submit()
        self.fail(regression=True)
        self.assertEqual(self.result()["A"]["reason"], "regression reintroduced")

    def test_attempt_budget(self):
        self.policy["tasks"]["A"]["max_attempts"] = 1
        self.submit()
        self.fail(progress=True)
        self.assertEqual(self.result()["A"]["reason"], "attempt budget exhausted")

    def test_elapsed_budget(self):
        self.submit()
        self.add("tick", 1000)
        self.assertEqual(self.result()["A"]["reason"], "elapsed budget exhausted")

    def test_elapsed_counter_regression(self):
        self.submit(10)
        self.add("tick", 0)
        with self.assertRaisesRegex(Blocked, "counter regressed"):
            self.result()

    def test_terminal_immutable(self):
        self.submit()
        self.verified()
        self.add("start", 3)
        with self.assertRaisesRegex(Blocked, "terminal"):
            self.result()

    def test_sequence_gap(self):
        self.submit()
        self.journal["events"][-1]["seq"] = 5
        with self.assertRaisesRegex(Blocked, "sequence"):
            self.result()

    def test_policy_pin_mismatch(self):
        self.journal["policy_sha256"] = "0" * 64
        with self.assertRaisesRegex(Blocked, "policy mismatch"):
            self.result()

    def test_replay_does_not_mutate_inputs(self):
        self.submit()
        before = copy.deepcopy(self.journal)
        self.result()
        self.assertEqual(before, self.journal)

    def test_expired_invalid_transition_is_rejected(self):
        self.add("verified", 1000, candidate=CANDIDATE,
                 contract_sha256=CONTRACT, receipt_sha256=RECEIPT)
        with self.assertRaisesRegex(Blocked, "out of order"):
            self.result()

    def test_verified_at_deadline_is_blocked(self):
        self.submit()
        self.verified(1000)
        state = self.result()["A"]
        self.assertEqual(state["status"], "blocked")
        self.assertIsNone(state["receipt_sha256"])
