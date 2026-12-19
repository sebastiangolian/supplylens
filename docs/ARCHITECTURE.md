# SupplyLens — Technical Architecture

**Status:** Proposed target architecture; not a description of all currently shipped components.  
**Product baseline:** [Product specification](PRODUCT_SPEC.md)  
**Decision source:** `research/OPPORTUNITY_RESEARCH.md` and `research/IDEA_COMPARISON.md`  
**Architecture version:** 1.0  \n**Current implementation:** [Implemented architecture](IMPLEMENTED_ARCHITECTURE.md)  \n\n> **Important implementation boundary:** This document preserves the accepted target design. References below to FastAPI/local HTTP API, file-based assessment CLI, native Sigstore verification, filesystem adapters and cryptographic verification adapters are proposals or roadmap targets unless explicitly identified as implemented in [the current architecture reference](IMPLEMENTED_ARCHITECTURE.md). The current CLI is informational only; no HTTP API or native Sigstore verifier is shipped.

## 1. Architecture goals and constraints

SupplyLens is an artifact-centric evidence analyzer. Its architecture must correlate evidence about one exact artifact, keep verification dimensions separate, produce explainable deterministic reports, and remain usable locally without a hosted service.

### Goals

- One reusable Python domain/application core shared by CLI and local HTTP API.
- Thin React/TypeScript user interface; no security decision logic duplicated in UI components.
- Explicit adapters for standards and cryptographic verification.
- Strict boundary between untrusted input parsing, artifact binding, cryptographic verification and policy evaluation.
- Stable versioned input/output contracts suitable for CLI, API, CI and browser demo.
- Local-first processing, bounded resource use and no implicit network access.
- A static GitHub Pages demo that runs meaningful, limited analysis entirely in the browser without credentials.

### Constraints and non-goals

- The first implementation slice is a generic artifact plus Python wheel fixtures; OCI/registry support is deferred.
- The supported standards matrix is a documented subset, not a promise of complete specification conformance.
- SupplyLens does not generate SBOMs/provenance, sign artifacts, issue certificates or scan for malware/vulnerabilities.
- The browser demo is not the native Sigstore verifier. It must not claim to validate certificate chains, transparency-log inclusion or cryptographic signatures.
- The backend/API is a local companion service, not a mandatory hosted SaaS architecture.

## 2. System context

### Context diagram

```mermaid
flowchart LR
    Maintainer[Maintainer / Consumer] --> CLI[SupplyLens CLI]
    Maintainer --> UI[React web UI]
    CI[CI pipeline] --> CLI
    UI --> API[Local Python API]
    CLI --> APP[Python application core]
    API --> APP
    APP --> DOMAIN[Domain model and policy engine]
    APP --> PARSERS[Evidence adapters]
    PARSERS --> SBOM[SPDX / CycloneDX]
    PARSERS --> PROV[SLSA / in-toto]
    APP --> SIG[Sigstore verifier adapter]
    APP --> FS[Local artifact and evidence files]
    APP --> REPORT[JSON / terminal report]
    UI --> DEMO[Static browser demo engine]
    DEMO --> FIXTURES[Bundled sample fixtures]
    DEMO --> REPORTUI[Browser report and JSON export]
    Pages[GitHub Pages static hosting] --> UI
```

The diagram shows two execution paths:

1. **Native path:** CLI and optional local API call the same Python application services and adapters. Native cryptographic verification is a separate adapter capability and must only be reported when actually executed with configured trust material; the deterministic domain/policy/reporting core does not itself authenticate signatures.
2. **Static demo path:** the Pages application uses a separately bounded TypeScript demo engine and bundled fixtures. It performs real browser-side hashing, supported-subset structural validation, subject matching and demo-policy evaluation. It does not call the Python API and does not perform Sigstore cryptographic verification.

The static demo must be able to run without API keys, a user account or a backend. Once assets are loaded, its core workflow must not require network access.

## 3. Runtime components and responsibilities

