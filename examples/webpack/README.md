# Example: analyze a webpack build

`stats.json` is a trimmed `webpack --json` output for a small React app
(app code + a `vendors` chunk with react, react-dom and lodash).

## Run it

```bash
./run.sh
# or individually:
bundlens analyze stats.json --top 5
bundlens treemap stats.json -o app-treemap.html
```

## What you'll see

The `vendors` chunk dominates — react-dom alone is ~118 KB, and lodash adds
another 27 KB. The terminal breakdown highlights vendor modules in yellow, and
the treemap collapses each `node_modules` package into a single tile so the
proportions are obvious at a glance.

A quick win this surfaces: lodash is imported whole. Switching to
`lodash-es` with tree-shaking (or per-method imports) would shrink the vendor
chunk substantially — exactly the kind of regression a budget can guard.
