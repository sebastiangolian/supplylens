# SupplyLens — Security, Reliability and Operations

**Status:** MVP security and reliability design  
**Related documents:** [Product specification](PRODUCT_SPEC.md), [Technical architecture](ARCHITECTURE.md), [Demo execution boundary](DEMO_PLAYGROUND.md)

## 1. Security objectives and principles

SupplyLens processes software artifacts and supply-chain evidence that may be malformed, misleading or malicious. The system must protect the host and the integrity of its assessment, while communicating uncertainty honestly.

Security objectives:

1. Never execute an artifact, evidence document, policy or embedded script as part of analysis.
2. Bind evidence to the exact artifact bytes using a digest computed by SupplyLens whenever those bytes are available.
3. Keep parsing, subject binding, cryptographic verification and policy evaluation as separate findings.
4. Require explicit trust configuration for native identity/signature verification.
5. Fail closed for trust decisions: missing or invalid trust material cannot produce a positive verification.
6. Bound CPU, memory, disk, file count and network activity for untrusted input.
7. Keep local artifacts, evidence and credentials private by default.
8. Make every limitation and unsupported feature visible in machine-readable and human-readable results.

SupplyLens is an evidence analyzer, not a malware scanner, vulnerability database, package sandbox or universal safety certification service.

## 2. Threat model

### Assets

- Artifact bytes and computed digests.
- SBOMs, provenance statements, signatures and bundles.
- Trust roots, identity/issuer constraints and local policy configuration.
- Assessment reports and their integrity.
- Host filesystem, CPU, memory and process availability.
- Local API boundary and browser demo inputs.
- User privacy, including package names, source paths and signer identities.

### Trust boundaries

- **Untrusted input boundary:** artifact files, JSON documents, archives if later supported, manifests, policy files and API requests.
- **Parser boundary:** third-party parsers and format-specific adapters.
- **Cryptographic boundary:** Sigstore libraries, trust roots, identity constraints and any explicitly enabled network trust services.
- **Local service boundary:** loopback API, browser origin and local filesystem.
- **Static demo boundary:** visitor-controlled browser inputs and bundled fixtures; no backend trust authority.
- **Output boundary:** reports, terminal output, logs, exported files and UI rendering.

### Threat scenarios and controls

| Threat | Example | Primary controls | Residual limitation |
|---|---|---|---|
| Parser exploitation | Malformed JSON or parser edge case triggers a library defect | Maintained libraries, strict parsing, dependency updates, fuzz/negative tests, process isolation where warranted | A parser vulnerability may still exist |
| Resource exhaustion | Huge file, deeply nested JSON, millions of components | Per-input and aggregate limits, timeouts, streaming, bounded concurrency | Limits may reject unusually large legitimate inputs |
| Path traversal | Manifest references files outside selected workspace | Canonical path resolution, reject traversal and symlink escapes, explicit workspace root | Filesystem races require careful implementation |
| Evidence substitution | Valid evidence refers to a different artifact | Compute artifact digest; bind every supported subject digest; show mismatch explicitly | Unsupported subject forms remain unknown/unsupported |
| Forged signer claim | JSON claims a trusted identity without a valid signature | Treat identity fields as untrusted claims until native crypto verification succeeds | Trust depends on configured roots and identity policy |
| Trust-policy confusion | Broad wildcard identity or implicit trust root | Explicit identity/issuer constraints, strict matching, visible trust profile, configuration validation | Misconfigured trust policy can still authorize the wrong signer |
| Signature replay / wrong subject | Valid signature is presented for a different artifact | Verify signed payload and subject digest binding independently | Only supported signed formats can be checked |
| Network downgrade | Online trust service unavailable and verifier silently accepts | Explicit network mode, required-check semantics, fail closed, record retrieval failures | Offline verification may be indeterminate if required data is absent |
| Local API abuse | Malicious website attempts requests to local API | Loopback binding, restrictive CORS, anti-CSRF/local-origin defense, no wildcard credentialed CORS | Browser/platform origin behavior must be tested |
| Secret leakage | Tokens or local paths appear in reports/logs | No signing keys required, redaction, no raw input logging, path minimization | User-selected report exports can still reveal chosen metadata |
| UI injection | SBOM component name contains HTML/script | Text-only rendering, escaping, no raw HTML, output encoding | UI framework defects remain possible |
| Supply-chain compromise | Dependency or build workflow compromised | Pin/audit dependencies, lockfiles, least-privilege CI, reproducible release process where feasible | Upstream compromise cannot be fully eliminated |
| Misleading assessment | Passing policy is interpreted as “safe software” | Explicit scope statements, per-check results, no universal safety score | Users may still overinterpret results |

