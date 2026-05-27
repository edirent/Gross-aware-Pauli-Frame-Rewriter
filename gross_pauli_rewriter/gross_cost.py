from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .rewriter import PauliRotation, RewriteResult


@dataclass(frozen=True)
class InjectionMapping:
    rotation: PauliRotation
    pivot: int

    @property
    def label(self) -> str:
        return f"{self.rotation.axis}{self.pivot}"


@dataclass(frozen=True)
class GrossCostReport:
    pivot: int
    mappings: list[InjectionMapping]
    axis_counts: Counter[str]
    explicit_h: int = 0
    explicit_s: int = 0

    @property
    def t_injections(self) -> int:
        return len(self.mappings)


def estimate_gross_cost(result: RewriteResult, pivot: int = 1) -> GrossCostReport:
    if pivot not in (1, 7):
        raise ValueError("MVP direct bicycle T-injection pivots are logical qubits 1 or 7")

    mappings = [InjectionMapping(rotation=rotation, pivot=pivot) for rotation in result.rotations]
    return GrossCostReport(
        pivot=pivot,
        mappings=mappings,
        axis_counts=Counter(rotation.axis for rotation in result.rotations),
    )

