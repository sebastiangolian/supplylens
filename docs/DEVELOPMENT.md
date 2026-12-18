# SupplyLens development guide

This guide describes the checked-in development workflow. Run commands from the repository root unless a section says otherwise.

## Prerequisites and setup

Install Python 3.12+, uv, Node.js 22.13+ and npm 10.9+. Then install locked dependencies:

```bash
npm ci
uv sync --locked --all-groups
```

See [Getting started](GETTING_STARTED.md) for a first local run.

## Workspace layout

- `apps/web/`: React, TypeScript and Vite browser application.
- `packages/supplylens/src/supplylens/domain/`: immutable Python domain types and invariants.
- `packages/supplylens/src/supplylens/application/`: in-memory processing, policy evaluation and report projection.
- `packages/supplylens/src/supplylens/adapters/`: Python evidence-format adapters.
- `contracts/json-schema/`: versioned language-neutral JSON Schemas.
- `fixtures/`: deterministic sample and test data; fixtures are not production attestations.
- `scripts/`: repository, documentation and built-site validation.
- `docs/adr/`: accepted architecture decision records.

The [repository structure reference](REPOSITORY_STRUCTURE.md) and [implemented architecture](IMPLEMENTED_ARCHITECTURE.md) describe boundaries and current ownership.

## Daily commands

| Command | Effect |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run preview` | Preview the built web application |
| `npm run format` | Apply Prettier and Ruff formatters |
| `npm run format:check` | Check formatting without modifying files |
| `npm run lint` | Run ESLint and Ruff |
| `npm run typecheck` | Run TypeScript and strict mypy |
| `npm run test` | Run Vitest and pytest |
| `npm run build` | Build the web app and Python distributions |
| `npm run check` | Run the complete local quality gate |

Focused commands:

```bash
npm run test:web
npm run test:python
npm run lint:web
npm run lint:python
npm run typecheck:web
npm run typecheck:python
uv run pytest
uv run ruff check packages/supplylens
uv run ruff format --check packages/supplylens
uv run mypy
uv build
```

These commands are defined by the root `package.json` and `pyproject.toml`. The Python test configuration discovers tests under `packages/supplylens/tests`.

## Build and preview

```bash
npm run build
npm run preview
```

The root build script runs the web production build and `uv build` for the Python wheel and source distribution. The preview command serves the web build; it does not start a Python service.

## Tests and CI

The main local gate is:

```bash
npm run check
```

It runs formatting checks, ESLint/Ruff, TypeScript/mypy, Vitest/pytest and both production builds. GitHub Actions additionally validates documentation, Mermaid diagrams, links, built Pages assets, browser journeys and accessibility. See the workflow files under [`.github/workflows/`](../.github/workflows/) and [quality gates](QUALITY_GATES.md).

For documentation-specific local validation, use the same pinned Markdown linter and validation scripts as `.github/workflows/docs-validation.yml`:

```bash
python scripts/validate_docs.py
npx --yes markdownlint-cli2@0.18.1
npm install --no-save --package-lock=false mermaid@12.4.1 jsdom@26.1.0 dompurify@3.3.1
node scripts/validate_mermaid.mjs
```

The Markdown linter reads `.markdownlint-cli2.jsonc`, which scopes linting to the maintained README, contributor/security guides, research notes and developer documentation. The documentation workflow also checks external URLs with Lychee; that network check is performed in CI rather than required for an offline local run.

The site validator checks local Markdown links and generated HTML assets. It requires a production build first, using the same base path:

```bash
VITE_BASE_PATH=/supplylens-preview/ npm run build:web
python scripts/validate_site.py --base-path /supplylens-preview/
```

To reproduce the separate browser CI job, follow the exact pinned Playwright setup in [frontend development](FRONTEND_DEVELOPMENT.md). Browser E2E is not an npm script and is not included in `npm run check`.

## Implementation rules

- Keep domain decisions in the Python domain/application layers; do not duplicate them in React presentation components.
- Keep the browser application browser-only. It may use the documented Web Crypto and supported-subset checks, but must not claim native signature or trust-root verification.
- Treat parsing, supported-subset validation, subject digest matching, cryptographic authenticity and policy evaluation as distinct dimensions.
- Preserve `missing`, `unknown`, `unsupported`, `failed` and `error`; never promote indeterminate outcomes to success.
- Keep policies data-only and constrained. Do not execute user-supplied expressions or scripts.
- Update tests, fixtures, JSON Schemas and docs together when a contract changes.
- Propose or update an ADR for changes to trust boundaries, supported standards, report semantics, policy behavior or deployment architecture.

Read [AGENTS.md](../AGENTS.md), [CONTRIBUTING.md](../CONTRIBUTING.md) and relevant [ADRs](adr/) before making changes.