### Attacker assumptions

Assume an attacker can fully control all supplied input files and strings, can submit repeated requests to an exposed local API, can craft unusual Unicode and path names, and can exploit any overly broad trust configuration. Do not assume input filenames, media types, claimed digests, signer identities or declared format versions are truthful.

## 3. Untrusted file validation and parsing

### Intake sequence

1. Validate request envelope and declared input count before reading payloads.
2. Enforce file-size and aggregate-size limits while streaming; do not rely only on declared Content-Length.
3. Generate internal evidence IDs; do not use untrusted filenames as identifiers.
4. Treat extension and MIME type as hints only; detect format from content and validate against the supported parser.
5. Parse JSON with strict UTF-8 handling, bounded nesting and bounded token/string lengths.
6. Validate required fields, types, enum values, digest syntax and version support.
7. Normalize into internal domain types; discard or retain unsupported fields only as bounded diagnostic metadata.
8. Apply semantic checks and artifact subject binding after parsing.
9. Run cryptographic verification only on normalized supported inputs and explicit trust configuration.
10. Clean temporary data in a guaranteed finalization path, including exceptions and cancellation.

Never deserialize untrusted data into executable objects, import modules named by evidence, follow remote references automatically or execute policy expressions.

### Archive and path handling

The MVP accepts artifact bytes and standalone evidence documents. If archive inspection is added later:

- reject absolute paths, parent traversal, device files and unsupported entry types;
- cap entry count, total expanded size and compression ratio;
- detect duplicate normalized paths;
- avoid extracting to shared or predictable directories;
- defend against symlink and hard-link escapes;
- inspect content without executing package install hooks or build scripts.

For local manifests, resolve every path under a caller-selected root and reject any canonical path outside it. Do not allow remote API callers to submit arbitrary server filesystem paths.

## 4. Resource limits

The following are proposed conservative MVP defaults. They must be configurable for trusted local workloads, but limits must never be silently disabled for network-facing API requests.

| Resource | Proposed default | Enforcement |
|---|---:|---|
| Artifact size | 100 MiB | Streaming byte counter |
| Evidence document size | 10 MiB each | Streaming byte counter |
| Total evidence payload | 50 MiB | Aggregate request counter |
| Evidence document count | 20 | Request validation |
| JSON nesting depth | 64 | Parser/token validation |
| JSON string length | 1 MiB | Parser/schema validation |
| SBOM component count | 100,000 | Adapter-level count limit |
| Provenance material/subject count | 10,000 | Adapter-level count limit |
| Policy rule count | 500 | Policy schema validation |
| Single assessment wall time | 60 seconds | Cooperative timeout; process isolation if required |
| Concurrent API assessments | 2 by default | Bounded worker/semaphore |
| Temporary disk per assessment | 250 MiB | Quota/size accounting |
| Browser demo artifact | 10 MiB | File selection and read guard |
| Browser demo JSON evidence | 2 MiB each | Editor/import validation |
| Browser demo aggregate evidence input | 10 MiB | Editor/import validation before parsing |
| Browser demo policy JSON | 1 MiB | Editor/import validation before parsing |

These values are starting points, not universal format limits. Benchmark representative fixtures before release, document any changed defaults and test the boundary values. A limit breach produces a structured error or explicit incomplete result; it must not truncate input and then report success.

## 5. Malformed, unsupported and partially valid evidence

Each evidence document is processed independently where possible. One malformed optional document should not erase valid findings from other inputs.

