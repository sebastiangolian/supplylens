# Contributing to SupplyLens

Thank you for helping improve SupplyLens. The project is an artifact-centric software supply-chain evidence analyzer. Contributions should make evidence assessments more explainable and reproducible without overstating what has been verified.

## Before opening a change

1. Read the [product specification](docs/PRODUCT_SPEC.md), [architecture](docs/ARCHITECTURE.md), [repository structure](docs/REPOSITORY_STRUCTURE.md) and relevant [Architecture Decision Records](docs/adr/).
2. Check the existing issues and roadmap so work stays within an agreed scope.
3. For changes to trust boundaries, supported standards, report semantics, policy behavior or deployment architecture, propose or update an ADR before implementation.

## Contributor documentation

For the step-by-step setup, see [Getting started](docs/GETTING_STARTED.md). Day-to-day commands and CI reproduction are in the [development guide](docs/DEVELOPMENT.md); current runtime boundaries are in the [implemented architecture](docs/IMPLEMENTED_ARCHITECTURE.md). Public Python and JSON interfaces are documented in [API and contracts](docs/API_CONTRACTS.md). Deployment details and common failures are covered by [GitHub Pages deployment](docs/GITHUB_PAGES.md) and [troubleshooting](docs/TROUBLESHOOTING.md).

## Development environment

Requirements:

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- Node.js 22.13 or newer
- npm 10.9 or newer

From the repository root:

```bash
npm ci
uv sync --locked --all-groups
```

Start the web application:

```bash
npm run dev
```

The Python package and CLI are available in the locked uv environment:

```bash
uv run supplylens --help
```

## Quality checks

Run the complete local CI gate before submitting:

```bash
npm run check
```

The gate runs:

| Area | Command | Purpose |
|---|---|---|
| Formatting | `npm run format:check` | Prettier and Ruff formatting |
| Lint | `npm run lint` | ESLint and Ruff |
| Types | `npm run typecheck` | TypeScript and strict mypy |
| Tests | `npm run test` | Vitest and pytest |
| Production builds | `npm run build` | Static web build and Python wheel/sdist |

To apply formatters, run `npm run format`. Focused scripts are also available in the root `package.json`.

## Pull request expectations

- Use a focused branch and a pull request; do not push directly to the default branch.
- Explain the problem, approach, relevant issue, and user-visible or architectural impact.
- Include tests for new behavior, edge cases and failure states.
- Update documentation, schemas, fixtures and ADRs when their contracts or assumptions change.
- Keep dependencies pinned and commit both `package-lock.json` and `uv.lock` when dependency metadata changes.
- Keep the PR small enough to review. Do not mix unrelated refactors.

## Security, evidence and privacy

- Never include secrets, private keys, production trust roots, real private artifacts or personal data.
- Treat all supplied evidence and policies as untrusted input.
- Do not equate parse success, evidence presence or digest matching with cryptographic authenticity.
- Do not map `missing`, `unknown` or `unsupported` to `passed` or `verified`.
- Browser-demo signature scenarios must remain visibly simulated. Native Sigstore verification exists only in the Python `supplylens[sigstore]` extra for the supported profile and an explicit trust configuration; the browser path has none. Do not describe browser controls as verification, and never weaken the verifier's fail-closed outcomes.
- Do not add telemetry, upload workflows, implicit network access or executable policy scripts without an explicit product/architecture decision.

## Code style

Follow the repository-wide instructions in [AGENTS.md](AGENTS.md). Prefer explicit types, pure domain functions, small adapters, deterministic output and accessible UI. Keep user-facing explanations precise about evidence, trust configuration and limitations.

## License

By contributing, you agree that your contributions are provided under the repository's MIT License.
