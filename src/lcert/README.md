# lcert

Certified non-vanishing of L(E, 1) for an elliptic curve over Q with root number +1.

- `lcert.c`: sums L(E, 1) = 2 Σ (a_n / n) exp(−2πn/√N) with an explicit tail bound and a
  rounding bound, and prints CERTIFIED_NONZERO when |sum| exceeds both.
- `__init__.py`: `certify(pari, E)` gets N and the a_p from PARI, compiles the C program once,
  and parses the answer.

Mathematics and limits: [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md).
Tests: [`tests/test_lcert.py`](../../tests/test_lcert.py). Used by `src/lcert_census.py`.
