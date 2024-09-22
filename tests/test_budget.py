from __future__ import annotations

from typing import Any

from bundlens.analyze import analyze
from bundlens.budget import Budget, evaluate
from bundlens.parsers.webpack import WebpackParser


def _analysis(webpack_stats: dict[str, Any]) -> Any:
    return analyze(WebpackParser().parse(webpack_stats))


def test_no_violations_when_under_budget(webpack_stats: dict[str, Any]) -> None:
    report = evaluate(_analysis(webpack_stats), Budget(total=10_000_000))
    assert report.ok is True
    assert report.violations == []


def test_total_violation(webpack_stats: dict[str, Any]) -> None:
    report = evaluate(_analysis(webpack_stats), Budget(total=1_000))
    assert report.ok is False
    assert report.violations[0].scope == "total"
    assert report.violations[0].over_by > 0


def test_per_chunk_default(webpack_stats: dict[str, Any]) -> None:
    report = evaluate(_analysis(webpack_stats), Budget(per_chunk=10_000))
    scopes = {v.scope for v in report.violations}
    assert "vendors" in scopes
    assert "main" not in scopes


def test_pattern_limit() -> None:
    budget = Budget(chunks={"vend*": 5_000})
    assert budget.limit_for("vendors") == 5_000
    assert budget.limit_for("main") is None


def test_exact_name_beats_pattern() -> None:
    budget = Budget(chunks={"main": 100, "*": 999})
    assert budget.limit_for("main") == 100