| Condition | Result | Assessment behavior |
|---|---|---|
| Invalid UTF-8 / malformed JSON | `error` with `MALFORMED_EVIDENCE` | Preserve other evidence results |
| Valid JSON, invalid supported schema | `failed` or parse error with `SCHEMA_VALIDATION_FAILED` | No normalized claims from invalid sections |
| Unknown format/version | `unsupported` | Do not guess or reinterpret |
| Valid format with unsupported extension/predicate | `unsupported` for that feature | Retain supported independent claims with limitations |
| Missing subject digest | `missing` | Subject binding cannot pass |
| Digest mismatch | `failed` | Evidence is not bound to selected artifact |
| Signature invalid | `failed` | Never downgrade to unsigned success |
| Required trust root absent | `missing` / `unknown` | No cryptographic verified status |
| Verifier dependency/runtime failure | `error` | Surface operational failure, not trust failure or success |
| Optional evidence absent | `missing` | Policy decides whether required; report absence |
| Required evidence absent | Rule `missing` and policy failure/indeterminate per explicit policy | Never default to pass |

Reports should preserve source evidence ID, format/version, stable reason code, severity, relevant source location (when safe), and user-facing remediation. Do not dump entire untrusted documents into error messages.

## 6. Trusted identities and trust roots

### Configuration model

Native cryptographic verification requires an explicit, versioned trust profile containing:

- accepted trust-root source or pinned trust material reference;
- expected signer identity constraints;
- expected issuer constraints;
- supported Sigstore bundle/profile version;
- transparency verification requirement and accepted policy;
- validity/revocation policy where supported by the selected verifier;
- explicit offline/online mode and retrieval behavior.

The trust profile must have a stable ID and version. Reports record the profile ID/version and verifier version, but not private key material, credentials or sensitive trust-store contents.

### Identity matching

- Treat signer identity and issuer in an evidence document as claims until verified from the cryptographic material.
- Prefer exact identity and issuer matching for the MVP.
- If patterns are later supported, define anchoring, escaping, case sensitivity and wildcard semantics; reject ambiguous or overly broad patterns by default.
- Do not infer identity trust from display name, email text or repository URL alone.
- Show expected and observed identity/issuer values separately, with safe redaction options.
- A valid signature from an unexpected identity or issuer is a policy failure, not a trusted signature.

### Trust-root lifecycle

- Use maintained Sigstore verifier libraries and their documented trust-root formats; do not implement certificate path validation or cryptography from scratch.
- Trust roots must come from an explicit local configuration or a supported, explicitly enabled trusted update mechanism.
- Validate trust-root metadata before use and make updates auditable.
- Do not silently fall back to system roots, arbitrary certificates or a different trust profile.
- Pin trust profile versions in CI for reproducible assessments.
- Expired, malformed, missing or unsupported roots produce explicit failure/unknown/unsupported findings.
- Define a rotation and emergency replacement procedure before production use.
- Never store private signing keys; SupplyLens is not a signing service.

### Offline and online verification

Offline mode uses only supplied bundle material and locally available trusted metadata. If the selected verification profile requires transparency data or trust metadata that is unavailable offline, report the check as missing/unknown/unsupported according to the profile. Never claim complete verification by skipping a required online check.

Online verification, if introduced, must be opt-in, use an allowlisted set of endpoints, enforce timeouts and response-size limits, record retrieval metadata, and distinguish service unavailability from invalid evidence.

## 7. Privacy and data handling

### Default behavior

- Native CLI reads local files and writes output only where the user directs.
- The optional API binds to loopback and processes bounded request-local inputs.
- The Pages playground computes locally in the browser; it does not upload artifact bytes or evidence.
- No account, telemetry, analytics, API key or remote service is required for core functionality.
- Do not persist artifacts, evidence, raw policy inputs or assessment payloads by default.
- Do not log raw file content, tokens, private keys or full local paths.
- Reports contain normalized claims and findings; raw input inclusion is not a default feature.

### Personal and sensitive metadata

Package names, repository URLs, signer identities, local paths and build metadata can reveal private project details. Minimize them in logs and exported reports, provide a redaction option for human-readable output, and document that users control any report they upload to third-party CI systems.

### Retention and deletion

