# Supported stats formats

bundlens detects the bundler from the shape of the JSON. This page documents
what each parser looks for.

## webpack

Produced by `webpack --json > stats.json` or `stats.toJson()`.

Recognized by top-level `modules` **and** `chunks` arrays. Relevant fields:

```jsonc
{
  "assets":  [{ "name": "main.js", "size": 8200, "chunks": [0] }],
  "chunks":  [{ "id": 0, "names": ["main"], "files": ["main.js"],
               "size": 6100, "entry": true, "initial": true,
               "modules": [{ "id": "./src/index.js", "size": 1200, "chunks": [0] }] }],
  "modules": [{ "id": "./src/index.js", "name": "./src/index.js",
                "size": 1200, "chunks": [0] }]
}
```

If chunks are emitted without an inline `modules` array (`chunkModules: false`),
membership is recovered from each module's own `chunks` back-reference.

## Rollup

The `RollupOutput` object (`{ "output": [...] }`) from `bundle.generate()` /
`bundle.write()`.

Recognized by an `output` array whose entries have `type: "chunk"` or
`type: "asset"`:

```jsonc
{
  "output": [
    { "type": "chunk", "fileName": "index.js", "isEntry": true,
      "modules": { "src/main.js": { "renderedLength": 1800, "originalLength": 2600 } } },
    { "type": "asset", "fileName": "style.css", "source": "body{margin:0}" }
  ]
}
```

Module size uses `renderedLength` (falling back to `originalLength`). Asset size
uses the byte length of `source`.

## Vite

Vite builds on Rollup, so the document is the same `{ "output": [...] }` shape.
It is recognized when either a `"tool": "vite"` marker is present or any chunk
carries a `viteMetadata` block:

```jsonc
{
  "output": [
    { "type": "chunk", "fileName": "assets/index-4f2c.js", "isEntry": true,
      "modules": { "src/main.ts": { "renderedLength": 2100 } },
      "viteMetadata": { "importedCss": ["assets/index-9a1b.css"] } }
  ]
}
```

Imported CSS listed in `viteMetadata` is attached to the owning chunk's file
list.

## Unknown input

If nothing matches, `load_graph()` raises `UnknownFormatError` and the CLI exits
with code `2`.
