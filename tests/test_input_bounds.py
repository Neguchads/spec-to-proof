"""Regression cases for bounded inputs and fail-closed parsing."""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.bounded_input import decode_json, read_bounded
from scripts.validate_evidence import main
from scripts.validate_trusted import Blocked, evidence_digest, git, safe_path


class InputBoundsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "data.json"

    def test_bounded_read(self):
        self.path.write_bytes(b"x" * 9)
        self.assertEqual(read_bounded(self.path, 9), b"x" * 9)
        with self.assertRaisesRegex(ValueError, "budget"):
            read_bounded(self.path, 8)

    def test_nonfinite_json(self):
        for raw in (b'{"x":NaN}', b'{"x":Infinity}', b'{"x":1e999}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                decode_json(raw)

    def test_nested_json(self):
        with self.assertRaises(ValueError):
            decode_json(b"[" * 5000 + b"]" * 5000)

    def test_lone_surrogate(self):
        with self.assertRaises(ValueError):
            decode_json(b'{"x":"\\ud800"}')

    def test_cli_invalid_json(self):
        self.path.write_bytes(b'{"x":NaN}')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([str(self.path)]), 2)

    def test_hardlink_input(self):
        self.path.write_bytes(b"{}")
        try:
            os.link(self.path, self.root / "alias")
        except OSError:
            self.skipTest("hardlinks unavailable")
        with self.assertRaisesRegex(ValueError, "single-link"):
            read_bounded(self.path)

    def test_nonregular_input(self):
        with self.assertRaisesRegex(ValueError, "regular"):
            read_bounded(self.root)

    def test_fifo_input_never_opened(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO unavailable")
        os.mkfifo(self.path)
        with self.assertRaisesRegex(ValueError, "regular"):
            read_bounded(self.path)

    def test_evidence_budget(self):
        self.path.write_bytes(b"1234")
        self.assertEqual(evidence_digest(self.root, "data.json", 4)[1], 4)
        with self.assertRaisesRegex(ValueError, "budget"):
            evidence_digest(self.root, "data.json", 3)

    def test_portable_path_rejections(self):
        for name in ("../x", "/x", "a\\b", "C:x", "a/CON.txt", "a/LPT1",
                     "a/x.", "a/x ", "a/\n", "a#fragment", "a//b"):
            with self.subTest(name=name):
                self.assertFalse(safe_path(name))
        self.assertTrue(safe_path("artifacts/run.json"))

    def test_git_output_budget(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        with patch("scripts.validate_trusted.MAX_GIT_OUTPUT", 4):
            with self.assertRaisesRegex(Blocked, "output"):
                git(self.root, "--version")

    def test_depth_limit_and_quoted_brackets(self):
        self.assertEqual(decode_json(b'{"x":"' + b"[" * 200 + b'"}')["x"],
                         "[" * 200)
        decode_json(b"[" * 64 + b"]" * 64)
        with self.assertRaisesRegex(ValueError, "depth budget"):
            decode_json(b"[" * 65 + b"]" * 65)
