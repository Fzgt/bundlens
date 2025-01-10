"""Squarified treemap layout.

Implements the Bruls / Huizing / van Wijk squarified algorithm: given a set of
weights and a rectangle, it packs one sub-rectangle per weight while keeping the
aspect ratios as close to 1:1 as possible. The layout is resolution-independent
(coordinates are plain floats); the HTML renderer scales it to pixels.
"""

from __future__ import annotations

from dataclasses import dataclass

from .graph import TreeNode


@dataclass(slots=True)
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def area(self) -> float:
        return self.w * self.h


def _normalize(values: list[float], area: float) -> list[float]:
    total = sum(values)
    if total <= 0:
        return [0.0 for _ in values]
    factor = area / total
    return [value * factor for value in values]


def _layout(values: list[float], x: float, y: float, dx: float, dy: float) -> list[Rect]:
    """Lay a single row (or column) of values along the shorter side."""
    covered = sum(values)
    rects: list[Rect] = []
    if dx >= dy:
        width = covered / dy if dy else 0.0
        offset = y
        for value in values:
            height = value / width if width else 0.0
            rects.append(Rect(x, offset, width, height))
            offset += height
    else:
        height = covered / dx if dx else 0.0
        offset = x
        for value in values:
            width = value / height if height else 0.0
            rects.append(Rect(offset, y, width, height))
            offset += width
    return rects


def _leftover(
    values: list[float], x: float, y: float, dx: float, dy: float
) -> tuple[float, float, float, float]:
    covered = sum(values)
    if dx >= dy:
        width = covered / dy if dy else 0.0
        return (x + width, y, dx - width, dy)
    height = covered / dx if dx else 0.0
    return (x, y + height, dx, dy - height)


def _worst_ratio(values: list[float], x: float, y: float, dx: float, dy: float) -> float:
    ratios: list[float] = []
    for rect in _layout(values, x, y, dx, dy):
        if rect.w <= 0 or rect.h <= 0:
            return float("inf")
        ratios.append(max(rect.w / rect.h, rect.h / rect.w))
    return max(ratios) if ratios else float("inf")


def _squarify(values: list[float], x: float, y: float, dx: float, dy: float) -> list[Rect]:
    if not values:
        return []
    if len(values) == 1:
        return _layout(values, x, y, dx, dy)

    split = 1
    while split < len(values) and _worst_ratio(values[:split], x, y, dx, dy) >= _worst_ratio(
        values[: split + 1], x, y, dx, dy
    ):
        split += 1

    current = values[:split]
    remaining = values[split:]
    lx, ly, ldx, ldy = _leftover(current, x, y, dx, dy)
    return _layout(current, x, y, dx, dy) + _squarify(remaining, lx, ly, ldx, ldy)


def squarify(values: list[float], rect: Rect) -> list[Rect]:
    """Return one :class:`Rect` per positive weight, packed into ``rect``.

    Weights should be passed largest-first for the tidiest layout. Non-positive
    weights are the caller's responsibility to filter out.
    """
    if not values or rect.w <= 0 or rect.h <= 0:
        return []
    normalized = _normalize(values, rect.area)
    return _squarify(normalized, rect.x, rect.y, rect.w, rect.h)


@dataclass(slots=True)
class Tile:
    """A single positioned rectangle produced by :func:`layout_tree`."""

    name: str
    path: str
    size: int
    rect: Rect
    depth: int
    is_leaf: bool
    module_ident: str | None = None


def layout_tree(root: TreeNode, rect: Rect, *, max_depth: int = 3) -> list[Tile]:
    """Recursively squarify ``root`` into ``rect``, one :class:`Tile` per node.

    Tiles are emitted parent-before-child so a renderer can paint containers
    first and nest leaves on top. Children with zero size are skipped, and the
    recursion stops at ``max_depth`` to keep deep trees legible.
    """
    tiles: list[Tile] = []

    def recurse(node: TreeNode, area: Rect, depth: int, path: str) -> None:
        if depth >= max_depth or area.w <= 0 or area.h <= 0:
            return
        children = [child for child in node.sorted_children() if child.size > 0]
        if not children:
            return
        weights = [float(child.size) for child in children]
        for child, sub in zip(children, squarify(weights, area), strict=True):
            child_path = f"{path}/{child.name}" if path else child.name
            tiles.append(
                Tile(
                    name=child.name,
                    path=child_path,
                    size=child.size,
                    rect=sub,
                    depth=depth + 1,
                    is_leaf=child.is_leaf,
                    module_ident=child.module_ident,
                )
            )
            recurse(child, sub, depth + 1, child_path)

    recurse(root, rect, 0, "")
    return tiles
