# ADR 0004: Integrate established evidence standards through adapters

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

Supply-chain evidence spans different document families and evolves over time. SupplyLens must correlate artifact identity, component inventories, build provenance and signing evidence without inventing competing formats or treating syntactic validity as trust. Full standards coverage would make the MVP too broad and difficult to verify.

## Decision

- Use **SPDX** and **CycloneDX** as supported SBOM families, with a documented, versioned subset for the MVP.
- Use **in-toto Statement** structures and a documented **SLSA provenance** predicate subset for provenance.
- Use **Sigstore bundle/profile** support through established native verifier libraries for cryptographic signature and identity checks.
- Isolate each family behind an adapter that maps supported input into normalized internal evidence types.
- Preserve source format/version and unsupported-feature diagnostics in reports.
- Bind every supported subject to the digest computed from the exact selected artifact bytes.
- Treat unsupported versions, predicates, algorithms and bundle profiles as unsupported/unknown, never as implicitly valid.
- Maintain a compatibility matrix and conformance fixtures for each supported subset.

## Alternatives considered

1. **Invent a SupplyLens evidence format:** rejected because it would duplicate established standards and reduce interoperability.
2. **Accept arbitrary versions and predicates heuristically:** rejected because permissive interpretation can create false trust.
3. **Support every standard feature in MVP:** rejected as an unbounded scope and a difficult compatibility commitment.
4. **Treat SBOM/provenance presence as proof of trust:** rejected because evidence can be incomplete, untrusted or bound to another artifact.

## Consequences

- Adapter boundaries isolate format churn and parser-specific behavior from the domain model.
- The product must publish exact supported versions, fields and predicates; documentation alone is not a substitute for tests.
- A document can be syntactically valid yet unsupported, semantically invalid or not bound to the artifact.
- Native cryptographic verification remains separate from parsing and subject matching.
- New formats or predicates require fixtures, compatibility review and an explicit scope decision.
