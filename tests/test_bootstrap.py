"""Run real smoke checks on disposable copies of the starter."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STARTER = Path(__file__).resolve().parents[1] / "examples/greenfield/python-cli"


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "starter"
        shutil.copytree(STARTER, self.root)

    def smoke(self):
        return subprocess.run(
            [sys.executable, str(self.root / "tests/acceptance/smoke.py")],
            capture_output=True, text=True, timeout=10, check=False
        )

    def test_actual_smoke(self):
        result = self.smoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_wrong_output_fails(self):
        (self.root / "app.py").write_text('print("wrong")\n', encoding="utf-8")
        self.assertNotEqual(self.smoke().returncode, 0)

    def test_nonzero_exit_fails_even_with_correct_output(self):
        (self.root / "app.py").write_text(
            'print("spec-to-proof: ready")\nraise SystemExit(1)\n', encoding="utf-8")
        self.assertNotEqual(self.smoke().returncode, 0)

    def test_stderr_fails(self):
        (self.root / "app.py").write_text(
            'import sys\nprint("spec-to-proof: ready")\nprint("error", file=sys.stderr)\n',
            encoding="utf-8")
        self.assertNotEqual(self.smoke().returncode, 0)

    def test_plan_is_ordered_and_not_verified(self):
        plan = json.loads((self.root / "state/tasks.json").read_text())
        self.assertEqual(plan["kind"], "planning-only")
        self.assertTrue(5 <= len(plan["tasks"]) <= 10)
        seen = set()
        for task in plan["tasks"]:
            self.assertNotIn(task["id"], seen)
            self.assertTrue(set(task["depends_on"]) <= seen)
            self.assertNotIn("status", task)
            seen.add(task["id"])
        self.assertEqual(plan["tasks"][0]["check"], "python3 tests/acceptance/smoke.py")

    def test_concise_guide_and_handoff(self):
        self.assertLessEqual(len((self.root / "AGENTS.md").read_text().splitlines()), 80)
        self.assertTrue((self.root / "state/progress.txt").read_text().strip())
        self.assertTrue((self.root / "ERRORS.md").read_text().strip())
