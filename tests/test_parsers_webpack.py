from __future__ import annotations

from typing import Any

from bundlens.parsers.webpack import WebpackParser


def test_can_parse(webpack_stats: dict[str, Any]) -> None:
    assert WebpackParser().can_parse(webpack_stats) is True
    assert WebpackParser().can_parse({"output": {}}) is False


def test_parse_modules_and_chunks(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    assert graph.tool == "webpack"
    assert len(graph) == 6
    assert graph.total_module_size == 144100
    assert graph.meta["hash"] == "a1b2c3d4e5f6"


def test_chunk_names_and_membership(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    vendors = graph.chunks["1"]
    assert vendors.name == "vendors"
    assert vendors.initial is True
    assert len(vendors.module_idents) == 3
    assert graph.chunk_size(vendors) == 138000


def test_assets(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    names = {asset.name for asset in graph.assets}
    assert "vendors.d4e5f6.js" in names
    assert graph.total_asset_size == 8200 + 141000 + 2400


def test_vendor_detection(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    vendor_modules = [m for m in graph.iter_modules() if m.is_vendor]
    assert len(vendor_modules) == 3


def test_backfill_membership_without_chunk_modules() -> None:
    data = {
        "modules": [
            {"id": "./a.js", "name": "./a.js", "size": 100, "chunks": [0]},
            {"id": "./b.js", "name": "./b.js", "size": 200, "chunks": [0]},
        ],
        "chunks": [{"id": 0, "names": ["main"], "files": ["main.js"]}],
        "assets": [],
    }
    graph = WebpackParser().parse(data)
    chunk = graph.chunks["0"]
    assert sorted(chunk.module_idents) == ["./a.js", "./b.js"]
    assert graph.chunk_size(chunk) == 300
