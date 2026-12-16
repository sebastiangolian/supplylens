# Python development

SupplyLens requires Python 3.12 or newer. The repository pins the build backend and development tools in `pyproject.toml` and `uv.lock`.

## Setup

Install [uv](https://docs.astral.sh/uv/) and run from the repository root:

```bash
uv python install 3.12
uv sync --locked
```

## Quality checks

```bash
uv run ruff format packages/supplylens
uv run ruff format --check packages/supplylens
uv run ruff check packages/supplylens
uv run mypy
uv run pytest
```

Ruff provides deterministic formatting and lint rules. Mypy checks the typed package source in strict mode. Pytest runs the package smoke and CLI contract tests.

## Package commands

```bash
uv run supplylens --version
uv run supplylens info
uv run python -m supplylens
uv build
```

The Python package intentionally has no runtime dependencies at this bootstrap stage. Development-only tools are installed from the locked `dev` dependency group. Add runtime dependencies only when a later implementation step needs them, justify them against the ADRs, and regenerate the lockfile with `uv lock`.

Domain code belongs under `packages/supplylens/src/supplylens`; tests belong under `packages/supplylens/tests`. Keep domain modules independent from CLI, filesystem and transport concerns.
