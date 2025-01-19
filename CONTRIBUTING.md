# Contributing

Thanks for taking a look! bundlens is a small project and contributions of all
sizes are welcome.

## Getting set up

The project uses [uv](https://github.com/astral-sh/uv):

```bash
uv sync
uv run pytest
```

## Before you open a PR

Run the same checks CI runs:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Or install the git hooks so they run automatically:

```bash
uv run pre-commit install
```

Tests run against Python 3.10, 3.11 and 3.12. Please keep new code compatible
with all three (the CI matrix will tell you if it isn't).

## Guidelines

- Keep the core dependency-free; `rich` is only for the console renderer.
- Add or update tests for any behaviour change — every module has a matching
  `tests/test_*.py`.
- Public functions get type hints and a short docstring.
- Adding a bundler? Write a `Parser` in `src/bundlens/parsers/`, register it in
  `detect.py`, and drop a sample stats file under `tests/fixtures/`. That is
  usually the whole job — everything downstream works off the normalized graph.

## Reporting bugs

Open an issue with the bundler, its version, and a minimal stats snippet that
reproduces the problem. See [docs/formats.md](docs/formats.md) for what the
parsers expect.