| Component | Technology / runtime | Responsibilities | Must not do |
|---|---|---|---|
| Web UI | TypeScript, React, Vite | Input selection, progress, evidence graph, policy editor, result explanations, report export | Implement native trust or signature verification |
| Browser demo engine | TypeScript, Web Crypto API | SHA-256, digest normalization, demo-subset parsing/validation, subject matching, bounded policy evaluation | Claim Sigstore certificate/transparency verification |
| Local API | Python 3.12+, FastAPI (proposed) | Local HTTP boundary, request validation, orchestration, response serialization | Become a required remote service |
| CLI | Python 3.12+ (Typer or argparse; select during implementation) | File-based workflows, exit codes, JSON/human output, CI use | Reimplement domain rules |
| Application layer | Python | Use-case orchestration, dependency wiring, input limits, error mapping | Contain format-specific parsing details |
| Domain core | Typed Python models and pure services | Artifact identity, evidence graph, verification results, policy semantics, report model | Perform network/file I/O directly |
| Format adapters | Python libraries plus thin normalization adapters | Parse supported SPDX/CycloneDX, SLSA/in-toto structures | Silently accept unsupported semantics |
| Crypto adapter | Established Sigstore libraries | Verify supported bundles/signatures using configured trust and identity constraints | Infer trust from a signer name alone |
| Report layer | Python serializers/renderers | Versioned JSON, stable ordering, human-readable summaries | Leak secrets or artifact bytes |

The concrete Python package/module names are implementation choices; keep dependency direction aligned with these responsibilities. The native API and CLI must call the same application service interfaces. The implemented domain types, processing states, public application functions, report contracts, supported evidence subsets and stable diagnostics are documented in the [domain model reference](DOMAIN_MODEL.md).

## 4. Logical architecture and dependency direction

```mermaid
flowchart TB
    subgraph Entrypoints
      CLI[CLI adapter]
      HTTP[FastAPI routes]
    end
    subgraph Application
      UC[Assessment use case]
      INGEST[Evidence ingestion use case]
      EXPORT[Report export use case]
    end
    subgraph Domain
      ART[Artifact and digest]
      EVID[Evidence graph]
      CHECK[Verification findings]
      POLICY[Policy evaluator]
      RESULT[Assessment result]
    end
    subgraph Infrastructure
      FILES[Filesystem adapter]
      SPDX[SPDX parser adapter]
      CYCLONE[CycloneDX parser adapter]
      INTOTO[in-toto / SLSA adapter]
      SIGSTORE[Sigstore verifier adapter]
      SERIAL[Report serializer]
    end
    CLI --> UC
    HTTP --> UC
    CLI --> EXPORT
    HTTP --> EXPORT
    UC --> ART
    UC --> EVID
    UC --> CHECK
    UC --> POLICY
    UC --> RESULT
    INGEST --> SPDX
    INGEST --> CYCLONE
    INGEST --> INTOTO
    UC --> FILES
    UC --> SIGSTORE
    EXPORT --> SERIAL
    SPDX --> EVID
    CYCLONE --> EVID
    INTOTO --> EVID
    SIGSTORE --> CHECK
```

Dependency rule: domain types and policy semantics must not import FastAPI, Typer, filesystem code or third-party parser models. Adapters translate external representations into internal types. Application services orchestrate ports/adapters and map failures into stable domain/application errors.

## 5. Core domain model

### Entities and value objects

| Type | Kind | Key fields | Meaning |
|---|---|---|---|
| `ArtifactSubject` | Entity/value object | `artifact_id`, `name?`, `media_type?`, `digests[]` | The exact artifact under assessment |
| `Digest` | Value object | `algorithm`, `value` | Normalized digest; MVP requires SHA-256 for computed artifact identity |
| `EvidenceDocument` | Entity | `evidence_id`, `kind`, `format`, `format_version?`, `source_label`, `parse_status` | Supplied evidence document |
| `EvidenceSubject` | Value object | `subject_name?`, `digests[]` | Artifact identity asserted by evidence |
| `ProvenanceClaim` | Value object | `predicate_type`, `builder_id?`, `build_type?`, `materials[]`, `metadata?` | Normalized supported provenance claims |
| `SBOMSummary` | Value object | `spec_version`, `serial_number?`, `component_count`, `components[]` | Supported subset of component inventory |
| `SignerIdentity` | Value object | `identity`, `issuer`, `certificate_subject?` | Identity extracted and evaluated by verifier |
| `VerificationCheck` | Entity | `check_id`, `kind`, `status`, `reason_code`, `details` | A discrete validation/binding/crypto finding |
| `TrustConfiguration` | Value object | `identity_constraints[]`, `issuer_constraints[]`, `trust_profile` | Explicit verification expectations; never implicit |
| `Policy` | Aggregate/value object | `policy_id`, `version`, `rules[]`, `failure_mode` | Versioned requirements for an assessment |
| `PolicyRuleResult` | Value object | `rule_id`, `status`, `explanation`, `evidence_refs[]` | Explainable outcome for one rule |
| `Assessment` | Aggregate | `assessment_id`, `subject`, `evidence[]`, `checks[]`, `policy_result`, `report_metadata` | Complete result for one artifact and one policy |

