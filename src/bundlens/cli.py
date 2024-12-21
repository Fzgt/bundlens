"""Command-line interface for bundlens.

Subcommands: ``analyze`` (summarize one build), ``treemap`` (write an HTML
treemap), ``diff`` (compare two builds) and ``budget`` (fail CI over a size cap).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console

from . import __version__
from .analyze import analyze
from .errors import BundlensError
from .parsers.detect import load_graph
from .report import terminal
from .report.json_report import render_json
from .report.markdown_report import render_analysis as render_analysis_md


def _emit(text: str, output: str | None) -> None:
    """Write ``text`` to ``output`` or stdout (ensuring a trailing newline)."""
    payload = text if text.endswith("\n") else text + "\n"
    if output:
        Path(output).write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)


def cmd_analyze(args: argparse.Namespace) -> int:
    graph = load_graph(args.stats)
    analysis = analyze(graph, top=args.top)
    if args.format == "json":
        _emit(render_json(analysis), args.output)
    elif args.format == "md":
        _emit(render_analysis_md(analysis), args.output)
    else:
        console = Console(record=bool(args.output))
        terminal.render_analysis(analysis, console)
        if args.output:
            _emit(console.export_text(), args.output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bundlens",
        description="Analyze frontend bundle stats (webpack / Vite / Rollup).",
    )
    parser.add_argument("--version", action="version", version=f"bundlens {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    analyze_cmd = sub.add_parser("analyze", help="summarize a single stats file")
    analyze_cmd.add_argument("stats", help="path to a stats JSON file")
    analyze_cmd.add_argument(
        "--format", choices=["table", "json", "md"], default="table", help="output format"
    )
    analyze_cmd.add_argument("--top", type=int, default=10, help="how many largest modules to show")
    analyze_cmd.add_argument("-o", "--output", default=None, help="write output to a file")
    analyze_cmd.set_defaults(func=cmd_analyze)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point: parse args, dispatch, and map errors to exit codes."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except BundlensError as exc:
        print(f"bundlens: error: {exc}", file=sys.stderr)
        return 2
