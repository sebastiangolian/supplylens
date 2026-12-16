# Frontend development

The browser application lives in `apps/web` and uses React, TypeScript and Vite. The repository root owns the npm workspace and committed `package-lock.json`.

## Requirements and setup

- Node.js 22.12.0 or newer
- npm 10.9.0 or newer

From the repository root:

```bash
npm ci
npm run dev
npm run typecheck
npm run build
npm run preview
```

## Product name and GitHub Pages base path

The application display name and Vite base path are build-time settings:

- `VITE_APP_NAME` controls the HTML document title and visible product name. Defaults to `SupplyLens`.
- `VITE_BASE_PATH` controls the Vite public base path. Defaults to `/` for root hosting.

Copy `.env.example` to `.env.local` for local overrides. For a GitHub Pages project site, set `VITE_BASE_PATH` to the desired absolute path with leading and trailing slashes, for example `/your-project/`. The path is deliberately not inferred from the repository name. A custom-domain/root deployment uses `/`.

Example:

```bash
VITE_APP_NAME="SupplyLens Demo" VITE_BASE_PATH="/your-project/" npm run build
```

The Vite config rejects relative paths and protocol-relative paths. The static build has no Python runtime or hosted backend dependency.
