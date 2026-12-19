# GitHub Pages release verification report

**Report date:** 19 December 2026  
**Published URL:** [https://sebastiangolian.github.io/supplylens/](https://sebastiangolian.github.io/supplylens/)  
**Verified deployment commit:** `48b66fc` (`main`, merge of PR [#63](https://github.com/sebastiangolian/supplylens/pull/63))

## Status

- **Pages deployment:** successful.
- **Production build and static-site validation:** successful.
- **Independent live-site Playwright smoke verification:** **successful** against the published URL above.
- **Overall release verification:** **VERIFIED** for the deployment commit above.

The repository was renamed from `test` to `supplylens` on 19 December 2026. The Pages workflow takes its base path from `actions/configure-pages` and the smoke workflow derives the published URL from the repository name, so neither hard-codes the path. Earlier records referred to `https://sebastiangolian.github.io/test/`, which no longer serves the site.

## How the live site is verified

`.github/workflows/pages.yml` builds and validates the static site on every pull request and push. On a push to `main` it deploys the validated artifact and then calls `.github/workflows/pages-smoke.yml`, which runs `apps/web/e2e/published-pages.spec.ts` with `apps/web/playwright.pages.config.ts` against the published URL. The smoke workflow can also be dispatched manually from `main`. It has read-only repository permissions and cannot deploy.

The smoke suite covers the homepage, navigation and internal fragments, static assets and the favicon, console and network errors, a complete playground assessment driven by visitor-controlled artifact, CycloneDX evidence and policy input, and horizontal overflow at a narrow mobile width.

## Evidence for the verified deployment

| Workflow | Run | Conclusion | Scope |
|---|---|---|---|
| GitHub Pages | [50534381077](https://github.com/sebastiangolian/supplylens/actions/runs/50534381077) | **success** | Build and validate static site (job 155927828390); deploy (job 155928005927); live Playwright smoke test (job 155928142350) |
| SupplyLens application CI | [50534381050](https://github.com/sebastiangolian/supplylens/actions/runs/50534381050) | **success** | Formatting, lint, type checks, unit tests, builds, link checks; homepage, playground, layout and accessibility browser suites |
| SupplyLens documentation validation | [50534381061](https://github.com/sebastiangolian/supplylens/actions/runs/50534381061) | **success** | Documentation validation |
| Secret scanning | [50534381042](https://github.com/sebastiangolian/supplylens/actions/runs/50534381042) | **success** | Repository files and Git history |
| Dependency vulnerability scan | [50534381078](https://github.com/sebastiangolian/supplylens/actions/runs/50534381078) | **success** | npm and uv lockfiles (High/Critical gate) |

Artifacts attached to Pages run 50534381077 (30-day retention for the smoke evidence):

- `github-pages`, artifact ID `17328850294`: the deployed static site.
- `published-pages-smoke-evidence-50534381077-1`, artifact ID `17328641133`, containing:
  - `test-results/…/published-desktop-homepage.png` and `published-desktop-assessment.png` (desktop Chromium);
  - `test-results/…/published-mobile-homepage.png` (narrow mobile viewport);
  - `browser-diagnostics.json` attachments with console and network diagnostics;
  - `playwright-report/` (HTML report) and `playwright-results.json` (2 passed, 0 failed; each test runs in the project it targets and is skipped in the other).

## History

- 17–18 December 2026: Pages deployed successfully, but no live-site smoke test existed; the smoke suite was under review in PR [#52](https://github.com/sebastiangolian/supplylens/pull/52) and its CI failed on Prettier formatting.
- 19 December 2026: PR #52 was merged after the formatting and lint fixes (closing issue [#14](https://github.com/sebastiangolian/supplylens/issues/14)). Its first run on `main` failed because the test used `window` outside the page; PR [#54](https://github.com/sebastiangolian/supplylens/pull/54) fixed that and the smoke test passed. PR [#26](https://github.com/sebastiangolian/supplylens/pull/26) then integrated the interactive playground and updated the smoke journey for it. PR [#57](https://github.com/sebastiangolian/supplylens/pull/57) made the smoke evidence land where the workflow uploads it (before, failed runs uploaded no screenshots).

## Owner action if a deployment is blocked

If Pages is disabled or its source configuration blocks a deployment, the repository owner must set **Settings → Pages → Build and deployment → Source: GitHub Actions**. Until a deployment succeeds and the live smoke test passes for it, treat that revision as **UNVERIFIED**.
