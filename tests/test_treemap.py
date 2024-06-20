from __future__ import annotations

from bundlens.treemap import Rect, squarify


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
