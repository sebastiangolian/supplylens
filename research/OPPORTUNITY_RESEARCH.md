# Opportunity research: open-source flagship project

**Research date:** 2026-12-16  
**Decision:** Select **SupplyLens — Open-Source Software Supply Chain Evidence Analyzer**.  
**Scope:** Phase 1 and Phase 2 only. This document defines and compares opportunities; it does not implement application code.

## Executive summary

Eight distinct opportunities were assessed across AI-agent security, MCP observability, Python packaging, developer workflow replay, software supply-chain security, agent evaluation, cloud-cost education, and CI quality automation. SupplyLens ranks first with a weighted score of **8.70/10**, narrowly ahead of AgentGuard (8.65) and DevReplay (8.55).

SupplyLens turns fragmented release evidence into an explainable, reproducible assessment of a software artifact. Given an artifact (or a digest), SBOM, provenance and signature/attestation material, it checks identity and integrity, parses standard formats, evaluates configurable policy, and presents the evidence and gaps. Its value proposition is not a new SBOM or signing format: it is a transparent evidence correlation and policy explanation layer over established standards.

**Decision record**
- **Chosen:** SupplyLens.
- **Rejected as flagship (not rejected as useful):** AgentGuard, DevReplay, ABI Compass, EvalForge, CI Sentinel, MCP Observatory, CloudCost Lab.
- **Why:** strongest combined usefulness, technical depth, CV signal and credible browser demo; standards-based scope creates a defensible engineering project rather than a thin API wrapper.
- **Primary risk:** scope creep into a full vulnerability database, package registry, or build platform. The MVP must verify evidence supplied by the user and clearly distinguish missing evidence from evidence of compromise.
- **Confidence:** medium. Scores are reasoned estimates, not market measurements; feasibility and adoption assumptions require validation through a small prototype and user feedback.

## Research method and evidence quality

Research was conducted on 2026-12-16. The source set prioritizes standards bodies, official project documentation, maintainers' repositories and first-party engineering material. Each link below is a primary or authoritative reference. Publication dates are stated when available; otherwise the date is the research access date. A source establishes technical context, not proof of market demand.

Evidence labels used below:
- **Fact:** directly supported by a cited standard or first-party source.
- **Assessment:** interpretation of the evidence for product opportunity.
- **Assumption:** an unvalidated product, adoption, or implementation hypothesis.

### Market and technical signals

1. **Software provenance is a defined, machine-verifiable concept.** SLSA describes provenance as verifiable information about where, when and how artifacts were produced, and defines a standard predicate for build provenance [S1, S2]. This supports an interoperable evidence model rather than proprietary metadata.
2. **Artifact identity and provenance matter together.** SLSA requirements call for provenance to identify outputs by cryptographic digest and describe their production [S3]. A report that merely says “signature valid” is insufficient if it does not bind the evidence to the exact artifact.
3. **Signing and attestation verification are practical workflows.** Sigstore documents Cosign verification for artifacts and attestations, including identity and issuer constraints [S4, S5]. This makes verification demonstrable without inventing a signing protocol.
4. **Attestations have a reusable structure.** The in-toto Attestation Framework separates predicate, statement, envelope and bundle [S6]. A product can parse known predicates and retain unknown ones as opaque evidence rather than treating every attestation as a custom format.
5. **SBOM formats are established standards.** SPDX is an international standard (ISO/IEC 5962:2021), with version 3.0 listed as current on the specification page [S7]. CycloneDX is another widely used BOM specification maintained by OWASP [S8]. Supporting both is a concrete interoperability challenge.
6. **The security baseline extends beyond component inventory.** NIST SSDF (SP 800-218, published February 2022) recommends practices integrated into the software development lifecycle [S9]. OpenSSF Scorecard provides automated checks for open-source project security practices [S10]. These are complementary signals, not substitutes for verifying an artifact's own provenance.
7. **Agentic systems add a growing security surface.** OWASP's 2026 Agentic Applications Top 10 identifies risks including agent supply-chain vulnerabilities, tool misuse and identity/privilege abuse [S11]. This creates a strong opportunity for AgentGuard, but the threat model and policy surface are broad.
8. **MCP is an evolving interoperability standard.** The official project announced the 2026-07-28 specification, including protocol-core and authorization changes [S12]. Tool discovery and trace observability are valuable but require tracking protocol evolution and SDK behavior.
9. **Agent quality requires explicit evaluation.** Anthropic's first-party engineering guidance describes building prototypes, creating evaluations, iterating against them and validating in shadow mode [S13]. This supports EvalForge as a real developer workflow, while leaving room for many competing evaluation frameworks.
10. **Python's free-threaded ecosystem is changing.** Python Insider's article “Stable ABI for Free-Threaded Builds” (Petr Viktorin, 2026-12-14) explains the new abi3t Stable ABI for CPython 3.15 and its compatibility trade-offs [S14]. This is a timely, technically deep niche, but its audience is narrower than general supply-chain security.
11. **Observability has mature shared concepts.** OpenTelemetry defines vendor-neutral telemetry signals and instrumentation practices [S15]. MCP Observatory could map protocol-level events into familiar traces, but must avoid leaking secrets and handle sampling/correlation.
12. **Reproducibility is a distinct assurance property.** The Reproducible Builds project documents how independently repeated builds can produce bit-for-bit identical outputs [S16]. Reproducibility can strengthen SupplyLens evidence but is not assumed to be available for every artifact.

