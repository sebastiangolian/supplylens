"""Summarize redacted Gitleaks reports without printing secret values."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def read_findings(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        raise ValueError(f"Expected Gitleaks report was not created: {path.name}")
    findings = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(findings, list):
        raise ValueError(f"Unexpected Gitleaks report format: {path.name}")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files-report", required=True, type=Path)
    parser.add_argument("--history-report", required=True, type=Path)
    parser.add_argument("--files-exit-code", required=True, type=int)
    parser.add_argument("--history-exit-code", required=True, type=int)
    args = parser.parse_args()

    try:
        files = read_findings(args.files_report)
        history = read_findings(args.history_report)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        print(f"::error::Secret scan report validation failed: {error}", file=sys.stderr)
        return 2

    print(f"Current files: {len(files)} finding(s).")
    print(f"Git history: {len(history)} finding(s).")

    if args.files_exit_code or args.history_exit_code or files or history:
        print(
            "::error::Secret scanning failed. Review the redacted "
            "secret-scan-reports artifact and rotate any exposed credentials.",
            file=sys.stderr,
        )
        return 1

    print("Secret scanning passed: no findings in current files or Git history.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
