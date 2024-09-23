"""Rich terminal rendering of analyses and diffs."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..analyze import Analysis
from ..formatting import human_size


def _pct(fraction: float) -> str:
    return f"{fraction * 100:.1f}%"


def summary_panel(analysis: Analysis) -> Panel:
    """A compact headline panel with the totals."""
    body = (
        f"[bold]{human_size(analysis.total_size)}[/bold] total  "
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
