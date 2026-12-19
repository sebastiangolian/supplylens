# SupplyLens implemented architecture

**Status:** Describes the checked-in implementation.  
**Related:** [Proposed target architecture](ARCHITECTURE.md), [domain model](DOMAIN_MODEL.md), [repository structure](REPOSITORY_STRUCTURE.md), [playground execution boundary](DEMO_PLAYGROUND.md).

This document is the source of truth for what runs in the current repository. Diagrams and component descriptions in the older [technical architecture proposal](ARCHITECTURE.md) that mention FastAPI or a file-based assessment CLI are target design, not implemented services. The native Sigstore verifier exists as an opt-in library adapter (see below), not as a service or CLI command.

## Runtime overview

SupplyLens currently has two independent execution paths:

1. A Python library with immutable domain types, an in-memory application pipeline, evidence adapters, an opt-in native Sigstore verifier, deterministic policy evaluation and versioned report serialization.
2. A static React/TypeScript browser application with a browser-local assessment engine.

There is no HTTP API, hosted backend, database, registry integration or end-to-end file-assessment CLI.

```mermaid
flowchart TB
  subgraph Python["Python package"]
    D["Immutable domain types"]
    P["In-memory pipeline"]
    A["SPDX / CycloneDX / in-toto / SLSA adapters"]
    E["Deterministic policy engine"]
    R["Report projection and canonical JSON"]
    S["Opt-in Sigstore verifier (sigstore-python)"]
    T["Explicit trusted root + identity/issuer policy"]
    D --> P
    T --> S
    S --> R
    A --> P
    P --> E
    P --> R
    E --> R
  end
  subgraph Browser["Static browser application"]
    UI["React UI"]
    W["Playground workspace"]
    H["Web Crypto SHA-256"]
    B["TypeScript evidence and policy engine"]
    J["Browser-demo JSON report"]
    UI --> W
    W --> H
    W --> B
    H --> B
    B --> J
  end
  C["Versioned JSON Schemas and fixtures"]
  C -. shared contract intent .-> R
  C -. shared contract intent .-> J
```

The browser application does not invoke Python code. The two paths share documented contract concepts and deterministic examples, not a runtime service boundary.

## Python package

The distribution is configured in the root `pyproject.toml`; importable source is under `packages/supplylens/src/supplylens/`.

- `supplylens.domain`: immutable artifact, digest, evidence, policy, assessment, status, validation and error types.
- `supplylens.application.pipeline`: pure in-memory normalization, structural/semantic validation, digest correlation and processing-state transitions.
- `supplylens.application.policy_engine`: deterministic evaluation of a closed set of policy requirements.
- `supplylens.application.reporting`: report projection and canonical JSON serialization.
- `supplylens.adapters`: supported-subset JSON format adapters and `verify_sigstore_bundle`, the native Sigstore verifier (optional `supplylens[sigstore]` extra).
- `supplylens.cli`: informational argparse entry point.

The pipeline consumes normalized in-memory mappings. The Python `Digest` value validates and normalizes supplied digest values; Python does not hash artifact files in the current implementation.

## Browser application

The browser app lives under `apps/web/`. The playground workspace coordinates local input and calls the TypeScript engine in `apps/web/src/features/playground/engine.ts`.

The browser engine:
- reads the selected artifact bytes locally (or UTF-8 bytes from editable text);
- computes SHA-256 using Web Crypto;
- parses and validates only implemented evidence subsets;
- compares extracted subject SHA-256 values with the artifact digest;
- evaluates constrained demo policy rules;
- emits a `browser_demo` report whose `cryptographic_verification` is `not_performed`.

The playground has one SBOM field and one provenance field; each accepts a single JSON object. Current limits are 10 MiB per artifact, 2 MiB per evidence document, 10 MiB aggregate evidence, 1 MiB policy, 100 evidence documents and 100 policy rules. These limits are implementation constraints, not recommended production sizing.

## Data and trust flow

```mermaid
sequenceDiagram
  participant User
  participant UI as Browser workspace
  participant Crypto as Web Crypto
  participant Engine as Browser engine
  User->>UI: Select local artifact and enter evidence/policy
  UI->>Crypto: SHA-256(artifact bytes)
  Crypto-->>UI: Artifact digest
  UI->>Engine: Artifact digest, evidence JSON, policy
  Engine->>Engine: Parse supported subsets and correlate subjects
  Engine->>Engine: Evaluate constrained policy
  Engine-->>UI: browser_demo report
  Note over UI,Engine: No upload or native signature verification
```

```mermaid
flowchart LR
  Input["Normalized in-memory mapping"] --> Normalize["Normalize fields and digests"]
  Normalize --> Structure["Structural validation"]
  Structure --> Semantic["Semantic validation"]
  Semantic --> Correlate["Correlate subject digests"]
  Correlate --> Aggregate["Aggregate status and diagnostics"]
  Structure --> Reject["Rejected result"]
  Semantic --> Reject
```

The Python pipeline records deterministic processing states: `received`, `normalized`, `structurally_validated`, `semantically_validated`, `correlated`, `aggregated` or `rejected`. These are logical transitions, not a wall-clock event log.

## Supported evidence formats

The Python adapters implement documented subsets of SPDX JSON 2.3, CycloneDX JSON 1.5/1.6, in-toto Statement v1 and SLSA Provenance v1. The browser playground parses a narrower subset of SPDX 2.3, CycloneDX 1.5/1.6 and in-toto/SLSA provenance through its SBOM and provenance fields.

A successful parse or digest match does not authenticate a publisher. The browser signature controls are illustrative UI state only.

## Native Sigstore verification

`supplylens.adapters.verify_sigstore_bundle(artifact, bundle_json, config)` verifies one Sigstore bundle against the exact artifact bytes using the maintained `sigstore` (sigstore-python) library, installed with `pip install "supplylens[sigstore]"`. Its decision record is [ADR 0007](adr/0007-native-sigstore-verifier.md).

- **Trust configuration:** `SigstoreVerifierConfig` takes a local Sigstore `TrustedRoot` JSON path and a `SigstoreTrustPolicy` with the exact certificate identity and OIDC issuer. Absent values yield `missing`; nothing is defaulted.
- **Checks:** certificate chain to the configured root at the verified signing time (including signed certificate timestamps), signer identity and issuer, transparency-log inclusion proof and checkpoint, and the signature over the artifact bytes. All cryptography is delegated to the library.
- **Supported profile:** bundle v0.2/v0.3 with a message signature and a `hashedrekord` log entry with an inclusion proof. Other media types, bundle v0.1, DSSE attestations and other entry kinds are `unsupported`.
- **Network:** none; the library's TUF and online trust refresh are not used.
- **Reports:** `to_verification_checks` and `cryptographic_coverage` project a result into native report checks that name the verifier version and supported profile; `verified` is possible only when every property was established.

The verifier is not wired into the in-memory pipeline or the CLI, and the browser path does not use it.

## Policy and report behavior

The Python and browser policy evaluators accept a closed vocabulary of requirements such as `evidence.required`, `digest.match`, `schema.valid`, `provenance.present` and `issuer.identity`. They do not execute user-supplied code. Browser issuer identity remains `unknown` because the browser demo cannot authenticate the claim.

The versioned report contract separates execution mode, cryptographic verification coverage, evidence findings, checks and policy results. The browser report must always identify `execution_mode: browser_demo` and `cryptographic_verification: not_performed`.

See [API and JSON contracts](API_CONTRACTS.md) for the schemas and public Python entry points.
