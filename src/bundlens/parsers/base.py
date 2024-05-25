"""Parser protocol shared by every stats-format adapter."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..models import BundleGraph

StatsData = dict[str, Any]


class Parser(ABC):
    """Turn a decoded stats JSON document into a :class:`BundleGraph`.

    Concrete parsers advertise the tool they understand via :attr:`tool` and a
    cheap :meth:`can_parse` sniff used for auto-detection.
    """

    #: Short identifier for the bundler this parser targets.
    tool: str = "unknown"

    @abstractmethod
    def can_parse(self, data: StatsData) -> bool:
        """Return True when ``data`` looks like this parser's format."""

    @abstractmethod
    def parse(self, data: StatsData) -> BundleGraph:
        """Build a normalized graph from ``data``."""
