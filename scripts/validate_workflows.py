#!/usr/bin/env python3
"""Validate GitHub Actions workflow YAML and immutable action references."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
ACTION_USE = re.compile(r"^\s*uses:\s*([^\s#]+)(?:\s+#\s*(.*))?$", re.MULTILINE)
PINNED_ACTION = re.compile(
    r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$"
)
VERSION_COMMENT = re.compile(r"^v\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?$")


def main() -> int:
    files = sorted((*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml")))
    if not files:
        print("No GitHub Actions workflow files found.", file=sys.stderr)
        return 1

    try:
        subprocess.run(
            [
                "ruby",
                "-e",
                'require "yaml"; ARGV.each { |path| YAML.parse_file(path) }',
                *(str(path) for path in files),
            ],
            check=True,
            cwd=ROOT,
        )
    except FileNotFoundError:
        print("Ruby is required to parse workflow YAML.", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError:
        print("GitHub Actions workflow YAML parsing failed.", file=sys.stderr)
        return 1

    errors: list[str] = []
    pages_workflows: list[Path] = []
    for path in files:
        content = path.read_text(encoding="utf-8")
        if "actions/configure-pages@" in content:
            pages_workflows.append(path)
        for reference, version in ACTION_USE.findall(content):
            if reference.startswith("./"):
                continue
            if not PINNED_ACTION.fullmatch(reference):
                errors.append(
                    f"{path.relative_to(ROOT)}: action is not pinned to a "
                    f"full commit SHA: {reference}"
                )
            elif not VERSION_COMMENT.fullmatch(version.strip()):
                errors.append(
                    f"{path.relative_to(ROOT)}: pinned action needs an exact "
                    f"version comment: {reference}"
                )

    if len(pages_workflows) != 1 or pages_workflows[0].name != "pages.yml":
        errors.append(
            "Expected exactly one authoritative Pages workflow at "
            ".github/workflows/pages.yml."
        )
    else:
        pages = pages_workflows[0].read_text(encoding="utf-8")
        required = {
            "pull_request validation": "  pull_request:",
            "default-branch-only deployment": (
                "if: github.event_name == 'push' "
                "&& github.ref == 'refs/heads/main'"
            ),
            "least-privilege Pages permission": "      pages: write",
            "OIDC deployment permission": "      id-token: write",
            "protected deployment environment": "      name: github-pages",
            "artifact path limited to web dist": "          path: apps/web/dist",
            "official Pages artifact action": "actions/upload-pages-artifact@",
            "official Pages deployment action": "actions/deploy-pages@",
        }
        for description, snippet in required.items():
            if snippet not in pages:
                errors.append(f"pages.yml: missing {description}.")
        if pages.count("actions/upload-pages-artifact@") != 1:
            errors.append("pages.yml: expected exactly one Pages artifact upload.")
        if pages.count("actions/deploy-pages@") != 1:
            errors.append("pages.yml: expected exactly one Pages deployment.")
        if "pages: write" in pages.split("  deploy:", 1)[0]:
            errors.append("pages.yml: Pages write permission must be deploy-job only.")

    if errors:
        print("\n".join(f"::error::{error}" for error in errors))
        print(f"Workflow validation failed with {len(errors)} problem(s).")
        return 1

    print(
        f"Validated YAML syntax and immutable, version-labelled action pins "
        f"across {len(files)} workflow(s); exactly one guarded Pages workflow."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