### Evidence graph

The graph is a relationship model, not an assertion that all edges are cryptographically proven. Every edge carries its basis and status.

```mermaid
flowchart LR
    A[ArtifactSubject<br/>sha256 digest] -->|subject digest match| S[SBOM evidence]
    A -->|subject digest match| P[Provenance statement]
    P -->|claims builder / materials| B[Builder identity and materials]
    P -->|referenced attestation| G[Signature / Sigstore bundle]
    G -->|verified under configured trust| I[Signer identity + issuer]
    S -->|policy input| R[Policy rule results]
    P -->|policy input| R
    G -->|policy input| R
    A -->|policy input| R
    R --> D[Assessment decision]
```

A parsed claim, a digest match and a cryptographically verified signature are different edge/check types. The UI/report must expose that distinction.

### Status vocabulary

Use the product specification vocabulary consistently:

- `verified`: a supported cryptographic or integrity verification completed successfully.
- `passed`: a policy rule evaluated successfully.
- `failed`: a supported check/rule evaluated and did not satisfy its requirement.
- `missing`: required evidence was not supplied.
- `unknown`: insufficient information to conclude.
- `unsupported`: format/feature is outside the supported matrix.
- `error`: processing could not complete.
- `not_applicable`: a rule does not apply, with explanation.

Do not coerce `missing`, `unknown` or `unsupported` into `passed`. The overall decision is policy-derived; it is not a universal safety rating.

## 6. Data contracts and persistence

### Input bundle

The native assessment accepts one artifact (path or stream), zero or more evidence documents, a policy and optional explicit trust configuration. The CLI may accept paths; the API accepts bounded multipart uploads or server-local file references only when explicitly enabled. Never accept arbitrary filesystem paths from an untrusted remote caller.

Conceptual JSON manifest:

```json
{
  "schema_version": "1",
  "subject": {
    "name": "example-1.0.0.whl",
    "media_type": "application/zip",
    "digests": [
      { "algorithm": "sha256", "value": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef" }
    ]
  },
  "evidence": [
    {
      "id": "sbom-1",
      "kind": "sbom",
      "format": "cyclonedx",
      "path": "evidence/sbom.json"
    },
    {
      "id": "provenance-1",
      "kind": "provenance",
      "format": "in-toto",
      "path": "evidence/provenance.json"
    },
    {
      "id": "signature-1",
      "kind": "signature_bundle",
      "format": "sigstore-bundle",
      "path": "evidence/bundle.json"
    }
  ],
  "policy": { "policy_id": "release-baseline", "version": "1" }
}
```

This is an illustrative SupplyLens manifest, not an SPDX, CycloneDX, SLSA, in-toto or Sigstore standard document. Paths in a local manifest are resolved relative to an explicitly selected working directory and must be checked against path traversal.

### Canonical assessment report

The JSON report is a versioned public contract. Example shape (values illustrative):

```json
{
  "schema_version": "1",
  "tool": { "name": "supplylens", "version": "0.1.0" },
  "assessment": {
    "id": "assessment-example",
    "subject": {
      "name": "example-1.0.0.whl",
      "digests": [{ "algorithm": "sha256", "value": "..." }]
    },
    "evidence": [
      {
        "id": "sbom-1",
        "kind": "sbom",
        "format": "cyclonedx",
        "status": "verified",
        "subject_binding": "passed",
        "findings": []
      }
    ],
    "checks": [
      {
        "id": "subject-digest-match",
        "kind": "subject_binding",
        "status": "passed",
        "reason_code": "DIGEST_MATCH",
        "message": "Evidence subject digest matches the artifact."
      }
    ],
    "policy": {
      "id": "release-baseline",
      "version": "1",
      "status": "failed",
      "rules": [
        {
          "id": "require-provenance",
          "status": "missing",
          "explanation": "No supported provenance evidence was supplied.",
          "evidence_refs": []
        }
      ]
    },
    "limitations": []
  }
}
```

