# Certified non-vanishing of L(E, 1)

Used by `src/lcert` (C program `lcert.c` with a Python wrapper) and `src/lcert_census.py`.

## Statement used

Let E/Q have conductor N and root number +1, and let a_n be the coefficients of its L-series.
Then (Cremona [cremona1997, §2.11])

  L(E, 1) = 2 Σ_{n ≥ 1} (a_n / n) q^n,  q = exp(−2π / √N).

If L(E, 1) ≠ 0, then E(Q) has rank 0: E is modular [bcdt2001], and for modular curves with
L(E, 1) ≠ 0 the rank is 0 by Gross–Zagier [grosszagier1986] and Kolyvagin [kolyvagin1988].

## Error bounds

Write q = exp(−2π/√N). The caller computes Qd = ⌊q·2⁶³⌋ with PARI at 80 digits, so the dyadic
number q_d = Qd/2⁶³ satisfies q_d ≤ q < q_d + 2⁻⁶³, and passes Qd to the program. The program
forms Ŝ ≈ S_d = 2 Σ_{n ≤ B} (a_n / n) q_dⁿ and A ≈ Σ_{n ≤ B} |2 a_n q_dⁿ / n| in long double, with
q_dⁿ built by repeated multiplication. Then

  |L(E, 1) − Ŝ| ≤ T + R,

and the curve is certified only when |Ŝ| > T + R.

- **Tail T.** |a_p| ≤ 2√p (Hasse) and multiplicativity give |a_n| ≤ d(n)√n, and d(n) ≤ 2√n,
  so |a_n| ≤ 2n. Hence |2 Σ_{n > B} (a_n / n) qⁿ| ≤ 4 q^{B+1} / (1 − q) ≤ 4 q_h^{B+1} / (1 − q_h)
  with q_h = (Qd + 1)/2⁶³ > q. T is this last number, evaluated by PARI at 80 digits and rounded
  up to an exact fraction.
- **Rounding R.** The program refuses to run unless long double has a 64-bit significand (unit
  roundoff u = 2⁻⁶⁴), rounding is to nearest, 1/8 ≤ q_d < 1 and B ≤ 10⁹. Under these conditions
  (standard model, Higham [higham2002, ch. 3–4]):
  each computed term is the exact term times (1 + θ), |θ| ≤ γ_{n+2} (n products for q_dⁿ, one
  division, one product; 2a_n is exact); the recursive sum adds at most γ_{B−1} Σ|terms|; and
  replacing q by q_d changes the n-th term by at most 16 n u (1 + 17 n u) of its size, since
  0 ≤ q − q_d < 2u and q ≥ 1/8. Together this is at most 18 (B + 2) u A (1 + 10⁻⁸). The program uses
  R = 32 (B + 2) u A, plus allowances for the last printed digit of Ŝ and A.

The sum itself has no calls to `exp` or other library functions, so the bound does not depend on
how a C library rounds them. `lcert_census.py` first tries B with T ≤ 1 and keeps that sum if it
already certifies (a larger valid bound is still a valid bound); otherwise it uses B with T ≤ 10⁻³.
Each data row records its own B, T and R.

## Inputs

a_p for p ≤ B come from PARI's `ellap` (bad primes included: a_p ∈ {−1, 0, 1}). The program checks
the Hasse bound for every a_p, rebuilds a_{p^k} by the usual recursion (a_{p^k} = a_p^k at bad p),
and a_n multiplicatively.

## Checks

`tests/test_lcert.py`: the published value of L(11a1, 1); agreement with PARI's `ellL1` on 14a1,
15a1, 27a1, 36a1 and a cuboid pair curve; 389a1 (rank 2) is not certified; root number −1 is refused.

## History

Rows computed before 2026-12-18 used `expl` for each term and an allowance of 10⁻¹² Σ|terms|, which
is far above the real rounding error but not a proved bound. All certified rows were recomputed
with the bounds above (see the review in `reports/reviews/2026-12-17T2349-chatgpt-independent-review/`).

## Limits

The a_p come from PARI and are not checked independently. The cost grows like √N: about a minute
for N ≈ 10¹⁴, out of reach for the curves E_2b (N ≈ 10¹⁷–10¹⁹).
