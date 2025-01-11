"""Load :class:`Budget` objects from ``bundlens.toml`` or ``pyproject.toml``.

Sizes may be written as plain byte integers or human strings like ``"250 KB"``
so budget files stay readable. On Python 3.10 the standard library has no
``tomllib``, so we fall back to the third-party ``tomli`` backport.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from .budget import Budget
from .errors import BudgetError
from .formatting import parse_size

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - exercised only on 3.10
    import tomli as tomllib

__all__ = ["load_config", "parse_size"]


def _budget_from_section(section: dict[str, Any]) -> Budget:
    chunks_raw = section.get("chunks", {})
    if not isinstance(chunks_raw, dict):
        raise BudgetError("[budget.chunks] must be a table")
    chunks = {str(name): parse_size(limit) for name, limit in chunks_raw.items()}
    total = section.get("total")
    per_chunk = section.get("per_chunk")
    return Budget(
        total=parse_size(total) if total is not None else None,
        per_chunk=parse_size(per_chunk) if per_chunk is not None else None,
        chunks=chunks,
    )


def load_config(path: str | Path) -> Budget:
    """Read a budget from a TOML file (``bundlens.toml`` or ``pyproject.toml``)."""
    file = Path(path)
    try:
        raw = tomllib.loads(file.read_text(encoding="utf-8"))
    except OSError as exc:
        raise BudgetError(f"could not read config: {file}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise BudgetError(f"invalid TOML in {file}: {exc}") from exc

    root: dict[str, Any] = raw
    if file.name == "pyproject.toml":
        tool = raw.get("tool", {})
        root = tool.get("bundlens", {}) if isinstance(tool, dict) else {}

    section = root.get("budget", root)
    if not isinstance(section, dict):
        raise BudgetError("[budget] must be a table")
    return _budget_from_section(section)
