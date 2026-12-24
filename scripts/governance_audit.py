#!/usr/bin/env python3
"""Read-only workspace governance audit (adapted G1-G8 gate).

Adaptation of the governance idea documented in the spec-to-proof skill
(references/workspace-governance.md): a declarative policy, a read-only
sensor that reports PASS/WARN/FAIL/SKIP per rule, and remediation kept as
a separate, explicitly approved step.

This tool never writes, moves, or deletes anything in the audited
workspace. It only reads files and runs read-only git plumbing with
GIT_OPTIONAL_LOCKS=0. The report goes to stdout.

Exit codes: 0 = no FAIL findings, 1 = at least one FAIL, 2 = usage or
policy error.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

PASS, WARN, FAIL, SKIP = "PASS", "WARN", "FAIL", "SKIP"

DEFAULT_POLICY = {
    # Default convention: main (stable) + development (integration).
    # Configure ["main", "dev", "tests"] in the policy when a workspace
    # uses that permanent-branch set instead.
    "permanentBranches": ["main", "development"],
    "warnOnExtraBranches": False,
    "maxWorktrees": 4,
    "watchedFolders": [],  # [{"path": "_backup", "maxItems": 20}]
    "duplicateToolMinBytes": 100 * 1024 * 1024,
    "toolHub": "_Arsenal",
    "docHealthFiles": ["README.md", "ROADMAP.md", "HANDOFF.md"],
    "maxDocLines": 800,
    "maxDocBytes": 64 * 1024,
    "excludedPaths": ["android"],
    "protectedLinks": [],  # [{"path": "shared", "targetContains": "tools"}]
    "conflictProbeBranches": ["main", "development"],
    "quarantineDir": "_apagar",
    "maxDepth": 3,
}


@dataclass
class Finding:
    rule: str
    status: str
    scope: str
    message: str

    def as_dict(self) -> dict:
        return {
            "rule": self.rule,
            "status": self.status,
            "scope": self.scope,
            "message": self.message,
        }


@dataclass
class Repo:
    path: Path
    rel: str
    branches: list = field(default_factory=list)
    worktree_branches: list = field(default_factory=list)
    worktree_count: int = 0
    has_commits: bool = False
    locked: bool = False


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def load_policy(policy_path: str | None) -> dict:
    policy = dict(DEFAULT_POLICY)
    if policy_path:
        raw = Path(policy_path).read_text(encoding="utf-8")
        overrides = json.loads(raw)
        if not isinstance(overrides, dict):
            raise ValueError("policy root must be a JSON object")
        unknown = set(overrides) - set(DEFAULT_POLICY)
        if unknown:
            raise ValueError(f"unknown policy keys: {sorted(unknown)}")
        policy.update(overrides)
    return policy


def is_excluded(rel: str, name: str, excluded: list) -> bool:
    return name in excluded or rel in excluded


def discover(root: Path, policy: dict) -> tuple[list[Repo], list[str]]:
    """Find repositories under root without descending into excluded
    paths or into a repository already found."""
    repos: list[Repo] = []
    skipped: list[str] = []
    excluded = policy["excludedPaths"]
    max_depth = int(policy["maxDepth"])

    def walk(directory: Path, depth: int) -> None:
        if depth > max_depth:
            return
        try:
            entries = sorted(directory.iterdir(), key=lambda p: p.name)
        except OSError:
            return
        for entry in entries:
            if entry.name == ".git" or entry.is_symlink() or not entry.is_dir():
                continue
            rel = entry.relative_to(root).as_posix()
            if is_excluded(rel, entry.name, excluded):
                skipped.append(rel)
                continue
            if (entry / ".git").exists():
                repos.append(Repo(path=entry, rel=rel))
                continue  # do not look for nested repositories
            walk(entry, depth + 1)

    if (root / ".git").exists():
        repos.append(Repo(path=root, rel="."))
    else:
        walk(root, 1)
    return repos, skipped


def inspect_repo(repo: Repo) -> None:
    result = git(repo.path, "for-each-ref", "--format=%(refname:short)",
                 "refs/heads")
    if result.returncode == 0:
        repo.branches = [b for b in result.stdout.splitlines() if b.strip()]
    result = git(repo.path, "worktree", "list", "--porcelain")
    if result.returncode == 0:
        for line in result.stdout.splitlines():
            if line.startswith("worktree "):
                repo.worktree_count += 1
            elif line.startswith("branch refs/heads/"):
                repo.worktree_branches.append(line[len("branch refs/heads/"):])
    repo.has_commits = git(repo.path, "rev-parse", "--verify", "-q",
                           "HEAD").returncode == 0
    lock_file = repo.path / ".agent-lock.json"
    if lock_file.is_file():
        try:
            data = json.loads(lock_file.read_text(encoding="utf-8"))
            repo.locked = bool(data.get("activeAgent", True))
        except (OSError, ValueError):
            repo.locked = True  # unreadable lock: treat as locked


def dir_size(path: Path) -> int:
    total = 0
    for dirpath, dirnames, filenames in os.walk(path, followlinks=False):
        dirnames[:] = [d for d in dirnames
                       if not os.path.islink(os.path.join(dirpath, d))]
        for name in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, name))
            except OSError:
                pass
    return total


def check_g1(repo: Repo, policy: dict, findings: list) -> None:
    permanent = policy["permanentBranches"]
    missing = [b for b in permanent if b not in repo.branches]
    if missing:
        status = WARN if repo.locked else FAIL
        note = " (agent-locked: read-only)" if repo.locked else ""
        findings.append(Finding(
            "G1", status, repo.rel,
            f"missing permanent branch(es): {', '.join(missing)}{note}"))
    else:
        findings.append(Finding(
            "G1", PASS, repo.rel,
            f"permanent branches present: {', '.join(permanent)}"))
    if policy["warnOnExtraBranches"]:
        extra = [b for b in repo.branches if b not in permanent]
        if extra:
            findings.append(Finding(
                "G1", WARN, repo.rel,
                f"extra branch(es): {', '.join(extra)}"))


def check_g2(root: Path, repos: list, policy: dict, findings: list) -> None:
    cap = int(policy["maxWorktrees"])
    for repo in repos:
        if repo.worktree_count > cap:
            findings.append(Finding(
                "G2", FAIL, repo.rel,
                f"{repo.worktree_count} worktrees exceeds cap {cap}"))
        else:
            findings.append(Finding(
                "G2", PASS, repo.rel,
                f"{repo.worktree_count} worktree(s), cap {cap}"))
    for watched in policy["watchedFolders"]:
        folder = root / watched["path"]
        max_items = int(watched["maxItems"])
        if not folder.is_dir():
            findings.append(Finding(
                "G2", SKIP, watched["path"], "watched folder not present"))
            continue
        count = sum(1 for _ in folder.iterdir())
        status = FAIL if count > max_items else PASS
        findings.append(Finding(
            "G2", status, watched["path"],
            f"{count} item(s), cap {max_items}"))


def check_g3(root: Path, repos: list, policy: dict, findings: list) -> None:
    for repo in repos:
        if not repo.has_commits:
            findings.append(Finding(
                "G3", FAIL, repo.rel, "orphan repository: no commits"))
        else:
            findings.append(Finding(
                "G3", PASS, repo.rel, "repository has commits"))

    hub = policy["toolHub"]
    threshold = int(policy["duplicateToolMinBytes"])
    candidates: dict[str, list[tuple[str, int]]] = {}

    never_inspect = set(policy["excludedPaths"]) | {
        hub, ".git", policy["quarantineDir"]}

    def consider(directory: Path, scope: str) -> None:
        # Excluded paths and the quarantine are never inspected, not
        # even sized for duplicate detection.
        if directory.name in never_inspect or directory.is_symlink():
            return
        size = dir_size(directory)
        if size >= threshold:
            candidates.setdefault(directory.name, []).append((scope, size))

    repo_paths = {repo.path for repo in repos}
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if entry.is_dir() and entry not in repo_paths:
            consider(entry, entry.name)
    for repo in repos:
        for entry in sorted(repo.path.iterdir(), key=lambda p: p.name):
            if entry.is_dir():
                consider(entry, f"{repo.rel}/{entry.name}")

    duplicates = {name: places for name, places in candidates.items()
                  if len(places) >= 2}
    if duplicates:
        for name, places in sorted(duplicates.items()):
            listing = ", ".join(
                f"{scope} ({size} bytes)" for scope, size in places)
            findings.append(Finding(
                "G3", WARN, name,
                f"heavy tool directory duplicated outside {hub}: {listing}"))
    else:
        findings.append(Finding(
            "G3", PASS, ".",
            f"no duplicated tool directory >= {threshold} bytes "
            f"outside {hub}"))


def check_g4(repo: Repo, policy: dict, findings: list) -> None:
    missing = [doc for doc in policy["docHealthFiles"]
               if not (repo.path / doc).is_file()]
    if missing:
        findings.append(Finding(
            "G4", FAIL, repo.rel,
            f"missing required doc(s): {', '.join(missing)}"))
    else:
        findings.append(Finding(
            "G4", PASS, repo.rel, "required docs present"))
    for doc in sorted(repo.path.glob("*.md")):
        try:
            raw = doc.read_bytes()
        except OSError:
            continue
        lines = raw.count(b"\n") + 1
        if lines > int(policy["maxDocLines"]) or \
                len(raw) > int(policy["maxDocBytes"]):
            findings.append(Finding(
                "G4", WARN, f"{repo.rel}/{doc.name}",
                f"root doc bloat: {lines} lines, {len(raw)} bytes "
                f"(caps {policy['maxDocLines']} lines / "
                f"{policy['maxDocBytes']} bytes); archive history "
                "instead of growing the root doc"))


def check_g5(root: Path, skipped: list, policy: dict,
             findings: list) -> None:
    for link in policy["protectedLinks"]:
        path = root / link["path"]
        if not path.is_symlink():
            findings.append(Finding(
                "G5", FAIL, link["path"],
                "protected link missing or not a link"))
            continue
        target = os.path.realpath(path)
        if not os.path.exists(target):
            findings.append(Finding(
                "G5", FAIL, link["path"],
                f"protected link target does not exist: {target}"))
            continue
        expected = link.get("targetContains")
        if expected and expected not in target:
            findings.append(Finding(
                "G5", FAIL, link["path"],
                f"protected link resolves to {target}, "
                f"expected it to contain {expected!r}"))
        else:
            findings.append(Finding(
                "G5", PASS, link["path"],
                f"protected link intact -> {target}"))
    if skipped:
        findings.append(Finding(
            "G5", PASS, ".",
            "excluded path(s) present and not inspected: "
            + ", ".join(skipped)))
    elif policy["excludedPaths"]:
        findings.append(Finding(
            "G5", PASS, ".", "no excluded path present"))


def check_g6(repo: Repo, policy: dict, enabled: bool,
             findings: list) -> None:
    """Read-only conflict probe.

    The original gate used `git merge-tree --write-tree`, which writes
    tree objects into the repository. To stay strictly read-only, this
    adaptation reports files changed on both sides since the merge
    base as a potential conflict (WARN), not a proven one.
    """
    branches = policy["conflictProbeBranches"]
    if not enabled:
        findings.append(Finding(
            "G6", SKIP, repo.rel,
            "conflict probe not run (pass --check-conflicts)"))
        return
    if len(branches) != 2 or any(b not in repo.branches for b in branches):
        findings.append(Finding(
            "G6", SKIP, repo.rel,
            f"probe branch(es) not present: {', '.join(branches)}"))
        return
    a, b = branches
    base = git(repo.path, "merge-base", a, b)
    if base.returncode != 0 or not base.stdout.strip():
        findings.append(Finding(
            "G6", WARN, repo.rel,
            f"{a} and {b} have no merge base (unrelated histories?)"))
        return
    base_sha = base.stdout.strip()

    def changed(branch: str) -> set:
        result = git(repo.path, "diff", "--name-only",
                     f"{base_sha}..{branch}")
        return set(result.stdout.splitlines()) if result.returncode == 0 \
            else set()

    overlap = sorted(changed(a) & changed(b))
    if overlap:
        shown = ", ".join(overlap[:5])
        more = f" (+{len(overlap) - 5} more)" if len(overlap) > 5 else ""
        findings.append(Finding(
            "G6", WARN, repo.rel,
            f"potential conflict {a} x {b}: both sides changed "
            f"{shown}{more}"))
    else:
        findings.append(Finding(
            "G6", PASS, repo.rel,
            f"no overlapping changes between {a} and {b}"))


def check_g7(repo: Repo, findings: list) -> None:
    if repo.locked:
        findings.append(Finding(
            "G7", WARN, repo.rel,
            "agent lock active (.agent-lock.json): stay read-only"))
    else:
        findings.append(Finding(
            "G7", PASS, repo.rel, "no active agent lock"))
    records = list((repo.path / "logs" / "verification").glob(
        "*/verification.md")) if (repo.path / "logs").is_dir() else []
    if records:
        findings.append(Finding(
            "G7", PASS, repo.rel,
            f"{len(records)} verification record(s) in logs/verification/"))
    else:
        findings.append(Finding(
            "G7", WARN, repo.rel,
            "no verification record in logs/verification/"))


def check_g8(root: Path, policy: dict, findings: list) -> None:
    quarantine = root / policy["quarantineDir"]
    if quarantine.is_dir():
        items = sorted(p.name for p in quarantine.iterdir())
        if items:
            findings.append(Finding(
                "G8", WARN, policy["quarantineDir"],
                f"{len(items)} item(s) pending manual review: "
                + ", ".join(items[:5])
                + (" ..." if len(items) > 5 else "")))
            return
    findings.append(Finding(
        "G8", PASS, policy["quarantineDir"], "quarantine empty or absent"))


def audit(root: Path, policy: dict, check_conflicts: bool) -> list[Finding]:
    findings: list[Finding] = []
    repos, skipped = discover(root, policy)
    for repo in repos:
        inspect_repo(repo)
    if not repos:
        findings.append(Finding(
            "G1", WARN, ".", "no repositories found under workspace root"))
    for repo in repos:
        check_g1(repo, policy, findings)
    check_g2(root, repos, policy, findings)
    check_g3(root, repos, policy, findings)
    for repo in repos:
        check_g4(repo, policy, findings)
    check_g5(root, skipped, policy, findings)
    for repo in repos:
        check_g6(repo, policy, check_conflicts, findings)
    for repo in repos:
        check_g7(repo, findings)
    check_g8(root, policy, findings)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only workspace governance audit (G1-G8). "
                    "Never writes to the audited workspace.")
    parser.add_argument("root", nargs="?", default=".",
                        help="workspace root (default: current directory)")
    parser.add_argument("--policy", help="path to policy JSON")
    parser.add_argument("--check-conflicts", action="store_true",
                        help="enable the G6 read-only conflict probe")
    parser.add_argument("--json", action="store_true",
                        help="emit the report as JSON")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: workspace root is not a directory: {root}",
              file=sys.stderr)
        return 2
    try:
        policy = load_policy(args.policy)
    except (OSError, ValueError) as exc:
        print(f"error: could not load policy: {exc}", file=sys.stderr)
        return 2

    findings = audit(root, policy, args.check_conflicts)
    counts = {status: sum(1 for f in findings if f.status == status)
              for status in (PASS, WARN, FAIL, SKIP)}

    if args.json:
        print(json.dumps(
            {"root": str(root), "counts": counts,
             "findings": [f.as_dict() for f in findings]},
            indent=2, ensure_ascii=False))
    else:
        for finding in findings:
            print(f"[{finding.status}] {finding.rule} "
                  f"{finding.scope}: {finding.message}")
        print(f"\nSummary: {counts[PASS]} PASS, {counts[WARN]} WARN, "
              f"{counts[FAIL]} FAIL, {counts[SKIP]} SKIP")
    return 1 if counts[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
