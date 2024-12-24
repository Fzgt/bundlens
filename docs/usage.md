# Usage

bundlens is driven by four subcommands. Every command auto-detects the stats
format, so you never pass a `--bundler` flag.

## `analyze`

Summarize a single build.

```bash
bundlens analyze dist/stats.json
bundlens analyze dist/stats.json --top 20
bundlens analyze dist/stats.json --format json -o report.json
bundlens analyze dist/stats.json --format md   -o report.md
```

- `--top N` — how many of the largest modules to list (default 10).
- `--format {table,json,md}` — output format (default `table`).
- `-o/--output FILE` — write to a file instead of stdout.

## `treemap`

Write a standalone, interactive HTML treemap. `node_modules` packages are
collapsed to one tile each so the chart stays readable.

```bash
bundlens treemap dist/stats.json -o bundle.html
bundlens treemap dist/stats.json --width 1280 --height 800 --depth 4
```

The output has no external dependencies — open the file directly or attach it to
a CI run.

## `diff`

Compare two builds (typically `main` vs. a pull request).

```bash
bundlens diff base/stats.json head/stats.json
bundlens diff base/stats.json head/stats.json --format md -o diff.md
bundlens diff base/stats.json head/stats.json --fail-on-regression --min-delta 2KB
```

- `--fail-on-regression` — exit `1` if any chunk grew beyond `--min-delta`.
- `--min-delta SIZE` — ignore growth below this threshold (default `0`).

## `budget`

Enforce a size budget. Exits `1` on any violation, which fails the CI step.

```bash
bundlens budget dist/stats.json --max-total 250KB
bundlens budget dist/stats.json --max-chunk 180KB
bundlens budget dist/stats.json --config bundlens.toml
```

Sizes accept human units (`B`, `KB`, `MB`, `KiB`, ...). Command-line flags
override values from the config file.

## Exit codes

| Code | Meaning |
| ---- | ------- |
| `0`  | success / within budget |
| `1`  | a budget violation or regression was detected |
| `2`  | a usage or parsing error (bad path, unknown format) |
