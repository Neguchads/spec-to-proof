"""End-to-end reference runner tests using disposable Git repositories."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.run_data_pilot import MAX_BLOB, run
from scripts.validate_trusted import Blocked, digest, verify


class DataPilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.repo / "oracle").write_bytes(b"approved")
        (self.repo / "product").write_bytes(b"old")
        self.base = self.commit()
        (self.repo / "product").write_bytes(b"new")
        self.candidate = self.commit()
        self.contract = {
            "version": 1, "mode": "standard", "baseline_commit": self.base,
            "protected_paths": ["oracle"], "required_reviews": [],
            "criteria": [{"id": "C01", "required": True, "expected": "Exact new bytes"}],
            "data_checks": {"C01": {"path": "product", "sha256": digest(b"new")}}
        }
        self.output = self.root / "output"

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.STDOUT).decode().strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def invoke(self):
        path = self.root / "contract.json"
        raw = json.dumps(self.contract).encode()
        path.write_bytes(raw)
        return run(contract_path=path, contract_sha256=digest(raw),
                   repo=self.repo, candidate=self.candidate, output=self.output)

    def test_receipt_roundtrip(self):
        pin = self.invoke()
        path = self.root / "contract.json"
        verify(contract_path=path, contract_sha256=digest(path.read_bytes()),
               receipt_path=self.output / "receipt.json", receipt_sha256=pin,
               record_path=self.output / "record.json",
               evidence_root=self.output / "evidence", repo=self.repo,
               candidate=self.candidate)
        self.assertEqual((self.output / "receipt.sha256").read_text().strip(), pin)

    def test_failing_oracle_emits_no_receipt(self):
        self.contract["data_checks"]["C01"]["sha256"] = digest(b"wrong")
        with self.assertRaisesRegex(Blocked, "oracle mismatch"):
            self.invoke()
        self.assertFalse(self.output.exists())

    def test_candidate_oracle_change(self):
        (self.repo / "oracle").write_bytes(b"weakened")
        self.candidate = self.commit()
        with self.assertRaisesRegex(Blocked, "oracle tree changed"):
            self.invoke()
        self.assertFalse(self.output.exists())

    def test_uncommitted_bytes_are_not_used(self):
        (self.repo / "product").write_bytes(b"dirty")
        self.invoke()

    def test_strict_and_required_review_are_rejected(self):
        self.contract["mode"] = "strict"
        with self.assertRaisesRegex(Blocked, "Strict"):
            self.invoke()
        self.contract["mode"] = "standard"
        self.contract["required_reviews"] = ["human"]
        with self.assertRaisesRegex(Blocked, "review requirements"):
            self.invoke()
        self.assertFalse(self.output.exists())

    def test_omitted_data_check(self):
        self.contract["data_checks"] = {}
        with self.assertRaisesRegex(Blocked, "coverage"):
            self.invoke()

    def test_oversized_blob(self):
        (self.repo / "product").write_bytes(b"x" * (MAX_BLOB + 1))
        self.candidate = self.commit()
        with self.assertRaisesRegex(Blocked, "budget"):
            self.invoke()

    def test_existing_output_not_overwritten(self):
        pin = self.invoke()
        with self.assertRaises(FileExistsError):
            self.invoke()
        self.assertEqual((self.output / "receipt.sha256").read_text().strip(), pin)

    def test_candidate_script_never_executed(self):
        marker = self.root / "executed"
        payload = ("from pathlib import Path\nPath(" + repr(str(marker))
                   + ").touch()\n").encode()
        (self.repo / "product").write_bytes(payload)
        self.candidate = self.commit()
        self.contract["data_checks"]["C01"]["sha256"] = digest(payload)
        self.invoke()
        self.assertFalse(marker.exists())

    def test_path_escape(self):
        self.contract["data_checks"]["C01"]["path"] = "../contract.json"
        with self.assertRaisesRegex(Blocked, "invalid data oracle"):
            self.invoke()
