from __future__ import annotations

from typing import Any

import pytest

from bundlens.errors import UnknownFormatError
from bundlens.parsers.detect import detect_format, detect_parser


def test_detect_webpack(webpack_stats: dict[str, Any]) -> None:
    assert detect_format(webpack_stats) == "webpack"


def test_detect_vite_before_rollup(vite_stats: dict[str, Any]) -> None:
    # A vite document is also valid rollup output; vite must win.
    assert detect_format(vite_stats) == "vite"


def test_detect_rollup(rollup_stats: dict[str, Any]) -> None:
    assert detect_format(rollup_stats) == "rollup"


def test_detect_parser_returns_instance(webpack_stats: dict[str, Any]) -> None:
    parser = detect_parser(webpack_stats)
    assert parser.tool == "webpack"


def test_unknown_format_raises() -> None:
    with pytest.raises(UnknownFormatError):
        detect_format({"totally": "unrelated"})
