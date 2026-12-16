# SupplyLens — Product Specification

**Status:** Proposed product baseline for implementation  
**Decision source:** `research/OPPORTUNITY_RESEARCH.md` and `research/IDEA_COMPARISON.md`  
**Selected concept:** SupplyLens — Open-Source Software Supply Chain Evidence Analyzer  
**Specification version:** 1.0

## 1. Product identity

| Attribute | Definition |
|---|---|
| Product | SupplyLens |
| Tagline | Understand the evidence behind a software artifact. |
| Category | Open-source software supply-chain evidence analysis |
| Form | Local-first Python toolchain (library, CLI and optional local API) with a React/TypeScript web interface and public static demo |
| Primary output | Deterministic, explainable evidence assessment for one exact artifact |
| License | To be selected before implementation; prefer a permissive OSI-approved license |
| Primary artifact slice | Generic binary artifact, with Python wheel fixtures as the first concrete ecosystem |

SupplyLens is an analyzer and evidence-correlation layer. It does not create attestations, sign artifacts, host a package registry or declare software universally safe. It helps a maintainer or consumer understand whether supplied evidence is valid, authentic under explicitly configured trust, bound to the exact artifact, and sufficient for a stated policy.

## 2. Vision and product principles

### Vision

Make software release evidence understandable and reproducible: a developer should be able to inspect one artifact and see what is known, what is verified, what failed, what is missing, and why a policy reached its conclusion.

### Product principles

1. **Artifact-specific:** every conclusion is scoped to an exact artifact identity, normally a cryptographic digest.
2. **Evidence before assertion:** show the evidence and checks that support each conclusion.
3. **Explicit trust:** signer identity, issuer, trust roots and policy are configuration, never hidden defaults.
4. **Unknown is not safe:** missing or unsupported evidence must not be presented as a successful check.
5. **Separate dimensions:** schema validity, digest binding, cryptographic authenticity and policy compliance are distinct results.
6. **Standards over invention:** use documented subsets of SPDX, CycloneDX, SLSA, in-toto and Sigstore; do not invent competing formats.
7. **Reproducible:** equivalent inputs and configuration produce stable machine-readable results, excluding explicitly documented run metadata.
8. **Local-first and privacy-conscious:** user artifacts and evidence are processed locally by default; no mandatory hosted account or telemetry.
9. **Honest demo:** the browser experience clearly distinguishes real client-side computation from illustrative fixtures and cryptographic checks that require the native verifier.

## 3. Problem and user needs

Software releases can be accompanied by multiple separate evidence documents: an SBOM describing components, provenance describing how an artifact was built, and signatures or attestations identifying who made claims about it. These documents can be individually well-formed yet refer to different artifacts, use an unexpected identity, omit required claims, or fail a consumer's policy.

Users need to answer:

- What exact artifact is being assessed?
- Does the supplied SBOM or attestation refer to that artifact?
- Which evidence documents were parsed and which standards/versions were understood?
- Was a supported signature verified against an explicitly configured identity and issuer?
- Which policy requirements passed, failed, are missing, or could not be evaluated?
- What is the reason and source evidence for each result?
- Can the assessment be reproduced locally and exported for CI or review?

Current tools often address one part of this workflow (SBOM generation, vulnerability analysis, signing, provenance production or verification). SupplyLens focuses on correlating those evidence types and explaining the combined policy decision. It complements rather than replaces those tools.

## 4. Target audiences

### Primary users

- **Package and artifact maintainers:** want to validate release evidence before publishing.
- **Platform and product security engineers:** need repeatable checks and explicit trust requirements for build outputs.
- **Software consumers and release reviewers:** need to understand whether evidence supports accepting a particular artifact.
- **Open-source maintainers:** want a lightweight, inspectable tool that can run locally or in CI.

### Secondary users

- CI/CD engineers integrating evidence checks into release pipelines.
- Developers learning SBOM, provenance, attestations and artifact-signing concepts.
- Security educators and reviewers using the static demo to explore valid, mismatched and incomplete evidence.

### Out of scope audiences

SupplyLens is not designed as a managed enterprise governance platform, a public package reputation service, a vulnerability intelligence provider or a replacement for a cloud artifact registry.

## 5. Jobs to be done and use cases

