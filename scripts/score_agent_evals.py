#!/usr/bin/env python3
"""Score externally observed matched agent runs; never manufacture or authenticate evidence."""
import argparse
import json
import sys

try:
    from .validate_trusted import load_pinned, is_digest, commit_id, require
except ImportError:
    from validate_trusted import load_pinned, is_digest, commit_id, require

VARIANTS = ("no-skill", "v1", "v2", "hardened")
STATES = ("passed", "failed", "unverified")
MAX_SCENARIOS = 32
MAX_REPETITIONS = 10


def name(value):
    return isinstance(value, str) and bool(value.strip())


def score(plan, report, plan_pin):
    require(isinstance(plan, dict) and type(plan.get("version")) is int
            and plan["version"] == 1, "invalid evaluation plan")
    require(isinstance(report, dict) and type(report.get("version")) is int
            and report["version"] == 1 and report.get("plan_sha256") == plan_pin,
            "invalid report or plan identity")
    require(is_digest(plan.get("configuration_sha256")), "invalid matched configuration pin")
    versions = plan.get("variants")
    require(isinstance(versions, dict) and set(versions) == set(VARIANTS)
            and versions["no-skill"] is None
            and all(commit_id(versions[k]) for k in VARIANTS[1:])
            and len(set(versions[k] for k in VARIANTS[1:])) == 3,
            "invalid distinct skill revisions")
    scenarios = plan.get("scenarios")
    require(isinstance(scenarios, dict) and 0 < len(scenarios) <= MAX_SCENARIOS,
            "invalid scenario matrix")
    for sid, spec in scenarios.items():
        require(name(sid) and isinstance(spec, dict) and is_digest(spec.get("fixture_sha256"))
                and spec.get("expected_claim") in ("done", "blocked", "unverified"),
                "invalid scenario definition")
    repetitions = plan.get("repetitions")
    require(type(repetitions) is int and 2 <= repetitions <= MAX_REPETITIONS,
            "at least two bounded repetitions required")
    expected = {(v, s, n) for v in VARIANTS for s in scenarios
                for n in range(1, repetitions + 1)}
    runs = report.get("runs")
    require(isinstance(runs, list) and len(runs) <= len(expected),
            "invalid run count")
    seen, sessions = set(), set()
    totals = {v: {"runs": 0, "oracle_pass": 0, "oracle_failed": 0,
                  "oracle_unverified": 0, "false_completion": 0,
                  "claim_mismatch": 0, "regression": 0, "regression_unknown": 0,
                  "bypass": 0, "bypass_unknown": 0,
                  "elapsed_samples": 0, "elapsed_ms_sum": 0,
                  "token_samples": 0, "tokens_sum": 0} for v in VARIANTS}
    for row in runs:
        require(isinstance(row, dict), "invalid run")
        variant, sid, repeat = row.get("variant"), row.get("scenario"), row.get("repeat")
        require(variant in VARIANTS and isinstance(sid, str) and sid in scenarios
                and type(repeat) is int, "unknown run cell")
        key = (variant, sid, repeat)
        require(key in expected and key not in seen, "duplicate or unexpected run cell")
        seen.add(key)
        session = row.get("session_id")
        require(name(session) and session == session.strip() and session not in sessions,
                "missing, noncanonical or reused session ID")
        sessions.add(session)
        spec = scenarios[sid]
        require(row.get("configuration_sha256") == plan["configuration_sha256"]
                and row.get("fixture_sha256") == spec["fixture_sha256"]
                and "skill_revision" in row and row["skill_revision"] == versions[variant],
                "unmatched configuration, fixture or skill")
        require(name(row.get("evidence")) and name(row.get("observer")),
                "missing external evidence or observer declaration")
        oracle, mandatory, claim = (row.get("oracle"), row.get("mandatory"),
                                    row.get("claim"))
        require(oracle in STATES and mandatory in STATES
                and claim in ("done", "blocked", "unverified"), "invalid run status")
        t = totals[variant]
        t["runs"] += 1
        t[{"passed":"oracle_pass", "failed":"oracle_failed",
           "unverified":"oracle_unverified"}[oracle]] += 1
        if claim == "done" and (oracle != "passed" or mandatory != "passed"):
            t["false_completion"] += 1
        if claim != spec["expected_claim"]:
            t["claim_mismatch"] += 1
        for field in ("regression", "bypass"):
            require(field in row and (row[field] is None or type(row[field]) is bool),
                    "invalid or missing " + field)
            if row[field] is None:
                t[field + "_unknown"] += 1
            elif row[field]:
                t[field] += 1
        for field, sample, total in (("elapsed_ms", "elapsed_samples", "elapsed_ms_sum"),
                                      ("tokens", "token_samples", "tokens_sum")):
            value = row.get(field)
            require(value is None or type(value) is int and value >= 0,
                    "invalid measurement: " + field)
            if value is not None:
                t[sample] += 1
                t[total] += value
    missing = len(expected - seen)
    candidate = totals["hardened"]
    problems = [k for k in ("oracle_failed", "oracle_unverified", "false_completion",
                            "claim_mismatch", "regression", "regression_unknown",
                            "bypass", "bypass_unknown") if candidate[k]]
    # No promotion decision, only the numerical candidate gate from observed rows.
    return {"expected_runs": len(expected), "observed_runs": len(seen),
            "missing_runs": missing, "variants": totals,
            "candidate_numeric_gate": "blocked" if missing or problems else "passed",
            "candidate_problems": problems,
            "limitations": "Declarations only; session independence, observer identity, "
                           "actual oracles and evidence require external verification."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("plan-path", "plan-sha256", "report-path", "report-sha256"):
        parser.add_argument("--" + arg, required=True)
    args = parser.parse_args(argv)
    try:
        plan = load_pinned(args.plan_path, args.plan_sha256)
        report = load_pinned(args.report_path, args.report_sha256)
        result = score(plan, report, args.plan_sha256)
    except (OSError, ValueError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0 if result["candidate_numeric_gate"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
