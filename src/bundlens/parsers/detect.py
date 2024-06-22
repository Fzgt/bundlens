"""Auto-detection across the supported stats formats.

Parsers are tried most-specific first: Vite is a superset of Rollup, so it has
to win the sniff before the plain Rollup parser sees the document.
"""

from __future__ import annotations

from ..errors import UnknownFormatError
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
