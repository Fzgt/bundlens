# API reference

bundlens is usable as a library. The most common entry points are re-exported
from the top-level package.

```python
import bundlens

graph = bundlens.load_graph("dist/stats.json")
print(bundlens.human_size(graph.total_module_size))
```

## Loading

### `load_graph(source) -> BundleGraph`
Load a graph from a file path or an already-decoded stats `dict`. Raises
`ParseError` / `UnknownFormatError`.

### `load_stats(path) -> dict`
Read and JSON-decode a stats file without parsing it into a graph.

### `detect_format(data) -> str`
Return `"webpack"`, `"rollup"` or `"vite"` for a decoded stats dict.

## Analysis

### `bundlens.analyze.analyze(graph, *, top=10) -> Analysis`
Compute totals, the vendor/app split, per-chunk stats and the largest modules.

Key `Analysis` fields: `total_size`, `estimated_gzip`, `vendor_size`,
`app_size`, `chunks: list[ChunkStat]`, `largest_modules: list[ModuleStat]`.

## Diffing

### `bundlens.diff.diff_graphs(base, head) -> BundleDiff`
Compare two graphs. `BundleDiff` exposes `total_delta`, `added`, `removed` and
`regressions(min_bytes=0)`.

## Budgets

### `bundlens.budget.Budget`
Declarative limits: `total`, `per_chunk`, and `chunks` (name or glob → bytes).

### `bundlens.budget.evaluate(analysis, budget) -> BudgetReport`
Returns a report whose `ok` flag and `violations` list drive the CLI exit code.

### `bundlens.config.load_config(path) -> Budget`
Load a `Budget` from `bundlens.toml` or a `pyproject.toml` `[tool.bundlens]`
table.

## Reports

```python
from bundlens.analyze import analyze
from bundlens.report.json_report import render_json
from bundlens.report.markdown_report import render_analysis
from bundlens.report.html_report import render_treemap

analysis = analyze(graph)
print(render_json(analysis))
print(render_analysis(analysis))          # Markdown
open("tree.html", "w").write(render_treemap(graph))
```

## Formatting helpers

`bundlens.human_size(n)`, `bundlens.formatting.parse_size("2 MB")`,
`format_delta`, `percent` and `estimate_gzip`.
