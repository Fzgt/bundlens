"""Machine-readable JSON rendering of analyses and diffs.

The JSON shape is the package's stable data contract: CI jobs and dashboards
consume it, so field names here should change only with a version bump.
"""

from __future__ import annotations

import json
from typing import Any

from ..analyze import Analysis
from ..diff import BundleDiff


def analysis_to_dict(analysis: Analysis) -> dict[str, Any]:
    """Serialize an :class:`Analysis` to plain JSON-friendly types."""
    return {
        "tool": analysis.tool,
        "total_size": analysis.total_size,
        "estimated_gzip": analysis.estimated_gzip,
        "total_module_size": analysis.total_module_size,
        "total_asset_size": analysis.total_asset_size,
        "module_count": analysis.module_count,
        "chunk_count": analysis.chunk_count,
        "vendor_size": analysis.vendor_size,
        "app_size": analysis.app_size,
        "chunks": [
            {
                "name": chunk.name,
                "size": chunk.size,
                "module_count": chunk.module_count,
                "entry": chunk.entry,
                "initial": chunk.initial,
                "share": round(chunk.share, 6),
                "files": chunk.files,
            }
            for chunk in analysis.chunks
        ],
        "largest_modules": [
            {
                "name": module.name,
                "size": module.size,
                "is_vendor": module.is_vendor,
                "share": round(module.share, 6),
            }
            for module in analysis.largest_modules
        ],
    }


def diff_to_dict(diff: BundleDiff) -> dict[str, Any]:
    """Serialize a :class:`BundleDiff` to plain JSON-friendly types."""

    def deltas(items: Any) -> list[dict[str, Any]]:
        return [
            {
                "name": item.name,
                "base_size": item.base_size,
                "head_size": item.head_size,
                "delta": item.delta,
                "status": item.status,
            }
            for item in items
        ]

    return {
        "base_total": diff.base_total,
        "head_total": diff.head_total,
        "total_delta": diff.total_delta,
        "modules": deltas(diff.modules),
        "chunks": deltas(diff.chunks),
    }


def render_json(obj: Analysis | BundleDiff | dict[str, Any], *, indent: int = 2) -> str:
    """Render an analysis, diff or raw mapping as a JSON string."""
    if isinstance(obj, Analysis):
        data: dict[str, Any] = analysis_to_dict(obj)
    elif isinstance(obj, BundleDiff):
        data = diff_to_dict(obj)
    else:
        data = obj
    return json.dumps(data, indent=indent, sort_keys=False)