The example illustrates shape, not a prescribed exact report content. A report schema must define required/optional fields, enums, size limits and compatibility rules before implementation. Use stable ordering for evidence, checks, rules and findings. Volatile timestamps, random IDs and absolute local paths must be omitted from canonical comparison or placed in clearly identified metadata.

### Persistence and data lifecycle

- MVP has no mandatory database. An assessment is computed from caller-supplied inputs and returned/exported.
- Temporary uploads are isolated per request and removed after processing, including on failure.
- CLI report output is written only to a caller-selected destination or stdout.
- Persistent policy/trust configuration is local user-managed configuration; it must not be silently embedded into reports as secrets.
- Optional future caching must be content-addressed, bounded, clearable and never change verification semantics.
- Do not persist artifact bytes, credentials or private keys by default.

## 7. API contracts

The local API is optional for native operation; the CLI and API share application services. Proposed base path: `/api/v1`.

| Method and path | Purpose | Success | Main errors |
|---|---|---|---|
| `GET /api/v1/health` | Local process health | `200` with service/version | `503` if unavailable |
| `POST /api/v1/assessments` | Submit bounded artifact/evidence/policy inputs | `200` assessment report for synchronous MVP | `400`, `413`, `415`, `422`, `500` |
| `GET /api/v1/assessments/{id}` | Retrieve an in-memory assessment while process lives, if enabled | `200` report | `404` |
| `GET /api/v1/schemas/report-v1.json` | Obtain report schema | `200` JSON Schema | `404` |

### Assessment request

Use `multipart/form-data` for artifact/evidence files plus a JSON manifest/policy field, or a JSON request referencing files in a strictly configured local workspace. The implementation must choose one canonical transport and document it; the API must not accept arbitrary remote filesystem paths.

### Error response

All API errors use a stable envelope:

```json
{
  "error": {
    "code": "UNSUPPORTED_EVIDENCE_FORMAT",
    "message": "The supplied evidence format is not supported.",
    "details": { "evidence_id": "evidence-1", "format": "unknown-format" },
    "retryable": false
  }
}
```

Do not expose stack traces, local absolute paths, environment variables, secrets or raw untrusted document contents in public error messages. Detailed diagnostics may be emitted to local logs with sensitive fields redacted.

### API security boundary

Bind the local API to loopback by default. If a browser UI calls it, configure explicit allowed origins and a per-session anti-CSRF/request token or another documented local-origin defense. Do not enable wildcard CORS with credentials. Do not expose the API to a public interface by default. Enforce request/file size and processing time limits.

## 8. CLI contract

Proposed command surface (exact option spelling can be finalized during implementation):

```text
supplylens assess \
  --artifact dist/example-1.0.0.whl \
  --sbom evidence/sbom.json \
  --provenance evidence/provenance.json \
  --sigstore-bundle evidence/bundle.json \
  --policy policies/release-baseline.json \
  --trust-config trust/release-trust.json \
  --format json \
  --output report.json
```

Expected behaviors:

- `assess` performs one assessment and emits either human-readable or canonical JSON output.
- `validate-policy` validates policy syntax/schema without evaluating an artifact.
- `version` prints tool and report-schema versions.
- `--format json` is stable and suitable for CI.
- Standard output carries the report; diagnostics go to standard error.
- CLI must not fetch remote evidence unless a future explicit network option is introduced.

Proposed exit codes:

| Code | Meaning |
|---:|---|
| 0 | Assessment completed and configured policy passed |
| 1 | Assessment completed but policy failed |
| 2 | Invalid invocation, manifest, policy or input |
| 3 | Operational failure (I/O, resource limit, internal service error) |
| 4 | Assessment completed with indeterminate/unsupported required checks, according to explicit CLI policy |

Exit code 4 behavior must be configurable/documented so CI can decide whether unknown or unsupported results are blocking. A missing required evidence item normally yields a failed policy rule; the report still retains the `missing` status.

## 9. Standards and integration adapters

Adapters normalize external data into internal domain types while retaining source format/version and traceability. The supported matrix must be explicit and fixture-backed.

