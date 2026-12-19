# SupplyLens — Non-functional Requirements and CI Acceptance Gates

**Status:** Proposed non-functional and release-acceptance targets; not a declaration of implemented coverage  
**Applies to:** Current Python library and browser playground, plus explicitly marked future native CLI/API capabilities  
**Product:** SupplyLens — Open-Source Software Supply Chain Evidence Analyzer  
**Related documents:** [Product specification](PRODUCT_SPEC.md), [architecture](ARCHITECTURE.md), [demo boundary](DEMO_PLAYGROUND.md), [security and reliability](SECURITY_RELIABILITY.md), [implementation roadmap](ROADMAP.md)

This document turns the target architecture and roadmap into measurable acceptance requirements. **The requirements and numeric targets below are not evidence that the corresponding capability, limit or test exists today.** Current implementation facts are documented in [implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [security and reliability](SECURITY_RELIABILITY.md) and [development guide](DEVELOPMENT.md). A requirement is satisfied only when the named automated test or CI check exists and passes.

## 1. Requirement levels and status semantics

- **MUST**: release-blocking requirement.
- **SHOULD**: expected for the MVP; any exception must be documented with a reason and follow-up issue.
- **MAY**: optional or deferred capability.

The implementation must preserve these independent outcomes: `verified`, `passed`, `failed`, `missing`, `unknown`, `unsupported`, `error` and `not_applicable`. Parsing success, digest binding, cryptographic authenticity and policy compliance are separate dimensions. A policy pass must never be serialized as proof that software is safe.

## 2. Measurable non-functional requirements

The numeric native-input, streaming, storage, scale and API limits in this section are future acceptance targets. They must not be presented as enforced runtime limits until a native file-assessment path and its boundary tests exist. The current browser limits are separately recorded in [security and reliability](SECURITY_RELIABILITY.md) and [playground execution boundary](DEMO_PLAYGROUND.md).

| ID | Area | Requirement / target | Verification |
|---|---|---|---|
| NFR-001 | Determinism | Same normalized inputs, policy, trust configuration and tool/schema versions produce byte-identical canonical assessment JSON in 100 repeated runs. Volatile timestamps/run IDs are excluded from canonical payload. | Repeat-run golden test |
| NFR-002 | Digest correctness | SHA-256 output matches all committed NIST/RFC-compatible known-answer fixtures; zero mismatches across empty, short, multi-chunk and binary inputs. | Unit tests against fixed vectors |
| NFR-003 | Streaming memory | Future native file hashing should support inputs up to a proposed 100 MiB limit, use a fixed read chunk (maximum 1 MiB) and avoid buffering the entire file. | Instrumented stream test; optional memory benchmark |
| NFR-004 | Artifact limits | Future native file intake should reject artifacts above a proposed 100 MiB limit. The current browser engine rejects artifact inputs above its implemented 10 MiB limit. Boundary tests are required for each implemented intake path. | Limit tests at limit and limit + 1 byte |
| NFR-005 | Evidence limits | Future native evidence intake target: 10 MiB per document, 50 MiB aggregate, 20 documents, JSON depth 64 and JSON string length 1 MiB. The current browser limits are different and are listed in the security guide. | Boundary and adversarial input tests |
| NFR-006 | Domain scale | Future parser/engine scale targets: reject SBOMs above 100,000 components, provenance above 10,000 subjects/materials and policies above 500 rules. | Adapter/schema boundary tests |
| NFR-007 | Availability / bounded work | Future native service target: one assessment has a 60-second default wall-clock budget; a future local API defaults to at most 2 concurrent assessments. Limit exhaustion yields a structured result/error, never a partial success. | Timeout and concurrency tests |
| NFR-008 | Temporary storage | Future native file-processing target: temporary data for one assessment is capped at 250 MiB and cleaned on success, failure and cancellation. | Filesystem quota/cleanup tests |
| NFR-009 | Error isolation | A malformed optional evidence document does not erase findings from independent valid documents; process-level crashes are not acceptable for malformed fixtures. | Multi-document negative integration tests |
| NFR-010 | Parser safety | No supplied artifact, evidence or policy is executed. Parsers enforce input limits and reject invalid encoding, excessive nesting and unsupported formats without uncaught exceptions. | Negative/property/fuzz tests |
| NFR-011 | Trust safety | Missing trust roots, unsupported signature profile, identity mismatch, issuer mismatch, invalid signature or incomplete required verification cannot result in `verified`. | Fail-closed verifier tests |
| NFR-012 | Network privacy | Core native assessment, CLI and browser demo perform no implicit network requests. Network-enabled trust retrieval, if implemented later, must be opt-in, bounded and recorded. | Network-denial tests / browser request interception |
| NFR-013 | Data privacy | Artifact bytes, evidence contents, secrets and absolute local paths are absent from ordinary logs. No telemetry or upload is performed by default. | Captured-log redaction tests; browser network assertions |
| NFR-014 | API safety | Local API binds to loopback by default, rejects untrusted origins, does not expose arbitrary server filesystem paths and enforces the same intake limits as the CLI. | API integration and origin/path tests |
| NFR-015 | Report compatibility | Every report validates against its declared JSON Schema version; schema changes require versioning and fixture updates. | JSON Schema contract tests |
| NFR-016 | CLI stability | Exit codes are stable and documented for pass, policy failure, invalid input/configuration and operational error. | CLI subprocess contract tests |
| NFR-017 | CLI/API parity | Equivalent native inputs through CLI and API produce byte-identical canonical assessment payloads. | Cross-entrypoint contract test |
| NFR-018 | Browser truthfulness | Every browser report declares browser/demo execution mode and marks native-only cryptographic checks as not checked/simulated/unsupported; it must never emit a native `verified` signature result. | Browser E2E and report-schema assertions |
| NFR-019 | No-credential usability | Main Pages journey (select/edit artifact, provide evidence, evaluate policy, export JSON) succeeds with no account, API key or backend. | Clean-browser E2E with backend/network blocked |
| NFR-020 | Offline behavior | After the application has loaded, the supported browser assessment and report export complete with network disabled; no offline-first reload or persistent-cache guarantee is implied. | Playwright offline test |
| NFR-021 | Accessibility | Core journey is keyboard operable; all controls have accessible names; focus is visible; automated axe scan has zero critical/serious violations on core views. | axe plus keyboard E2E |
| NFR-022 | Responsive UI | Core playground remains usable at 320 CSS px viewport width without horizontal page overflow. | Playwright viewport assertion |
| NFR-023 | Build reproducibility | CI installs from committed dependency lockfiles and runs the same documented commands as a clean developer checkout. | CI clean install/build |
| NFR-024 | Documentation | Supported format versions, limitations, trust assumptions, input limits, error/status semantics and execution boundary are documented. | Required-section/document-link checks |
| NFR-025 | Fixture performance | On a documented reference CI runner, at least 99% of repeated small-fixture assessments complete within 5 seconds for a 10 MiB artifact and three small evidence files. Do not enforce a hard threshold until 10 stable baseline runs exist. | Benchmark trend job; promote to blocking threshold after baseline is established |

Performance targets are intentionally expressed as bounded behavior and deterministic budgets first. Throughput claims (for example, SBOM components/second) MUST NOT be published until measured against a committed representative fixture on a documented CI runner. The initial benchmark job SHOULD report trends without a brittle hard-fail threshold; a regression threshold can be introduced after at least 10 stable baseline runs.

## 3. Test architecture and required suites

Use a layered test strategy. Tests must exercise public contracts and adversarial inputs, not only private helper functions.

| Suite | Scope | Required content | Blocks |
|---|---|---|---|
| Unit | Domain, digest, normalization, policy | Digest vectors; normalization; all status values; policy truth tables; canonical serialization | Every PR |
| Contract | JSON report, policy schema, API request/response, CLI exit codes | Valid and invalid schema fixtures; backward-compatibility fixtures; structured errors | Every PR |
| Adapter integration | SPDX, CycloneDX, in-toto/SLSA, Sigstore | Versioned positive/negative fixture corpus; unsupported constructs explicit | Every PR |
| Security negative | Parsers, paths, limits, trust configuration, output escaping | Malformed JSON/UTF-8, deep nesting, oversized values, traversal, malicious strings, identity/issuer mismatch | Every PR |
| Property/fuzz | Input normalization and parser boundaries | Hypothesis properties; bounded fuzz corpus for parser adapters; no uncaught exceptions or hangs | Every PR (bounded corpus); scheduled extended run |
| Cross-entrypoint | Python API, CLI and optional HTTP API | Same inputs/config produce same canonical report; errors map consistently | Every PR |
| Browser E2E | Pages playground | Visitor-controlled bytes/evidence/policy; changed bytes alter digest; wrong subject fails binding; JSON export correct | Every PR |
| Offline/accessibility | Static demo | Assessment and report export after initial asset load with network disabled; keyboard journey; axe scan at six viewports; responsive width; desktop/mobile screenshots uploaded as CI artifacts | Every PR |
| Build/docs | Package, docs and Pages | Install, type/lint, build; Playwright serves a production build under `/supplylens-preview/` and asserts all entry/style assets use that prefix; Pages workflow builds with the base path reported by `actions/configure-pages` and uploads the static artifact | Every PR / deploy on main |

### Required fixture taxonomy

For each evidence adapter, commit fixtures in clearly named groups:

- `valid/`: supported and semantically valid examples.
- `invalid/`: malformed encoding/JSON, schema violations and invalid field types.
- `mismatch/`: valid evidence bound to a different artifact digest.
- `missing/`: required subject/digest/identity material absent.
- `unsupported/`: unknown version, predicate, algorithm or extension.
- `adversarial/`: deeply nested JSON, oversized strings/collections, duplicate identifiers, path traversal strings and UI injection payloads.

Fixtures must be synthetic or otherwise redistributable, contain no credentials or private artifacts, and state their source/license when copied from external projects.

## 4. Digest and artifact-integrity acceptance criteria

The digest implementation MUST satisfy all of the following:

1. SHA-256 is computed from the exact selected artifact bytes, not its filename, metadata or a claimed digest.
2. Known-answer vectors include empty input, ASCII input, binary input and content spanning multiple read chunks.
3. Chunk boundaries do not change the result; tests include sizes immediately below, at and above the configured chunk size.
4. Digest parser accepts only the documented algorithm and exact hexadecimal length; normalization is deterministic and case handling is explicit.
5. Malformed hex, wrong digest length and unsupported algorithm produce distinct structured errors/statuses.
6. Evidence subject matching compares normalized algorithm/value pairs. A matching filename or package name cannot override a digest mismatch.
7. If artifact bytes are absent and a caller-supplied digest is used, report provenance marks it as caller-supplied and policy cannot describe it as recomputed.
8. Browser Web Crypto and native implementation pass the same shared known-answer fixture set.

**CI implementation:** run native known-answer/unit tests and browser tests against a shared JSON vector file. Include a mutation test or explicit negative assertion proving that changing one artifact byte changes the digest and invalidates a previously matching subject digest.

## 5. Deterministic report and policy acceptance criteria

Canonical report generation MUST:

- sort evidence, checks, findings, policy rules and references by documented stable keys;
- use normalized digest representation and stable enum/error identifiers;
- serialize numbers/strings consistently and reject NaN/Infinity;
- avoid environment-specific absolute paths and nondeterministic object iteration;
- exclude wall-clock timestamps, random IDs and host details from the canonical assessment payload, or place them in a clearly separated non-canonical metadata envelope;
- include schema version, tool version, policy identity/version and execution mode;
- preserve the distinction between absent, null, empty and unsupported fields where the contract requires it.

Required tests:

1. Serialize the same model 100 times and compare bytes.
2. Shuffle input evidence order and verify canonical assessment output remains byte-identical where order is semantically irrelevant.
3. Run equivalent CLI/API assessments and compare canonical payloads.
4. Validate every golden report against the versioned JSON Schema.
5. Verify policy results are stable for a fixed normalized finding set and policy version.
6. Assert every evaluated rule includes a stable rule ID, status and non-empty explanation.
7. Assert `missing`, `unknown`, `unsupported` and `error` never silently become `passed`.

## 6. Contract acceptance criteria

### JSON report contract

- Every successful assessment conforms to the declared schema.
- Error responses conform to a separate versioned error schema with stable `code`, safe `message` and optional bounded `details`.
- Unknown fields are handled according to the schema's explicit compatibility policy; no permissive coercion of security-relevant values.
- Golden fixtures cover every status and at least one multi-evidence assessment.
- A breaking change to required fields, status semantics or digest representation increments the report major/schema version.

### Policy contract

- Policy documents are declarative data; no Python, JavaScript, shell, templates or dynamic expression evaluation.
- Unknown rule types are rejected or marked unsupported, never ignored as a pass.
- Duplicate rule IDs are rejected.
- Policy schema has explicit version and bounded rule count.
- Every rule result contains rule ID, status, explanation and evidence references.

### CLI contract

- `--help` and documented subcommands are smoke-tested.
- Stable exit codes distinguish policy failure from malformed input and operational error.
- JSON output is schema-valid and written to the selected output stream/file without contaminating it with progress logs.
- Equivalent CLI and application-service inputs produce identical canonical reports.

### Local API contract (if implemented)

- Request/response/error models are validated against versioned schemas.
- HTTP status mapping is stable and documented.
- File/count/aggregate limits are enforced during streaming, not solely from headers.
- API cannot read arbitrary server paths supplied by a remote caller.
- Origin/CORS and loopback protections have explicit negative tests.

## 7. Parser and evidence-adapter security acceptance criteria

For every parser/adapter release:

1. Positive fixtures prove only documented format versions and fields are normalized.
2. Invalid UTF-8, malformed JSON, wrong field types, missing required fields and unsupported versions produce structured outcomes.
3. Depth, string, collection, file and aggregate limits are tested at boundary and boundary + 1.
4. Duplicate IDs/references and ambiguous subject structures are rejected or reported as ambiguous; never silently select a favorable interpretation.
5. Parser exceptions are caught at the adapter boundary and mapped to stable errors without swallowing process-control exceptions.
6. Parsing one bad evidence document does not discard independent valid evidence.
7. Fuzz/property tests have fixed time/memory budgets and fail on crashes, hangs or unbounded allocation.
8. Untrusted text is rendered as text; HTML/script-like fixture values cannot execute in the browser.
9. No parser follows remote URLs or resolves external references implicitly.
10. A dependency update reruns the complete positive, negative and adversarial corpus.

For filesystem-backed inputs, canonical path resolution MUST prevent path traversal and symlink escape outside the explicitly selected workspace. The first MVP does not extract archives; archive-specific defenses become mandatory before archive inspection is implemented.

## 8. Cryptographic verification and trust acceptance criteria

- Use established, maintained Sigstore verification libraries; no custom certificate-chain or signature primitive implementation.
- Trust configuration is explicit and validated. Identity and issuer constraints cannot default to broad wildcard acceptance.
- A signature is checked against the exact artifact/payload subject, independently of parsed identity strings.
- Tests cover valid signature, invalid/tampered signature, wrong subject, wrong identity, wrong issuer, missing trust roots, expired/not-yet-valid certificate where relevant, unsupported profile and unavailable required transparency/trust data.
- Any required verification step that cannot complete yields failed/unknown/error according to the documented semantics, never `verified`.
- Verification reports identify the trust profile/configuration and verifier/library version without exposing private keys or secrets.
- Browser demo reports cannot produce native cryptographic verification results.

## 9. CI pipeline contract

The implementation CI MUST expose separate named jobs (or clearly named steps) for:

1. Python formatting, lint and static/type checks.
2. Python unit and digest-vector tests.
3. Report/policy/API contract tests.
4. Evidence adapter positive and negative integration tests.
5. Security/resource-limit tests.
6. Determinism and cross-entrypoint tests.
7. Browser unit/E2E tests, including no-backend/no-credentials behavior.
8. Offline and accessibility checks.
9. Frontend type/lint/build checks.
10. Documentation completeness, Markdown lint, link checks and Mermaid syntax/render validation.
11. Dependency vulnerability/license checks where tooling and ecosystem support permit.

All required jobs MUST run on pull requests and block merge. Extended fuzzing and benchmark trend jobs MAY run on a schedule, but a small deterministic adversarial corpus must run on every PR.

CI must use pinned or lockfile-resolved dependencies, least-privilege GitHub Actions permissions, no production secrets for test workflows and explicit timeouts. Upload only sanitized diagnostic artifacts; never upload user artifacts or evidence from real assessments.

## 10. Roadmap milestone acceptance mapping

| Roadmap milestone | Mandatory acceptance evidence |
|---|---|
| M0 Foundations | Package clean install; domain validation; report/policy schema contracts; deterministic canonical JSON; all status values covered |
| M1 Artifact integrity | Known-answer SHA-256 vectors; chunked-stream tests; malformed digest tests; subject match/mismatch/missing tests; caller-supplied digest provenance |
| M2 SBOM parsers | SPDX and CycloneDX supported-version positive/negative fixtures; malformed/unsupported/oversized/deep JSON tests; duplicate and missing subject handling |
| M3 Provenance | in-toto/SLSA positive, wrong-subject, missing-subject, unsupported-predicate and malformed-envelope fixtures; claims remain untrusted absent crypto verification |
| M4 Sigstore | Valid/tampered signature; identity/issuer/subject mismatch; absent trust roots; unavailable transparency data; fail-closed tests |
| M5 Policy engine | Rule truth tables; all status combinations; deterministic outcomes; explanations; unknown rules and duplicate IDs rejected |
| M6 CLI/API | CLI exit-code/output contract; JSON schema; API request/response/error contracts; limits/origin/path tests; CLI/API canonical parity |
| M7 Pages demo | Visitor input mutation changes SHA-256; evidence mismatch affects policy; export demo report with browser execution metadata; no external application requests; offline interaction, accessibility and responsive E2E; screenshot artifacts |
| M8 Hardening/release | Full required CI matrix green; extended fuzz corpus; dependency/security checks; reproducible clean build; deployed Pages smoke test |

## 11. Verified command interface

Run commands from the repository root unless noted. These commands were checked against the current root `package.json`, `pyproject.toml`, `uv.lock` and workflow files.

### Local quality gate

```bash
npm ci
uv sync --locked --all-groups
npm run check
```

The root `npm run check` script runs formatting checks, lint, type checks, Vitest/pytest and the web/Python distribution builds. It does not include Markdown validation, Mermaid validation, external link checking or Playwright E2E. Those documentation and browser checks run as separate GitHub Actions jobs/workflows.

### Python package

```bash
uv run ruff format --check packages/supplylens
uv run ruff check packages/supplylens
uv run mypy
uv run pytest
uv run supplylens --help
uv build
```

The test root is `packages/supplylens/tests`, as configured in `pyproject.toml`. The current CLI supports help, version and `info`; there is no assessment subcommand.

### Browser E2E (separate CI job)

```bash
npm ci
npm install --no-save --package-lock=false @playwright/test@1.57.0 @axe-core/playwright@4.10.2
npx playwright install --with-deps chromium
npx playwright test --config apps/web/playwright.config.ts
```

There is no `npm run test:e2e` script. The Playwright command is the command used by `.github/workflows/ci.yml`; it is separate from `npm run check`.

### Documentation and built-site validation

```bash
python scripts/validate_docs.py
npx --yes markdownlint-cli2@0.18.1
npm install --no-save --package-lock=false mermaid@12.4.1 jsdom@26.1.0 dompurify@3.3.1
node scripts/validate_mermaid.mjs
VITE_BASE_PATH=/supplylens-preview/ npm run build:web
python scripts/validate_site.py --base-path /supplylens-preview/
```

The Markdown linter reads `.markdownlint-cli2.jsonc` for its maintained-documentation file scope and rule configuration. The Mermaid packages are installed transiently by the documentation workflow and are not part of the root lockfile. The site validator requires the matching production build first. External documentation links are checked by the Lychee GitHub Actions steps in `.github/workflows/docs-validation.yml` and `.github/workflows/ci.yml`; those network checks are not exposed as root npm scripts or required for an offline local run.

The commands above reflect the current workflow. Future acceptance requirements for an API, native file verifier, extended parser suites or other not-yet-implemented components remain design targets and must be added to CI only when those components are implemented.

## 12. Release acceptance checklist

An MVP release candidate is accepted only when:

- [ ] Every MUST NFR has an automated test or CI check.
- [ ] All roadmap milestone acceptance evidence is present.
- [ ] Native SHA-256 and evidence subject binding pass known-answer and negative tests.
- [ ] Canonical reports are deterministic and schema-valid.
- [ ] Parsers pass the committed malformed, oversized, unsupported and adversarial corpus.
- [ ] Native cryptographic verification fails closed under all negative trust scenarios.
- [ ] CLI/API contracts and parity tests pass (API criteria apply if API is implemented).
- [ ] Pages demo performs real bounded browser computation and reports its reduced capability accurately.
- [ ] No-credentials and offline demo journeys pass.
- [ ] Accessibility and responsive checks pass.
- [ ] Documentation and supported-format matrix match actual tested behavior.
- [ ] No secrets, private evidence or artifact bytes are present in logs, fixtures or CI artifacts.

*These requirements define future implementation acceptance. They do not assert that the tests, application code or CI jobs already exist.*

## 13. Bootstrap quality commands

The current repository implements a blocking baseline for the Python package and browser workspace. From the repository root, `npm run check` executes:

1. Prettier format verification for frontend source/configuration and Ruff format verification for the Python package.
2. ESLint (TypeScript and React Hooks rules) and Ruff linting.
3. TypeScript strict type checking and strict mypy checking of the Python package source.
4. Vitest frontend unit/render smoke tests and pytest Python package/CLI tests.
5. A production Vite build and Python wheel/source-distribution build.

The individual commands are documented in [frontend development](FRONTEND_DEVELOPMENT.md) and [Python development](PYTHON_DEVELOPMENT.md). The current workflow wiring is in `.github/workflows/ci.yml` and `.github/workflows/docs-validation.yml`. The baseline does not claim that every broader contract, adapter, security, fuzz, offline or full-workspace E2E gate in this document has been implemented.

## 14. Current test coverage inventory and integration gaps

**Snapshot:** 2026-12-19, post-integration audit for issue #10 on the `main` tree at `1d91a219eaa859ac4f23f7a777dce102027912a7` (PR #26 integrated, "SupplyLens application CI" run `50531197118` green on that commit). The audit read every test file, the root `package.json` scripts and `.github/workflows/ci.yml`; it does not reuse the pre-integration inventory from PR #42 as evidence. This section is not a claim that every broader requirement above is implemented.

### Test suites and the CI jobs that run them

| Suite | Files | Command / CI job (every pull request) |
|---|---|---|
| Python domain, adapters, policy, reports, CLI, Sigstore | `packages/supplylens/tests/test_*.py` | `uv run pytest` via `npm run check` in the application quality job |
| Browser engine unit/contract | `apps/web/src/features/playground/engine.test.ts`, `scenarios.test.ts`, `scenario-configuration.test.ts`, `report-contract.test.ts` | `npm run test:web` (Vitest) via `npm run check` |
| Frontend render/configuration | `apps/web/src/App.test.tsx`, `apps/web/src/app-config.test.ts` | Vitest via `npm run check` |
| Browser journeys | `apps/web/e2e/homepage.spec.ts`, `playground.spec.ts`, `accessibility.spec.ts`, `layout.spec.ts` | `npx playwright test --config apps/web/playwright.config.ts` in the job `Product homepage browser, accessibility and responsive tests`; failure screenshots/traces uploaded as `homepage-browser-evidence` |
| Published site smoke | `apps/web/e2e/published-pages.spec.ts` | `playwright.pages.config.ts` in `.github/workflows/pages-smoke.yml` (deployed site, not a PR gate) |

### Boundary-to-test matrix

"Added" marks tests introduced by the issue #10 audit because no existing test asserted the behavior. Every other row was already covered on the audited commit and received no duplicate test.

| Boundary | Existing coverage | Added for issue #10 |
|---|---|---|
| Artifact text bytes → SHA-256 → displayed digest and report subject | `engine.test.ts` (known answer, changed bytes); `playground.spec.ts` "visitor can assess…" (UI digest changes, downloaded report digest) | — |
| Local artifact **file** → SHA-256 → digest; artifact name taken from the file; removing the file falls back to the text bytes | None: file selection and its state handling live only in `PlaygroundWorkspace.tsx` | `playground.spec.ts` "local artifact files drive the digest…" (non-UTF-8 file, digest equals Node SHA-256, remove file) |
| Artifact file size limit (exactly 10 MiB accepted, 10 MiB + 1 byte rejected, no stale report or download) | Engine/parser limits only (`engine.test.ts`, `scenario-configuration.test.ts`); the UI file-size check was untested | Same test, at-limit and limit + 1 file selection |
| Evidence edits → subject binding → findings and policy | `playground.spec.ts` (digest-mismatch scenario, editing the artifact after loading evidence fails bindings); `scenarios.test.ts`; `engine.test.ts` | — |
| Policy edits → per-rule results and report policy | `engine.test.ts`, shared parity vectors; the browser journey edited the policy but asserted only that an assessment ran | Extended "visitor can assess…": one rendered rule row and the downloaded report carries the edited policy id and rule list |
| Rejected input clears the stale report (no rule rows, raw report or report download) | `playground.spec.ts` asserted the alert text for malformed JSON only | `playground.spec.ts` "rejected policy and artifact input clears the stale report…" (duplicate rule IDs, empty artifact name) |
| Reset to defaults restores artifact, evidence and policy | Only "Assessment updated" was asserted after reset | Same test: default artifact name, empty evidence, default policy, four rule rows, outcome `missing` |
| Deterministic replay, ordered trace, showcase outcomes | `playground.spec.ts` "visitor journey exposes ordered transitions…"; `scenarios.test.ts` trace tests; `engine.test.ts` deterministic report | — |
| Report serialization/download: filename, `browser_demo`, `not_performed`, digest | `playground.spec.ts` (download parsed back); offline download | — |
| Browser report conforms to `contracts/json-schema/assessment-report-v1.schema.json` (NFR-015) | Python reports only (`test_reporting.py`, `test_contracts.py`); browser reports were never checked against the schema | `report-contract.test.ts`: every showcase scenario plus malformed/unsupported evidence validates; the validator rejects `performed` crypto in browser mode, unknown properties and an empty digest list, and fails on any schema keyword it does not implement |
| Scenario JSON format: allowlist, versions, unknown keys, limits, Base64, round-trip into the engine | `scenario-configuration.test.ts` (exact limits and limit + 1 included) | — |
| Scenario export from the UI: file name, top-level keys, no report/share URL | `playground.spec.ts` "scenario sharing stays file-based…" | — |
| Successful scenario **import** in the UI restores the workspace (including a Base64 binary artifact) and reproduces the same report | None: only rejected imports were tested in the browser | "local artifact files drive the digest…": export, reset, import, identical raw report |
| Atomic import failure leaves the workspace unchanged | `playground.spec.ts` (unsupported schema version, keyboard-opened chooser) | Extended the same test with a non-UTF-8 file, which is rejected by the UI decoder before parsing |
| Evidence/policy negative paths and limits (malformed, unsupported, duplicate IDs, sizes, counts, rule limits) | `engine.test.ts`, `scenario-configuration.test.ts`, `scenarios.test.ts`; malformed JSON in `playground.spec.ts` | — |
| No network, offline operation, Pages base path | `playground.spec.ts` (request interception, offline, asset paths) | — |
| Accessibility and responsive workspace (axe, overflow at six viewports, keyboard activation, visible focus) | `accessibility.spec.ts`, `homepage.spec.ts` | — |
| Focus indicator contrast (3:1), form-control boundary contrast (WCAG 1.4.11) and `prefers-reduced-motion` | `accessibility.spec.ts` (issue #49) | — |
| Workbench layout and result-state geometry (columns, ordering, containment) at six viewports | `layout.spec.ts` (issue #50) | — |

### Intentionally uncovered behavior

- The UI check for a scenario file above 32 MiB duplicates the byte limit already tested by `scenario-configuration.test.ts`; generating a 32 MiB browser fixture adds runtime without a new contract.
- The evidence-count limit (100 documents) cannot be reached through the UI, which submits at most one SBOM and one provenance document; it is covered by `engine.test.ts`.
- The Web Crypto failure message needs a browser without `crypto.subtle`; it is not reproducible in the supported Playwright configuration.
- The signature demonstration controls are illustrative UI state; only their "simulated · not verified" labelling is asserted.

### Acceptance and evidence recording

For each item above, record the test path, command/workflow job, and passing run for the exact integrated `main` commit. A test file existing on a feature branch, a successful run against a different SHA, or a passing homepage smoke test is insufficient evidence. Use `npm run check` for the full local gate and the repository Playwright command/configuration for browser journeys. Update this inventory when the test layout or workflow names change.
