"""bundlens - analyze frontend bundle stats from the terminal."""

from __future__ import annotations

from .errors import BundlensError, ParseError, UnknownFormatError
from .formatting import human_size
from .models import Asset, BundleGraph, Chunk, Module
from .parsers.detect import detect_format, load_graph, load_stats

__version__ = "0.1.0"

__all__ = [
    "Asset",
    "BundleGraph",
    "BundlensError",
    "Chunk",
    "Module",
    "ParseError",
    "UnknownFormatError",
    "__version__",
    "detect_format",
    "human_size",
    "load_graph",
    "load_stats",
]
