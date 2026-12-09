#!/usr/bin/env python3
"""Check a candidate against independently pinned contract and evidence receipt."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    from .validate_evidence import unique_object, validate
except ImportError:
    from validate_evidence import unique_object, validate

HEX = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
MODES = {"lite", "standard", "strict"}
REVIEWS = {"artifact", "technical", "human"}


class Blocked(ValueError):
    """A required trust or consistency check did not pass."""


def require(condition, message):
    if not condition:
        raise Blocked(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def is_digest(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def commit_id(value):
    return isinstance(value, str) and COMMIT.fullmatch(value) is not None


def safe_path(value):
    return (isinstance(value, str) and bool(value) and
            not any(c in value for c in ("\\", ":", "\x00")) and
            all(part not in ("", ".", "..") for part in value.split("/")))


def load_pinned(path, expected):
    require(is_digest(expected), "invalid external SHA-256 pin")
    raw = Path(path).read_bytes()
    require(digest(raw) == expected, "pinned input digest mismatch")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    require(isinstance(value, dict), "pinned input must be an object")
    return value


def git(repo, *args):
    # Repository and object store must be supplied by the trusted runner.
    env = {key: val for key, val in os.environ.items()
           if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=False, timeout=30
    )
    require(result.returncode == 0, f"Git check failed: {args[0]}")
    return result.stdout


def tree(repo, revision):
    require(commit_id(revision), "expected full immutable Git commit ID")
    resolved = git(repo, "rev-parse", "--verify", revision + "^{commit}")
    require(resolved.decode("ascii").strip() == revision, "not an exact commit")
    raw = git(repo, "ls-tree", "-r", "-z", revision)
    entries = {}
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        metadata, path = entry.split(b"\t", 1)
        entries[path] = metadata
    return entries


def protected_snapshot(entries, scopes):
    result = {}
    for scope in scopes:
        key = scope.encode("utf-8")
        matches = {path: meta for path, meta in entries.items()
                   if path == key or path.startswith(key + b"/")}
        require(bool(matches), "protected scope missing: " + scope)
        # Accept regular tracked files only, not symlinks or submodules.
        require(all(meta.split(b" ", 1)[0] in (b"100644", b"100755")
                    for meta in matches.values()),
                "unsupported protected entry: " + scope)
        result.update(matches)
    return result


def check_oracles(repo, base, candidate, scopes):
    require(isinstance(scopes, list) and bool(scopes) and
            all(safe_path(s) for s in scopes), "invalid protected paths")
    require(len(set(scopes)) == len(scopes), "duplicate protected scope")
    old = tree(repo, base)
    new = tree(repo, candidate)
    git(repo, "merge-base", "--is-ancestor", base, candidate)
    require(protected_snapshot(old, scopes) == protected_snapshot(new, scopes),
            "protected oracle tree changed")


def criterion_map(items):
    require(isinstance(items, list) and bool(items), "missing contract criteria")
    result = {}
    for item in items:
        require(isinstance(item, dict), "invalid criterion")
        cid, mandatory, expected = (item.get("id"), item.get("required"),
                                    item.get("expected"))
        require(isinstance(cid, str) and bool(cid.strip()) and cid == cid.strip()
                and cid not in result, "invalid or duplicate criterion ID")
        require(type(mandatory) is bool and isinstance(expected, str)
                and bool(expected.strip()), "invalid criterion contract")
        result[cid] = (mandatory, expected)
    require(any(mandatory for mandatory, _ in result.values()),
            "contract has no mandatory criterion")
    return result


def review_set(value):
    require(isinstance(value, list) and all(isinstance(k, str) and k in REVIEWS
                                            for k in value),
            "invalid required review kinds")
    require(len(set(value)) == len(value), "duplicate required review")
    return set(value)


def check_contract(contract, record):
    require(type(contract.get("version")) is int and contract["version"] == 1,
            "unsupported contract version")
    mode = contract.get("mode")
    require(isinstance(mode, str) and mode in MODES, "invalid approved mode")
    require(record.get("mode") == mode, "assurance mode changed")
    require(criterion_map(contract.get("criteria")) ==
            criterion_map(record.get("criteria")), "criterion contract changed")
    required = review_set(contract.get("required_reviews"))
    if mode == "strict":
        required.update({"artifact", "technical"})
    actual = review_set(record.get("required_reviews"))
    if mode == "strict":
        actual.update({"artifact", "technical"})
    require(required <= actual, "approved review requirement omitted")


def evidence_refs(record):
    paths = set()
    for group in ("criteria", "reviews", "findings"):
        for entry in record[group]:
            for field in ("evidence", "rerun_evidence"):
                if field in entry:
                    values = entry[field]
                    require(isinstance(values, list) and
                            all(safe_path(p) for p in values),
                            "invalid evidence path")
                    paths.update(values)
    return paths


def file_digest(root, name):
    require(safe_path(name), "unsafe evidence path")
    # Root must be a trusted, stable staging directory, not builder-writable.
    root = Path(root).resolve(strict=True)
    require(root.is_dir(), "evidence root is not a directory")
    current = root
    for part in name.split("/"):
        current = current / part
        require(not current.is_symlink(), "symlink evidence rejected")
    require(current.resolve(strict=True).is_relative_to(root) and current.is_file(),
            "evidence is not a regular file inside root")
    h = hashlib.sha256()
    with current.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(*, contract_path, contract_sha256, receipt_path, receipt_sha256,
           record_path, evidence_root, repo, candidate):
    contract = load_pinned(contract_path, contract_sha256)
    receipt = load_pinned(receipt_path, receipt_sha256)
    require(type(receipt.get("version")) is int and receipt["version"] == 1,
            "unsupported receipt version")
    require(commit_id(candidate) and receipt.get("candidate_commit") == candidate,
            "receipt is for a different candidate")
    require(receipt.get("contract_sha256") == contract_sha256,
            "receipt is for a different contract")
    raw = Path(record_path).read_bytes()
    require(receipt.get("record_sha256") == digest(raw), "record digest mismatch")
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    errors = validate(record)
    require(not errors, "structural gate: " + "; ".join(errors))
    require(record.get("artifact_id") == receipt.get("artifact_id"),
            "receipt artifact mismatch")
    check_contract(contract, record)
    check_oracles(repo, contract.get("baseline_commit"), candidate,
                  contract.get("protected_paths"))
    paths = evidence_refs(record)
    manifest = receipt.get("evidence")
    require(isinstance(manifest, dict) and bool(paths) and set(manifest) == paths,
            "evidence manifest does not match referenced files")
    for path, expected in manifest.items():
        require(is_digest(expected), "invalid evidence digest")
        require(file_digest(evidence_root, path) == expected,
                "evidence content changed: " + path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("contract-path", "contract-sha256", "receipt-path",
                 "receipt-sha256", "record-path", "evidence-root", "repo",
                 "candidate"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    try:
        verify(**vars(args))
    except (Blocked, OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print("INTEGRITY PASS ONLY — independent execution and reviewer provenance remain external obligations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
