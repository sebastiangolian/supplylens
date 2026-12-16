# ADR 0005: Use a deterministic declarative policy engine

- **Status:** Accepted for MVP
- **Date:** 2026-12-16
- **Decision owners:** SupplyLens maintainers

## Context

Users need to express what evidence is required for an artifact and understand why an assessment passed, failed or remained incomplete. Executing arbitrary policy code would create a major security boundary, make results harder to reproduce and complicate the browser playground. A simple boolean verdict would conceal missing and unsupported evidence.

## Decision

- Define a constrained, declarative, versioned policy schema; policies contain data and supported operators, never executable code.
- Evaluate policy against normalized assessment findings, not raw untrusted evidence fields.
- Produce per-rule status, reason code, evidence references and human-readable explanation.
- Preserve distinct statuses including `passed`, `failed`, `missing`, `unknown`, `unsupported` and `not_applicable`.
- Missing evidence never passes a required rule by default.
- Policy evaluation is deterministic for the same normalized findings and policy version.
- Apply limits to rule count, nesting, string lengths and supported operators.
- The browser playground implements a deliberately smaller compatible subset and declares its capability profile.

## Alternatives considered

1. **Arbitrary Python/JavaScript policy scripts:** rejected due to code execution risk, non-portability and poor static-demo compatibility.
2. **OPA/Rego as a mandatory runtime dependency:** powerful and expressive, but adds a separate policy language/runtime and complicates the minimal browser implementation.
3. **Single pass/fail boolean:** rejected because it hides missing, unsupported and indeterminate checks.
4. **Hard-coded policy only:** safe but prevents users from exploring requirements and adapting checks to their context.

## Consequences

- Policy schemas and reason codes become versioned public contracts.
- The evaluator remains small, testable and portable across Python and TypeScript.
- The supported operator set must be intentionally limited and expanded through reviewed changes.
- Policy decisions describe satisfaction of selected evidence requirements, not whether software is universally safe.
- Reports must include policy identity/version and explain every required rule's outcome.


## Implemented MVP requirement vocabulary

The Python evaluator implements a closed requirement registry in policy schema
version `1`: `evidence.required`, `digest.match`, `schema.valid`,
`provenance.present`, and `issuer.identity`. Rules accept only documented
scalar parameters; unknown operators, extra parameters and unsupported schema
versions are rejected. Evaluation uses immutable normalized evidence facts,
returns a stable reason code and sorted evidence references per rule, and
preserves policy declaration order. The limits and exact parameter contracts
are documented in [policy-schema-v1.md](../policy-schema-v1.md).

Issuer identity is compared only when a separate native verifier supplies both
`verified` authenticity and a verified issuer identity. A parsed issuer claim
alone is not trusted. Overall aggregation is conservative: error, failure,
unsupported, missing and unknown outcomes take precedence over success.
