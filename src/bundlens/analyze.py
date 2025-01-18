"""Turn a :class:`BundleGraph` into the numeric summaries reports render.

Keeping all the aggregation here means the terminal, JSON, Markdown and HTML
renderers stay dumb: they receive a fully-computed :class:`Analysis` and only
worry about presentation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .formatting import estimate_gzip
from .models import BundleGraph


def _share(part: int, whole: int) -> float:
    return part / whole if whole else 0.0


@dataclass(slots=True)
class ModuleStat:
    name: str
    size: int
    is_vendor: bool
    share: float


@dataclass(slots=True)
class ChunkStat:
    name: str
    size: int
    module_count: int
    entry: bool
    initial: bool
    share: float
    files: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Analysis:
    """Everything a report needs about one bundle."""

    tool: str
    total_module_size: int
    total_asset_size: int
    module_count: int
    chunk_count: int
    vendor_size: int
    app_size: int
    chunks: list[ChunkStat]
    largest_modules: list[ModuleStat]

    @property
    def total_size(self) -> int:
        # "Stat size": the sum of module sizes. Consistent across bundlers, and
        # unlike the emitted-asset total it is never skewed by tools that report
        # JS chunks separately from their asset list (Rollup/Vite).
        return self.total_module_size

    @property
    def vendor_share(self) -> float:
        return _share(self.vendor_size, self.total_module_size)

    @property
    def estimated_gzip(self) -> int:
        """Ballpark gzipped size of the whole bundle."""
        return estimate_gzip(self.total_size)


def analyze(graph: BundleGraph, *, top: int = 10) -> Analysis:
    """Compute an :class:`Analysis` for ``graph``.

    ``top`` bounds how many of the largest modules are surfaced.
    """
    total_module = graph.total_module_size
    vendor = sum(module.size for module in graph.iter_modules() if module.is_vendor)

    total_chunk = sum(graph.chunk_size(chunk) for chunk in graph.chunks.values())
    chunks: list[ChunkStat] = []
    for chunk in graph.chunks.values():
        size = graph.chunk_size(chunk)
        chunks.append(
            ChunkStat(
                name=chunk.name,
                size=size,
                module_count=len(chunk.module_idents),
                entry=chunk.entry,
                initial=chunk.initial,
                share=_share(size, total_chunk),
                files=list(chunk.files),
            )
        )
    chunks.sort(key=lambda stat: (-stat.size, stat.name))

    ranked = sorted(graph.iter_modules(), key=lambda m: (-m.size, m.name))[:top]
    largest = [
        ModuleStat(
            name=module.name,
            size=module.size,
            is_vendor=module.is_vendor,
            share=_share(module.size, total_module),
        )
        for module in ranked
    ]

    return Analysis(
        tool=graph.tool,
        total_module_size=total_module,
        total_asset_size=graph.total_asset_size,
        module_count=len(graph.modules),
        chunk_count=len(graph.chunks),
        vendor_size=vendor,
        app_size=total_module - vendor,
        chunks=chunks,
        largest_modules=largest,
    )
