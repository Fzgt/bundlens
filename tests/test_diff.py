from __future__ import annotations

from bundlens.diff import diff_graphs
from bundlens.models import BundleGraph, Chunk, Module


def _graph(modules: dict[str, int]) -> BundleGraph:
    graph = BundleGraph(tool="webpack")
    idents = []
    for name, size in modules.items():
        ident = name
        graph.add_module(Module(ident=ident, name=name, size=size, chunk_ids=["main"]))
        idents.append(ident)
    graph.add_chunk(Chunk(ident="main", name="main", module_idents=idents))
    return graph


def test_total_delta() -> None:
    base = _graph({"a.js": 100, "b.js": 200})
    head = _graph({"a.js": 150, "b.js": 200})
    result = diff_graphs(base, head)
    assert result.base_total == 300
    assert result.head_total == 350
    assert result.total_delta == 50


def test_added_and_removed() -> None:
    base = _graph({"a.js": 100, "old.js": 40})
    head = _graph({"a.js": 100, "new.js": 60})
    result = diff_graphs(base, head)
    assert [d.name for d in result.added] == ["new.js"]
    assert [d.name for d in result.removed] == ["old.js"]


def test_changed_only_reported() -> None:
    base = _graph({"a.js": 100, "b.js": 200})
    head = _graph({"a.js": 100, "b.js": 260})
    result = diff_graphs(base, head)
    names = [d.name for d in result.modules]
    assert names == ["b.js"]
    assert result.modules[0].status == "changed"
    assert result.modules[0].delta == 60


def test_regressions_sorted() -> None:
    base = _graph({"a.js": 100, "b.js": 100})
    head = _graph({"a.js": 400, "b.js": 100})
    result = diff_graphs(base, head)
    regressions = result.regressions(min_bytes=0)
    assert regressions[0].name == "main"
    assert regressions[0].delta == 300
