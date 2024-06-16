"""Parser for Vite builds.

Vite drives Rollup, so the bundle shape is identical to :mod:`rollup` output;
the tell-tale difference is the ``viteMetadata`` block Vite attaches to each
chunk (carrying imported CSS and static assets). We reuse the Rollup parsing and
just fold that extra CSS back into the owning chunk's file list.
"""

from __future__ import annotations

from typing import Any

from ..models import BundleGraph
from .base import StatsData
from .rollup import RollupParser


class ViteParser(RollupParser):
    tool = "vite"

    def can_parse(self, data: StatsData) -> bool:
        if not isinstance(data, dict) or not isinstance(data.get("output"), list):
            return False
        if data.get("tool") == "vite" or "vite" in data:
            return True
        return any(
            isinstance(item, dict) and "viteMetadata" in item
            for item in data["output"]
        )

    def parse(self, data: StatsData) -> BundleGraph:
        graph = super().parse(data)
        graph.tool = self.tool
        graph.meta["framework"] = "vite"
        self._attach_imported_css(graph, data)
        return graph

    def _attach_imported_css(self, graph: BundleGraph, data: StatsData) -> None:
        for item in data.get("output", []):
            if not isinstance(item, dict):
                continue
            meta = item.get("viteMetadata")
            file_name = str(item.get("fileName", ""))
            chunk = graph.chunks.get(file_name)
            if chunk is None or not isinstance(meta, dict):
                continue
            for css in _as_list(meta.get("importedCss")):
                if css not in chunk.files:
                    chunk.files.append(css)


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value]
    return []