### Primary and authoritative source register

| ID | Source | Publication / version | Relevance |
|---|---|---|---|
| S1 | [SLSA Provenance v1.2](https://github.com/slsa-framework/slsa/blob/releases/v1.2/spec/provenance.md) | Approved v1.2; accessed 2026-12-16 | Provenance model and terminology |
| S2 | [SLSA Build Provenance](https://github.com/slsa-framework/slsa/blob/releases/v1.2/spec/build-provenance.md) | Approved v1.2; accessed 2026-12-16 | Standard attestation predicate |
| S3 | [SLSA Build Requirements](https://github.com/slsa-framework/slsa/blob/releases/v1.2/spec/build-requirements.md) | Approved v1.2; accessed 2026-12-16 | Integrity, completeness and authenticity requirements |
| S4 | [Sigstore: Verifying Signatures](https://github.com/sigstore/docs/blob/main/content/en/cosign/verifying/verify.md) | Official docs; accessed 2026-12-16 | Signature and attestation verification |
| S5 | [Sigstore Cosign Quickstart](https://docs.sigstore.dev/quickstart/quickstart-cosign/) | Official docs; accessed 2026-12-16 | Blob/container signing and verification workflow |
| S6 | [in-toto Attestation Framework](https://github.com/in-toto/attestation/blob/main/spec/README.md) | Spec v1.2 shown by project; accessed 2026-12-16 | Attestation data model |
| S7 | [SPDX Specifications](https://spdx.dev/use/specifications/) | SPDX 3.0 listed current; accessed 2026-12-16 | SBOM standard and interoperability |
| S8 | [CycloneDX Specification](https://cyclonedx.org/specification/overview/) | Official specification; accessed 2026-12-16 | Alternative BOM format |
| S9 | [NIST SP 800-218 SSDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf) | Published 2022-02 | Secure development practices |
| S10 | [OpenSSF Scorecard](https://scorecard.dev/) | Official project; accessed 2026-12-16 | Open-source security signals |
| S11 | [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/) | 2026 edition; resource dated 2025-12-09 | Agentic threat landscape |
| S12 | [MCP 2026-07-28 specification announcement](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/blog/content/posts/2026-07-28-spec-ga/index.md) | 2026-07-28 | Protocol evolution and interoperability |
| S13 | [Anthropic: How engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents) | Accessed 2026-12-16 | Agent development and evaluation lifecycle |
| S14 | [Python Insider: Stable ABI for Free-Threaded Builds](https://blog.python.org/2026/12/abi3t/) | 2026-12-14 | abi3t technical opportunity |
| S15 | [OpenTelemetry Documentation](https://opentelemetry.io/docs/) | Official docs; accessed 2026-12-16 | Vendor-neutral observability |
| S16 | [Reproducible Builds](https://reproducible-builds.org/docs/) | Official project docs; accessed 2026-12-16 | Reproducible build evidence |

## Opportunity concepts

The eight concepts below are intentionally different in primary user, problem domain and core workflow. Complexity is an estimate for a credible solo-maintained MVP, not a delivery commitment.

### 1. AgentGuard — Security Gateway for AI Agents

- **Problem:** Agent workflows can invoke tools with broad permissions; prompt injection, tool misuse and identity/privilege abuse create risks that ordinary API gateways do not fully express [S11].
- **Users:** teams deploying internal agents, platform/security engineers, MCP server operators.
- **Solution:** a local-first policy gateway that mediates agent tool calls, applies allow/deny/approval rules, redacts secrets and emits auditable decision records.
- **Differentiation:** explicit capability grants, policy simulation, human approval queue and replayable decision traces rather than only prompt filtering.
- **Stack:** Python/FastAPI core, policy engine (OPA/Rego or a small typed DSL), MCP adapter, SQLite, React/TypeScript UI.
- **Engineering challenges:** preserving protocol semantics, identity propagation, safe secret redaction, latency, policy composition, bypass resistance and secure defaults.
- **GitHub Pages demo:** interactive simulated agent session; users edit policies, run tool-call scenarios and inspect allow/deny/approval decisions. No real credentials or tools required.
- **Complexity:** High (4/5).
- **Roadmap:** M1 simulated policy engine; M2 MCP proxy; M3 approval workflow and audit export; M4 threat test suite and integrations.
- **Competitors / adjacent tools:** Lakera Guard, NVIDIA NeMo Guardrails, Microsoft Prompt Shields, MCP gateway projects. These cover overlapping guardrail or gateway concerns; the proposed differentiation is a small, transparent, developer-operated policy gateway.
- **Risks:** rapidly changing agent frameworks; false positives; security claims that exceed tested coverage; proxy becomes a single point of failure.

### 2. MCP Observatory — Protocol Inspector and Trace Explorer

- **Problem:** developers debugging MCP integrations need to understand tool discovery, request/response behavior, protocol errors, latency and server compatibility as the specification evolves [S12].
- **Users:** MCP client/server developers, platform teams, integration testers.
- **Solution:** capture sanitized MCP sessions, normalize events, validate protocol messages and present correlated traces with timing and error diagnostics.
- **Differentiation:** protocol-aware diagnostics, compatibility matrix and deterministic replay fixtures rather than generic log aggregation.
- **Stack:** TypeScript or Python MCP SDKs, OpenTelemetry data model, local event store, React UI.
- **Engineering challenges:** protocol version drift, streaming, request correlation, transport differences, sensitive payload handling and trace volume.
- **GitHub Pages demo:** preloaded session traces with filters, timeline, protocol validation and “what failed?” explanation.
- **Complexity:** Medium-high (3.5/5).
- **Roadmap:** M1 fixture viewer; M2 live local capture; M3 protocol conformance checks; M4 SDK adapters and export.
- **Competitors / adjacent tools:** MCP Inspector, OpenTelemetry backends, generic API inspectors. The niche is persistent, explainable MCP-specific diagnostics and regression fixtures.
- **Risks:** MCP ecosystem changes quickly; existing official inspector may absorb features; payload capture raises privacy concerns.

### 3. ABI Compass — Python Native Extension Compatibility Analyzer

- **Problem:** Python extension authors face confusing compatibility choices across CPython versions, GIL-enabled/free-threaded builds, Stable ABI and platform wheel tags. abi3t adds a new Stable ABI path with explicit source and compatibility trade-offs [S14].
- **Users:** maintainers of C/C++/Rust Python extensions, packaging engineers, scientific Python teams.
- **Solution:** inspect package metadata, build configuration and native extension symbols; explain ABI compatibility claims and produce a wheel compatibility matrix.
- **Differentiation:** explainable diagnostics connecting source/API usage, build flags, wheel tags and interpreter targets, including abi3t migration guidance.
- **Stack:** Python, packaging/wheel parsers, auditwheel/delocate integration, optional C API scanners, static JSON reports, React UI.
- **Engineering challenges:** platform-specific binary formats, false positives from symbol inspection, evolving CPython ABI rules and native build reproducibility.
- **GitHub Pages demo:** upload-free sample wheel metadata and C snippets; visualize compatible interpreter/platform combinations and explain warnings.
- **Complexity:** High (4/5).
- **Roadmap:** M1 wheel-tag analyzer; M2 build metadata checks; M3 native symbol heuristics; M4 abi3t migration reports.
- **Competitors / adjacent tools:** cibuildwheel, auditwheel, delvewheel, abi3audit, packaging tags. Differentiation is an integrated explainer and compatibility decision report, not replacement of build tools.
- **Risks:** narrow audience; platform-specific analysis complexity; ABI rules may change; static analysis cannot prove runtime safety.

### 4. DevReplay — Deterministic Developer Workflow Recorder

- **Problem:** failures that depend on environment, command order, network responses or tool state are hard to reproduce and share.
- **Users:** individual developers, maintainers, support engineers, CI/platform teams.
- **Solution:** record selected CLI commands, environment metadata and mocked external interactions into a replayable, redacted session bundle.
- **Differentiation:** portable “bug reproduction capsule” with explicit secret filtering, environment diff and deterministic replay boundaries.
- **Stack:** Go or Rust CLI, SQLite/JSONL event format, optional Python adapters, React report viewer.
- **Engineering challenges:** safe capture boundaries, cross-platform process behavior, secret detection, nondeterministic dependencies and sandboxing.
- **GitHub Pages demo:** inspect a sample failed session, compare two runs, scrub environment values and replay a deterministic fixture in-browser.
- **Complexity:** Very high (5/5).
- **Roadmap:** M1 command transcript; M2 redaction and session bundles; M3 fixture-based replay; M4 CI integration and adapters.
- **Competitors / adjacent tools:** Replay.io, rr, asciinema, shell recording, CI artifacts. The differentiation is developer-workflow reproduction across command/environment evidence, not browser-session replay.
- **Risks:** recording can capture secrets; exact replay is impossible for many external systems; broad scope and OS differences threaten feasibility.

### 5. SupplyLens — Open-Source Software Supply Chain Evidence Analyzer

- **Problem:** SBOMs, signatures, attestations and build provenance are separate evidence types. Consumers need to determine whether evidence refers to the exact artifact, whether it is authentic, and what policy requirements remain unmet [S1–S8].
- **Users:** maintainers publishing packages/containers, platform security engineers, open-source consumers, release managers.
- **Solution:** accept an artifact digest plus SBOM and provenance/attestation material; validate schemas and digest binding; verify supported Sigstore signatures; evaluate policy; produce a transparent evidence report.
- **Differentiation:** evidence graph linking artifact → digest → SBOM components → build provenance → signer identity → policy decision, with explainable “verified / failed / missing / unknown” states. It is an analyzer, not a signing authority or vulnerability database.
- **Stack:** Python 3.12+, typed domain model, SPDX/CycloneDX parsers, in-toto/SLSA verification adapters, Sigstore/Cosign integration, CLI + FastAPI, SQLite, React/TypeScript.
- **Engineering challenges:** canonical digest handling, schema evolution, trust-root configuration, offline verification, untrusted input parsing, policy explainability, partial evidence and avoiding false assurance.
- **GitHub Pages demo:** guided sample releases with valid, mismatched and incomplete evidence; interactive evidence graph, policy editor and downloadable JSON report. Demo data is static and clearly labeled; cryptographic verification runs in the CLI/service, not as a fake browser claim.
- **Complexity:** High (4/5).
- **Roadmap:** M1 evidence model + digest validation; M2 SPDX/CycloneDX parsing; M3 SLSA/in-toto and Sigstore verification; M4 policy engine, CLI/API and report UI; M5 CI action and reproducible sample fixtures.
- **Competitors / adjacent tools:** GUAC, Dependency-Track, FOSSA, Syft/Grype, cosign, SLSA verifier, GitHub artifact attestations. These generate, store, scan or verify parts of the evidence chain. SupplyLens differentiates through a compact, user-facing, explainable cross-evidence decision report.
- **Risks:** overlaps mature tools; trust policy is organization-specific; support matrix can expand uncontrollably; signature validity does not prove source code is safe; SBOM completeness is not guaranteed.

### 6. EvalForge — Reproducible Evaluation Harness for AI Agents

- **Problem:** agent quality is often judged through demos or ad hoc prompts; behavior changes can regress silently. First-party engineering guidance emphasizes explicit evaluations and iterative measurement [S13].
- **Users:** agent developers, AI platform teams, QA engineers, open-source framework maintainers.
- **Solution:** versioned scenario suites, deterministic tool mocks, evaluation runners, scorecards and regression comparisons.
- **Differentiation:** portable scenario format and reproducible traces that separate model output, tool behavior and evaluator judgment.
- **Stack:** Python, pytest-style runner, JSON/YAML scenario schema, provider adapters, SQLite, React dashboard.
- **Engineering challenges:** nondeterministic model outputs, evaluator reliability, dataset leakage, cost control, provider abstraction and safe fixture handling.
- **GitHub Pages demo:** compare two sample agent versions across a fixed scenario suite; inspect pass/fail, traces and rubric scores.
- **Complexity:** High (4/5).
- **Roadmap:** M1 static scenario runner; M2 mock tools; M3 provider adapters; M4 regression dashboard and CI action.
- **Competitors / adjacent tools:** promptfoo, DeepEval, Ragas, LangSmith evaluations, OpenAI Evals. Differentiation is a lightweight open scenario format plus tool-interaction replay.
- **Risks:** crowded category; evaluator scores can be misleading; provider API churn; benchmark gaming.

### 7. CloudCost Lab — Interactive Cloud Cost and Architecture Simulator

- **Problem:** developers struggle to connect architecture decisions and usage patterns to cloud bills before deploying.
- **Users:** students, indie developers, architects, FinOps practitioners.
- **Solution:** scenario-based cost simulator with transparent pricing assumptions, workload sliders and architecture trade-off explanations.
- **Differentiation:** educational, reproducible scenario packs with explicit assumptions and sensitivity analysis rather than a cloud-provider billing console.
- **Stack:** TypeScript, static pricing datasets, formula engine, React charts, optional provider price importers.
- **Engineering challenges:** pricing changes, regional dimensions, free tiers, discounts, hidden egress/storage costs and avoiding misleading estimates.
- **GitHub Pages demo:** fully interactive calculator comparing deployment patterns and showing cost sensitivity with assumptions.
- **Complexity:** Medium (2.5/5).
- **Roadmap:** M1 static scenarios; M2 multiple providers; M3 architecture templates; M4 dataset refresh automation.
- **Competitors / adjacent tools:** Infracost, cloud provider calculators, OpenCost. Differentiation is learning-oriented comparison and inspectable scenario assumptions.
- **Risks:** stale pricing; provider-specific complexity; easy to reproduce as a calculator; monetizable user value may be limited.

### 8. CI Sentinel — Portable CI Quality and Reliability Analyzer

- **Problem:** CI pipelines produce scattered test, lint, security and performance signals; maintainers lack a concise view of reliability trends and flaky tests.
- **Users:** maintainers, engineering leads, DevEx/platform teams.
- **Solution:** ingest CI job artifacts and workflow metadata, normalize outcomes, detect flaky patterns and generate an actionable quality report.
- **Differentiation:** local-first, provider-neutral report schema and explainable failure clustering with no mandatory hosted service.
- **Stack:** Python, GitHub Actions adapter, JUnit XML parsers, SQLite, React dashboard.
- **Engineering challenges:** inconsistent report formats, flaky-test classification, noisy signals, workflow permissions and longitudinal data retention.
- **GitHub Pages demo:** load sample JUnit/workflow fixtures and explore trends, flaky candidates and failure clusters.
- **Complexity:** Medium (3/5).
- **Roadmap:** M1 JUnit parser; M2 GitHub Actions ingestion; M3 flaky detection; M4 provider-neutral adapters and annotations.
- **Competitors / adjacent tools:** Allure, ReportPortal, BuildPulse, Datadog CI Visibility, GitHub Actions insights. Differentiation is a small open report format and offline analysis.
- **Risks:** crowded DevEx space; flaky classification requires historical data; CI provider APIs and permissions add maintenance burden.

## Comparison and scoring method

Seven criteria are scored from 1 (weak) to 10 (excellent). Scores are **comparative judgments** based on the source-backed technical context, the defined MVP and the portfolio objective; they are not user research or measured market data.

| Criterion | Weight | Scoring interpretation |
|---|---:|---|
| Innovation | 20% | Distinctive synthesis or useful new workflow, not merely a wrapper |
| CV impact | 20% | Demonstrates relevant, recognizable engineering skills and a coherent flagship story |
| Technical depth | 15% | Non-trivial architecture, standards, security, correctness or systems challenges |
| Usefulness | 15% | Clear recurring problem and identifiable users |
| Pages demonstrability | 15% | Credible interactive, self-contained browser demonstration |
| Feasibility | 10% | Achievable solo MVP with controlled dependencies and scope |
| Open-source potential | 5% | Reusable formats, contributors, integrations and community value |

Weighted score formula:

\[
\text{Total} = 0.20I + 0.20C + 0.15T + 0.15U + 0.15P + 0.10F + 0.05O
\]

where each letter is the corresponding 1–10 criterion score. The result is out of 10. Scores are calculated from unrounded criterion values (all values here are integers).

## Selection rationale

SupplyLens wins because it balances a meaningful security problem with a bounded first release and a strong demonstration path. It can show deep engineering work: digest correctness, typed evidence models, standards parsing, signature verification, trust configuration, policy evaluation, and explainable outputs. It also gives a reviewer a concrete story: “Given this exact artifact, what evidence supports trusting how it was built?”

AgentGuard is a close second and may be more novel, but its security boundary and rapidly changing agent ecosystem create a larger risk of overclaiming protection. DevReplay offers exceptional systems depth but has the highest solo feasibility risk due to process capture and cross-platform deterministic replay. ABI Compass is timely and technically impressive, but narrower. EvalForge is useful but sits in a crowded evaluation category. CI Sentinel and CloudCost Lab are easier to demo but less differentiated; MCP Observatory is timely but protocol churn and overlap with official tooling weaken its long-term edge.

### Product boundaries for SupplyLens

**In scope for the first credible release**
- Verify user-supplied artifact digest against evidence subjects.
- Parse selected SPDX and CycloneDX versions.
- Parse SLSA provenance and in-toto statements.
- Verify Sigstore bundles/signatures using explicit trust identity and issuer constraints.
- Evaluate a small, documented policy language.
- Explain every result with source evidence and limitations.
- Provide CLI, machine-readable JSON and a static demo.

**Explicitly out of scope initially**
- Vulnerability database or exploitability scoring.
- Malware detection or source-code security review.
- Signing artifacts or operating a certificate authority.
- Claiming an artifact is “safe” based only on valid provenance/signatures.
- Universal support for every SBOM, attestation predicate, registry or build platform.

**Trust and safety principles**
- A valid signature authenticates a signing identity under configured trust; it does not prove benign code.
- Missing evidence is “unknown/missing”, not automatically “failed” or “safe”.
- Policy and trust roots must be explicit, versioned and inspectable.
- Treat SBOMs, attestations and uploaded artifacts as untrusted input; enforce size limits and parser hardening.
- Reports must distinguish cryptographic verification, schema validation, policy compliance and human interpretation.

## Delivery outline

1. **Foundation:** repository architecture, threat model, supported-format matrix, fixture corpus and typed evidence model.
2. **Integrity:** artifact digest calculation, subject matching and deterministic report schema.
3. **Standards:** SPDX/CycloneDX parsing; SLSA provenance and in-toto statement parsing.
4. **Cryptographic verification:** Sigstore bundle/signature verification, explicit issuer/identity policy and offline behavior where supported.
5. **Policy:** small declarative rules, explainable outcomes, test fixtures for valid/invalid/missing evidence.
6. **Interfaces:** CLI first, API second, static GitHub Pages demo backed by curated fixtures.
7. **Hardening:** fuzzing/property tests for parsers, malformed input handling, dependency scanning, CI, docs and release process.

## Assumptions and open questions

- **Assumption:** maintainers and consumers will value a single report correlating existing evidence; this needs validation through interviews or issue discussions.
- **Assumption:** a solo developer can support a useful subset of SPDX, CycloneDX, SLSA and Sigstore without promising complete conformance.
- **Assumption:** a browser demo with curated fixtures is sufficient to explain the product, while real cryptographic verification remains in the CLI/service.
- **Open question:** which artifact ecosystem (OCI images, Python wheels, or generic blobs) should be the first end-to-end vertical slice? Recommendation: generic blob + Python wheel fixtures, then OCI.
- **Open question:** how much verification should be delegated to established Sigstore/SLSA libraries versus implemented directly? Recommendation: delegate cryptography and focus original engineering effort on evidence correlation, policy and explanation.

## Final recommendation

Proceed with **SupplyLens** as the sole flagship project. Begin implementation only after this research phase is accepted. Keep the MVP deliberately narrow: verify the binding and authenticity of supplied evidence for one exact artifact, explain the policy decision, and make the result reproducible. The project's credibility depends more on correctness, transparency and clearly stated limits than on the number of integrations.
