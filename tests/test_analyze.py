from __future__ import annotations

from typing import Any

from bundlens.analyze import analyze
from bundlens.parsers.webpack import WebpackParser


def test_totals(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    result = analyze(graph)
    assert result.tool == "webpack"
    assert result.module_count == 6
    assert result.chunk_count == 2
    assert result.total_module_size == 144100


def test_vendor_split(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    result = analyze(graph)
    assert result.vendor_size == 6800 + 118000 + 13200
    assert result.app_size == 1200 + 3200 + 1700
    assert 0.9 < result.vendor_share < 1.0


def test_chunks_sorted_by_size(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    result = analyze(graph)
    assert [c.name for c in result.chunks] == ["vendors", "main"]
    assert result.chunks[0].share > result.chunks[1].share


def test_largest_modules_limited(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    result = analyze(graph, top=2)
    assert len(result.largest_modules) == 2
    assert result.largest_modules[0].name.endswith("react-dom/index.js")
    assert result.largest_modules[0].is_vendor is True
