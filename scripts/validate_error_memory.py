#!/usr/bin/env python3
"""Validate optional canonical error-memory declarations; never approve a lesson."""
import argparse
import hashlib
import json
import sys
import unicodedata

try:
    from .bounded_input import decode_json, read_bounded
except ImportError:
    from bounded_input import decode_json, read_bounded

MAX_LESSONS = 512


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def fingerprint(mechanism, root_cause):
    return hashlib.sha256(json.dumps(
        [normalized(mechanism), normalized(root_cause)],
        ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")).hexdigest()


def validate_memory(record):
    if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] != 1:
        return ["unsupported memory version"]
    lessons = record.get("lessons")
    if not isinstance(lessons, list) or len(lessons) > MAX_LESSONS:
        return ["invalid lesson list"]
    errors, entries, keys = [], {}, {}
    for index, lesson in enumerate(lessons):
        prefix = f"lessons[{index}]"
        if not isinstance(lesson, dict):
            errors.append(prefix + ": not an object")
            continue
        lid = lesson.get("id")
        if not nonempty(lid) or lid != lid.strip() or lid in entries:
            errors.append(prefix + ": invalid/duplicate ID")
            continue
        entries[lid] = lesson
        status = lesson.get("status")
        if status not in ("proposed", "active", "superseded"):
            errors.append(prefix + ": invalid status")
        for key in ("mechanism", "root_cause", "prevention", "regression_check", "artifact_id"):
            if not nonempty(lesson.get(key)):
                errors.append(prefix + ": missing " + key)
        evidence = lesson.get("evidence")
        if not isinstance(evidence, list) or not evidence or not all(map(nonempty, evidence)):
            errors.append(prefix + ": missing evidence")
        if nonempty(lesson.get("mechanism")) and nonempty(lesson.get("root_cause")):
            key = fingerprint(lesson["mechanism"], lesson["root_cause"])
            if lesson.get("fingerprint") != key:
                errors.append(prefix + ": fingerprint mismatch")
            if status in ("proposed", "active"):
                if key in keys:
                    errors.append(prefix + ": duplicate unresolved lesson")
                keys[key] = lid
        review = lesson.get("review")
        if status in ("active", "superseded"):
            if not isinstance(review, dict) or review.get("status") != "approved" or not all(
                    nonempty(review.get(k)) for k in ("reviewer", "evidence")):
                errors.append(prefix + ": approved review declaration required")
        elif status == "proposed" and (not isinstance(review, dict) or review.get("status") != "pending"):
            errors.append(prefix + ": proposed lesson must remain pending")
        successor = lesson.get("superseded_by")
        if status == "superseded":
            if not nonempty(successor) or successor == lid:
                errors.append(prefix + ": missing/invalid successor")
        elif successor is not None:
            errors.append(prefix + ": only superseded lessons may name successor")
    for lid, lesson in entries.items():
        if lesson.get("status") != "superseded":
            continue
        current, visited = lid, set()
        while entries[current].get("status") == "superseded":
            if current in visited:
                errors.append(lid + ": supersession cycle")
                break
            visited.add(current)
            successor = entries[current].get("superseded_by")
            if not isinstance(successor, str) or successor not in entries:
                errors.append(lid + ": missing successor")
                break
            current = successor
        else:
            if entries[current].get("status") != "active":
                errors.append(lid + ": successor must resolve to active lesson")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record")
    args = parser.parse_args(argv)
    try:
        errors = validate_memory(decode_json(read_bounded(args.record)))
    except (OSError, ValueError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print("BLOCKED: " + error, file=sys.stderr)
        return 1
    print("MEMORY STRUCTURE PASS ONLY — review authenticity and evidence remain external.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
