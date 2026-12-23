# lcert

Certified non-vanishing of L(E, 1) for an elliptic curve over Q with root number +1.

- `lcert.c`: forms the partial sum 2 Σ_{n ≤ B} (a_n / n) q_dⁿ with an exact dyadic q_d ≤ exp(−2π/√N),
  and the sum of the terms' sizes. It refuses to run unless the floating-point conditions of the
  error bound hold.
- `apgen.c`: the a_p for all primes in a range, each proved by the Hasse bound, the torsion
  congruences and an exhaustive baby-step giant-step search
  ([`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md#computing-a_p)).
- `apcert.c`: certificates for those a_p, one point per prime, for a separate checker
  ([`docs/math/ap-certificates.md`](../../docs/math/ap-certificates.md)).
- `__init__.py`: `certify(pari, E)` gets N and the a_p (from apgen, or PARI as a fallback), computes q_d and the tail bound
  at high precision, compiles the C program once, adds the proved rounding bound, and certifies
  only when |sum| exceeds tail plus rounding.

Mathematics and limits: [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md).
Tests: [`tests/test_lcert.py`](../../tests/test_lcert.py), [`tests/test_apgen.py`](../../tests/test_apgen.py), [`tests/test_apcert.py`](../../tests/test_apcert.py). Used by `src/lcert_census.py`.
