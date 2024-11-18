from __future__ import annotations

from bundlens.graph import TreeNode, build_tree
from bundlens.models import Module
from bundlens.treemap import Rect, layout_tree, squarify


def test_one_rect_per_value() -> None:
    values = [6.0, 6.0, 4.0, 3.0, 2.0, 1.0]
    rects = squarify(values, Rect(0, 0, 6, 4))
    assert len(rects) == len(values)


def test_areas_sum_to_container() -> None:
    values = [6.0, 6.0, 4.0, 3.0, 2.0, 1.0]
    container = Rect(0, 0, 6, 4)
    rects = squarify(values, container)
    total = sum(r.area for r in rects)
    assert abs(total - container.area) < 1e-6


def test_rects_stay_within_bounds() -> None:
    container = Rect(0, 0, 100, 50)
    rects = squarify([50.0, 30.0, 12.0, 8.0], container)
    for r in rects:
        assert r.x >= -1e-9
        assert r.y >= -1e-9
        assert r.x + r.w <= container.w + 1e-6
        assert r.y + r.h <= container.h + 1e-6


def test_empty_returns_empty() -> None:
    assert squarify([], Rect(0, 0, 10, 10)) == []


def test_zero_area_container_returns_empty() -> None:
    assert squarify([1.0, 2.0], Rect(0, 0, 0, 10)) == []
    assert squarify([1.0, 2.0], Rect(0, 0, 10, 0)) == []


def _tree() -> TreeNode:
    mods = [
        Module(ident="a", name="./src/index.js", size=100),
        Module(ident="b", name="./src/big.js", size=900),
        Module(ident="c", name="node_modules/react/index.js", size=500),
    ]
    return build_tree(mods)


def test_layout_tree_emits_tiles() -> None:
    root = _tree()
    tiles = layout_tree(root, Rect(0, 0, 100, 100), max_depth=3)
    assert tiles, "expected at least one tile"
    leaves = [t for t in tiles if t.is_leaf]
    assert any(t.module_ident == "b" for t in leaves)


def test_layout_tree_respects_depth() -> None:
    root = _tree()
    shallow = layout_tree(root, Rect(0, 0, 100, 100), max_depth=1)
    assert all(t.depth == 1 for t in shallow)


def test_layout_tree_tiles_within_container() -> None:
    root = _tree()
    tiles = layout_tree(root, Rect(0, 0, 200, 120), max_depth=3)
    for t in tiles:
        assert t.rect.x + t.rect.w <= 200 + 1e-6
        assert t.rect.y + t.rect.h <= 120 + 1e-6
