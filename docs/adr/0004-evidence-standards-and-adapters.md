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


## MVP compatibility matrix

The initial Python adapter implementation intentionally supports this narrow JSON subset:

| Family | Supported document/version | Required binding/claims | Explicitly unsupported |
|---|---|---|---|
| SPDX | SPDX JSON 2.3 | A single `documentDescribes` package with at least one SHA-256 checksum; top-level packages normalized to name/version | Other SPDX versions/serializations, multiple described packages, non-SHA-256 checksum algorithms |
| CycloneDX | JSON 1.5 and 1.6 | `metadata.component` with at least one SHA-256 hash; top-level components normalized to name/version/purl | Other versions/serializations, nested component expansion, missing metadata component, non-SHA-256 hash algorithms |
| in-toto | Statement v1 | Exactly one `subject` with at least one SHA-256 digest and a JSON-object predicate | Other statement versions, multiple subjects, unknown predicate types |
| SLSA | Provenance predicate v1 carried by in-toto Statement v1 | `buildDefinition.buildType`, `runDetails.builder.id`, and the supported in-toto subject | Provenance v0.2 and other predicate versions/types |

This matrix describes the adapter subset, not complete standards conformance. The adapters preserve stable diagnostic codes for unsupported versions, predicates and subject shapes. A successful parse/normalization does not verify signatures, certificate chains, transparency-log inclusion, builder identity or trust. Authenticity remains `unknown` until a separate native verifier evaluates explicitly configured trust.
