# SupplyLens policy schema v1

SupplyLens evaluates policies as bounded data, never as executable code. The
Python evaluator accepts schema version `1` and the closed requirement
vocabulary below. Unknown requirements, extra/missing parameters and unknown
schema versions are rejected with a stable domain error.

## Rule shape

A rule has a stable `rule_id`, a requirement identifier, a `required` flag,
and a flat set of string parameters. There are no expressions, templates,
imports, scripts, nested predicates or user-defined operators.

| Requirement | Required parameters | Meaning |
|---|---|---|
| `evidence.required` | `kind`: `sbom`, `provenance` or `signature_bundle` | Require at least one supplied document of that kind that parsed and passed supported structural validation |
| `digest.match` | none | Compare all supplied evidence subject digests with the artifact using shared algorithms; a mismatch fails, missing subjects remain missing, and incomparable algorithms remain unknown |
| `schema.valid` | `kind`: supported evidence kind | Require all supplied documents of that kind to pass supported schema validation |
| `provenance.present` | none | Require provenance evidence that parsed and passed supported structural validation |
| `issuer.identity` | `issuer`: exact configured issuer identifier | Require a native verifier result with `verified` authenticity and an exact issuer identity match |

## Result semantics

Every rule yields a stable reason code, status, explanation and sorted evidence
references. Rule results retain policy declaration order. The same policy and
normalized context therefore produce byte-for-byte equivalent logical results.

Overall status precedence is `error`, `failed`, `unsupported`, `missing`,
`unknown`, then `passed`. Optional rules are reported as
`not_applicable` and do not affect the aggregate. An empty policy is invalid.

Issuer identity is never inferred from untrusted provenance JSON. The identity
field is eligible for comparison only when a separate native verifier marks
authenticity as `verified`. An unverified or unavailable identity yields
`unknown`, not a pass. A policy pass means only that the configured rules
passed; it is not a universal software-safety verdict.

## Resource bounds

- At most 100 rules per policy.
- At most 8 scalar parameters per rule.
- Rule IDs are limited to 128 characters; requirement identifiers to 64.
- Parameter keys are limited to 64 characters and values to 512.
- At most 1,000 evidence facts per evaluation context.
- No recursive expression language or user-provided executable content exists.
