#!/usr/bin/env bash
#
# Cut a release: verify the tree is clean and green, then tag it.
# Usage: scripts/release.sh 0.2.0
#
set -euo pipefail

VERSION="${1:-}"
if [[ -z "$VERSION" ]]; then
  echo "usage: scripts/release.sh <version>   (e.g. 0.2.0)" >&2
  exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
  echo "working tree is dirty; commit or stash first" >&2
  exit 1
fi

echo "==> running checks"
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest -q

echo "==> tagging v$VERSION"
git tag -a "v$VERSION" -m "bundlens v$VERSION"

echo "Done. Push with: git push origin v$VERSION"
