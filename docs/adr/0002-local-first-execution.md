# ADR 0002: Adopt a local-first execution model

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

Artifacts, SBOMs, provenance and signer identities can reveal private source code, package inventories, build infrastructure and organizational details. A hosted analysis service would require users to upload sensitive materials and would introduce availability, retention and trust concerns. The product must remain useful offline and must not require credentials for core analysis.

## Decision

SupplyLens is local-first:

- The Python library and CLI process user-selected local files and write reports only to destinations chosen by the user.
- The optional API binds to loopback by default and delegates to the same application core.
- No persistent database or remote account is required for MVP assessments.
- No outbound network requests occur in default analysis. Any future online Sigstore/trust metadata retrieval must be explicit, bounded, allowlisted and recorded in the report.
- The GitHub Pages playground performs its supported analysis in the visitor's browser and does not upload artifact/evidence content.
- Temporary data is assessment-scoped and cleaned on completion, failure and cancellation.

## Alternatives considered

1. **Hosted SaaS analysis:** enables centralized collaboration and larger workloads, but requires uploading potentially confidential evidence and operating a trusted service.
2. **Cloud-first with local agent:** retains some local privacy but still introduces remote control plane, identity and availability dependencies.
3. **Local-first with mandatory online verification:** would make core use dependent on network and external service availability, conflicting with offline behavior.

## Consequences

- Local workflows work without API keys, accounts or a hosted backend.
- Users remain responsible for protecting local files and any reports they choose to share.
- Offline verification may be incomplete when a selected cryptographic profile requires trust or transparency data not available locally; SupplyLens must report that limitation rather than silently skip it.
- Hosted collaboration, centralized history and remote policy management are explicitly deferred.
- Local-first does not itself sandbox malicious parsers; input limits, dependency maintenance and defensive parsing remain mandatory.
