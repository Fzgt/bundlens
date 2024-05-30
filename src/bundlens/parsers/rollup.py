"""Parser for Rollup's ``RollupOutput`` shape (``{ "output": [...] }``).

Each entry is either a ``chunk`` (with a ``modules`` map of
``id -> {renderedLength, originalLength}``) or an ``asset``. Vite builds on top
of Rollup, so :mod:`bundlens.parsers.vite` reuses most of this logic.
"""

from __future__ import annotations

from typing import Any

from ..models import Asset, BundleGraph, Chunk, Module
from .base import Parser, StatsData


def _module_size(entry: dict[str, Any]) -> int:
    for key in ("renderedLength", "originalLength", "size"):
        value = entry.get(key)
        if isinstance(value, int | float):
            return int(value)
    return 0


class RollupParser(Parser):
    tool = "rollup"

    def can_parse(self, data: StatsData) -> bool:
        output = data.get("output") if isinstance(data, dict) else None
        if not isinstance(output, list):
            return False
        return any(
            isinstance(item, dict) and item.get("type") in {"chunk", "asset"}
            for item in output
        )

    def parse(self, data: StatsData) -> BundleGraph:
        graph = BundleGraph(tool=self.tool)
        for item in data.get("output", []):
            if not isinstance(item, dict):
                continue
            if item.get("type") == "chunk":
                self._add_chunk(graph, item)
            elif item.get("type") == "asset":
                graph.add_asset(self._asset(item))
        return graph

    def _add_chunk(self, graph: BundleGraph, item: dict[str, Any]) -> None:
        file_name = str(item.get("fileName", ""))
        modules = item.get("modules")
        module_idents: list[str] = []
        if isinstance(modules, dict):
            for ident, entry in modules.items():
                if not isinstance(entry, dict):
                    continue
                graph.add_module(
                    Module(
                        ident=str(ident),
                        name=str(ident),
                        size=_module_size(entry),
                        chunk_ids=[file_name],
                    )
                )
                module_idents.append(str(ident))

        code = item.get("code")
        chunk = Chunk(
            ident=file_name,
            name=str(item.get("name") or file_name),
            module_idents=module_idents,
            files=[file_name],
            entry=bool(item.get("isEntry", False)),
            initial=bool(item.get("isEntry", False)) or not item.get("isDynamicEntry", False),
            reported_size=len(code) if isinstance(code, str) else None,
        )
        graph.add_chunk(chunk)

    def _asset(self, item: dict[str, Any]) -> Asset:
        source = item.get("source")
        if isinstance(source, str):
            size = len(source.encode("utf-8"))
        elif isinstance(source, list):
            size = len(source)
        else:
            size = int(item.get("size", 0) or 0)
        return Asset(name=str(item.get("fileName", "")), size=size)
