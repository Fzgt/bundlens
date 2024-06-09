"""Fold a flat list of modules into a size-weighted path tree.

The treemap and the per-folder breakdown both consume this tree, so the logic
for turning ``node_modules/react/index.js`` style paths into nested nodes lives
in one place.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from .models import Module


@dataclass(slots=True)
class TreeNode:
    """A node in the aggregated size tree.

    Leaves carry a ``module_ident`` back-reference; internal nodes only carry an
    accumulated ``size``.
    """

    name: str
    size: int = 0
    children: dict[str, TreeNode] = field(default_factory=dict)
    module_ident: str | None = None

    @property
    def is_leaf(self) -> bool:
        return not self.children

    def child(self, name: str) -> TreeNode:
        node = self.children.get(name)
        if node is None:
            node = TreeNode(name=name)
            self.children[name] = node
        return node

    def sorted_children(self) -> list[TreeNode]:
        """Children ordered largest-first, for stable report output."""
        return sorted(self.children.values(), key=lambda n: (-n.size, n.name))

    def iter_leaves(self) -> Iterator[TreeNode]:
        if self.is_leaf:
            yield self
            return
        for child in self.children.values():
            yield from child.iter_leaves()


def _split_path(name: str) -> list[str]:
    cleaned = name.strip()
    for prefix in ("./", "../"):
        while cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix) :]
    parts = [segment for segment in cleaned.split("/") if segment]
    return parts or [name]


def package_name(name: str) -> str | None:
    """Return the ``node_modules/<pkg>`` root for a vendor path, else ``None``.

    Handles scoped packages (``@scope/name``) and nested ``node_modules`` by
    keying on the *last* ``node_modules`` segment in the path.
    """
    parts = _split_path(name)
    if "node_modules" not in parts:
        return None
    last = len(parts) - 1 - parts[::-1].index("node_modules")
    rest = parts[last + 1 :]
    if not rest:
        return None
    if rest[0].startswith("@") and len(rest) >= 2:
        pkg = "/".join(rest[:2])
    else:
        pkg = rest[0]
    return f"node_modules/{pkg}"


def build_tree(
    modules: Iterable[Module],
    root_name: str = "root",
    *,
    collapse_vendors: bool = False,
) -> TreeNode:
    """Build a nested :class:`TreeNode` from ``modules``, summing sizes upward.

    When ``collapse_vendors`` is set, every file under a ``node_modules``
    package folds into a single leaf for that package, which keeps treemaps
    readable when an app pulls in a few hundred dependency files.
    """
    root = TreeNode(name=root_name)
    for module in modules:
        collapsed = package_name(module.name) if collapse_vendors else None
        if collapsed is not None:
            parts = _split_path(collapsed)
            ident: str | None = None
        else:
            parts = _split_path(module.name)
            ident = module.ident
        node = root
        root.size += module.size
        for index, part in enumerate(parts):
            node = node.child(part)
            node.size += module.size
            if index == len(parts) - 1 and ident is not None:
                node.module_ident = ident
    return root
