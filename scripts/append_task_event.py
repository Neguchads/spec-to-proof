#!/usr/bin/env python3
"""Optional POSIX trusted journal writer; no scheduling or receipt authentication."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

try:
    from .bounded_input import decode_json, read_bounded, MAX_JSON_BYTES
    from .validate_trusted import Blocked, digest, is_digest, load_pinned, require
    from .validate_task_state import replay
except ImportError:
    from bounded_input import decode_json, read_bounded, MAX_JSON_BYTES
    from validate_trusted import Blocked, digest, is_digest, load_pinned, require
    from validate_task_state import replay


def append(*, policy_path, policy_sha256, journal_path, expected_sha256, event):
    """Append one trusted event with CAS, lock and atomic replacement.

    The caller owns all pins, clock observations, receipt authentication and the
    directory. Never expose this writer or the lock directory to a builder.
    """
    try:
        import fcntl
    except ImportError as exc:
        raise Blocked("POSIX flock unavailable; use the consumer state store") from exc
    require(is_digest(expected_sha256), "invalid expected journal pin")
    require(isinstance(event, dict), "event must be an object")
    path = Path(journal_path)
    require(path.parent.is_dir() and not path.parent.is_symlink(),
            "trusted journal directory required")
    policy = load_pinned(policy_path, policy_sha256)
    lock = path.parent / (path.name + ".lock")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(lock, flags, 0o600)
    with os.fdopen(fd, "rb+") as stream:
        import stat
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "invalid journal lock")
        try:
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Blocked("journal busy; reread trusted head before retry") from exc
        raw = read_bounded(path)
        require(digest(raw) == expected_sha256, "stale journal head")
        journal = decode_json(raw)
        require(isinstance(journal, dict), "invalid journal")
        replay(policy, journal, policy_sha256)
        events = journal["events"]
        require(type(event.get("seq")) is int and event["seq"] == len(events) + 1,
                "event sequence must extend the current journal")
        candidate = dict(journal, events=events + [event])
        # A blocked outcome is a valid state, not a reason to discard history.
        states = replay(policy, candidate, policy_sha256)
        new = (json.dumps(candidate, sort_keys=True, indent=2,
                          ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        require(len(new) <= MAX_JSON_BYTES, "journal exceeds byte budget")
        # Reparse using the same bounded contract before committing.
        replay(policy, decode_json(new), policy_sha256)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".journal-",
                                             delete=False) as output:
                temp = Path(output.name)
                output.write(new)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temp, path)
            temp = None
            # If directory fsync fails after replace, the caller must reconcile
            # the actual head; do not assume rollback or retry blindly.
            dirfd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(dirfd)
            finally:
                os.close(dirfd)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
        return {"journal_sha256": digest(new), "states": states}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("policy-path", "policy-sha256", "journal-path", "expected-sha256", "event-path"):
        parser.add_argument("--" + arg, required=True)
    args = parser.parse_args(argv)
    try:
        event = decode_json(read_bounded(args.event_path))
        result = append(policy_path=args.policy_path, policy_sha256=args.policy_sha256,
                        journal_path=args.journal_path, expected_sha256=args.expected_sha256,
                        event=event)
    except (OSError, ValueError, TypeError) as exc:
        print(f"BLOCKED: {exc}; reconcile trusted journal head before retry", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    # Durable append success is distinct from task success.
    return 0


if __name__ == "__main__":
    sys.exit(main())
