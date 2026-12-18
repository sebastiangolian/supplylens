# Security Policy

## Supported versions

Security fixes are applied to the latest version available on the `main` branch. Older commits and preview builds are not maintained as separate supported release lines.

## Reporting a vulnerability privately

Please do not report suspected vulnerabilities in a public GitHub issue, discussion, pull request, or commit.

The preferred private reporting route is GitHub's repository **Security** tab → **Report a vulnerability** (a private vulnerability report / GitHub Security Advisory). This route is available only if private vulnerability reporting has been enabled for this repository by its owner. This document does not assert that the feature is currently enabled.

If the private reporting control is not available, use a private contact method published by the repository maintainer on their GitHub profile, if one is provided. Do not send vulnerability details through a public issue. If no private contact route is available, ask the maintainer publicly only for a private reporting channel, without including exploit details, affected private data, credentials, or reproduction steps.

When reporting privately, include, where practical:

- affected component, file, version or commit;
- impact and realistic attack prerequisites;
- concise reproduction steps or a proof of concept that does not access other people's data;
- any known workaround and the version/configuration used.

Please allow maintainers reasonable time to acknowledge, investigate, prepare a fix and coordinate disclosure. Do not access, modify, or disclose other users' data while investigating. Maintainers may request clarification through the private reporting channel.

## Response and remediation process

Maintainers should acknowledge a private report, assess affected versions and realistic impact, and coordinate a fix and disclosure timeline with the reporter. Reproduction should be limited to non-destructive tests and data the reporter is authorized to access.

For a confirmed issue:

1. Identify affected commits, package versions, configurations and prerequisites.
2. Prioritize containment. For exposed credentials, revoke or rotate them immediately; deleting the current-file value alone is insufficient.
3. Prepare the smallest safe fix or dependency update and preserve relevant regression coverage.
4. Run the affected tests and security scans. Do not dismiss a scanner finding solely to make CI pass.
5. Coordinate user notification and public disclosure after a practical remediation is available.
6. Record the advisory/finding identifier, fixed commit and first fixed version.

Temporary risk acceptance requires a reviewed repository change recording the finding identifier, severity, impact, rationale, compensating mitigation, accountable owner and expiry/review date. No finding should be silently suppressed or treated as permanently accepted.

## Dependency updates and vulnerability handling

Project dependencies are managed through the committed npm manifests and `package-lock.json`, and the Python project metadata and `uv.lock`. GitHub Actions dependencies are maintained in workflow files.

- Dependabot checks the root npm workspace, the uv-managed Python dependencies, and GitHub Actions on a weekly schedule. Updates arrive as pull requests and are reviewed; they are not automatically merged.
- CI runs OSV-Scanner against `package-lock.json` and `uv.lock`. High and Critical findings fail the configured gate. Medium, Low and Unknown findings remain visible for review.
- CI runs Gitleaks against the current checkout and available Git history. A finding blocks the check and should be investigated; exposed credentials must be revoked/rotated, not merely removed from the latest file.
- For a proposed update, review the advisory and changelog, update the appropriate manifest and lockfile using the repository's supported package manager, and run `npm ci`, `uv sync --locked --all-groups`, and `npm run check` as applicable. Review CI security scan results before merging.
- For urgent vulnerabilities, maintainers may prepare a focused manual dependency update rather than wait for the next scheduled Dependabot run. Keep the lockfile in sync and retain the normal review and CI gates.

Do not commit credentials, API tokens, private keys, production trust roots, or real private artifacts. If a secret is detected, treat it as compromised: revoke or rotate it, investigate its exposure and history, and only then clean the repository history if necessary.

## Scope and limitations

These automated checks reduce risk but do not prove that the project or its dependencies are vulnerability-free.

- OSV-Scanner covers the committed npm and uv lockfiles; it does not scan every possible runtime, operating-system package, external service, or artifact.
- Gitleaks scans repository files and the Git history available to the workflow checkout. It is not a guarantee that every secret type or every external copy has been detected.
- GitHub Secret Scanning and private vulnerability reporting are GitHub repository features whose availability and enablement are controlled by repository settings. This project policy does not claim either feature is enabled.
- Findings may require human triage. Do not suppress or ignore a finding without recording its identifier, affected dependency, rationale, and any compensating action in a reviewed change.

For the current implementation's threat model, local-processing behavior, cryptographic limitations and CI controls, see [Security, privacy and trust boundaries](docs/SECURITY_RELIABILITY.md). For setup and contribution practices, see [CONTRIBUTING.md](CONTRIBUTING.md).
