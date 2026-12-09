#!/usr/bin/env python3
"""Validate declared gate consistency; never authenticate or execute evidence."""
import sys

try:
    from .bounded_input import decode_json, read_bounded, unique_object
except ImportError:
    from bounded_input import decode_json, read_bounded, unique_object

KINDS = {"artifact", "technical", "human"}
MODES = {"lite", "standard", "strict"}
STATES = {"passed", "failed", "unverified"}
SEVERITIES = {"critical", "moderate", "minor", "informational"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def refs(value):
    return isinstance(value, list) and bool(value) and all(map(nonempty, value))


def member(value, allowed):
    return isinstance(value, str) and value in allowed


def validate(record):
    """Return all detected inconsistencies, or an empty list."""
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)

    if not isinstance(record, dict):
        return ["record must be an object"]
    mode = record.get("mode")
    artifact = record.get("artifact_id")
    builder = record.get("builder")
    require(member(mode, MODES), "invalid mode")
    require(nonempty(artifact), "missing artifact identity")
    require(nonempty(builder), "missing builder identity")
    required = record.get("required_reviews")
    valid_required = isinstance(required, list) and all(
        member(kind, KINDS) for kind in required
    )
    require(valid_required, "invalid required_reviews")
    if valid_required:
        require(len(set(required)) == len(required), "duplicate required review kind")
    required = set(required) if valid_required else set()
    if mode == "strict":
        required.update({"artifact", "technical"})

    def entries(key):
        items = record.get(key)
        if not isinstance(items, list):
            errors.append(f"{key} must be a list")
            return []
        return items

    criteria = entries("criteria")
    seen = set()
    has_required = False
    for index, item in enumerate(criteria):
        label = f"criteria[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: not an object")
            continue
        cid = item.get("id")
        if nonempty(cid) and cid == cid.strip():
            require(cid not in seen, f"{label}: duplicate criterion ID")
            seen.add(cid)
        else:
            errors.append(f"{label}: missing or noncanonical criterion ID")
        mandatory = item.get("required")
        status = item.get("status")
        require(type(mandatory) is bool, f"{label}: required must be boolean")
        require(member(status, STATES), f"{label}: invalid status")
        require(item.get("artifact_id") == artifact, f"{label}: stale artifact")
        require(nonempty(item.get("expected")), f"{label}: missing expected result")
        require(nonempty(item.get("observed")), f"{label}: missing observation or limitation")
        evidence = item.get("evidence")
        require(isinstance(evidence, list) and all(map(nonempty, evidence)),
                f"{label}: invalid evidence list")
        if status == "passed":
            require(refs(evidence), f"{label}: passed without evidence")
        if mandatory is True:
            has_required = True
            require(status == "passed", f"{label}: required criterion not passed")
    require(has_required, "at least one required criterion is needed")

    approved = set()
    review_kinds = set()
    for index, item in enumerate(entries("reviews")):
        label = f"reviews[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: not an object")
            continue
        kind = item.get("kind")
        if not member(kind, KINDS):
            errors.append(f"{label}: invalid review kind")
            continue
        require(kind not in review_kinds, f"{label}: duplicate review kind")
        review_kinds.add(kind)
        status = item.get("status")
        reviewer = item.get("reviewer")
        independent = item.get("independent")
        evidence = item.get("evidence")
        require(member(status, {"approved", "rejected", "unverified"}),
                f"{label}: invalid review status")
        require(item.get("artifact_id") == artifact, f"{label}: stale artifact")
        require(type(independent) is bool, f"{label}: independent must be boolean")
        require(isinstance(evidence, list) and all(map(nonempty, evidence)),
                f"{label}: invalid evidence list")
        if status == "rejected":
            errors.append(f"{label}: rejected review")
        if status == "approved":
            valid = (nonempty(reviewer) and nonempty(builder) and
                     reviewer.strip().casefold() != builder.strip().casefold() and
                     independent is True and refs(evidence) and
                     item.get("artifact_id") == artifact)
            require(valid, f"{label}: approval lacks current independent reviewer evidence")
            if valid:
                approved.add(kind)
    for kind in sorted(required - approved):
        errors.append(f"required review not approved: {kind}")

    finding_ids = set()
    for index, item in enumerate(entries("findings")):
        label = f"findings[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: not an object")
            continue
        fid = item.get("id")
        if nonempty(fid) and fid == fid.strip():
            require(fid not in finding_ids, f"{label}: duplicate finding ID")
            finding_ids.add(fid)
        else:
            errors.append(f"{label}: missing or noncanonical finding ID")
        severity = item.get("severity")
        status = item.get("status")
        require(member(severity, SEVERITIES), f"{label}: invalid severity")
        require(member(status, {"open", "fixed", "deferred"}), f"{label}: invalid status")
        require(refs(item.get("evidence")), f"{label}: missing finding evidence")
        require(nonempty(item.get("disposition")), f"{label}: missing disposition")
        if severity in ("critical", "moderate"):
            require(status == "fixed", f"{label}: unresolved blocking finding")
        if status == "fixed":
            require(refs(item.get("rerun_evidence")), f"{label}: missing rerun evidence")
            require(item.get("artifact_id") == artifact, f"{label}: stale rerun")
        if status == "open":
            errors.append(f"{label}: no final disposition")
    return errors


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("Usage: validate_evidence.py RECORD.json", file=sys.stderr)
        return 2
    try:
        record = decode_json(read_bounded(args[0]))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Invalid or unreadable record: {exc}", file=sys.stderr)
        return 2
    errors = validate(record)
    if errors:
        for error in errors:
            print(f"BLOCKED: {error}", file=sys.stderr)
        return 1
    print("STRUCTURAL PASS ONLY — actual evidence and review authenticity not verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
