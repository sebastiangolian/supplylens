# SupplyLens — Final Product Review

**Review date:** 2026-12-18; re-reviewed 2026-12-19 on the integrated `main` (`48b66fc`) and the live site  
**Scope:** Issue #15 — senior-level product review and critical portfolio gaps  
**Review basis:** repository source, checked-in tests, product/architecture/security documentation, GitHub Actions configuration, and the deployment evidence recorded during this review sequence.  
**Status:** Evidence-based assessment; not a claim that every planned capability is complete. The acceptance evidence for issue #15 (integrated playground, green CI, verified live site) is recorded in [Re-review on the integrated main](#re-review-on-the-integrated-main-2026-12-19).

## Executive assessment

SupplyLens is a credible, technically substantive portfolio project in the narrower category of **software supply-chain evidence correlation and explainable policy assessment**. Its strongest implemented value is not generating SBOMs, discovering vulnerabilities, signing artifacts, or proving that software is safe. It is making a bounded set of supplied evidence easier to inspect: normalizing supported evidence, comparing artifact-subject digest claims, preserving missing/unknown/unsupported outcomes, applying deterministic declarative rules, and explaining the resulting assessment.

The repository demonstrates meaningful engineering depth: immutable Python domain types, explicit application processing states, format adapters, a constrained policy evaluator, versioned report contracts, a separate browser execution engine, regression tests, CI quality gates, and unusually explicit trust-boundary documentation.

