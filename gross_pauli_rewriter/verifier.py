from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .matrix import Matrix2, matmul, pauli_rotation, phase_aligned_error, product_left
from .rewriter import PauliRotation, RewriteResult, rewrite


@dataclass(frozen=True)
class VerificationResult:
    max_error: float
    global_phase: complex
    input_matrix: Matrix2
    output_matrix: Matrix2


def normal_form_matrix(result: RewriteResult) -> Matrix2:
    matrix = result.frame.matrix
    for rotation in result.rotations:
        matrix = matmul(matrix, pauli_rotation(rotation.axis, rotation.a))
    return matrix


def verify_rewrite(tokens_or_result: Iterable[str] | str | RewriteResult) -> VerificationResult:
    if isinstance(tokens_or_result, RewriteResult):
        result = tokens_or_result
    else:
        result = rewrite(tokens_or_result)

    input_matrix = product_left(result.tokens)
    output_matrix = normal_form_matrix(result)
    max_error, global_phase = phase_aligned_error(input_matrix, output_matrix)
    return VerificationResult(
        max_error=max_error,
        global_phase=global_phase,
        input_matrix=input_matrix,
        output_matrix=output_matrix,
    )


def format_rotation(rotation: PauliRotation) -> str:
    return rotation.format()

