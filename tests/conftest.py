from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / name).read_text())


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def webpack_stats() -> dict[str, Any]:
    return load_fixture("webpack-stats.json")


@pytest.fixture
def rollup_stats() -> dict[str, Any]:
    return load_fixture("rollup-stats.json")


@pytest.fixture
def vite_stats() -> dict[str, Any]:
    return load_fixture("vite-stats.json")
