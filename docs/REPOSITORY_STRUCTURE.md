# SupplyLens repository structure

**Status:** This document records intended repository boundaries and includes historical target-layout examples. For the actual checked-in runtime and current package responsibilities, see the [implemented architecture](IMPLEMENTED_ARCHITECTURE.md) and the [documentation index](README.md). In particular, do not infer from a proposed directory tree that a local API, file-assessment CLI or all listed adapters are implemented. The native Sigstore verifier is implemented as `supplylens/adapters/sigstore_verifier.py` with test-only fixtures in `fixtures/sigstore/`.

## Purpose

The layout below is a boundary guide, not a guarantee that every proposed subdirectory or service exists in the current checkout.

This document defines the implementation layout for the first application bootstrap. It translates the accepted product specification and ADRs into clear package boundaries without prematurely implementing the product engine.

## Repository layout

```text
.
├── .github/
│   └── workflows/
│       ├── docs-validation.yml
│       ├── research-validation.yml
│       ├── ci.yml
│       └── pages.yml
├── apps/
│   └── web/                         # React + TypeScript UI and static Pages demo
│       ├── public/
│       ├── src/
│       │   ├── app/                 # Composition, routing and app shell
│       │   ├── features/            # User-facing assessment workflows
│       │   ├── components/          # Reusable presentation components
│       │   ├── adapters/            # Browser-only capabilities (Web Crypto, files)
│       │   └── styles/
│       └── tests/
├── packages/
│   └── supplylens/                  # Python distribution: library and CLI
│       ├── src/supplylens/
│       │   ├── domain/              # Entities, value objects and invariants
│       │   ├── application/         # Use cases and orchestration ports
│       │   ├── adapters/            # Evidence parsers and native verifiers
│       │   ├── policy/              # Deterministic declarative policy evaluator
│       │   ├── reporting/           # Canonical report serialization
│       │   └── cli/                 # CLI entry point and presentation
│       └── tests/
│           ├── unit/
│           ├── contract/
│           └── integration/
├── contracts/
│   ├── json-schema/                 # Versioned language-neutral JSON Schemas
│   └── examples/                    # Small valid/invalid contract examples
├── fixtures/
│   ├── artifacts/                   # Tiny deterministic test artifacts
│   ├── sbom/                        # SPDX and CycloneDX fixtures
│   ├── provenance/                  # in-toto and SLSA fixtures
│   ├── sigstore/                    # Test-only bundles and trust material
│   ├── policies/
│   └── reports/
├── tests/
│   ├── conformance/                 # Cross-runtime contract/semantic cases
│   └── e2e/                         # Browser journeys and CLI workflows
├── docs/
│   ├── adr/
│   └── REPOSITORY_STRUCTURE.md
├── scripts/                         # Repository validation and maintenance
├── pyproject.toml                   # Python project/tool configuration
├── package.json                     # Root orchestration scripts (if needed)
├── package-lock.json
├── README.md
└── ...
```

## Boundary rules

1. **Python owns authoritative native behavior.** The Python package contains the domain model, application use cases, supported standards adapters, native Sigstore verification, policy evaluation and canonical native reports.
2. **The web app is a separate runtime.** `apps/web` contains UI state and browser capabilities only. It must not import Python implementation details or claim native cryptographic verification.
3. **Contracts are the integration boundary.** JSON Schemas under `contracts/json-schema` are versioned public interfaces. Python and TypeScript consume the same schemas/examples; neither runtime owns private copies of report shapes.
4. **Fixtures are shared test data, not production trust.** `fixtures` contains deterministic, clearly labeled test inputs. Any signing keys/certificates are test-only and must never be treated as production trust roots.
5. **Tests follow the boundary.** Package-local tests verify Python internals; web tests verify browser behavior; root conformance tests ensure both runtimes agree where the browser capability profile promises parity.
6. **No arbitrary dependency direction.** Domain code depends on neither CLI, web, filesystem nor transport frameworks. Application services depend on domain abstractions. Adapters implement application ports. CLI and any future local API are thin entry points.
7. **Static demo remains self-contained.** The Pages build bundles the web app and selected public demo fixtures. It does not require the Python package, a hosted API, credentials or uploads.

## Contract and fixture conventions

- Use explicit schema versions in paths and payloads (for example, `assessment-report/v1`).
- Keep fixtures minimal, deterministic and named by scenario, such as `matching-subject.json`, `digest-mismatch.json`, `missing-provenance.json` and `unsupported-predicate.json`.
- Group malformed, unsupported and negative fixtures separately from positive cases where practical.
- Never put real private artifacts, credentials, personal data or production trust material in the repository.
- Every fixture used by conformance tests should have an expected outcome and a short provenance/readme note when its origin is not obvious.

## Tooling and workflow ownership

- Python dependency metadata, tool configuration and its lockfile belong to the Python project configuration.
- Node dependency metadata and `package-lock.json` belong at the repository root to provide one reproducible frontend/tooling install.
- Root scripts provide predictable contributor commands and delegate to the relevant workspace.
- `.github/workflows/ci.yml` validates Python and web code on pull requests; the existing documentation and research workflows remain separate and continue validating their respective assets.
- `.github/workflows/pages.yml` builds and deploys only the static web app, using a configurable product display name and Pages base path rather than assuming the repository is named `test`.

## Why a monorepo

A monorepo keeps the versioned report schemas, representative evidence fixtures and conformance expectations next to both implementations. This reduces contract drift while retaining independent Python and browser dependency graphs and clear ownership boundaries. It also lets a contributor clone one repository and run the complete local validation suite.

## Deliberate non-goals for this structure step

This layout does not select individual parser/verifier libraries, implement evidence processing, define final report fields, or introduce a local API. Those belong to subsequent implementation steps and must remain consistent with ADRs 0001–0006.
