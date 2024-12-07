from __future__ import annotations

import pytest

from bundlens.formatting import estimate_gzip, format_delta, human_size, percent


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "0 B"),
        (512, "512 B"),
        (1024, "1 KB"),
        (1536, "1.5 KB"),
        (1024 * 1024, "1 MB"),
        (int(2.5 * 1024 * 1024), "2.5 MB"),
    ],
)
def test_human_size(value: int, expected: str) -> None:
    assert human_size(value) == expected


def test_human_size_negative() -> None:
    assert human_size(-1024) == "-1 KB"


def test_percent() -> None:
    assert percent(1, 4) == "25%"
    assert percent(1, 3, precision=2) == "33.33%"
    assert percent(5, 0) == "0%"


def test_format_delta() -> None:
    assert format_delta(0) == "±0 B"
    assert format_delta(2048) == "+2 KB"
    assert format_delta(-1536) == "-1.5 KB"


def test_estimate_gzip() -> None:
    assert estimate_gzip(1000) == 330
    assert estimate_gzip(1000, ratio=0.5) == 500
    assert estimate_gzip(0) == 0