- Temporary files are scoped to one assessment and removed on completion/failure/cancellation.
- If cleanup fails, emit a redacted operational warning and ensure the location is discoverable for manual cleanup.
- No persistent assessment history in MVP.
- Browser demo inputs are memory-only; do not write to localStorage or IndexedDB by default.
- A downloaded report is under the visitor's control and is not transmitted by SupplyLens.

## 8. Offline behavior and network policy

| Mode | Default network behavior | Required behavior |
|---|---|---|
| Python library | No network | Complete local digest, parsing, binding and policy work |
| CLI | No network | No hidden registry, log or trust-root fetch |
| Local API | No outbound network | Loopback service only; local assessment |
| GitHub Pages demo | Static assets only | Core analysis runs client-side; no backend/API dependency |
| Native Sigstore verification | Offline using local material where supported | If required trust/transparency data is absent, report incomplete verification |
| Future online verification | Explicit opt-in only | Endpoint allowlist, timeouts, bounded responses and auditable retrieval |

The app must not silently switch between offline and online trust modes. The report records whether external retrieval was disabled, enabled and completed, or unavailable.

## 9. Reliability and failure recovery

### Failure classes

- **Input failure:** reject the invalid request before expensive processing.
- **Evidence-local failure:** mark that evidence failed/unsupported and continue independent documents.
- **Artifact identity failure:** stop checks that require a reliable digest; do not fabricate one.
- **Crypto failure:** preserve individual verification dimensions and prevent positive overall verification.
- **Policy failure:** return a complete report with failed/missing rule explanations.
- **Operational failure:** timeout, I/O error, resource limit or internal defect; return stable error and safe diagnostics.
- **Cancellation:** stop work cooperatively, clean temporary data and mark incomplete results explicitly.

### Recovery controls

- Use deterministic, idempotent assessment operations over the same normalized inputs and configuration.
- Keep output serialization separate from analysis so a report can be emitted for completed checks even if an optional adapter fails.
- Use bounded retries only for explicitly enabled transient network calls; never retry malformed inputs as if they were transient.
- Do not cache positive trust results across trust-profile changes.
- Avoid a database/queue in MVP; there is no distributed job recovery requirement.
- Add health checks for the optional API and clear diagnostics for missing dependencies.
- Test cleanup on exceptions, timeout and cancellation.

### Reliability targets

Initial release targets, measured on a documented reference environment:

| Measure | Target | Verification |
|---|---|---|
| Small fixture assessment | 99% of repeated runs complete within 5 seconds for 10 MiB artifact + 3 small evidence files | Benchmark suite |
| Deterministic output | Same normalized inputs/configuration produce same canonical report excluding explicitly volatile metadata | Repeat-run test |
| Input isolation | One malformed evidence document does not corrupt or erase other evidence findings | Integration tests |
| Cleanup | Temporary files removed after success, failure and cancellation | Filesystem tests |
| Error clarity | Every expected failure maps to stable code and status | Contract tests |
| Network behavior | Default local assessment makes zero outbound requests | Network-disabled test |
| Browser privacy | Demo assessment sends no artifact/evidence content over network | Browser request interception |
| API availability | Health endpoint responds while service is ready; bounded overload returns controlled response | API load test |

The latency target is a fixture budget, not a guarantee for large files or all cryptographic profiles.

## 10. Accessibility and usable failure communication

Security findings must be accessible and understandable, not communicated only by color.

- Meet WCAG 2.2 AA as the target for the web UI.
- Provide keyboard access for all inputs, tabs, dialogs, scenario controls and report export.
- Use semantic headings, labels, field descriptions and accessible names.
- Announce assessment completion and material result changes with restrained live regions.
- Pair colors/icons with textual status labels such as `failed`, `missing` and `unsupported`.
- Ensure visible focus, sufficient contrast, zoom/reflow and usable narrow-screen layouts.
- Associate validation errors with their fields and provide a clear correction path.
- Render long evidence findings in a predictable order; allow copying reason codes/details.
- CLI output must not rely on ANSI color; provide plain-text mode and stable JSON output.

Accessibility checks belong in CI and browser E2E: keyboard-only primary journey, automated axe checks, contrast review and mobile/reflow coverage.

## 11. Scalability and performance

