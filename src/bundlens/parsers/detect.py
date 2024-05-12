"""Auto-detection across the supported stats formats.

Parsers are tried most-specific first: Vite is a superset of Rollup, so it has
to win the sniff before the plain Rollup parser sees the document.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..errors import ParseError, UnknownFormatError
from ..models import BundleGraph
from .base import Parser, StatsData
from .rollup import RollupParser
from .vite import ViteParser
from .webpack import WebpackParser

# Ordering matters: ViteParser must be probed before RollupParser.
_PARSERS: tuple[Parser, ...] = (WebpackParser(), ViteParser(), RollupParser())


def detect_parser(data: StatsData) -> Parser:
    """Return the first parser that recognizes ``data``.

    Raises :class:`UnknownFormatError` when nothing matches.
    """
    for parser in _PARSERS:
        if parser.can_parse(data):
            return parser
    raise UnknownFormatError(
        "could not detect a supported stats format "
        "(expected webpack, rollup or vite output)"
    )


def detect_format(data: StatsData) -> str:
    """Return the short name of the bundler that produced ``data``."""
    return detect_parser(data).tool


def load_stats(path: str | Path) -> StatsData:
    """Read and decode a stats JSON file into a plain dict."""
    file = Path(path)
    try:
        text = file.read_text(encoding="utf-8")
    except OSError as exc:
        raise ParseError(f"could not read stats file: {file}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ParseError(f"invalid JSON in {file}: {exc}") from exc
    if not isinstance(data, dict):
        raise ParseError("stats file must contain a JSON object at the top level")
    return data


def load_graph(source: str | Path | StatsData) -> BundleGraph:
    """Load a :class:`BundleGraph` from a file path or an in-memory stats dict."""
    data = source if isinstance(source, dict) else load_stats(source)
    return detect_parser(data).parse(data)