| ID | User job | Expected outcome |
|---|---|---|
| UC-01 | Assess a local artifact before release | Compute or verify its digest and establish the assessment subject |
| UC-02 | Check whether an SBOM describes the artifact | Parse a supported SPDX/CycloneDX document and report subject/binding results |
| UC-03 | Inspect build provenance | Parse supported SLSA provenance and in-toto statements and explain relevant claims |
| UC-04 | Verify release authenticity | Verify supported Sigstore material using configured identity and issuer constraints |
| UC-05 | Apply release requirements | Evaluate a documented policy and explain each rule outcome |
| UC-06 | Review or automate a decision | Export a deterministic JSON report and a readable summary |
| UC-07 | Learn the workflow without credentials | Use the public demo with built-in examples or visitor-supplied data and no account/API key |

### Key user journeys

#### Journey A — Maintainer validates a release locally

1. Install the CLI and select an artifact.
2. Supply SBOM, provenance and signature/bundle files.
3. Select or create an explicit policy and trust configuration.
4. Run the assessment.
5. Inspect artifact digest, evidence binding, parser results, signature identity and per-rule outcomes.
6. Resolve failures or missing evidence and rerun.
7. Export JSON and human-readable output for release records.

**Success:** the maintainer can identify the exact failed or missing requirement and reproduce the assessment from the same inputs and configuration.

#### Journey B — Consumer reviews a release

1. Obtain the artifact and accompanying evidence from a release.
2. Run SupplyLens against the artifact and evidence.
3. Inspect the artifact digest and whether each evidence subject matches it.
4. Inspect the configured signer identity and issuer result, where supported.
5. Read the policy decision and limitations.
6. Accept, reject or investigate according to their own policy.

**Success:** the consumer is not forced to interpret a single opaque “trusted” badge; the underlying evidence and limitations are visible.

#### Journey C — Visitor explores the GitHub Pages demo

1. Open the public Pages site; no login, API key or backend account is required.
2. Choose a clearly labeled sample scenario (valid, digest mismatch, missing evidence) or enter/paste supported JSON evidence.
3. Optionally upload a small artifact to calculate its SHA-256 digest locally in the browser.
4. Edit a small policy expressed by the demo's documented policy controls.
5. Run local validation, digest comparison, evidence-subject matching and policy evaluation.
6. Inspect the evidence graph and rule-by-rule explanation.
7. Download the resulting JSON report.

**Success:** visitor-controlled input changes actual computed results. The demo remains useful offline after its static assets are loaded.

#### Journey D — CI pipeline evaluates a release

1. CI installs a pinned SupplyLens CLI version.
2. The workflow supplies the artifact, evidence and policy/trust configuration.
3. SupplyLens emits a JSON report and a documented process exit code.
4. CI stores the report and fails the job only for configured policy failures or verifier errors.

**Success:** CI behavior is deterministic, machine-readable and configurable; missing evidence is distinguishable from invalid evidence.

## 6. Product scope and MVP

The MVP is a narrow, end-to-end assessment of one exact artifact. It prioritizes correctness and transparent limits over the number of supported ecosystems or integrations.

### In scope

1. **Artifact identity and integrity**
   - Accept a local artifact or an explicitly supplied digest.
   - Calculate SHA-256 for local artifact bytes.
   - Normalize and validate digest algorithm/value representation.
   - Compare evidence subjects against the exact artifact digest.

2. **Evidence ingestion and parsing**
   - Parse a documented subset of SPDX and CycloneDX SBOM versions.
   - Parse supported SLSA provenance predicates and in-toto statement/envelope structures.
   - Preserve unsupported predicates or evidence types as opaque/unsupported records where safe.
   - Record parser version, source label and validation findings.

3. **Authenticity verification**
   - Verify supported Sigstore bundle/signature formats through established libraries and documented trust configuration.
   - Support explicit expected signer identity and issuer constraints.
   - Report unsupported verification cases as unknown/unsupported, not as verified.

4. **Policy evaluation**
   - Provide a small versioned declarative policy format.
   - Include rules for required evidence, subject digest match, supported schema validation, provenance presence and configured signer identity/issuer.
   - Produce per-rule outcomes and human-readable reasons.
   - Keep policy evaluation separate from cryptographic verification.

