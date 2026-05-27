from __future__ import annotations

import random
import unittest

from gross_pauli_rewriter.rewriter import parse_gate_string, rewrite
from gross_pauli_rewriter.verifier import verify_rewrite


class RewriterTests(unittest.TestCase):
    def test_parse_compact_and_spaced_forms(self) -> None:
        self.assertEqual(parse_gate_string("HTdgSZ"), ["H", "Tdg", "S", "Z"])
        self.assertEqual(parse_gate_string("H Tdg S Z"), ["H", "Tdg", "S", "Z"])
        self.assertEqual(parse_gate_string("H,Tdg,S,Z"), ["H", "Tdg", "S", "Z"])

    def test_screenshot_example_normal_form(self) -> None:
        result = rewrite("HTHTHTSHTHTSHT")
        self.assertEqual(result.final_frame, "X")
        self.assertEqual(
            [(rotation.axis, rotation.a) for rotation in result.rotations],
            [("Z", +1), ("X", -1), ("Y", -1), ("X", -1), ("Z", -1), ("X", -1)],
        )

        verification = verify_rewrite(result)
        self.assertLess(verification.max_error, 1e-12)

    def test_random_single_qubit_sequences_verify(self) -> None:
        rng = random.Random(1234)
        gates = ["H", "S", "X", "Y", "Z", "T", "Tdg"]

        for _ in range(500):
            length = rng.randint(0, 30)
            tokens = [rng.choice(gates) for _ in range(length)]
            with self.subTest(tokens=tokens):
                verification = verify_rewrite(tokens)
                self.assertLess(verification.max_error, 1e-12)


if __name__ == "__main__":
    unittest.main()

