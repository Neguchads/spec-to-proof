"""Adversarial integrity fixtures; no actual agent or product evaluation."""
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from scripts.validate_trusted import Blocked, verify
from test_quality_gates import record, review


class TrustedGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.repo / "acceptance").mkdir()
        (self.repo / "acceptance" / "oracle.txt").write_text("approved oracle")
        (self.repo / "product.txt").write_text("old")
        self.base = self.commit("baseline")
        (self.repo / "product.txt").write_text("new")
        self.candidate = self.commit("candidate")
        self.evidence = self.root / "evidence"
        self.evidence.mkdir()
        (self.evidence / "fixture.txt").write_text("synthetic result")
        self.record = record()
        self.contract = {
            "version": 1, "mode": "standard", "baseline_commit": self.base,
            "protected_paths": ["acceptance"], "required_reviews": [],
            "criteria": [{"id": "C01", "required": True, "expected": "works"}]
        }
        self.contract_pin = self.write("contract.json", self.contract)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.STDOUT).decode().strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def write(self, name, obj):
        raw = json.dumps(obj, sort_keys=True).encode()
        (self.root / name).write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def receipt(self):
        return {"version": 1, "candidate_commit": self.candidate,
                "contract_sha256": self.contract_pin,
                "record_sha256": self.write("record.json", self.record),
                "artifact_id": self.record["artifact_id"],
                "evidence": {"fixture.txt": hashlib.sha256(
                    b"synthetic result").hexdigest()}}

    def run_gate(self, receipt=None, **overrides):
        receipt = self.receipt() if receipt is None else receipt
        pin = self.write("receipt.json", receipt)
        args = dict(contract_path=self.root / "contract.json",
                    contract_sha256=self.contract_pin,
                    receipt_path=self.root / "receipt.json", receipt_sha256=pin,
                    record_path=self.root / "record.json",
                    evidence_root=self.evidence, repo=self.repo,
                    candidate=self.candidate)
        args.update(overrides)
        verify(**args)

    def test_valid_candidate(self):
        self.run_gate()

    def test_contract_tamper(self):
        self.contract["mode"] = "lite"
        self.write("contract.json", self.contract)
        with self.assertRaisesRegex(Blocked, "pinned input digest"):
            self.run_gate()

    def test_mode_downgrade(self):
        self.record["mode"] = "lite"
        with self.assertRaisesRegex(Blocked, "assurance mode"):
            self.run_gate()

    def test_criterion_omission_with_another_pass(self):
        self.contract["criteria"].append(
            {"id": "C02", "required": True, "expected": "also works"})
        self.contract_pin = self.write("contract.json", self.contract)
        with self.assertRaisesRegex(Blocked, "criterion contract"):
            self.run_gate()

    def test_criterion_rewording(self):
        self.record["criteria"][0]["expected"] = "anything"
        with self.assertRaisesRegex(Blocked, "criterion contract"):
            self.run_gate()

    def test_criterion_downgrade(self):
        extra = {"id": "C02", "required": True, "expected": "also works"}
        self.contract["criteria"].append(extra)
        self.contract_pin = self.write("contract.json", self.contract)
        self.record["criteria"].append(dict(self.record["criteria"][0],
                                            id="C02", expected="also works",
                                            required=False))
        with self.assertRaisesRegex(Blocked, "criterion contract"):
            self.run_gate()

    def test_required_human_review_omitted(self):
        self.contract["required_reviews"] = ["human"]
        self.contract_pin = self.write("contract.json", self.contract)
        with self.assertRaisesRegex(Blocked, "review requirement"):
            self.run_gate()

    def test_oracle_edited(self):
        (self.repo / "acceptance" / "oracle.txt").write_text("weakened")
        self.candidate = self.commit("oracle edit")
        with self.assertRaisesRegex(Blocked, "oracle tree changed"):
            self.run_gate()

    def test_oracle_added(self):
        (self.repo / "acceptance" / "new.txt").write_text("shadow")
        self.candidate = self.commit("oracle addition")
        with self.assertRaisesRegex(Blocked, "oracle tree changed"):
            self.run_gate()

    def test_oracle_deleted(self):
        (self.repo / "acceptance" / "oracle.txt").unlink()
        self.candidate = self.commit("oracle deletion")
        with self.assertRaisesRegex(Blocked, "protected scope missing"):
            self.run_gate()

    def test_receipt_pin_mismatch(self):
        with self.assertRaisesRegex(Blocked, "pinned input digest"):
            self.run_gate(receipt_sha256="0" * 64)

    def test_stale_candidate(self):
        receipt = self.receipt()
        receipt["candidate_commit"] = self.base
        with self.assertRaisesRegex(Blocked, "different candidate"):
            self.run_gate(receipt)

    def test_stale_artifact(self):
        receipt = self.receipt()
        receipt["artifact_id"] = "old-build"
        with self.assertRaisesRegex(Blocked, "artifact mismatch"):
            self.run_gate(receipt)

    def test_record_tamper(self):
        receipt = self.receipt()
        self.record["criteria"][0]["observed"] = "fabricated later"
        self.write("record.json", self.record)
        with self.assertRaisesRegex(Blocked, "record digest mismatch"):
            self.run_gate(receipt)

    def test_evidence_tamper(self):
        (self.evidence / "fixture.txt").write_text("changed")
        with self.assertRaisesRegex(Blocked, "evidence content changed"):
            self.run_gate()

    def test_evidence_missing(self):
        (self.evidence / "fixture.txt").unlink()
        with self.assertRaises(OSError):
            self.run_gate()

    def test_missing_manifest_entry(self):
        receipt = self.receipt()
        receipt["evidence"] = {}
        with self.assertRaisesRegex(Blocked, "manifest"):
            self.run_gate(receipt)

    def test_path_traversal(self):
        self.record["criteria"][0]["evidence"] = ["../contract.json"]
        with self.assertRaisesRegex(Blocked, "invalid evidence path"):
            self.run_gate()

    def test_evidence_symlink(self):
        path = self.evidence / "fixture.txt"
        path.unlink()
        try:
            path.symlink_to(self.root / "contract.json")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaisesRegex(Blocked, "symlink evidence"):
            self.run_gate()

    def test_review_evidence_in_manifest(self):
        self.record["reviews"] = [review("artifact")]
        with self.assertRaisesRegex(Blocked, "manifest"):
            self.run_gate()