5. **Reports and interfaces**
   - Provide a Python library/domain core and CLI.
   - Provide a local API for the web application and integrations where needed.
   - Produce deterministic JSON and readable terminal output.
   - Provide a React/TypeScript interface for local assessments.
   - Publish a static GitHub Pages demo using representative shared fixtures and real browser-side logic.

### MVP acceptance scenarios

- A correct artifact digest and matching evidence subject are reported as matched.
- A different digest is reported as a mismatch and cannot pass a subject-binding rule.
- Missing evidence is reported as missing/unknown, not as verified.
- A malformed supported-format document produces a structured validation error without crashing the process.
- A well-formed but unsupported predicate is not silently treated as verified.
- A supported valid signature passes only when the configured identity and issuer constraints match.
- A cryptographically invalid signature or a trust-identity mismatch is reported as failed.
- Each policy rule has a stable identifier, status and explanation.
- Equivalent inputs, policy and trust configuration produce equivalent canonical JSON reports.
- The Pages demo computes a digest for visitor-supplied bytes and evaluates visitor-supplied supported evidence/policy input without credentials or network calls.

### Explicit MVP exclusions

- Broad vulnerability database, CVE enrichment or exploitability scoring.
- Malware detection, sandboxing or source-code security review.
- Signing artifacts, issuing certificates or operating a certificate authority.
- Building or hosting artifacts, registries or CI runners.
- Automatic trust decisions based on an opaque global reputation score.
- Universal conformance to every version, extension or predicate of SPDX, CycloneDX, SLSA, in-toto or Sigstore.
- Mandatory cloud service, account, API key, telemetry or upload of user artifacts.
- Claiming that valid provenance or a valid signature proves that software is benign.
- Full OCI registry integration in the first vertical slice; generic blobs and Python wheel fixtures come first.

## 7. Result semantics and user experience

All evidence and policy outcomes must use a stable, documented vocabulary. The product must not collapse distinct states into a single boolean.

| Status | Meaning |
|---|---|
| `verified` | A supported verification check completed successfully under the active explicit configuration |
| `passed` | A policy rule evaluated successfully |
| `failed` | A supported check or policy rule evaluated and did not satisfy its requirement |
| `missing` | A required evidence item was not supplied |
| `unknown` | The available information is insufficient to reach a conclusion |
| `unsupported` | The evidence/check uses a format or feature outside the supported matrix |
| `error` | Processing could not complete because of an operational or input-processing error |
| `not_applicable` | A rule does not apply to this assessment, with a recorded reason |

The overall policy result is derived from rule outcomes and policy configuration. A report must preserve all per-check outcomes even when one rule fails. It must state which policy version and trust configuration were used.

### Report content

At minimum, a report contains:

- report schema version and tool version;
- artifact name/label (if supplied), digest algorithm and digest value;
- evidence inventory with type, source label, parser/check status and findings;
- subject-binding results;
- cryptographic verification results, including identity/issuer claims and trust configuration reference where relevant;
- policy identifier/version and per-rule outcomes;
- overall policy result;
- warnings, unsupported features and limitations;
- stable machine-readable error codes when processing fails.

Reports must not include private key material, credentials or unnecessary artifact contents.

## 8. Product success measures

The following are measurable product outcomes, not claims of market adoption:

| Measure | MVP target | Verification |
|---|---:|---|
| Digest correctness | 100% on published known-answer fixtures | Automated SHA-256 test vectors |
| Subject binding | All valid/mismatch fixtures classified correctly | Positive and negative integration tests |
| Result semantics | No missing/unsupported state silently mapped to verified/passed | Domain and report contract tests |
| Policy explanation | Every evaluated rule has status and non-empty explanation | Schema/acceptance tests |
| Deterministic output | Same normalized inputs/configuration yield identical canonical report payload | Repeat-run tests |
| Parser robustness | Malformed fixtures return controlled errors, not uncaught crashes | Negative tests and fuzz/property tests |
| No-credentials demo | Core demo journey works without secrets or backend account | Browser E2E test in clean environment |
| Browser input behavior | User-controlled digest/evidence/policy changes computed output | Browser E2E tests with changed inputs |
| Offline demo | Core demo assets and representative logic work after initial load without network | Offline browser test |
| Documentation | Every supported format/version and limitation is documented | CI documentation checks |

