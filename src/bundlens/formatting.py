"""Byte-size formatting and parsing helpers shared across the package."""

from __future__ import annotations

import re
from typing import Any

from .errors import BudgetError

_UNITS = ("B", "KB", "MB", "GB", "TB")

_SIZE_UNITS = {
    "b": 1,
    "kb": 1024,
    "kib": 1024,
    "mb": 1024**2,
    "mib": 1024**2,
    "gb": 1024**3,
    "gib": 1024**3,
}
_SIZE_RE = re.compile(r"^([0-9]*\.?[0-9]+)([a-z]*)$")


def human_size(num_bytes: float, precision: int = 1) -> str:
    """Render a byte count as a short human-readable string.

    Uses 1024-based units (the convention webpack and friends report in) and
    trims trailing zeros so ``1024`` becomes ``"1 KB"`` rather than ``"1.0 KB"``.
    """
    if num_bytes < 0:
        return "-" + human_size(-num_bytes, precision)

    value = float(num_bytes)
    for unit in _UNITS:
        if value < 1024 or unit == _UNITS[-1]:
            if unit == "B":
                return f"{int(value)} {unit}"
            rendered = f"{value:.{precision}f}".rstrip("0").rstrip(".")
            return f"{rendered} {unit}"
        value /= 1024
    # unreachable, but keeps type-checkers happy
    return f"{value:.{precision}f} {_UNITS[-1]}"


def percent(part: float, whole: float, precision: int = 1) -> str:
    """Format ``part / whole`` as a percentage string, guarding divide-by-zero."""
    if whole == 0:
        return "0%"
    ratio = (part / whole) * 100
    rendered = f"{ratio:.{precision}f}".rstrip("0").rstrip(".")
    return f"{rendered}%"


def format_delta(delta: int, precision: int = 1) -> str:
    """Format a signed byte delta with an explicit ``+``/``-`` sign."""
    if delta == 0:
        return "±0 B"
    sign = "+" if delta > 0 else "-"
    return f"{sign}{human_size(abs(delta), precision)}"


def estimate_gzip(size: int, ratio: float = 0.33) -> int:
    """Rough gzip-on-the-wire estimate for a raw byte count.

    JavaScript typically compresses to ~30-40% of its raw size, so a flat ratio
    is a serviceable ballpark for budgeting.
    """
    # TODO: compute the real gzip length when the raw chunk code is available.
    return int(size * ratio)


def parse_size(value: Any) -> int:
    """Parse a size given as bytes (int/float) or a human string like ``2 MB``."""
    if isinstance(value, bool):
        raise BudgetError(f"invalid size: {value!r}")
    if isinstance(value, int | float):
        return int(value)
    match = _SIZE_RE.match(str(value).strip().lower().replace(" ", ""))
    if match is None:
        raise BudgetError(f"invalid size: {value!r}")
    number, unit = match.group(1), match.group(2) or "b"
    if unit not in _SIZE_UNITS:
        raise BudgetError(f"unknown size unit in {value!r}")
    return int(float(number) * _SIZE_UNITS[unit])
