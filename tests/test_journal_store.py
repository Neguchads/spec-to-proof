"""POSIX trusted journal storage fixtures; no external issuer is simulated."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.append_task_event import append
from scripts.validate_trusted import Blocked, digest

CONTRACT = "b" * 64
COMMIT = "1" * 40


@unittest.skipUnless(os.name == "posix", "POSIX journal adapter")
class JournalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.policy = self.root / "policy.json"
        self.journal = self.root / "journal.json"
        self.pin = self.write(self.policy, {
            "version": 1, "tasks": {"A": {
                "depends_on": [], "contract_sha256": CONTRACT,
                "max_attempts": 3, "max_elapsed_ms": 100,
                "max_same_failure": 2, "max_no_progress": 2}}
        })
        self.head = self.write(self.journal, {
            "version": 1, "policy_sha256": self.pin, "events": []
        })

    def write(self, path, obj):
        raw = json.dumps(obj).encode()
        path.write_bytes(raw)
        return digest(raw)

    def add(self, event, **kwargs):
        args = dict(policy_path=self.policy, policy_sha256=self.pin,
                    journal_path=self.journal, expected_sha256=self.head, event=event)
        args.update(kwargs)
        return append(**args)

    def start(self):
        return {"seq": 1, "task": "A", "event": "start", "elapsed_ms": 0}

    def test_append_and_resume(self):
        first = self.add(self.start())
        self.assertEqual(first["states"]["A"]["status"], "implementing")
        self.head = first["journal_sha256"]
        second = self.add({"seq": 2, "task": "A", "event": "submit",
                           "elapsed_ms": 1, "candidate": COMMIT})
        self.assertEqual(second["states"]["A"]["status"], "verifying")
        self.assertEqual(digest(self.journal.read_bytes()), second["journal_sha256"])
        self.assertEqual(len(json.loads(self.journal.read_bytes())["events"]), 2)

    def test_stale_writer_rejected(self):
        first = self.add(self.start())
        with self.assertRaisesRegex(Blocked, "stale"):
            self.add(self.start())
        self.assertEqual(digest(self.journal.read_bytes()), first["journal_sha256"])

    def test_invalid_transition_preserves_head(self):
        with self.assertRaises(Blocked):
            self.add({"seq": 1, "task": "A", "event": "submit",
                      "elapsed_ms": 1, "candidate": COMMIT})
        self.assertEqual(digest(self.journal.read_bytes()), self.head)

    def test_wrong_sequence_preserves_head(self):
        with self.assertRaisesRegex(Blocked, "sequence"):
            self.add(dict(self.start(), seq=2))
        self.assertEqual(digest(self.journal.read_bytes()), self.head)

    def test_expired_event_is_persisted_as_blocked(self):
        result = self.add(dict(self.start(), elapsed_ms=100))
        self.assertEqual(result["states"]["A"]["status"], "blocked")
        self.assertEqual(digest(self.journal.read_bytes()), result["journal_sha256"])

    def test_lock_contention(self):
        import fcntl
        with (self.root / "journal.json.lock").open("wb") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            with self.assertRaisesRegex(Blocked, "busy"):
                self.add(self.start())
        self.assertEqual(digest(self.journal.read_bytes()), self.head)

    def test_failed_replace_preserves_previous_head(self):
        with patch("scripts.append_task_event.os.replace", side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):
                self.add(self.start())
        self.assertEqual(digest(self.journal.read_bytes()), self.head)
        self.assertFalse(list(self.root.glob(".journal-*")))

    def test_post_replace_fsync_failure_requires_reconciliation(self):
        with patch("scripts.append_task_event.os.fsync", side_effect=[None, OSError("directory")]):
            with self.assertRaises(OSError):
                self.add(self.start())
        self.assertNotEqual(digest(self.journal.read_bytes()), self.head)
        with self.assertRaisesRegex(Blocked, "stale"):
            self.add(self.start())

    def test_lock_symlink_rejected(self):
        (self.root / "journal.json.lock").symlink_to(self.policy)
        with self.assertRaises(OSError):
            self.add(self.start())
        self.assertEqual(digest(self.journal.read_bytes()), self.head)
