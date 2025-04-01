# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project aims to
follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-07-18

### Added

- Parsers for webpack, Rollup and Vite stats with automatic format detection.
- Normalized `BundleGraph` model shared across all analysis and reports.
- `analyze` — per-chunk breakdown, vendor/app split and largest modules, with an
  estimated gzip figure.
- `treemap` — a self-contained interactive HTML treemap using a squarified
  layout.
- `diff` — compare two builds and flag regressions, with `--fail-on-regression`.
- `budget` — enforce total/per-chunk size limits from `bundlens.toml` or flags,
  exiting non-zero on violation.
- Report formats: rich terminal, JSON, Markdown and HTML.

[Unreleased]: https://github.com/Fzgt/bundlens/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Fzgt/bundlens/releases/tag/v0.1.0
