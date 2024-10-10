"""Self-contained interactive HTML treemap.

Everything (CSS, the SVG treemap and a tiny tooltip script) is inlined into a
single ``.html`` file with no external requests, so the report can be attached
to a CI run or opened straight from disk.
"""

from __future__ import annotations

import html
import zlib

from ..analyze import analyze
from ..formatting import human_size
from ..graph import build_tree
from ..models import BundleGraph
from ..treemap import Rect, layout_tree

_PALETTE = (
    "#4c78a8",
    "#f58518",
    "#54a24b",
    "#e45756",
    "#72b7b2",
    "#eeca3b",
    "#b279a2",
    "#ff9da6",
    "#9d755d",
    "#bab0ac",
)


def _color(path: str) -> str:
    """Deterministic color keyed on the top-level folder of ``path``."""
    top = path.split("/", 1)[0]
    index = zlib.crc32(top.encode("utf-8")) % len(_PALETTE)
    return _PALETTE[index]


def _svg_tiles(graph: BundleGraph, width: int, height: int, max_depth: int) -> str:
    root = build_tree(graph.iter_modules(), collapse_vendors=True)
    tiles = layout_tree(root, Rect(0, 0, width, height), max_depth=max_depth)
    parts: list[str] = []
    for tile in tiles:
        rect = tile.rect
        if rect.w < 0.5 or rect.h < 0.5:
            continue
        info = html.escape(f"{tile.path} — {human_size(tile.size)}")
        opacity = "0.9" if tile.is_leaf else "0.28"
        parts.append(
            f'<rect class="tile" x="{rect.x:.2f}" y="{rect.y:.2f}" '
            f'width="{rect.w:.2f}" height="{rect.h:.2f}" '
            f'fill="{_color(tile.path)}" fill-opacity="{opacity}" '
            f'data-info="{info}"><title>{info}</title></rect>'
        )
        if tile.is_leaf and rect.w > 44 and rect.h > 16:
            label = html.escape(tile.name)
            parts.append(
                f'<text class="lbl" x="{rect.x + 4:.2f}" y="{rect.y + 14:.2f}">{label}</text>'
            )
    return "\n".join(parts)


def render_treemap(
    graph: BundleGraph,
    *,
    width: int = 960,
    height: int = 600,
    title: str = "bundlens treemap",
    max_depth: int = 3,
) -> str:
    """Return a complete, standalone HTML document visualizing ``graph``."""
    analysis = analyze(graph)
    svg_body = _svg_tiles(graph, width, height, max_depth)
    subtitle = (
        f"{graph.tool} · {human_size(analysis.total_size)} · "
        f"{analysis.module_count} modules · {analysis.chunk_count} chunks"
    )
    return _PAGE.format(
        title=html.escape(title),
        subtitle=html.escape(subtitle),
        width=width,
        height=height,
        svg=svg_body,
    )


_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  body {{ margin: 0; font-family: system-ui, sans-serif; background: #1e1e24; color: #e8e8ea; }}
  header {{ padding: 16px 20px; }}
  h1 {{ margin: 0; font-size: 18px; }}
  .subtitle {{ color: #a9a9b3; font-size: 13px; margin-top: 4px; }}
  .chart {{ padding: 0 20px 20px; }}
  svg {{ width: 100%; height: auto; border: 1px solid #33333d; border-radius: 6px; }}
  .tile {{ stroke: #1e1e24; stroke-width: 1; cursor: pointer; }}
  .tile:hover {{ stroke: #fff; stroke-width: 1.5; }}
  .lbl {{ font-size: 11px; fill: #10101a; pointer-events: none; }}
  #tip {{ position: fixed; padding: 6px 9px; background: #000; color: #fff;
          font-size: 12px; border-radius: 4px; pointer-events: none;
          opacity: 0; transition: opacity .08s; white-space: nowrap; }}
</style>
</head>
<body>
<header>
  <h1>{title}</h1>
  <div class="subtitle">{subtitle}</div>
</header>
<div class="chart">
  <svg viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">
{svg}
  </svg>
</div>
<div id="tip"></div>
<script>
  var tip = document.getElementById('tip');
  document.querySelectorAll('.tile').forEach(function (el) {{
    el.addEventListener('mousemove', function (e) {{
      tip.textContent = el.getAttribute('data-info');
      tip.style.left = (e.clientX + 12) + 'px';
      tip.style.top = (e.clientY + 12) + 'px';
      tip.style.opacity = 1;
    }});
    el.addEventListener('mouseleave', function () {{ tip.style.opacity = 0; }});
  }});
</script>
</body>
</html>
"""
