# ADR 0006: Publish a self-contained GitHub Pages playground

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

A portfolio-quality project needs an immediately accessible demonstration that visitors can use without installation, accounts, API keys or uploading artifacts to a service. GitHub Pages provides static hosting but cannot run the Python backend. The demo must therefore be useful without pretending to perform backend-only cryptographic verification.

## Decision

- Publish the playground as a static TypeScript/React application on GitHub Pages.
- Bundle deterministic sample artifacts/evidence and allow visitors to select local files or edit/paste evidence and policy inputs.
- Perform SHA-256, supported-subset JSON validation, evidence subject matching and constrained policy evaluation locally in the browser.
- Provide guided tampering, missing-evidence, unsupported-format and simulated-signature scenarios.
- Label all simulated signature/identity outcomes prominently; do not emit native `verified` status.
- Export the current assessment as JSON with `execution_mode: "browser_demo"`, `cryptographic_verification: "not_performed"` and explicit limitations.
- Do not require a backend, network API, account or API key. Keep visitor data in memory and do not upload it.
- Test the built site under the actual Pages base path, including no-network analysis and report export.

## Alternatives considered

1. **Static landing page with screenshots only:** simplest, but does not demonstrate interactive engineering or evidence reasoning.
2. **Hosted demo backend:** enables native verification but requires service operations, introduces upload/privacy concerns and creates a credential/availability boundary.
3. **Browser-only full Sigstore verifier:** rejected because it duplicates security-sensitive native verification and complicates trust-root lifecycle.
4. **Require visitors to install the Python CLI:** useful for full verification but creates friction and fails the immediate portfolio-demo goal.

## Consequences

- The demo is educational and interactive but is not a substitute for native verification.
- Browser capability limitations must be visible in the UI and machine-readable export.
- The frontend requires browser-specific tests for Web Crypto availability, file-size limits, malformed inputs, deterministic policy behavior and report export.
- Native CLI/backend remains the path for actual Sigstore cryptographic verification.
- Static deployment reduces operational cost and attack surface but requires careful dependency and Pages workflow hygiene.