**The product is not yet a complete end-to-end native supply-chain verifier.** The Python package processes normalized in-memory data and supplied digest values; it does not read and hash artifact files. The CLI is informational rather than an assessment CLI. There is no local or hosted API. Native Sigstore verification exists only as an opt-in Python library entry point (`supplylens[sigstore]`) for message-signature bundles with an explicitly configured trusted root, signer identity and issuer ([ADR 0007](adr/0007-native-sigstore-verifier.md)); it is not wired into the pipeline or a CLI. The browser playground does perform real local hashing and representative evidence/policy analysis, but its cryptographic signature controls are illustrative only.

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
| Is accessibility demonstrated? | **Yes, for the tested behaviours.** | Playwright axe, keyboard, focus-visibility (3:1), form-control contrast, reduced-motion, layout-geometry and responsive checks run in CI and were green for `48b66fc` (application CI run 50534381050). They found and fixed real contrast and layout defects (PRs #61, #62). Automated checks are not a full manual accessibility audit. |
| Is documentation honest? | **Strong.** | Implemented architecture, playground boundary, API contracts and security docs explicitly distinguish implemented behavior from target architecture. This review preserves those distinctions. |
| Is it open-source ready? | **Good foundation.** | MIT license, CONTRIBUTING.md, SECURITY.md, AGENTS.md, pinned dependencies, CI and a documented development workflow are present. Release/versioning and an operational vulnerability-reporting contact remain governance considerations. |
| Is it production-ready for release enforcement? | **No.** | The native Sigstore verifier is opt-in and narrow (message-signature bundles only, not wired into the pipeline); there is no artifact-file assessment pipeline, operational assessment CLI/API or end-to-end native trust workflow. |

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

The browser exposes one SBOM input (SPDX 2.3 or CycloneDX 1.5/1.6 subset) and one in-toto/SLSA provenance input. Browser format coverage is narrower than Python coverage.

### Explicitly unimplemented capabilities

The following must not be represented as available product features:

- Sigstore verification in the browser, in the assessment pipeline or from a CLI (the opt-in Python verifier is a separate library call).
- Verification of DSSE/in-toto attestation bundles, bundle v0.1 and log-entry kinds other than `hashedrekord`.
- Use of the production Sigstore trust root by default or any online trust-root update.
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

The production-URL Playwright smoke journey (PR #52, fixed in #54) runs after every deployment from `main`. For `48b66fc` the full CI suite and the live smoke test are green; the run identifiers and retained desktop/mobile artifacts are listed in [Re-review on the integrated main](#re-review-on-the-integrated-main-2026-12-19) and in [PAGES_VERIFICATION.md](PAGES_VERIFICATION.md).

## Competitive position

SupplyLens operates in an established ecosystem. It should be positioned as a focused evidence-correlation and explanation layer that complements established tools, not as a replacement for them.

| Project / category | Primary strength | SupplyLens relationship and honest distinction |
|---|---|---|
| [Syft](https://github.com/anchore/syft) | SBOM generation across ecosystems | Complementary: SupplyLens consumes supported SBOM evidence; it is not an SBOM generator. |
| [Grype](https://github.com/anchore/grype) | Vulnerability matching against software inventories | Complementary: SupplyLens does not provide a vulnerability database or vulnerability scanner. |
| [Sigstore Cosign](https://github.com/sigstore/cosign) | Signing and verification workflows for container artifacts and related attestations | Not a substitute: SupplyLens only verifies a narrow message-signature bundle profile through sigstore-python, opt-in and offline. |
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

- **Native trust verification is narrow and not integrated.** The opt-in verifier authenticates message-signature bundles against a configured trusted root, identity and issuer, but attestation (DSSE) bundles are unsupported and verification is not part of the assessment pipeline, a CLI or the browser.
- **No end-to-end Python artifact workflow.** The library consumes normalized in-memory mappings and supplied digest values; there is no file intake/hash/assessment command. The CLI is informational.

### Medium impact

- **Different runtime coverage.** Python and browser implementations are separate; Python supports a broader evidence subset. Shared contracts and fixtures reduce drift but do not prove semantic parity for all inputs.
- **Narrow policy language.** A closed rule vocabulary is safer and easier to reason about, but limits complex organizational policy expression.
- **No vulnerability intelligence.** SupplyLens does not replace Syft/Grype or a vulnerability-management platform.
- **No operational service.** No API, hosted backend, database, registry integration, batch assessment service or remote trust-material retrieval exists.
- **No committed visual proof.** Desktop and mobile screenshots of the live site are produced by every smoke run (retained 30 days as workflow artifacts), but none are committed to the README yet.

### Governance and release maturity

The MIT license and contributor/security documentation are present. However, the security policy itself correctly notes that private vulnerability reporting depends on repository settings and is not guaranteed to be enabled. A tagged release, compatibility policy and published support matrix would improve adoption readiness.

## Critical fixes from the review

The review found a domain-integrity defect: the Python `Digest` value object accepted any non-empty hexadecimal string for SHA-256. A malformed digest could therefore enter normalized domain objects and participate in correlation despite not being a valid SHA-256 representation.

The existing PR #53 change addresses this at the domain boundary:

- SHA-256 (including the `SHA-256` spelling) must be exactly 64 hexadecimal characters.
- Generic hexadecimal validation and algorithm normalization remain intact.
- Regression cases cover too-short and too-long SHA-256 values.
- The duplicate-algorithm domain test now uses valid-length SHA-256 values, so it continues testing the intended invariant rather than failing earlier on malformed input.

The implementation and tests are in `packages/supplylens/src/supplylens/domain/digest.py` and `packages/supplylens/tests/test_domain.py`.

This fix is intentionally narrow. No unsupported product capability was added to disguise the larger roadmap gaps.

The re-review on the integrated `main` found and fixed further material defects, each with a regression test:

- **Inconsistent input limits** (PR #26): the scenario format accepted 25 MB artifacts that the engine rejected above 10 MiB, and the homepage repeated the wrong figure; the format now uses the engine's limits.
- **Hidden focus target** (PR #56): the scenario-import file input was in the tab order as a 1×1 px target.
- **Playground layout** (PR #61): the Policy & report panel sat alone below the execution trace; relationship-map labels broke mid-word.
- **Contrast** (PR #62): focus outlines (2.2–2.7:1) and form-control borders (1.2–1.3:1) were below WCAG non-text contrast; now at least 3:1.
- **Unreported browser-report contract gaps** (PR #59): browser reports are now validated against `contracts/json-schema/assessment-report-v1.schema.json`.
- **Live smoke test defects** (PRs #54, #57): the test used `window` outside the page, and failed runs uploaded no screenshots.

## Prioritized roadmap

### P0 — prove the current product works as published (done, 2026-12-19)

Full CI, the browser suites and the production-URL smoke journey are green for `48b66fc`, with run identifiers and retained artifacts recorded below. Keep the playground's real-versus-simulated boundary visible in UI and exported reports.

### P1 — extend native verification (first step done in #25)

1. Done: ADR 0007, opt-in sigstore-python verifier with explicit identity, issuer and trusted root, fail-closed behaviour, offline fixtures and negative tests, separate report dimension.
2. Next: support DSSE/in-toto attestation bundles, so provenance attestations can be authenticated, not only message signatures.
3. Next: call the verifier from the assessment pipeline and a CLI, keeping it opt-in and offline by default.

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

**Product completeness: partial.** The project is a useful evidence-analysis foundation and demonstrator, not yet a full native supply-chain verifier or production release gate. The narrow, unintegrated native verification and the missing artifact-file CLI workflow are material, not cosmetic, limitations.

**Acceptance status for Issue #15: met.** The playground is integrated on `main`, the follow-up issues (#5, #7, #10, #14, #24, #25, #27, #45, #49, #50) are closed, critical findings are fixed with tests, and full CI plus the live smoke test are green with retained evidence (below).

## Re-review on the integrated main (2026-12-19)

Reviewed revision: `main` at `48b66fc`, deployed to [https://sebastiangolian.github.io/supplylens/](https://sebastiangolian.github.io/supplylens/) (the repository was renamed from `test` to `supplylens` the same day).

| Evidence | Identifier | Result |
|---|---|---|
| GitHub Pages build, deploy and live smoke | run [50534381077](https://github.com/sebastiangolian/supplylens/actions/runs/50534381077) (jobs 155927828390, 155928005927, 155928142350) | success |
| Application CI (quality gate, browser, layout and accessibility suites) | run [50534381050](https://github.com/sebastiangolian/supplylens/actions/runs/50534381050) | success |
| Documentation validation | run [50534381061](https://github.com/sebastiangolian/supplylens/actions/runs/50534381061) | success |
| Secret scanning | run [50534381042](https://github.com/sebastiangolian/supplylens/actions/runs/50534381042) | success |
| Dependency vulnerability scan | run [50534381078](https://github.com/sebastiangolian/supplylens/actions/runs/50534381078) | success |
| Live-site browser artifacts | `published-pages-smoke-evidence-50534381077-1` (artifact ID 17328641133): desktop homepage and assessment screenshots, mobile homepage screenshot, browser diagnostics, HTML and JSON reports | 2 passed, 0 failed |
| Deployed site artifact | `github-pages` (artifact ID 17328850294) | deployed |

The desktop assessment screenshot shows the full journey on the live site: homepage sections, the playground with visitor-supplied artifact, evidence and policy, the inspection and policy/report panels in one row, the execution trace and the exported report. No repository settings or protections were changed, and every pull request was merged only after its required checks passed.
