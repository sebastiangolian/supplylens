# SupplyLens — Final Product Review

**Review date:** 2026-12-18  
**Scope:** Issue #15 — senior-level product review and critical portfolio gaps  
**Review basis:** repository source, checked-in tests, product/architecture/security documentation, GitHub Actions configuration, and the deployment evidence recorded during this review sequence.  
**Status:** Evidence-based assessment; not a claim that every planned capability or acceptance gate is complete.  
**Update (2026-12-19):** after this review, issue #25 added an opt-in native Sigstore verifier for message-signature bundles ([ADR 0007](adr/0007-native-sigstore-verifier.md)). Statements below about missing native verification describe the reviewed revision.

## Executive assessment

SupplyLens is a credible, technically substantive portfolio project in the narrower category of **software supply-chain evidence correlation and explainable policy assessment**. Its strongest implemented value is not generating SBOMs, discovering vulnerabilities, signing artifacts, or proving that software is safe. It is making a bounded set of supplied evidence easier to inspect: normalizing supported evidence, comparing artifact-subject digest claims, preserving missing/unknown/unsupported outcomes, applying deterministic declarative rules, and explaining the resulting assessment.

The repository demonstrates meaningful engineering depth: immutable Python domain types, explicit application processing states, format adapters, a constrained policy evaluator, versioned report contracts, a separate browser execution engine, regression tests, CI quality gates, and unusually explicit trust-boundary documentation.

**The product is not yet a complete end-to-end native supply-chain verifier.** The Python package processes normalized in-memory data and supplied digest values; it does not read and hash artifact files. The CLI is informational rather than an assessment CLI. There is no local or hosted API. Native Sigstore signature, certificate-chain, Fulcio/Rekor and trusted-root verification are not implemented. The browser playground does perform real local hashing and representative evidence/policy analysis, but its cryptographic signature controls are illustrative only.

The honest portfolio description is therefore: **an open-source evidence-analysis library and interactive browser demonstrator**, not a production-ready artifact trust verifier.

## Mission questions and verdicts

| Mission question | Assessment | Evidence and qualification |
|---|---|---|
| Does it solve a concrete problem? | **Yes, within a defined scope.** | Helps reviewers understand whether supplied evidence is structurally usable, refers to the same digest, and satisfies a declared policy. It addresses evidence fragmentation and opaque pass/fail decisions. |
| Is it differentiated? | **Moderately.** | The combination of artifact-centric correlation, explainable outcomes and a real browser-side teaching/demo workflow is useful. The underlying standards and individual checks are not novel; differentiation depends on clarity, traceability and integration quality. |
| Is there meaningful technical depth? | **Yes.** | Domain invariants, adapters, deterministic processing and policy evaluation, report contracts, browser hashing and cross-runtime concepts are more substantial than a CRUD application or an API wrapper. |
| Is the architecture sound? | **Mostly, for the current scope.** | Python domain/application code and browser-only execution are separated. Shared schemas and fixtures are intended contract boundaries. The two runtimes are independent implementations, not one shared execution engine; parity must not be assumed. |
| Is it maintainable? | **Promising.** | Typed Python/TypeScript, formatting/lint/type/test/build gates, focused modules, ADRs and contributor guidance support maintainability. Future standard coverage and semantic parity will need disciplined contract tests. |
| Is the UX credible? | **Promising as a demonstrator.** | The playground accepts visitor-controlled inputs, explains checks and exports a browser-demo report. It must not be confused with the native Python path or a signature verifier. |
| Is accessibility demonstrated? | **Partially.** | The CI workflow defines Playwright browser, axe and responsive checks. The existence of those checks is verified from workflow configuration; a green run for the exact review head must be confirmed from GitHub Actions before claiming the result. |
| Is documentation honest? | **Strong.** | Implemented architecture, playground boundary, API contracts and security docs explicitly distinguish implemented behavior from target architecture. This review preserves those distinctions. |
| Is it open-source ready? | **Good foundation.** | MIT license, CONTRIBUTING.md, SECURITY.md, AGENTS.md, pinned dependencies, CI and a documented development workflow are present. Release/versioning and an operational vulnerability-reporting contact remain governance considerations. |
| Is it production-ready for release enforcement? | **No.** | No native Sigstore verifier, artifact-file assessment pipeline, operational assessment CLI/API or demonstrated end-to-end native trust workflow. |

## Implemented product and architecture

### Python library

The implemented package is under `packages/supplylens/src/supplylens/`.

