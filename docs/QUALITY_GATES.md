## 7. Bootstrap quality commands

The initial repository bootstrap implements a blocking baseline for both maintained application components. From the repository root, `npm run check` executes:

1. Prettier format verification for frontend source/configuration and Ruff format verification for the Python package.
2. ESLint (TypeScript and React Hooks rules) and Ruff linting.
3. TypeScript strict type checking and strict mypy checking of the Python package source.
4. Vitest frontend unit/render smoke tests and pytest Python package/CLI tests.
5. A production Vite build and Python wheel/source-distribution build.

The individual commands are documented in [frontend development](FRONTEND_DEVELOPMENT.md) and [Python development](PYTHON_DEVELOPMENT.md). CI wiring is intentionally delivered in the dedicated CI implementation step. This bootstrap baseline does not claim that the broader contract, adapter, security, fuzz, offline, accessibility or browser E2E gates in this document have already been implemented.
