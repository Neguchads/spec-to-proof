#!/usr/bin/env python3
"""Reference data-only verifier: inspect committed blobs; never execute candidate code."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

try:
    from .validate_trusted import (Blocked, check_contract, check_oracles,
        criterion_map, digest, git, is_digest, load_pinned, require,
        review_set, safe_path, tree, verify)
    from .validate_evidence import validate
except ImportError:
    from validate_trusted import (Blocked, check_contract, check_oracles,
        criterion_map, digest, git, is_digest, load_pinned, require,
        review_set, safe_path, tree, verify)
    from validate_evidence import validate

MAX_BLOB = 1024 * 1024
MAX_CHECKS = 64


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode("utf-8")


def write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def run(*, contract_path, contract_sha256, repo, candidate, output):
    """Run trusted exact-byte checks; output must be outside builder authority."""
    contract = load_pinned(contract_path, contract_sha256)
    require(type(contract.get("version")) is int and contract["version"] == 1,
            "unsupported contract version")
    require(contract.get("mode") in ("lite", "standard"),
            "data-only pilot does not support Strict or independent reviews")
    require(not review_set(contract.get("required_reviews")),
            "data-only pilot cannot satisfy review requirements")
    criteria = criterion_map(contract.get("criteria"))
    checks = contract.get("data_checks")
    require(isinstance(checks, dict) and set(checks) == set(criteria)
            and len(checks) <= MAX_CHECKS, "invalid data check coverage")
    require(all(required for required, _ in criteria.values()),
            "pilot supports required criteria only")
    check_oracles(repo, contract.get("baseline_commit"), candidate,
                  contract.get("protected_paths"))
    entries = tree(repo, candidate)
    observations = []
    for index, (cid, (mandatory, expected)) in enumerate(criteria.items(), 1):
        check = checks[cid]
        require(isinstance(check, dict), "invalid data check")
        name, wanted = check.get("path"), check.get("sha256")
        require(safe_path(name) and is_digest(wanted), "invalid data oracle")
        meta = entries.get(name.encode("utf-8"), b"").split(b" ")
        require(len(meta) == 3 and meta[0] in (b"100644", b"100755")
                and meta[1] == b"blob", "candidate data must be a regular tracked blob")
        oid = meta[2].decode("ascii")
        size = int(git(repo, "cat-file", "-s", oid))
        require(0 <= size <= MAX_BLOB, "candidate blob exceeds pilot budget")
        data = git(repo, "cat-file", "blob", oid)
        require(len(data) == size, "candidate blob size mismatch")
        actual = digest(data)
        require(actual == wanted, f"{cid}: data oracle mismatch")
        observations.append((cid, mandatory, expected, f"C{index:03d}.json", {
            "candidate_commit": candidate, "criterion_id": cid,
            "check": "exact committed blob SHA-256", "path": name,
            "git_blob": oid, "bytes": size, "expected_sha256": wanted,
            "observed_sha256": actual, "status": "passed"
        }))
    artifact = "git-tree:" + candidate
    record = {"mode": contract["mode"], "artifact_id": artifact,
              "builder": "candidate-author", "required_reviews": [],
              "criteria": [{"id": cid, "required": mandatory, "expected": expected,
                            "observed": "Exact committed data SHA-256 matched",
                            "status": "passed", "artifact_id": artifact,
                            "evidence": [filename]}
                           for cid, mandatory, expected, filename, _ in observations],
              "reviews": [], "findings": []}
    check_contract(contract, record)
    require(not validate(record), "generated record failed structural validation")
    # Never overwrite a prior result. No success receipt for a failed oracle.
    output = Path(output)
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    evidence = output / "evidence"
    evidence.mkdir(mode=0o700)
    manifest = {}
    for _, _, _, filename, observation in observations:
        raw = encode(observation)
        write_new(evidence / filename, raw)
        manifest[filename] = digest(raw)
    raw = encode(record)
    write_new(output / "record.json", raw)
    receipt = {"version": 1, "candidate_commit": candidate,
               "contract_sha256": contract_sha256, "record_sha256": digest(raw),
               "artifact_id": artifact, "evidence": manifest}
    raw = encode(receipt)
    pin = digest(raw)
    write_new(output / "receipt.json", raw)
    verify(contract_path=contract_path, contract_sha256=contract_sha256,
           receipt_path=output / "receipt.json", receipt_sha256=pin,
           record_path=output / "record.json", evidence_root=evidence,
           repo=repo, candidate=candidate)
    # A completion marker is emitted only after integrity validation.
    write_new(output / "receipt.sha256", (pin + "\n").encode("ascii"))
    return pin


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("contract-path", "contract-sha256", "repo", "candidate", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    try:
        pin = run(**vars(args))
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print("DATA-ONLY FIXTURE PASS; receipt SHA-256: " + pin)
    return 0


if __name__ == "__main__":
    sys.exit(main())
