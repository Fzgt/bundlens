# bundlens

[![CI](https://github.com/Fzgt/bundlens/actions/workflows/ci.yml/badge.svg)](https://github.com/Fzgt/bundlens/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**bundlens** reads the stats JSON your bundler already emits — webpack, Vite or
Rollup — normalizes it into a single module graph, and tells you where the bytes
went. It renders a per-chunk breakdown and an interactive treemap, and it can
diff two builds to fail CI when a bundle crosses a size budget.

The core is pure Python (only [`rich`](https://github.com/Textualize/rich) for
colour); reports come out as a terminal table, JSON, Markdown or a standalone
HTML file with no external assets.

```text
╭─────────── bundlens · webpack ────────────╮
│ 140.7 KB total  (~46.4 KB gzip)  · 6 …    │
│ vendor 134.8 KB (95.9%)  · app 5.9 KB     │
╰───────────────────────────────────────────╯
```

## Install

```bash
pip install bundlens
# or, from a checkout
uv sync
```

## Quick start

Point it at a stats file — the format is auto-detected:

```bash
# Human-readable breakdown in the terminal
bundlens analyze stats.json

# Interactive treemap you can open in a browser
bundlens treemap stats.json -o bundle.html

# Compare two builds
bundlens diff base-stats.json pr-stats.json

# Enforce a budget in CI (exits non-zero on violation)
bundlens budget stats.json --max-total 250KB
```

Generate the input from your bundler:

| Bundler | Command |
| --- | --- |
| webpack | `webpack --json > stats.json` |
| Rollup  | `rollup -c --json` (or the `generateBundle` output) |
| Vite    | build with a plugin that writes the Rollup bundle to JSON |

See [docs/formats.md](docs/formats.md) for the exact shapes each parser accepts.

## Budgets in CI

Drop a `bundlens.toml` next to your build:

```toml
[budget]
total = "250 KB"
per_chunk = "180 KB"

[budget.chunks]
vendors = "200 KB"
"main*" = "60 KB"
```

```bash
bundlens budget dist/stats.json --config bundlens.toml
```

A failing budget prints the offending chunks and returns exit code `1`, so the
step turns your pipeline red. See [examples/ci-budget](examples/ci-budget/).

## Output formats

Every command takes `--format {table,json,md}` (and `-o/--output`):

- **table** — coloured `rich` output for humans.
- **json** — the stable data contract for dashboards and further processing.
- **md** — Markdown tables, ideal for posting as a pull-request comment.
- **treemap** — a self-contained interactive `.html` file.

## Documentation

- [Usage guide](docs/usage.md)
- [Architecture](docs/architecture.md)
- [Supported stats formats](docs/formats.md)
- [Design notes](docs/design-notes.md)
- [API reference](docs/api-reference.md)

## License

MIT — see [LICENSE](LICENSE).
