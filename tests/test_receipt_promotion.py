"""End-to-end receipt, policy and journal integration in disposable Git fixtures."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.append_task_event import append
from scripts.promote_receipt import promote
from scripts.run_data_pilot import run
from scripts.validate_trusted import Blocked, digest


@unittest.skipUnless(os.name == "posix", "POSIX trusted journal")
class PromotionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.repo / "oracle").write_bytes(b"protected")
        (self.repo / "result").write_bytes(b"before")
        base = self.commit()
        (self.repo / "result").write_bytes(b"after")
        self.candidate = self.commit()
        self.contract = self.root / "contract.json"
        self.cp = self.write(self.contract, {
            "version": 1, "mode": "standard", "baseline_commit": base,
            "protected_paths": ["oracle"], "required_reviews": [],
            "criteria": [{"id": "C01", "required": True, "expected": "Exact result bytes"}],
            "data_checks": {"C01": {"path": "result", "sha256": digest(b"after")}}
        })
        self.policy = self.root / "policy.json"
        self.pp = self.write(self.policy, {
            "version": 1, "tasks": {
                "A": {"depends_on": [], "contract_sha256": self.cp,
                      "max_attempts": 3, "max_elapsed_ms": 60000,
                      "max_same_failure": 2, "max_no_progress": 2},
                "B": {"depends_on": ["A"], "contract_sha256": self.cp,
                      "max_attempts": 3, "max_elapsed_ms": 60000,
                      "max_same_failure": 2, "max_no_progress": 2}
            }
        })
        self.journal = self.root / "journal.json"
        self.jp = self.write(self.journal, {
            "version": 1, "policy_sha256": self.pp, "events": []
        })
        self.add({"seq": 1, "task": "A", "event": "start", "elapsed_ms": 0})
        self.add({"seq": 2, "task": "A", "event": "submit", "elapsed_ms": 1,
                  "candidate": self.candidate})
        self.output = self.root / "receipt"
        self.rp = run(contract_path=self.contract, contract_sha256=self.cp,
                      repo=self.repo, candidate=self.candidate, output=self.output)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.STDOUT).decode().strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def write(self, path, obj):
        raw = json.dumps(obj).encode()
        path.write_bytes(raw)
        return digest(raw)

    def add(self, event):
        result = append(policy_path=self.policy, policy_sha256=self.pp,
                        journal_path=self.journal, expected_sha256=self.jp, event=event)
        self.jp = result["journal_sha256"]
        return result

    def invoke(self, **changes):
        args = dict(policy_path=self.policy, policy_sha256=self.pp,
                    journal_path=self.journal, expected_sha256=self.jp,
                    task="A", contract_path=self.contract,
                    receipt_path=self.output / "receipt.json", receipt_sha256=self.rp,
                    record_path=self.output / "record.json",
                    evidence_root=self.output / "evidence", repo=self.repo,
                    trusted_elapsed_ms=2)
        args.update(changes)
        return promote(**args)

    def test_full_receipt_to_dependency_cycle(self):
        result = self.invoke()
        self.assertEqual(result["states"]["A"]["status"], "verified")
        self.jp = result["journal_sha256"]
        state = self.add({"seq": 4, "task": "B", "event": "start", "elapsed_ms": 0})
        self.assertEqual(state["states"]["B"]["status"], "implementing")

    def test_corrupt_evidence_preserves_head(self):
        (self.output / "evidence/C001.json").write_bytes(b"tampered")
        with self.assertRaisesRegex(Blocked, "evidence content changed"):
            self.invoke()
        self.assertEqual(digest(self.journal.read_bytes()), self.jp)

    def test_receipt_pin_mismatch_preserves_head(self):
        with self.assertRaisesRegex(Blocked, "pinned input digest"):
            self.invoke(receipt_sha256="0" * 64)
        self.assertEqual(digest(self.journal.read_bytes()), self.jp)

    def test_contract_pin_bound_to_policy(self):
        self.contract.write_bytes(b"{}")
        with self.assertRaisesRegex(Blocked, "pinned input digest"):
            self.invoke()
        self.assertEqual(digest(self.journal.read_bytes()), self.jp)

    def test_stale_journal_preserves_head(self):
        old = self.jp
        self.add({"seq": 3, "task": "A", "event": "tick", "elapsed_ms": 2})
        with self.assertRaisesRegex(Blocked, "pinned input digest"):
            self.invoke(expected_sha256=old)
        self.assertEqual(digest(self.journal.read_bytes()), self.jp)

    def test_deadline_persists_block(self):
        result = self.invoke(trusted_elapsed_ms=60000)
        self.assertEqual(result["states"]["A"]["status"], "blocked")
        self.assertIsNone(result["states"]["A"]["receipt_sha256"])

    def test_elapsed_cannot_regress(self):
        with self.assertRaisesRegex(Blocked, "elapsed counter"):
            self.invoke(trusted_elapsed_ms=0)
        self.assertEqual(digest(self.journal.read_bytes()), self.jp)
