"""Compare two bundles and surface what grew, shrank, appeared or vanished.

Modules and chunks are matched by *name* rather than by the bundler's internal
id, because ids (content hashes, numeric indices) churn between builds while the
source path stays stable.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import BundleGraph


@dataclass(slots=True)
class SizeDelta:
    name: str
    base_size: int
    head_size: int

    @property
    def delta(self) -> int:
        return self.head_size - self.base_size

    @property
    def status(self) -> str:
        if self.base_size == 0:
            return "added"
        if self.head_size == 0:
            return "removed"
        return "changed"


@dataclass(slots=True)
class BundleDiff:
    base_total: int
    head_total: int
    modules: list[SizeDelta]
    chunks: list[SizeDelta]

    @property
    def total_delta(self) -> int:
        return self.head_total - self.base_total

    @property
    def added(self) -> list[SizeDelta]:
        return [d for d in self.modules if d.status == "added"]

    @property
    def removed(self) -> list[SizeDelta]:
        return [d for d in self.modules if d.status == "removed"]

    def regressions(self, min_bytes: int = 0) -> list[SizeDelta]:
        """Chunks that grew by more than ``min_bytes``, largest first."""
        grown = [c for c in self.chunks if c.delta > min_bytes]
        return sorted(grown, key=lambda c: -c.delta)


def _module_sizes(graph: BundleGraph) -> dict[str, int]:
    out: dict[str, int] = {}
    for module in graph.iter_modules():
        out[module.name] = out.get(module.name, 0) + module.size
    return out


def _chunk_sizes(graph: BundleGraph) -> dict[str, int]:
    out: dict[str, int] = {}
    for chunk in graph.chunks.values():
        out[chunk.name] = out.get(chunk.name, 0) + graph.chunk_size(chunk)
    return out


def _deltas(base: dict[str, int], head: dict[str, int]) -> list[SizeDelta]:
    deltas: list[SizeDelta] = []
    for name in set(base) | set(head):
        before = base.get(name, 0)
        after = head.get(name, 0)
        if before != after:
            deltas.append(SizeDelta(name=name, base_size=before, head_size=after))
    deltas.sort(key=lambda d: (-abs(d.delta), d.name))
    return deltas


def diff_graphs(base: BundleGraph, head: BundleGraph) -> BundleDiff:
    """Diff two parsed bundles into a :class:`BundleDiff`."""
    return BundleDiff(
        base_total=base.total_module_size,
        head_total=head.total_module_size,
        modules=_deltas(_module_sizes(base), _module_sizes(head)),
        chunks=_deltas(_chunk_sizes(base), _chunk_sizes(head)),
    )
