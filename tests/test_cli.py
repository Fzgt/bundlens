from __future__ import annotations

import json
from pathlib import Path

import pytest

from bundlens.cli import main


def _webpack(fixtures_dir: Path) -> str:
    return str(fixtures_dir / "webpack-stats.json")


def test_analyze_table(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["analyze", _webpack(fixtures_dir)])
    out = capsys.readouterr().out
    assert code == 0
    assert "vendors" in out


def test_analyze_json(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["analyze", _webpack(fixtures_dir), "--format", "json"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert payload["tool"] == "webpack"


def test_diff_same_file_is_zero(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    stats = _webpack(fixtures_dir)
    code = main(["diff", stats, stats, "--format", "md"])
    assert code == 0
    assert "±0 B" in capsys.readouterr().out


def test_budget_pass(fixtures_dir: Path) -> None:
    code = main(["budget", _webpack(fixtures_dir), "--max-total", "10MB"])
    assert code == 0


def test_budget_fail(fixtures_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["budget", _webpack(fixtures_dir), "--max-total", "1KB"])
    assert code == 1
    assert "total" in capsys.readouterr().out


def test_treemap_writes_html(fixtures_dir: Path, tmp_path: Path) -> None:
    out = tmp_path / "tree.html"
    code = main(["treemap", _webpack(fixtures_dir), "--output", str(out)])
    assert code == 0
    assert out.read_text().startswith("<!DOCTYPE html>")


def test_missing_file_returns_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["analyze", str(tmp_path / "nope.json")])
    assert code == 2
    assert "error" in capsys.readouterr().err


def test_diff_fail_on_regression(fixtures_dir: Path, tmp_path: Path) -> None:
    base = tmp_path / "base.json"
    head = tmp_path / "head.json"
    base.write_text((fixtures_dir / "webpack-stats.json").read_text())
    # A bigger head: bump the "main" chunk's reported size well past the base.
    data = json.loads(base.read_text())
    data["chunks"][0]["size"] += 500_000
    head.write_text(json.dumps(data))
    code = main(["diff", str(base), str(head), "--fail-on-regression", "--min-delta", "1KB"])
    assert code == 1
