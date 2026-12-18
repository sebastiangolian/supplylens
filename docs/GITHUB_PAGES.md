# GitHub Pages deployment

SupplyLens publishes its static React playground through GitHub Pages. The deployment does not host the Python package or an assessment API.

**Configured Pages URL (deployment recorded):** [https://sebastiangolian.github.io/test/](https://sebastiangolian.github.io/test/)  
**Workflow:** [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)

## Workflow behavior

The Pages workflow:

1. Installs the locked npm dependencies with `npm ci`.
2. Selects a non-root preview base path for pull requests.
3. On pushes to `main`, reads the configured Pages base path with `actions/configure-pages` and normalizes it.
4. Builds the static web application with `npm run build:web`.
5. Validates the generated assets and base path with `scripts/validate_site.py`.
6. Uploads `apps/web/dist` as a Pages artifact on pushes to `main`.
7. Deploys the validated artifact to the `github-pages` environment.

Pull requests build and validate the site but do not deploy it. Deployment occurs only for a push to `main`.

## Repository setup

A repository administrator must configure **Settings → Pages → Build and deployment → Source → GitHub Actions**. The workflow needs the Pages deployment environment and the permissions declared in the workflow. Do not broaden workflow permissions to work around an unrelated configuration error.

A successful Pages deployment is recorded for commit `07e84b5d689cd4ad751e4b575bf8832be57ff20a` (17 December 2026). This confirms that GitHub published an artifact for that commit; it is not an independent browser smoke test and does not prove that a later commit has been deployed. Verify the deployment commit and render the page before describing the current site as live.

## Local production build

For a project site, build and validate using the intended non-root base path:

```bash
VITE_BASE_PATH=/supplylens-preview/ npm run build:web
python scripts/validate_site.py --base-path /supplylens-preview/
```

The validator checks local Markdown links and generated HTML asset references. It expects `apps/web/dist/index.html` to exist, so run the build first.

To preview the production build locally:

```bash
npm run preview
```

Vite prints the preview URL. The preview command serves the generated web app; it does not emulate GitHub's deployment environment.

## Troubleshooting deployment

- **Assets return 404:** confirm the build's `VITE_BASE_PATH` matches the Pages project-site path, including the leading and trailing slash.
- **Site workflow fails validation:** inspect the failing step and reproduce the build plus `scripts/validate_site.py` locally.
- **Deploy job does not run on a pull request:** this is intentional; PRs validate but do not publish.
- **Pages configuration is missing:** an administrator must select GitHub Actions as the Pages source. Do not change repository settings from a contributor workflow.
- **A workflow succeeds but the page looks stale:** verify the deployed commit and deployment URL in the GitHub Pages environment, then hard-refresh the browser.

For general setup issues, see [troubleshooting](TROUBLESHOOTING.md). For browser trust boundaries, see [playground execution boundary](DEMO_PLAYGROUND.md).
