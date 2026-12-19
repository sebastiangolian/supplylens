# SupplyLens troubleshooting

This page covers common local development and GitHub Pages issues.

## Dependency installation

### `npm ci` fails

- Confirm Node.js is at least 22.13 and npm is at least 10.9.
- Run the command from the repository root where `package-lock.json` is located.
- Do not replace `npm ci` with an unpinned global install when reproducing CI.

### `uv sync --locked --all-groups` fails

- Confirm Python 3.12+ and a current uv installation.
- Run it from the repository root containing `pyproject.toml` and `uv.lock`.
- If the lockfile and project metadata disagree, do not silently regenerate the lockfile as part of an unrelated change; inspect the dependency change and update the lock intentionally.

## Development server and browser

### `npm run dev` does not start

Run it from the repository root after `npm ci`. Check the Vite output for the actual local URL and port; do not assume the default port is available.

### Web Crypto is unavailable

The playground uses the browser Web Crypto API to calculate SHA-256. Use a supported secure browser context (localhost is treated as a trustworthy development origin by modern browsers). The application must report a failure rather than substituting a fabricated digest.

### Artifact or evidence input is rejected

Current browser limits are:

- Artifact: 10 MiB.
- Each evidence JSON document: 2 MiB.
- Aggregate evidence JSON: 10 MiB.
- Policy JSON: 1 MiB.
- Evidence documents: 100 maximum.
- Policy rules: 100 maximum.

The playground has one SBOM field and one provenance field; each accepts a single JSON object. Check both per-document and aggregate sizes. Unsupported versions, predicates, digest algorithms or malformed fields are not treated as valid evidence.

### A digest matches but the publisher is not trusted

A digest match means only that the compared SHA-256 values are equal. It does not authenticate the evidence producer. Publisher authenticity requires the native Python verifier (`supplylens[sigstore]` extra) with an explicitly configured trusted root, signer identity and OIDC issuer; see [ADR 0007](adr/0007-native-sigstore-verifier.md). The browser playground does not verify signatures, and its signature controls are illustrative UI only.

### The native Sigstore verifier returns `unsupported` or `missing`

`SIGSTORE_VERIFIER_UNAVAILABLE` means the optional extra is not installed (`pip install "supplylens[sigstore]"`). `SIGSTORE_TRUST_CONFIGURATION_MISSING`, `SIGSTORE_TRUSTED_ROOT_UNAVAILABLE` and `SIGSTORE_TRUST_MATERIAL_INCOMPLETE` mean the trusted root file or identity/issuer policy was not supplied or lacks required keys; nothing is defaulted. `SIGSTORE_BUNDLE_*_UNSUPPORTED` means the bundle is outside the supported profile (bundle v0.2/v0.3 message signatures with a `hashedrekord` log entry).

### The issuer policy rule returns `unknown`

This is intentional. The browser demo cannot cryptographically authenticate issuer identity. A claimed issuer string must not be treated as proof.

## Python package and CLI

### `supplylens assess` is not recognized

There is no assessment CLI command in the current implementation. The available CLI supports `--help`, `--version` and `info`. Use the Python application library for in-memory pipeline functionality; see [API and contracts](API_CONTRACTS.md).

### Python does not calculate the artifact digest

This is an implementation boundary, not a setup problem. The Python digest model validates/normalizes supplied digest values; the browser playground computes SHA-256 from locally selected artifact bytes.

## Tests and documentation checks

### `npm run check` fails

Run the failing subcommand independently to narrow down formatting, lint, type, unit-test or build errors:

```bash
npm run format:check
npm run lint
npm run typecheck
npm run test
npm run build
```

Do not skip or weaken a failing quality gate. Reproduce the issue and fix the underlying cause.

### Documentation link validation fails

- Check relative paths from the document containing the link.
- Preserve case in filenames; GitHub paths are case-sensitive.
- For heading links, ensure the destination heading exists and its fragment matches the generated Markdown anchor.
- Run `python scripts/validate_site.py --base-path /supplylens-preview/` after building the web app with the same base path.

### Mermaid validation fails

The Mermaid validator uses pinned packages installed transiently by the documentation workflow; they are not part of the root npm lockfile. From the repository root, run:

```bash
npm install --no-save --package-lock=false mermaid@12.4.1 jsdom@26.1.0 dompurify@3.3.1
node scripts/validate_mermaid.mjs
```

Check the syntax in the indicated fenced Mermaid block.

## GitHub Pages

See [GitHub Pages deployment](GITHUB_PAGES.md) for the workflow, base-path requirements and deployment troubleshooting.