MVP is a single-process, single-artifact local analyzer. Avoid premature distributed services.

- Stream artifact bytes for hashing; do not buffer the complete binary by default.
- Bound parser input and normalized collection sizes.
- Process independent evidence documents sequentially or with a small bounded worker pool.
- Bound API concurrency and per-assessment temporary storage.
- Make expensive cryptographic operations measurable and cancellable where library support allows.
- Keep the domain and policy engine pure and deterministic for cheap repeat evaluation.
- Use content-addressed caching only as an optional future feature, with trust-profile/configuration included in cache keys and a clear invalidation strategy.
- Introduce batch queues, persistent storage or hosted workers only after measured demand and a separate architecture decision.

Performance improvements must not weaken validation, trust checking or report completeness.

## 12. Deployment and operational security

### Python package and CLI

- Publish signed/provenanced release artifacts when project release infrastructure supports it.
- Pin build/test dependencies and maintain a lockfile or reproducible constraints.
- Test supported Python versions and platforms in CI.
- Run static analysis, dependency vulnerability checks, unit/integration tests and packaging validation.
- Avoid install-time network calls and post-install code execution beyond normal packaging mechanisms.

### Optional local API

- Bind to `127.0.0.1` / `::1` only by default.
- Restrict CORS to the expected local UI origin; never use wildcard CORS with credentials.
- Require an anti-CSRF/local-origin defense for browser-initiated state-changing requests.
- Enforce body/file/time/concurrency limits.
- Do not expose debug endpoints or stack traces.
- Document explicit configuration required to expose beyond loopback; such exposure is outside MVP support.

### GitHub Pages

- Deploy only static assets; no secrets or credentials in build output.
- Use least-privilege GitHub Actions permissions and pinned/reviewed workflow actions.
- Avoid third-party scripts and external dependencies in the critical demo path.
- Test the built site under the actual Pages base path and verify no backend/API requests are required.
- Treat fixtures as educational sample data, not a source of trust roots.

### GitHub Actions policy

- Pin every external action to a full 40-character commit SHA from its canonical upstream repository; do not use mutable tags or branches in `uses:` references.
- Keep the human-readable upstream release tag in an adjacent YAML comment (for example, `# v4.2.2`) so updates remain reviewable.
- Before adopting or updating an action, resolve the release tag in the upstream repository, verify the pinned commit belongs to that repository and inspect its signature/verification status. Review `action.yml`, composite steps, downloaded tools and scripts for token use, network access and execution of repository-controlled content.
- Keep workflow and job permissions explicitly read-only by default. Add a permission only to the specific job that demonstrably requires it; never grant write permissions to validation or untrusted-PR jobs.
- Use `pull_request` for untrusted contributions. Do not use `pull_request_target` to check out or execute PR code. Any future privileged workflow must be separated from untrusted execution and must not consume untrusted artifacts or expressions.
- Set `persist-credentials: false` on checkout unless authenticated Git operations are an explicit requirement. For this public repository, pass an empty token to checkout and setup actions when their public download/fetch path does not need authentication.
- Do not pass `GITHUB_TOKEN` or repository secrets to link checkers, parsers, build scripts or test processes unless required and documented. Never interpolate untrusted event values directly into shell source; pass data through environment variables and validate it.
- Pin versions of binaries downloaded by composite actions explicitly; do not rely on implicit `latest` defaults.
- Keep action updates reviewable through Dependabot and validate workflow YAML, SHA length, version comments and allowed action sources in CI.

### Repository dependency and secret scanning

The repository's CI currently applies the following controls:

- Dependabot proposes weekly updates for the root npm workspace, uv-managed Python dependencies and GitHub Actions. Updates are reviewed as pull requests; automatic merging is not part of this process.
- OSV-Scanner checks the committed `package-lock.json` and `uv.lock`. The CI gate fails on High and Critical findings; Medium, Low and Unknown findings remain visible for triage.
- Gitleaks scans the current checkout and the Git history available to the workflow. Findings fail the scan; reports are redacted and summaries do not print secret values.
- Dependency and secret scans run for pull requests, pushes to `main`, scheduled runs and manual dispatch. The workflows use read-only repository permissions and do not require repository secrets.

