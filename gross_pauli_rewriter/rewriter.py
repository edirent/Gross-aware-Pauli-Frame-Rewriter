from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .pauli_frame import PauliFrame

SUPPORTED_TOKENS = ("Tdg", "H", "S", "T", "X", "Y", "Z")
CLIFFORD_TOKENS = {"H", "S", "X", "Y", "Z"}
T_TOKENS = {"T", "Tdg"}


@dataclass(frozen=True)
class PauliRotation:
    axis: str
    a: int

    def format(self) -> str:
        return f"R_{self.axis}({self.a:+d})"


@dataclass(frozen=True)
class RewriteResult:
    tokens: list[str]
    rotations: list[PauliRotation]
    frame: PauliFrame

    @property
    def raw_counts(self) -> Counter[str]:
        return Counter(self.tokens)

    @property
    def final_frame(self) -> str:
        return self.frame.name()


def parse_gate_string(source: str) -> list[str]:
    """Parse compact or whitespace-separated single-qubit gate strings."""

    source = source.strip()
    if not source:
        return []

    if any(char.isspace() or char == "," for char in source):
        chunks = source.replace(",", " ").split()
        return [_normalize_token(chunk) for chunk in chunks]

    tokens: list[str] = []
    i = 0
    while i < len(source):
        if source[i : i + 3].lower() == "tdg":
            tokens.append("Tdg")
            i += 3
            continue
        token = _normalize_token(source[i])
        tokens.append(token)
        i += 1
    return tokens


def load_gate_string(path: str | Path) -> list[str]:
    return parse_gate_string(Path(path).read_text(encoding="utf-8"))


def rewrite(tokens: Iterable[str] | str) -> RewriteResult:
    if isinstance(tokens, str):
        parsed_tokens = parse_gate_string(tokens)
    else:
        parsed_tokens = list(tokens)

    frame = PauliFrame()
    rotations: list[PauliRotation] = []

    for raw_gate in parsed_tokens:
        gate = _normalize_token(raw_gate)
        if gate in CLIFFORD_TOKENS:
            frame.apply_clifford_left(gate)
        elif gate == "T":
            sign, axis = frame.current_z_axis()
            rotations.insert(0, PauliRotation(axis=axis, a=sign * -1))
        elif gate == "Tdg":
            sign, axis = frame.current_z_axis()
            rotations.insert(0, PauliRotation(axis=axis, a=sign * +1))
        else:
            raise ValueError(f"unsupported gate {raw_gate!r}")

    return RewriteResult(tokens=[_normalize_token(gate) for gate in parsed_tokens], rotations=rotations, frame=frame)


def _normalize_token(token: str) -> str:
    normalized = token.strip()
    lowered = normalized.lower()
    if lowered in {"tdg", "t†", "tdagger", "tdag", "t^-1", "t^{-1}"}:
        return "Tdg"
    if len(normalized) == 1:
        upper = normalized.upper()
        if upper in {"H", "S", "T", "X", "Y", "Z"}:
            return upper
    raise ValueError(f"unsupported token {token!r}; expected one of {', '.join(SUPPORTED_TOKENS)}")

