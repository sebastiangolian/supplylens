# Python development

SupplyLens requires Python 3.12 or newer. The root `pyproject.toml` defines the package, its CLI entry point and the locked development dependency group; `uv.lock` records the resolved environment.

## Setup

Install [uv](https://docs.astral.sh/uv/) and run from the repository root:

```bash
uv python install 3.12
uv sync --locked --all-groups
```

The base Python package has no runtime dependencies. The optional `sigstore` extra (`pip install "supplylens[sigstore]"`) adds the maintained sigstore-python library for native Sigstore verification. The `dev` group contains the pinned pytest, Ruff and mypy tools and pins `sigstore` so the verifier is type-checked and tested.

The Sigstore tests are offline: they use the recorded staging bundle and trusted root in [`fixtures/sigstore`](../fixtures/sigstore/README.md) and block socket access.

## Quality checks

Run these commands from the repository root:

```bash
uv run ruff format packages/supplylens
uv run ruff format --check packages/supplylens
uv run ruff check packages/supplylens
uv run mypy
uv run pytest
```

Ruff formats and lints the package source. Mypy checks the configured package source in strict mode. Pytest discovers the suite under `packages/supplylens/tests`, as configured in `pyproject.toml`.

For the cross-project blocking gate, use `npm run check`; it invokes the Python checks as part of the complete workspace validation.

## Package commands

```bash
uv run supplylens --help
uv run supplylens --version
uv run supplylens info
uv run python -m supplylens
uv build
```

The installed `supplylens` command and `python -m supplylens` expose the same informational CLI. Available behavior is limited to help, version and `info`; there is no `assess` command or file-based assessment workflow.

Domain code belongs under `packages/supplylens/src/supplylens`; tests belong under `packages/supplylens/tests`. Keep domain modules independent from CLI, filesystem and transport concerns.
