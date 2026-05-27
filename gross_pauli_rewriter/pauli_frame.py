from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import ClassVar

from .matrix import (
    H_MATRIX,
    I2,
    Matrix2,
    S_MATRIX,
    SDG_MATRIX,
    X_MATRIX,
    Y_MATRIX,
    Z_MATRIX,
    matmul,
    phase_aligned_error,
)

SignedAxis = tuple[int, str]


def _mul_signed(left: int, right: SignedAxis) -> SignedAxis:
    sign, axis = right
    return left * sign, axis


@dataclass
class PauliFrame:
    """Single-qubit Clifford frame storing images of C† P C."""

    image: dict[str, SignedAxis] = field(
        default_factory=lambda: {
            "X": (+1, "X"),
            "Y": (+1, "Y"),
            "Z": (+1, "Z"),
        }
    )
    matrix: Matrix2 = field(default_factory=lambda: [[1 + 0j, 0 + 0j], [0 + 0j, 1 + 0j]])

    CONJUGATION: ClassVar[dict[str, dict[str, SignedAxis]]] = {
        "H": {
            "X": (+1, "Z"),
            "Y": (-1, "Y"),
            "Z": (+1, "X"),
        },
        "S": {
            "X": (-1, "Y"),
            "Y": (+1, "X"),
            "Z": (+1, "Z"),
        },
        "X": {
            "X": (+1, "X"),
            "Y": (-1, "Y"),
            "Z": (-1, "Z"),
        },
        "Y": {
            "X": (-1, "X"),
            "Y": (+1, "Y"),
            "Z": (-1, "Z"),
        },
        "Z": {
            "X": (-1, "X"),
            "Y": (-1, "Y"),
            "Z": (+1, "Z"),
        },
    }

    CLIFFORD_MATRICES: ClassVar[dict[str, Matrix2]] = {
        "H": H_MATRIX,
        "S": S_MATRIX,
        "X": X_MATRIX,
        "Y": Y_MATRIX,
        "Z": Z_MATRIX,
    }

    def apply_clifford_left(self, gate: str) -> None:
        """Update frame when total Clifford becomes C <- gate * C."""

        if gate not in self.CONJUGATION:
            raise ValueError(f"unsupported Clifford gate {gate!r}")

        previous = self.image
        gate_map = self.CONJUGATION[gate]
        self.image = {
            pauli: _mul_signed(gate_sign, previous[gate_axis])
            for pauli, (gate_sign, gate_axis) in gate_map.items()
        }
        self.matrix = matmul(self.CLIFFORD_MATRICES[gate], self.matrix)

    def current_z_axis(self) -> SignedAxis:
        return self.image["Z"]

    def name(self) -> str:
        return canonical_clifford_name(self.matrix)


def canonical_clifford_name(matrix: Matrix2, tolerance: float = 1e-12) -> str:
    """Return a short Clifford name up to global phase."""

    for label, candidate in _single_qubit_cliffords():
        error, _ = phase_aligned_error(matrix, candidate)
        if error < tolerance:
            return label
    return "unknown Clifford"


def _single_qubit_cliffords() -> list[tuple[str, Matrix2]]:
    generators: list[tuple[str, Matrix2]] = [
        ("X", X_MATRIX),
        ("Y", Y_MATRIX),
        ("Z", Z_MATRIX),
        ("H", H_MATRIX),
        ("S", S_MATRIX),
        ("Sdg", SDG_MATRIX),
    ]

    elements: list[tuple[str, Matrix2]] = [("I", I2)]
    queue: deque[tuple[str, Matrix2]] = deque(elements)

    while queue and len(elements) < 24:
        label, matrix = queue.popleft()
        for generator_label, generator_matrix in generators:
            candidate_label = generator_label if label == "I" else f"{generator_label} {label}"
            candidate = matmul(generator_matrix, matrix)
            if any(phase_aligned_error(candidate, existing)[0] < 1e-12 for _, existing in elements):
                continue
            elements.append((candidate_label, candidate))
            queue.append((candidate_label, candidate))

    return elements

