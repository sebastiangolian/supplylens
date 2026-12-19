# ADR 0007: Native Sigstore verification through sigstore-python

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decision owners:** SupplyLens maintainers
- **Related:** [ADR 0001](0001-technology-stack.md), [ADR 0002](0002-local-first-execution.md), [ADR 0003](0003-frontend-backend-boundary.md), [ADR 0004](0004-evidence-standards-and-adapters.md)

## Context

SupplyLens parses evidence and compares digests, but parsing and digest matching cannot authenticate who produced an artifact. The architecture reserves cryptographic authenticity for a separately configured native verifier in the Python core (ADR 0003) that uses established libraries instead of custom cryptography (ADR 0001) and performs no implicit network access (ADR 0002). The browser playground must remain a non-authority.

## Decision

- Implement native verification in `supplylens.adapters.sigstore_verifier` on top of the maintained [sigstore-python](https://github.com/sigstore/sigstore-python) library (`sigstore` 4.x). The library performs all cryptographic work: bundle signature, certificate chain to the trusted root at the verified signing time, signed certificate timestamps, signed time (RFC 3161 timestamps or log integrated time), transparency-log inclusion proof and checkpoint, and log-entry consistency with the bundle.
- Ship the dependency as the optional `supplylens[sigstore]` extra so the base package stays dependency-free. Without the extra the verifier reports `unsupported` (`SIGSTORE_VERIFIER_UNAVAILABLE`).
- Require explicit configuration: a local trusted root file (Sigstore `TrustedRoot` JSON) and an exact signer identity (certificate SAN) plus OIDC issuer. No trusted root, identity or issuer is defaulted, and the verifier never uses the library's TUF bootstrap, production trust root or online refresh. The repository contains no production trust roots.
- Support one narrow profile: Sigstore bundle v0.2/v0.3 containing a message signature over the exact artifact bytes, with a `hashedrekord` transparency-log entry that carries an inclusion proof. Bundle v0.1, unknown media types, DSSE attestation bundles and other log-entry kinds are reported as `unsupported` before any trust decision.
- Report outcomes as `verified`, `failed`, `missing`, `unsupported` or `error`, with per-property checks (`trust-configuration`, `bundle-profile`, `certificate-chain`, `signer-identity`, `transparency-log`, `artifact-signature`). A result is `verified` only if every check succeeded; the result type rejects any other combination. A failure is attributed to a property only when unambiguous; other properties remain `unknown`.
- Bound inputs: bundles and trusted roots are limited to 1 MiB each and pre-classified before library parsing.
- Report provenance: native report checks name the verifier (`sigstore-python` and its installed version) and the supported profile; the report's `cryptographic_verification` is `performed`, `partial` or `not_performed` according to the properties that reached a determinate outcome.

## Alternatives considered

1. **Shell out to `cosign`:** rejected because it adds an external binary, process boundary and output parsing to the trust path.
2. **Implement verification with `cryptography` directly:** rejected because certificate-chain, SCT, checkpoint and Merkle-proof verification are security-critical and already maintained upstream.
3. **Use `Verifier.production()` / TUF:** rejected for the default path because it fetches trust metadata over the network and makes trust implicit.
4. **Support DSSE attestations immediately:** deferred because subject binding of in-toto statements needs a separate, explicit statement-to-artifact policy.

## Consequences

- The Python package can authenticate a supported Sigstore bundle for exact artifact bytes under an explicit trust policy, offline.
- Operators own the trusted root lifecycle: they obtain, review and rotate the `TrustedRoot` JSON outside SupplyLens. A stale root causes verification to fail, never to pass.
- Tests are offline and deterministic: they use a recorded public Sigstore *staging* bundle and the matching staging trusted root from the sigstore-conformance suite, plus mutated negative cases. Staging material is test-only and never production trust.
- The browser playground is unchanged and continues to report `cryptographic_verification: "not_performed"`.
- There is still no file-assessment CLI command; the verifier is a library entry point.