User feedback should later validate whether maintainers and consumers find the evidence graph and explanations useful. Weighted research scores are comparative estimates, not evidence that product-market fit has been established.

## 9. Future opportunities (not MVP commitments)

Prioritize only after the MVP demonstrates correct, explainable assessment:

1. **Broader artifact ecosystems:** OCI images, additional package formats and registry metadata.
2. **More evidence predicates:** additional SLSA levels/predicates, in-toto layouts and provenance ecosystems.
3. **CI integrations:** GitHub Action and provider-neutral CI examples with report artifacts.
4. **Policy improvements:** reusable policy packs, policy testing and policy-as-code interoperability.
5. **Evidence graph improvements:** richer provenance relationships, component-level evidence and traceable source locations.
6. **Reproducibility signals:** optional integration of independently reproduced build evidence.
7. **Additional report formats:** SARIF or other formats where there is a concrete consumer.
8. **Team workflows:** shared policy bundles and organization-managed trust configuration without requiring hosted artifact uploads.

Each addition must preserve the product's core distinction between evidence presence, structural validity, artifact binding, cryptographic authenticity and policy compliance.

## 10. Product risks and mitigations

| Risk | Product response |
|---|---|
| False assurance from a “trusted” label | Show individual checks, configured trust and explicit limitations; avoid a universal safety claim |
| Scope expansion across standards | Publish a supported-format/version matrix and reject or mark unsupported features explicitly |
| Incomplete or misleading SBOM | Explain that parsing and binding do not prove inventory completeness |
| Trust configuration misunderstood | Make identity, issuer and trust roots explicit and visible in reports |
| Malformed/untrusted documents | Enforce input limits, validate schemas and isolate parser errors |
| Browser demo mistaken for full verifier | Label simulated cryptographic outcomes and link to the native verifier workflow |
| Overlap with existing tools | Focus on correlation, policy explanation and reproducible reports rather than replacing generators/scanners/signers |
| Standards evolve | Version parsers and report schemas; maintain fixtures for supported versions |

## 11. Product boundaries: real, local, simulated and external

| Capability | Product / native CLI | GitHub Pages demo |
|---|---|---|
| SHA-256 of supplied artifact bytes | Real local computation | Real browser computation using Web Crypto |
| Digest format validation | Real | Real |
| Supported JSON evidence structure validation | Real, within documented subset | Real, within the demo subset |
| Subject digest matching | Real | Real |
| Demo policy rules and explanation | Real policy engine | Real representative client-side evaluator |
| SPDX/CycloneDX full supported-subset parsing | Real native implementation | Only the explicitly documented browser subset; unsupported features shown as such |
| Sigstore cryptographic verification | Real, using established verifier libraries and configured trust | Not claimed; sample outcomes are explicitly simulated |
| Network registry lookup / transparency-log access | Optional external integration in a later scope; network use must be explicit | Not required |
| Example valid/mismatch/missing scenarios | Real fixtures processed by the native tool | Fixtures are illustrative inputs, not proof about a live release |

The browser demo must execute meaningful representative logic from visitor-controlled inputs without API keys. Its offline core must not make remote requests. It must never label a simulated signature result as cryptographically verified. Native CLI/service verification remains the authoritative path for full supported cryptographic checks.

## 12. Definition of product readiness

The product specification is ready to guide implementation when:

- The selected product remains SupplyLens as defined by the research decision.
- The MVP is one artifact-centric, evidence-correlation workflow.
- Every user-facing result distinguishes passed, failed, missing, unknown, unsupported and error states.
- Product copy avoids equating signature/provenance validity with software safety.
- The no-credentials Pages journey is useful, interactive, local and honest about its verification boundary.
- Every future implementation issue can map its work to a use case, acceptance scenario and measurable success measure in this document.

## 13. Source decision records

This specification derives its product choice and scope from:

- [Opportunity research](../research/OPPORTUNITY_RESEARCH.md) — market/technical context, concept analysis, trust principles, initial boundaries and delivery outline.
- [Idea comparison](../research/IDEA_COMPARISON.md) — weighted scorecard, selection rationale and first vertical slice.

The research decision selects SupplyLens uniquely at 8.70/10. This specification elaborates that decision; it does not reopen the concept selection or promote a competing concept.
