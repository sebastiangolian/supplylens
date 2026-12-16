# ADR 0001: Select the technology stack

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

SupplyLens needs a maintainable open-source implementation that can parse software supply-chain evidence, perform native cryptographic verification, expose a command-line workflow, and provide an interactive static demonstration. The stack must favor established ecosystems and libraries over bespoke security-sensitive implementations. The product specification selects a Python core and TypeScript/React browser experience.

## Decision

- Use **Python 3.12+** for the domain/application core, evidence adapters, policy engine, native cryptographic verification, and CLI.
- Expose the core through a Python library and a CLI; an optional local API may be added as a thin adapter over the same application services.
- Use **TypeScript and React** for the interactive web experience and GitHub Pages playground.
- Use established, maintained libraries for SPDX/CycloneDX parsing, in-toto/SLSA structures, and Sigstore verification. Do not implement cryptographic primitives, certificate-chain validation, or standard parsers from scratch.
- Define versioned, language-neutral JSON report contracts so the browser and Python implementations can exchange results without sharing runtime code.
- Keep the MVP deployable without a database, message broker, hosted backend or cloud account.

## Alternatives considered

1. **All-Python UI (e.g. server-rendered app):** simpler language footprint, but requires a running server and does not provide the intended self-contained static playground.
2. **All-TypeScript implementation:** suitable for browser processing, but native Sigstore verification and the Python-first CLI/library would require duplicated or less mature security integrations.
3. **Go or Rust core:** attractive for static binaries and performance, but increases implementation and contributor onboarding cost relative to the selected Python ecosystem.
4. **Microservices with separate API and workers:** offers independent scaling, but adds deployment, operational and security complexity without an MVP workload requiring it.

## Consequences

- Python and TypeScript implementations must share explicit schemas and conformance fixtures.
- Security-sensitive native verification remains centralized in the Python core.
- The browser demo implements only a deliberately limited subset of parsing and policy behavior; parity must not be implied.
- Dependency versions, supported standard versions and verifier profiles require explicit maintenance.
- The stack supports local use and static hosting with a relatively small operational footprint.
