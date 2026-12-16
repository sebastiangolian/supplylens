# SupplyLens domain foundation

This document describes the deliberately small domain layer introduced by the application bootstrap. It is a set of stable starting points, not a claim that evidence analysis is implemented.

## Domain package

The Python package under `packages/supplylens/src/supplylens/domain/` is immutable and I/O-free:

- `Digest` normalizes an algorithm identifier and hexadecimal digest value. It does not read files or calculate hashes.
- `ArtifactSubject` identifies one artifact and requires at least one digest with no duplicate algorithms.
- `EvidenceSubject` represents the subject claimed by a supplied evidence document.
- `EvidenceDocument` records evidence identity, family, source format/version and current parse status. It does not parse the source.
- `VerificationCheck` records one finding with an explicit status, stable reason code and explanation.
- `Assessment` groups one artifact, evidence descriptors and checks. It does not infer a verdict or decide that an artifact is safe.
- `Status` is the shared vocabulary: `verified`, `passed`, `failed`, `missing`, `unknown`, `unsupported`, `error` and `not_applicable`.

The model intentionally distinguishes an evidence descriptor from parsed/normalized claims, a check from a policy rule, and a policy outcome from a universal safety statement. Missing, unknown and unsupported states must never be treated as success.

## Public JSON contracts

The language-neutral JSON Schema files under `contracts/json-schema/` are the public integration boundary:

- `digest-v1.schema.json` describes normalized digest values.
- `assessment-report-v1.schema.json` defines a minimal versioned report envelope, artifact subject, evidence/check records, optional policy summary and limitations.
- `contracts/examples/assessment-report-empty-v1.json` is a parseable example showing an empty browser-demo report.

The report declares its execution mode and cryptographic-verification capability. The schema requires `cryptographic_verification: not_performed` when `execution_mode: browser_demo`. This prevents a static demo report from presenting itself as native cryptographic verification.

The example is illustrative contract data, not a result from a real assessment. Schema validation, report serialization and cross-runtime code generation are separate implementation tasks.

## Dependency boundaries

- Domain types use only the Python standard library and have no filesystem, network, CLI, framework or parser dependencies.
- The application package is the future home for use cases and ports; no assessment orchestration is implemented yet.
- The CLI remains a thin entry point and currently exposes only bootstrap information/version commands.
- The React app is composed from app shell, reusable presentation components, assessment workspace and playground workspace. The workspaces are explicit placeholders; they do not hash, parse, verify or evaluate visitor inputs yet.
- Both runtimes refer to the shared contract directory. Browser capabilities and native verification remain separate as required by ADR 0003.

## Deliberately deferred

This foundation does not implement file hashing, SBOM/provenance parsing, Sigstore verification, evidence graph construction, policy evaluation, report serialization, a local API, upload handling, sample evidence scenarios or an interactive playground. Those capabilities should arrive in their own scoped issues with supported-format decisions, fixtures and tests.
