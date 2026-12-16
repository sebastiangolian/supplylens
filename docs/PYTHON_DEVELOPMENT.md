# Python development

SupplyLens targets **Python 3.12 or newer**. The repository uses [uv](https://docs.astral.sh/uv/) for reproducible environment and lockfile management.

## Create the environment

Install uv using its official installation instructions, then run from the repository root:

```bash
uv python install 3.12
uv sync --locked
```

The root `pyproject.toml` builds the Python distribution from `packages/supplylens/src`. The `uv.lock` file is committed and must be kept in sync with project metadata.

## Run the package

```bash
uv run supplylens --version
uv run supplylens info
uv run python -m supplylens
```

## Run the smoke tests and build a distribution

```bash
uv run python -m unittest discover -s packages/supplylens/tests -v
uv build
```

The initial package intentionally has no runtime dependencies. Add a third-party dependency only when an implementation step needs it, justify it against the accepted ADRs, constrain it in `pyproject.toml`, and regenerate `uv.lock` with `uv lock`. Do not add parsers or cryptographic primitives implemented specifically for SupplyLens when established maintained libraries are available.

The Python domain package must remain independent of CLI, filesystem and transport frameworks. The CLI is only an entry point; domain and application modules will be introduced in later implementation steps.
