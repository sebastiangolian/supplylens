# Getting started with SupplyLens

This guide gets the current SupplyLens browser playground and Python package running locally. It describes capabilities present in this repository, not planned CLI or service workflows.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- Node.js 22.13 or newer
- npm 10.9 or newer

Check the installed versions:

```bash
python --version
uv --version
node --version
npm --version
```

## Clone and install

```bash
git clone https://github.com/sebastiangolian/supplylens.git
cd test
npm ci
uv sync --locked --all-groups
```

Run both install commands from the repository root. `npm ci` installs the locked JavaScript workspace dependencies; `uv sync` creates/synchronizes the Python development environment from `uv.lock`.

## Start the browser playground

```bash
npm run dev
```

Open the local URL printed by Vite. The web application is a browser-only React application. It does not need a Python server, API key, account or local HTTP API.

The playground can read a locally selected artifact or editable artifact text, compute its SHA-256 digest with Web Crypto, inspect supported evidence JSON, compare evidence subject digests, evaluate the constrained demo policy and export a browser-demo JSON report.

## Inspect the Python package

The Python package is installed in the uv environment. The currently implemented CLI is informational:

```bash
uv run supplylens --help
uv run supplylens --version
uv run supplylens info
```

There is no `assess` CLI command and no local HTTP API in the current implementation. To use the Python application functionality, import the public package APIs described in [API and JSON contracts](API_CONTRACTS.md).

## Run the checks

```bash
npm run check
```

This runs formatting checks, lint, type checks, Vitest, pytest, the web build and Python distribution build. See the [development guide](DEVELOPMENT.md) for focused commands and workflow details.

## Next steps

- Read the [implemented architecture](IMPLEMENTED_ARCHITECTURE.md) before changing runtime boundaries.
- Read [API and JSON contracts](API_CONTRACTS.md) before changing public data structures.
- Review [security and reliability](SECURITY_RELIABILITY.md) before handling untrusted inputs.
- Read the [contribution guide](CONTRIBUTING.md) before opening a pull request.
- See [GitHub Pages deployment](GITHUB_PAGES.md) for the static-site workflow and [troubleshooting](TROUBLESHOOTING.md) for common setup issues.
