# Architecture

bundlens is a small pipeline. Data flows in one direction, and each stage has a
single responsibility:

```
stats.json ──▶ parser ──▶ BundleGraph ──▶ analyze ──▶ Analysis ──▶ report
                 ▲                          │
             detect                         ├─▶ graph.build_tree ──▶ treemap
                                            └─▶ diff / budget
```

## Stages

### 1. Parsing (`bundlens.parsers`)

Each supported bundler has a `Parser` (`webpack.py`, `rollup.py`, `vite.py`).
A parser only knows how to turn *its* stats dialect into the shared
[`BundleGraph`](../src/bundlens/models.py). `detect.py` sniffs an unknown
document and dispatches to the right one; `load_graph()` is the single public
entry point that most callers use.

The Vite parser subclasses the Rollup parser because Vite drives Rollup — the
only differences are a marker and the `viteMetadata` CSS block.

### 2. The model (`bundlens.models`)

`Module`, `Chunk`, `Asset` and `BundleGraph` are plain dataclasses. Once a graph
is built it is treated as read-only. Chunk sizes prefer the bundler-reported
value and fall back to summing member modules, so partial stats still produce
sensible numbers.

### 3. Analysis (`bundlens.analyze`)

`analyze()` collapses a graph into an `Analysis`: totals, vendor/app split,
per-chunk stats and the largest modules. All aggregation lives here so the
renderers stay presentation-only.

### 4. Derived views

- **`graph.build_tree`** folds module paths into a size-weighted tree and can
  collapse `node_modules` packages into a single node.
- **`treemap.squarify`** packs that tree into rectangles using the squarified
  treemap algorithm.
- **`diff.diff_graphs`** matches two graphs by module/chunk *name* and reports
  what grew, shrank, appeared or vanished.
- **`budget.evaluate`** checks an analysis against declarative size limits.

### 5. Reports (`bundlens.report`)

`console` (rich), `json_report`, `markdown_report` and `html_report` each take a
fully-computed object and render it. They never reach back into parsing.

## Why a normalized graph?

Keeping a single intermediate representation means every feature — treemap,
diff, budget, each report format — is written once and works for all three
bundlers. Adding a new bundler is a matter of writing one parser.
