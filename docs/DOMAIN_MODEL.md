# SupplyLens domain model and assessment reports

This document describes the implemented Python domain/application core and its
public, language-neutral JSON contracts. The report is an evidence summary, not
a universal statement that an artifact is safe.

## Domain package

The Python package under `packages/supplylens/src/supplylens/domain/` is
immutable and I/O-free:

- `Digest` normalizes an algorithm identifier and hexadecimal digest value.
- `ArtifactSubject` identifies one artifact and requires at least one digest.
- `EvidenceSubject` represents the subject claimed by a supplied evidence document.
- `EvidenceDocument` records evidence identity, family, source format/version,
  parse status, validation status and subject-binding status.
- `VerificationCheck` records one finding with an explicit status, stable reason
  code, message and evidence references.
- `Assessment` groups one artifact, evidence descriptors, checks and an optional
  policy evaluation.
- `Status` is the shared vocabulary: `verified`, `passed`, `failed`,
  `missing`, `unknown`, `unsupported`, `error` and `not_applicable`.

Missing, unknown and unsupported states are not successes. Parsing, schema
validation, subject binding, cryptographic authenticity and policy compliance
remain separate dimensions.

## Report API

The application reporting module is
`supplylens.application.reporting`. Its public functions are also exported from
`supplylens.application`:

- `build_assessment_report(assessment, ...)` creates a JSON-compatible
  `assessment-report-v1` mapping.
- `canonical_json(report)` emits canonical compact JSON: UTF-8 characters are
  preserved, object keys are sorted, separators are stable, and non-finite or
  non-JSON values are rejected.
- `serialize_assessment_report(assessment, ...)` combines report projection
  and canonical encoding.
- `digest_to_contract(digest)` and `serialize_digest(digest)` project and
  encode the `digest-v1` value.

Contract versions are explicit constants
(`REPORT_SCHEMA_VERSION = "1"`, `DIGEST_SCHEMA_VERSION = "1"`). A caller
requesting an unsupported version receives a stable `DomainError`; the
serializer does not silently emit a newer or older shape.

Report construction is deterministic: it does not add timestamps, random IDs,
filesystem paths, artifact bytes or environment-dependent metadata. Digests,
evidence and checks are ordered by stable identifiers. Caller-provided policy
rule order is preserved because it is part of the declared policy.

## Report contract

The emitted envelope follows
`contracts/json-schema/assessment-report-v1.schema.json`:

- `schema_version` is `"1"`.
- `execution_mode` is `native` or `browser_demo`.
- `cryptographic_verification` is `performed`, `partial` or
  `not_performed`.
- `tool` identifies SupplyLens and its version.
- `assessment` contains the artifact subject, evidence, checks and optional
  policy summary.
- `limitations` is a stable, deduplicated list.

Evidence status is a conservative projection of parse and schema-validation
status. The separate `subject_binding` field is retained. A failure or
indeterminate value in either parsing or validation is never promoted to
`passed`.

The report schema deliberately has a compact evidence shape. Additional
dimension-specific findings should be represented as `VerificationCheck`
records rather than undocumented properties.

## Execution and cryptographic boundaries

`ExecutionMode.BROWSER_DEMO` is constrained by the contract: it can only
declare `cryptographic_verification: not_performed`. The report also includes
an explicit `not_applicable` check with reason code
`CRYPTOGRAPHIC_VERIFICATION_NOT_PERFORMED` and a limitation explaining that
the browser demo does not perform native Sigstore, certificate-chain or
transparency-log verification.

Native reports may declare `performed`, `partial` or `not_performed`.
Partial and unperformed verification are made visible as explicit checks and
limitations. A caller can provide additional `unperformed_checks` to make
other controls that were not run visible in the report. The report builder
does not itself perform cryptographic verification and does not infer a
verified identity from a claim in evidence.

The browser demo remains a separate TypeScript runtime. A browser-demo report
profile is a truthful contract declaration, not a claim that the Python
reporting module implements browser cryptography.

## Dependencies and trust

- Domain types use only the Python standard library and have no filesystem,
  network, CLI, framework or parser dependencies.
- Report projection depends on domain values and does not read files or access
  external services.
- The report schema is the public integration boundary shared with the web app.
- Report content and evidence metadata are untrusted input. Reports explain
  the checks that ran; they do not replace configured trust roots or native
  verification.

The JSON Schemas under `contracts/json-schema/` remain authoritative. The
example at `contracts/examples/assessment-report-empty-v1.json` is illustrative
contract data, not a real assessment result.
