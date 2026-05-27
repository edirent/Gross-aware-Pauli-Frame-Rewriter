"""Tiny 2x2 complex matrix helpers.

The MVP intentionally avoids a numpy dependency. All matrices here are 2x2
lists of Python complex numbers.
"""

from __future__ import annotations

import cmath
import math
from typing import Iterable, Sequence

Matrix2 = list[list[complex]]

I2: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, 1 + 0j]]
X_MATRIX: Matrix2 = [[0 + 0j, 1 + 0j], [1 + 0j, 0 + 0j]]
Y_MATRIX: Matrix2 = [[0 + 0j, -1j], [1j, 0 + 0j]]
Z_MATRIX: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, -1 + 0j]]
H_MATRIX: Matrix2 = [
    [1 / math.sqrt(2), 1 / math.sqrt(2)],
    [1 / math.sqrt(2), -1 / math.sqrt(2)],
]
S_MATRIX: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, 1j]]
SDG_MATRIX: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, -1j]]
T_MATRIX: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, cmath.exp(1j * math.pi / 4)]]
TDG_MATRIX: Matrix2 = [[1 + 0j, 0 + 0j], [0 + 0j, cmath.exp(-1j * math.pi / 4)]]

PAULI_MATRICES: dict[str, Matrix2] = {
    "X": X_MATRIX,
    "Y": Y_MATRIX,
    "Z": Z_MATRIX,
}

GATE_MATRICES: dict[str, Matrix2] = {
    "H": H_MATRIX,
    "S": S_MATRIX,
    "T": T_MATRIX,
    "Tdg": TDG_MATRIX,
    "X": X_MATRIX,
    "Y": Y_MATRIX,
    "Z": Z_MATRIX,
}


def identity() -> Matrix2:
    return copy_matrix(I2)


def copy_matrix(matrix: Sequence[Sequence[complex]]) -> Matrix2:
    return [[complex(matrix[0][0]), complex(matrix[0][1])], [complex(matrix[1][0]), complex(matrix[1][1])]]


def matmul(left: Sequence[Sequence[complex]], right: Sequence[Sequence[complex]]) -> Matrix2:
    return [
        [
            left[0][0] * right[0][0] + left[0][1] * right[1][0],
            left[0][0] * right[0][1] + left[0][1] * right[1][1],
        ],
        [
            left[1][0] * right[0][0] + left[1][1] * right[1][0],
            left[1][0] * right[0][1] + left[1][1] * right[1][1],
        ],
    ]


def dagger(matrix: Sequence[Sequence[complex]]) -> Matrix2:
    return [
        [matrix[0][0].conjugate(), matrix[1][0].conjugate()],
        [matrix[0][1].conjugate(), matrix[1][1].conjugate()],
    ]


def scalar_mul(scalar: complex, matrix: Sequence[Sequence[complex]]) -> Matrix2:
    return [
        [scalar * matrix[0][0], scalar * matrix[0][1]],
        [scalar * matrix[1][0], scalar * matrix[1][1]],
    ]


def trace(matrix: Sequence[Sequence[complex]]) -> complex:
    return matrix[0][0] + matrix[1][1]


def max_abs_diff(left: Sequence[Sequence[complex]], right: Sequence[Sequence[complex]]) -> float:
    return max(
        abs(left[row][col] - right[row][col])
        for row in range(2)
        for col in range(2)
    )


def phase_aligned_error(
    target: Sequence[Sequence[complex]],
    candidate: Sequence[Sequence[complex]],
) -> tuple[float, complex]:
    """Return max-entry error after aligning candidate to target by global phase."""

    overlap = trace(matmul(dagger(candidate), target))
    if abs(overlap) == 0:
        phase = 1 + 0j
    else:
        phase = overlap / abs(overlap)
    aligned = scalar_mul(phase, candidate)
    return max_abs_diff(target, aligned), phase


def product_left(gates: Iterable[str]) -> Matrix2:
    """Return the matrix for gates applied in left-to-right circuit order."""

    matrix = identity()
    for gate in gates:
        matrix = matmul(GATE_MATRICES[gate], matrix)
    return matrix


def pauli_rotation(axis: str, a: int) -> Matrix2:
    """Return R_axis(a) = exp(i*a*pi*axis/8)."""

    if axis not in PAULI_MATRICES:
        raise ValueError(f"unsupported Pauli axis {axis!r}")
    if a not in (-1, 1):
        raise ValueError(f"this MVP only supports a = +/-1, got {a!r}")

    theta = a * math.pi / 8
    c = math.cos(theta)
    s = math.sin(theta)
    pauli = PAULI_MATRICES[axis]
    return [
        [c * I2[0][0] + 1j * s * pauli[0][0], c * I2[0][1] + 1j * s * pauli[0][1]],
        [c * I2[1][0] + 1j * s * pauli[1][0], c * I2[1][1] + 1j * s * pauli[1][1]],
    ]

