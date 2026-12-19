# SupplyLens domain model and assessment reports

**Related:** [Implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [API and JSON contracts](API_CONTRACTS.md), [Documentation index](README.md).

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

## Public domain and application API

The root package `supplylens` exports only `__version__`. Domain types are
re-exported by `supplylens.domain`; application use cases, policy types and
reporting functions are re-exported by `supplylens.application`.

The application package exports:

- `process_assessment(payload)` — normalize and process one in-memory
  artifact/evidence mapping, returning an immutable `ProcessingResult`.
- `transition(current, target)` — validate one explicit
  `ProcessingState` transition.
- `evaluate_policy(policy, context)` — evaluate a version-1 `Policy` against
  normalized `PolicyContext` facts. It does not interpret expressions or run
  user-supplied code.
- `EvidenceCorrelation`, `ProcessingResult` and `ProcessingState`.
- `PolicyContext`, `PolicyEvidence`, `Requirement` and
  `POLICY_SCHEMA_VERSION`.
- `build_assessment_report`, `canonical_json`,
  `serialize_assessment_report`, `digest_to_contract`,
  `serialize_digest`, `ExecutionMode`, `CryptographicVerification`,
  `REPORT_SCHEMA_VERSION` and `DIGEST_SCHEMA_VERSION`.

The domain package exports the immutable domain types and errors listed in
its `__all__`: `ArtifactSubject`, `Assessment`, `Digest`,
`DomainError`, `ErrorCode`, `EvidenceDocument`, `EvidenceKind`,
`EvidenceSubject`, `Policy`, `PolicyEvaluation`, `PolicyRule`,
`RuleResult`, `Status`, `ValidationIssue`, `ValidationResult` and
`VerificationCheck`. Report and pipeline functions are not exported from
the root package or `supplylens.domain`.

`ProcessingResult` contains the normalized artifact subject (when available),
evidence descriptors, structural and semantic `ValidationResult` values,
per-evidence `EvidenceCorrelation` values, aggregate `Status`, final state,
the ordered transition trace and validation issues. The pipeline is a pure
in-memory application service; file access, command-line concerns and UI state
belong to adapters outside the domain package.

### Processing pipeline and states

The pipeline progresses through the following explicit stages:

1. `received` — raw mapping accepted as the input boundary.
2. `normalized` — fields, identifiers and digest values normalized.
3. `structurally_validated` — required shapes and types checked.
4. `semantically_validated` — domain invariants and supported relationships
   checked.
5. `correlated` — evidence subject digests compared with artifact digests.
6. `aggregated` — deterministic overall status and diagnostics produced.

A structural or semantic rejection can terminate at `rejected`. The
`transition()` function rejects transitions outside this graph with
`DOMAIN_INVALID_VALUE`. The transition trace is part of the result, not a
wall-clock event log. Input mapping order, timestamps and environment details
do not define assessment semantics.

Digest correlation compares algorithms that are present on both the artifact
and evidence subject. A conflicting comparable digest fails correlation;
missing subject digests remain missing; evidence with no common algorithm
remains indeterminate rather than being assumed to match. A match is a
content-identity relationship, not proof of who produced or signed the
artifact.

### Status semantics

The shared Python `Status` vocabulary is:

| Status | Meaning | Can satisfy a positive requirement? |
|---|---|---|
| `verified` | A specifically defined verification has established its claim | Only for that verification |
| `passed` | The named supported check passed | Yes, for that check |
| `failed` | A check ran and found a contradiction or invalid result | No |
| `missing` | Required evidence or information was not supplied | No |
| `unknown` | Available facts cannot establish the result | No |
| `unsupported` | Format, version, algorithm or semantic feature is outside the implemented subset | No |
| `error` | Processing could not complete normally | No |
| `not_applicable` | The check does not apply or was explicitly not performed | No |

Parsing, structural validation, semantic validation, digest binding,
authenticity and policy compliance are independent dimensions. Presence,
well-formedness or digest equality alone never implies authenticity.
Aggregations are conservative: failed/error/unsupported/missing/unknown
outcomes are not silently promoted to `passed` or `verified`.

### Stable error and diagnostic codes

Python domain construction errors use `DomainError.code` from
`supplylens.domain.errors.ErrorCode`. These identifiers are stable machine
contracts; human-readable exception messages may evolve.

| Code | Used for |
|---|---|
| `DOMAIN_INVALID_VALUE` | Invalid domain value or forbidden state transition |
| `DOMAIN_INVALID_DIGEST` | Invalid digest algorithm/value |
| `DOMAIN_DUPLICATE_ID` | Duplicate domain identifiers or digest keys |
| `DOMAIN_EMPTY_REQUIRED_VALUE` | Required identity, name or field is blank |
| `DOMAIN_INVALID_POLICY` | Invalid policy definition or result collection |
| `DOMAIN_INVALID_RULE` | Invalid declarative rule or parameters |
| `DOMAIN_INVALID_VALIDATION_RESULT` | Inconsistent validation status/findings |

Pipeline input problems are represented as `ValidationIssue` values with
stable `code`, `message` and optional JSON-like `path`, rather than leaking
parser or UI exceptions. Examples include `INPUT_DIGEST_NOT_OBJECT`,
`INPUT_DIGEST_FIELDS_REQUIRED`, `INPUT_DIGEST_INVALID`,
`EVIDENCE_ID_REQUIRED`, `EVIDENCE_KIND_REQUIRED`,
`EVIDENCE_FORMAT_REQUIRED`, `EVIDENCE_KIND_UNSUPPORTED`,
`EVIDENCE_SUBJECT_NOT_OBJECT` and
`EVIDENCE_SUBJECT_DIGESTS_EMPTY`. Evidence adapter diagnostics distinguish
malformed input from unsupported formats, versions and predicates. Policy
rule outcomes use stable reason codes such as
`EVIDENCE_REQUIRED_MISSING`, `DIGEST_MISMATCH`,
`DIGEST_NOT_COMPARABLE`, `PROVENANCE_MISSING` and
`ISSUER_IDENTITY_UNVERIFIED`.

Consumers should branch on codes/statuses, never on message text. Diagnostic
codes are scoped to their producing API; they are not interchangeable with
Python exception codes or report schema versions.

## Standards coverage and contract versioning

The implemented adapters deliberately accept bounded subsets, not every
valid document allowed by each upstream specification:

| Standard | Implemented subset | Important exclusions |
|---|---|---|
| SPDX | SPDX 2.3 JSON; exactly one `documentDescribes` package is used as the artifact subject; package checksum extraction is limited to SHA-256 | Other versions/serializations, multiple described packages, missing subject checksums, non-SHA-256 subject algorithms and unsupported structures |
| CycloneDX | JSON 1.5 and 1.6; `metadata.component` is the artifact subject; subject hashes are limited to SHA-256; optional component inventory is normalized | Other versions, missing metadata component, non-SHA-256 subject algorithms and unsupported structures |
| in-toto | Statement v1 with exactly one subject, a digest map containing SHA-256, and an object-valued predicate; arbitrary non-SLSA predicate types are recognized but reported as unsupported by the Python adapter | Other statement versions, multiple subjects, missing/invalid predicate data, non-SHA-256 subject algorithms and unsupported predicate semantics |
| SLSA provenance | in-toto Statement v1 with the exact SLSA provenance v1 predicate type, exactly one subject, SHA-256 subject digest, `buildDefinition.buildType` and `runDetails.builder.id` | Other statement/predicate versions, multiple subjects, missing required fields, non-SHA-256 subject algorithms and unsupported provenance shapes |

The adapter stages are intentionally distinct: parse the JSON, validate the
supported structural subset, normalize the relevant subject facts, then
correlate digests. None of those steps authenticates the producer. Unknown
formats, versions and predicates retain explicit unsupported diagnostics;
malformed supported structures are failures.

The shared contract schemas under `contracts/json-schema/` are authoritative
for transferable JSON shapes. Current versions are `digest-v1`,
`assessment-report-v1` and policy schema version `1`. Python exports
`DIGEST_SCHEMA_VERSION`, `REPORT_SCHEMA_VERSION` and
`POLICY_SCHEMA_VERSION`. Version changes require a new compatible contract
schema and fixtures; serializers reject unsupported requested versions rather
than silently changing output shape. The shared cross-runtime policy fixture
`contracts/test-vectors/policy-parity-v1.json` captures the expected
overlapping policy outcomes for Python and TypeScript.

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
- The optional native Sigstore verifier
  (`supplylens.adapters.verify_sigstore_bundle`, `supplylens[sigstore]` extra)
  is the only component that may produce a `verified` authenticity outcome. Its
  `SigstoreVerificationResult` rejects `verified` unless every check
  succeeded, and `to_verification_checks` projects it into `VerificationCheck`
  values that name the verifier version and supported profile.

The JSON Schemas under `contracts/json-schema/` remain authoritative. The
example at `contracts/examples/assessment-report-empty-v1.json` is illustrative
contract data, not a real assessment result.

## Browser and Node-compatible TypeScript engine

The browser-safe engine is implemented in
`apps/web/src/features/playground/engine.ts`. It has no Python runtime, Node
built-ins, network client, credential dependency or server dependency. It uses
Web Crypto's `crypto.subtle.digest("SHA-256", ...)` for local artifact hashing.
The same module can be imported from Node.js versions that expose the Web Crypto
API.

Public functions:

- `sha256(bytes)` computes a real SHA-256 digest locally.
- `parseEvidence(id, json, artifactDigest)` parses one supported JSON document,
  validates the documented subset, extracts subject digests and correlates them
  with the artifact.
- `evaluatePolicy(rules, evidence)` evaluates the closed, data-only requirement
  vocabulary.
- `assessBrowserInput(input)` runs hashing, evidence processing, policy
  evaluation and deterministic report projection.

The playground accepts artifact bytes from a local file or UTF-8 text and one
evidence object or an array of evidence objects. File bytes and evidence remain
in browser memory; no upload or remote call is made.

### Supported browser evidence subset

- SPDX 2.3 JSON: package checksums referenced by `documentDescribes`.
- CycloneDX 1.5 and 1.6 JSON: `metadata.component.hashes`.
- in-toto Statement v1: exactly one subject and a JSON predicate; non-SLSA
  predicate types remain explicitly unsupported.
- SLSA provenance v1: in-toto Statement v1 with the SLSA provenance v1
  predicate type, `buildDefinition.buildType` and `runDetails.builder.id`.

The browser implementation extracts SHA-256 subject digests only. Its SPDX
subset additionally requires exactly one described package. For in-toto, both
the browser engine and Python adapter accept the Statement v1 envelope only
when it has exactly one subject and an object-valued predicate; non-SLSA
predicate types are reported as unsupported by both runtimes. Their diagnostic
codes and result object shapes are runtime-specific. Other digest algorithms
and versions are unsupported; malformed supported structures are failed. This is a deliberately bounded subset, not complete JSON Schema
validation or full standards conformance. The evidence parser caps each JSON
document at 2 MB.

### Browser policy

Policy input is versioned data (version `1`), not executable code. The evaluator accepts
`evidence.required`, `digest.match`, `schema.valid`,
`provenance.present` and `issuer.identity`. Rules have stable IDs, an
optional `required` flag and string parameters. Unknown requirements, duplicate
IDs, invalid evidence kinds and missing issuer configuration are rejected.
Evaluation preserves missing, unsupported and indeterminate outcomes; these do
not become success.

The browser issuer rule always returns `unknown`: a textual issuer claim cannot
be authenticated in the demo. No signature, certificate-chain, Sigstore or
transparency-log verification is performed.

### Browser report and trust boundary

The TypeScript engine emits the shared `assessment-report-v1` envelope with
`execution_mode: "browser_demo"` and
`cryptographic_verification: "not_performed"`. It includes an explicit
`CRYPTOGRAPHIC_VERIFICATION_NOT_PERFORMED` check and machine-readable
limitations. The browser never emits a cryptographically `verified` result.
The report and UI are explanatory outputs, not proof of artifact safety.

The frontend test suite covers SHA-256 against a known vector, supported
CycloneDX parsing, digest match/mismatch, unsupported versions, malformed and
oversized evidence, distinct policy outcomes, issuer non-authentication,
deterministic report output and rejection of unknown policy requirements.
