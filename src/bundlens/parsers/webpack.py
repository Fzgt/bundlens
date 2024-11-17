"""Parser for ``webpack --json`` / ``stats.toJson()`` output.

Webpack emits three top-level arrays we care about: ``modules``, ``chunks`` and
``assets``. Module ids and chunk ids may be integers or strings, so everything
is coerced to ``str`` before it lands in the graph.
"""

from __future__ import annotations

from typing import Any

from ..models import Asset, BundleGraph, Chunk, Module
from .base import Parser, StatsData


def _as_str(value: Any) -> str:
    return str(value)


def _str_list(values: Any) -> list[str]:
    if not isinstance(values, list):
        return []
    return [_as_str(v) for v in values]


class WebpackParser(Parser):
    tool = "webpack"

    def can_parse(self, data: StatsData) -> bool:
        return (
            isinstance(data, dict)
            and isinstance(data.get("modules"), list)
            and isinstance(data.get("chunks"), list)
        )

    def parse(self, data: StatsData) -> BundleGraph:
        graph = BundleGraph(tool=self.tool)

        for raw in data.get("modules", []):
            module = self._module(raw)
            if module is not None:
                graph.add_module(module)

        for raw in data.get("chunks", []):
            graph.add_chunk(self._chunk(raw))

        for raw in data.get("assets", []):
            graph.add_asset(self._asset(raw))

        self._backfill_chunk_membership(graph)
        graph.meta["hash"] = data.get("hash")
        return graph

    def _backfill_chunk_membership(self, graph: BundleGraph) -> None:
        """Fill in chunk membership from module ``chunks`` back-references.

        Some webpack configs emit chunks without an inline ``modules`` array
        (``chunkModules: false``); in that case we recover membership from each
        module's own ``chunk_ids`` so chunk sizes are still correct.
        """
        for chunk in graph.chunks.values():
            if chunk.module_idents:
                continue
            chunk.module_idents = [
                module.ident for module in graph.iter_modules() if chunk.ident in module.chunk_ids
            ]

    def _module(self, raw: dict[str, Any]) -> Module | None:
        ident = raw.get("id")
        name = raw.get("name")
        if name is None:
            return None
        if ident is None:
            ident = name
        return Module(
            ident=_as_str(ident),
            name=_as_str(name),
            size=int(raw.get("size", 0) or 0),
            chunk_ids=_str_list(raw.get("chunks")),
        )

    def _chunk(self, raw: dict[str, Any]) -> Chunk:
        names = _str_list(raw.get("names"))
        ident = _as_str(raw.get("id"))
        module_idents = [
            _as_str(m.get("id", m.get("name")))
            for m in raw.get("modules", [])
            if isinstance(m, dict)
        ]
        reported = raw.get("size")
        return Chunk(
            ident=ident,
            name=names[0] if names else ident,
            module_idents=module_idents,
            files=_str_list(raw.get("files")),
            entry=bool(raw.get("entry", False)),
            initial=bool(raw.get("initial", False)),
            reported_size=int(reported) if isinstance(reported, int | float) else None,
        )

    def _asset(self, raw: dict[str, Any]) -> Asset:
        return Asset(
            name=_as_str(raw.get("name", "")),
            size=int(raw.get("size", 0) or 0),
            chunk_names=_str_list(raw.get("chunks")),
        )
