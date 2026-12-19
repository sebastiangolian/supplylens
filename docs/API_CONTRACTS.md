# SupplyLens API and JSON contracts

**Status:** Documents implemented library and file contracts. There is no HTTP API in the current implementation.

## No network API

SupplyLens does not currently ship FastAPI routes, a local HTTP server or a hosted API. The React playground runs its own TypeScript engine in the browser and does not send assessment inputs to a SupplyLens service. Do not document or integrate hypothetical HTTP endpoints as if they were available.

The Python CLI currently supports only `--help`, `--version` and `info`; it is not an assessment API. See [Getting started](GETTING_STARTED.md).

## Python library surface

Install the project in its development environment with `uv sync --locked --all-groups`. The public Python interfaces are:

- `supplylens.domain`: immutable domain types and validation/error values.
- `supplylens.application.process_assessment(payload)`: process one normalized in-memory artifact/evidence mapping and return a `ProcessingResult`.
- `supplylens.application.transition(current, target)`: validate a permitted processing-state transition.
- `supplylens.application.evaluate_policy(policy, context)`: evaluate a version-1 declarative `Policy` against normalized facts.
- `supplylens.adapters.verify_sigstore_bundle(artifact, bundle_json, config)`: native Sigstore verification of exact artifact bytes with an explicit `SigstoreVerifierConfig` (trusted root path and `SigstoreTrustPolicy`); requires the optional `supplylens[sigstore]` extra and returns an immutable `SigstoreVerificationResult`. `to_verification_checks(...)` and `cryptographic_coverage(...)` project it into native report checks and coverage. See [ADR 0007](adr/0007-native-sigstore-verifier.md).
- `supplylens.application.build_assessment_report(...)`, `canonical_json(...)`, `serialize_assessment_report(...)`, `digest_to_contract(...)` and `serialize_digest(...)`: project and serialize versioned reports/digests.

The exact exported names and data members are documented in the [domain model reference](DOMAIN_MODEL.md). These are Python APIs, not stable remote endpoints. Consumers should pin a package release/version before relying on compatibility.

The Python pipeline operates on in-memory mappings and supplied digest values. It does not read or hash artifact files, verify signatures or authenticate issuer identity; signature verification is only performed when a caller invokes the separate Sigstore verifier.

## JSON Schema contracts

The checked-in schemas use JSON Schema Draft 2020-12:

| Contract | Schema | Purpose |
|---|---|---|
| Assessment report v1 | [assessment-report-v1.schema.json](../contracts/json-schema/assessment-report-v1.schema.json) | Versioned assessment report, execution mode, checks, evidence and policy results |
| Digest v1 | [digest-v1.schema.json](../contracts/json-schema/digest-v1.schema.json) | Normalized algorithm and hexadecimal digest value |

The assessment report schema distinguishes `native` and `browser_demo` execution modes and records cryptographic verification as `performed`, `not_performed` or `partial`. A conditional schema rule requires `cryptographic_verification: not_performed` when `execution_mode` is `browser_demo`.

The shared status vocabulary includes `verified`, `passed`, `failed`, `missing`, `unknown`, `unsupported`, `error` and `not_applicable`. These statuses are not interchangeable. In particular, `unknown`, `missing` and `unsupported` must not be interpreted as success.

## Browser report

The browser engine returns a report with `execution_mode: browser_demo` and `cryptographic_verification: not_performed`. It includes the locally computed artifact digest, supported-subset evidence summaries, checks, policy results and explicit limitations. Exporting this JSON does not make it a native cryptographic verification result.

Browser-side policy supports a constrained set of rules and parameters. The `issuer.identity` requirement returns `unknown`; a string in an evidence document is not proof of signer identity.

## Compatibility and change process

- Treat schema identifiers and versioned schema files as public contracts.
- Make backward-incompatible changes under a new schema version rather than silently redefining v1.
- Update Python serialization, browser output, fixtures and tests together when shared semantics change.
- Add contract tests for valid, invalid, missing, unsupported and indeterminate cases.
- Update [architecture decisions](adr/) when a change affects trust semantics or runtime boundaries.

Related: [implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [domain model](DOMAIN_MODEL.md), [quality gates](QUALITY_GATES.md).
