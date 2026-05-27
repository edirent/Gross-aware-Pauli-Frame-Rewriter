# Gross-aware Pauli-Frame Rewriter

Convention: this MVP uses `T = diag(1, exp(i*pi/4))` and
`R_P(a) = exp(i*a*pi*P/8)`, so `T ~ R_Z(-1)` and `Tdg ~ R_Z(+1)` up
to global phase.

This demo rewrites single-qubit `H/S/T/Tdg/X/Y/Z` gate strings into a
left-frame normal form:

```text
U ~ C_final · R_{P_m}(a_m) ... R_{P_1}(a_1)
```

Clifford gates are tracked as a final Pauli frame. Each `T` or `Tdg`
becomes a Pauli-generated rotation around the current frame axis
`C† Z C`, which is the natural interface for gross/bicycle-code
T-injection cases on `X`, `Y`, and `Z` pivots.

## Quick Demo

```bash
python demo.py
```

Default input:

```text
HTHTHTSHTHTSHT
```

Expected core output:

```text
final Clifford frame: X

Pauli-rotation normal form:
  R_Z(+1)
  R_X(-1)
  R_Y(-1)
  R_X(-1)
  R_Z(-1)
  R_X(-1)
```

The demo also prints a 2x2 matrix verification error after aligning
global phase.

## Custom Input

Compact and whitespace-separated forms are both accepted:

```bash
python demo.py HTHTHTSHTHTSHT
python demo.py "H T H T H T S H T H T S H T"
python demo.py "H Tdg S T Z"
```

Supported tokens:

```text
H, S, T, Tdg, X, Y, Z
```

## Tests

```bash
python -m unittest
```

