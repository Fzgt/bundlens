from __future__ import annotations

import json
from typing import Any

from bundlens.analyze import analyze
from bundlens.diff import diff_graphs
from bundlens.parsers.webpack import WebpackParser
from bundlens.report.json_report import analysis_to_dict, render_json


def test_analysis_dict_shape(webpack_stats: dict[str, Any]) -> None:
    analysis = analyze(WebpackParser().parse(webpack_stats))
    data = analysis_to_dict(analysis)
    assert data["tool"] == "webpack"
    assert data["module_count"] == 6
    assert isinstance(data["chunks"], list)
    assert data["chunks"][0]["name"] == "vendors"


def test_render_json_roundtrips(webpack_stats: dict[str, Any]) -> None:
    analysis = analyze(WebpackParser().parse(webpack_stats))
    text = render_json(analysis)
    parsed = json.loads(text)
    assert parsed["total_module_size"] == 144100


def test_render_diff_json(webpack_stats: dict[str, Any]) -> None:
    base = WebpackParser().parse(webpack_stats)
    head = WebpackParser().parse(webpack_stats)
    parsed = json.loads(render_json(diff_graphs(base, head)))
    assert parsed["total_delta"] == 0
    assert parsed["modules"] == []
