"""Normalized data model for a parsed bundle.

Every parser (webpack, Rollup, Vite) produces the same shape so the rest of the
package never has to care which bundler emitted the stats file.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any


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


@dataclass(slots=True)
class BundleGraph:
    """A whole parsed bundle: modules, chunks and emitted assets.

    Instances are built up incrementally by parsers and then treated as
    read-only by the analysis layer.
    """

    tool: str
    modules: dict[str, Module] = field(default_factory=dict)
    chunks: dict[str, Chunk] = field(default_factory=dict)
    assets: list[Asset] = field(default_factory=list)
    meta: dict[str, Any] = field(default_factory=dict)

    def add_module(self, module: Module) -> None:
        self.modules[module.ident] = module

    def add_chunk(self, chunk: Chunk) -> None:
        self.chunks[chunk.ident] = chunk

    def add_asset(self, asset: Asset) -> None:
        self.assets.append(asset)

    def chunk_size(self, chunk: Chunk) -> int:
        """Effective size of a chunk.

        Prefers the bundler-reported size and falls back to summing the sizes
        of the chunk's member modules.
        """
        if chunk.reported_size is not None:
            return chunk.reported_size
        return sum(
            self.modules[ident].size
            for ident in chunk.module_idents
            if ident in self.modules
        )

    @property
    def total_module_size(self) -> int:
        return sum(module.size for module in self.modules.values())

    @property
    def total_asset_size(self) -> int:
        return sum(asset.size for asset in self.assets)

    @property
    def total_size(self) -> int:
        """Best available total: emitted asset bytes, else summed modules."""
        return self.total_asset_size or self.total_module_size

    def iter_modules(self) -> Iterator[Module]:
        yield from self.modules.values()

    def __len__(self) -> int:
        return len(self.modules)
