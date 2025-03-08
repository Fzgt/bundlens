# Example: diff two builds

`base.json` and `head.json` are two Rollup builds of the same Vue app. The
`head` build adds a charts feature that pulls in `chart.js` — a +60 KB
regression in the `vendor` chunk.

## Run it

```bash
bundlens diff base.json head.json
bundlens diff base.json head.json --format md          # PR-comment friendly
bundlens diff base.json head.json --fail-on-regression --min-delta 10KB
```

## Markdown output

```markdown
# Bundle diff

**Total:** 59.9 KB → 123.1 KB (+63.3 KB)

## Chunk changes

| Chunk | Before | After | Δ | Status |
| --- | ---: | ---: | ---: | --- |
| vendor | 52.7 KB | 113.3 KB | +60.5 KB | changed |
| index | 7.1 KB | 9.9 KB | +2.7 KB | changed |
```

With `--fail-on-regression --min-delta 10KB` the command exits `1` because the
`vendor` chunk grew by more than 10 KB — enough to fail a CI job and prompt a
review of whether `chart.js` should be lazy-loaded instead.
