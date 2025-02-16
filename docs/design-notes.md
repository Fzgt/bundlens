# Design notes

A few decisions that aren't obvious from the code.

## "Stat size", not transferred size

The headline total is the **sum of module sizes** (webpack's "stat" size), not
the emitted asset bytes. The reason is consistency: webpack lists JS files in
its `assets` array, but Rollup and Vite report chunk code separately from their
asset list, so an asset-based total silently undercounts for those tools.
Summing modules gives the same meaning everywhere. Gzip is estimated on top of
that number — see below.

## Estimated gzip

Real gzip length requires the chunk's source text, which stats files don't
reliably include. Rather than lie about precision we apply a flat ~33% ratio and
label the number as an estimate. When a stats format does carry raw code, this
can be upgraded to a true compression pass without changing the reports.

## Matching by name in diffs

Bundlers rename output files on every build (content hashes) and renumber
module ids. Diffing therefore keys on the *source path*, which is stable across
builds. Two modules with the same name are summed before comparison.

## Squarified treemap

The treemap uses the Bruls/Huizing/van Wijk squarified algorithm rather than a
naive slice-and-dice, because near-square tiles are far easier to compare by
area. `node_modules` packages are collapsed to a single tile so a dependency
with hundreds of files doesn't drown out application code.

## Pure-Python core

The only runtime dependency is `rich`, and even that is confined to the console
renderer. Parsing, the model, analysis, diffing, budgets and the HTML report
have no third-party dependencies, which keeps the package easy to vendor and
fast to install in CI. `tomllib` is used on 3.11+ with a `tomli` fallback on
3.10.

## Errors

Everything the library raises on purpose descends from `BundlensError`, so the
CLI can catch a single type and map it to exit code `2`. Programming errors are
left to surface as normal exceptions.
