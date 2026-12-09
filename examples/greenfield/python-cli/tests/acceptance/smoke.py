"""Example owner-controlled smoke oracle; run from any directory."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    try:
        result = subprocess.run(
            [sys.executable, str(ROOT / "app.py")],
            cwd=ROOT, capture_output=True, text=True, timeout=5, check=False
        )
    except subprocess.TimeoutExpired:
        print("FAIL: CLI timed out", file=sys.stderr)
        return 1
    if (result.returncode != 0 or result.stdout.strip() != "spec-to-proof: ready"
            or result.stderr):
        print("FAIL: unexpected CLI result", file=sys.stderr)
        return 1
    print("PASS: CLI starts and produces the approved greeting")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