The checked-in architecture describes these capabilities:

- Immutable domain values for artifacts, digests, evidence, policies, assessments, statuses, validation and errors.
- An in-memory application pipeline that normalizes input mappings, performs structural and semantic checks, correlates supplied digest values and records processing states.
- Supported-subset JSON adapters for SPDX 2.3, CycloneDX 1.5/1.6, in-toto Statement v1 and SLSA Provenance v1.
- Deterministic evaluation of a closed declarative policy vocabulary; user-supplied policy code is not executed.
- Versioned report projection and canonical JSON serialization.

The pipeline's processing states (including received, normalized, validated, correlated, aggregated and rejected) are logical processing transitions, not a timestamped audit event stream.

**Important boundary:** Python's `Digest` validates and normalizes a supplied digest string. The Python pipeline correlates supplied values; it does not establish that the value was computed from the bytes of a selected artifact. The new Issue #15 regression fix additionally enforces exactly 64 hexadecimal characters for SHA-256 digests.

### Browser playground

The browser path is a separate React/TypeScript implementation in `apps/web/`, with its assessment engine in `apps/web/src/features/playground/engine.ts`.

The documented and implemented flow is:

1. Read visitor-selected local artifact bytes or UTF-8 bytes from the editor.
2. Compute SHA-256 using Web Crypto.
3. Parse and validate the supported browser evidence subset.
4. Compare extracted evidence subject digests with the computed artifact digest.
5. Evaluate constrained demo policy rules.
6. Produce an execution trace and a report marked `execution_mode: browser_demo` and `cryptographic_verification: not_performed`.
7. Allow the visitor to download the report.

The documented limits are 10 MiB per artifact, 2 MiB per evidence document, 10 MiB aggregate evidence, 1 MiB policy, 100 evidence documents and 100 policy rules. These are implementation limits, not general production sizing guarantees.

The browser exposes CycloneDX and in-toto/SLSA interactive evidence inputs; it does not expose an interactive SPDX editor. Browser format coverage is narrower than Python coverage.

### Explicitly unimplemented capabilities

The following must not be represented as available product features:

- Native Sigstore signature and bundle verification.
- Fulcio certificate-chain and trusted-root validation.
- Rekor inclusion/checkpoint verification.
- Authenticated signer or issuer identity.
- Python hashing of artifact file bytes.
- End-to-end file-based Python assessment workflow.
- CLI `assess` command (the current CLI is informational: help, version and info).
- Local HTTP API, hosted backend, database or registry integration.

The browser signature controls are illustrative UI state only; they do not influence the assessment engine's cryptographic result.

## Evidence and verification references

The following repository files are the primary evidence for this assessment. They describe checked-in implementation and test intent; they do not by themselves prove that a particular CI run passed.

| Area | Repository evidence | What it establishes |
|---|---|---|
| Repository rules | `AGENTS.md`, `CONTRIBUTING.md` | Architecture boundaries, security expectations, contributor workflow and quality gates. |
| Product intent | `docs/PRODUCT_SPEC.md` | Target users, jobs-to-be-done, product boundaries and intended demo journey. |
| Target architecture | `docs/ARCHITECTURE.md` | Proposed end-state design; not proof that every proposed service exists. |
| Implemented architecture | `docs/IMPLEMENTED_ARCHITECTURE.md` | Current Python/browser runtime boundaries and supported format subsets. |
| Browser trust boundary | `docs/DEMO_PLAYGROUND.md` | Real browser computation versus illustrative signature UI and unimplemented crypto. |
| Security posture | `docs/SECURITY_RELIABILITY.md`, `SECURITY.md` | Threat model, privacy behavior, input limits and explicit residual risks. |
| Python contracts | `docs/API_CONTRACTS.md`, `docs/DOMAIN_MODEL.md` | In-memory public library surface, report contracts and status semantics. |
| Python domain regression | `packages/supplylens/src/supplylens/domain/digest.py`, `packages/supplylens/tests/test_domain.py` | Digest validation and SHA-256 length invariant coverage. |
| Browser engine | `apps/web/src/features/playground/engine.ts` and adjacent feature tests | Browser-side hashing, supported evidence parsing, correlation, policy and report behavior. |
| Root quality gate | `package.json` | `npm run check` composes formatting, lint, type checks, tests and builds. |
| CI workflow | `.github/workflows/ci.yml` | Application quality/build job plus separate Playwright homepage, accessibility and responsive browser job. |
| License and governance | `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md` | MIT licensing and documented contribution/security processes. |

