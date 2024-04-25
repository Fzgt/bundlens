from __future__ import annotations

from typing import Any

from bundlens.parsers.rollup import RollupParser


def test_can_parse(rollup_stats: dict[str, Any]) -> None:
    assert RollupParser().can_parse(rollup_stats) is True
    assert RollupParser().can_parse({"modules": [], "chunks": []}) is False


def test_parse_chunks(rollup_stats: dict[str, Any]) -> None:
    graph = RollupParser().parse(rollup_stats)
    assert graph.tool == "rollup"
    assert set(graph.chunks) == {"index.js", "vendor.js"}
    index = graph.chunks["index.js"]
    assert index.entry is True
    assert graph.chunk_size(index) == 1800 + 2400


def test_rendered_length_used_for_size(rollup_stats: dict[str, Any]) -> None:
    graph = RollupParser().parse(rollup_stats)
    module = graph.modules["node_modules/vue/dist/vue.runtime.esm-bundler.js"]
    assert module.size == 52000
    assert module.is_vendor is True


def test_asset_source_length(rollup_stats: dict[str, Any]) -> None:
    graph = RollupParser().parse(rollup_stats)
    assert len(graph.assets) == 1
    assert graph.assets[0].name == "style.css"
    assert graph.assets[0].size == len("body{margin:0}")
