from __future__ import annotations

from bundlens.graph import build_tree
from bundlens.models import Module


def modules() -> list[Module]:
    return [
        Module(ident="a", name="./src/index.js", size=100),
        Module(ident="b", name="./src/utils/format.js", size=250),
        Module(ident="c", name="./src/utils/parse.js", size=150),
    ]


def test_tree_totals() -> None:
    root = build_tree(modules())
    assert root.size == 500
    src = root.children["src"]
    assert src.size == 500
    assert src.children["utils"].size == 400


def test_leaf_back_reference() -> None:
    root = build_tree(modules())
    leaf = root.children["src"].children["index.js"]
    assert leaf.is_leaf is True
    assert leaf.module_ident == "a"


def test_sorted_children_largest_first() -> None:
    root = build_tree(modules())
    utils = root.children["src"].children["utils"]
    ordered = [child.name for child in utils.sorted_children()]
    assert ordered == ["format.js", "parse.js"]


def test_iter_leaves() -> None:
    root = build_tree(modules())
    leaf_names = sorted(leaf.name for leaf in root.iter_leaves())
    assert leaf_names == ["format.js", "index.js", "parse.js"]