### CI and deployment evidence: what can and cannot be claimed

The root `npm run check` script includes:

- Prettier and Ruff formatting checks;
- ESLint and Ruff lint;
- TypeScript and mypy type checks;
- Vitest and pytest;
- web production build and Python distribution build.

The application CI workflow additionally runs workflow validation, a Pages-path production build, local documentation/link/asset validation, and a separate Playwright job covering homepage journeys, axe accessibility and responsive behavior. Playwright is **not** included in `npm run check`; it is a separate CI job.

A successful GitHub Pages deployment record was identified during the preceding deployment review. That establishes that a deployment occurred; it does **not** establish that the exact current review commit was independently browser-smoke-tested. PR #52 adds a dedicated production-URL Playwright smoke journey, including visitor-controlled artifact, CycloneDX evidence and policy input. Until the relevant workflow run is green against the published deployment, do not claim the live smoke acceptance criterion is satisfied.

For this reason, this document intentionally does not state that the full CI suite or live Pages smoke test is green. Those are run-specific facts that must be checked on the current PR head and deployment.

## Competitive position

SupplyLens operates in an established ecosystem. It should be positioned as a focused evidence-correlation and explanation layer that complements established tools, not as a replacement for them.

| Project / category | Primary strength | SupplyLens relationship and honest distinction |
|---|---|---|
| [Syft](https://github.com/anchore/syft) | SBOM generation across ecosystems | Complementary: SupplyLens consumes supported SBOM evidence; it is not an SBOM generator. |
| [Grype](https://github.com/anchore/grype) | Vulnerability matching against software inventories | Complementary: SupplyLens does not provide a vulnerability database or vulnerability scanner. |
| [Sigstore Cosign](https://github.com/sigstore/cosign) | Signing and verification workflows for container artifacts and related attestations | Not a substitute: native signature/trust verification is not implemented in SupplyLens. |
| [SLSA](https://slsa.dev/) tooling and verifiers | Provenance generation and verification against SLSA expectations | Adjacent: SupplyLens parses a supported provenance subset and evaluates supplied claims; it does not establish cryptographic provenance authenticity. |
| [GUAC](https://github.com/guacsec/guac) | Aggregation and graph-based analysis of software supply-chain metadata | Adjacent: GUAC has broader graph/ingestion ambitions; SupplyLens is a smaller artifact-centric assessment and explanation library/demo. |

The defensible differentiator is the **explainable combination** of artifact digest correlation, evidence findings, explicit unknown/missing/unsupported states and policy outcomes, presented in both a Python library and a no-credential browser demonstrator. This is a useful integration and education proposition, but not a novel standard or a unique cryptographic capability.

The project should avoid claims such as “verifies the software supply chain end-to-end”, “authenticates provenance”, “validates Sigstore signatures”, “detects vulnerabilities” or “proves an artifact is safe”. The current evidence does not support them.

## Strengths

1. **Clear trust semantics.** Parsing, supported-subset validation, digest matching, cryptographic authenticity and policy compliance are separate concepts.
2. **Useful domain model.** Immutable values and explicit statuses reduce accidental promotion of incomplete or unsupported evidence to success.
3. **Deterministic, explainable processing.** Policy evaluation and canonical report serialization support repeatability and CI-oriented consumption at the library-contract level.
4. **Real browser computation.** The playground hashes actual visitor-selected bytes and uses the result in subject matching and policy evaluation; it is not merely a static mock.
5. **Honest documentation.** Implemented architecture and security docs explicitly call out missing CLI/API/native-verifier capabilities.
6. **Good engineering hygiene.** Typed code, tests, lockfiles, CI quality gates, least-privilege workflow permissions, MIT license and contributor/security policies provide a credible foundation.

## Weaknesses and limitations

### High impact

- **No native cryptographic trust verification.** The product cannot currently authenticate a Sigstore signer, certificate chain, transparency-log inclusion or trusted root. This is the largest gap between the original ambition and a full supply-chain evidence verifier.
- **No end-to-end Python artifact workflow.** The library consumes normalized in-memory mappings and supplied digest values; there is no file intake/hash/assessment command. The CLI is informational.
- **Live demo acceptance needs run-specific proof.** A deployment record is not equivalent to a green production-URL smoke test. PR #52 and the deployment-triggered smoke workflow must provide that evidence.

### Medium impact

- **Different runtime coverage.** Python and browser implementations are separate; Python supports a broader evidence subset. Shared contracts and fixtures reduce drift but do not prove semantic parity for all inputs.
- **Narrow policy language.** A closed rule vocabulary is safer and easier to reason about, but limits complex organizational policy expression.
- **No vulnerability intelligence.** SupplyLens does not replace Syft/Grype or a vulnerability-management platform.
- **No operational service.** No API, hosted backend, database, registry integration, batch assessment service or remote trust-material retrieval exists.
- **No committed visual proof identified.** The implemented architecture documentation records that verifiable screenshots/demo GIFs are not currently committed. Add real captures only after a reproducible browser capture of the deployed interface exists.

### Governance and release maturity

The MIT license and contributor/security documentation are present. However, the security policy itself correctly notes that private vulnerability reporting depends on repository settings and is not guaranteed to be enabled. A tagged release, compatibility policy and published support matrix would improve adoption readiness.

## Critical review fix in this PR

The review found a domain-integrity defect: the Python `Digest` value object accepted any non-empty hexadecimal string for SHA-256. A malformed digest could therefore enter normalized domain objects and participate in correlation despite not being a valid SHA-256 representation.

The existing PR #53 change addresses this at the domain boundary:

- SHA-256 (including the `SHA-256` spelling) must be exactly 64 hexadecimal characters.
- Generic hexadecimal validation and algorithm normalization remain intact.
- Regression cases cover too-short and too-long SHA-256 values.
- The duplicate-algorithm domain test now uses valid-length SHA-256 values, so it continues testing the intended invariant rather than failing earlier on malformed input.

The implementation and tests are in `packages/supplylens/src/supplylens/domain/digest.py` and `packages/supplylens/tests/test_domain.py`.

This fix is intentionally narrow. No unsupported product capability was added to disguise the larger roadmap gaps.

## Prioritized roadmap

### P0 — prove the current product works as published

1. Obtain a green full application CI run for the review PR head, including `npm run check`.
2. Obtain a green Playwright/axe/responsive browser job for the same PR head.
3. Confirm the GitHub Pages deployment and production-URL smoke journey are green for the intended published revision; retain run/deployment identifiers in the issue/PR record.
4. Keep the playground's real-versus-simulated boundary visible in UI and exported reports.

### P1 — close the largest product capability gap

1. Select and document a maintained Sigstore verification integration and a narrowly defined supported bundle profile through an ADR.
2. Implement native verification with explicit identity, issuer and trust-root configuration; fail closed on missing trust material and verifier errors.
3. Add offline fixtures for valid, invalid, wrong-identity, wrong-issuer, expired/untrusted and unsupported bundles; do not rely on live transparency services in unit tests.
4. Expose verification results as a separate report dimension; never conflate signature validity with truth of the signed claim or software safety.

### P1 — make native assessment end-to-end

1. Add a bounded artifact-file intake boundary and compute digest from actual bytes.
2. Add a real CLI assessment command with documented input contracts, exit codes, diagnostics and canonical report output.
3. Test path traversal, oversized inputs, malformed files, deterministic output and failure/cleanup behavior.
4. Preserve offline-by-default behavior and explicit network opt-in for any future trust/log retrieval.

### P2 — improve contract confidence and adoption

1. Expand cross-runtime conformance tests for shared schemas, status semantics, supported evidence fixtures and policy edge cases.
2. Publish an exact standards/version/feature support matrix, including unsupported extensions and algorithm constraints.
3. Add real screenshots and a short demo recording only after capturing the deployed app through a reproducible browser workflow.
4. Establish a tagged release and compatibility/versioning policy; confirm repository private vulnerability reporting settings.

## Final verdict

**Portfolio value: strong, with an important scope qualification.** SupplyLens demonstrates sound software engineering and a relevant security-domain problem. The strongest portfolio story is the combination of explicit trust semantics, deterministic evidence correlation, explainable policy outcomes, Python domain design and real browser-side computation.

**Product completeness: partial.** The project is a useful evidence-analysis foundation and demonstrator, not yet a full native supply-chain verifier or production release gate. The missing native Sigstore verification and artifact-file CLI workflow are material, not cosmetic, limitations.

**Acceptance status for Issue #15:** this review document and the focused SHA-256 regression fix are prepared in the existing PR. Full CI and live Pages smoke acceptance remain run-specific checks and must not be marked complete without green evidence. No pull request is merged as part of this issue.
