from __future__ import annotations

from typing import Any

from bundlens.analyze import analyze
from bundlens.budget import Budget, evaluate
from bundlens.diff import diff_graphs
from bundlens.parsers.webpack import WebpackParser
from bundlens.report.markdown_report import render_analysis, render_diff


def test_analysis_markdown_has_tables(webpack_stats: dict[str, Any]) -> None:
    analysis = analyze(WebpackParser().parse(webpack_stats))
    md = render_analysis(analysis)
    assert md.startswith("# Bundle report (webpack)")
    assert "| Chunk | Size | Modules | Share |" in md
    assert "vendors" in md
    assert md.endswith("\n")


def test_diff_markdown_reports_total(webpack_stats: dict[str, Any]) -> None:
    base = WebpackParser().parse(webpack_stats)
    head = WebpackParser().parse(webpack_stats)
    md = render_diff(diff_graphs(base, head))
    assert "# Bundle diff" in md
    assert "±0 B" in md


def test_diff_markdown_includes_budget(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    analysis = analyze(graph)
    report = evaluate(analysis, Budget(total=1000))
    md = render_diff(diff_graphs(graph, graph), report)
    assert "## Budget violations" in md
    assert "exceeds budget" in md