| Standard / integration | MVP role | Adapter responsibilities | Boundary |
|---|---|---|---|
| SPDX | SBOM input | Parse selected SPDX JSON version/subset, components and package checksums; validate supported required fields | Do not claim all SPDX profiles/serializations are supported |
| CycloneDX | SBOM input | Parse selected CycloneDX JSON version/subset, metadata/component inventory and supported hashes | Unsupported extensions remain unsupported |
| SLSA provenance | Build provenance semantics | Recognize supported predicate type/version, builder, build type, materials and subject | Validate only documented predicate subset |
| in-toto | Statement/envelope model | Parse supported statement and subject/material relationships; preserve predicate type and payload metadata | Do not infer trust from unsigned statement content |
| Sigstore | Cryptographic verification | Verify supported bundle/signature formats, certificate identity/issuer and trust material using established libraries | No custom cryptography; verification depends on explicit trust/configuration and supported bundle version |

### Adapter contract

Each adapter should return a normalized result with:

- source evidence ID and source format/version;
- parse/validation status;
- normalized claims it can safely interpret;
- warnings and unsupported fields/features;
- stable reason codes;
- references to source locations where practical.

A parser success is not a signature verification. A valid schema is not proof that the evidence refers to the artifact. A signature verification is not proof that the signed claim is true or the code is benign.

### Network behavior

MVP verification should be deterministic and offline-capable when all required trust material and bundles are supplied locally. Any future transparency-log, certificate-root or registry retrieval must be explicit, bounded, auditable and reflected in the report. Network failure must not silently downgrade verification to success.

## 10. Processing and data flows

### Native assessment flow

```mermaid
sequenceDiagram
    actor User
    participant Entry as CLI / Local API
    participant App as Assessment service
    participant Files as Input boundary
    participant Parse as Format adapters
    participant Crypto as Sigstore adapter
    participant Domain as Domain + policy
    participant Report as Report serializer

    User->>Entry: artifact + evidence + policy + trust config
    Entry->>Files: validate size, paths, media and input count
    Files-->>App: bounded input streams / metadata
    App->>App: compute artifact SHA-256
    App->>Parse: parse SBOM and provenance
    Parse-->>App: normalized evidence + findings
    App->>Domain: compare evidence subjects to artifact digest
    App->>Crypto: verify supported signature bundle with explicit trust
    Crypto-->>App: verification result + signer identity
    App->>Domain: evaluate policy over all findings
    Domain-->>App: per-check and per-rule outcomes
    App->>Report: serialize canonical report
    Report-->>Entry: report + exit/status mapping
    Entry-->>User: JSON or human-readable result
```

### Browser demo flow

```mermaid
flowchart TD
    Start[Open static Pages app] --> Input[Choose fixture or provide bytes and JSON]
    Input --> Hash[Compute SHA-256 in Web Crypto]
    Hash --> Parse[Validate supported demo JSON subset]
    Parse --> Bind[Compare evidence subject digests]
    Bind --> Policy[Evaluate visitor-selected demo policy]
    Policy --> Explain[Render graph, findings and explanations]
    Explain --> Export[Download JSON report]
    Fixtures[Bundled sample fixtures] --> Input
    Parse --> Unsupported[Mark unsupported features explicitly]
    Unsupported --> Explain
```

The browser path performs real hashing and deterministic representative checks on user input. It may show a sample Sigstore outcome only as a pre-authored illustrative fixture, prominently labeled **simulated**. It must never derive a `verified` cryptographic result from the presence of a signature-shaped JSON object.

### Failure handling flow

1. Validate request envelope, file count, size and path boundaries before parsing.
2. Parse each evidence document independently so one malformed optional document does not erase findings for other documents.
3. Convert expected parser/verification failures into structured findings with stable reason codes.
4. Treat internal programming errors separately; return a generic error to API callers and preserve redacted diagnostics locally.
5. Evaluate policy using available findings; missing/unsupported required evidence remains explicit and can fail a rule.
6. Serialize a report when an assessment was meaningfully completed, even if some checks failed.
7. Clean temporary data in a guaranteed cleanup/finalization path.

## 11. Error taxonomy

