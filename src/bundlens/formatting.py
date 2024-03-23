"""Byte-size formatting helpers shared across reports."""

from __future__ import annotations

_UNITS = ("B", "KB", "MB", "GB", "TB")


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
