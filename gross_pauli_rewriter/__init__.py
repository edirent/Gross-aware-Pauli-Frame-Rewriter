"""Single-qubit Pauli-frame rewriting for gross-code T-injection demos."""

from .rewriter import RewriteResult, parse_gate_string, rewrite
from .verifier import verify_rewrite

__all__ = [
    "RewriteResult",
    "parse_gate_string",
    "rewrite",
    "verify_rewrite",
]

