#!/usr/bin/env python3
"""Trusted receipt-to-journal bridge; verifies integrity before a verified event."""
import argparse
import sys
import json
import time
import subprocess

try:
    from .append_task_event import append
    from .validate_trusted import load_pinned, require, verify
    from .validate_task_state import replay
except ImportError:
    from append_task_event import append
    from validate_trusted import load_pinned, require, verify, digest
    from validate_task_state import replay


def promote(*, policy_path, policy_sha256, journal_path, expected_sha256,
            task, contract_path, receipt_path, receipt_sha256, record_path,
            evidence_root, repo, trusted_elapsed_ms):
    """Caller must authenticate receipt issuer and elapsed accounting externally.

    This bridge cannot certify runtime correctness or reviewer provenance.
    Both policy and receipt pins must arrive from outside builder authority.
    """
    policy = load_pinned(policy_path, policy_sha256)
    journal = load_pinned(journal_path, expected_sha256)
    states = replay(policy, journal, policy_sha256)
    require(isinstance(task, str) and task in states, "unknown task")
    state = states[task]
    require(state["status"] == "verifying", "task not verifying")
    require(type(trusted_elapsed_ms) is int and
            trusted_elapsed_ms >= state["elapsed_ms"], "invalid trusted elapsed counter")
    spec = policy["tasks"][task]
    start = time.monotonic_ns()
    # The existing state transition performs the deadline check again under CAS.
    def event(kind, **fields):
        elapsed = trusted_elapsed_ms + (time.monotonic_ns() - start + 999999) // 1000000
        return append(policy_path=policy_path, policy_sha256=policy_sha256,
                      journal_path=journal_path, expected_sha256=expected_sha256,
                      event={"seq": len(journal["events"]) + 1, "task": task,
                             "event": kind, "elapsed_ms": elapsed, **fields})
    if trusted_elapsed_ms >= spec["max_elapsed_ms"]:
        return event("block", reason="elapsed budget exhausted")
    verify(contract_path=contract_path, contract_sha256=spec["contract_sha256"],
           receipt_path=receipt_path, receipt_sha256=receipt_sha256,
           record_path=record_path, evidence_root=evidence_root,
           repo=repo, candidate=state["candidate"])
    return event("verified", candidate=state["candidate"],
                 contract_sha256=spec["contract_sha256"], receipt_sha256=receipt_sha256)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("policy-path", "policy-sha256", "journal-path", "expected-sha256",
                 "task", "contract-path", "receipt-path", "receipt-sha256",
                 "record-path", "evidence-root", "repo"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--trusted-elapsed-ms", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        result = promote(**vars(args))
    except (OSError, ValueError, TypeError, RecursionError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}; reconcile trusted journal before retry", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0 if result["states"][args.task]["status"] == "verified" else 1


if __name__ == "__main__":
    sys.exit(main())
