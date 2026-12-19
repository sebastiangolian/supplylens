# SupplyLens security, privacy and trust boundaries

**Status:** Security description of the current implementation, with future controls explicitly marked as not implemented.  
**Related:** [Implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [playground execution boundary](DEMO_PLAYGROUND.md), [API and JSON contracts](API_CONTRACTS.md), [security policy](../SECURITY.md), [documentation index](README.md).

## 1. Scope and security posture

SupplyLens analyzes software-supply-chain metadata. It is not a malware scanner, vulnerability database, package sandbox, signer identity provider or universal software-safety certification service.

The repository currently contains two separate execution paths:

- **Python library:** deterministic in-memory domain/application processing, supported-subset evidence adapters, digest-value normalization/correlation, declarative policy evaluation and report serialization.
- **Native Sigstore verifier (opt-in):** `supplylens.adapters.verify_sigstore_bundle`, installed with the `supplylens[sigstore]` extra, verifies a supported Sigstore bundle against exact artifact bytes, an explicit local trusted root and an exact signer identity and OIDC issuer ([ADR 0007](adr/0007-native-sigstore-verifier.md)).
- **Static browser playground:** local artifact-byte SHA-256 using Web Crypto, supported-subset evidence parsing/correlation, constrained demo-policy evaluation and downloadable browser-demo report.

There is currently no hosted backend, local HTTP API, database, registry integration, or file-assessment CLI, and the native Sigstore verifier has no CLI command. The CLI exposes informational `--help`, `--version` and `info` commands only. See [implemented architecture](IMPLEMENTED_ARCHITECTURE.md).

The threat model below distinguishes protections that exist today from controls that remain design requirements for future services. A design requirement must not be read as evidence that the corresponding control is implemented.

## 2. Assets and adversaries

### Assets in scope

- User-selected artifact bytes and their locally computed digest in the browser.
- User-supplied evidence JSON and policy JSON.
- Normalized Python domain objects and processing results.
- Assessment reports, exported JSON and repository fixtures.
- Developer workstations, build dependencies and CI credentials/permissions.
- Supply-chain metadata such as package names, source references, digests and claimed signer identities, which may be commercially or operationally sensitive.

### Adversary capabilities to assume

Treat artifact contents, JSON documents, filenames, metadata, digest values, format/version labels, evidence subjects and claimed signer identities as attacker-controlled. Inputs may be malformed, oversized, contradictory, unsupported or intentionally misleading. Repository dependencies and GitHub Actions are also part of the software supply-chain attack surface.

### Current trust boundaries

| Boundary | Current behavior | Security implication |
|---|---|---|
| Browser input | Visitor selects a local file or enters artifact text, evidence JSON and policy JSON | Treat every field as untrusted; browser validation is not a security sandbox |
| Browser digest | Web Crypto computes SHA-256 from the selected artifact bytes | Digest computation is real; it proves byte identity only |
| Browser evidence parser | TypeScript code parses a documented subset of JSON formats | Unsupported fields/formats cannot be assumed to have been validated |
| Browser policy | Closed, data-only rule vocabulary | Policy text is not executable code; unsupported requirements must not become passes |
| Python library | In-memory mappings are normalized into domain objects and findings | Python correlates supplied digest values; it does not read or hash artifact files |
| Report/export | Browser creates a JSON report for visitor download; Python serializes normalized report data | Exported metadata may reveal details the user entered; user controls subsequent sharing |
| Build and dependency CI | GitHub Actions validate code, dependencies, secrets and documentation | CI findings reduce risk but do not establish that the product is vulnerability-free |

There is no current local API or remote assessment endpoint to expose to arbitrary websites. Consequently, proposed controls such as loopback binding, CORS/CSRF protection, API authentication and server-side filesystem confinement are not current runtime protections.

## 3. Local processing and privacy

### Browser playground

The browser workspace reads a user-selected file with the browser File API or encodes the editable artifact text as UTF-8. It computes SHA-256 with Web Crypto, parses the evidence and policy inputs, evaluates the browser engine, and offers a JSON download.

The current workspace performs assessment in the browser tab and does not upload artifact bytes, evidence JSON or policy JSON to a SupplyLens assessment backend. There is no backend. The static application itself must still be downloaded from the GitHub Pages host, and normal browser/network infrastructure is outside SupplyLens's control.

The current workspace keeps the inputs and result in React component state during the page session. It does not intentionally persist assessment inputs in localStorage or IndexedDB. A downloaded report is saved by the visitor and can contain artifact names, digests, evidence metadata and policy findings; review it before sharing.

### Python library and CLI

The application pipeline is an in-memory operation over caller-provided mappings and does not perform hidden file or network I/O. The domain digest type validates and normalizes supplied digest values; it does not calculate a digest from an artifact file. The current CLI is informational and does not process assessment files.

### Privacy guidance

- Do not paste confidential artifacts or evidence into a browser environment unless you are authorized to process them there.
- Treat exported reports as potentially sensitive supply-chain metadata.
- Avoid putting secrets, access tokens, private keys or credentials into artifact metadata, evidence or policy documents.
- Do not publish reports containing private package names, repository URLs, internal paths or signer identities without reviewing them.
- No telemetry, analytics or remote assessment upload is part of the current playground assessment flow; this statement does not cover browser extensions, hosting logs, network intermediaries or future deployments.

## 4. Real and illustrative cryptographic operations

The word “verification” must be qualified.

| Operation | Browser playground | Python library |
|---|---|---|
| SHA-256 of artifact bytes | **Implemented:** Web Crypto over the local artifact bytes | **Not implemented:** accepts/normalizes a supplied digest value |
| Evidence JSON parsing and supported-subset checks | **Implemented** for browser-supported subsets | **Implemented** by Python adapters for supported subsets |
| Evidence subject digest comparison | **Implemented** against the browser-computed artifact SHA-256 | **Implemented** by comparing normalized digest values supplied in the in-memory payload |
| Declarative policy evaluation | **Implemented** for the constrained demo rule set | **Implemented** for the supported Python policy model |
| Signature cryptographic verification | **Not implemented** | **Implemented (opt-in extra)** by sigstore-python for the supported bundle profile over the exact supplied artifact bytes |
| Certificate-chain and trust-root validation | **Not implemented** | **Implemented (opt-in extra)** against an explicitly configured local trusted root; no default or production root |
| Sigstore Fulcio/Rekor verification | **Not implemented** | **Implemented (opt-in extra):** Fulcio chain and SCT, Rekor inclusion proof and checkpoint, signed time |
| Signer/issuer identity authentication | **Not implemented**; browser issuer identity remains unknown | **Implemented (opt-in extra)** as an exact match of the configured certificate identity and OIDC issuer |

The browser signature controls are illustrative UI state only. They do not perform cryptographic operations and do not influence an authentic signature-verification result. The browser report must declare `execution_mode: browser_demo` and `cryptographic_verification: not_performed`.

A digest match means only that the compared digest values are equal. It does not prove who produced the evidence, whether the evidence is signed, whether a certificate is trusted, or whether the software is safe. A claimed issuer or signer identity in JSON is untrusted metadata until a real verifier authenticates it.

### Native Sigstore verifier trust model

- **Trust configuration:** the caller supplies a local Sigstore `TrustedRoot` JSON file and an exact identity and OIDC issuer. Missing configuration yields `missing`; trust is never defaulted, and the repository contains no production trust root. Operators are responsible for obtaining and rotating the trusted root.
- **Network behavior:** none. The verifier reads only the configured file and the supplied bytes; it does not use TUF, refresh trust metadata or query Rekor.
- **Supported profile:** bundle v0.2/v0.3 with a message signature and a `hashedrekord` entry with an inclusion proof. Bundle v0.1, DSSE attestations, unknown media types and other entry kinds are `unsupported`.
- **Fail-closed semantics:** only a result in which the library established every property is `verified`; library failures are `failed` or `error`, and properties that cannot be attributed remain `unknown`. Bundles and trusted roots are limited to 1 MiB.
- **Report provenance:** native report checks name the verifier library and version and the supported profile; `cryptographic_verification` is `performed`, `partial` or `not_performed`.
- **Limitations:** a verified signature authenticates the configured identity's signature over these bytes at the verified time; it does not prove the software is safe or that the identity is trustworthy.

## 5. Input validation and current limits

The browser engine enforces the following current limits:

| Input | Current limit |
|---|---:|
| Artifact bytes | 10 MiB |
| One evidence JSON document | 2 MiB |
| Aggregate evidence JSON | 10 MiB |
| Evidence documents | 100 |
| Policy JSON | 1 MiB |
| Policy rules | 100 |

The playground has one SBOM field and one provenance field; each accepts a single JSON object. Oversized input is rejected before it is parsed. The limits are implementation safeguards, not guarantees against every browser resource-exhaustion scenario.

The Python application pipeline validates mapping structure, required fields, digest syntax and domain invariants, then reports validation issues and processing status. Its digest correlation operates on values supplied in memory; it does not independently establish that a supplied digest represents the bytes of a particular artifact. Do not apply the browser-specific byte limits to the Python package unless a future file/API intake layer actually enforces them.

### Validation limitations

- The format adapters support documented subsets, not every optional field or extension of the underlying standards.
- Unsupported versions, predicates, algorithms or fields must remain unsupported/unknown rather than being guessed.
- A valid JSON document is not necessarily a valid SBOM, provenance statement or trustworthy attestation.
- Structural and semantic validation does not authenticate the evidence producer.
- Matching digests do not establish signature validity or signer identity.
- A passing policy result means only that the configured implemented rules passed; it is not a universal security judgment.
- Browser checks and Python checks are different execution paths and do not have identical format coverage.

For the exact format matrix and report semantics, see [API and JSON contracts](API_CONTRACTS.md) and [playground execution boundary](DEMO_PLAYGROUND.md).

## 6. Threat scenarios and current mitigations

| Threat | Current mitigation | Residual risk / limitation |
|---|---|---|
| Malformed JSON or wrong field types | JSON parsing, shape checks, domain validation and explicit error/unsupported outcomes | Parser/runtime defects remain possible; no formal fuzzing guarantee is implied |
| Oversized browser inputs | Explicit byte/count limits before assessment | Browser memory/CPU use and platform limits remain; this is not process isolation |
| Evidence refers to another artifact | Subject digest correlation and visible mismatch/unknown outcomes | A match does not authenticate the evidence producer |
| Forged signer/issuer claim | Browser issuer identity is not treated as authenticated; cryptographic coverage is reported as not performed | No signature or certificate trust verification exists |
| Policy attempts to execute code | Current policy is declarative and uses a closed rule vocabulary | Do not extend policy with arbitrary expression/script execution |
| Misinterpretation of a pass | Report distinguishes browser demo mode and crypto not performed; docs explain trust boundaries | Users can still overstate what a result means |
| Dependency vulnerability | OSV-Scanner workflow checks committed npm and uv lockfiles | Other OS packages, external services and untracked runtime dependencies are outside that scan |
| Secret committed to repository | Gitleaks scans checkout files and available Git history | Scanner coverage is not exhaustive; revoke exposed credentials |
| Malicious or compromised CI dependency | Workflow action references are pinned to immutable commit SHAs; CI has read-only contents permissions | Upstream action/build infrastructure compromise remains possible |
| Sensitive report shared externally | No assessment upload path; user explicitly downloads report | User-controlled exports can disclose entered metadata |

Controls such as archive extraction defenses, server-side quotas, process isolation, API authentication, CORS/CSRF protections, trust-root lifecycle management and network allowlists are future requirements if the corresponding capabilities are introduced. They are not claims about the current product.

## 7. CI and dependency security controls

The following controls are present in the repository workflows and configuration. They are automated checks, not a security certification.

### Dependency vulnerability scanning

[`.github/workflows/dependency-security.yml`](../.github/workflows/dependency-security.yml):

- Runs on pull requests, pushes to `main`, a weekly schedule and manual dispatch.
- Uses a pinned OSV-Scanner release.
- Scans the committed `package-lock.json` and `uv.lock`.
- The configured report gate fails for High and Critical findings; Medium, Low and Unknown findings remain visible for review.
- Uploads the scan report as a workflow artifact with a 14-day retention period.

### Secret scanning

[`.github/workflows/secret-scan.yml`](../.github/workflows/secret-scan.yml):

- Runs on pull requests, pushes to `main`, a weekly schedule and manual dispatch.
- Checks out full available Git history.
- Uses a pinned Gitleaks release to scan current files and Git history.
- Redacts generated JSON reports and uploads them as workflow artifacts with a 14-day retention period.

A detected credential must be treated as compromised: revoke or rotate it, investigate exposure and history, then clean repository history if needed. Removing a secret from the latest file alone is insufficient.

### Application CI and dependency maintenance

[`.github/workflows/ci.yml`](../.github/workflows/ci.yml) runs workflow validation, installs locked dependencies, executes `npm run check`, validates the built site and checks external documentation links. A separate browser job runs Playwright journeys, axe accessibility checks and responsive tests.

[`.github/dependabot.yml`](../.github/dependabot.yml) configures weekly updates for the root npm workspace, uv dependencies and GitHub Actions. Dependabot opens pull requests; updates are not automatically merged by this configuration.

The repository also has dedicated documentation and Pages workflows. See the [development guide](DEVELOPMENT.md) for reproducing local checks.

### What these controls do not establish

- OSV-Scanner covers the committed npm and uv lockfiles, not every package installed on a runner or every external service.
- Gitleaks coverage depends on the files and Git history available to the workflow and its detection rules.
- A clean scan does not prove absence of vulnerabilities or secrets.
- CI success does not prove cryptographic authenticity of any artifact or evidence.
- GitHub Secret Scanning and private vulnerability reporting are controlled by repository settings. The existence of `SECURITY.md` does not prove those GitHub features are enabled.

## 8. Reporting vulnerabilities

Follow the repository [Security Policy](../SECURITY.md). Do not publish exploit details, credentials or sensitive evidence in a public issue. The preferred private-reporting route is GitHub Security → Report a vulnerability only if the repository owner has enabled it; otherwise use a private contact route published by the maintainer. The policy does not claim that private reporting or GitHub Secret Scanning is enabled.

## 9. Future security requirements

If SupplyLens extends the native verifier (for example with online trust retrieval or new profiles), or adds a local API, file intake, archive parsing or online trust retrieval, the design must add and test the controls relevant to that new boundary before describing it as production-ready. At minimum, this includes bounded streaming intake, safe path handling, explicit trust profiles, maintained cryptographic libraries, fail-closed verification semantics, endpoint allowlists and timeouts for opt-in network access, and cleanup/error-path tests.

Any future change to trust semantics, cryptographic coverage, data retention or network behavior should update the [architecture decision records](adr/), [implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [API contracts](API_CONTRACTS.md) and this document together.
