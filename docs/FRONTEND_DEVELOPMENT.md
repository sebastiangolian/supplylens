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

The frontend uses Prettier for formatting, ESLint with the TypeScript and React Hooks recommended rules for linting, TypeScript strict mode for static checks, and Vitest for unit/component-render tests. The Python package uses Ruff, mypy and pytest. The production build command builds both the static frontend and the Python wheel/source distribution.

## Browser end-to-end checks

The Playwright suite is not exposed as an npm script. The CI workflow installs pinned test-only dependencies without changing the lockfile, installs Chromium, and runs the checked-in configuration. To reproduce the browser job from the repository root:

```bash
npm ci
npm install --no-save --package-lock=false @playwright/test@1.57.0 @axe-core/playwright@4.10.2
npx playwright install --with-deps chromium
npx playwright test --config apps/web/playwright.config.ts
```

The suite is separate from `npm run test` and `npm run check`. It covers the product homepage (`apps/web/e2e/homepage.spec.ts`), the interactive playground journeys (`apps/web/e2e/playground.spec.ts`: input changes, digest and evidence-binding changes, invalid input, scenario JSON export/import, report export, external-request isolation and offline interaction) keyboard, focus-visibility, non-text contrast, reduced-motion, axe and responsive checks (`apps/web/e2e/accessibility.spec.ts`) and deterministic layout geometry of the workbench panels and result states at six viewports (`apps/web/e2e/layout.spec.ts`). CI then repeats the focus-contrast, control-boundary and reduced-motion checks three times without retries (output in `test-results/a11y-repeat/`). On failure, CI uploads screenshots, traces and Playwright diagnostics as `homepage-browser-evidence` for 14 days.

## Product name and GitHub Pages base path

The application display name and Vite base path are build-time settings:

- `VITE_APP_NAME` controls the document title and application display name. Its default is `SupplyLens`.
- `VITE_BASE_PATH` controls the Vite public base path. Its default is `/` for root hosting.

The example values are in `apps/web/.env.example`. For local overrides, copy it to `apps/web/.env.local`. For a GitHub Pages project site, set `VITE_BASE_PATH` to the desired absolute path with leading and trailing slashes, for example `/your-project/`. The path is deliberately not inferred from the repository name. A custom-domain/root deployment uses `/`.

Example:

```bash
VITE_APP_NAME="SupplyLens Demo" VITE_BASE_PATH="/your-project/" npm run build:web
```

The Vite config validates the base path. The static build has no Python runtime or hosted backend dependency.

### One-time GitHub Pages owner setting

Before the first Pages deployment for this repository, a repository administrator must configure the publishing source:

**Settings → Pages → Build and deployment → Source → GitHub Actions**

This is an owner-side prerequisite; the workflow does not enable Pages or modify repository settings. Pull-request checks build and validate the site but do not deploy it.

A successful workflow deployment confirms that GitHub accepted and published the artifact. It does not by itself prove that the rendered page has been independently browser-smoke-tested.

## Scenario configuration privacy

The playground exports scenario configurations as a JSON file generated locally in the browser. The file is not uploaded by the application and scenario contents are never encoded into a share URL. The temporary `blob:` URL used by the browser download is an in-memory download handle, not a network destination or share link.

There is deliberately no URL-based scenario sharing in schema version 1. Do not add query-string, fragment, clipboard-link or remote-persistence sharing for scenario contents without a separate privacy design and explicit consent. In particular, artifact bytes, evidence contents, secrets, personal data and local filesystem paths must never be placed in URLs.

A downloaded scenario JSON is a portable copy of the configured inputs. It can contain the complete artifact bytes (Base64 for file-backed binary artifacts), evidence documents and policy values. Treat it as sensitive: inspect it and remove credentials, personal data and private artifact content before sending it to another person. The app does not claim to automatically detect or redact arbitrary secrets or personal data. Import is local and applies validated values only after the complete file passes size, version and schema checks.
