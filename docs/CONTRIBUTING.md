# Contributing to SupplyLens

The repository-root [CONTRIBUTING.md](../CONTRIBUTING.md) is the normative contribution policy. This page is a documentation index for contributors and a short checklist for the expected workflow.

## Before changing code

1. Read the root [AGENTS.md](../AGENTS.md) and [CONTRIBUTING.md](../CONTRIBUTING.md).
2. Review [Getting started](GETTING_STARTED.md) and the [development guide](DEVELOPMENT.md).
3. Read the [implemented architecture](IMPLEMENTED_ARCHITECTURE.md), [domain model](DOMAIN_MODEL.md) and relevant [architecture decision records](adr/).
4. Check the [product roadmap](ROADMAP.md) and existing issues so the change stays within the requested scope.

## Expected change quality

- Keep changes focused and explain the problem and intended behavior.
- Add or update tests for behavior, edge cases and failure outcomes.
- Update JSON Schemas, fixtures and documentation when public contracts or assumptions change.
- Preserve deterministic behavior and stable diagnostic codes.
- Keep security and trust claims precise; a digest match is not signer authentication.
- Do not add a hosted service, telemetry, implicit network access or policy-code execution without an accepted product/architecture decision.

## Validation

Run the full local gate before requesting review:

```bash
npm run check
```

For docs-only changes, also run the documentation checks listed in the [development guide](DEVELOPMENT.md). Pull requests are validated by GitHub Actions; the Pages workflow validates pull requests but deploys only from `main`.

## Pull request

Use a focused branch and a pull request linked to the relevant issue. Describe the change, testing performed, limitations and any migration/compatibility implications. Do not commit directly to the default branch.

For security vulnerabilities, follow [SECURITY.md](../SECURITY.md), not a public issue.
