"""Normalized data model for a parsed bundle.

Every parser (webpack, Rollup, Vite) produces the same shape so the rest of the
package never has to care which bundler emitted the stats file.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Module:
    """A single source module that ended up in the bundle.

    ``name`` is the human-facing path (e.g. ``./src/app.js`` or
    ``node_modules/react/index.js``); ``ident`` is the bundler's internal id,
    which is what chunk membership is keyed on.
    """

    ident: str
    name: str
    size: int
    chunk_ids: list[str] = field(default_factory=list)

    @property
    def is_vendor(self) -> bool:
        """True when the module comes from ``node_modules``."""
        return "node_modules" in self.name


@dataclass(slots=True)
class Chunk:
    """A bundler chunk: a group of modules emitted together."""

    ident: str
    name: str
    module_idents: list[str] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    entry: bool = False
    initial: bool = False
    # Size as reported by the bundler; falls back to the sum of member modules
    # when the stats file does not carry a chunk size.
    reported_size: int | None = None


@dataclass(slots=True)
class Asset:
    """An emitted output file (``.js``, ``.css`` ...)."""

    name: str
    size: int
    chunk_names: list[str] = field(default_factory=list)

    @property
    def kind(self) -> str:
        """Coarse asset type derived from the file extension."""
        _, _, ext = self.name.rpartition(".")
        return ext.lower() if ext and ext != self.name else "other"
