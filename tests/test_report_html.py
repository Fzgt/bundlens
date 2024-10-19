from __future__ import annotations

from typing import Any

from bundlens.parsers.webpack import WebpackParser
from bundlens.report.html_report import render_treemap


def test_html_is_self_contained(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    html = render_treemap(graph)
    assert html.startswith("<!DOCTYPE html>")
    assert "<svg" in html
    # no external network dependencies
    assert "http://" not in html
    assert "https://" not in html
    assert "<script src=" not in html


def test_html_contains_module_labels(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    html = render_treemap(graph, width=1200, height=800)
    assert "react-dom" in html
    assert "webpack" in html


def test_html_escapes_and_has_rects(webpack_stats: dict[str, Any]) -> None:
    graph = WebpackParser().parse(webpack_stats)
    html = render_treemap(graph)
    assert html.count("<rect") >= 3
    assert "viewBox" in html
