from __future__ import annotations

from bundlens.models import Asset, BundleGraph, Chunk, Module


def make_graph() -> BundleGraph:
    graph = BundleGraph(tool="webpack")
    graph.add_module(Module(ident="1", name="./src/index.js", size=100, chunk_ids=["main"]))
    graph.add_module(
        Module(ident="2", name="node_modules/react/index.js", size=400, chunk_ids=["main"])
    )
    graph.add_chunk(Chunk(ident="main", name="main", module_idents=["1", "2"], entry=True))
    return graph


def test_total_module_size() -> None:
    graph = make_graph()
    assert graph.total_module_size == 500
    assert len(graph) == 2


def test_chunk_size_falls_back_to_modules() -> None:
    graph = make_graph()
    chunk = graph.chunks["main"]
    assert graph.chunk_size(chunk) == 500


def test_chunk_size_prefers_reported() -> None:
    graph = make_graph()
    graph.chunks["main"].reported_size = 480
    assert graph.chunk_size(graph.chunks["main"]) == 480


def test_total_size_prefers_assets() -> None:
    graph = make_graph()
    graph.add_asset(Asset(name="main.js", size=520, chunk_names=["main"]))
    assert graph.total_size == 520
    assert graph.total_asset_size == 520


def test_module_is_vendor() -> None:
    graph = make_graph()
    assert graph.modules["2"].is_vendor is True
    assert graph.modules["1"].is_vendor is False


def test_asset_kind() -> None:
    assert Asset(name="main.abc123.js", size=1).kind == "js"
    assert Asset(name="styles.css", size=1).kind == "css"
    assert Asset(name="LICENSE", size=1).kind == "other"