| Code family | Example codes | Meaning | User action |
|---|---|---|---|
| Input | `INVALID_REQUEST`, `FILE_TOO_LARGE`, `TOO_MANY_FILES`, `PATH_OUT_OF_SCOPE` | Request rejected before assessment | Correct input or limits |
| Artifact | `ARTIFACT_READ_FAILED`, `DIGEST_UNSUPPORTED` | Artifact identity could not be established | Check file/algorithm |
| Format | `MALFORMED_EVIDENCE`, `SCHEMA_VALIDATION_FAILED`, `UNSUPPORTED_EVIDENCE_FORMAT` | Evidence could not be interpreted | Fix or use supported format |
| Binding | `SUBJECT_DIGEST_MISSING`, `SUBJECT_DIGEST_MISMATCH` | Evidence does not establish a match to assessed artifact | Inspect subject and artifact |
| Crypto | `SIGNATURE_INVALID`, `IDENTITY_MISMATCH`, `ISSUER_MISMATCH`, `TRUST_MATERIAL_MISSING`, `CRYPTO_UNSUPPORTED` | Signature/trust check result | Review bundle and explicit trust config |
| Policy | `POLICY_INVALID`, `POLICY_RULE_FAILED`, `POLICY_INDETERMINATE` | Policy cannot be evaluated or requirement is unmet | Update evidence or policy |
| Runtime | `PROCESSING_TIMEOUT`, `RESOURCE_LIMIT_EXCEEDED`, `INTERNAL_ERROR` | Processing stopped operationally | Retry safely or report a bug |

Expected input errors are not process crashes. Never convert a timeout, missing trust root or verifier exception into a positive verification result.

## 12. Security architecture

### Threat model

Assume artifact files, SBOMs, provenance, bundles, policy files and API requests can be malicious or malformed. The attacker may attempt parser exploitation, resource exhaustion, path traversal, confusing evidence substitution, trust-policy bypass or misleading output.

### Controls

- **Input limits:** bound artifact/evidence size, number of documents, JSON nesting, component count, string lengths and processing time.
- **Safe parsing:** use maintained parsers; validate schemas; avoid unsafe object deserialization and dynamic code execution.
- **Path safety:** resolve local manifest paths within an explicitly selected root; reject traversal and symlink escapes where relevant.
- **Digest binding:** compute digest from actual artifact bytes where available; do not trust a caller-provided digest as proof of bytes.
- **Trust configuration:** require explicit expected identity/issuer and trust material; make verification mode visible in reports.
- **No implicit network:** registry/log/root retrieval is disabled unless explicitly configured.
- **Secret handling:** never request signing private keys; redact credentials and avoid persisting tokens.
- **API exposure:** loopback binding, restrictive CORS, local-origin defense, no public exposure by default.
- **Temporary files:** restrictive permissions, per-assessment isolation, guaranteed cleanup.
- **Dependency hygiene:** pin and audit parser/crypto dependencies; run dependency and static checks in CI.
- **Fail closed for trust:** verifier errors, missing roots or identity mismatch cannot yield verified status.
- **Output safety:** escape untrusted names/text in the UI and terminal; avoid rendering raw HTML from evidence.
- **Auditability:** include tool/schema/policy versions and stable reason codes; do not log artifact contents.

SupplyLens reports evidence and policy compliance; it is not a malware scanner and cannot certify software as safe.

## 13. Deployment and operating modes

### Local native mode

- Install the Python package in a virtual environment or supported package distribution.
- Run CLI directly for the smallest attack surface.
- Optionally start a local API bound to loopback and open the React UI against it.
- Keep artifacts/evidence on the user's machine; no remote account or upload is required.
- Pin policy, trust configuration and tool versions in CI for reproducible assessments.

### GitHub Pages mode

- Build the React/TypeScript static site and deploy static assets to GitHub Pages.
- Bundle small curated fixtures and the browser demo engine.
- Do not embed secrets, private trust roots or credentials in static assets.
- No API endpoint is required for core demo functions.
- Browser storage is not required for operation; downloaded report is the persistence mechanism.
- Offline acceptance applies after the initial site assets are cached/loaded; avoid external fonts/scripts/CDNs in the critical path.
- Label sample data and simulated crypto results in both UI and exported report.

### CI mode

- Use the CLI in a pinned environment.
- Supply artifact, evidence, policy and trust configuration as explicit workflow inputs.
- Save JSON report as a CI artifact.
- Map documented CLI exit codes to pipeline behavior.
- Do not rely on a remote SupplyLens service.

## 14. Scalability and performance

