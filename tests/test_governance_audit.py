"""Self-tests for the read-only governance audit.

Each test builds a fixture workspace in a temp directory and runs the
audit as a subprocess, exactly as a user would. Criterion IDs (C01-C08)
match the acceptance criteria in README.md.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
AUDIT = PROJECT / "scripts" / "governance_audit.py"

GIT_ENV = dict(
    os.environ,
    GIT_AUTHOR_NAME="Governance Test",
    GIT_AUTHOR_EMAIL="test@example.invalid",
    GIT_COMMITTER_NAME="Governance Test",
    GIT_COMMITTER_EMAIL="test@example.invalid",
    PYTHONDONTWRITEBYTECODE="1",
)


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True,
                   capture_output=True, text=True, env=GIT_ENV)


def make_repo(path: Path, docs=("README.md", "ROADMAP.md", "HANDOFF.md"),
              branches=("development",), verification=True) -> Path:
    path.mkdir(parents=True)
    git(path, "init", "-q", "-b", "main")
    for doc in docs:
        (path / doc).write_text(f"# {doc}\n", encoding="utf-8")
    (path / "code.txt").write_text("base\n", encoding="utf-8")
    if verification:
        record = path / "logs" / "verification" / "2026-01-01-fixture"
        record.mkdir(parents=True)
        (record / "verification.md").write_text("# Verification\n",
                                                encoding="utf-8")
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", "initial")
    for branch in branches:
        git(path, "branch", branch)
    return path


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            file_path = Path(dirpath) / name
            digest.update(file_path.relative_to(root).as_posix().encode())
            digest.update(file_path.read_bytes())
    return digest.hexdigest()


class GovernanceAuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir()
        self.policy = self.base / "policy.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_audit(self, policy_overrides=None, *extra_args):
        policy = {"duplicateToolMinBytes": 1024}
        if policy_overrides:
            policy.update(policy_overrides)
        self.policy.write_text(json.dumps(policy), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(AUDIT), str(self.workspace),
             "--policy", str(self.policy), "--json", *extra_args],
            capture_output=True, text=True, env=GIT_ENV)
        report = json.loads(result.stdout) if result.stdout.strip() else {}
        return result.returncode, report

    @staticmethod
    def findings(report, rule=None, status=None):
        return [f for f in report.get("findings", [])
                if (rule is None or f["rule"] == rule)
                and (status is None or f["status"] == status)]

    def test_c01_clean_workspace_passes(self):
        make_repo(self.workspace / "repo-a")
        code, report = self.run_audit(None, "--check-conflicts")
        self.assertEqual(code, 0, report)
        self.assertEqual(self.findings(report, status="FAIL"), [])
        self.assertTrue(self.findings(report, "G6", "PASS"))

    def test_c02_missing_branch_and_doc_fail(self):
        make_repo(self.workspace / "repo-a",
                  docs=("README.md",), branches=())
        code, report = self.run_audit()
        self.assertEqual(code, 1, report)
        self.assertTrue(self.findings(report, "G1", "FAIL"))
        self.assertTrue(self.findings(report, "G4", "FAIL"))

    def test_c03_lock_and_quarantine_warn_without_failing(self):
        repo = make_repo(self.workspace / "repo-a")
        (repo / ".agent-lock.json").write_text(
            json.dumps({"activeAgent": True}), encoding="utf-8")
        quarantine = self.workspace / "_apagar"
        quarantine.mkdir()
        (quarantine / "pending.txt").write_text("x", encoding="utf-8")
        code, report = self.run_audit()
        self.assertEqual(code, 0, report)
        self.assertTrue(self.findings(report, "G7", "WARN"))
        self.assertTrue(self.findings(report, "G8", "WARN"))

    def test_c04_excluded_path_not_inspected(self):
        make_repo(self.workspace / "repo-a")
        make_repo(self.workspace / "android" / "broken",
                  docs=(), branches=(), verification=False)
        code, report = self.run_audit()
        self.assertEqual(code, 0, report)
        scopes = [f["scope"] for f in report["findings"]]
        self.assertFalse(any("broken" in scope for scope in scopes),
                         report)
        g5 = self.findings(report, "G5", "PASS")
        self.assertTrue(any("android" in f["message"] for f in g5), report)

    def test_c05_audit_is_read_only(self):
        repo = make_repo(self.workspace / "repo-a")
        (repo / ".agent-lock.json").write_text(
            json.dumps({"activeAgent": True}), encoding="utf-8")
        before = tree_hash(self.workspace)
        code, _report = self.run_audit(None, "--check-conflicts")
        after = tree_hash(self.workspace)
        self.assertEqual(code, 0)
        self.assertEqual(before, after)

    def test_c06_conflict_probe_warns_on_overlap(self):
        repo = make_repo(self.workspace / "repo-a")
        git(repo, "checkout", "-q", "development")
        (repo / "code.txt").write_text("development\n", encoding="utf-8")
        git(repo, "commit", "-q", "-am", "dev change")
        git(repo, "checkout", "-q", "main")
        (repo / "code.txt").write_text("main\n", encoding="utf-8")
        git(repo, "commit", "-q", "-am", "main change")
        code, report = self.run_audit(None, "--check-conflicts")
        self.assertEqual(code, 0, report)
        g6_warn = self.findings(report, "G6", "WARN")
        self.assertTrue(any("code.txt" in f["message"] for f in g6_warn),
                        report)

    def test_c07_duplicate_heavy_tools_warn(self):
        for name in ("repo-a", "repo-b"):
            repo = make_repo(self.workspace / name)
            tools = repo / "tools"
            tools.mkdir()
            (tools / "big.bin").write_bytes(b"x" * 4096)
        code, report = self.run_audit()
        self.assertEqual(code, 0, report)
        self.assertTrue(self.findings(report, "G3", "WARN"), report)

    def test_c09_excluded_heavy_dir_never_inspected(self):
        # A heavy "tools" copy inside the excluded android/ tree must
        # not be sized or counted as a duplicate of the repo's copy.
        repo = make_repo(self.workspace / "repo-a")
        tools = repo / "tools"
        tools.mkdir()
        (tools / "big.bin").write_bytes(b"x" * 4096)
        excluded_tools = self.workspace / "android" / "tools"
        excluded_tools.mkdir(parents=True)
        (excluded_tools / "big.bin").write_bytes(b"x" * 4096)
        quarantine_tools = self.workspace / "_apagar" / "tools"
        quarantine_tools.mkdir(parents=True)
        (quarantine_tools / "big.bin").write_bytes(b"x" * 4096)
        code, report = self.run_audit()
        self.assertEqual(code, 0, report)
        self.assertEqual(self.findings(report, "G3", "WARN"), [], report)

    def test_c08_invalid_policy_exits_2(self):
        make_repo(self.workspace / "repo-a")
        self.policy.write_text('{"unknownKey": 1}', encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(AUDIT), str(self.workspace),
             "--policy", str(self.policy)],
            capture_output=True, text=True, env=GIT_ENV)
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown policy keys", result.stderr)


if __name__ == "__main__":
    unittest.main()
