from __future__ import annotations

from pathlib import Path

import pytest

from bundlens.config import load_config, parse_size
from bundlens.errors import BudgetError


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1024", 1024),
        ("1 KB", 1024),
        ("1.5kb", 1536),
        ("2 MB", 2 * 1024 * 1024),
        ("10", 10),
    ],
)
def test_parse_size(text: str, expected: int) -> None:
    assert parse_size(text) == expected


def test_parse_size_int_passthrough() -> None:
    assert parse_size(4096) == 4096


def test_parse_size_rejects_garbage() -> None:
    with pytest.raises(BudgetError):
        parse_size("banana")


def test_load_bundlens_toml(tmp_path: Path) -> None:
    config = tmp_path / "bundlens.toml"
    config.write_text(
        """
[budget]
total = "150 KB"
per_chunk = "80 KB"

[budget.chunks]
vendors = "140 KB"
"main*" = "20 KB"
"""
    )
    budget = load_config(config)
    assert budget.total == 150 * 1024
    assert budget.per_chunk == 80 * 1024
    assert budget.limit_for("vendors") == 140 * 1024
    assert budget.limit_for("main.abc") == 20 * 1024


def test_load_pyproject_table(tmp_path: Path) -> None:
    config = tmp_path / "pyproject.toml"
    config.write_text(
        """
[tool.bundlens.budget]
total = "300 KB"
"""
    )
    budget = load_config(config)
    assert budget.total == 300 * 1024
    assert budget.per_chunk is None
