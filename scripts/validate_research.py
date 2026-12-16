#!/usr/bin/env python3
"""Validate the research deliverables and their weighted decision matrix."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research" / "OPPORTUNITY_RESEARCH.md"
COMPARISON = ROOT / "research" / "IDEA_COMPARISON.md"

WEIGHTS = {
    "innovation": 0.20,
    "cv impact": 0.20,
    "technical depth": 0.15,
    "usefulness": 0.15,
    "pages demo": 0.15,
    "feasibility": 0.10,
    "oss potential": 0.05,
}
EXPECTED = {
    "SupplyLens": (8, 9, 9, 9, 9, 8, 9),
    "AgentGuard": (9, 9, 9, 8, 9, 7, 9),
    "DevReplay": (9, 9, 10, 8, 9, 5, 8),
    "ABI Compass": (8, 9, 9, 8, 9, 8, 8),
    "EvalForge": (8, 9, 9, 8, 9, 7, 10),
    "CI Sentinel": (7, 8, 8, 9, 10, 9, 9),
    "MCP Observatory": (8, 8, 8, 8, 9, 8, 9),
    "CloudCost Lab": (7, 7, 8, 8, 10, 9, 8),
}
EXPECTED_TOTALS = {
    "SupplyLens": 8.70,
    "AgentGuard": 8.65,
    "DevReplay": 8.55,
    "ABI Compass": 8.50,
    "EvalForge": 8.50,
    "CI Sentinel": 8.40,
    "MCP Observatory": 8.20,
    "CloudCost Lab": 8.00,
}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def weighted_total(scores: tuple[int, ...]) -> float:
    return sum(score * weight for score, weight in zip(scores, WEIGHTS.values(), strict=True))


def validate_files() -> tuple[str, str]:
    require(RESEARCH.is_file(), f"Missing required file: {RESEARCH.relative_to(ROOT)}")
    require(COMPARISON.is_file(), f"Missing required file: {COMPARISON.relative_to(ROOT)}")
    research = RESEARCH.read_text(encoding="utf-8")
    comparison = COMPARISON.read_text(encoding="utf-8")
    require(len(research) > 5000, "Opportunity research looks incomplete (< 5,000 characters).")
    require(len(comparison) > 1500, "Idea comparison looks incomplete (< 1,500 characters).")
    return research, comparison


def validate_ideas(research: str) -> None:
    headings = re.findall(r"^### \d+\. (.+)$", research, flags=re.MULTILINE)
    require(len(headings) >= 8, f"Expected at least 8 concept sections, found {len(headings)}.")
    required_sections = (
        "Problem:",
        "Users:",
        "Solution:",
        "Differentiation:",
        "Stack:",
        "Engineering challenges:",
        "GitHub Pages demo:",
        "Complexity:",
        "Roadmap:",
        "Competitors / adjacent tools:",
        "Risks:",
    )
    for heading in headings:
        start = research.find(f"### {headings.index(heading) + 1}. {heading}")
        if start < 0:
            # Headings are validated independently; locate the exact heading robustly.
            match = re.search(rf"^### \d+\. {re.escape(heading)}$", research, flags=re.MULTILINE)
            start = match.start() if match else -1
        require(start >= 0, f"Cannot locate concept section: {heading}")
        next_heading = re.search(r"^### \d+\. ", research[start + 1 :], flags=re.MULTILINE)
        end = start + 1 + next_heading.start() if next_heading else len(research)
        section = research[start:end]
        missing = [item for item in required_sections if item not in section]
        require(not missing, f"Concept '{heading}' is missing: {', '.join(missing)}")


def validate_sources(research: str) -> None:
    urls = re.findall(r"https?://[^)\s]+", research)
    require(len(urls) >= 12, f"Expected at least 12 source links, found {len(urls)}.")
    source_ids = set(re.findall(r"\[(S\d+)\]", research))
    require(len(source_ids) >= 12, f"Expected at least 12 cited source IDs, found {len(source_ids)}.")
    for source_id in source_ids:
        require(re.search(rf"^\| {source_id} \|", research, flags=re.MULTILINE) is not None,
                f"Source {source_id} is cited but missing from the source register.")


def validate_scores(comparison: str) -> None:
    require(abs(sum(WEIGHTS.values()) - 1.0) < 1e-9, "Scoring weights must sum to 100%.")
    lines = comparison.splitlines()
    rows: dict[str, tuple[int, ...]] = {}
    totals: dict[str, float] = {}
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 9 or cells[0] in {"Rank", "---:"} or not cells[0].isdigit():
            continue
        name = re.sub(r"\*\*", "", cells[1])
        try:
            scores = tuple(int(value) for value in cells[2:9])
        except ValueError:
            continue
        rows[name] = scores
        try:
            totals[name] = float(cells[9 - 1].replace("**", ""))
        except (ValueError, IndexError):
            # The table has 9 cells including rank/name and seven criteria plus total;
            # parse the last cell explicitly below.
            pass
    # Re-parse rows using the expected 10-column structure.
    rows.clear()
    totals.clear()
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 10 or re.fullmatch(r"\\d+=?", cells[0]) is None:
            continue
        name = re.sub(r"\*\*", "", cells[1])
        try:
            scores = tuple(int(value) for value in cells[2:9])
            total = float(cells[9].replace("**", ""))
        except ValueError:
            continue
        rows[name] = scores
        totals[name] = total

    require(set(rows) == set(EXPECTED), f"Scored concepts mismatch: expected {sorted(EXPECTED)}, found {sorted(rows)}.")
    for name, expected_scores in EXPECTED.items():
        require(rows[name] == expected_scores, f"{name}: criterion scores differ from documented research.")
        calculated = weighted_total(rows[name])
        require(abs(calculated - EXPECTED_TOTALS[name]) < 1e-9,
                f"{name}: internal expected weighted total is incorrect ({calculated:.2f}).")
        require(abs(totals[name] - calculated) < 1e-9,
                f"{name}: displayed total {totals[name]:.2f} does not match calculated {calculated:.2f}.")

    require(totals["SupplyLens"] == max(totals.values()), "SupplyLens must be the unique top-ranked concept.")
    require(list(totals.values()).count(totals["SupplyLens"]) == 1, "There must be exactly one winner.")


def main() -> None:
    research, comparison = validate_files()
    validate_ideas(research)
    validate_sources(research)
    validate_scores(comparison)
    require("SupplyLens" in research and "SupplyLens" in comparison,
            "The selected flagship must be recorded in both documents.")
    print("Research validation passed: required files, 8 concepts, 12+ sources, and weighted scores are valid.")


if __name__ == "__main__":
    main()
