# Idea comparison and flagship decision

**Date:** 2026-12-16  
**Decision:** SupplyLens — Open-Source Software Supply Chain Evidence Analyzer  
**Status:** Selected as the single flagship direction for the portfolio project.

## Weighted scorecard

All criterion scores use a 1–10 scale. The weighted total is the sum of each score multiplied by its weight.

| Rank | Concept | Innovation 20% | CV impact 20% | Technical depth 15% | Usefulness 15% | Pages demo 15% | Feasibility 10% | OSS potential 5% | Weighted total |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **SupplyLens** | 8 | 9 | 9 | 9 | 9 | 8 | 9 | **8.70** |
| 2 | AgentGuard | 9 | 9 | 9 | 8 | 9 | 7 | 9 | **8.65** |
| 3 | DevReplay | 9 | 9 | 10 | 8 | 9 | 5 | 8 | **8.55** |
| 4= | ABI Compass | 8 | 9 | 9 | 8 | 9 | 8 | 8 | **8.50** |
| 4= | EvalForge | 8 | 9 | 9 | 8 | 9 | 7 | 10 | **8.50** |
| 6 | CI Sentinel | 7 | 8 | 8 | 9 | 10 | 9 | 9 | **8.40** |
| 7 | MCP Observatory | 8 | 8 | 8 | 8 | 9 | 8 | 9 | **8.20** |
| 8 | CloudCost Lab | 7 | 7 | 8 | 8 | 10 | 9 | 8 | **8.00** |

## Formula and arithmetic audit

Weights sum to 100%:

\[
20 + 20 + 15 + 15 + 15 + 10 + 5 = 100
\]

Weighted total:

\[
T = 0.20I + 0.20C + 0.15D + 0.15U + 0.15P + 0.10F + 0.05O
\]

Independent arithmetic using the displayed integer scores:

| Concept | Calculation | Total |
|---|---|---:|
| SupplyLens | 1.60 + 1.80 + 1.35 + 1.35 + 1.35 + 0.80 + 0.45 | **8.70** |
| AgentGuard | 1.80 + 1.80 + 1.35 + 1.20 + 1.35 + 0.70 + 0.45 | **8.65** |
| DevReplay | 1.80 + 1.80 + 1.50 + 1.20 + 1.35 + 0.50 + 0.40 | **8.55** |
| ABI Compass | 1.60 + 1.80 + 1.35 + 1.20 + 1.35 + 0.80 + 0.40 | **8.50** |
| EvalForge | 1.60 + 1.80 + 1.35 + 1.20 + 1.35 + 0.70 + 0.50 | **8.50** |
| CI Sentinel | 1.40 + 1.60 + 1.20 + 1.35 + 1.50 + 0.90 + 0.45 | **8.40** |
| MCP Observatory | 1.60 + 1.60 + 1.20 + 1.20 + 1.35 + 0.80 + 0.45 | **8.20** |
| CloudCost Lab | 1.40 + 1.40 + 1.20 + 1.20 + 1.50 + 0.90 + 0.40 | **8.00** |

**Audit result:** all totals recalculate correctly. SupplyLens is the unique winner at 8.70; there is a tie for fourth place, but no tie for first.

## Shortlist comparison

| Concept | Strongest reason to choose it | Main reason it did not win |
|---|---|---|
| SupplyLens | Combines standards-based security engineering, tangible user value, explainable decisions and a credible demo. | Requires disciplined scope and careful trust semantics. |
| AgentGuard | Strong novelty and high relevance to agent security. | Broad threat surface; difficult to make strong security claims safely as a solo project. |
| DevReplay | Exceptional systems depth and compelling debugging workflow. | Cross-platform process capture and deterministic replay make the MVP risky. |
| ABI Compass | Deep Python/native tooling and a timely compatibility challenge. | More specialized audience and ecosystem dependence. |
| EvalForge | Clear AI engineering relevance and strong open-source contribution potential. | Crowded category; benchmark/evaluator validity is hard to establish. |
| CI Sentinel | Highly demonstrable and broadly useful to maintainers. | Many established CI analytics and test-report products. |
| MCP Observatory | Timely interoperability problem and excellent protocol demo. | Protocol churn and overlap with official inspector tooling. |
| CloudCost Lab | Excellent browser-only interactivity and manageable MVP. | Easier to replicate and less distinctive as a flagship engineering project. |

## Why SupplyLens wins

1. **Engineering depth:** it requires exact digest binding, standard document parsing, attestation semantics, cryptographic verification, trust configuration and policy evaluation.
2. **Portfolio signal:** it demonstrates security, Python, API/CLI design, typed data modeling, test engineering, CI and frontend visualization in one coherent project.
3. **Practical utility:** release consumers need to understand not just whether a signature exists, but whether it authenticates the exact artifact and whether the evidence satisfies a declared policy.
4. **Demonstrability:** GitHub Pages can present realistic valid, mismatched and incomplete evidence fixtures with an interactive evidence graph and policy editor. The demo can remain static without pretending to perform cryptographic verification in the browser.
5. **Feasibility:** a narrow generic-blob/Python-wheel MVP can reuse established verification libraries and standards rather than building signing infrastructure or vulnerability intelligence.
6. **Open-source leverage:** SPDX, CycloneDX, SLSA, in-toto and Sigstore are existing interoperable foundations. The project's contribution is connecting and explaining them.

## Score interpretation and caveats

- The scorecard is a comparative decision aid, not a market-size estimate or empirical user study.
- CV impact and innovation scores are portfolio judgments; they depend on implementation quality, documentation and a working demo.
- Feasibility estimates assume a solo developer and a deliberately constrained MVP.
- Scores should be revisited if user interviews, technical spikes or ecosystem changes materially alter assumptions.
- The source-backed context and concept-level assumptions are documented in [OPPORTUNITY_RESEARCH.md](OPPORTUNITY_RESEARCH.md).

## Explicit decision record

**Decision ID:** ADR-001  
**Decision date:** 2026-12-16  
**Status:** Accepted for project planning  
**Selected direction:** SupplyLens — Open-Source Software Supply Chain Evidence Analyzer.

**Initial product boundary:** verify and correlate evidence supplied for one exact artifact; produce a policy-driven, explainable report. Do not build a vulnerability database, signing authority, malware scanner or universal registry integration in the first release.

**First vertical slice:** generic artifact digest + Python wheel fixture + SBOM + SLSA/in-toto provenance + Sigstore verification + JSON report. Follow with an interactive static demo.

**Success criteria for the first implementation milestone:**
- Correctly detect evidence bound to the exact artifact digest.
- Distinguish valid, invalid, missing and unsupported evidence without conflating them.
- Parse a documented subset of SPDX and CycloneDX.
- Verify supported provenance/signature material using established libraries.
- Produce deterministic JSON and human-readable explanations.
- Include positive, negative, malformed and incomplete fixtures in automated tests.

**Alternatives considered:** all seven other concepts in the scorecard. They remain valid future projects or independent tools, but none is selected as a co-winner.

**Final decision:** build SupplyLens, and only SupplyLens, as the flagship project.
