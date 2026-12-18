# lcert

Certified non-vanishing of L(E, 1) for an elliptic curve over Q with root number +1.

- `lcert.c`: forms the partial sum 2 Σ_{n ≤ B} (a_n / n) q_dⁿ with an exact dyadic q_d ≤ exp(−2π/√N),
  and the sum of the terms' sizes. It refuses to run unless the floating-point conditions of the
  error bound hold.
- `__init__.py`: `certify(pari, E)` gets N and the a_p from PARI, computes q_d and the tail bound
  at high precision, compiles the C program once, adds the proved rounding bound, and certifies
  only when |sum| exceeds tail plus rounding.

Mathematics and limits: [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md).
Tests: [`tests/test_lcert.py`](../../tests/test_lcert.py). Used by `src/lcert_census.py`.