MVP is a single-artifact, synchronous, local assessment. Scale first by improving streaming and bounded parsing, not by introducing distributed infrastructure.

- Stream artifact bytes for hashing; avoid loading large binaries fully into memory.
- Parse evidence one document at a time with strict limits.
- Bound component/material counts and report size.
- Keep pure digest matching and policy evaluation deterministic and inexpensive.
- Make expensive cryptographic verification measurable and cancellable where library support allows.
- Keep API request concurrency bounded; isolate per-request temporary data.
- Avoid a database/queue in MVP. If future batch or hosted workloads require them, introduce job queues and persistent storage only with a separate architecture decision.
- Record duration and resource-limit outcomes without collecting sensitive payloads.

## 15. Observability and diagnostics

- CLI: concise progress/summary on stderr; machine-readable report on stdout or selected file.
- API: structured request-level logs with correlation/assessment ID, duration, outcome and stable error code.
- Never log raw artifact/evidence content, secrets or unredacted sensitive identity material.
- Reports carry tool version, report schema version and policy version.
- Diagnostics must distinguish user input failures, unsupported features, policy failures and internal defects.

## 16. Testability and architecture-level acceptance

The implementation should provide:

- Unit tests for digest normalization, domain invariants, evidence binding, policy semantics and canonical serialization.
- Adapter contract tests using versioned positive, negative, malformed and unsupported fixtures for each supported format.
- Sigstore tests using known valid/invalid bundles and explicit test trust configuration; tests must not depend on live network services.
- CLI/API contract tests for request validation, report shape, exit codes and error envelopes.
- Security tests for path traversal, oversized/nested inputs, malformed JSON, unsafe rendering and API origin restrictions.
- Browser tests proving visitor-controlled bytes/evidence/policy change computed output, no secrets are required, and simulated crypto is never labeled verified.
- Offline browser test proving the core demo flow does not make network requests after assets are available.
- Determinism tests for canonical report payloads.

### Initial measurable non-functional targets

These are MVP targets to verify on a documented reference CI runner and fixture set; revise only with recorded evidence:

| Requirement | Initial target | Verification |
|---|---|---|
| Small-fixture responsiveness | 10 MB artifact plus 3 small evidence files completes within 5 seconds excluding environment setup | Benchmark/integration test on reference runner |
| Memory behavior | Artifact hashing is streaming; no whole-artifact buffering requirement | Code-level test/review and large-file test |
| Input safety | Oversized and malformed inputs fail with stable structured errors | Negative tests |
| Determinism | Canonical report is byte-identical for identical normalized inputs/configuration | Repeat-run test |
| Local privacy | No network calls in default offline assessment | Network-disabled integration test |
| Browser demo | No API key, account or backend required for core journey | Clean-browser E2E |
| Browser offline | Core demo runs without post-load network requests | Playwright offline test |
| Report compatibility | Every report declares schema version and validates against checked-in JSON Schema | CI schema validation |

The 5-second target is a fixture-level performance budget, not a guarantee for arbitrarily large artifacts or cryptographic workloads.

## 17. Open implementation choices

The following choices are intentionally deferred until dependency/API compatibility is checked during implementation:

- Exact Python parser libraries and supported SPDX/CycloneDX/SLSA/in-toto version matrix.
- Exact Sigstore library and supported bundle profile (resolved by [ADR 0007](adr/0007-native-sigstore-verifier.md): sigstore-python, bundle v0.2/v0.3 message signatures).
- Typer versus standard-library argparse for CLI.
- Whether local API is shipped in the first runnable slice or added after CLI/library contracts stabilize.
- Canonical multipart API encoding and report JSON Schema details.
- Exact browser demo evidence subset and maximum upload size.

These choices must be recorded in ADRs or implementation documentation before they become externally relied-upon contracts. Do not broaden the MVP while resolving them.

## 18. Relationship to product specification

This architecture implements the product boundaries in [PRODUCT_SPEC.md](PRODUCT_SPEC.md):

- One artifact-centric assessment with explicit evidence and policy.
- Separate integrity, parsing, subject binding, cryptographic verification and policy outcomes.
- Native full supported verification through established libraries.
- Real, credential-free browser-side representative analysis with a clear simulated-crypto boundary.
- No implication that a signature, provenance statement or passing policy proves the artifact is benign.
