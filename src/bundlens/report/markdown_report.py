"""Markdown rendering, tuned for pasting into CI pull-request comments."""

from __future__ import annotations

from ..analyze import Analysis
from ..budget import BudgetReport
from ..diff import BundleDiff, SizeDelta
from ..formatting import format_delta, human_size


def _pct(fraction: float) -> str:
    return f"{fraction * 100:.1f}%"


def render_analysis(analysis: Analysis) -> str:
    """Render an :class:`Analysis` as a Markdown document."""
    lines = [
        f"# Bundle report ({analysis.tool})",
        "",
        f"- **Total:** {human_size(analysis.total_size)} "
        f"(~{human_size(analysis.estimated_gzip)} gzip)",
        f"- **Modules:** {analysis.module_count}",
        f"- **Chunks:** {analysis.chunk_count}",
        f"- **Vendor:** {human_size(analysis.vendor_size)} ({_pct(analysis.vendor_share)})",
        "",
        "## Chunks",
        "",
        "| Chunk | Size | Modules | Share |",
        "| --- | ---: | ---: | ---: |",
    ]
    for chunk in analysis.chunks:
        lines.append(
            f"| {chunk.name} | {human_size(chunk.size)} | "
            f"{chunk.module_count} | {_pct(chunk.share)} |"
        )
    lines += ["", "## Largest modules", "", "| Module | Size | Share |", "| --- | ---: | ---: |"]
    for module in analysis.largest_modules:
        lines.append(f"| `{module.name}` | {human_size(module.size)} | {_pct(module.share)} |")
    return "\n".join(lines) + "\n"


def _delta_rows(items: list[SizeDelta]) -> list[str]:
    rows = []
    for item in items:
        rows.append(
            f"| {item.name} | {human_size(item.base_size)} | "
            f"{human_size(item.head_size)} | {format_delta(item.delta)} | {item.status} |"
        )
    return rows


def render_diff(diff: BundleDiff, budget: BudgetReport | None = None) -> str:
    """Render a :class:`BundleDiff` (optionally with budget results) as Markdown."""
    lines = [
        "# Bundle diff",
        "",
        f"**Total:** {human_size(diff.base_total)} → {human_size(diff.head_total)} "
        f"({format_delta(diff.total_delta)})",
        "",
    ]
    if diff.chunks:
        lines += [
            "## Chunk changes",
            "",
            "| Chunk | Before | After | Δ | Status |",
            "| --- | ---: | ---: | ---: | --- |",
            *_delta_rows(diff.chunks),
            "",
        ]
    if budget is not None and not budget.ok:
        lines += ["## Budget violations", ""]
        for violation in budget.violations:
            lines.append(
                f"- **{violation.scope}** exceeds budget by "
                f"{human_size(violation.over_by)} "
                f"({human_size(violation.actual)} > {human_size(violation.limit)})"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
