# ADR 0003: Separate browser experience from native verification

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

SupplyLens needs both a no-credential, static GitHub Pages playground and trustworthy native cryptographic verification. Browser APIs can compute digests and validate a limited subset of JSON evidence, but the selected Sigstore verification workflow relies on maintained native libraries and explicit trust configuration. Hiding a remote verifier behind a static UI would undermine the local-first promise and create a misleading trust boundary.

## Decision

- The React/TypeScript frontend is a presentation and interaction layer; it does not claim to implement native trust verification.
- The Pages playground performs real local SHA-256 using Web Crypto, supported-subset JSON validation, digest subject binding and deterministic evaluation of its constrained demo policy language.
- The Python core owns native evidence adapters, supported Sigstore cryptographic verification, trust-root handling and authoritative native reports.
- CLI and optional local API call the same Python application/domain services. The API is a transport adapter, not a second implementation of business logic.
- The browser demo has no hidden backend dependency and never uploads visitor artifact/evidence data.
- Browser and native reports carry an explicit `execution_mode` discriminator and capability/limitation metadata.

## Alternatives considered

1. **Perform all verification in the browser:** rejected because it would require duplicating security-sensitive verification and trust-root behavior in a different runtime.
2. **Delegate Pages verification to a hosted backend:** rejected because it requires a service, creates an upload/privacy boundary and contradicts a self-contained no-API-key demo.
3. **Implement policy and parsing only in the backend:** rejected for the playground because visitors should be able to explore real digest binding and policy outcomes locally.
4. **Claim full parity between frontend and backend:** rejected because supported formats, libraries and cryptographic capabilities differ.

## Consequences

- UI labels and reports must clearly distinguish computed, validated, matched, native-verified, simulated, unsupported and not-checked outcomes.
- The browser demo can teach signature-verification concepts only through fixed, visibly simulated scenarios.
- Conformance fixtures should test shared semantics, while acknowledging the demo's narrower parser support.
- A downstream consumer can reject `browser_demo` reports when native cryptographic verification is required.
- Frontend and backend teams can evolve independently only while preserving the versioned report contract.
