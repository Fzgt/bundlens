#!/usr/bin/env bash
# Analyze a sample webpack build and render a treemap.
set -euo pipefail
cd "$(dirname "$0")"

echo "== terminal breakdown =="
bundlens analyze stats.json --top 5

echo
echo "== writing treemap to app-treemap.html =="
bundlens treemap stats.json -o app-treemap.html

echo
echo "== markdown report =="
bundlens analyze stats.json --format md
