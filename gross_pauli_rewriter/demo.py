from __future__ import annotations

import argparse
from pathlib import Path

from .gross_cost import estimate_gross_cost
from .rewriter import parse_gate_string, rewrite
from .verifier import verify_rewrite

DEFAULT_EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "screenshot_example.txt"


def build_report(gate_source: str, pivot: int = 1) -> str:
    tokens = parse_gate_string(gate_source)
    result = rewrite(tokens)
    verification = verify_rewrite(result)
    gross_cost = estimate_gross_cost(result, pivot=pivot)
    counts = result.raw_counts

    lines: list[str] = []
    lines.append("Input:")
    lines.append(f"  {' '.join(result.tokens)}")
    lines.append("")
    lines.append("Raw gate counts:")
    for gate in ("H", "S", "T", "Tdg", "X", "Y", "Z"):
        if counts.get(gate, 0) or gate in ("H", "S", "T", "Tdg"):
            lines.append(f"  {gate}: {counts.get(gate, 0)}")
    lines.append("")
    lines.append("After frame rewrite:")
    lines.append(f"  final Clifford frame: {result.final_frame}")
    lines.append("")
    lines.append("Pauli-rotation normal form:")
    if result.rotations:
        for rotation in result.rotations:
            lines.append(f"  {rotation.format()}")
    else:
        lines.append("  <none>")
    lines.append("")
    lines.append("Gross-code mapping:")
    lines.append(f"  assume logical qubit is mapped to pivot {gross_cost.pivot}")
    for mapping in gross_cost.mappings:
        lines.append(f"  {mapping.rotation.format()}: direct injection on {mapping.label}")
    lines.append("")
    lines.append("Gross-code totals:")
    lines.append(f"  direct pivot T-injections: {gross_cost.t_injections}")
    lines.append(f"  axis counts: X={gross_cost.axis_counts.get('X', 0)}, Y={gross_cost.axis_counts.get('Y', 0)}, Z={gross_cost.axis_counts.get('Z', 0)}")
    lines.append(f"  explicit H gates: {gross_cost.explicit_h}")
    lines.append(f"  explicit S gates: {gross_cost.explicit_s}")
    lines.append("  final frame handled by measurement-basis update")
    lines.append("")
    lines.append("Verification:")
    lines.append(f"  ||U_input - phase * U_output||_max = {verification.max_error:.3e}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Single-qubit Gross-aware Pauli-frame rewrite demo.")
    parser.add_argument(
        "gate_string",
        nargs="?",
        help="Compact or whitespace-separated gate string. Defaults to examples/screenshot_example.txt.",
    )
    parser.add_argument("--pivot", type=int, default=1, choices=(1, 7), help="Gross/bicycle direct-injection pivot.")
    args = parser.parse_args(argv)

    gate_source = args.gate_string
    if gate_source is None:
        gate_source = DEFAULT_EXAMPLE.read_text(encoding="utf-8")

    print(build_report(gate_source, pivot=args.pivot))
    return 0

