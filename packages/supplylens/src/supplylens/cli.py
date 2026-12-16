"""Command-line entry point for SupplyLens."""

from __future__ import annotations

import argparse

from supplylens import __version__


def build_parser() -> argparse.ArgumentParser:
    """Create the top-level CLI parser without performing any I/O."""
    parser = argparse.ArgumentParser(
        prog="supplylens",
        description="Understand the evidence behind a software artifact.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=("info",),
        help="show basic product information",
    )
    return parser


def main() -> int:
    """Run the CLI and return a process exit code."""
    args = build_parser().parse_args()
    if args.command == "info":
        print("SupplyLens — local-first software supply-chain evidence analyzer")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
