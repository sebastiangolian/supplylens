# Agent and contributor instructions

These instructions apply to the entire repository.

## Product and architecture boundaries

- Read `docs/PRODUCT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/REPOSITORY_STRUCTURE.md` and the relevant accepted ADRs in `docs/adr/` before changing architecture or security-sensitive behavior.
- Preserve the Python domain/application core as the authoritative native implementation. Keep CLI and any future local API thin; do not duplicate domain decisions in the UI.
- Keep the React/TypeScript application browser-only. The GitHub Pages demo may perform its documented local hashing, supported-subset validation, subject matching and constrained policy evaluation, but must never claim native Sigstore/certificate/transparency verification.
- Treat missing, unknown and unsupported evidence as distinct from passed or verified. Never infer trust from presence or syntactic validity alone.
- Keep schemas and fixtures under their shared repository boundaries. Do not introduce a database, hosted backend, telemetry or network dependency into default local workflows without an ADR/specification change.
- Implement only the scope of the current issue. Do not pre-emptively implement later roadmap features.

## Repository workflow

- Work on a dedicated issue branch and submit changes through a pull request. Never commit directly to the default branch.
- Keep changes focused, preserve existing documentation/research workflows and lockfiles, and update docs/tests when behavior or commands change.
- Do not rewrite history or force-push unless explicitly requested.
- Before finishing, run the relevant checks below and report exactly what ran and what did not.

## Local setup and quality gates

- Requirements: Python 3.12+, uv, Node.js 22.12+, npm 10.9+.
- Install JavaScript dependencies with `npm ci`.
- Install the locked Python development environment with `uv sync --locked --all-groups`.
- Run the full gate with `npm run check`. It includes formatting checks, ESLint/Ruff, TypeScript/mypy, Vitest/pytest and frontend/Python distribution builds.
- Run focused checks where appropriate: `npm run lint`, `npm run typecheck`, `npm run test`, `npm run build`; Python-only commands are exposed as `uv run ruff check packages/supplylens`, `uv run mypy`, `uv run pytest`, and `uv build`.
- Format with `npm run format`; verify formatting with `npm run format:check`.

## Security and privacy

- Never commit credentials, API tokens, private keys, real signing material, production trust roots, private artifacts or personal data. Keep local environment files out of version control; only safe templates may be committed.
- Treat all evidence, manifests, archives and policy input as untrusted. Enforce bounded parsing and safe path handling in future ingestion code.
- Do not add arbitrary policy-code execution, implicit network access or unsafe deserialization.
- Test signing keys/certificates, if ever introduced, must be explicitly test-only and must not be trusted in production.
- Avoid logging artifact contents, secrets or unnecessary user-provided metadata.
- Keep GitHub Actions permissions least-privilege and never expose secrets in logs or source.

## Code conventions

- Python: typed, small domain objects; pure domain logic; Ruff formatting/linting; strict mypy; pytest.
- TypeScript: strict compiler settings; ESLint and Prettier; Vitest. Keep UI components focused and accessible.
- Prefer small, explicit changes over speculative abstractions. Add tests for invariants, negative cases and boundary behavior.
