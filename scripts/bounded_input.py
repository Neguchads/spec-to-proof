"""Bounded, strict JSON and regular-file input helpers (standard library only)."""
import json
import math
import os
import stat
from contextlib import contextmanager

MAX_JSON_BYTES = 4 * 1024 * 1024
MAX_JSON_DEPTH = 64


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("non-finite JSON number")


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite JSON number")
    return number


@contextmanager
def regular_input(path, limit):
    # Trusted stable staging remains required; O_NOFOLLOW is platform-dependent.
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise ValueError("input must be a regular single-link file")
    if before.st_size > limit:
        raise ValueError("input exceeds byte budget")
    flags = (os.O_RDONLY | getattr(os, "O_BINARY", 0) |
             getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as stream:
        after = os.fstat(stream.fileno())
        if (not stat.S_ISREG(after.st_mode) or after.st_nlink != 1 or
                (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)):
            raise ValueError("input changed or is not a regular single-link file")
        if after.st_size > limit:
            raise ValueError("input exceeds byte budget")
        yield stream


def read_bounded(path, limit=MAX_JSON_BYTES):
    with regular_input(path, limit) as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("input exceeds byte budget")
    return raw


def decode_json(raw):
    # Scan nesting before parsing; brackets inside JSON strings are not structural.
    depth = 0
    in_string = False
    escaped = False
    for byte in raw:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                in_string = False
        elif byte == 34:
            in_string = True
        elif byte in (91, 123):
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError("JSON nesting exceeds depth budget")
        elif byte in (93, 125):
            depth -= 1
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                           parse_constant=reject_constant, parse_float=finite_float)
        # Reject lone surrogates anywhere in parsed keys/values.
        pending = [value]
        while pending:
            item = pending.pop()
            if isinstance(item, str):
                item.encode("utf-8", errors="strict")
            elif isinstance(item, dict):
                pending.extend(item.keys())
                pending.extend(item.values())
            elif isinstance(item, list):
                pending.extend(item)
        return value
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds parser limit") from exc
