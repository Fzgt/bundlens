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
from .budget import Budget, evaluate
from .config import load_config, parse_size
from .diff import diff_graphs
from .errors import BundlensError
from .formatting import human_size
from .parsers.detect import load_graph
from .report import console as console_report
from .report.html_report import render_treemap
from .report.json_report import render_json
from .report.markdown_report import render_analysis as render_analysis_md
from .report.markdown_report import render_diff as render_diff_md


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
        console_report.render_analysis(analysis, console)
        if args.output:
            _emit(console.export_text(), args.output)
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    base = load_graph(args.base)
    head = load_graph(args.head)
    result = diff_graphs(base, head)
    if args.format == "json":
        _emit(render_json(result), args.output)
    elif args.format == "md":
        _emit(render_diff_md(result), args.output)
    else:
        console = Console(record=bool(args.output))
        console_report.render_diff(result, console)
        if args.output:
            _emit(console.export_text(), args.output)

    regressions = result.regressions(min_bytes=parse_size(args.min_delta))
    if args.fail_on_regression and regressions:
        print(
            f"bundlens: {len(regressions)} chunk regression(s) detected",
            file=sys.stderr,
        )
        return 1
    return 0


def cmd_budget(args: argparse.Namespace) -> int:
    analysis = analyze(load_graph(args.stats))
    budget = load_config(args.config) if args.config else Budget()
    if args.max_total is not None:
        budget.total = parse_size(args.max_total)
    if args.max_chunk is not None:
        budget.per_chunk = parse_size(args.max_chunk)

    report = evaluate(analysis, budget)
    console = Console()
    if report.ok:
        console.print(f"[green]✓ within budget[/green] ({human_size(analysis.total_size)})")
        return 0
    for violation in report.violations:
        console.print(
            f"[red]✗ {violation.scope}[/red]: {human_size(violation.actual)} > "
            f"{human_size(violation.limit)} "
            f"(over by {human_size(violation.over_by)})"
        )
    return 1


def cmd_treemap(args: argparse.Namespace) -> int:
    graph = load_graph(args.stats)
    document = render_treemap(graph, width=args.width, height=args.height, max_depth=args.depth)
    output = args.output or "bundle-treemap.html"
    Path(output).write_text(document, encoding="utf-8")
    Console().print(f"[green]wrote[/green] {output} ({human_size(len(document))})")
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

    diff_cmd = sub.add_parser("diff", help="compare two stats files")
    diff_cmd.add_argument("base", help="baseline stats JSON")
    diff_cmd.add_argument("head", help="candidate stats JSON")
    diff_cmd.add_argument("--format", choices=["table", "json", "md"], default="table")
    diff_cmd.add_argument("-o", "--output", default=None, help="write output to a file")
    diff_cmd.add_argument(
        "--min-delta", default="0", help="ignore chunk growth below this size (e.g. 2KB)"
    )
    diff_cmd.add_argument(
        "--fail-on-regression",
        action="store_true",
        help="exit non-zero if any chunk grew beyond --min-delta",
    )
    diff_cmd.set_defaults(func=cmd_diff)

    budget_cmd = sub.add_parser("budget", help="enforce a size budget (exit 1 on violation)")
    budget_cmd.add_argument("stats", help="path to a stats JSON file")
    budget_cmd.add_argument("--config", default=None, help="bundlens.toml or pyproject.toml")
    budget_cmd.add_argument("--max-total", default=None, help="max total size (e.g. 250KB)")
    budget_cmd.add_argument("--max-chunk", default=None, help="max per-chunk size")
    budget_cmd.set_defaults(func=cmd_budget)

    treemap_cmd = sub.add_parser("treemap", help="render an interactive HTML treemap")
    treemap_cmd.add_argument("stats", help="path to a stats JSON file")
    treemap_cmd.add_argument(
        "-o", "--output", default=None, help="output path (default bundle-treemap.html)"
    )
    treemap_cmd.add_argument("--width", type=int, default=960, help="viewport width")
    treemap_cmd.add_argument("--height", type=int, default=600, help="viewport height")
    treemap_cmd.add_argument("--depth", type=int, default=3, help="maximum nesting depth")
    treemap_cmd.set_defaults(func=cmd_treemap)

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
