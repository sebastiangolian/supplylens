# SupplyLens

**Understand the evidence behind a software artifact.**

SupplyLens is an open-source, local-first software supply-chain evidence analyzer. It helps developers inspect whether SBOM and build-provenance documents refer to the same artifact, understand which checks actually ran, and evaluate a small declarative policy without confusing structural validation or digest matching with signer authenticity.

- **GitHub Pages URL (successful deployment recorded):** [https://sebastiangolian.github.io/supplylens/](https://sebastiangolian.github.io/supplylens/)
- **Source repository:** [github.com/sebastiangolian/supplylens](https://github.com/sebastiangolian/supplylens)
- **License:** [MIT](LICENSE)

A successful GitHub Pages deployment is recorded for commit [07e84b5](https://github.com/sebastiangolian/supplylens/commit/07e84b5d689cd4ad751e4b575bf8832be57ff20a) on 17 December 2026. This is deployment evidence for that commit, not an independent browser smoke test of the current page. The demo is a static browser application; it does not call a hosted SupplyLens API.

> **Current implementation, not the end-state vision:** SupplyLens has a Python domain/application library, supported-subset evidence adapters, deterministic policy evaluation and report serialization, plus a React browser playground that computes SHA-256 locally. Native Sigstore verification exists only as an opt-in Python library entry point (`supplylens[sigstore]` extra) for a narrow bundle profile with an explicitly configured trusted root, signer identity and OIDC issuer; the browser playground never verifies signatures. The Python CLI is currently informational, not an end-to-end assessment command.

## The problem

A software release can be accompanied by an SBOM, build provenance and signing material. Those documents can be individually well-formed and still describe a different artifact, omit required evidence, use unsupported formats or make identity claims that have not been authenticated.

SupplyLens makes these distinctions explicit:

- **What was parsed and validated?** Only the documented subset of each supported format.
- **Does the evidence describe this artifact?** Compare the evidence subject SHA-256 with the artifact digest where the runtime can compute or accept it.
- **What does policy conclude?** Evaluate explicit, constrained rules and preserve failed, missing, unknown and unsupported outcomes.
- **What was not checked?** Report capability boundaries rather than implying trust.

SupplyLens is an evidence-correlation and policy-explanation tool. It is not an SBOM generator, vulnerability scanner, malware detector, artifact registry or universal software-safety certification.

## Implemented capabilities

### Python package

The Python library currently provides:

- immutable domain values and validation for artifact, digest, evidence, policy and assessment facts;
- an in-memory application pipeline with explicit processing outcomes;
- supported-subset JSON adapters for SPDX 2.3, CycloneDX 1.5/1.6, in-toto Statement v1 and SLSA Provenance v1;
- normalization and comparison of supplied artifact/evidence digest values;
- deterministic declarative policy evaluation;
- versioned assessment/digest report projection and canonical JSON serialization;
- stable error and diagnostic codes.

The Python package does **not** currently hash artifact files, read artifact/evidence files as an end-to-end assessment workflow, or verify signatures. Its digest model validates and normalizes supplied digest values; it does not calculate them from bytes.

### Browser playground

The published Pages application at [the project URL](https://sebastiangolian.github.io/supplylens/) is designed to run in the visitor's browser and provides:

- local artifact selection or editable artifact text;
- real SHA-256 calculation over the selected bytes using the browser Web Crypto API;
- JSON parsing and validation of the interactive CycloneDX and in-toto/SLSA evidence subsets;
- evidence-subject digest comparison against the digest calculated for the current artifact;
- constrained, deterministic policy evaluation;
- per-check explanations, execution trace and JSON report export.

The browser demo does not upload the selected artifact to a SupplyLens backend. Its bundled sample evidence is educational example data, not evidence from a real publisher or build.

### Supported evidence subsets

| Format | Implemented subset | Important boundary |
|---|---|---|
| SPDX | SPDX 2.3 JSON | Python adapter; exactly one described package is used as the artifact subject; SHA-256 subject checksum extraction |
| CycloneDX | JSON 1.5 and 1.6 | `metadata.component` is the subject; SHA-256 subject hashes |
| in-toto | Statement v1 | One subject, SHA-256 digest and object-valued predicate; unsupported predicate semantics remain unsupported |
| SLSA | Provenance v1 predicate in an in-toto Statement v1 | One subject plus required build type and builder identifier |

These are intentionally bounded subsets, not claims of complete conformance to the upstream standards. The browser playground currently exposes CycloneDX and SLSA/in-toto editors; SPDX support is in the Python adapter, not an interactive browser input.

## Trust boundary and limitations

| Capability | Python library | Browser playground | CLI |
|---|---|---|---|
| Validate/normalize supplied digest values | Yes | Yes | No assessment workflow |
| Hash selected artifact bytes | No | Yes, SHA-256 via Web Crypto | No |
| Parse supported evidence subsets | Yes | Yes, narrower interactive subset | No assessment workflow |
| Compare evidence subject digest with artifact digest | Yes, supplied values | Yes, against locally computed digest | No assessment workflow |
| Evaluate declarative policy | Yes | Yes, constrained demo rules | No assessment workflow |
| Export assessment JSON | Library serializer | Browser-demo report download | No report command |
| Verify Sigstore signature/certificate chain | Yes, opt-in `supplylens[sigstore]` extra, supported profile only | No | No |
| Verify Rekor inclusion/trusted roots | Yes, against an explicitly configured local trusted root | No | No |
| Authenticate issuer/signer identity | Yes, exact configured identity and OIDC issuer | No; issuer rule remains `unknown` | No |
| Local HTTP API / hosted backend | No | No backend required | No |

Important interpretation rules:

- A successful JSON parse is not schema or semantic validation.
- A supported document is not automatically bound to the selected artifact.
- A digest match establishes equality of the compared digest values; it does not authenticate the producer.
- A provenance builder or issuer string is a claim, not proof of identity.
- The browser's signature controls are illustrative UI state only; they do not participate in assessment or establish cryptographic validity.
- The browser report identifies its execution mode as `browser_demo` and cryptographic verification as `not_performed`.
- A policy pass is not a statement that software is benign, vulnerability-free or safe to execute.

The browser currently limits an artifact to **10 MiB**, each evidence document to **2 MiB**, the policy document to **1 MiB**, and the policy to **100 rules**. The playground has one SBOM field and one provenance field; each accepts a single JSON object. Oversized input is rejected before it is parsed. Scenario JSON files can be exported and imported locally; imports are validated against the same limits. Web Crypto must be available in the browser context.

## Screenshots and demo

The repository has a successful Pages deployment record for the URL above. The rendered page has not been independently browser-smoke-tested as part of this documentation change.

There are currently no committed, verifiable screenshot or demo-GIF assets in the repository. No mock image is presented as a product screenshot. A screenshot should be added once an actual browser capture of the deployed interface is available.

## Architecture

SupplyLens is a monorepo with two separate execution paths:

```text
.
├── apps/web/                 # React + TypeScript browser playground
├── packages/supplylens/      # Python domain/application package and CLI
├── contracts/                # Versioned JSON Schemas, examples and test vectors
├── packages/supplylens/tests/ # Python package tests
├── apps/web/e2e/              # Playwright browser journeys
├── docs/                     # Architecture, domain, security and roadmap
├── research/                 # Product and opportunity research
├── scripts/                  # Site and repository validation
├── .github/workflows/        # CI, documentation, research and Pages
├── pyproject.toml            # Python package and tooling
├── package.json              # Root JavaScript workspace commands
└── uv.lock / package-lock.json
```

- **Python path:** domain model → application pipeline → evidence adapters / policy engine → report projection and serialization.
- **Browser path:** React UI → browser-only engine → Web Crypto and supported-subset evidence/policy checks → browser-demo report.
- **Contracts and fixtures:** shared versioned shapes and deterministic examples help keep runtimes aligned where their capabilities overlap.

The browser app does not call the Python package or a local/hosted HTTP API. The architecture documents include future design proposals; they must not be read as proof that the proposed API exists. The native Sigstore verifier is a library function (`supplylens.adapters.verify_sigstore_bundle`), described in [ADR 0007](docs/adr/0007-native-sigstore-verifier.md).

Further reading: [Getting started](docs/GETTING_STARTED.md) · [Development guide](docs/DEVELOPMENT.md) · [Implemented architecture](docs/IMPLEMENTED_ARCHITECTURE.md) · [Target architecture proposal](docs/ARCHITECTURE.md) · [API and JSON contracts](docs/API_CONTRACTS.md) · [GitHub Pages deployment](docs/GITHUB_PAGES.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Contribution guide](docs/CONTRIBUTING.md) · [Product specification](docs/PRODUCT_SPEC.md) · [Domain model](docs/DOMAIN_MODEL.md) · [Repository structure](docs/REPOSITORY_STRUCTURE.md) · [Playground execution boundary](docs/DEMO_PLAYGROUND.md) · [Security, privacy and trust boundaries](docs/SECURITY_RELIABILITY.md) · [Roadmap](docs/ROADMAP.md) · [Architecture decisions](docs/adr/).

## Technology stack

| Area | Technology |
|---|---|
| Native library | Python 3.12+, setuptools, uv |
| Browser UI | React 19, TypeScript 6, Vite 8 |
| Browser integrity hashing | Web Crypto API |
| Python quality | pytest, Ruff, mypy |
| Web quality | Vitest, ESLint, Prettier, TypeScript |
| CI / publishing | GitHub Actions, GitHub Pages |
| Contracts | JSON Schema |

Dependency versions are locked in `uv.lock` and `package-lock.json`.

## Requirements

- Python **3.12 or newer**
- [uv](https://docs.astral.sh/uv/)
- Node.js **22.13 or newer**
- npm **10.9 or newer**

## Quick start

Clone the repository and enter its root directory:

```bash
git clone https://github.com/sebastiangolian/supplylens.git
cd test
npm ci
uv sync --locked --all-groups
```

Start the browser application:

```bash
npm run dev
```

Vite prints the local development URL in the terminal. The browser playground runs independently of the Python package; no API key or backend is required.

Inspect the currently available Python CLI:

```bash
uv run supplylens --help
uv run supplylens --version
uv run supplylens info
```

The CLI currently provides help, version and informational output. It does not expose an `assess` command.

## Commands

Run root commands from the repository root.

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run preview` | Preview the production web build |
| `VITE_BASE_PATH=/supplylens/ npm run build:web` | Build the frontend for the repository GitHub Pages subpath |
| `npx playwright test --config apps/web/playwright.config.ts` | Build and test the production frontend under `/supplylens-preview/` (after installing the pinned Playwright tooling used by CI) |
| `npm run format` | Apply Prettier and Ruff formatters |
| `npm run format:check` | Check formatting without modifying files |
| `npm run lint` | Run ESLint and Ruff |
| `npm run typecheck` | Run TypeScript and strict mypy |
| `npm run test` | Run Vitest and pytest |
| `npm run build` | Build the static web app and Python distributions |
| `npm run check` | Run the complete format, lint, type, test and build gate |

Useful focused Python commands:

```bash
uv run ruff check packages/supplylens
uv run ruff format --check packages/supplylens
uv run mypy
uv run pytest
uv build
```

## Tests and continuous integration

The root `npm run check` command runs:

1. Prettier and Ruff formatting checks;
2. ESLint and Ruff linting;
3. TypeScript and mypy type checks;
4. Vitest and pytest suites;
5. the web production build and Python distribution build.

GitHub Actions also runs separate documentation and research validation, browser/accessibility checks and the GitHub Pages build/deployment workflow. Pull-request validation builds the site but does not publish it; deployment runs on pushes to `main`.

To reproduce the main local quality gate:

```bash
npm ci
uv sync --locked --all-groups
npm run check
```

## GitHub Pages deployment

The configured GitHub Pages project URL is [https://sebastiangolian.github.io/supplylens/](https://sebastiangolian.github.io/supplylens/). A successful deployment is recorded for commit `07e84b5d689cd4ad751e4b575bf8832be57ff20a` on 17 December 2026; this record does not independently verify the current rendered page.

The Pages workflow uses the base path supplied by GitHub Pages. For a local preview build under a non-root path, for example:

```bash
VITE_BASE_PATH=/supplylens-preview/ npm run build:web
python scripts/validate_site.py --base-path /supplylens-preview/
```

A repository administrator must configure **Settings → Pages → Build and deployment → Source → GitHub Actions** before the first deployment. The successful deployment linked above confirms that this configuration was already effective for that deployment.

Do not put secrets in `VITE_*` variables: Vite embeds them in public client-side assets.

## Security and privacy

- Treat artifact, evidence and policy inputs as untrusted.
- Do not commit credentials, private keys, production trust roots, private artifacts or personal data.
- The browser demo processes visitor-selected artifact bytes locally and does not upload them to a SupplyLens backend.
- Do not infer signer authenticity from parser success, evidence presence, a digest match or an editable identity claim.
- Keep `passed`, `failed`, `missing`, `unknown`, `unsupported`, `error` and `not_applicable` distinct.
- Do not treat policy success as a universal software-safety verdict.

See [SECURITY.md](SECURITY.md) for vulnerability reporting and supported security practices.

## Roadmap

The [implementation roadmap](docs/ROADMAP.md) is a plan, not a feature list. The current delivered slice includes the Python domain/application baseline and a limited browser playground. The following remain future work or are not yet available as end-to-end product workflows:

- native artifact-file hashing and file-based assessment workflow in Python;
- Sigstore verification beyond the supported profile (DSSE attestations, bundle v0.1, key-based bundles) and a CLI command for it;
- a usable assessment CLI and optional local HTTP API;
- broader standard/version coverage and additional evidence integrations;
- further hardening and release-readiness work.

The roadmap's milestone exit criteria, not a UI control or architecture diagram, determine when a capability can be called complete.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) before making changes. For changes to trust boundaries, supported standards, report semantics, policy behavior or deployment architecture, consult the accepted [Architecture Decision Records](docs/adr/).

## License

SupplyLens is released under the [MIT License](LICENSE).
