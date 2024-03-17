"""Exception hierarchy for bundlens.

Everything the library raises on purpose inherits from :class:`BundlensError`,
so callers (and the CLI) can catch a single base type.
"""

from __future__ import annotations


class BundlensError(Exception):
    """Base class for all bundlens errors."""


class ParseError(BundlensError):
    """Raised when a stats file cannot be parsed into a bundle graph."""


class UnknownFormatError(ParseError):
    """Raised when the stats format cannot be detected."""


class BudgetError(BundlensError):
    """Raised when a budget configuration is invalid."""
