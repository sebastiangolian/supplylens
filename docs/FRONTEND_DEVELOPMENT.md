# Frontend development

The browser application lives in `apps/web` and uses React, TypeScript and Vite. The repository root owns the npm workspace and committed `package-lock.json`.

## Requirements and setup

- Node.js 22.13.0 or newer
- npm 10.9.0 or newer

From the repository root:

```bash
npm ci
npm run dev
```

## Quality checks

Run the complete cross-project quality gate from the repository root:

```bash
npm run format
npm run format:check
npm run lint
npm run typecheck
npm run test
npm run build
npm run check
```

The frontend uses Prettier for formatting, ESLint with the TypeScript and React Hooks recommended rules for linting, TypeScript strict mode for static checks, and Vitest for unit/component-render smoke tests. The Python package uses Ruff, mypy and pytest. The production build command builds both the static frontend and the Python source distribution/wheel.

## Product name and GitHub Pages base path

The application display name and Vite base path are build-time settings:

- `VITE_APP_NAME` controls the HTML document title and visible product name. Defaults to `SupplyLens`.
- `VITE_BASE_PATH` controls the Vite public base path. Defaults to `/` for root hosting.

Copy `apps/web/.env.example` to `apps/web/.env.local` for local overrides. For a GitHub Pages project site, set `VITE_BASE_PATH` to the desired absolute path with leading and trailing slashes, for example `/your-project/`. The path is deliberately not inferred from the repository name. A custom-domain/root deployment uses `/`.

Example:

```bash
VITE_APP_NAME="SupplyLens Demo" VITE_BASE_PATH="/your-project/" npm run build:web
```

The Vite config rejects relative paths and protocol-relative paths. The static build has no Python runtime or hosted backend dependency.

### One-time GitHub Pages owner setting

Before the first Pages deployment for this repository, a repository administrator must configure the publishing source:

**Settings → Pages → Build and deployment → Source → GitHub Actions**

This is a one-time owner-side setting; the workflow does not enable Pages or modify repository settings. Once selected, the workflow can publish its static artifact when run for the default branch. Pull-request checks may build and validate the site, but must not deploy it.

The setting is a prerequisite, not evidence of publication. Do not describe the site as live until a successful deployment has been independently confirmed.
