from __future__ import annotations

from typing import Any

from rich.console import Console

from bundlens.analyze import analyze
from bundlens.diff import diff_graphs
from bundlens.models import BundleGraph, Chunk, Module
from bundlens.parsers.webpack import WebpackParser
from bundlens.report import terminal


def _render(func: Any, arg: Any) -> str:
    console = Console(record=True, width=100, force_terminal=False)
    func(arg, console)
    return console.export_text()


def test_render_analysis_text(webpack_stats: dict[str, Any]) -> None:
    analysis = analyze(WebpackParser().parse(webpack_stats))
    text = _render(terminal.render_analysis, analysis)
    assert "vendors" in text
    assert "Largest modules" in text


def test_render_diff_growth() -> None:
    base = BundleGraph(tool="webpack")
    base.add_module(Module(ident="a", name="a.js", size=100, chunk_ids=["main"]))
    base.add_chunk(Chunk(ident="main", name="main", module_idents=["a"]))
    head = BundleGraph(tool="webpack")
    head.add_module(Module(ident="a", name="a.js", size=400, chunk_ids=["main"]))
    head.add_chunk(Chunk(ident="main", name="main", module_idents=["a"]))
    text = _render(terminal.render_diff, diff_graphs(base, head))
    assert "Chunk changes" in text
    assert "main" in text
