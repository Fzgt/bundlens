"""Report renderers: JSON, Markdown, HTML and rich terminal output."""

from __future__ import annotations

from .json_report import analysis_to_dict, diff_to_dict, render_json

__all__ = ["analysis_to_dict", "diff_to_dict", "render_json"]
