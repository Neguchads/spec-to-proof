#!/usr/bin/env python3
"""Render or check the committed evidence dashboard; never infer release approval."""
import argparse
from html import escape
from pathlib import Path
import sys

try:
    from .bounded_input import decode_json, read_bounded
except ImportError:
    from bounded_input import decode_json, read_bounded

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "docs" / "dashboard"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def validate(d):
    need(d["version"] == 1, "unsupported dashboard version")
    c = d["components"]
    need([x["id"] for x in c] == list(range(1, 18)), "expected 17 distinct systems")
    need(len({x["name"] for x in c}) == 17, "duplicate system")
    need(all(x["reference"] in ("implemented", "blocked") and
             x["qualification"] == "open" for x in c), "invalid candidate state")
    need(c[-1]["reference"] == "blocked", "release must stay blocked in this snapshot")
    t = d["tests"]
    need(all(type(t[k]) is int and t[k] >= 0 for k in ("passed", "failed", "skipped")),
         "invalid test counts")
    need(1 <= len(d["history"]) <= 256 and d["history"][-1]["passed"] == t["passed"]
         and d["history"][-1]["run"] == t["run"], "history/snapshot mismatch")
    need(all(type(x["passed"]) is int and 0 <= x["passed"] <= 1000000
             for x in d["history"]), "invalid historical count")
    need(len(d["workflows"]) == 3 and len({x["run"] for x in d["workflows"]}) == 3
         and t["run"] in {x["run"] for x in d["workflows"]}, "invalid workflow set")
    need(len(d["release_gates"]) == 5 and all(x["status"] == "unverified"
         for x in d["release_gates"]), "external qualification cannot be inferred")
    for x in c:
        need((ROOT / x["document"]).is_file(), "missing component documentation")


def txt(x, y, s, size=14, color="#dbe5f0", weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{escape(str(s), quote=False)}</text>')


def rect(x, y, w, h, color, rx=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}"/>'


def svg(w, h, label, body):
    label = escape(label, quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><title>{label}</title>'
            f'<g font-family="system-ui,Segoe UI,sans-serif">{body}</g></svg>\n')


def render(d):
    validate(d)
    output = {}
    for c in d["components"]:
        ok = c["reference"] == "implemented"
        body = (rect(0, 0, 420, 130, "#101b2b", 12)
                + rect(0, 0, 5, 130, "#39c6aa" if ok else "#e3aa55", 2)
                + txt(18, 24, f'{c["id"]:02d} / ' + ("REFERENCE IMPLEMENTED" if ok else "RELEASE BLOCKED"),
                      11, "#62d9c0" if ok else "#e3aa55", 700)
                + txt(18, 49, c["name"], 17, "#f2f6fc", 700)
                + txt(18, 72, "Evidence: " + c["evidence"], 13, "#a9bad0")
                + txt(18, 96, "Qualification: OPEN", 12, "#e3aa55", 700)
                + txt(18, 115, c["remaining"], 12, "#a9bad0"))
        output[f'system-{c["id"]:02d}.svg'] = svg(420, 130, c["name"] + " — " + c["reference"], body)
    count = sum(c["reference"] == "implemented" for c in d["components"])
    t = d["tests"]
    body = rect(0, 0, 840, 162, "#101b2b", 12) + txt(22, 28, "SPEC-TO-PROOF  /  V2 CANDIDATE", 13, "#62d9c0", 700)
    for i, (v, label) in enumerate(((f"{count}/17", "Reference components"),
                                   (f'{t["passed"]}/{t["passed"]+t["failed"]+t["skipped"]}', "Observed test passes"),
                                   (f'{len(d["workflows"])}/3', "Successful CI workflows"),
                                   ("BLOCKED", "Stable release"))):
        x = 22 + i * 205
        body += txt(x, 74, v, 23 if i == 3 else 30, "#e3aa55" if i == 3 else "#f2f6fc", 700)
        body += txt(x, 96, label, 12, "#a9bad0")
    body += (rect(22, 116, 796, 7, "#26364b", 3)
             + rect(22, 116, 796 * count // 17, 7, "#39c6aa", 3)
             + txt(22, 145, "Reference implementation only; production qualification remains open.", 12, "#a9bad0"))
    output["overview.svg"] = svg(840, 162, "Candidate status overview", body)
    body = (rect(0, 0, 840, 315, "#101b2b", 12)
            + txt(22, 29, "OBSERVED REGRESSION SUITE GROWTH", 13, "#62d9c0", 700)
            + txt(22, 49, "Passed test methods per milestone, not code coverage", 12, "#a9bad0"))
    # Preserve full history in JSON; show the latest ten entries without clipping.
    history = d["history"][-10:]
    step = max(40, ((max(m["passed"] for m in history) + 119) // 120) * 40)
    ceiling = 3 * step
    for n in (0, step, 2 * step, ceiling):
        y = 245 - n * 165 // ceiling
        body += f'<line x1="42" y1="{y}" x2="818" y2="{y}" stroke="#2a3b50" stroke-width="1"/>'
        body += txt(9, y+4, n, 10, "#a9bad0")
    for i, m in enumerate(history):
        x, h = 55 + i * 77, m["passed"] * 165 // ceiling
        body += (rect(x, 245-h, 44, h, "#39c6aa" if i == len(history)-1 else "#426987", 4)
                 + txt(x, 238-h, m["passed"], 12, "#f2f6fc", 700)
                 + txt(x, 263, m["label"], 10, "#a9bad0"))
    body += txt(22, 295, f'Snapshot {d["observed_on"]}  |  {d["tested_revision"][:7]}  |  Source: GitHub Actions',
                12, "#a9bad0")
    output["test-growth.svg"] = svg(840, 315, "Passed regression tests by milestone", body)
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        outputs = render(decode_json(read_bounded(DIRECTORY / "status.json")))
        for name, content in outputs.items():
            target = DIRECTORY / name
            if args.check:
                need(target.read_bytes() == content.encode("utf-8"), f"stale dashboard asset: {name}")
            else:
                target.write_bytes(content.encode("utf-8"))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(f"Dashboard: {len(outputs)} deterministic assets; snapshot is not release approval.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
