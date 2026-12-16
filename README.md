# SupplyLens — Open-Source Software Supply Chain Evidence Analyzer

This repository contains the research, product specification and technical architecture for **SupplyLens**, the selected flagship open-source portfolio project. SupplyLens analyzes software supply-chain evidence for one exact artifact, correlating artifact digests, SBOMs, build provenance, signatures and explicit policy requirements.

The research comparison selected SupplyLens as the unique winner with a weighted score of **8.70/10**. The current repository phase defines the product and implementation plan; it does not yet contain the application implementation.

## Documentation

- [Product specification](docs/PRODUCT_SPEC.md) — vision, users, journeys, MVP, non-goals and success measures.
- [Technical architecture](docs/ARCHITECTURE.md) — system boundaries, domain model, data contracts, API/CLI, adapters and processing flows.
- [Demo playground boundary](docs/DEMO_PLAYGROUND.md) — real browser-side behavior, simulated signature scenarios and no-credentials journey.
- [Security and reliability](docs/SECURITY_RELIABILITY.md) — threat model, input limits, trust roots, privacy and operational controls.
- [Implementation roadmap](docs/ROADMAP.md) — milestones M0–M8 and their exit criteria.
- [Non-functional requirements and CI gates](docs/QUALITY_GATES.md) — measurable targets and automated acceptance evidence.
- [Architecture Decision Records](docs/adr/) — technology, local-first execution, trust boundary, standards, policy engine and Pages demo decisions.
- [Opportunity research](research/OPPORTUNITY_RESEARCH.md) — market/problem research and candidate concepts.
- [Idea comparison](research/IDEA_COMPARISON.md) — weighted scorecard and selected winner.

## Product boundary

SupplyLens is an evidence analyzer, not a malware scanner or universal software-safety certification. The planned native Python toolchain performs supported parsing and configured cryptographic verification locally. The planned GitHub Pages playground performs real bounded SHA-256 hashing, evidence matching and representative policy evaluation in the browser; it does not claim native Sigstore verification.

## Validation

Pull requests run research and documentation validation, including required-file/section checks, Markdown lint, relative/external link checks and Mermaid syntax validation. Application-specific test commands in the roadmap and quality gates are implementation targets, not claims that application code already exists.
