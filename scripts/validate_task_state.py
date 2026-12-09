#!/usr/bin/env python3
"""Replay a trusted task journal and enforce transition and retry policy."""
import argparse
import json
import sys

try:
    from .validate_trusted import (Blocked, commit_id, is_digest, load_pinned,
                                   require)
except ImportError:
    from validate_trusted import (Blocked, commit_id, is_digest, load_pinned,
                                  require)

MAX_TASKS = 128
MAX_EVENTS = 4096


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def name(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def replay(policy, journal, policy_pin):
    """Return derived state; caller must authenticate journal and observations."""
    require(type(policy.get("version")) is int and policy["version"] == 1,
            "unsupported policy version")
    require(type(journal.get("version")) is int and journal["version"] == 1,
            "unsupported journal version")
    require(journal.get("policy_sha256") == policy_pin, "journal policy mismatch")
    tasks = policy.get("tasks")
    require(isinstance(tasks, dict) and 0 < len(tasks) <= MAX_TASKS, "invalid tasks")
    for tid, spec in tasks.items():
        require(name(tid) and isinstance(spec, dict), "invalid task")
        deps = spec.get("depends_on")
        require(isinstance(deps, list) and all(name(d) and d in tasks
                and d != tid for d in deps), "invalid dependencies")
        require(len(set(deps)) == len(deps), "duplicate dependency")
        require(integer(spec.get("max_attempts"), 1)
                and integer(spec.get("max_elapsed_ms"), 1)
                and integer(spec.get("max_same_failure"), 1)
                and integer(spec.get("max_no_progress"), 1), "invalid budget")
        require(is_digest(spec.get("contract_sha256")), "invalid task contract pin")
    visiting, visited = set(), set()

    def visit(tid):
        require(tid not in visiting, "dependency cycle")
        if tid in visited:
            return
        visiting.add(tid)
        for dep in tasks[tid]["depends_on"]:
            visit(dep)
        visiting.remove(tid)
        visited.add(tid)

    for tid in tasks:
        visit(tid)
    states = {tid: {"status": "planned", "attempts": 0, "elapsed_ms": 0,
                    "candidate": None, "same_failure": 0, "last_failure": None,
                    "no_progress": 0, "reason": None, "receipt_sha256": None}
              for tid in tasks}
    events = journal.get("events")
    require(isinstance(events, list) and len(events) <= MAX_EVENTS, "invalid event list")

    def block(state, reason):
        state["status"] = "blocked"
        state["reason"] = reason

    for seq, event in enumerate(events, 1):
        require(isinstance(event, dict) and type(event.get("seq")) is int
                and event["seq"] == seq, "non-contiguous journal sequence")
        tid, action = event.get("task"), event.get("event")
        require(name(tid) and tid in tasks and name(action), "unknown task/event")
        state, spec = states[tid], tasks[tid]
        current = state["status"]
        require(current not in ("blocked", "verified"), "terminal task is immutable")
        require(action in ("start", "submit", "failure", "verified", "block", "tick"),
                "unknown event type")
        elapsed = event.get("elapsed_ms")
        require(integer(elapsed) and elapsed >= state["elapsed_ms"],
                "elapsed budget counter regressed")
        state["elapsed_ms"] = elapsed
        if action == "start":
            require(current in ("planned", "retry"), "start out of order")
            require(all(states[dep]["status"] == "verified" for dep in spec["depends_on"]),
                    "dependency not verified")
            if state["attempts"] >= spec["max_attempts"]:
                block(state, "attempt budget exhausted")
                continue
            state["attempts"] += 1
            state["candidate"] = None
            state["status"] = "implementing"
        elif action == "submit":
            require(current == "implementing", "submit out of order")
            require(commit_id(event.get("candidate")), "invalid candidate commit")
            state["candidate"] = event["candidate"]
            state["status"] = "verifying"
        elif action == "failure":
            require(current == "verifying", "failure out of order")
            require(event.get("candidate") == state["candidate"], "stale failure")
            fingerprint = event.get("fingerprint")
            require(is_digest(fingerprint), "invalid failure fingerprint")
            progress, regression = event.get("progress"), event.get("regression")
            require(type(progress) is bool and type(regression) is bool,
                    "invalid failure observations")
            state["same_failure"] = (state["same_failure"] + 1
                                     if fingerprint == state["last_failure"] else 1)
            state["last_failure"] = fingerprint
            state["no_progress"] = 0 if progress else state["no_progress"] + 1
            if regression:
                block(state, "regression reintroduced")
            elif state["same_failure"] >= spec["max_same_failure"]:
                block(state, "repeated failure")
            elif state["no_progress"] >= spec["max_no_progress"]:
                block(state, "no measurable progress")
            elif state["attempts"] >= spec["max_attempts"]:
                block(state, "attempt budget exhausted")
            else:
                state["status"] = "retry"
        elif action == "verified":
            require(current == "verifying", "verification out of order")
            require(event.get("candidate") == state["candidate"], "stale verification")
            require(event.get("contract_sha256") == spec["contract_sha256"],
                    "verification contract mismatch")
            require(is_digest(event.get("receipt_sha256")), "missing receipt pin")
            # The trusted orchestrator must validate the receipt and all required
            # runtime/review gates before appending this event. No self-attestation.
            state["receipt_sha256"] = event["receipt_sha256"]
            state["status"] = "verified"
        elif action == "block":
            require(name(event.get("reason")), "missing blocker reason")
            block(state, event["reason"])
        elif action == "tick":
            require(current in ("implementing", "verifying", "retry"), "tick out of order")
        if elapsed >= spec["max_elapsed_ms"]:
            state["receipt_sha256"] = None
            block(state, "elapsed budget exhausted")
    return states


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("policy-path", "policy-sha256", "journal-path", "journal-sha256"):
        parser.add_argument("--" + arg, required=True)
    args = parser.parse_args(argv)
    try:
        policy = load_pinned(args.policy_path, args.policy_sha256)
        journal = load_pinned(args.journal_path, args.journal_sha256)
        states = replay(policy, journal, args.policy_sha256)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(states, sort_keys=True, indent=2))
    return 1 if any(s["status"] == "blocked" for s in states.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
