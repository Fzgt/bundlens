"""Rich console rendering of analyses and diffs."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..analyze import Analysis
from ..diff import BundleDiff
from ..formatting import format_delta, human_size


def _pct(fraction: float) -> str:
    return f"{fraction * 100:.1f}%"


def summary_panel(analysis: Analysis) -> Panel:
    """A compact headline panel with the totals."""
    body = (
        f"[bold]{human_size(analysis.total_size)}[/bold] total  "
        f"([dim]~{human_size(analysis.estimated_gzip)} gzip[/dim])  "
        f"· {analysis.module_count} modules  "
        f"· {analysis.chunk_count} chunks\n"
        f"vendor {human_size(analysis.vendor_size)} ({_pct(analysis.vendor_share)})  "
        f"· app {human_size(analysis.app_size)}"
    )
    return Panel(body, title=f"bundlens · {analysis.tool}", expand=False)


def chunk_table(analysis: Analysis) -> Table:
    table = Table(title="Chunks", header_style="bold cyan")
    table.add_column("Chunk")
    table.add_column("Size", justify="right")
    table.add_column("Modules", justify="right")
    table.add_column("Share", justify="right")
    for chunk in analysis.chunks:
        marker = " [dim](entry)[/dim]" if chunk.entry else ""
        table.add_row(
            f"{chunk.name}{marker}",
            human_size(chunk.size),
            str(chunk.module_count),
            _pct(chunk.share),
        )
    return table


def modules_table(analysis: Analysis) -> Table:
    table = Table(title="Largest modules", header_style="bold magenta")
    table.add_column("Module", overflow="fold")
    table.add_column("Size", justify="right")
    table.add_column("Share", justify="right")
    for module in analysis.largest_modules:
        style = "yellow" if module.is_vendor else "white"
        table.add_row(
            f"[{style}]{module.name}[/{style}]", human_size(module.size), _pct(module.share)
        )
    return table


def render_analysis(analysis: Analysis, console: Console | None = None) -> None:
    """Print a full analysis report to ``console`` (a fresh one by default)."""
    console = console or Console()
    console.print(summary_panel(analysis))
    console.print(chunk_table(analysis))
    console.print(modules_table(analysis))


def diff_table(diff: BundleDiff) -> Table:
    table = Table(title="Chunk changes", header_style="bold cyan")
    table.add_column("Chunk")
    table.add_column("Before", justify="right")
    table.add_column("After", justify="right")
    table.add_column("Δ", justify="right")
    table.add_column("Status")
    for delta in diff.chunks:
        color = "red" if delta.delta > 0 else "green"
        table.add_row(
            delta.name,
            human_size(delta.base_size),
            human_size(delta.head_size),
            f"[{color}]{format_delta(delta.delta)}[/{color}]",
            delta.status,
        )
    return table


def render_diff(diff: BundleDiff, console: Console | None = None) -> None:
    """Print a diff report, coloring growth red and shrinkage green."""
    console = console or Console()
    color = "red" if diff.total_delta > 0 else "green"
    console.print(
        Panel(
            f"{human_size(diff.base_total)} → {human_size(diff.head_total)}  "
            f"[{color}]{format_delta(diff.total_delta)}[/{color}]",
            title="bundlens diff",
            expand=False,
        )
    )
    if diff.chunks:
        console.print(diff_table(diff))
    else:
        console.print("[green]No chunk size changes.[/green]")
