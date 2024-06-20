from __future__ import annotations

from typing import Any

from bundlens.parsers.vite import ViteParser


def test_can_parse_marker(vite_stats: dict[str, Any]) -> None:
    assert ViteParser().can_parse(vite_stats) is True


def test_can_parse_metadata_sniff() -> None:
    data = {"output": [{"type": "chunk", "fileName": "a.js", "viteMetadata": {}}]}
    assert ViteParser().can_parse(data) is True


def test_tool_is_vite(vite_stats: dict[str, Any]) -> None:
    graph = ViteParser().parse(vite_stats)
    assert graph.tool == "vite"
    assert graph.meta["framework"] == "vite"


def test_imported_css_folded_into_chunk(vite_stats: dict[str, Any]) -> None:
    graph = ViteParser().parse(vite_stats)
    entry = graph.chunks["assets/index-4f2c.js"]
    assert "assets/index-9a1b.css" in entry.files


def test_dynamic_entry_not_initial(vite_stats: dict[str, Any]) -> None:
    graph = ViteParser().parse(vite_stats)
    vendor = graph.chunks["assets/vendor-77de.js"]
    assert vendor.initial is False