These checks have bounded coverage: lockfile scanning does not cover every operating-system or transitive runtime surface, and secret scanners cannot guarantee detection of every credential format or every copy outside the checked-out repository history. GitHub Secret Scanning and private vulnerability reporting are controlled by repository settings; their availability or enablement must be verified in GitHub and is not asserted here.

Review Dependabot and scanner findings before merging. For manual or urgent updates, change the relevant manifest and lockfile with npm or uv, inspect the upstream advisory/release notes, and run the applicable checks plus `npm run check`. Do not automatically dismiss findings. Any accepted exception must record the advisory/finding identifier, affected package, rationale, compensating mitigation and review date in a reviewed repository change.

### Security controls, limitations and accepted exceptions

This section records the implemented repository controls separately from product security design goals. A control listed here is present in the branch; it is not a claim that the latest remote CI run has passed.

| Area | Implemented control | Known limitation / accepted boundary |
|---|---|---|
| Dependency updates | Dependabot proposes weekly npm workspace, uv and GitHub Actions updates, with a limit of three open update PRs per ecosystem. Updates require review. | Updates are not auto-merged. Major updates are not grouped with minor/patch updates and may need individual compatibility work. |
| Dependency vulnerabilities | Pinned OSV-Scanner scans the committed root `package-lock.json` and `uv.lock`; the report gate fails for High or Critical findings. | Medium, Low and Unknown findings are deliberately non-blocking to avoid treating every advisory as a release blocker. They remain in the report and require maintainer triage; non-blocking does not mean accepted as safe. The scan does not claim coverage of operating-system packages, arbitrary installed environments, remote services or artifacts not represented by these lockfiles. |
| Secret detection | Pinned Gitleaks scans the checked-out working tree and Git history available to the job, with a full-depth checkout and `--all` history options. Reports are redacted; summaries omit secret values. | Detection depends on Gitleaks' rules and the refs/history actually available to the runner. It cannot prove that all secret formats, deleted/unavailable refs, forks, external copies or secrets in connected services have been checked. A clean result is not proof that no credential was ever exposed. |
| GitHub token and PR execution | Validation/scanning workflows declare read-only `contents: read` permissions, use `pull_request`, disable persisted checkout credentials and do not require repository secrets. | GitHub platform-level protections and repository settings remain outside this code change. No privileged workflow is authorized to execute untrusted PR code. |
| GitHub-native security features | The repository documents private vulnerability reporting as the preferred route if enabled. | GitHub Secret Scanning and private vulnerability reporting are not claimed as enabled; the owner must verify/enable them in repository settings. CI Gitleaks is the implemented secret-scanning control and does not depend on those features. |
| Native Sigstore verification | No claim is made that the optional native Sigstore verifier is delivered by this issue. | The separate optional verifier work (issue #25) remains outside this MVP scope. Existing evidence analysis must not be interpreted as native cryptographic verification unless the report explicitly says that verification was performed. |

#### Exception and suppression register

There are currently **no approved vulnerability suppressions, ignored advisory IDs, Gitleaks allowlist entries or accepted individual findings recorded for this change**. If a finding is later accepted temporarily, the change must record: scanner and finding/advisory ID, affected package or secret location (without reproducing the secret), severity, impact assessment, reason remediation is deferred, compensating mitigation, owner, expiry/review date and the issue tracking remediation. Expired exceptions must be re-evaluated; an exception must not silently become permanent.

The following are deliberate policy boundaries rather than silent suppressions:

1. **Medium/Low/Unknown OSV findings do not fail the automated gate.** Rationale: reserve the hard CI blocker for High/Critical while preserving all lower-confidence/lower-severity results for human review. Maintainers still triage them and may choose to fix them.
2. **Native GitHub Secret Scanning and private vulnerability reporting are not assumed active.** Rationale: they depend on repository-owner settings that this workflow cannot safely or truthfully change. Gitleaks is the repository-controlled CI alternative; private reporting instructions remain conditional.
3. **Scanning is limited to the committed npm and uv lockfiles and the checkout-visible Git history.** Rationale: these are the dependency and source-history inputs present in the repository workflow. No claim is made about unrepresented OS packages, deployed infrastructure, external systems, forks or historical refs unavailable to the runner.

#### Vulnerability response procedure

1. **Triage privately.** Do not publish exploit details or credentials in an issue or PR. Use GitHub private vulnerability reporting only if the repository owner has enabled it; otherwise request a private contact route without disclosing sensitive details.
2. **Confirm scope and impact.** Reproduce against the affected commit/version, identify prerequisites and affected configurations, and distinguish a scanner false positive from an exploitable issue. Keep proof-of-concept data non-destructive.
3. **Contain secrets immediately.** Revoke or rotate exposed credentials first. Removing a value from the latest commit does not undo exposure; investigate the available history and any external copies.
4. **Prepare a focused fix.** Update the vulnerable dependency and lockfile, or implement a narrowly scoped mitigation. Review upstream advisories and release notes; do not suppress a finding merely to restore a green check.
5. **Validate and disclose responsibly.** Run the relevant tests and security scans, document the fix and affected versions, coordinate a reasonable disclosure timeline with the reporter, and publish details only after users have a practical remediation.
6. **Close the loop.** Record the advisory/finding, fix commit and release/version containing the remediation. Any temporary exception must have an owner and review/expiry date.

### Release and maintenance

- Maintain a supported-format/version matrix and update it deliberately.
- Track parser and cryptographic dependency advisories.
- Document security contact and vulnerability reporting process before public stable release.
- Record trust-profile and report-schema compatibility changes.
- Review dependency and trust-root updates as security-sensitive changes.

## 13. Observability without leaking data

- Emit structured events for assessment start/end, duration, input counts, result summary and stable error codes.
- Generate a per-assessment correlation ID that is not derived from sensitive input.
- Redact paths, identities and user-provided strings by default in logs.
- Do not log artifact bytes, full SBOMs, provenance payloads, tokens or trust-store secrets.
- Keep debug mode opt-in and warn that diagnostics may contain additional metadata.
- Report tool, schema, policy, adapter and verifier versions to support reproducibility.
- Never log a "success" event if required checks were skipped or incomplete.

## 14. System limitations and explicit non-guarantees

SupplyLens cannot guarantee:

- that an artifact is benign, vulnerability-free, legally compliant or safe to execute;
- that an SBOM is complete or truthful merely because it parses;
- that provenance claims describe the real build process merely because they are structurally valid;
- that a trusted signer produced safe code;
- that unsupported standards versions or predicates are correctly interpreted;
- complete offline Sigstore verification when required trust or transparency material is absent;
- protection against every vulnerability in the host OS, runtime or third-party parser/crypto library;
- availability or correctness of external trust services when online verification is explicitly enabled;
- performance for arbitrary artifact sizes beyond configured limits;
- identical behavior across all platforms until they are explicitly tested and supported.

A passing policy means only that the supplied, supported evidence satisfied the selected policy under the recorded configuration. It is not a universal trust verdict.

## 15. Security and reliability release checklist

- [ ] Threat model reviewed and updated for implemented features.
- [ ] All input sizes/counts/depths/timeouts enforced in code and tested at boundaries.
- [ ] Malformed, unsupported and partially valid fixtures produce stable findings.
- [ ] Path traversal and symlink escape tests pass for local manifests.
- [ ] No evidence or artifact is executed or dynamically deserialized.
- [ ] Digest computation uses actual artifact bytes.
- [ ] Identity and issuer checks require explicit trust configuration.
- [ ] Trust-root update/rotation and offline behavior are documented.
- [ ] Required cryptographic checks fail closed when trust material is absent.
- [ ] No hidden outbound requests in default CLI/API/browser workflows.
- [ ] Temporary files are cleaned after success, failure and cancellation.
- [ ] Logs and reports do not disclose secrets or raw payloads by default.
- [ ] API is loopback-only by default and has origin/request protections.
- [ ] Browser demo reports simulated cryptographic outcomes as simulated.
- [ ] Accessibility and responsive UI tests pass.
- [ ] Dependency/security scans and supported-platform CI pass.
- [ ] Public documentation states product limitations and vulnerability-reporting channel.
