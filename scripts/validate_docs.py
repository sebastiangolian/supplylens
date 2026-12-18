#!/usr/bin/env python3
"""Validate SupplyLens product, architecture and decision documentation."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

REQUIRED_FILES = [
    "README.md",
    "research/OPPORTUNITY_RESEARCH.md",
    "research/IDEA_COMPARISON.md",
    "docs/PRODUCT_SPEC.md",
    "docs/ARCHITECTURE.md",
    "docs/DEMO_PLAYGROUND.md",
    "docs/SECURITY_RELIABILITY.md",
    "docs/ROADMAP.md",
    "docs/QUALITY_GATES.md",
    *[f"docs/adr/000{i}-{name}.md" for i, name in enumerate(
        [
            "technology-stack",
            "local-first-execution",
            "frontend-backend-boundary",
            "evidence-standards-and-adapters",
            "declarative-policy-engine",
            "github-pages-playground",
        ],
        start=1,
    )],
]

REQUIRED_HEADINGS = {
    "docs/PRODUCT_SPEC.md": [
        "## 1. Product identity",
        "## 2. Vision and product principles",
        "## 3. Problem and user needs",
        "## 4. Target audiences",
        "## 5. Jobs to be done and use cases",
        "## 6. Product scope and MVP",
        "## 7. Result semantics and user experience",
        "## 8. Product success measures",
        "## 9. Future opportunities (not MVP commitments)",
        "## 10. Product risks and mitigations",
        "## 11. Product boundaries: real, local, simulated and external",
    ],
    "docs/ARCHITECTURE.md": [
        "## 2. System context",
        "## 3. Runtime components and responsibilities",
        "## 4. Logical architecture and dependency direction",
        "## 5. Core domain model",
        "## 6. Data contracts and persistence",
        "## 7. API contracts",
        "## 8. CLI contract",
        "## 9. Standards and integration adapters",
        "## 10. Processing and data flows",
        "## 11. Error taxonomy",
        "## 12. Security architecture",
        "## 13. Deployment and operating modes",
        "## 14. Scalability and performance",
        "## 16. Testability and architecture-level acceptance",
    ],
    "docs/DEMO_PLAYGROUND.md": [
        "## 1. Purpose and non-negotiable trust boundary",
        "## 2. Execution capability matrix",
        "## 3. Browser playground: actual computation",
        "## 4. Simulated signature scenarios (design target; current controls are UI-only)",
        "## 5. Interactive playground UX",
        "## 6. Future native verifier: cryptographic verification boundary (not implemented)",
        "## 11. Acceptance criteria",
    ],
    "docs/SECURITY_RELIABILITY.md": [
        "## 2. Assets and adversaries",
        "## 3. Untrusted file validation and parsing",
        "## 4. Resource limits",
        "## 5. Malformed, unsupported and partially valid evidence",
        "## 6. Trusted identities and trust roots",
        "## 7. Privacy and data handling",
        "## 8. Offline behavior and network policy",
        "## 9. Reliability and failure recovery",
        "## 12. Deployment and operational security",
        "## 14. System limitations and explicit non-guarantees",
    ],
    "docs/ROADMAP.md": [
        "## 1. Direction and delivery principles",
        "## 2. Milestone overview",
        "## 3. Milestone details",
        "### M0 — Foundations and evidence model",
        "### M1 — Artifact integrity",
        "### M2 — SBOM parsers: SPDX and CycloneDX",
        "### M3 — Provenance: in-toto and SLSA",
        "### M4 — Native cryptographic verification: Sigstore",
        "### M5 — Declarative policy engine",
        "### M6 — CLI and optional local API",
        "### M7 — GitHub Pages interactive playground",
        "### M8 — Hardening, release and publication",
        "## 4A. Normative non-functional and CI acceptance baseline",
        "## 8. Traceability to the product specification",
    ],
    "docs/QUALITY_GATES.md": [
        "## 2. Measurable non-functional requirements",
        "## 3. Test architecture and required suites",
        "## 4. Digest and artifact-integrity acceptance criteria",
        "## 5. Deterministic report and policy acceptance criteria",
        "## 6. Contract acceptance criteria",
        "## 7. Parser and evidence-adapter security acceptance criteria",
        "## 8. Cryptographic verification and trust acceptance criteria",
        "## 9. CI pipeline contract",
        "## 10. Roadmap milestone acceptance mapping",
        "## 12. Release acceptance checklist",
    ],
}

ADR_SECTIONS = ["## Context", "## Decision", "## Alternatives considered", "## Consequences"]
MERMAID_RE = re.compile(r"^```mermaid\s*\n([\s\S]*?)^\`\`\`\s*$", re.MULTILINE)
LINK_RE = re.compile(r"!??\[[^\]]*\]\(([^)]+)\)")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def read(path: str) -> str:
    file_path = ROOT / path
    require(file_path.is_file(), f"Missing required file: {path}")
    return file_path.read_text(encoding="utf-8")


def validate_required_sections(documents: dict[str, str]) -> None:
    for path, headings in REQUIRED_HEADINGS.items():
        content = documents[path]
        for heading in headings:
            require(heading in content.splitlines(), f"{path}: missing required heading: {heading}")

    for path in REQUIRED_FILES:
        if path.startswith("docs/adr/"):
            content = documents[path]
            for heading in ADR_SECTIONS:
                require(heading in content.splitlines(), f"{path}: missing ADR section: {heading}")
            require(content.startswith("# ADR "), f"{path}: ADR must start with an ADR title.")


def validate_selected_concept(documents: dict[str, str]) -> None:
    for path in (
        "docs/PRODUCT_SPEC.md",
        "docs/ARCHITECTURE.md",
        "docs/DEMO_PLAYGROUND.md",
        "docs/SECURITY_RELIABILITY.md",
        "docs/ROADMAP.md",
        "docs/QUALITY_GATES.md",
    ):
        content = documents[path]
        require("SupplyLens" in content, f"{path}: selected product name is missing.")
        require(content.startswith("# SupplyLens"), f"{path}: document title must identify SupplyLens.")
    for path in ("docs/PRODUCT_SPEC.md", "docs/ROADMAP.md", "docs/QUALITY_GATES.md"):
        require("Open-Source Software Supply Chain Evidence Analyzer" in documents[path],
                f"{path}: canonical product identity is missing.")

    product = documents["docs/PRODUCT_SPEC.md"]
    research = documents["research/OPPORTUNITY_RESEARCH.md"]
    comparison = documents["research/IDEA_COMPARISON.md"]
    require("8.70/10" in product and "8.70" in research and "8.70" in comparison,
            "The research-selected SupplyLens score (8.70/10) must remain traceable.")
    for standard in ("SPDX", "CycloneDX", "SLSA", "in-toto", "Sigstore"):
        require(standard in documents["docs/ARCHITECTURE.md"], f"Architecture omits {standard}.")
    require("Web Crypto" in documents["docs/DEMO_PLAYGROUND.md"],
            "Demo boundary must specify real browser-side Web Crypto hashing.")
    require("simulat" in documents["docs/DEMO_PLAYGROUND.md"].lower(),
            "Demo boundary must explicitly describe simulated capabilities.")


def validate_milestones(documents: dict[str, str]) -> None:
    roadmap = documents["docs/ROADMAP.md"]
    for index in range(9):
        require(re.search(rf"^### M{index}\b", roadmap, re.MULTILINE) is not None,
                f"Roadmap is missing milestone M{index}.")
    quality = documents["docs/QUALITY_GATES.md"]
    for index in range(9):
        require(re.search(rf"\| M{index} ", quality) is not None,
                f"Quality gates do not map milestone M{index} to acceptance evidence.")


def validate_limits(documents: dict[str, str]) -> None:
    security = documents["docs/SECURITY_RELIABILITY.md"]
    quality = documents["docs/QUALITY_GATES.md"]

    # Assert only the limits enforced by the current browser engine. Native file,
    # API, scale and temporary-storage figures in QUALITY_GATES.md are future
    # acceptance targets and must not be copied into the current security limits.
    for value in ("10 MiB", "2 MiB", "1 MiB", "100"):
        require(value in security, f"Security documentation omits current browser limit {value}.")

    require(
        "future acceptance targets" in quality.lower(),
        "Quality gates must label unimplemented numeric requirements as future targets.",
    )


def validate_links(documents: dict[str, str]) -> int:
    checked = 0
    for source_path, content in documents.items():
        for match in LINK_RE.finditer(content):
            target = match.group(1).strip().split()[0].strip("<>")
            if not target or target.startswith(("https://", "http://", "mailto:", "data:")):
                continue
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            path = unquote(parsed.path)
            if not path:
                continue
            destination = (ROOT / source_path).parent / path
            require(destination.exists(), f"{source_path}: broken relative link: {target}")
            checked += 1
    return checked


def validate_mermaid_presence(documents: dict[str, str]) -> int:
    counts: dict[str, int] = {}
    total = 0
    for path in ("docs/ARCHITECTURE.md", "docs/DEMO_PLAYGROUND.md"):
        blocks = MERMAID_RE.findall(documents[path])
        counts[path] = len(blocks)
        total += len(blocks)
        require(bool(blocks), f"{path}: at least one Mermaid diagram is required.")
        for index, block in enumerate(blocks, start=1):
            require(bool(block.strip()), f"{path}: Mermaid diagram {index} is empty.")
    require(counts["docs/ARCHITECTURE.md"] >= 4,
            "Architecture must contain at least four Mermaid diagrams.")
    require(counts["docs/DEMO_PLAYGROUND.md"] >= 1,
            "Demo specification must contain a Mermaid execution-flow diagram.")
    return total


def main() -> None:
    documents = {path: read(path) for path in REQUIRED_FILES}
    validate_required_sections(documents)
    validate_selected_concept(documents)
    validate_milestones(documents)
    validate_limits(documents)
    links = validate_links(documents)
    diagrams = validate_mermaid_presence(documents)
    print(
        "SupplyLens documentation validation passed: "
        f"{len(REQUIRED_FILES)} required files, 6 complete ADRs, "
        f"9 roadmap milestones, {links} relative links and {diagrams} Mermaid diagrams."
    )


if __name__ == "__main__":
    main()
