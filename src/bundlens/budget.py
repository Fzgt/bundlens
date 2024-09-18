"""Size budgets and their evaluation against an :class:`Analysis`.

A budget is a small declarative object (usually loaded from ``bundlens.toml``)
capping the total bundle size and, optionally, individual chunks by name or glob
pattern. Evaluating it yields a list of violations the CLI turns into an exit
code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fnmatch import fnmatch

from .analyze import Analysis


@dataclass(slots=True)
class Budget:
    """Declarative size limits, all expressed in bytes."""

    total: int | None = None
    per_chunk: int | None = None
    chunks: dict[str, int] = field(default_factory=dict)

    def limit_for(self, chunk_name: str) -> int | None:
        """Resolve the byte limit for a chunk, honoring glob patterns.

        Exact names win over patterns; patterns are tried in definition order;
        :attr:`per_chunk` is the fallback default.
        """
        if chunk_name in self.chunks:
            return self.chunks[chunk_name]
        for pattern, limit in self.chunks.items():
            if fnmatch(chunk_name, pattern):
                return limit
        return self.per_chunk


@dataclass(slots=True)
class Violation:
    scope: str
    limit: int
    actual: int

    @property
    def over_by(self) -> int:
        return self.actual - self.limit


@dataclass(slots=True)
class BudgetReport:
    violations: list[Violation] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.violations


def evaluate(analysis: Analysis, budget: Budget) -> BudgetReport:
    """Check ``analysis`` against ``budget`` and collect any violations."""
    violations: list[Violation] = []

    if budget.total is not None and analysis.total_size > budget.total:
        violations.append(Violation("total", budget.total, analysis.total_size))

    for chunk in analysis.chunks:
        limit = budget.limit_for(chunk.name)
        if limit is not None and chunk.size > limit:
            violations.append(Violation(chunk.name, limit, chunk.size))

    return BudgetReport(violations)
